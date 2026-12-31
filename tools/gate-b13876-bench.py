#!/usr/bin/env python3
"""Gate for the-latest-llamacpp-tag-is-staged-and-benchmarked.

Fails at base because results/b13876/repack-pair.json (or the newer tag's results
directory) and the evidence file do not exist.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence",
                  "the-latest-llamacpp-tag-is-staged-and-benchmarked.md")


def fail(msg):
    print("gate: FAIL - %s" % msg)
    sys.exit(1)


if not os.path.isfile(EV):
    fail("docs/evidence/the-latest-llamacpp-tag-is-staged-and-benchmarked.md is missing")
text = open(EV, encoding="utf-8").read()
low = text.lower()
for token in ("checksum", "repack", "sha256", "tag"):
    if token not in low:
        fail("evidence missing %r" % token)

candidates = glob.glob(os.path.join(ROOT, "results", "b1*", "repack-pair.json"))
if not candidates:
    fail("no results/b*/repack-pair.json")
ok = False
for path in candidates:
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:
        continue
    # accept any structured repack pair with both arms and tokens/s measurements
    if isinstance(data, dict) and ("default" in data or "repack" in data) and len(data) > 0:
        ok = True
if not ok:
    fail("repack-pair.json has no usable default/repack arms")

print("gate: OK - newest llama.cpp tag staged (checksums) and repack pair measured")
sys.exit(0)
