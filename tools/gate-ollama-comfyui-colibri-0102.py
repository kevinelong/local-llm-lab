#!/usr/bin/env python3
"""Gate for ollama-comfyui-colibri-declaration-edits-0102.

Fails at base: docs/evidence/ollama-comfyui-colibri-declaration-edits-0102.md
does not exist.

Edit only, no download, no run. Records the 01-02 items:
  - Ollama against the v0.40.26 pin: #21255/#21256 (LagunaParser <tool_call> split
    across a chunk boundary emitted as text), #21259 (malformed tool calls retried
    more than twice), #21260, #21261, #21247, #21248, #21257 (Modelfile quotes);
  - ComfyUI v0.50.0: #18817 (exclude PyAV 19.2.0, breaks MP3), #18816 (FastTokenizer
    truncation TypeError), #18819, #18815 (VideoRebirth);
  - Colibri v2.5.0: #3727 (403 kept with a body), #3726 (UI markdown lists).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence",
                  "ollama-comfyui-colibri-declaration-edits-0102.md")

if not os.path.isfile(EV):
    print("gate: FAIL - docs/evidence/ollama-comfyui-colibri-declaration-edits-0102.md is missing")
    sys.exit(1)
text = open(EV, encoding="utf-8").read().lower()

need = ["#21255", "#21256", "#21259", "#21260", "#21261", "#21247", "#21248", "#21257",
        "#18817", "pyav", "19.2.0", "mp3", "#18816", "fasttokenizer", "#18819", "#18815",
        "videorebirth", "#3727", "403", "#3726",
        "0.40.26", "0.50.0", "2.5.0"]
missing = [n for n in need if n not in text]
if missing:
    print("gate: FAIL - evidence missing: %s" % ", ".join(missing))
    sys.exit(1)
for heading in ("## block 1 - ollama", "## block 2 - comfyui", "## block 3 - colibri"):
    if heading not in text:
        print("gate: FAIL - evidence missing section %r" % heading)
        sys.exit(1)
print("gate: OK - Ollama, ComfyUI and Colibri 01-02 blocks recorded")
sys.exit(0)
