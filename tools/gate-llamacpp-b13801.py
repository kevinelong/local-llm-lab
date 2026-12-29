#!/usr/bin/env python3
"""Gate for the-llamacpp-gate-names-b13801-and-its-readbacks.

Fails at base because docs/evidence/the-llamacpp-gate-names-b13801-and-its-readbacks.md
does not exist. Requires the evidence and DECLARATION-TEMPLATE.md to name b13801, the
12-28/29 tag/release map, the readbacks/VOIDs and the claim-time refresh.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence",
                  "the-llamacpp-gate-names-b13801-and-its-readbacks.md")
decl = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/the-llamacpp-gate-names-b13801-and-its-readbacks.md is missing")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
dtext = open(decl, encoding="utf-8").read()
both = text + "\n" + dtext
need = ["b13801", "b13805", "b13806", "b13802", "b13804", "b13803",
        "b13789", "#35930", "#33248", "#34469", "#36076",
        "#36187", "#36188", "#36199", "#36124", "#36127", "#36108", "#36160",
        "b13761", "b13782", "b13758", "b13791", "#36012", "#36206", "#36163",
        "#36186", "#33411", "18 tags", "16 release", "tag-only", "master",
        "claim-time"]
missing = [n for n in need if n.lower() not in both.lower()]
if missing:
    print("gate: FAIL - missing in evidence/declaration: %s" % ", ".join(missing))
    sys.exit(1)
if "b13801" not in dtext:
    print("gate: FAIL - DECLARATION-TEMPLATE.md does not name build b13801")
    sys.exit(1)
if "VOID" not in text:
    print("gate: FAIL - evidence does not state the #35930 VOID lifted at b13789")
    sys.exit(1)
if "assets" not in text.lower():
    print("gate: FAIL - evidence does not record the b13801 asset count")
    sys.exit(1)
if "b13805" not in dtext or "b13806" not in dtext:
    print("gate: FAIL - DECLARATION-TEMPLATE.md does not record the claim-time refresh (b13805/b13806)")
    sys.exit(1)
print("gate: OK - llama.cpp gate names b13801 and its readbacks")
sys.exit(0)
