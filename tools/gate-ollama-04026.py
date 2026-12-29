#!/usr/bin/env python3
"""Gate for ollama-v0-40-26-declaration-and-tool-call-block.

Fails at base because docs/evidence/ollama-v0-40-26-declaration-and-tool-call-block.md
does not exist.

Checks that DECLARATION-TEMPLATE.md and the evidence file both record Ollama v0.40.26
(unchanged since 12-24), the 0.40.6 pin, #21046 (qwen4 parser tail drop after
<tool_call>), #21039 (parallel function calls split in Responses history), #21027
(machine-code CUDA kernels PR), #21038 (auto MoE expert cache PR, Linux CUDA one
slot), and the tool-call/tail/parallel findings.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence",
                  "ollama-v0-40-26-declaration-and-tool-call-block.md")
decl = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")

if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/ollama-v0-40-26-declaration-and-tool-call-block.md is missing")
    sys.exit(1)
if not os.path.isfile(decl):
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing")
    sys.exit(1)

text = open(ev, encoding="utf-8").read()
dtext = open(decl, encoding="utf-8").read()

need = ["0.40.26", "0.40.6", "#21046", "#21039", "#21027", "#21038"]
missing = []
for label, body in (("evidence", text), ("DECLARATION-TEMPLATE.md", dtext)):
    for token in need:
        if token not in body:
            missing.append("%s: %s" % (label, token))
    low = body.lower()
    for word in ("tool", "tail", "parallel"):
        if word not in low:
            missing.append("%s: %s" % (label, word))
if missing:
    print("gate: FAIL - missing: %s" % ", ".join(missing))
    sys.exit(1)

# Detail checks that make the declaration actually say what the version and PRs are.
detail_missing = []
for token in ("unchanged", "12-24", "qwen4", "<tool_call>", "Responses",
              "machine code", "Linux CUDA", "one slot"):
    if token not in dtext:
        detail_missing.append("DECLARATION-TEMPLATE.md: %s" % token)
if detail_missing:
    print("gate: FAIL - missing detail: %s" % ", ".join(detail_missing))
    sys.exit(1)

print("gate: OK - Ollama v0.40.26 declaration and tool-call/tail/parallel block recorded")
sys.exit(0)
