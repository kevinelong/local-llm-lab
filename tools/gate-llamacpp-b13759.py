#!/usr/bin/env python3
"""Gate for row the-llamacpp-gate-names-b13759-and-its-readbacks.

Fails at base because DECLARATION-TEMPLATE.md still names the 2026-12-19
llama.cpp gate (b13516 / b13515) rather than the 2026-12-28 gate.

The row spec asks for b13759 (commit fb64e154a6, 16:03:08Z, 36 assets, #35585)
and, refreshed against the live API at claim time, the newest tag b13762
(5b90097e94, 21:49:10Z, #35686), the tag-only / absent tags and the master
ahead count.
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
    # row-named release object
    "b13759",
    "fb64e154a6",
    "16:03:08Z",
    "36 assets",
    "#35585",
    # refreshed newest tag at claim time (~22:00Z 12-28)
    "b13762",
    "5b90097e94",
    "21:49:10Z",
    "#35686",
    # tag-only / zero-asset / absent tags
    "b13755",
    "b13761",
    "e87e6459b5",
    "#35548",
    "b13760",
    "#34310",
    "b13750",
    "b13746",
    "b13756",
    "b13757",
    # post-scan release that touches our --cpu-moe path
    "b13758",
    "#33248",
    "--moe-cache-host-mib",
    # master ahead count
    "ahead 12",
    "b66ba09334",
    # open readbacks named by the acceptance
    "#36124",
    "#36127",
    "#36076",
    "#36108",
    "#35898",
    "#36083",
    "#35361",
    "#33975",
    "#32458",
]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing: %s" % ", ".join(missing))
    sys.exit(1)
if "tag-only" not in text.lower() and "tag only" not in text.lower():
    print("gate: FAIL - does not state that a tag is tag-only (b13761 / b13755 at the scan)")
    sys.exit(1)
if "0 assets" not in text.lower():
    print("gate: FAIL - does not state that b13760 has 0 assets")
    sys.exit(1)
if "master" not in text.lower():
    print("gate: FAIL - does not state the master ahead count")
    sys.exit(1)
if "absent" not in text.lower() and "does not exist" not in text.lower():
    print("gate: FAIL - does not state that b13750/b13746 are absent (and b13756/b13757 with them)")
    sys.exit(1)
print("gate: OK - llama.cpp gate names b13762 newest / b13759 release and the required readbacks")
sys.exit(0)
