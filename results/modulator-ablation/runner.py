#!/usr/bin/env python3
"""Paired harness ablation on the frozen coding battery: stock Pi vs Pi+Modulator.

One model (Qwen3-Coder-30B-A3B-Instruct IQ4_XS on llama.cpp b13917), two harness
configs, the same task workspace and the same prompt for both arms.

  plain     : stock Pi (--no-extensions --no-skills), verifier toggles off
  modulator : Pi + @pathguided/modulator (git:github.com/PathGuided/modulator)
              build role with the frozen spec, self-review and finish gates on;
              the two verifier toggles (mutation_check, requirement_test_checklist)
              on, delivered as appended system-prompt rules.

The frozen coding battery tasks are materialised from the lab's frozen fixtures in
C:/Users/kevin/ai_bench (completion-20260923-v1/source and new-items-20261007).
Token counts are the llama-server counters (prompt + cached prompt + predicted)
delta across the whole arm run, so every model call (including Modulator reviews)
is counted.

Usage:
  python results/modulator-ablation/runner.py --tasks graph,intervals --arms plain,modulator
  python results/modulator-ablation/runner.py --tasks all --arms plain,modulator
"""
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

AI = Path(r"C:\Users\kevin\ai_bench")
SRC = AI / "completion-20260923-v1" / "source"
NEW = AI / "new-items-20261007"
WORKROOT = AI / "modulator-20270102" / "runs"
SERVER = "http://127.0.0.1:8090"
PI = r"C:\Users\kevin\AppData\Roaming\npm\pi.cmd"
MOD_EXT = r"C:\Users\kevin\.pi\agent\git\github.com\PathGuided\modulator\extensions\modulator.ts"
MOD_SKILLS = r"C:\Users\kevin\.pi\agent\git\github.com\PathGuided\modulator\pi-skills"
MODEL = "local/qwen3-coder-30b"

ALL_TASKS = ["events", "ledger", "paths", "ledger2", "repo", "longctx",
             "repo2", "perf", "graph", "intervals"]
TASK_TIMEOUT = {"longctx": 300}
DEFAULT_TIMEOUT = 210

COMMON = ("Read README.md. Use Python standard library only. Work only in this "
          "directory; no network, installations, other agents, or outside files. "
          "Do not modify test_public.py or README.md. Keep edits incremental. ")
ONE_SHOT = COMMON + ("Repair solution.py to satisfy every requirement. Run public "
                     "tests and audit edge cases. Finish with a brief summary.")
LONGCTX_PROMPT = ("Read README.md. legacy.py in this directory is a large generated module of "
                  "helpers. Exactly one function, reconcile_batch, is wrong and the rest must "
                  "keep their exact source. Use grep and read to find it, fix only that function, "
                  "run the public tests, audit the cases the public tests do not cover, and "
                  "finish with a brief summary.")
TREATMENT_SYSTEM = (
    "Build rules for this task (harness layer, in addition to README.md): "
    "(1) Requirement->test checklist: before your first production edit, write "
    "REQUIREMENTS.md in the project root mapping every requirement in README.md to a "
    "concrete check that would fail if that requirement were missing. "
    "(2) Mutation check: add a focused test file of your own (for example tests_extra.py, "
    "runnable with `python tests_extra.py`) that passes on your repaired code and FAILS on "
    "the original starter code; verify both directions (temporarily restore the starter in a "
    "copy or edit, confirm the test fails) before finishing. "
    "Run python test_public.py and finish with a one-line summary."
)


def _load(name, path, register=True):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    if register:
        sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(SRC))
sys.path.insert(0, str(NEW))
staged = _load("staged_tasks_20260922", SRC / "staged_tasks_20260922.py")
l2 = _load("l2_battery", NEW / "new_tasks_20261008.py")
repo_m = _load("repo_battery", NEW / "new_tasks_repo.py")
repo2_m = _load("repo2_battery", NEW / "new_tasks_repo2.py")
longctx_m = _load("longctx_battery", NEW / "new_tasks_longctx.py")
perf_m = _load("perf_battery", NEW / "new_tasks_perf.py")


