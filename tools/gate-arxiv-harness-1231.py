#!/usr/bin/env python3
"""Gate for the-arxiv-and-harness-papers-1231.

Fails at base because docs/evidence/the-arxiv-and-harness-papers-1231.md
does not exist.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence", "the-arxiv-and-harness-papers-1231.md")


def fail(msg):
    print("gate: FAIL - %s" % msg)
    sys.exit(1)


if not os.path.isfile(EV):
    fail("docs/evidence/the-arxiv-and-harness-papers-1231.md is missing")
text = open(EV, encoding="utf-8").read()
low = text.lower()

need = [
    "2612.47240", "dory2.0", "2612.48743", "gguflash", "2612.48839",
    "invarikv", "2612.47438", "signoffbench", "2612.47719",
    "51130858", "51130214", "51131794",
]
missing = [n for n in need if n.lower() not in low]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

print("gate: OK - 12-31 arXiv/HN/GP papers recorded")
sys.exit(0)
