#!/usr/bin/env python3
"""Gate for unsloth-fork-1226-1225-build-and-two-runs.

Fails at base: docs/evidence/unsloth-fork-1226-1225-build-and-two-runs.md is
missing until the fork build and the two short runs have run and recorded their
evidence.

Checks the evidence records the two fork build commits (eb281433431a for #1226,
df6cf77a2d21 for #1225), the runs' env controls (GGML_CUDA_SRC1_F16=0,
GGML_CPU_SRC1_F16=0, GGML_CPU_DOT_ROWS=0, LLAMA_MOE_CPU_MISS=1), the staged
Qwen4-35B-A3B Q4_K_M pack sha256, and the verdicts.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence", "unsloth-fork-1226-1225-build-and-two-runs.md")

if not os.path.isfile(EV):
    print("gate: FAIL - docs/evidence/unsloth-fork-1226-1225-build-and-two-runs.md is missing")
    sys.exit(1)
text = open(EV, encoding="utf-8").read().lower()

need = ["unslothai/llama.cpp", "#1226", "#1225",
        "eb281433431a", "df6cf77a2d21",
        "ggml_cuda_src1_f16=0", "ggml_cpu_src1_f16=0",
        "ggml_cpu_dot_rows=0", "llama_moe_cpu_miss=1",
        "qwen4-35b-a3b", "q4_k_m", "sha256",
        "kld", "pp512", "tg128", "verdict"]
missing = [n for n in need if n not in text]
if missing:
    print("gate: FAIL - evidence missing: %s" % ", ".join(missing))
    sys.exit(1)
if not re.search(r"\b[0-9a-f]{64}\b", text):
    print("gate: FAIL - evidence records no 64-hex sha256 for the staged Qwen4-35B-A3B Q4_K_M pack")
    sys.exit(1)
print("gate: OK - unslothai/llama.cpp #1226/#1225 fork build and two runs recorded")
sys.exit(0)
