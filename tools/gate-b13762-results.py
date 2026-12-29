#!/usr/bin/env python3
"""Gate for row the-b13762-build-is-benchmarked-on-the-qwen-pack.

Fails at base: results/b13762/repack-pair.json and docs/evidence/b13762-results.md do not exist.
Passes once the b13762 repack pair has been measured and recorded with both builds and 3 repetitions.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT = os.path.join(ROOT, "results", "b13762", "repack-pair.json")
REPORT = os.path.join(ROOT, "docs", "evidence", "b13762-results.md")


def fail(msg):
    print("gate: " + msg)
    sys.exit(1)


if not os.path.isfile(RESULT):
    fail("no results/b13762/repack-pair.json - the b13762 repack pair has not been measured")
if not os.path.isfile(REPORT):
    fail("no docs/evidence/b13762-results.md - the b13762 results note is missing")

try:
    with open(RESULT, encoding="utf-8") as fh:
        data = json.load(fh)
except Exception as exc:  # noqa: BLE001
    fail("results/b13762/repack-pair.json is not valid JSON: %s" % exc)

runs = data.get("runs") if isinstance(data, dict) else data
if not isinstance(runs, list) or len(runs) < 2:
    fail("repack-pair.json must hold at least two runs (b13762 and b13759)")

builds = set(str(r.get("build", "")) for r in runs if isinstance(r, dict))
for need in ("b13762", "b13759"):
    if need not in builds:
        fail("repack-pair.json names no run for build %s (saw %s)" % (need, sorted(builds)))

for r in runs:
    if not isinstance(r, dict):
        fail("run entry is not an object")
    if not r.get("command"):
        fail("run entry has no command line")
    for key in ("pp512_mean", "tg128_mean"):
        if key not in r or not isinstance(r[key], (int, float)):
            fail("run for %s has no numeric %s" % (r.get("build"), key))
    if int(r.get("repetitions") or 0) < 3:
        fail("run for %s records fewer than 3 repetitions" % r.get("build"))

meta = data if isinstance(data, dict) else {}
model = str(meta.get("model", ""))
if not model:
    fail("repack-pair.json names no model file")
if not str(meta.get("model_sha256", "")).strip():
    fail("repack-pair.json names no model sha256")

with open(REPORT, encoding="utf-8") as fh:
    text = fh.read()
for token in ("b13762", "b13759", "pp512", "tg128"):
    if token not in text:
        fail("docs/evidence/b13762-results.md does not name %s" % token)

print("gate: OK - b13762 repack pair recorded against b13759")
sys.exit(0)
