"""gate-b13793-stage.py - the latest llama.cpp tag is staged and checksum-verified.

Checks the staged Windows CUDA 13.5 x64 release of llama.cpp tag b13793 under
C:/Users/kevin/ai_bench/staged-llamacpp-b13793:
  - STAGE.json names tag b13793 and a 40-hex commit
  - the llama release asset llama-b13793-bin-win-cuda-13.5-x64.zip and a cudart
    asset are recorded with the GitHub digest (sha256:<64hex>), their local
    sha256 matches the digest, and the zip files exist
  - bin/llama-cli.exe and bin/llama-bench.exe exist and llama-cli --version
    reports build 13793
Fails at base: the staging directory does not exist.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

STAGE = Path("C:/Users/kevin/ai_bench/staged-llamacpp-b13793")
TAG = "b13793"
LLAMA_ASSET = "llama-b13793-bin-win-cuda-13.5-x64.zip"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    meta_path = STAGE / "STAGE.json"
    if not meta_path.is_file():
        print(f"gate-b13793-stage: FAIL missing {meta_path}")
        return 1
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"gate-b13793-stage: FAIL STAGE.json unreadable: {exc}")
        return 1
    if meta.get("tag_name") != TAG:
        print(f"gate-b13793-stage: FAIL tag_name is {meta.get('tag_name')!r}, want {TAG!r}")
        return 1
    commit = str(meta.get("target_commitish", ""))
    if not HEX40.match(commit):
        print(f"gate-b13793-stage: FAIL target_commitish {commit!r} is not a 40-hex commit")
        return 1
    assets = {a.get("name"): a for a in meta.get("assets", []) if isinstance(a, dict)}
    if LLAMA_ASSET not in assets:
        print(f"gate-b13793-stage: FAIL STAGE.json does not record asset {LLAMA_ASSET}")
        return 1
    cudart = [n for n in assets if n.startswith("cudart") and n.endswith(".zip")]
    if not cudart:
        print("gate-b13793-stage: FAIL STAGE.json records no cudart zip asset")
        return 1
    for name in [LLAMA_ASSET] + sorted(cudart):
        rec = assets[name]
        digest = str(rec.get("digest", ""))
        if not DIGEST.match(digest):
            print(f"gate-b13793-stage: FAIL {name} digest {digest!r} is not sha256:<64hex>")
            return 1
        zip_path = STAGE / name
        if not zip_path.is_file():
            print(f"gate-b13793-stage: FAIL missing {zip_path}")
            return 1
        got = sha256(zip_path)
        if got != digest.split(":", 1)[1]:
            print(f"gate-b13793-stage: FAIL {name} local sha256 {got} != {digest}")
            return 1
        if rec.get("local_sha256") not in (None, got):
            print(f"gate-b13793-stage: FAIL {name} STAGE.json local_sha256 disagrees with file")
            return 1
    for exe in ("llama-cli.exe", "llama-bench.exe"):
        if not (STAGE / "bin" / exe).is_file():
            print(f"gate-b13793-stage: FAIL missing bin/{exe}")
            return 1
    try:
        out = subprocess.run(
            [str(STAGE / "bin" / "llama-cli.exe"), "--version"],
            capture_output=True, text=True, timeout=60,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"gate-b13793-stage: FAIL llama-cli --version could not run: {exc}")
        return 1
    text = (out.stdout or "") + (out.stderr or "")
    if "build 13793" not in text:
        print(f"gate-b13793-stage: FAIL llama-cli --version does not report build 13793: {text.strip()!r}")
        return 1
    print("gate-b13793-stage: OK - b13793 staged, assets checksum-verified, build 13793 runs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
