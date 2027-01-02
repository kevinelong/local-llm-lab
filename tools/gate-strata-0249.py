#!/usr/bin/env python3
"""Gate for strata-v0-2-49-declaration-readbacks.

Fails at base: docs/evidence/strata-v0-2-49-declaration-readbacks.md does not exist
and DECLARATION-TEMPLATE.md section 1b does not yet name v0.2.49 / feed 175.

Edit only, no bump: records the in-window Strata v0.2.49 readbacks (#13420,
#13397, #13406, #13410, #13394, #13425, #13399, #13388) with #12357 kept as the
bump block and the Windows Flash-Next CUDA engine still 0.1.97.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence", "strata-v0-2-49-declaration-readbacks.md")
DECL = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")

if not os.path.isfile(EV):
    print("gate: FAIL - docs/evidence/strata-v0-2-49-declaration-readbacks.md is missing")
    sys.exit(1)
text = open(EV, encoding="utf-8").read().lower()
dtext = open(DECL, encoding="utf-8").read().lower() if os.path.isfile(DECL) else ""
both = text + "\n" + dtext

need = ["0.2.49", "#13420", "#13397", "#13406", "#13410", "#13394", "#13425",
        "#13399", "#13388", "#12357", "175", "0.1.97"]
missing = [n for n in need if n not in both]
if missing:
    print("gate: FAIL - evidence/declaration missing: %s" % ", ".join(missing))
    sys.exit(1)
decl_need = ["0.2.49", "175", "0.1.97", "#12357"]
missing = [n for n in decl_need if n not in dtext]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md missing: %s" % ", ".join(missing))
    sys.exit(1)
if "no bump" not in both and "bump blocked" not in both:
    print("gate: FAIL - the no-bump/bump-blocked decision must be stated")
    sys.exit(1)
print("gate: OK - Strata v0.2.49 readbacks recorded")
sys.exit(0)
