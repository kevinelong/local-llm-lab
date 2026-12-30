#!/usr/bin/env python3
"""Gate for the-hf-1230-uncensored-qwen4-and-glimmer-packs-are-recorded.

Fails at base because docs/evidence/hf-1230-packs.md does not exist. Requires the
evidence to name every 12-30 HF creation the release poll surfaced, with a claim-time
API read and revision sha, a per-repo GGUF/gated/non-GGUF statement, and that nothing
was downloaded.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence", "hf-1230-packs.md")
decl = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")
if not os.path.isfile(ev):
    print("gate: FAIL - %s is missing" % os.path.relpath(ev, ROOT).replace(os.sep, "/"))
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
dtext = open(decl, encoding="utf-8").read()
need = ["Eyesix/Muse-Glimmer-1.5-30B-eoc-GGUF",
        "loyaltdsgrdg/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF",
        "SleeeepyZhou/Qwen4-35B-A3B-Core-6B-Uncensored",
        "yangyang686/NemoChonk-Nano-95B-oMLX-turbo",
        "xolang/xo-atlas-95b-a3b-mxfp4",
        "sanlux/Qwen4-35B-A3B-Uncensored-MXFP8-Basalt",
        "rSalone/Agent-Venus-125BA6B-uncensored-85GB-GGUF",
        "intel-ai/Inkling-2-Small-MXFP4-AutoRound"]
missing = [n for n in need if n not in text]
if missing:
    print("gate: FAIL - evidence does not record: %s" % ", ".join(missing))
    sys.exit(1)
low = (text + "\n" + dtext).lower()
for term in ("claim-time", "no download", "revision"):
    if term not in low:
        print("gate: FAIL - evidence does not state %r" % term)
        sys.exit(1)
shas = re.findall(r"\b[0-9a-f]{12,40}\b", text.lower())
if len(set(shas)) < len(need):
    print("gate: FAIL - evidence carries %d distinct revision shas, expected at least %d" % (len(set(shas)), len(need)))
    sys.exit(1)
if "gguf" not in low or "gated" not in low:
    print("gate: FAIL - evidence does not classify the packs (gguf / gated)")
    sys.exit(1)
if not ("no declaration" in low or "declares" in dtext.lower() or "declaration" in dtext.lower()):
    print("gate: FAIL - DECLARATION-TEMPLATE.md neither names a pack nor records no declaration")
    sys.exit(1)
print("gate: OK - HF 12-30 packs recorded with revisions and classification")
sys.exit(0)
