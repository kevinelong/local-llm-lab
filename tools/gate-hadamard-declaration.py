#!/usr/bin/env python3
"""Base-failing gate for the folded-Hadamard Qwen4-Exp pack declaration.

Checks DECLARATION-TEMPLATE.md text only; no model load. Fails at base because the
three hadamard_folded_pack fields and the tested-pack caveats are absent.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "DECLARATION-TEMPLATE.md")


def main():
    text = open(PATH, encoding="utf-8").read()
    checks = [
        ("hadamard_folded_pack field", "hadamard_folded_pack" in text),
        ("hadamard_folded_pack_sha256 field", "hadamard_folded_pack_sha256" in text),
        ("hadamard_folded_pack_limits field", "hadamard_folded_pack_limits" in text),
        ("repo name", "jan1k/Qwen4-35B-A3B-Genesis-Hadamard-NVFP4-GGUF" in text),
        ("size", "40.14 GiB" in text),
        ("sha256", "10914727f24d9b658950e751eb4d094cf3e729f64f39521c47d0103c193fa980" in text),
        ("b13333", "b13333" in text),
        ("120 folded weights", "120" in text and "Hadamard" in text),
        ("2 rotations and 4 sign vectors", "2 rotation" in text and "4 sign vector" in text),
        ("block size 16", "block size 16" in text or "block_size 16" in text),
        ("attn_qkv_gate not exercised", "attn_qkv_gate" in text and "not exercised" in text.lower()),
        ("numerical equivalence untested", "numerical equivalence" in text and "untested" in text.lower()),
        ("2026-12-15 date", "2026-12-15" in text),
    ]
    missing = [name for name, ok in checks if not ok]
    if missing:
        print("gate-hadamard-declaration: FAIL - missing " + ", ".join(missing))
        return 1
    print("gate-hadamard-declaration: OK - folded-pack facts and limits are declared")
    return 0


if __name__ == "__main__":
    sys.exit(main())
