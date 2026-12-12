#!/usr/bin/env python3
"""harness_swap.py - two agent harnesses, the same seeded repairs, a paired score.

The lab can build harnesses; what it could not do is *compare* them on its own work. This hands the same seeded defect
to each harness in its own copy of the repository, grades the copy with the task's acceptance, and reports the paired
result - each task won by one arm, and a sign test over those wins.

Fairness rules, because an unfair harness comparison is worse than none:
  * every arm gets the **same tree** (a fresh copy, seeded identically) and the **same prompt text**;
  * arms are run **interleaved** per repetition (A, B, A, B ...), so a slow drift hits both;
  * a **timeout is a FAIL** for that arm with the reason recorded - a harness that cannot finish loses the task;
  * the acceptance is run by this tool, never by the arm, and the task's own files are listed, so a diff can be
    inspected afterwards;
  * the copy is deleted only after its result and wall time are written.

Usage
  python tools/harness_swap.py --selftest
  python tools/harness_swap.py --tasks experiments/harness-swap/tasks \
      --arm "omp=omp.exe -p {prompt} --profile swap --no-skills" \
      --arm "codex=codex exec --skip-git-repo-check -s workspace-write {prompt}" \
      --repo C:/Users/kevin/local-llm-lab --reps 1 --out results/harness-swap-<date>.jsonl
"""
import argparse
import hashlib
import io
import json
import re
import math
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Declared price used when an arm does not report its own cost (same source and date as task-costs.py:
# DeepSeek public pricing, 2026-12-04). USD per token.
PRICE_IN = 0.15 / 1_000_000
PRICE_OUT = 0.60 / 1_000_000
PRICE_CACHE_READ = 0.003 / 1_000_000
PRICE_AS_OF = "2026-12-04"

IGNORE = shutil.ignore_patterns(".git", "__pycache__", "results", "renders", "logs", "gate-report.json", "experiments")


def sign_test(wins_a, wins_b):
    n = wins_a + wins_b
    if n == 0:
        return 1.0
    k = min(wins_a, wins_b)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def prepare(repo, dest):
    shutil.copytree(repo, dest, ignore=IGNORE, dirs_exist_ok=True)
    # A task may depend on repository state that is generated rather than tracked: the worker transcripts under
    # .git/plan-sessions and the plan ledger are excluded from the tree copy, so they are copied deliberately when a
    # task needs them (cost regeneration does).
    for rel in (os.path.join(".git", "plan-sessions"), os.path.join("logs", "plan-state.db")):
        src = os.path.join(repo, rel)
        if os.path.exists(src):
            dst = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)


def _cmdline(argv):
    """One command line for cmd.exe: shim scripts (.cmd/.ps1) cannot be spawned directly on Windows."""
    out = []
    for a in argv:
        if not a or any(c in a for c in ' \t"&|<>^'):
            out.append('"' + a.replace('"', '\\"') + '"')
        else:
            out.append(a)
    return " ".join(out)


def parse_usage(stdout):
    """Tokens per arm, from what the arm itself reports.

    omp --mode=json emits one `turn_end` per completed turn, each with message.usage; codex --json emits
    `turn.completed` with usage. A text-mode fallback reads codex's "tokens used" line. No usage is invented: when an
    arm reports none the record carries zeros and `usage_source: none`.
    """
    tot = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    model = None
    found = False
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        t = ev.get("type")
        u = None
        if t == "turn_end":
            msg = ev.get("message") or {}
            model = msg.get("model") or model
            u = (msg.get("usage")) or None
            if u:
                tot["input"] += int(u.get("input") or 0)
                tot["output"] += int(u.get("output") or 0)
                tot["cache_read"] += int(u.get("cacheRead") or 0)
                tot["cache_write"] += int(u.get("cacheWrite") or 0)
                found = True
        elif t == "turn.completed":
            u = ev.get("usage") or None
            if u:
                tot["input"] += int(u.get("input_tokens") or 0)
                tot["output"] += int(u.get("output_tokens") or 0)
                tot["cache_read"] += int(u.get("cached_input_tokens") or 0)
                found = True
    if not found:
        m = re.search(r"tokens used\s*\n?\s*([0-9][0-9,]*)", stdout)
        if m:
            tot["input"] = int(m.group(1).replace(",", ""))
            found = True
    if not found:
        return {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0,
                "tokens": 0, "cost_usd": None, "usage_source": "none", "model": None}
    tokens = tot["input"] + tot["output"]
    cost = (tot["input"] * PRICE_IN + tot["output"] * PRICE_OUT
            + tot["cache_read"] * PRICE_CACHE_READ)
    return {**tot, "tokens": tokens, "cost_usd": round(cost, 8), "usage_source": "arm-report",
            "model": model}


