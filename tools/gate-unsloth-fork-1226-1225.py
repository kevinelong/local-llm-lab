#!/usr/bin/env python3
"""Gate for unsloth-fork-readbacks-1226-1225.

Fails at base: docs/evidence/unsloth-fork-readbacks-1226-1225.md is missing and
DECLARATION-TEMPLATE.md does not yet name unslothai/llama.cpp #1226/#1225.

Readback-only row (no fork build in this row; the build + two short runs are
recorded as gated on sanction). Checks the evidence names the fork, both PRs,
their mechanisms, the kill switches, the predicted numbers and the gated decision.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence", "unsloth-fork-readbacks-1226-1225.md")
DECL = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")

if not os.path.isfile(EV):
    print("gate: FAIL - docs/evidence/unsloth-fork-readbacks-1226-1225.md is missing")
    sys.exit(1)
text = open(EV, encoding="utf-8").read().lower()
dtext = open(DECL, encoding="utf-8").read().lower() if os.path.isfile(DECL) else ""
both = text + "\n" + dtext

need = ["unslothai/llama.cpp", "#1226", "#1225", "ggml_cuda_src1_f16", "ggml_cpu_dot_rows",
        "llama_moe_cpu_miss", "kld", "3-15%", "3x", "bit-identical", "sanction"]
missing = [n for n in need if n not in both]
if missing:
    print("gate: FAIL - evidence/declaration missing: %s" % ", ".join(missing))
    sys.exit(1)
if "not run" not in text and "no run" not in text and "not built" not in text:
    print("gate: FAIL - evidence must state that no fork build was run in this row")
    sys.exit(1)
print("gate: OK - unslothai/llama.cpp #1226/#1225 readback recorded")
sys.exit(0)
