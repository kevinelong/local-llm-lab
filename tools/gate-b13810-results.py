#!/usr/bin/env python3
"""Gate for the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack.

Fails at base: results/b13810/results.json and
docs/evidence/the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack.md
are missing.

Accepts a build numbered >= 13810 (claim-time refresh: latest wins).
Checks:
  - results/b13810/results.json parses; build b13810+ with a 40-hex commit
  - model .gguf file and 64-hex sha256
  - arms default and repack0, each with numeric pp512 and tg128 statistics
    (n >= 3 and a spread field), and the full command line
  - gates before/after >= 9 GiB free physical and >= 8 GiB commit free
  - the evidence file states llama.cpp, b13810, repack, verdict, gates and the
    arm means/spreads
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "b13810", "results.json")
ev = os.path.join(ROOT, "docs", "evidence",
                  "the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack.md")

errors = []


def fail(msg):
    errors.append(msg)


if not os.path.isfile(path):
    print("gate: FAIL - results/b13810/results.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack.md is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - results JSON does not parse: %s" % exc)
    sys.exit(1)

build = str(data.get("build", ""))
m = re.search(r"b(\d+)", build)
if not m or int(m.group(1)) < 13810:
    fail("build must be b13810 or newer, got %r" % build)
commit = str(data.get("build_commit", ""))
if not re.fullmatch(r"[0-9a-f]{40}", commit):
    fail("build_commit must be a 40-hex commit, got %r" % commit)

model = data.get("model") or {}
mfile = str(model.get("file", ""))
if not mfile.lower().endswith(".gguf"):
    fail("model.file must name a .gguf file, got %r" % mfile)
if not re.fullmatch(r"[0-9a-f]{64}", str(model.get("sha256", ""))):
    fail("model.sha256 must be a 64-hex digest")

arms = data.get("arms") or {}
for name in ("default", "repack0"):
    arm = arms.get(name)
    if not isinstance(arm, dict):
        fail("arm %r is missing" % name)
        continue
    if not str(arm.get("command_line", "")).strip():
        fail("arm %r has no command_line" % name)
    for metric in ("pp512", "tg128"):
        mk = arm.get(metric)
        if not isinstance(mk, dict):
            fail("arm %r missing metric %s" % (name, metric))
            continue
        if not isinstance(mk.get("mean"), (int, float)):
            fail("arm %r %s mean is not numeric" % (name, metric))
        if not isinstance(mk.get("n"), int) or mk["n"] < 3:
            fail("arm %r %s needs n >= 3" % (name, metric))
        if not any(k in mk for k in ("sd", "stdev", "spread")):
            fail("arm %r %s has no spread" % (name, metric))
if arms.get("default") == arms.get("repack0"):
    fail("default and repack0 arms are identical")

for key in ("gates_before", "gates_after"):
    g = data.get(key)
    if not isinstance(g, dict):
        fail("%s is missing" % key)
        continue
    if g.get("free_phys_mib", 0) < 9 * 1024:
        fail("%s free_phys_mib below the 9 GiB gate" % key)
    if g.get("commit_free_mib", 0) < 8 * 1024:
        fail("%s commit_free_mib below the 8 GiB gate" % key)

text = open(ev, encoding="utf-8").read()
for token in ("llama.cpp", "b13810", "repack", "verdict", "gate", "pp512", "tg128"):
    if token.lower() not in text.lower():
        fail("evidence missing %r" % token)
if not re.search(r"\b\d+(\.\d+)?\s*(tok/s|t/s|%)", text):
    fail("evidence names no numeric t/s result")

if errors:
    print("gate: FAIL - " + "; ".join(errors))
    sys.exit(1)
print("gate: OK - b13810 results recorded for default vs repack0")