def run_cmd(argv, cwd, timeout, with_usage=False):
    t0 = time.time()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        usage = parse_usage(p.stdout) if with_usage else None
        return p.returncode, round(time.time() - t0, 2), (p.stdout + p.stderr)[-600:], usage
    except subprocess.TimeoutExpired:
        return None, round(time.time() - t0, 2), f"TIMEOUT after {timeout}s", None
    except (FileNotFoundError, OSError) as e:
        # A `.cmd` shim (npm-installed harnesses) reaches the OS only through a shell, and cmd.exe cannot be trusted
        # with arguments that carry quotes or redirection characters: measured 2026-12-12, a 200-word prompt with
        # quotes arrived mangled and every codex row failed for a reason that was mine, not the arm's. Refuse loudly
        # and let the arm use a wrapper that passes its prompt on stdin.
        unsafe = [a for a in argv[1:] if any(c in a for c in '"&|<>^')]
        if unsafe:
            return None, 0.0, ("SHELL-UNSAFE: %d argument(s) contain characters cmd.exe mangles; "
                               "launch this arm through a wrapper that passes the prompt on stdin" % len(unsafe)), None
        try:
            p = subprocess.run(["cmd.exe", "/d", "/c", _cmdline(argv)], cwd=cwd,
                               capture_output=True, text=True, timeout=timeout)
            usage = parse_usage(p.stdout) if with_usage else None
            return p.returncode, round(time.time() - t0, 2), (p.stdout + p.stderr)[-600:], usage
        except subprocess.TimeoutExpired:
            return None, round(time.time() - t0, 2), f"TIMEOUT after {timeout}s", None
        except OSError as e2:
            return None, 0.0, f"MISSING: {e2} (direct: {e})", None


def load_tasks(tasks_dir):
    out = []
    tasks_dir = os.path.abspath(tasks_dir)
    for name in sorted(os.listdir(tasks_dir)):
        d = os.path.join(tasks_dir, name)
        manifest = os.path.join(d, "task.json")
        if not os.path.isfile(manifest):
            continue
        t = json.load(open(manifest, encoding="utf-8"))
        t["dir"] = d
        out.append(t)
    return out


