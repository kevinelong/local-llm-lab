#!/usr/bin/env python3
"""Gate for the-latest-llamacpp-tag-b13810-is-staged-with-checksum-verified-assets.

Fails at base: no staged-llamacpp-b<tag> directory with build >= 13810 exists
(2026-12-30 poll: newest stageable release is b13810, 36 assets).

Accepts any staged tag numbered >= 13810 (latest wins at claim time) under
C:/Users/kevin/ai_bench/staged-llamacpp-b<N>:
  - STAGE.json names the tag and a 40-hex target_commitish
  - a llama release asset (llama-<tag>-bin-win-cuda-13.5-x64.zip) and a cudart
    asset are recorded with sha256:<64hex> digests, local sha256 matches,
    match is true, and the zip files exist with the recorded bytes
  - bin/llama-cli.exe --version reports build <N> (>= 13810)
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

STAGE_ROOT = Path("C:/Users/kevin/ai_bench")
MIN_BUILD = 13810
HEX40 = re.compile(r"^[0-9a-f]{40}$")
DIGEST = re.compile(r"^sha256:([0-9a-f]{64})$")
BUILD_RE = re.compile(r"build\s+(\d+)\b")

errors = []


def fail(msg):
    errors.append(msg)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def find_stage():
    best = None
    if STAGE_ROOT.is_dir():
        for d in STAGE_ROOT.iterdir():
            m = re.fullmatch(r"staged-llamacpp-b(\d+)", d.name)
            if m and d.is_dir() and int(m.group(1)) >= MIN_BUILD:
                n = int(m.group(1))
                if best is None or n > best[0]:
                    best = (n, d)
    return best


found = find_stage()
if not found:
    print("gate: FAIL - no staged-llamacpp-b<N> directory with build >= %d under %s"
          % (MIN_BUILD, STAGE_ROOT))
    sys.exit(1)

build_no, stage = found
stage_json = stage / "STAGE.json"
if not stage_json.is_file():
    print("gate: FAIL - %s is missing" % stage_json)
    sys.exit(1)
try:
    data = json.loads(stage_json.read_text(encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - STAGE.json does not parse: %s" % exc)
    sys.exit(1)

tag = str(data.get("tag_name", ""))
m = re.fullmatch(r"b(\d+)", tag)
if not m or int(m.group(1)) != build_no:
    fail("tag_name %r does not match folder %s" % (tag, stage.name))
commit = str(data.get("target_commitish", ""))
if not HEX40.match(commit):
    fail("target_commitish must be a 40-hex commit, got %r" % commit)

assets = data.get("assets") or []
by_name = {str(a.get("name", "")): a for a in assets}
llama_name = "llama-%s-bin-win-cuda-13.5-x64.zip" % tag
cudart_names = [n for n in by_name if n.startswith("cudart") and n.endswith(".zip")]
if llama_name not in by_name:
    fail("missing llama asset %s" % llama_name)
if not cudart_names:
    fail("missing cudart asset")
for name in [llama_name] + cudart_names:
    a = by_name.get(name)
    if not a:
        continue
    digest = str(a.get("digest", ""))
    dm = DIGEST.match(digest)
    if not dm:
        fail("%s digest is not sha256:<64hex>: %r" % (name, digest))
    local = str(a.get("local_sha256", ""))
    if not dm or local != dm.group(1):
        fail("%s local_sha256 does not match the GitHub digest" % name)
    if a.get("match") is not True:
        fail("%s match is not true" % name)
    zpath = stage / name
    if not zpath.is_file():
        fail("zip missing: %s" % zpath)
    else:
        if sha256(zpath) != local:
            fail("%s sha256 on disk does not match STAGE.json" % name)
        if isinstance(a.get("size"), int) and zpath.stat().st_size != a["size"]:
            fail("%s size on disk %d != %d" % (name, zpath.stat().st_size, a["size"]))

exe = stage / "bin" / "llama-cli.exe"
if not exe.is_file():
    fail("bin/llama-cli.exe is missing")
else:
    try:
        proc = subprocess.run([str(exe), "--version"], capture_output=True, text=True,
                              timeout=30)
        # Current Windows builds print --version to stderr; older ones used stdout.
        out = (proc.stdout or "") + (proc.stderr or "")
    except Exception as exc:
        fail("llama-cli --version failed: %s" % exc)
        out = ""
    vm = BUILD_RE.search(out)
    if not vm:
        fail("llama-cli --version does not report a build number: %r" % out[:120])
    elif int(vm.group(1)) < MIN_BUILD or int(vm.group(1)) != build_no:
        fail("llama-cli reports build %s, expected %d" % (vm.group(1), build_no))
if not (stage / "bin" / "llama-bench.exe").is_file():
    fail("bin/llama-bench.exe is missing")

if errors:
    print("gate: FAIL - " + "; ".join(errors))
    sys.exit(1)
print("gate: OK - %s staged, commit %s, build %d" % (stage.name, commit[:10], build_no))
