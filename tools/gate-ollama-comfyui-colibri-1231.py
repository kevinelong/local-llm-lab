#!/usr/bin/env python3
"""Gate for ollama-comfyui-colibri-blocks-updated-1231.

Fails at base because docs/evidence/ollama-comfyui-colibri-blocks-updated-1231.md
does not exist.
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
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

print("gate: OK - Ollama, ComfyUI and Colibri blocks updated")
sys.exit(0)
