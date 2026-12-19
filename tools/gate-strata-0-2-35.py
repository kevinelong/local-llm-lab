#!/usr/bin/env python3
"""Gate for strata-0-2-35-bump-declaration.

Fails at base because DECLARATION-TEMPLATE.md carries no v0.2.35 release declaration.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")
if not os.path.isfile(path):
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing")
    sys.exit(1)
text = open(path, encoding="utf-8").read()
required = [
    "0.2.35",
    "0.1.85",
    "strata-nemochonk",
    "sequence 160",
    "13:39:46Z",
    "#10194",
    "#10186",
    "#10210",
    "#10174",
    "#10203",
    "#10195",
    "#10225",
    "#10226",
    "#10201",
    "#10307",
    "#8076",
]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing: %s" % ", ".join(missing))
    sys.exit(1)
if "0.1.84" not in text or "Qwen4" not in text:
    print("gate: FAIL - does not state that the NVIDIA Qwen4 engine stays 0.1.84")
    sys.exit(1)
print("gate: OK - Strata 0.2.35 release declaration and readbacks are present")
sys.exit(0)
