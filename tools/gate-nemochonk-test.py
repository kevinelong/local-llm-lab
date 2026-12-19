#!/usr/bin/env python3
"""Gate for nemochonk-nano-95b-a7b-preview-is-tested.

Fails at base because neither the result JSON nor the evidence note exists.
Checks the result JSON records the pack repo/revision/size/sha256, the free disk bytes before the
download, the engine and command, one 4K-prompt run's prompt tokens / tok/s / VRAM / RAM, and the
token parity; and that the evidence note states the free-disk check, the one-inference rule and the
Compact limits.
"""
import json
import os
import re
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
if not re.fullmatch(r"[0-9a-f]{64}", str(data["sha256"])):
    print("gate: FAIL - sha256 is not a 64-hex digest")
    sys.exit(1)
for key in ("size_bytes", "free_disk_bytes", "prompt_tokens", "tok_s", "vram_bytes", "ram_bytes"):
    if not isinstance(data[key], (int, float)) or data[key] <= 0:
        print("gate: FAIL - %s is not a positive number" % key)
        sys.exit(1)
if data["free_disk_bytes"] <= data["size_bytes"]:
    print("gate: FAIL - free_disk_bytes is not larger than the pack size")
    sys.exit(1)
if len(str(data.get("pack_revision") or "")) < 12:
    print("gate: FAIL - pack_revision is not a revision")
    sys.exit(1)
parity = data.get("token_parity") or data.get("parity")
if not isinstance(parity, dict) or not parity:
    print("gate: FAIL - result JSON does not record token parity (a non-empty object)")
    sys.exit(1)
if not isinstance(parity.get("prompt_ids_identical"), bool) or not isinstance(parity.get("greedy_common_prefix_tokens"), int):
    print("gate: FAIL - token_parity lacks prompt_ids_identical / greedy_common_prefix_tokens")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
low = text.lower()
for phrase in ("free disk", "one inference", "compact", str(data["sha256"]), str(data["tok_s"])):
    if phrase not in low:
        print("gate: FAIL - evidence note does not discuss %r" % phrase)
        sys.exit(1)
print("gate: OK - NemoChonk Nano 95B-A7B test result, gates and limits are recorded")
sys.exit(0)