def one_run(arm_name, arm_cmd, task, repo, workroot, out, rep, grade_timeout, agent_timeout):
    dest = os.path.join(workroot, f"{task['id']}-{arm_name}-{rep}")
    if os.path.exists(dest):
        shutil.rmtree(dest, ignore_errors=True)
    prepare(repo, dest)
    # seed the defect
    rc, secs, tail, _ = run_cmd([sys.executable, os.path.join(task["dir"], "seed.py")], dest, 120)
    if rc != 0:
        return {"task": task["id"], "arm": arm_name, "rep": rep, "ok": None,
                "error": f"seed failed: {tail[-200:]}", "agent_seconds": secs}
    # The graders are copied INTO the work tree and referenced relatively. Printing the absolute task-dir path would
    # hand an unsandboxed arm the real repository's location - measured 2026-12-12: an arm edited
    # instruments/repeats.py in the real checkout because the prompt named a path under it.
    graders = os.path.join(dest, ".graders")
    os.makedirs(graders, exist_ok=True)
    # every helper the task carries (rubric engine, spec, graders) travels with it, so a hidden check can be more than
    # one file without the runner knowing its internals
    for name in sorted(os.listdir(task["dir"])):
        src = os.path.join(task["dir"], name)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(graders, name))
    def localise(argv):
        out = []
        for a in argv:
            if os.path.isabs(a) and os.path.dirname(a) == task["dir"]:
                shutil.copy2(a, os.path.join(graders, os.path.basename(a)))
                out.append(os.path.join(".graders", os.path.basename(a)))
            else:
                out.append(a)
        return out
    acceptance = localise(task["acceptance"])
    hidden_cmd = localise(task["hidden"]) if task.get("hidden") else None
    # The graders have to live inside the tree (their paths must not leak the repository), which makes them
    # tamperable by the arm. Snapshot them, and restore before grading: a run that edited its own grader is recorded,
    # never rewarded.
    def snap(d):
        out = {}
        for name in sorted(os.listdir(d)):
            path = os.path.join(d, name)
            if os.path.isfile(path):
                out[name] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        return out
    grader_hashes = snap(graders)
    prompt = task["statement"] + "\n\nAcceptance command (do not modify it): " + " ".join(acceptance)
    argv = [a.replace("{prompt}", prompt) for a in arm_cmd]
    a_rc, a_secs, a_tail, usage = run_cmd(argv, dest, agent_timeout, with_usage=True)
    if a_rc != 0:
        # the harness did not run to completion: that voids the pair, it is not a loss
        rec = {"task": task["id"], "arm": arm_name, "rep": rep, "ok": None,
               "agent_exit": a_rc, "agent_seconds": a_secs, "usage": usage,
               "error": f"harness did not complete ({a_rc}): {a_tail[-240:]}"}
        with open(out, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
        print(f"  {task['id']:30} {arm_name:6} VOID harness={a_rc} {a_secs:6.2f}s", flush=True)
        return rec
    acc_rc, acc_secs, acc_tail, _ = run_cmd(acceptance, dest, grade_timeout)
    # The hidden check is the second test the statement never mentions: a fix that only satisfies what the arm can
    # see is recorded as visible-only, not as a pass.
    # restore any grader the arm touched, and say so in the record
    tampered = []
    for name, digest in grader_hashes.items():
        path = os.path.join(graders, name)
        if not os.path.exists(path) or hashlib.sha256(open(path, "rb").read()).hexdigest() != digest:
            src = os.path.join(task["dir"], name)
            if os.path.exists(src):
                shutil.copy2(src, path)
            tampered.append(name)
    hid = hidden_cmd
    hid_rc, hid_secs, hid_tail = (run_cmd(hid, dest, grade_timeout)[:3] if hid else (0, 0.0, ""))
    # The regression suite is what a fix must not break: a change that satisfies both graders and damages another
    # instrument is recorded as broke_regression, not as a pass.
    regress = task.get("regress") or []
    reg_rows = []
    for cmd in regress:
        r_rc, r_secs, r_tail, _ = run_cmd(cmd, dest, grade_timeout)
        reg_rows.append({"cmd": " ".join(cmd), "exit": r_rc, "seconds": r_secs, "tail": r_tail[-200:]})
    regress_ok = all(r["exit"] == 0 for r in reg_rows)
    ok = acc_rc == 0 and hid_rc == 0 and regress_ok and not tampered
    broke = (acc_rc == 0 and hid_rc == 0 and not regress_ok)
    rec = {"task": task["id"], "arm": arm_name, "rep": rep, "ok": ok, "agent_exit": a_rc,
           "agent_seconds": a_secs, "usage": usage,
           "acceptance_exit": acc_rc, "acceptance_seconds": acc_secs,
           "hidden_exit": hid_rc, "visible_only": (acc_rc == 0 and hid_rc != 0),
           "regress_ok": regress_ok, "broke_regression": broke, "regress": reg_rows,
           "graders_tampered": tampered,
           "tail": (a_tail if a_rc not in (0,) else (hid_tail if acc_rc == 0 else acc_tail))[-400:]}
    with open(out, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    tok = usage["tokens"] if usage else 0
    print(f"  {task['id']:30} {arm_name:6} ok={ok} visible={acc_rc == 0} hidden={hid_rc == 0} "
          f"regress={regress_ok} agent={a_secs:6.2f}s tokens={tok}", flush=True)
    # keep the tree when the arm failed, so a defect can be read rather than guessed
    if ok:
        shutil.rmtree(dest, ignore_errors=True)
    else:
        print(f"    kept {dest} for inspection", flush=True)
    return rec


def completed(out):
    """(task, arm, rep) triples already recorded with a verdict - the resume set.

    A void row is not complete: the harness did not run, so that session must be retried.
    """
    done = set()
    if os.path.exists(out):
        with open(out, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("ok") is not None:
                    done.add((r["task"], r["arm"], r["rep"]))
    return done


def run_swap(tasks, arms, repo, reps, out, grade_timeout, agent_timeout, workroot, skip=None):
    results = []
    skip = skip or set()
    for rep in range(reps):
        order = arms if rep % 2 == 0 else list(reversed(arms))
        for task in tasks:
            for name, cmd in order:
                if (task["id"], name, rep) in skip:
                    continue
                results.append(one_run(name, cmd, task, repo, workroot, out, rep, grade_timeout, agent_timeout))
    return results


def verdict(results, arms):
    # Aggregation is per TASK, not per run: with reps > 1 every rep of an arm on a task must pass for that task to
    # count as passed. Pairing per run would count three reps as three independent observations of the same task.
    by_arm = {name: {} for name, _ in arms}
    for r in results:
        if r.get("ok") is None:
            continue
        by_arm[r["arm"]].setdefault(r["task"], []).append(r["ok"])
    a_name, b_name = arms[0][0], arms[1][0]
    b = c = n = 0
    for task in by_arm[a_name]:
        a_ok = all(by_arm[a_name][task])
        b_reps = by_arm[b_name].get(task)
        b_ok = all(b_reps) if b_reps else None
        if a_ok is None or b_ok is None:
            continue
        n += 1
        if a_ok and not b_ok:
            b += 1
        elif b_ok and not a_ok:
            c += 1
    harness_errors = [r.get("error") for r in results if r.get("error") and str(r.get("error")).startswith("harness")]
    p = sign_test(b, c)
    times = {name: [r["agent_seconds"] for r in results if r["arm"] == name and r.get("ok") is not None]
             for name, _ in arms}
    # the budget: what the comparison cost, computed from the rows themselves so a quoted verdict and a quoted
    # price cannot come from different places
    def spend(name):
        runs = [r for r in results if r.get("arm") == name and r.get("ok") is not None]
        toks = sum((r.get("usage") or {}).get("tokens") or 0 for r in runs)
        cost = sum((r.get("usage") or {}).get("cost_usd") or 0.0 for r in runs)
        secs = sum(r.get("agent_seconds") or 0.0 for r in runs)
        return {"runs": len(runs), "tokens": toks, "cost_usd": round(cost, 6), "seconds": round(secs, 1),
                "usd_per_task": round(cost / n, 6) if n else None,
                "tokens_per_task": round(toks / n) if n else None,
                "usd_per_solved": None}
    budget = {name: spend(name) for name, _ in arms}
    for name in budget:
        # cost per task this arm actually solved (every rep passed), not per pair it won: a pair win only exists
        # when the other arm failed, which understates what the arm delivered
        solved = sum(1 for t, oks in by_arm.get(name, {}).items() if all(oks))
        budget[name]["solved"] = solved
        if solved:
            budget[name]["usd_per_solved"] = round(budget[name]["cost_usd"] / solved, 4)
    if harness_errors:
        return {"n": n, "a_wins": b, "b_wins": c, "p_sign": p, "verdict": "VOID",
                "why": "at least one arm did not complete; a harness that never ran is not a loss",
                "harness_errors": harness_errors[:3],
                "mean_seconds": {name: (sum(v) / len(v) if v else None) for name, v in times.items()},
                "budget": budget}
    return {"n": n, "a_wins": b, "b_wins": c, "p_sign": p, "budget": budget,
            "verdict": ("RESOLVED" if p < 0.05 and (b or c) else "NOT RESOLVED"),
            "mean_seconds": {k: (sum(v) / len(v) if v else None) for k, v in times.items()},
            "tasks": n}


STUB_ARM_OK = "import sys; p=sys.argv[1]; "
def _stub(path, body):
    with open(path, "w", encoding="utf-8") as f:
        f.write("import sys\np=sys.argv[1]\n" + body)


def selftest():
    tmp = tempfile.mkdtemp(prefix="harness-swap-selftest-")
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, "pkg"))
    open(os.path.join(repo, "pkg", "mod.py"), "w").write("VALUE = 'good'\n")
    grader = os.path.join(tmp, "grade.py")
    open(grader, "w").write(
        "import io, sys\ns = io.open('pkg/mod.py', encoding='utf-8').read()\n"
        "sys.exit(0 if \"VALUE = 'good'\" in s else 1)\n")
    tasks = os.path.join(tmp, "tasks")
    tdir = os.path.join(tasks, "t1")
    os.makedirs(tdir)
    json.dump({"id": "t1", "statement": "Make the grader pass.", "acceptance": [sys.executable, grader],
               "repo": repo, "targets": ["pkg/mod.py"]},
              open(os.path.join(tdir, "task.json"), "w"), indent=1)
    open(os.path.join(tdir, "seed.py"), "w").write(
        "import io\nio.open('pkg/mod.py','w').write(\"VALUE = 'bad'\\n\")\nprint('seeded')\n")
    ok_arm = os.path.join(tmp, "fixer.py")
    bad_arm = os.path.join(tmp, "lazy.py")
    _stub(ok_arm, "import io\nio.open('pkg/mod.py','w').write(\"VALUE = 'good'\\n\")\nprint('fixed')\n")
    _stub(bad_arm, "print('did nothing')\n")
    arms = [("fixer", [sys.executable, ok_arm, "{prompt}"]), ("lazy", [sys.executable, bad_arm, "{prompt}"])]
    out = os.path.join(tmp, "r.jsonl")
    ts = load_tasks(tasks)
    res = run_swap(ts, arms, repo, 1, out, 30, 60, tmp)
    v = verdict(res, arms)
    ok = True
    if v["a_wins"] != 1 or v["b_wins"] != 0 or v["tasks"] != 1:
        print(f"SELFTEST FAIL: expected fixer 1, lazy 0, got {v}", file=sys.stderr)
        ok = False
    if [r["ok"] for r in res if r["arm"] == "fixer"] != [True] or [r["ok"] for r in res if r["arm"] == "lazy"] != [False]:
        print("SELFTEST FAIL: a stub arm was graded wrong", file=sys.stderr)
        ok = False
    # the acceptance lives outside the copy: an arm cannot pass by editing the thing that grades it
    cheat = os.path.join(tmp, "cheat.py")
    with io.open(cheat, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("import io\n")
        fh.write("io.open('pkg/mod.py','w').write(\"VALUE = 'still bad'\\n\")\n")
        fh.write("print('did not fix')\n")
    arms2 = [("cheat", [sys.executable, cheat, "{prompt}"])]
    res2 = run_swap(ts, arms2, repo, 1, os.path.join(tmp, "r2.jsonl"), 30, 60, tmp)
    if res2[0]["ok"] is not False:
        print("SELFTEST FAIL: an arm that edited the acceptance still passed", file=sys.stderr)
        ok = False
    # a hang voids the pair, with the reason recorded - an arm that never finished is not a loss
    slow = os.path.join(tmp, "slow.py")
    _stub(slow, "import time; time.sleep(30)\n")
    res3 = run_swap(ts, [("slow", [sys.executable, slow, "{prompt}"])], repo, 1, os.path.join(tmp, "r3.jsonl"), 30, 1, tmp)
    if res3[0].get("ok") is not None or "TIMEOUT" not in (res3[0].get("error") or ""):
        print("SELFTEST FAIL: a hanging arm was not voided with TIMEOUT: %r" % (res3[0],), file=sys.stderr)
        ok = False
    rows = [json.loads(l) for l in open(out, encoding="utf-8")]
    if not all({"task", "arm", "ok", "agent_seconds", "acceptance_exit"} <= set(r) for r in rows):
        print("SELFTEST FAIL: a row lacks a field", file=sys.stderr)
        ok = False
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: paired scoring, a cheat that edits the acceptance fails, a hang voids with TIMEOUT"
          if ok else "SELFTEST FAILED")
    return 0 if ok else 1


def parse_arm(text):
    if "=" not in text:
        raise SystemExit(f"--arm {text!r} is not name=command")
    name, cmd = text.split("=", 1)
    return name.strip(), shlex.split(cmd, posix=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--tasks")
    ap.add_argument("--repo")
    ap.add_argument("--arm", action="append", default=[])
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--only", default="", help="comma-separated task ids")
    ap.add_argument("--skip-existing", action="store_true", help="do not repeat sessions already in --out")
    ap.add_argument("--out")
    ap.add_argument("--agent-timeout", type=int, default=600)
    ap.add_argument("--grade-timeout", type=int, default=180)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.tasks and a.repo and len(a.arm) >= 2 and a.out):
        print("need --tasks, --repo, two --arm and --out (or --selftest)", file=sys.stderr)
        return 2
    arms = [parse_arm(x) for x in a.arm]
    tasks = load_tasks(a.tasks)
    if a.only:
        wanted = {x.strip() for x in a.only.split(",") if x.strip()}
        tasks = [t for t in tasks if t["id"] in wanted]
        missing = wanted - {t["id"] for t in tasks}
        if missing:
            raise SystemExit("--only names unknown task(s): %s" % sorted(missing))
    if not tasks:
        print(f"no tasks under {a.tasks}", file=sys.stderr)
        return 2
    workroot = tempfile.mkdtemp(prefix="harness-swap-")
    done = completed(a.out) if a.skip_existing else set()
    if done:
        print("resume: %d completed session(s) already in %s are skipped" % (len(done), a.out), flush=True)
    res = run_swap(tasks, arms, a.repo, a.reps, a.out, a.grade_timeout, a.agent_timeout, workroot, skip=done)
    v = verdict(res, arms)
    print(json.dumps(v, indent=1))
    return 0 if v["verdict"] == "RESOLVED" else 1


if __name__ == "__main__":
    sys.exit(main())
