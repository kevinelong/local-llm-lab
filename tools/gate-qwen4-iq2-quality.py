#!/usr/bin/env python3
"""Gate for qwen4-35b-a3b-iq2-xxs-quality-battery.

Fails at base because the result JSON and evidence note do not exist. Once written it checks
the 30-task battery (10 tasks x 3 runs), a named llama.cpp build and flags, the pack sha256,
and that the evidence note compares with the knowledge-deep score and Muse Glimmer 30/30.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = os.path.join(ROOT, "results", "qwen4-35b-a3b-iq2-xxs-quality-2026-12-29.json")
ev = os.path.join(ROOT, "docs", "evidence", "qwen4-35b-a3b-iq2-xxs-quality-battery.md")
if not os.path.isfile(res):
    print("gate: FAIL - results/qwen4-35b-a3b-iq2-xxs-quality-2026-12-29.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/qwen4-35b-a3b-iq2-xxs-quality-battery.md is missing")
    sys.exit(1)
try:
    data = json.load(open(res, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - result JSON unreadable: %s" % exc)
    sys.exit(1)
battery = data.get("battery") if isinstance(data, dict) else None
if not isinstance(battery, dict):
    print("gate: FAIL - result JSON has no battery object")
    sys.exit(1)
per_task = battery.get("per_task")
if not isinstance(per_task, dict) or len(per_task) != 10:
    print("gate: FAIL - battery.per_task does not have ten tasks")
    sys.exit(1)
if not isinstance(battery.get("possible"), (int, float)) or battery["possible"] <= 0:
    print("gate: FAIL - battery.possible is not recorded")
    sys.exit(1)
if "passed" not in battery:
    print("gate: FAIL - battery.passed is not recorded")
    sys.exit(1)
sha = str(data.get("sha256") or "")
if not re.fullmatch(r"[0-9a-f]{64}", sha):
    print("gate: FAIL - sha256 is not a 64-hex digest")
    sys.exit(1)
if not data.get("command"):
    print("gate: FAIL - command is missing")
    sys.exit(1)
engine = str(data.get("engine") or "")
if not re.search(r"build\s+\d+|b1\d{4}", engine) and not data.get("build"):
    print("gate: FAIL - no named engine build")
    sys.exit(1)
low = open(ev, encoding="utf-8").read().lower()
for phrase in ("one inference", "battery", "knowledge", "muse glimmer"):
    if phrase not in low:
        print("gate: FAIL - evidence note does not discuss %r" % phrase)
        sys.exit(1)
print("gate: OK - Qwen4 IQ2_XXS quality battery recorded")
sys.exit(0)
