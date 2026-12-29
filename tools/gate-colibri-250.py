#!/usr/bin/env python3
"""Gate for colibri-v2-5-0-probe.

Fails at base because docs/evidence/colibri-v2-5-0-probe.md does not exist.
Checks that the evidence records the Colibri v2.5.0 release object readback
(2026-12-28T15:20:13Z, 95 assets, unsigned installers, colibri launch,
NemoChonk-Nano / Hy4-Flash / Ergo 1.1T / Qwen3-ASR), states the download
status and disk comparison, and states a gate decision and claim-time check.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(ROOT, "docs", "evidence", "colibri-v2-5-0-probe.md")
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/colibri-v2-5-0-probe.md is missing")
    sys.exit(1)
text = open(ev, encoding="utf-8").read()
low = text.lower()

need = [
    "2.5.0",
    "2026-12-28t15:20:13z",
    "95 assets",
    "unsigned",
    "colibri launch",
    "nemochonk-nano",
    "hy4-flash",
    "ergo 1.1t",
    "qwen3-asr",
]
missing = [n for n in need if n not in low]
if missing:
    print("gate: FAIL - missing: %s" % ", ".join(missing))
    sys.exit(1)

# Gate decision: installed or not installed, with a reason.
if "not installed" not in low and "installed" not in low:
    print("gate: FAIL - evidence must state the gate decision (installed / not installed and why)")
    sys.exit(1)
if "not installed" not in low:
    print("gate: FAIL - evidence must state the install decision explicitly (not installed)")
    sys.exit(1)

# Download status and size against free disk.
if "nothing was downloaded" not in low and "no download" not in low:
    print("gate: FAIL - evidence must state whether anything was downloaded")
    sys.exit(1)
if "0 b" not in low and "0 bytes" not in low:
    print("gate: FAIL - evidence must state the downloaded size (0 B for nothing)")
    sys.exit(1)
if "free" not in low or "gib" not in low:
    print("gate: FAIL - evidence must compare the size against free disk (GiB free)")
    sys.exit(1)

# Claim-time release check.
if "claim-time" not in low:
    print("gate: FAIL - evidence must name the claim-time release check")
    sys.exit(1)

print("gate: OK - Colibri v2.5.0 probe recorded, not installed, 0 B downloaded")
sys.exit(0)
