#!/usr/bin/env python3
"""gate.py - one command that judges this lab, and a JSON report that names what failed.

The lab's checks exist but are scattered across a dozen selftests, a docs gate, a task set and a cost ledger. A
worker - human or agent - should not have to remember which ones matter, and "I ran the tests" is not evidence. This
runs them all in a declared order, records each one's exit code and wall time, writes `gate-report.json`, and exits
non-zero if any required check failed.

Design notes that matter:
  * every check is an argv list (no shell), so a check cannot smuggle quoting;
  * a check that exceeds its timeout counts as FAILED with the reason in the report - a hang is a failure, not a skip;
  * `--quick` runs only the checks that are seconds long (everything except the task set's real execution);
  * `--selftest` proves the runner reports a failure as a failure, because a gate nobody has watched fail is
    indistinguishable from one that cannot.

Usage
  python tools/gate.py                     # everything, writes gate-report.json
  python tools/gate.py --quick             # seconds-long checks only
  python tools/gate.py --json out.json     # report somewhere else
  python tools/gate.py --selftest          # prove it fails when a check fails
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable

# name, argv, timeout seconds, required
CHECKS = [
    ("docs",            [PY, "tools/check-docs.py", "--root", "."], 120, True),
    ("docs-selftest",   [PY, "tools/check-docs.py", "--selftest"], 120, True),
    ("taskset-dry",     [PY, "tools/check-task-set.py", "--dry"], 300, True),
    ("task-costs",      [PY, "tools/task-costs.py", "--selftest"], 120, True),
    ("task-factory",    [PY, "tools/task_factory.py", "--selftest"], 180, True),
    ("harness-swap",    [PY, "tools/harness_swap.py", "--selftest"], 180, True),
    ("repeats",         [PY, "instruments/repeats.py", "--selftest"], 120, True),
    ("repeats-bench",   [PY, "instruments/repeats_bench.py", "--selftest"], 180, True),
    ("repeats-grid",    [PY, "instruments/repeats_grid.py", "--selftest"], 180, True),
    ("tune-flags",      [PY, "instruments/tune_flags.py", "--selftest"], 300, True),
    ("kld",             [PY, "instruments/kld_compare.py", "--selftest"], 120, True),
    ("gradient-probe",  [PY, "tools/gradient-probe.py", "--selftest"], 120, True),
    ("instrument-cap",  [PY, "instruments/knowledge-deep-mirror/knowledge_deep.py", "--cap-selftest"], 120, True),
]


def run_check(name, argv, timeout, cwd):
    started = time.time()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        seconds = time.time() - started
        tail = (p.stdout + p.stderr).strip().splitlines()[-3:]
        return {"name": name, "exit": p.returncode, "seconds": round(seconds, 2),
                "ok": p.returncode == 0, "tail": tail}
    except subprocess.TimeoutExpired:
        return {"name": name, "exit": None, "seconds": round(time.time() - started, 2),
                "ok": False, "tail": [f"TIMEOUT after {timeout}s - a hang is a failure, not a skip"]}
    except FileNotFoundError as e:
        return {"name": name, "exit": None, "seconds": round(time.time() - started, 2),
                "ok": False, "tail": [f"MISSING: {e}"]}


def run_all(checks, cwd, only=None):
    results = []
    for name, argv, timeout, required in checks:
        if only and name not in only:
            continue
        r = run_check(name, argv, timeout, cwd)
        r["required"] = required
        results.append(r)
        mark = "ok  " if r["ok"] else "FAIL"
        print(f"{mark} {name:16} {r['seconds']:7.2f}s  " + ("" if r["ok"] else " | ".join(r["tail"])[:200]),
              flush=True)
    ok = all(r["ok"] for r in results if r["required"])
    return {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "repo": cwd, "ok": ok, "results": results}


STUB_PASS = "import sys; print('stub ok'); sys.exit(0)"
STUB_FAIL = "import sys; print('stub failed on purpose'); sys.exit(1)"


def selftest():
    tmp = tempfile.mkdtemp(prefix="gate-selftest-")
    good = os.path.join(tmp, "good.py")
    bad = os.path.join(tmp, "bad.py")
    open(good, "w").write(STUB_PASS)
    open(bad, "w").write(STUB_FAIL)
    ok = True

    checks = [("pass", [PY, good], 10, True), ("fail", [PY, bad], 10, True)]
    r = run_all(checks, tmp, only=None)
    if r["ok"] is not False:
        print("SELFTEST FAIL: a failing required check did not make the gate fail", file=sys.stderr)
        ok = False
    if not any(x["name"] == "fail" and x["ok"] is False and x["exit"] == 1 for x in r["results"]):
        print("SELFTEST FAIL: the failing check was not recorded with its exit code", file=sys.stderr)
        ok = False
    if not any(x["name"] == "pass" and x["ok"] is True for x in r["results"]):
        print("SELFTEST FAIL: the passing check was not recorded", file=sys.stderr)
        ok = False

    # a hang is a failure, not a skip
    slow = os.path.join(tmp, "slow.py")
    open(slow, "w").write("import time; time.sleep(30)")
    r2 = run_all([("hang", [PY, slow], 1, True)], tmp)
    if r2["ok"] is not False or not any("TIMEOUT" in t for x in r2["results"] for t in x["tail"]):
        print("SELFTEST FAIL: a timeout was not recorded as a failure", file=sys.stderr)
        ok = False

    # a missing command is a failure with a name, not a crash
    r3 = run_all([("missing", [os.path.join(tmp, "nope.py")], 5, True)], tmp)
    if r3["ok"] is not False or not any("MISSING" in t for x in r3["results"] for t in x["tail"]):
        print("SELFTEST FAIL: a missing executable was not reported by name", file=sys.stderr)
        ok = False

    # --only runs only what it is told
    r4 = run_all(checks, tmp, only={"pass"})
    if [x["name"] for x in r4["results"]] != ["pass"]:
        print("SELFTEST FAIL: --only did not restrict the checks", file=sys.stderr)
        ok = False

    # the report is JSON-able and carries seconds and exit codes
    blob = json.dumps(r)
    if '"seconds"' not in blob or '"exit"' not in blob:
        print("SELFTEST FAIL: the report lacks seconds/exit", file=sys.stderr)
        ok = False

    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: pass recorded, failure fails the gate, hang=FAIL, missing=MISSING, --only works" if ok
          else "SELFTEST FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="skip checks whose timeout marks them as slow")
    ap.add_argument("--only", default="", help="comma-separated check names")
    ap.add_argument("--json", default=os.path.join(ROOT, "gate-report.json"))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    checks = [c for c in CHECKS if not (a.quick and c[2] > 120)]
    only = {s.strip() for s in a.only.split(",") if s.strip()} if a.only else None
    if only:
        unknown = only - {c[0] for c in CHECKS}
        if unknown:
            print(f"--only names a check that does not exist: {sorted(unknown)}; have {[c[0] for c in CHECKS]}",
                  file=sys.stderr)
            return 2
    report = run_all(checks, ROOT, only=only)
    with open(a.json, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=1)
        f.write("\n")
    failed = [r["name"] for r in report["results"] if not r["ok"]]
    print(f"gate: {'PASS' if report['ok'] else 'FAIL'} - {len(report['results'])} check(s), "
          f"{'none failed' if not failed else 'failed: ' + ', '.join(failed)} -> {a.json}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
