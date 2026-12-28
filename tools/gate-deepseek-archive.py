#!/usr/bin/env python3
"""Gate for deepseek-v4-1-flash-1214-uncensored-iq2-xxs-is-archived.

Fails at base because neither the result JSON nor the evidence note exists.
Checks the result JSON records the pack repo/revision/quant, all 10 shard names/sizes/sha256,
the total bytes, free disk bytes before and after, the destination on D:, and run=false;
and that the evidence note states the free-disk check, per-file sha256 verification,
the destination and that nothing was loaded or benchmarked.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = os.path.join(ROOT, "results", "deepseek-1214-uncensored-archive-2026-12-28.json")
ev = os.path.join(ROOT, "docs", "evidence",
                  "deepseek-v4-1-flash-1214-uncensored-iq2-xxs-is-archived.md")
if not os.path.isfile(res):
    print("gate: FAIL - results/deepseek-1214-uncensored-archive-2026-12-28.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/deepseek-v4-1-flash-1214-uncensored-iq2-xxs-is-archived.md is missing")
    sys.exit(1)
try:
    data = json.load(open(res, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - result JSON unreadable: %s" % exc)
    sys.exit(1)
required = ("pack_repo", "pack_revision", "quant", "files", "total_bytes",
            "free_disk_bytes_before", "free_disk_bytes_after", "destination", "run")
missing = [k for k in required if k not in data]
if missing:
    print("gate: FAIL - result JSON is missing: %s" % ", ".join(missing))
    sys.exit(1)
if data["pack_repo"] != "Xylolabs/DeepSeek-V4.1-Flash-1214-Uncensored-GGUF":
    print("gate: FAIL - pack_repo is not Xylolabs/DeepSeek-V4.1-Flash-1214-Uncensored-GGUF")
    sys.exit(1)
if data["quant"] != "IQ2_XXS":
    print("gate: FAIL - quant is not IQ2_XXS")
    sys.exit(1)
if not re.fullmatch(r"[0-9a-f]{40}", str(data["pack_revision"])):
    print("gate: FAIL - pack_revision is not a 40-hex revision")
    sys.exit(1)
if data["run"] is not False:
    print("gate: FAIL - run must be false (archive only)")
    sys.exit(1)
files = data["files"]
if not isinstance(files, list) or len(files) != 10:
    print("gate: FAIL - files must hold the 10 IQ2_XXS shards")
    sys.exit(1)
seen = set()
total = 0
for entry in files:
    if not isinstance(entry, dict):
        print("gate: FAIL - a files entry is not an object")
        sys.exit(1)
    name = str(entry.get("name") or entry.get("path") or "")
    if not name.startswith("DeepSeek-V4.1-Flash-1214-Uncensored-IQ2_XXS-") or not name.endswith("of-00010.gguf"):
        print("gate: FAIL - unexpected shard name %r" % name)
        sys.exit(1)
    if not re.fullmatch(r"[0-9a-f]{64}", str(entry.get("sha256") or "")):
        print("gate: FAIL - %s has no 64-hex sha256" % name)
        sys.exit(1)
    size = entry.get("size_bytes")
    if not isinstance(size, int) or size <= 0:
        print("gate: FAIL - %s has no positive size_bytes" % name)
        sys.exit(1)
    if name in seen:
        print("gate: FAIL - duplicate shard %s" % name)
        sys.exit(1)
    seen.add(name)
    total += size
if data["total_bytes"] != total:
    print("gate: FAIL - total_bytes %r != sum of shard sizes %r" % (data["total_bytes"], total))
    sys.exit(1)
if total < 190 * 2**30:
    print("gate: FAIL - total bytes %d is smaller than the 190 GiB IQ2_XXS floor" % total)
    sys.exit(1)
for key in ("free_disk_bytes_before", "free_disk_bytes_after"):
    v = data[key]
    if not isinstance(v, (int, float)) or v <= 0:
        print("gate: FAIL - %s is not a positive number" % key)
        sys.exit(1)
if data["free_disk_bytes_before"] <= data["total_bytes"]:
    print("gate: FAIL - free_disk_bytes_before is not larger than the pack size")
    sys.exit(1)
if data["free_disk_bytes_after"] >= data["free_disk_bytes_before"]:
    print("gate: FAIL - free_disk_bytes_after is not smaller than before (nothing was written?)")
    sys.exit(1)
dest = str(data["destination"])
if not re.match(r"^[Dd]:[\\/]", dest):
    print("gate: FAIL - destination %r is not on D:" % dest)
    sys.exit(1)
text = open(ev, encoding="utf-8").read().lower()
needed = ("free disk", "sha256", "d:", "archive", "not loaded", "not benchmark", "not run")
absent = [w for w in needed if w not in text]
if absent:
    print("gate: FAIL - evidence note does not state: %s" % ", ".join(absent))
    sys.exit(1)
print("gate: PASS - %d shards, %d bytes, archive-only manifest verified" % (len(files), total))