def starter_files(task):
    """The frozen starter workspace files, as {name: text}."""
    if task in staged.TASKS:
        t = staged.TASKS[task]
        return {"README.md": t["spec"], "solution.py": t["code"], "test_public.py": t["public"]}
    if task == "ledger2":
        t = l2.TASKS["ledger2"]
        return {"README.md": t["spec"], "solution.py": t["code"], "test_public.py": t["public"]}
    if task == "repo":
        import new_tasks_repo as m
        files = dict(m.FILES)
        return {"README.md": files["README.md"], "solution.py": files["solution.py"],
                "test_public.py": files["test_public.py"], "varint.py": files["varint.py"],
                "store.py": files["store.py"]}
    if task == "repo2":
        import new_tasks_repo2 as m
        files = dict(m.FILES)
        return {"README.md": files["README.md"], "solution.py": files["solution.py"],
                "test_public.py": files["test_public.py"], "codec.py": files["codec.py"],
                "frames.py": files["frames.py"], "registry.py": files["registry.py"]}
    if task == "perf":
        import new_tasks_perf as m
        files = dict(m.FILES)
        return {"README.md": files["README.md"], "solution.py": files["solution.py"],
                "test_public.py": files["test_public.py"]}
    if task == "longctx":
        return {"README.md": longctx_m.SPEC, "solution.py": longctx_m.SHIM,
                "test_public.py": longctx_m.PUBLIC,
                "legacy.py": longctx_m.module_source(buggy=True)}
    raise KeyError(task)


