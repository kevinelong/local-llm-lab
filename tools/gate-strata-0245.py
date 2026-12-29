#!/usr/bin/env python3
"""Gate for strata-v0-2-45-declaration.

Fails at base because docs/evidence/strata-v0-2-45-declaration.md does not exist.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence", "strata-v0-2-45-declaration.md")
decl = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/strata-v0-2-45-declaration.md is missing")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
dtext = open(decl, encoding="utf-8").read()
both = (text + "\n" + dtext).lower()
need = ["0.2.45", "0.1.97", "98 assets", "171", "inkling2", "0.1.83", "#12148",
        "#12233", "#12236", "#12221", "#12205", "#12204", "#12203", "#12202",
        "#12201", "q4_lite", "amd", "macos", "no bump", "rtx 5070", "compact",
        "+1-3%", "+5%", "128k", "#12248", "#12253", "#12246", "#12259",
        "233fe3b3d560"]
missing = [n for n in need if n not in both]
if missing:
    print("gate: FAIL - missing: %s" % ", ".join(missing))
    sys.exit(1)
if "0.2.45" not in dtext:
    print("gate: FAIL - DECLARATION-TEMPLATE.md does not name v0.2.45")
    sys.exit(1)
if "0.1.97" not in dtext or "inkling2" not in dtext.lower() or "0.1.83" not in dtext:
    print("gate: FAIL - DECLARATION-TEMPLATE.md does not record 0.1.97 / inkling2 0.1.83")
    sys.exit(1)
if "bump" not in text.lower():
    print("gate: FAIL - evidence must state the bump decision (no bump on this box)")
    sys.exit(1)
print("gate: OK - Strata v0.2.45 / 0.1.97 declaration recorded")
sys.exit(0)
