#!/usr/bin/env python3
"""Gate for expert-cache-hit-and-ttft-readback.

Fails at base because docs/evidence/expert-cache-hit-and-ttft.md does not exist.
Requires the evidence to cover TTFT, inter-token latency p50 and expert cache hit rate,
to name the existing logs/results each number came from, to quote the measured numbers,
to state on a p50 line that it is not exposed / not recorded, and to name the flag and
log line that were checked plus the build and engine ids.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "docs", "evidence", "expert-cache-hit-and-ttft.md")
if not os.path.isfile(path):
    print("gate: FAIL - docs/evidence/expert-cache-hit-and-ttft.md is missing")
    sys.exit(1)
text = open(path, encoding="utf-8").read()
low = text.lower()
need = ["ttft", "p50", "expert"]
missing = [w for w in need if w not in low]
if missing:
    print("gate: FAIL - evidence does not cover: %s" % ", ".join(missing))
    sys.exit(1)
if not re.search(r"\d", text):
    print("gate: FAIL - evidence records no number")
    sys.exit(1)
if not re.search(r"(\.log|\.json|\.txt|results/|logs/)", text):
    print("gate: FAIL - evidence must name the file/log the numbers came from")
    sys.exit(1)
if not re.search(r"(not exposed|absent|missing|no [a-z ]*counter)", low):
    print("gate: FAIL - evidence must state which of the three is not exposed by this build when absent")
    sys.exit(1)

sources = ["probe.json", "llama-server.jsonl", "hits-4096.log",
           "chunk-4096.log", "repack-pair.json",
           "results/2026-09-20/summary.json"]
missing = [s for s in sources if s not in text]
if missing:
    print("gate: FAIL - evidence must name the source file(s): %s" % ", ".join(missing))
    sys.exit(1)

numbers = ["679.06", "560.18", "74.08", "57.6", "25948"]
missing = [n for n in numbers if n not in text]
if missing:
    print("gate: FAIL - evidence must record the measured number(s): %s" % ", ".join(missing))
    sys.exit(1)

if not any("p50" in ln.lower() and ("not exposed" in ln.lower() or "not recorded" in ln.lower())
           for ln in text.splitlines()):
    print("gate: FAIL - evidence must state on a p50 line that it is not exposed / not recorded")
    sys.exit(1)

for term, why in (("--metrics", "the llama-server flag checked"),
                  ("llama_moe_cache", "the llama.cpp expert-cache log line checked"),
                  ("b13515", "the build the TTFT-shaped number came from"),
                  ("b13418", "the latest benchmark build checked"),
                  ("0.1.47", "the Strata engine checked"),
                  ("photos-posts/052.md", "the dashboard source"),
                  ("photos-posts/053.md", "the benchmark source")):
    if term not in text:
        print("gate: FAIL - evidence does not name %s (%s)" % (term, why))
        sys.exit(1)

print("gate: OK - TTFT / p50 / expert-cache-hit readback recorded")
sys.exit(0)
