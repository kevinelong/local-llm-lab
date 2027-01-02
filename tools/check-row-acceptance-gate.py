#!/usr/bin/env python3
"""check-row-acceptance-gate.py - a row's first acceptance command must be a gate that fails at base.

The plan loop decides a row is claimable (released) only when the command its
acceptance names exits non-zero at the base commit. A row whose acceptance names
`python tools/check-docs.py --root .` exits 0 at base, so the loop refuses it and
bounces on it forever (measured 2027-01-02 09:01 on unsloth-fork-1226-1225-build-
and-two-runs: refused, nothing to fix, or the gate is wrong - the acceptance
command exits 0 at the base commit).

This checks one row by id:
  1. the row's acceptance opens with a `python <script> ... must exit 0` command;
  2. that script is a tools/*.py gate, not check-docs.py or check-rows.py (the
     two checkers that pass at base by design);
  3. the script exists at the base tree;
  4. running it from the repo root exits non-zero there - the gate can tell an
     unfixed base from a fixed branch.

Usage: python tools/check-row-acceptance-gate.py --row <row-id>
Exit 0 when the row names a base-failing gate; 1 with the reason otherwise.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKERS = ("check-docs.py", "check-rows.py")
FIRST_CMD = re.compile(r"^(python3?)\s+(\S+)(.*?)\s+must exit 0", re.IGNORECASE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--row", required=True)
    args = ap.parse_args()
    row_path = os.path.join(ROOT, "docs", "rows", args.row + ".json")
    if not os.path.isfile(row_path):
        print("check-row-acceptance-gate: FAIL - %s is missing" % row_path)
        return 1
    row = json.load(open(row_path, encoding="utf-8"))
    acceptance = str(row.get("acceptance", "")).strip()
    first = acceptance.split(";")[0].strip()
    m = FIRST_CMD.match(first)
    if not m:
        print("check-row-acceptance-gate: FAIL - %s acceptance does not open with a "
              "'python <script> ... must exit 0' command: %r" % (args.row, first[:120]))
        return 1
    script = m.group(2).replace("\\", "/")
    rest = (m.group(3) or "").strip()
    if not (script.startswith("tools/") and script.endswith(".py")):
        print("check-row-acceptance-gate: FAIL - %s names %r, not a tools/*.py gate"
              % (args.row, script))
        return 1
    if os.path.basename(script) in CHECKERS:
        print("check-row-acceptance-gate: FAIL - %s names %s, which passes at base; "
              "the loop refuses a row whose gate cannot tell fixed from unfixed"
              % (args.row, os.path.basename(script)))
        return 1
    full = os.path.join(ROOT, script)
    if not os.path.isfile(full):
        print("check-row-acceptance-gate: FAIL - %s names %s, which does not exist"
              % (args.row, script))
        return 1
    cmd = [sys.executable, full] + (rest.split() if rest else [])
    try:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        print("check-row-acceptance-gate: FAIL - %s timed out after 120 s" % script)
        return 1
    if proc.returncode == 0:
        print("check-row-acceptance-gate: FAIL - %s exits 0 at base, so preflight would "
              "refuse %s" % (script, args.row))
        return 1
    tail = (proc.stdout or proc.stderr or "").strip().splitlines()
    last = tail[-1] if tail else "(no output)"
    print("check-row-acceptance-gate: OK - %s names %s, which exits %d at base: %s"
          % (args.row, script, proc.returncode, last[:200]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
