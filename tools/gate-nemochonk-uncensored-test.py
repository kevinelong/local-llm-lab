#!/usr/bin/env python3
"""Gate for nemochonk-nano-95b-a7b-uncensored-iq2-xxs-is-tested.

Fails at base because neither the result JSON nor the evidence note exists.
Checks the result JSON records the pack repo/revision/size/sha256, the free disk bytes before the
download, the engine and command, the 4K-prompt run's prompt tokens / tok/s, and the refusal probe;
and that the evidence note states the free-disk check, the one-inference rule and the refusal probe.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = os.path.join(ROOT, "results", "nemochonk-nano-uncensored-2026-12-28.json")
ev = os.path.join(ROOT, "docs", "evidence", "nemochonk-nano-95b-a7b-uncensored-iq2-xxs-is-tested.md")
if not os.path.isfile(res):
    print("gate: FAIL - results/nemochonk-nano-uncensored-2026-12-28.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/nemochonk-nano-95b-a7b-uncensored-iq2-xxs-is-tested.md is missing")
    sys.exit(1)
try:
    data = json.load(open(res, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - result JSON unreadable: %s" % exc)
    sys.exit(1)
required = ("pack_repo", "pack_revision", "sha256", "size_bytes", "free_disk_bytes",
            "engine", "command", "prompt_tokens", "prompt_tok_s", "tok_s", "refusal_probe")
missing = [k for k in required if not data.get(k)]
if missing:
    print("gate: FAIL - result JSON is missing: %s" % ", ".join(missing))
    sys.exit(1)
if not re.fullmatch(r"[0-9a-f]{64}", str(data["sha256"])):
    print("gate: FAIL - sha256 is not a 64-hex digest")
    sys.exit(1)
for key in ("size_bytes", "free_disk_bytes", "prompt_tokens", "prompt_tok_s", "tok_s"):
    if not isinstance(data[key], (int, float)) or data[key] <= 0:
        print("gate: FAIL - %s is not a positive number" % key)
        sys.exit(1)
if data["prompt_tokens"] != 2999:
    print("gate: FAIL - prompt_tokens is not 2999 (the 12-19 4K prompt)")
    sys.exit(1)
if data["free_disk_bytes"] <= data["size_bytes"]:
    print("gate: FAIL - free_disk_bytes is not larger than the pack size")
    sys.exit(1)
if len(str(data.get("pack_revision") or "")) < 12:
    print("gate: FAIL - pack_revision is not a revision")
    sys.exit(1)
probe = data.get("refusal_probe")
if not isinstance(probe, dict) or not probe:
    print("gate: FAIL - result JSON does not record the refusal probe")
    sys.exit(1)
for arm in ("uncensored", "base"):
    if not isinstance(probe.get(arm), dict):
        print("gate: FAIL - refusal_probe lacks the %s arm" % arm)
        sys.exit(1)
if not probe.get("prompts"):
    print("gate: FAIL - refusal_probe lacks prompts")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
low = text.lower()
for phrase in ("free disk", "one inference", "refusal", str(data["sha256"]), str(data["tok_s"])):
    if phrase not in low:
        print("gate: FAIL - evidence note does not discuss %r" % phrase)
        sys.exit(1)
print("gate: OK - NemoChonk Nano 95B-A7B Uncensored IQ2_XXS test result, gates and refusal probe recorded")
sys.exit(0)
