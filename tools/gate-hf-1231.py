#!/usr/bin/env python3
"""Gate for hf-atomicchat-card-move-and-sweep-clusters.

Fails at base because docs/evidence/hf-atomicchat-card-move-and-sweep-clusters.md
does not exist.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence",
                  "hf-atomicchat-card-move-and-sweep-clusters.md")
DECL = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")


def fail(msg):
    print("gate: FAIL - %s" % msg)
    sys.exit(1)


if not os.path.isfile(EV):
    fail("docs/evidence/hf-atomicchat-card-move-and-sweep-clusters.md is missing")
text = open(EV, encoding="utf-8").read()
dtext = open(DECL, encoding="utf-8").read() if os.path.isfile(DECL) else ""
low = text.lower()

need = [
    "atomicchat", "d6be179a3b6b", "8e0c58c2d6f9", "card", "qwen4",
    "muse-glimmer", "cluster", "no download",
]
missing = [n for n in need if n.lower() not in low]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

if "1,052,473,529,970" not in text and "1052473529970" not in text:
    fail("evidence does not record the unchanged 1,052,473,529,970 B total")
if "2026-12-31" not in dtext and "2026-12-31" not in text:
    fail("neither the evidence nor DECLARATION-TEMPLATE.md is dated 2026-12-31")

print("gate: OK - AtomicChat card move and sweep clusters recorded")
sys.exit(0)
