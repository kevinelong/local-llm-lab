#!/usr/bin/env python3
"""Gate for the-arxiv-and-harness-papers-1231.

Fails at base because docs/evidence/the-arxiv-and-harness-papers-1231.md
does not exist.

Checks that the evidence file records the 12-31 arXiv/HN/Google Photos block:
  - arXiv 2612.47240 Dory2.0 4B, 2612.48743 GGUFlash, 2612.48839 InvariKV,
    2612.47438 SignoffBench, 2612.47719 silent tool failures (plus 2612.47715);
  - HN 51130858 (batch-invariant serving, arXiv 2612.41668), 51130214 (LastKV,
    basalt #5659) and 51131794;
  - Google Photos cross-checks 292, 285, 287 and 296 (sidecars re-read);
  - the readback date, the claim-time corrections (51131794 63 -> 98 points;
    llama.cpp #32766 is an open draft PR; Strata #11173 closed 19:35:47Z), the
    three section headings, and that nothing was downloaded or run.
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
detail = [
    # extra papers and cross-refs
    "2612.47715", "2612.41668", "lastkv", "5659", "zefan-cai/lastkv",
    # key numbers read from the abstracts
    "43.3", "58.6", "1.78x", "2.96", "1.29", "1.59-1.68x", "8-10x",
    "38 and 47", "45%", "6%", "44%",
    # HN states / corrections
    "98 pts", "63 -> 98", "24 top-level", "1 pt", "2 pts",
    # Dory2.0 engine status correction
    "32766", "draft pr", "11173", "closed", "19:35:47z",
    # Google Photos cross-checks
    "292", "285", "287", "296", "sidecar",
    # readback provenance and no-download statement
    "claim-time", "2026-12-31", "no download", "0 b",
]
missing = [d for d in need + detail if d.lower() not in low]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

for heading in ("## arxiv", "## hacker news", "## google photos"):
    if heading not in low:
        missing.append(heading)
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

print("gate: OK - 12-31 arXiv/HN/GP papers recorded with readbacks and corrections")
sys.exit(0)
