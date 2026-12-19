#!/usr/bin/env python3
"""Gate for nemochonk-nano-95b-a7b-preview-is-tested.

Fails at base because neither the result JSON nor the evidence note exists.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = os.path.join(ROOT, "results", "nemochonk-nano-2026-12-19.json")
ev = os.path.join(ROOT, "docs", "evidence", "nemochonk-nano-95b-a7b-preview-is-tested.md")
if not os.path.isfile(res):
    print("gate: FAIL - results/nemochonk-nano-2026-12-19.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/nemochonk-nano-95b-a7b-preview-is-tested.md is missing")
    sys.exit(1)
try:
    data = json.load(open(res, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - result JSON unreadable: %s" % exc)
    sys.exit(1)
required = ("pack_repo", "pack_revision", "sha256", "size_bytes", "free_disk_bytes",
            "engine", "command", "prompt_tokens", "tok_s", "vram_bytes", "ram_bytes")
missing = [k for k in required if not data.get(k)]
if missing:
    print("gate: FAIL - result JSON is missing: %s" % ", ".join(missing))
    sys.exit(1)
if not data.get("token_parity") and not data.get("parity"):
    print("gate: FAIL - result JSON does not record token parity")
    sys.exit(1)
text = open(ev, encoding="utf-8").read().lower()
for phrase in ("free disk", "one inference", "compact"):
    if phrase not in text:
        print("gate: FAIL - evidence note does not discuss %r" % phrase)
        sys.exit(1)
print("gate: OK - NemoChonk Nano 95B-A7B test result and limits are recorded")
sys.exit(0)
