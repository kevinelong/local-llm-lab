#!/usr/bin/env python3
"""Gate for the-llamacpp-gate-names-b13810-and-its-readbacks.

Fails at base because docs/evidence/the-llamacpp-gate-names-b13810-and-its-readbacks.md
does not exist. Requires the evidence and DECLARATION-TEMPLATE.md to name b13810 as the
build gate, the b13801..b13810 tag/release map, the flat repack results, the open
readbacks, and a claim-time refresh.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence",
                  "the-llamacpp-gate-names-b13810-and-its-readbacks.md")
decl = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")
if not os.path.isfile(ev):
    print("gate: FAIL - %s is missing" % os.path.relpath(ev, ROOT).replace(os.sep, "/"))
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
dtext = open(decl, encoding="utf-8").read()
both = (text + "\n" + dtext).lower()
need = ["b13810", "b13809", "b13808", "b13807", "b13806", "b13805", "b13804",
        "b13803", "b13802", "b13801", "36 assets", "2026-12-29t23:46:57z",
        "533fce6b4d", "#33248", "#34469", "#36076", "#36187", "#36188", "#36199",
        "#36124", "#36127", "#36108", "#36160", "b13793", "repack", "flat",
        "tag-only", "claim-time", "void"]
missing = [n for n in need if n not in both]
if missing:
    print("gate: FAIL - missing in evidence/declaration: %s" % ", ".join(missing))
    sys.exit(1)
if "b13810" not in dtext:
    print("gate: FAIL - DECLARATION-TEMPLATE.md does not name build b13810")
    sys.exit(1)
if "b13801" in dtext and "b13810" not in dtext.split("b13801")[0][-40:]:
    pass
print("gate: OK - llama.cpp gate names b13810 and its readbacks")
sys.exit(0)