def materialize(task, work):
    work = Path(work)
    rmtree(work)
    work.mkdir(parents=True)
    files = starter_files(task)
    for name, text in files.items():
        (work / name).write_text(text, encoding="utf-8")
    (work / "spec.md").write_text(files["README.md"], encoding="utf-8")
    subprocess.run(["git", "init", "-q", "."], cwd=work, check=True)
    subprocess.run(["git", "add", "-A"], cwd=work, check=True)
    subprocess.run(["git", "-c", "user.email=ab@local", "-c", "user.name=ab",
                    "commit", "-qm", "starter"], cwd=work, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def evaluate(task, work):
    work = Path(work)
    sol = work / "solution.py"
    if task in ("graph", "intervals", "ledger", "events", "paths"):
        return staged.evaluate(task, sol)
    if task == "ledger2":
        return l2.evaluate("ledger2", sol)
    if task == "repo":
        return repo_m.evaluate_repo(work)
    if task == "repo2":
        return repo2_m.evaluate_repo2(work)
    if task == "longctx":
        return longctx_m.evaluate_longctx(work)
    if task == "perf":
        return perf_m.evaluate_perf(work)
    raise KeyError(task)


def rmtree(path):
    """Remove a tree on Windows even when git marked files read-only."""
    path = Path(path)
    if not path.exists():
        return
    def onerror(func, p, exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except Exception:
            pass
    shutil.rmtree(path, onerror=onerror)


def read_metrics():
    raw = urllib.request.urlopen(SERVER + "/metrics", timeout=10).read().decode("utf-8")
    out = {}
    for line in raw.splitlines():
        if line.startswith("llamacpp:"):
            parts = line.split(" ", 1)
            if len(parts) == 2:
                try:
                    out[parts[0]] = float(parts[1])
                except ValueError:
                    pass
    return out


def _run(cmd, cwd, timeout):
    t0 = time.monotonic()
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         env=os.environ.copy())
    try:
        out, err = p.communicate(timeout=timeout)
        return p.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace"), time.monotonic() - t0
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            out, err = p.communicate(timeout=10)
        except Exception:
            out, err = b"", b""
        return None, out.decode("utf-8", "replace"), err.decode("utf-8", "replace"), time.monotonic() - t0


def parse_pi_jsonl(text):
    assistant = 0
    tools = {}
    usage = {"input": 0, "output": 0, "cacheRead": 0}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        t = ev.get("type")
        if t == "message_end":
            m = ev.get("message", {})
            if m.get("role") == "assistant":
                assistant += 1
                u = m.get("usage") or {}
                usage["input"] += int(u.get("input") or 0)
                usage["output"] += int(u.get("output") or 0)
                usage["cacheRead"] += int(u.get("cacheRead") or 0)
        elif t == "tool_execution_start":
            n = ev.get("toolName")
            tools[n] = tools.get(n, 0) + 1
    return assistant, tools, usage


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def grade(task, work, toggles, timeout=180):
    work = Path(work)
    starter = starter_files(task)
    # restore frozen test_public.py and README.md so a modified test cannot pass
    tampered = []
    for name in ("test_public.py", "README.md"):
        p = work / name
        cur = p.read_text(encoding="utf-8", errors="replace") if p.exists() else None
        if cur != starter[name]:
            tampered.append(name)
            p.write_text(starter[name], encoding="utf-8")
    solution_path = work / "solution.py"
    solution_sha = sha256_file(solution_path) if solution_path.exists() else None
    starter_sha = hashlib.sha256(starter["solution.py"].encode("utf-8")).hexdigest()
    rec = {"tampered": tampered, "solution_sha256": solution_sha,
           "changed_solution": solution_sha != starter_sha}
    try:
        res = evaluate(task, work)
        rec.update({"checks_passed": res["passed"], "checks_total": res["total"]})
    except Exception as exc:
        rec.update({"checks_passed": 0, "checks_total": 0, "evaluate_error": str(exc)[:300]})
    rec["evaluator_ok"] = (rec.get("checks_total", 0) > 0 and
                           rec.get("checks_passed") == rec.get("checks_total"))
    # ---- mutation check: candidate tests pass on repaired code, fail on starter
    added_tests = sorted(p.name for p in work.glob("*.py")
                         if p.name not in starter and ("test" in p.name.lower()))
    cand_pub_rc, _, _, _ = _run([sys.executable, "test_public.py"], work, 60)
    scratch = work.parent / (work.name + "-mutation")
    rmtree(scratch)
    shutil.copytree(work, scratch)
    for name, text in starter.items():
        (scratch / name).write_text(text, encoding="utf-8")
    start_pub_rc, _, _, _ = _run([sys.executable, "test_public.py"], scratch, 60)
    rec["public_test_rc_candidate"] = cand_pub_rc
    rec["public_test_rc_starter"] = start_pub_rc
    rec["public_test_catches_starter"] = (cand_pub_rc == 0 and start_pub_rc not in (0, None))
    agent_mutation_ok = False
    agent_mutation_detail = {}
    for name in added_tests:
        c_rc, _, _, _ = _run([sys.executable, name], work, 60)
        s_rc, _, _, _ = _run([sys.executable, name], scratch, 60)
        agent_mutation_detail[name] = {"candidate_rc": c_rc, "starter_rc": s_rc}
        if c_rc == 0 and s_rc not in (0, None):
            agent_mutation_ok = True
    rec["added_test_files"] = added_tests
    rec["agent_test_mutation"] = agent_mutation_detail
    rec["mutation_check_ok"] = bool(agent_mutation_ok or rec["public_test_catches_starter"])
    rec["mutation_check_agent_tests"] = agent_mutation_ok
    # ---- requirement->test checklist
    cl = work / "REQUIREMENTS.md"
    lines = []
    if cl.exists():
        lines = [ln.strip() for ln in cl.read_text(encoding="utf-8", errors="replace").splitlines()
                 if ln.strip()]
    rec["checklist_lines"] = len(lines)
    rec["requirement_test_checklist_ok"] = bool(len(lines) >= 3 and
                                                 any(("test" in ln.lower() or "assert" in ln.lower() or
                                                      "check" in ln.lower() or "python" in ln.lower())
                                                     for ln in lines))
    # ---- verified
    rec["verified"] = bool(rec["evaluator_ok"])
    if toggles.get("mutation_check") or toggles.get("requirement_test_checklist"):
        v = rec["evaluator_ok"]
        if toggles.get("mutation_check"):
            v = v and rec["mutation_check_ok"]
        if toggles.get("requirement_test_checklist"):
            v = v and rec["requirement_test_checklist_ok"]
        rec["verified_with_toggles"] = bool(v)
    else:
        rec["verified_with_toggles"] = bool(rec["evaluator_ok"])
    rmtree(scratch)
    return rec


def run_arm(task, arm, workroot, out_path):
    toggles = {"mutation_check": arm == "modulator",
               "requirement_test_checklist": arm == "modulator"}
    work = Path(workroot) / task / arm
    rmtree(work)
    work.parent.mkdir(parents=True, exist_ok=True)
    materialize(task, work)
    prompt = LONGCTX_PROMPT if task == "longctx" else ONE_SHOT
    if arm == "plain":
        cmd = [PI, "--mode", "json", "--no-session", "--no-extensions", "--no-skills",
               "--no-context-files", "--approve", "--model", MODEL,
               "--tools", "+grep,+find,+ls", prompt]
        env_extra = {"MODULATOR_USER_CONFIG": ""}
    else:
        cmd = [PI, "--mode", "json", "--no-session", "--no-extensions",
               "-e", MOD_EXT, "--no-skills", "--skill", MOD_SKILLS,
               "--no-context-files", "--approve",
               "--modulator-role", "build", "--modulator-spec", "spec.md",
               "--append-system-prompt", TREATMENT_SYSTEM,
               "--model", MODEL, "--tools", "+grep,+find,+ls", prompt]
        env_extra = {"MODULATOR_USER_CONFIG": "", "PI_MODULATOR_PRESERVE_TOOLS": "1"}
    before = read_metrics()
    t0 = time.monotonic()
    old_env = {k: os.environ.get(k) for k in env_extra}
    os.environ.update(env_extra)
    try:
        rc, out, err, wall = _run(cmd, work, TASK_TIMEOUT.get(task, DEFAULT_TIMEOUT))
    finally:
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    after = read_metrics()
    def delta(k):
        return after.get(k, 0.0) - before.get(k, 0.0)
    pt, pc, pd = delta("llamacpp:prompt_tokens_total"), delta("llamacpp:prompt_tokens_cached_total"), delta("llamacpp:tokens_predicted_total")
    assistant, tools, usage = parse_pi_jsonl(out)
    (Path(workroot) / task).mkdir(parents=True, exist_ok=True)
    (Path(workroot) / task / (arm + ".stderr.txt")).write_text(err[-20000:], encoding="utf-8")
    (Path(workroot) / task / (arm + ".jsonl.txt")).write_text(out[-500000:], encoding="utf-8")
    rec = {"task": task, "arm": arm, "done": True,
           "wall_s": round(wall, 2), "exit_code": rc, "timed_out": rc is None,
           "tokens": int(pt + pc + pd), "prompt_tokens": int(pt),
           "cached_prompt_tokens": int(pc), "predicted_tokens": int(pd),
           "tokens_main_input": usage["input"], "tokens_main_output": usage["output"],
           "tokens_main_cache_read": usage["cacheRead"],
           "assistant_turns": assistant, "tool_calls": tools, "tools_total": sum(tools.values()),
           "toggles": toggles}
    g = grade(task, work, toggles)
    rec.update(g)
    rec["stderr_tail"] = err[-1200:]
    rec["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(out_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    print("  %-10s %-9s verified=%-5s ev=%s/%s tok=%d wall=%.1fs rc=%s mut=%s cl=%s" % (
        task, arm, rec["verified"], rec.get("checks_passed"), rec.get("checks_total"),
        rec["tokens"], rec["wall_s"], rc, rec["mutation_check_ok"],
        rec["requirement_test_checklist_ok"]), flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", default="all")
    ap.add_argument("--arms", default="plain,modulator")
    ap.add_argument("--workroot", default=str(WORKROOT))
    ap.add_argument("--out", default=str(Path(__file__).with_name("runs.jsonl")))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    tasks = ALL_TASKS if args.tasks == "all" else [t.strip() for t in args.tasks.split(",")]
    arms = [a.strip() for a in args.arms.split(",")]
    done = set()
    if os.path.exists(args.out) and not args.force:
        for line in open(args.out, encoding="utf-8"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("done"):
                done.add((r["task"], r["arm"]))
    for i, task in enumerate(tasks):
        order = arms if i % 2 == 0 else list(reversed(arms))
        for arm in order:
            if (task, arm) in done:
                print("skip", task, arm)
                continue
            run_arm(task, arm, args.workroot, args.out)


if __name__ == "__main__":
    main()
