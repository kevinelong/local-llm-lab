#!/usr/bin/env python3
"""Gate for muse-glimmer-1-5-30b-is-tested-on-llama-cpp.

Fails at base because the result JSON and evidence note do not exist.
Checks the result JSON records the pack repo/revision/quant/download_bytes/sha256, the engine, the
--fit placement, free RAM, throughput tok/s and the 30/30 battery; and that the evidence note states
the free-disk check, the one-inference rule and the 30/30 result.
"""
import json
import os
import re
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
required = ("pack_repo", "pack_revision", "quant", "download_bytes", "sha256", "engine",
            "fit_placement", "free_ram_bytes", "tok_s", "battery")
missing = [k for k in required if not data.get(k)]
if missing:
    print("gate: FAIL - result JSON is missing: %s" % ", ".join(missing))
    sys.exit(1)
if not re.fullmatch(r"[0-9a-f]{64}", str(data["sha256"])):
    print("gate: FAIL - sha256 is not a 64-hex digest")
    sys.exit(1)
for key in ("download_bytes", "free_ram_bytes", "tok_s"):
    if not isinstance(data[key], (int, float)) or data[key] <= 0:
        print("gate: FAIL - %s is not a positive number" % key)
        sys.exit(1)
if len(str(data.get("pack_revision") or "")) < 12:
    print("gate: FAIL - pack_revision is not a revision")
    sys.exit(1)
fit = str(data.get("fit_placement") or "")
if "CUDA0" not in fit or "layer" not in fit:
    print("gate: FAIL - fit_placement does not name the CUDA0 layers")
    sys.exit(1)
battery = data.get("battery")
if not isinstance(battery, dict):
    print("gate: FAIL - battery is not an object")
    sys.exit(1)
if battery.get("passed") != 30 or battery.get("possible") != 30:
    print("gate: FAIL - battery does not record 30/30 (passed=%r possible=%r)"
          % (battery.get("passed"), battery.get("possible")))
    sys.exit(1)
per_task = battery.get("per_task")
if not isinstance(per_task, dict) or len(per_task) != 10:
    print("gate: FAIL - battery per_task does not have ten tasks")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
low = text.lower()
for phrase in ("free disk", "one inference", "30/30", "--fit", str(data["sha256"]), str(data["quant"])):
    if phrase.lower() not in low:
        print("gate: FAIL - evidence note does not discuss %r" % phrase)
        sys.exit(1)
print("gate: OK - Muse Glimmer 1.5 30B test result and limits are recorded")
sys.exit(0)
