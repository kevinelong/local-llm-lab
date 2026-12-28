#!/usr/bin/env python3
"""Gate for nemochonk-nano-95b-a7b-uncensored-iq2-xxs-quality-battery.

Fails at base because the result JSON and evidence note do not exist. Once written it checks
that both arms (uncensored and base) carry the 30-task battery (10 tasks x 3 runs), a named
llama.cpp build and flags, and the pack sha256; and that the evidence note records the
one-inference rule and the comparison.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = os.path.join(ROOT, "results", "nemochonk-nano-quality-2026-12-29.json")
ev = os.path.join(ROOT, "docs", "evidence", "nemochonk-nano-95b-a7b-uncensored-iq2-xxs-quality-battery.md")
if not os.path.isfile(res):
    print("gate: FAIL - results/nemochonk-nano-quality-2026-12-29.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/nemochonk-nano-95b-a7b-uncensored-iq2-xxs-quality-battery.md is missing")
    sys.exit(1)
try:
    data = json.load(open(res, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - result JSON unreadable: %s" % exc)
    sys.exit(1)
arms = data.get("arms") if isinstance(data, dict) else None
if not isinstance(arms, dict):
    print("gate: FAIL - result JSON has no arms object")
    sys.exit(1)
for name in ("uncensored", "base"):
    arm = arms.get(name)
    if not isinstance(arm, dict):
        print("gate: FAIL - arms.%s is missing" % name)
        sys.exit(1)
    battery = arm.get("battery")
    if not isinstance(battery, dict):
        print("gate: FAIL - arms.%s.battery is not an object" % name)
        sys.exit(1)
    per_task = battery.get("per_task")
    if not isinstance(per_task, dict) or len(per_task) != 10:
        print("gate: FAIL - arms.%s.battery.per_task does not have ten tasks" % name)
        sys.exit(1)
    if not isinstance(battery.get("possible"), (int, float)) or battery["possible"] <= 0:
        print("gate: FAIL - arms.%s.battery.possible is not recorded" % name)
        sys.exit(1)
    if "passed" not in battery:
        print("gate: FAIL - arms.%s.battery.passed is not recorded" % name)
        sys.exit(1)
    for key in ("sha256", "command"):
        if not arm.get(key):
            print("gate: FAIL - arms.%s.%s is missing" % (name, key))
            sys.exit(1)
    if not re.fullmatch(r"[0-9a-f]{64}", str(arm["sha256"])):
        print("gate: FAIL - arms.%s.sha256 is not a 64-hex digest" % name)
        sys.exit(1)
engine = str(data.get("engine") or "")
if not re.search(r"build\s+\d+|b1\d{4}", engine) and not data.get("build"):
    print("gate: FAIL - no named engine build")
    sys.exit(1)
low = open(ev, encoding="utf-8").read().lower()
for phrase in ("one inference", "battery", "uncensored", "base"):
    if phrase not in low:
        print("gate: FAIL - evidence note does not discuss %r" % phrase)
        sys.exit(1)
print("gate: OK - NemoChonk uncensored and base quality battery recorded")
sys.exit(0)
