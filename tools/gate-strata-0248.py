#!/usr/bin/env python3
"""Gate for gate-strata-v0-2-48-declaration.

Fails at base because docs/evidence/gate-strata-v0-2-48-declaration.md does not exist
and DECLARATION-TEMPLATE.md does not yet name v0.2.48 / Control 0.1.100 / feed 174.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence", "gate-strata-v0-2-48-declaration.md")
DECL = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")


def fail(msg):
    print("gate: FAIL - %s" % msg)
    sys.exit(1)


if not os.path.isfile(EV):
    fail("docs/evidence/gate-strata-v0-2-48-declaration.md is missing")
text = open(EV, encoding="utf-8").read()
dtext = open(DECL, encoding="utf-8").read() if os.path.isfile(DECL) else ""
both = (text + "\n" + dtext).lower()

need_ev = [
    "0.2.47", "0.2.48", "0.1.100", "0.1.97", "233fe3b3d560", "#12357",
    "#12720", "hc_attn_up", "174", "bump", "0.1.99",
]
missing = [n for n in need_ev if n.lower() not in both]
if missing:
    fail("evidence/declaration missing: %s" % ", ".join(missing))

need_decl = ["0.2.48", "0.1.100", "0.1.97", "174"]
missing = [n for n in need_decl if n.lower() not in dtext.lower()]
if missing:
    fail("DECLARATION-TEMPLATE.md missing: %s" % ", ".join(missing))

print("gate: OK - Strata v0.2.48 / Control 0.1.100 declaration recorded")
sys.exit(0)
