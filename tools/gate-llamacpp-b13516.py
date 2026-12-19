#!/usr/bin/env python3
"""Gate for the-llamacpp-gate-names-b13516-and-its-readbacks.

Fails at base because DECLARATION-TEMPLATE.md still names the 2026-12-14/17 llama.cpp gate.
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
    "b13516",
    "b13515",
    "14:25:25Z",
    "8f3abefc73",
    "#35218",
    "#35211",
    "#35154",
    "#35226",
    "#35206",
    "#35215",
    "#35219",
    "#35145",
    "#35056",
    "#34276",
    "#26460",
    "ahead 2",
]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing: %s" % ", ".join(missing))
    sys.exit(1)
if "tag-only" not in text.lower() and "tag only" not in text.lower():
    print("gate: FAIL - does not state that b13516 is tag-only")
    sys.exit(1)
if "release object" not in text.lower():
    print("gate: FAIL - does not state that b13515 is the newest release object")
    sys.exit(1)
if "master" not in text.lower():
    print("gate: FAIL - does not state the master ahead count")
    sys.exit(1)
print("gate: OK - llama.cpp gate names b13516/b13515 and the required readbacks")
sys.exit(0)
