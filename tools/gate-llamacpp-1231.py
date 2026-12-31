#!/usr/bin/env python3
"""Gate for gate-llamacpp-newest-tag-and-its-readbacks.

Fails at base because docs/evidence/gate-llamacpp-newest-tag-and-its-readbacks.md
does not exist (and DECLARATION-TEMPLATE.md still names the b13810 gate).

Requires:
  - the evidence file exists and names a llama.cpp build gate no older than
    b13876 (the newest release tag at queue time, 35 assets, 2026-12-31T18:47:34Z)
    with "claim-time refresh", the v1.3.0 release (2026-12-31T14:33:09Z, #36418,
    bump carried by b13865), the 12-31 tag/release map for b13833-b13876
    (34 tags, 34 release objects), that no download was taken, and the
    readbacks/VOIDs from NEWS-2026-12-31.md section 13;
  - DECLARATION-TEMPLATE.md names the same newest tag as the build gate and
    marks b13810 as superseded.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence",
                  "gate-llamacpp-newest-tag-and-its-readbacks.md")
DECL = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")


def fail(msg):
    print("gate: FAIL - %s" % msg)
    sys.exit(1)


if not os.path.isfile(EV):
    fail("docs/evidence/gate-llamacpp-newest-tag-and-its-readbacks.md is missing")
text = open(EV, encoding="utf-8").read()
dtext = open(DECL, encoding="utf-8").read() if os.path.isfile(DECL) else ""
low = text.lower()

need = [
    "claim-time refresh", "b13863", "b13833", "b13876", "v1.3.0", "#36418",
    "2026-12-31t18:47:34z", "35 assets", "2026-12-31t14:33:09z",
    "34 tags", "34 release objects", "tag-only", "no download",
    "#36267", "#35929", "#35853", "#36325", "#36345", "#36351",
    "#36375", "#36415", "#36342", "#36379", "#36378", "#36376",
    "#36365", "#36366", "#36368", "#36410", "#36330", "#36331", "#36409",
]
missing = [n for n in need if n.lower() not in low]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

tags = [int(m) for m in re.findall(r"\bb(\d{5})\b", low)]
if not tags:
    fail("evidence names no bNNNNN tag")
newest = max(tags)
if newest < 13876:
    fail("newest tag named in evidence is b%d, older than b13876" % newest)

decl_low = dtext.lower()
if ("b%d" % newest) not in decl_low:
    fail("DECLARATION-TEMPLATE.md does not name b%d as the build gate" % newest)
if "b13810" in decl_low and ("supersed" not in decl_low):
    fail("DECLARATION-TEMPLATE.md still names b13810 without saying it is superseded")

print("gate: OK - llama.cpp build gate names b%d and its readbacks" % newest)
sys.exit(0)
