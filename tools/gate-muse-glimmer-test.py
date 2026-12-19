#!/usr/bin/env python3
"""Gate for muse-glimmer-1-5-30b-is-tested-on-llama-cpp.

Fails at base because the result JSON and evidence note do not exist.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = os.path.join(ROOT, "results", "muse-glimmer-1-5-30b-2026-12-19.json")
ev = os.path.join(ROOT, "docs", "evidence", "muse-glimmer-1-5-30b-is-tested-on-llama-cpp.md")
if not os.path.isfile(res):
    print("gate: FAIL - results/muse-glimmer-1-5-30b-2026-12-19.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/muse-glimmer-1-5-30b-is-tested-on-llama-cpp.md is missing")
    sys.exit(1)
try:
    data = json.load(open(res, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - result JSON unreadable: %s" % exc)
    sys.exit(1)
required = ("pack_repo", "pack_revision", "quant", "sha256", "engine", "fit_placement",
            "free_ram_bytes", "tok_s", "battery")
missing = [k for k in required if not data.get(k)]
if missing:
    print("gate: FAIL - result JSON is missing: %s" % ", ".join(missing))
    sys.exit(1)
if not data.get("download_bytes"):
    print("gate: FAIL - result JSON does not record download_bytes")
    sys.exit(1)
text = open(ev, encoding="utf-8").read().lower()
for phrase in ("free disk", "one inference", "30/30"):
    if phrase not in text:
        print("gate: FAIL - evidence note does not discuss %r" % phrase)
        sys.exit(1)
print("gate: OK - Muse Glimmer 1.5 30B test result and limits are recorded")
sys.exit(0)
