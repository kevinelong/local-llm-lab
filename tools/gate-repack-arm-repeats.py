#!/usr/bin/env python3
"""Gate for row the-repack-arm-is-measured-with-repeats.

Fails at base: results/b13793/repack-repeats.json and docs/evidence/repack-arm-repeats.md do not exist.
Passes once the default and --repack 0 arms are each measured with at least 3 separate invocations
on build b13793 and the verdict names the spread.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT = os.path.join(ROOT, "results", "b13793", "repack-repeats.json")
REPORT = os.path.join(ROOT, "docs", "evidence", "repack-arm-repeats.md")


def fail(msg):
    print("gate: " + msg)
    sys.exit(1)


if not os.path.isfile(RESULT):
    fail("no results/b13793/repack-repeats.json - the repack arms have not been measured with repeats")
if not os.path.isfile(REPORT):
    fail("no docs/evidence/repack-arm-repeats.md - the repeats evidence note is missing")

try:
    with open(RESULT, encoding="utf-8") as fh:
        data = json.load(fh)
except Exception as exc:  # noqa: BLE001
    fail("results/b13793/repack-repeats.json is not valid JSON: %s" % exc)

if not isinstance(data, dict):
    fail("repack-repeats.json must be a JSON object")

if not str(data.get("model", "")).strip():
    fail("repack-repeats.json names no model file")
if not str(data.get("model_sha256", "")).strip():
    fail("repack-repeats.json names no model sha256")

arms = data.get("arms")
if not isinstance(arms, dict):
    fail("repack-repeats.json must hold an arms object with repack_default and repack_0")

for arm in ("repack_default", "repack_0"):
    entry = arms.get(arm)
    if not isinstance(entry, dict):
        fail("arm %s must be an object holding runs, means and standard deviations" % arm)
    runs = entry.get("runs")
    if not isinstance(runs, list) or len(runs) < 3:
        fail("arm %s records fewer than 3 separate invocations" % arm)
    for r in runs:
        if not isinstance(r, dict):
            fail("arm %s has a non-object invocation entry" % arm)
        if not str(r.get("command", "")).strip():
            fail("an invocation in arm %s has no command line" % arm)
        for key in ("pp512", "tg128"):
            if not isinstance(r.get(key), (int, float)):
                fail("an invocation in arm %s has no numeric %s" % (arm, key))
    for key in ("pp512_mean", "pp512_sd", "tg128_mean", "tg128_sd"):
        if not isinstance(entry.get(key), (int, float)):
            fail("arm %s has no numeric %s" % (arm, key))

with open(REPORT, encoding="utf-8") as fh:
    text = fh.read()
for token in ("b13793", "repack", "pp512", "tg128", "spread"):
    if token not in text:
        fail("docs/evidence/repack-arm-repeats.md does not name %s" % token)
if not ("does NOT improve" in text or "does not improve" in text):
    fail("docs/evidence/repack-arm-repeats.md does not state whether the default repack improves on --repack 0")

print("gate: OK - both repack arms of b13793 measured with repeats")
sys.exit(0)
