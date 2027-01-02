#!/usr/bin/env python3
"""Gate for tool-call-grammar-determinism-probes-b13876.

Fails at base: results/tool-probes-b13876.json and
docs/evidence/tool-call-grammar-determinism-probes-b13876.md are missing.

Checks the probe results on the staged b13876 build (no download):
  - results/tool-probes-b13876.json parses, names the build (b13876) and the model;
  - items cover Ollama #21255, #21259, llama.cpp #36597, #36587 (Vulkan: recorded
    not-applicable on this box or read-only) and at least three of the morning
    items #36476/#36481/#36442/#36447/#36503/#36555/#36556;
  - each item states an outcome (observed/not observed/not applicable) and the
    evidence names the build and the verdict.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "tool-probes-b13876.json")
ev = os.path.join(ROOT, "docs", "evidence",
                  "tool-call-grammar-determinism-probes-b13876.md")

if not os.path.isfile(path):
    print("gate: FAIL - results/tool-probes-b13876.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/tool-call-grammar-determinism-probes-b13876.md is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - results JSON does not parse: %s" % exc)
    sys.exit(1)

errors = []
if "b13876" not in str(data.get("build", "")):
    errors.append("build must name b13876, got %r" % data.get("build"))
if not str(data.get("model", "")).strip():
    errors.append("model is missing")
items = data.get("items") or []
if not isinstance(items, list) or len(items) < 7:
    errors.append("items must list the probes (>= 7)")
else:
    blob = json.dumps(items).lower()
    for key in ("#21255", "#21259", "#36597", "#36587"):
        if key not in blob:
            errors.append("items missing %s" % key)
    morning = ["#36476", "#36481", "#36442", "#36447", "#36503", "#36555", "#36556"]
    if sum(1 for k in morning if k in blob) < 3:
        errors.append("items must cover at least three morning items")
    for it in items:
        if not isinstance(it, dict) or not str(it.get("id", "")).strip():
            errors.append("an item has no id")
            break
        if not str(it.get("outcome", "")).strip():
            errors.append("item %r has no outcome" % it.get("id"))
            break

text = open(ev, encoding="utf-8").read().lower()
for key in ("b13876", "#21255", "#21259", "#36597", "#36587", "outcome", "verdict"):
    if key not in text:
        errors.append("evidence missing %s" % key)

if errors:
    print("gate: FAIL - " + "; ".join(errors))
    sys.exit(1)
print("gate: OK - tool-call/grammar/determinism probes recorded on b13876")
sys.exit(0)
