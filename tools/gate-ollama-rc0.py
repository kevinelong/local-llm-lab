#!/usr/bin/env python3
"""Gate for ollama-v0-40-25-rc0-declaration-and-readbacks.

Fails at base because DECLARATION-TEMPLATE.md does not carry the rc0 declaration.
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
    "v0.40.25-rc0",
    "v0.40.24",
    "#20689",
    "#20685",
    "#20686",
    "#20691",
]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing: %s" % ", ".join(missing))
    sys.exit(1)
if "b13494" not in text:
    print("gate: FAIL - does not state rc0's llama.cpp build b13494")
    sys.exit(1)
print("gate: OK - Ollama rc0 declaration and readbacks are present")
sys.exit(0)
