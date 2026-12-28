#!/usr/bin/env python3
"""Gate for disk-streamed-moe-rss-and-recall-probe.

Fails at base because results/moe-rss-recall-2026-12-28.json does not exist.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "moe-rss-recall-2026-12-28.json")
if not os.path.isfile(path):
    print("gate: FAIL - results/moe-rss-recall-2026-12-28.json is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - not JSON: %s" % exc)
    sys.exit(1)
if not isinstance(data, dict):
    print("gate: FAIL - result is not a JSON object")
    sys.exit(1)
for key in ("pack", "build", "flags"):
    if not data.get(key):
        print("gate: FAIL - result must name %r" % key)
        sys.exit(1)
arms = data.get("arms")
if not isinstance(arms, dict):
    print("gate: FAIL - result has no 'arms' object")
    sys.exit(1)
for arm in ("mmap", "no_mmap"):
    a = arms.get(arm)
    if not isinstance(a, dict):
        print("gate: FAIL - arms.%s is missing" % arm)
        sys.exit(1)
    for k in ("peak_rss_mib", "bytes_read", "tok_per_s"):
        if not isinstance(a.get(k), (int, float)):
            print("gate: FAIL - arms.%s.%s must be numeric" % (arm, k))
            sys.exit(1)
    if not isinstance(a.get("needle_recall_32k"), (bool, int, float, str)):
        print("gate: FAIL - arms.%s must carry needle_recall_32k" % arm)
        sys.exit(1)
print("gate: OK - mmap vs --no-mmap RSS/disk/decode and 32K needle recall recorded")
sys.exit(0)
