#!/usr/bin/env python3
"""task_factory.py - turn candidate acceptance commands into rehearsed tasks, or refuse them by name.

The task set's claim is that every entry names a repository, a file and a command that actually runs there. That is
easy to write and easy to get wrong, so this tool does the boring part: for each candidate it checks the repo, the
file and the executable, then **runs the acceptance with a timeout** and records the exit code, the wall time and the
exact command in the task. A candidate that fails, hangs or cannot resolve is refused with the reason, never written.

Usage
  python tools/task_factory.py --candidates tasks/_candidates.json [--timeout 60] [--dry]
  python tools/task_factory.py --selftest

Candidate file: a JSON list of {"id","title","repo","task","acceptance","why"} where acceptance is an argv list.
Tasks are written to tasks/<id>.json, and an existing id is never overwritten (the factory is additive).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS = os.path.join(ROOT, "tasks")


def resolve(argv, repo):
    """The first token must exist as a file or on PATH; 'python' maps to this interpreter for the run."""
    exe = argv[0]
    run = list(argv)
    if exe.lower() in ("python", "python3"):
        run[0] = sys.executable
        return run, None
    if os.path.isabs(exe) or os.sep in exe:
        if not os.path.exists(exe):
            return run, f"executable missing: {exe}"
        return run, None
    if shutil.which(exe) is None:
        return run, f"executable not on PATH: {exe}"
    return run, None


def rehearse(c, timeout):
    repo = c["repo"]
    if not os.path.isdir(repo):
        return None, f"repo missing: {repo}"
    task_file = os.path.join(repo, c["task"].replace("/", os.sep))
    if not os.path.exists(task_file):
        return None, f"task file missing: {c['task']}"
    run, why = resolve(c["acceptance"], repo)
    if why:
        return None, why
    started = time.time()
    try:
        p = subprocess.run(run, cwd=repo, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f"TIMEOUT after {timeout}s"
    except FileNotFoundError as e:
        return None, f"could not start: {e}"
    seconds = round(time.time() - started, 2)
    if p.returncode != 0:
        tail = (p.stdout + p.stderr).strip().splitlines()[-1:] or [""]
        return None, f"exit {p.returncode}: {tail[0][:160]}"
    return {"when": time.strftime("%Y-%m-%d"), "exit": p.returncode, "seconds": seconds,
            "command": c["acceptance"]}, None


def make_task(c, rehearsal):
    return {
        "id": c["id"],
        "title": c["title"],
        "repo": c["repo"],
        "task": c["task"],
        "acceptance": " ".join(c["acceptance"]),
        "why": c["why"],
        "rehearsed": rehearsal,
    }


# The checker declares its range at 10..15 (check-task-set.py). The factory may not grow the set past it: a bigger
# set needs that range changed on purpose, with the power argument written down - not a factory quietly appending.
CAP = 15


def existing_set():
    ids, pairs = set(), set()
    for name in os.listdir(TASKS):
        if not name.endswith(".json"):
            continue
        tid = name[:-5]
        ids.add(tid)
        try:
            d = json.load(open(os.path.join(TASKS, name), encoding="utf-8"))
        except Exception:
            continue
        pairs.add((str(d.get("repo", "")).lower(), " ".join(str(d.get("acceptance", "")).split())))
    return ids, pairs


def run_factory(cands, timeout, dry):
    made, refused = [], []
    ids, pairs = existing_set()
    for c in cands:
        dest = os.path.join(TASKS, c["id"] + ".json")
        if c["id"] in ids or os.path.exists(dest):
            refused.append((c["id"], "already exists (the factory is additive)"))
            continue
        key = (c["repo"].lower(), " ".join(" ".join(c["acceptance"]).split()))
        if key in pairs:
            refused.append((c["id"], "duplicate: same repository and acceptance as an existing task"))
            print(f"REFUSED {c['id']:34} duplicate of an existing repo+command", flush=True)
            continue
        if len(ids) + len(made) >= CAP:
            refused.append((c["id"], f"set is at its declared cap ({CAP}); a larger set means changing the checker's "
                                     "declared range on purpose, not growing it from here"))
            print(f"REFUSED {c['id']:34} cap {CAP} reached", flush=True)
            continue
        rehearsal, why = rehearse(c, timeout)
        if why:
            refused.append((c["id"], why))
            print(f"REFUSED {c['id']:34} {why}", flush=True)
            continue
        if not dry:
            with open(dest, "w", encoding="utf-8", newline="\n") as f:
                json.dump(make_task(c, rehearsal), f, indent=1)
                f.write("\n")
        made.append((c["id"], rehearsal["seconds"]))
        pairs.add(key)
        print(f"OK      {c['id']:34} {rehearsal['seconds']:6.2f}s  {' '.join(c['acceptance'])}", flush=True)
    return made, refused


STUB_OK = "import sys; sys.exit(0)"
STUB_BAD = "import sys; sys.exit(3)"


def selftest():
    tmp = tempfile.mkdtemp(prefix="task-factory-selftest-")
    repo = os.path.join(tmp, "repo")
    os.makedirs(repo)
    open(os.path.join(repo, "README.md"), "w").write("x")
    ok_py = os.path.join(tmp, "ok.py")
    bad_py = os.path.join(tmp, "bad.py")
    open(ok_py, "w").write(STUB_OK)
    open(bad_py, "w").write(STUB_BAD)
    ok = True

    cands = [
        {"id": "good", "title": "t", "repo": repo, "task": "README.md", "acceptance": [sys.executable, ok_py], "why": "w"},
        {"id": "bad", "title": "t", "repo": repo, "task": "README.md", "acceptance": [sys.executable, bad_py], "why": "w"},
        {"id": "norepo", "title": "t", "repo": os.path.join(tmp, "nope"), "task": "README.md",
         "acceptance": [sys.executable, ok_py], "why": "w"},
        {"id": "nofile", "title": "t", "repo": repo, "task": "MISSING.md", "acceptance": [sys.executable, ok_py], "why": "w"},
        {"id": "noexe", "title": "t", "repo": repo, "task": "README.md", "acceptance": ["definitely-not-a-real-exe-xyz"], "why": "w"},
    ]
    global TASKS
    old_tasks, TASKS = TASKS, os.path.join(tmp, "tasks")
    os.makedirs(TASKS)
    made, refused = run_factory(cands, 20, dry=False)
    if [m[0] for m in made] != ["good"]:
        print("SELFTEST FAIL: a non-good candidate was written", file=sys.stderr)
        ok = False
    if {r[0] for r in refused} != {"bad", "norepo", "nofile", "noexe"}:
        print(f"SELFTEST FAIL: refusals {refused}", file=sys.stderr)
        ok = False
    task = json.load(open(os.path.join(tmp, "tasks", "good.json"), encoding="utf-8"))
    if not all(k in task for k in ("id", "repo", "task", "acceptance", "why", "rehearsed")):
        print("SELFTEST FAIL: the written task lacks a field", file=sys.stderr)
        ok = False
    if not (isinstance(task["rehearsed"]["seconds"], (int, float)) and task["rehearsed"]["exit"] == 0):
        print("SELFTEST FAIL: the rehearsal was not recorded", file=sys.stderr)
        ok = False
    # an existing id is never overwritten
    made2, refused2 = run_factory([cands[0]], 20, dry=False)
    if made2 or not any("already exists" in r[1] for r in refused2):
        print("SELFTEST FAIL: the factory overwrote an existing task", file=sys.stderr)
        ok = False
    # a duplicate repo+command is refused even under a new id
    dup = dict(cands[0]); dup["id"] = "good-again"
    made3, refused3 = run_factory([dup], 20, dry=False)
    if made3 or not any("duplicate" in r[1] for r in refused3):
        print("SELFTEST FAIL: a duplicate repo+command was accepted", file=sys.stderr)
        ok = False
    TASKS = old_tasks  # only now, after every check that must see the temp set
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: green candidate written with its rehearsal, four refusals by name, no overwrite" if ok
          else "SELFTEST FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates")
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.candidates:
        print("need --candidates <file> (or --selftest)", file=sys.stderr)
        return 2
    cands = json.load(open(a.candidates, encoding="utf-8"))
    made, refused = run_factory(cands, a.timeout, a.dry)
    print(f"\nfactory: {len(made)} written, {len(refused)} refused{' (dry)' if a.dry else ''}")
    return 0 if made and not refused else (0 if made else 1)


if __name__ == "__main__":
    sys.exit(main())
