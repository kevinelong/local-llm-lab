#!/usr/bin/env python3
"""Gate for the-llamacpp-gate-names-b13810-and-its-readbacks.

Fails at base because docs/evidence/the-llamacpp-gate-names-b13810-and-its-readbacks.md
does not exist (and DECLARATION-TEMPLATE.md still named the b13801 gate).

Requires:
  - the evidence file exists and names b13810 as the build gate / newest stageable
    (36 assets, published 2026-12-29T23:46:57Z), superseding b13801;
  - the 12-29 tag/release map b13801..b13810 including b13803 absent and b13807's
    1-asset release;
  - the measured flat repack results for b13793 and b13810 (default vs --repack 0);
  - the open readbacks (#33248 at -ub <= 32, #34469/#36076 closed-unretested,
    #36187/#36188, #36199, #36124/#36127, #36108/#36160);
  - a claim-time refresh naming the newest tag (b13812, tag-only, #36281);
  - DECLARATION-TEMPLATE.md names b13810 as the gate (the llama_cpp_gate line and the
    1230 row) and keeps the readbacks.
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
low = text.lower()
dlow = dtext.lower()
both = low + "\n" + dlow

need_ev = [
    "b13801", "b13802", "b13803", "b13804", "b13805", "b13806", "b13807",
    "b13808", "b13809", "b13810",
    "36 assets", "2026-12-29t23:46:57z", "2bbde6cd12",
    "newest stageable", "superseding", "claim-time refresh",
    "#33248", "#34469", "#36076", "#36187", "#36188", "#36199",
    "#36124", "#36127", "#36108", "#36160",
    "-ub` <= 32", "closed-unretested",
    "b13793", "b13810", "repack", "flat",
    "tag-only", "b13812", "#36281", "absent",
]
missing = [n for n in need_ev if n.lower() not in low]
if missing:
    print("gate: FAIL - evidence missing: %s" % ", ".join(missing))
    sys.exit(1)

need_decl = [
    "llama_cpp_build_gate_1230",
    'llama_cpp_gate: "b13810"',
    "b13810", "b13801", "b13812",
    "36 assets", "2026-12-29t23:46:57z",
    "#33248", "#34469", "#36076", "#36187", "#36188", "#36199",
    "#36124", "#36127", "#36108", "#36160",
    "b13793", "repack", "flat",
]
missing = [n for n in need_decl if n.lower() not in dlow]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md missing: %s" % ", ".join(missing))
    sys.exit(1)

# The declaration's llama_cpp_version row must name b13810 as the gate, superseding b13801.
line31 = next((ln for ln in dtext.splitlines()
               if ln.startswith("| `llama_cpp_version`")), "")
if "`b13810`" not in line31 or "supersedes the 12-29 gate" not in line31:
    print("gate: FAIL - llama_cpp_version row does not name b13810 as the gate superseding b13801")
    sys.exit(1)

print("gate: OK - llama.cpp gate names b13810 and its readbacks")
sys.exit(0)
