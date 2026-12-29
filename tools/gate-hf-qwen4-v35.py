#!/usr/bin/env python3
"""Gate for hf-qwen4-v3-5-and-xylolabs-row.

Fails at base because docs/evidence/hf-qwen4-v35-and-xylolabs.md does not exist.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence", "hf-qwen4-v35-and-xylolabs.md")
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/hf-qwen4-v35-and-xylolabs.md is missing")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
need = ["e1bd2361e113", "61e125a455", "28b8dd1b17c4", "0af6be4973",
        "18.17", "20.32", "IQ3_M", "IQ4_XS", "#12233", "#12236",
        "555", "v3.5"]
missing = [n for n in need if n not in text]
if missing:
    print("gate: FAIL - missing: %s" % ", ".join(missing))
    sys.exit(1)
low = text.lower()
if "readme-only" not in low:
    print("gate: FAIL - evidence must state Unsloth e1bd2361e113 is a README-only move")
    sys.exit(1)
if "import" not in low:
    print("gate: FAIL - evidence must state the Strata import block (#12233/#12236)")
    sys.exit(1)
print("gate: OK - Qwen4 v3.5 and Xylolabs revision row recorded")
sys.exit(0)
