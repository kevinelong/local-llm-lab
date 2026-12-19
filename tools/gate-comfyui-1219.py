#!/usr/bin/env python3
"""Gate for comfyui-v0-49-3-and-18584-18583-declaration.

Fails at base because DECLARATION-TEMPLATE.md does not carry the new 12-19 ComfyUI readbacks.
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
    "v0.49.3",
    "404",
    "#18562",
    "#18584",
    "#18583",
]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing: %s" % ", ".join(missing))
    sys.exit(1)
if "Conv3d" not in text and "MiniMax3" not in text:
    print("gate: FAIL - does not record the #18584/#18583 content")
    sys.exit(1)
print("gate: OK - ComfyUI v0.49.3 404 and #18584/#18583 readbacks are present")
sys.exit(0)
