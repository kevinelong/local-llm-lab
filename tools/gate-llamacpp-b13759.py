#!/usr/bin/env python3
"""Gate for row the-llamacpp-gate-names-b13759-and-its-readbacks.

Fails at base because DECLARATION-TEMPLATE.md still names the 2026-12-14/17
llama.cpp gate (b13418) rather than the latest tag b13759 (2026-12-28T16:03:08Z).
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
    "b13759",
    "fb64e154a6",
    "16:03:08Z",
    "36 assets",
    "#35585",
    "b13755",
    "#36124",
    "#36127",
    "#36076",
    "#36108",
    "#35898",
    "#36083",
    "#35361",
    "#33975",
    "#32458",
]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing: %s" % ", ".join(missing))
    sys.exit(1)
if "tag-only" not in text.lower() and "tag only" not in text.lower():
    print("gate: FAIL - does not state that b13755 (or the newest tag-only one) is tag-only")
    sys.exit(1)
if "master" not in text.lower():
    print("gate: FAIL - does not state the master ahead count")
    sys.exit(1)
print("gate: OK - llama.cpp gate names b13759 and the required readbacks")
sys.exit(0)
