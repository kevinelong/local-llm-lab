#!/usr/bin/env python3
"""Gate for expert-cache-hit-and-ttft-readback.

Fails at base because docs/evidence/expert-cache-hit-and-ttft.md does not exist.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "docs", "evidence", "expert-cache-hit-and-ttft.md")
if not os.path.isfile(path):
    print("gate: FAIL - docs/evidence/expert-cache-hit-and-ttft.md is missing")
    sys.exit(1)
text = open(path, encoding="utf-8").read()
low = text.lower()
need = ["ttft", "p50", "expert"]
missing = [w for w in need if w not in low]
if missing:
    print("gate: FAIL - evidence does not cover: %s" % ", ".join(missing))
    sys.exit(1)
if not re.search(r"\d", text):
    print("gate: FAIL - evidence records no number")
    sys.exit(1)
if not re.search(r"(\.log|\.json|\.txt|results/|logs/)", text):
    print("gate: FAIL - evidence must name the file/log the numbers came from")
    sys.exit(1)
if not re.search(r"(not exposed|absent|missing|no [a-z ]*counter)", low):
    print("gate: FAIL - evidence must state which of the three is not exposed by this build when absent")
    sys.exit(1)
print("gate: OK - TTFT / p50 / expert-cache-hit readback recorded")
sys.exit(0)
