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

The gate checks the three section headings, the required item numbers, the release
pins and the detail that belongs in each block (not just a token anywhere in the
file), plus the claim-time refresh, the no-download statement and the
DECLARATION-TEMPLATE.md not-edited note.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "docs", "evidence",
                  "ollama-comfyui-colibri-declaration-edits-0102.md")

HEADINGS = ("## block 1 - ollama", "## block 2 - comfyui", "## block 3 - colibri")

BLOCK_NEED = {
    "## block 1 - ollama": [
        "#21255", "#21256", "#21259", "#21260", "#21261", "#21247", "#21248", "#21257",
        "0.40.26", "0.40.6", "lagunaparser", "tool_call", "two corrections",
        "three requests", "context recovery", "images", "compaction", "sentinel",
        "modelfile", "triple",
    ],
    "## block 2 - comfyui": [
        "#18817", "pyav", "19.2.0", "mp3", "#18816", "fasttokenizer", "truncation",
        "#18819", "python dependencies", "#18815", "videorebirth", "bach 1.0 pro",
        "0.50.0", "requirements.txt",
    ],
    "## block 3 - colibri": [
        "#3727", "403", "#3726", "numbered list", "escaped pipe", "markdown",
        "2.5.0", "ui/index.html",
    ],
}

GLOBAL_NEED = [
    "#21255", "#21256", "#21259", "#21260", "#21261", "#21247", "#21248", "#21257",
    "#18817", "pyav", "19.2.0", "mp3", "#18816", "fasttokenizer", "#18819", "#18815",
    "videorebirth", "#3727", "403", "#3726",
    "v0.40.26", "0.40.6", "v0.50.0", "v2.5.0",
    "2027-01-02", "claim-time", "open", "unmerged",
    "no download", "0 b", "plan-status", "declaration-template.md", "not edited",
    "0.40.22", "16 assets", "5 assets", "95 assets",
]


def fail(msg):
    print("gate: FAIL - %s" % msg)
    sys.exit(1)


if not os.path.isfile(EV):
    fail("docs/evidence/ollama-comfyui-colibri-declaration-edits-0102.md is missing")
text = open(EV, encoding="utf-8").read()
low = text.lower()

missing = [n for n in GLOBAL_NEED if n not in low]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

# Split out each block section (from its heading to the next "## " heading).
sections = {}
for i, heading in enumerate(HEADINGS):
    idx = low.find(heading)
    if idx < 0:
        fail("evidence missing section %r" % heading)
    start = idx + len(heading)
    rest = low[start:]
    m = re.search(r"\n##\s", rest)
    sections[heading] = re.sub(r"\s+", " ", rest[:m.start()] if m else rest)

for heading in HEADINGS:
    body = sections[heading]
    lack = [n for n in BLOCK_NEED[heading] if n not in body]
    if lack:
        fail("%s missing: %s" % (heading, ", ".join(lack)))

print("gate: OK - Ollama, ComfyUI and Colibri 01-02 blocks recorded")
sys.exit(0)
