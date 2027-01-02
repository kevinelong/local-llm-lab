#!/usr/bin/env python3
"""Gate for modulator-pathguide-harness-ablation.

Fails at base: results/modulator-ablation.json and
docs/evidence/modulator-pathguide-harness-ablation.md are missing.

Checks that the harness-only ablation is recorded:
  - results/modulator-ablation.json parses, names the model and the two harness
    configs (e.g. plain vs modulator), per-task paired results with tokens and wall
    per verified outcome, and the two toggles (mutation check, requirement->test
    checklist);
  - the evidence names Modulator/PathGuide (RepoChad X4Fzlstd3J4, Apache-2.0,
    Pi install), the claim (28 jobs x3, 1.5-3x calls for 12-21 points, 42-page
    paper), the measured per-task numbers and the verdict.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "modulator-ablation.json")
ev = os.path.join(ROOT, "docs", "evidence",
                  "modulator-pathguide-harness-ablation.md")

errors = []


def fail(msg):
    errors.append(msg)


if not os.path.isfile(path):
    print("gate: FAIL - results/modulator-ablation.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/modulator-pathguide-harness-ablation.md is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - results JSON does not parse: %s" % exc)
    sys.exit(1)

if not str(data.get("model", "")).strip():
    fail("model is missing")
arms = data.get("arms") or []
if not isinstance(arms, list) or len(arms) < 2:
    fail("arms must list at least two harness configs")
tasks = data.get("tasks") or []
if not isinstance(tasks, list) or len(tasks) < 10:
    fail("tasks must list the paired per-task results (>= 10)")
for t in tasks[:10]:
    if not isinstance(t, dict) or not t.get("task"):
        fail("a task entry has no task id")
        break
    for k in ("tokens", "wall_s", "verified"):
        if k not in t:
            fail("task %r missing %r" % (t.get("task"), k))
            break
toggles = data.get("toggles") or {}
for k in ("mutation_check", "requirement_test_checklist"):
    if k not in toggles:
        fail("toggles missing %r" % k)

text = open(ev, encoding="utf-8").read().lower()
need = ["modulator", "pathguide", "x4fzlstd3j4", "apache", "pi",
        "28", "42-page", "1.5-3x", "tokens", "wall", "verdict"]
missing = [n for n in need if n not in text]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

if errors:
    print("gate: FAIL - " + "; ".join(errors))
    sys.exit(1)
print("gate: OK - modulator/pathguide harness ablation recorded")
sys.exit(0)
