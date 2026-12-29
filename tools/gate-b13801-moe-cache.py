#!/usr/bin/env python3
"""Gate for the-latest-llamacpp-tag-b13801-is-benchmarked-with-moe-cache-host-mib.

Fails at base because results/b13801/moe-cache-host.json does not exist.
Accepts a build numbered >= 13801 (claim-time refresh: latest wins).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "b13801", "moe-cache-host.json")
ev = os.path.join(ROOT, "docs", "evidence", "b13801-moe-cache-host.md")
if not os.path.isfile(path):
    print("gate: FAIL - results/b13801/moe-cache-host.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/b13801-moe-cache-host.md is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - results JSON does not parse: %s" % exc)
    sys.exit(1)
text = json.dumps(data)
build = str(data.get("build", ""))
m = re.search(r"b(\d+)", build)
if not m or int(m.group(1)) < 13801:
    print("gate: FAIL - build must be b13801 or newer, got %r" % build)
    sys.exit(1)
for arm in ("ub32", "ub512"):
    if arm not in text.lower().replace("-", "").replace("_", ""):
        print("gate: FAIL - results must carry both -ub 32 and -ub 512 arms (%s missing)" % arm)
        sys.exit(1)
for key in ("pp512", "tg128"):
    if key not in text:
        print("gate: FAIL - results must carry numeric %s" % key)
        sys.exit(1)
if "sha256" not in text.lower():
    print("gate: FAIL - results must name the model file sha256")
    sys.exit(1)
evtext = open(ev, encoding="utf-8").read().lower()
for word in ("host", "moe-cache", "ub 32", "ub 512", "verdict"):
    if word not in evtext:
        print("gate: FAIL - evidence must state %r" % word)
        sys.exit(1)
print("gate: OK - b13801+ moe-cache host pair measured and recorded")
sys.exit(0)
