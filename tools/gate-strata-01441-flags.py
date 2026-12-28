#!/usr/bin/env python3
"""Gate for strata-0-1-44-1-flags-declaration.

Fails at base because docs/evidence/strata-0-1-44-1-flags.md does not exist.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "docs", "evidence", "strata-0-1-44-1-flags.md")
if not os.path.isfile(path):
    print("gate: FAIL - docs/evidence/strata-0-1-44-1-flags.md is missing")
    sys.exit(1)
text = open(path, encoding="utf-8").read()
flags = ["--spec", "--spec-min-p", "--adapt-every", "--adapt-sweep", "--adapt-decay",
         "--ctx-cache-auto", "--prefill-auto", "--kv-resident", "--vram-reserve-mib",
         "--aux-cpus", "STRATA_ADAPT_OVERLAP"]
missing = [f for f in flags if f not in text]
if missing:
    print("gate: FAIL - evidence does not name: %s" % ", ".join(missing))
    sys.exit(1)
low = text.lower()
for word in ("declared", "not"):
    if word not in low:
        print("gate: FAIL - evidence must state per-flag declared / not declared status")
        sys.exit(1)
if "053" not in text:
    print("gate: FAIL - evidence must cite source 053 (photos-posts/053.md)")
    sys.exit(1)
if "sm_120" not in text and "16 GB" not in text:
    print("gate: FAIL - evidence must record the source 053 platform (sm_120 / 16 GB RTX 5080)")
    sys.exit(1)
print("gate: OK - Strata 0.1.44.1 flag declaration status recorded")
sys.exit(0)
