#!/usr/bin/env python3
"""Gate for the-dflash2-drafter-declaration-names-its-tap-and-draft-depth.

Fails at base because DECLARATION-TEMPLATE.md does not define the three dflash2 fields.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")
if not os.path.isfile(path):
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing")
    sys.exit(1)
text = open(path, encoding="utf-8").read()
required = [
    "dflash2_drafter_sha256",
    "dflash2_target_feature_tap",
    "dflash2_draft_n_max",
    "attn_input",
    "layer_input",
    "n_max=3",
    "78d6904e",
]
missing = [x for x in required if x not in text]
if missing:
    print("gate: FAIL - DECLARATION-TEMPLATE.md is missing: %s" % ", ".join(missing))
    sys.exit(1)
low = text.lower()
for phrase in ["b13385", "12-09", "measured best"]:
    if phrase not in low:
        print("gate: FAIL - DECLARATION-TEMPLATE.md does not state %r" % phrase)
        sys.exit(1)
if "one prompt" not in low or "one seed" not in low or "seed" not in low:
    print("gate: FAIL - declaration does not state the one-prompt/one-seed limit")
    sys.exit(1)
print("gate: OK - DFlash2 declaration fields and measurement limits are present")
sys.exit(0)
