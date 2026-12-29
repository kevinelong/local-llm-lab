#!/usr/bin/env python3
"""Gate for ollama-v0-40-26-declaration-and-tool-call-block.

Fails at base because docs/evidence/ollama-v0-40-26-declaration-and-tool-call-block.md
does not exist.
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
text = open(ev, encoding="utf-8").read()
dtext = open(decl, encoding="utf-8").read()
both = text + "\n" + dtext
need = ["0.40.26", "0.40.6", "#21046", "#21039", "#21027", "#21038"]
missing = [n for n in need if n not in both]
if missing:
    print("gate: FAIL - missing: %s" % ", ".join(missing))
    sys.exit(1)
low = both.lower()
for word in ("tool", "tail", "parallel"):
    if word not in low:
        print("gate: FAIL - evidence must record the tool-call findings (%s)" % word)
        sys.exit(1)
print("gate: OK - Ollama 0.40.26 declaration and tool-call block recorded")
sys.exit(0)
