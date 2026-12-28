#!/usr/bin/env python3
"""Gate for qwen3-8-flash-next-quant-ladder-q2-q3-q4.

Fails at base because results/qwen3.8-quant-ladder-2026-12-28.json does not exist.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "qwen3.8-quant-ladder-2026-12-28.json")
if not os.path.isfile(path):
    print("gate: FAIL - results/qwen3.8-quant-ladder-2026-12-28.json is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - not JSON: %s" % exc)
    sys.exit(1)
if not isinstance(data, dict):
    print("gate: FAIL - result is not a JSON object")
    sys.exit(1)
arms = data.get("arms")
if not isinstance(arms, dict):
    print("gate: FAIL - result has no 'arms' object")
    sys.exit(1)
for arm in ("q3", "q4"):
    a = arms.get(arm)
    if not isinstance(a, dict):
        print("gate: FAIL - arms.%s is missing" % arm)
        sys.exit(1)
    if not isinstance(a.get("n"), int) or a["n"] < 3:
        print("gate: FAIL - arms.%s.n must be >= 3" % arm)
        sys.exit(1)
    if not isinstance(a.get("score"), (int, float)):
        print("gate: FAIL - arms.%s.score must be numeric" % arm)
        sys.exit(1)
verdict = data.get("verdict")
if not isinstance(verdict, str) or "99" not in verdict:
    print("gate: FAIL - 'verdict' must state a judgement on the Q3 ~99% of Q4 claim")
    sys.exit(1)
if not (data.get("pack") or data.get("model")):
    print("gate: FAIL - result must name the pack/model")
    sys.exit(1)
print("gate: OK - Qwen3.8-Flash-Next quant ladder measured (q3/q4 n>=3, verdict on the 99% claim)")
sys.exit(0)
