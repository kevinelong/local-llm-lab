#!/usr/bin/env python3
"""Gate for colibri-v2-5-0-probe.

Fails at base because docs/evidence/colibri-v2-5-0-probe.md does not exist.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence", "colibri-v2-5-0-probe.md")
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/colibri-v2-5-0-probe.md is missing")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
need = ["2.5.0", "95", "NemoChonk", "Hy4-Flash", "Ergo 1.1T", "Qwen3-ASR",
        "unsigned", "assets"]
missing = [n for n in need if n.lower() not in text.lower()]
if missing:
    print("gate: FAIL - missing: %s" % ", ".join(missing))
    sys.exit(1)
low = text.lower()
if "gate" not in low:
    print("gate: FAIL - evidence must state the gate decision (installed / not installed and why)")
    sys.exit(1)
if "download" not in low:
    print("gate: FAIL - evidence must state whether anything was downloaded and its size vs free disk")
    sys.exit(1)
print("gate: OK - Colibri v2.5.0 probe recorded")
sys.exit(0)
