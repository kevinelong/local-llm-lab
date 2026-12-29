#!/usr/bin/env python3
"""Gate for row the-qwen4-iq2-xxs-knowledge-score-is-remeasured-on-b13762.

Fails at base: results/qwen4-iq2-xxs-knowledge-b13762-2026-12-29.json and
docs/evidence/qwen4-iq2-xxs-knowledge-b13762.md do not exist. Once written it checks the
knowledge-deep run on the staged llama.cpp b13762 for the two Qwen4-35B-A3B UD-IQ2_XXS shards
(thinking off), the machine gates, and that the evidence note states the measured numbers
beside the 2026-12-05 b12994 record (512-token reply cap).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "qwen4-iq2-xxs-knowledge-b13762-2026-12-29.json")
EV = os.path.join(ROOT, "docs", "evidence", "qwen4-iq2-xxs-knowledge-b13762.md")

SHARD_SHA = (
    "514843cfeff9b3d621db01b91ede4607b8796b2a3ad84a22120914bbc1cfa295",
    "419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4",
)


def fail(msg):
    print("gate: FAIL - " + msg)
    sys.exit(1)


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


if not os.path.isfile(RES):
    fail("results/qwen4-iq2-xxs-knowledge-b13762-2026-12-29.json is missing")
if not os.path.isfile(EV):
    fail("docs/evidence/qwen4-iq2-xxs-knowledge-b13762.md is missing")
try:
    with open(RES, encoding="utf-8") as fh:
        data = json.load(fh)
except Exception as exc:  # noqa: BLE001
    fail("result JSON unreadable: %s" % exc)
if not isinstance(data, dict):
    fail("result JSON is not an object")

blob = json.dumps(data).lower()
if "b13762" not in blob:
    fail("result JSON does not name build b13762")
if "5b90097e9" not in blob:
    fail("result JSON does not name the b13762 commit 5b90097e9")
for sha in SHARD_SHA:
    if sha not in blob:
        fail("result JSON does not record shard sha256 %s" % sha[:12])
if not isinstance(data.get("command"), str) or not data["command"].strip():
    fail("result JSON has no command line")
setting = str(data.get("reasoning_setting") or "").lower()
if "off" not in setting and "enable_thinking" not in setting:
    fail("reasoning_setting does not say thinking off (saw %r)" % data.get("reasoning_setting"))

facts = data.get("facts")
if not isinstance(facts, dict):
    fail("result JSON has no facts object")
if not isinstance(facts.get("listed"), int) or facts["listed"] < 1:
    fail("facts.listed is not a positive integer")
for key in ("grounded", "numeric_rate"):
    if not number(facts.get(key)) or not 0.0 <= facts[key] <= 1.0:
        fail("facts.%s is not a rate in [0, 1]" % key)

paper = data.get("paper")
if not isinstance(paper, dict):
    fail("result JSON has no paper object")
if not number(paper.get("mean_words")) or paper["mean_words"] < 1:
    fail("paper.mean_words is not a positive number")
if not number(paper.get("grounded")) or not 0.0 <= paper["grounded"] <= 1.0:
    fail("paper.grounded is not a rate in [0, 1]")

if data.get("repeat_identical") is not True:
    fail("repeat_identical is not true")
if not re.fullmatch(r"[0-9a-f]{64}", str(data.get("corpus_sha256") or "")):
    fail("corpus_sha256 is not a 64-hex digest")

gates = data.get("gates")
if not isinstance(gates, dict):
    fail("result JSON has no gates object")
for phase in ("before", "after"):
    g = gates.get(phase)
    if not isinstance(g, dict):
        fail("gates.%s is missing" % phase)
    if not number(g.get("free_physical_gib")) or g["free_physical_gib"] < 9:
        fail("gates.%s.free_physical_gib is below the 9 GiB floor" % phase)
    if not number(g.get("commit_headroom_gib")) or g["commit_headroom_gib"] < 8:
        fail("gates.%s.commit_headroom_gib is below the 8 GiB floor" % phase)
if data.get("one_workload") is not True:
    fail("one_workload is not true")
if data.get("server_stopped") is not True:
    fail("server_stopped is not true")

with open(EV, encoding="utf-8") as fh:
    note = fh.read()
low = note.lower()
for phrase in ("b13762", "b12994", "2048", "one inference", "knowledge"):
    if phrase not in low:
        fail("evidence note does not name %r" % phrase)

def present(value):
    tokens = [str(int(round(value))), "%.1f" % value, "%.3f" % value]
    return any(t in note for t in tokens)

if not present(facts["listed"]):
    fail("evidence note does not state the measured facts listed (%s)" % facts["listed"])
if not present(facts["grounded"]):
    fail("evidence note does not state the measured facts grounded (%s)" % facts["grounded"])
if not present(facts["numeric_rate"]):
    fail("evidence note does not state the measured facts numeric rate (%s)" % facts["numeric_rate"])
if not present(paper["mean_words"]):
    fail("evidence note does not state the measured paper words (%s)" % paper["mean_words"])
if not present(paper["grounded"]):
    fail("evidence note does not state the measured paper grounding (%s)" % paper["grounded"])

print("gate: OK - Qwen4 IQ2_XXS knowledge-deep re-measured on b13762")
sys.exit(0)
