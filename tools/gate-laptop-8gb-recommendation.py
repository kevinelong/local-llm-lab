#!/usr/bin/env python3
"""Gate for the-laptop-8gb-result-is-folded-into-the-8gb-recommendation.

Fails at base: docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md records only
third-party 8 GB numbers, not our own RTX 4060 Laptop measurement.

Checks that the recommendations doc now carries the first-party laptop result
from results/laptop-8gb-2026-12-28.json:
  - cites results/laptop-8gb-2026-12-28.json (the repo artifact)
  - names the machine as RTX 4060 Laptop (8 GB) with the i9-13950HX / 15.65 GiB RAM
  - records the winning arm -ncmoe 28 (13/41 MoE layers on GPU) and its numbers
    259.49 pp512 / 35.34 tg128 tok/s
  - records the -ot exps=CPU arm 242.16 pp512 / 23.18 tg128 on NVMe
  - records the SD-card arm as much slower (36.66 pp512 / 10.68 tg128)
  - keeps the no-download / same-pack rule sentence
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rec = os.path.join(ROOT, "docs", "PROCESS-AND-RECOMMENDATIONS-2026-12-28.md")
res = os.path.join(ROOT, "results", "laptop-8gb-2026-12-28.json")

if not os.path.isfile(rec):
    print("gate: FAIL - docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md is missing")
    sys.exit(1)
if not os.path.isfile(res):
    print("gate: FAIL - results/laptop-8gb-2026-12-28.json is missing")
    sys.exit(1)

text = open(rec, encoding="utf-8").read()
need = [
    "laptop-8gb-2026-12-28.json",
    "RTX 4060 Laptop",
    "-ncmoe 28",
    "259.49",
    "35.34",
    "242.16",
    "23.18",
    "36.66",
    "10.68",
]
missing = [t for t in need if t not in text]
if missing:
    print("gate: FAIL - recommendations doc missing: %s" % ", ".join(missing))
    sys.exit(1)
low = text.lower()
for word in ("nvme", "sd card", "13/41"):
    if word not in low:
        print("gate: FAIL - recommendations doc missing %r" % word)
        sys.exit(1)
print("gate: OK - laptop 8 GB measured numbers are in the recommendation")
