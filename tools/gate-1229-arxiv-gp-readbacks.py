#!/usr/bin/env python3
"""Gate for arxiv-and-gp-crosschecks-for-1229.

Fails at base because docs/evidence/arxiv-gp-readbacks-2026-12-29.md does not exist.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence", "arxiv-gp-readbacks-2026-12-29.md")
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/arxiv-gp-readbacks-2026-12-29.md is missing")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
need = ["2612.41716", "2612.44250", "2612.41823", "2612.42290", "2612.43567",
        "2612.43858", "51103021", "51095366", "51088806", "51101985",
        "221", "229", "#12231", "#18735", "#18736"]
missing = [n for n in need if n not in text]
if missing:
    print("gate: FAIL - missing: %s" % ", ".join(missing))
    sys.exit(1)
low = text.lower()
for word in ("jcode", "linroex", "solo or spawn", "dspine2", "noted not checked"):
    if word not in low:
        print("gate: FAIL - evidence must name %r" % word)
        sys.exit(1)
print("gate: OK - arXiv, HN and GP cross-checks recorded")
sys.exit(0)
