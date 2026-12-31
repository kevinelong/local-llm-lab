#!/usr/bin/env python3
"""Gate for ollama-comfyui-colibri-blocks-updated-1231.

Fails at base because docs/evidence/ollama-comfyui-colibri-blocks-updated-1231.md
does not exist.

Checks that the evidence file records the three 12-31 blocks:
  - Ollama against the v0.40.26 release / 0.40.6 pin: #21145 GPU backend sampling per
    request, #21149/#21151 model load aborted when the first client disconnects,
    #21122/#21124 truncated tool call returns HTTP 500 instead of finish_reason length,
    #21119 mmproj_offload false, #21130 standalone /think tokens, #21127 closed unmerged;
  - ComfyUI v0.50.0 with #18770 Qwen-Image 3.5 partner node merged (main-only) and
    #18769 ROCm-only, plus #18786/#18787;
  - Colibri v2.5.0 with PR #3689 Muse Glimmer 1.5 30B engine open/unmerged and #3687
    merged, #3695/#3694 open;
and that it states the claim-time refresh, the pins, the no-download status and the
absent plan-status script.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence",
                  "ollama-comfyui-colibri-blocks-updated-1231.md")


def fail(msg):
    print("gate: FAIL - %s" % msg)
    sys.exit(1)


if not os.path.isfile(EV):
    fail("docs/evidence/ollama-comfyui-colibri-blocks-updated-1231.md is missing")
text = open(EV, encoding="utf-8").read()
low = text.lower()

need = [
    "#21145", "#21149", "#21151", "#21122", "#21124", "#21119", "#21130",
    "#18770", "qwen-image 3.5", "#18769", "#3689", "muse glimmer",
    "0.50.0", "2.5.0",
]
missing = [n for n in need if n.lower() not in low]

# Detail tokens that make the blocks actually say what the 12-31 items are.
detail = [
    "0.40.26", "0.40.6", "0.40.22", "2026-12-31",
    "#21127", "#20527", "#21108", "#21056",
    "#18786", "#18787", "#3687", "#3695", "#3694",
    "merged", "unmerged", "open", "claim-time",
    "main-only", "52-layer", "10 reference images",
    "v0.50.0", "v2.5.0", "plan-status",
]
missing += [d for d in detail if d.lower() not in low]

# The three blocks must be present as sections.
for heading in ("## block 1 - ollama", "## block 2 - comfyui", "## block 3 - colibri"):
    if heading not in low:
        missing.append(heading)

if missing:
    fail("evidence missing: %s" % ", ".join(missing))

# Readback-only statement: no download/run taken.
if not any(p in low for p in ("nothing was downloaded", "no download", "no download (0 b)")):
    fail("evidence must state that nothing was downloaded")
if "0 b" not in low and "0 bytes" not in low:
    fail("evidence must state the downloaded size (0 B)")

print("gate: OK - Ollama, ComfyUI and Colibri blocks updated")
sys.exit(0)
