#!/usr/bin/env python3
"""Gate for agent-harness-readbacks-and-cheap-fts5-memory-test.

Fails at base because the readback note and test result JSON do not exist.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence", "agent-harness-readbacks-and-cheap-fts5-memory-test.md")
res = os.path.join(ROOT, "results", "fts5-memory-test-2026-12-19.json")
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/agent-harness-readbacks-and-cheap-fts5-memory-test.md is missing")
    sys.exit(1)
if not os.path.isfile(res):
    print("gate: FAIL - results/fts5-memory-test-2026-12-19.json is missing")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
required = ["TinkerBench", "IBM Bob", "CommunityKV", "Next Olmo"]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - evidence note is missing: %s" % ", ".join(missing))
    sys.exit(1)
try:
    data = json.load(open(res, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - result JSON unreadable: %s" % exc)
    sys.exit(1)
required_keys = ("pack", "engine", "tool_surfaces", "battery_30_30", "clean_finish", "tokens_per_task")
missing_keys = [k for k in required_keys if k not in data]
if missing_keys:
    print("gate: FAIL - result JSON is missing: %s" % ", ".join(missing_keys))
    sys.exit(1)
if len(data.get("tool_surfaces") or []) < 2:
    print("gate: FAIL - result JSON must compare at least two tool surfaces")
    sys.exit(1)
print("gate: OK - agent harness readbacks and FTS5 memory test are recorded")
sys.exit(0)
