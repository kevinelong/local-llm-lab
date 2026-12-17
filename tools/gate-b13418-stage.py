"""gate-b13418-stage.py - the latest llama.cpp tag is staged and checksum-verified.

Checks the staged Windows CUDA 13.5 x64 release of llama.cpp tag b13418 under
C:/Users/kevin/ai_bench/staged-llamacpp-b13418:
  - STAGE.json names tag b13418, commit b06819177df7a0d97d7dbe69a9247c018278393d
  - both release assets (llama-b13418-bin-win-cuda-13.5-x64.zip and
    cudart-llama-bin-win-cuda-13.5-x64.zip) are recorded with the GitHub digest,
    their local sha256 matches the digest, and the zip files exist
  - bin/llama-cli.exe and bin/llama-bench.exe exist and llama-cli --version
    reports build 13418
Exit 0 only when all of that holds; 1 with one named reason otherwise.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

STAGE = Path("C:/Users/kevin/ai_bench/staged-llamacpp-b13418")
TAG = "b13418"
COMMIT = "b06819177df7a0d97d7dbe69a9247c018278393d"
ASSETS = {
    "llama-b13418-bin-win-cuda-13.5-x64.zip": "sha256:e330e083e2f7087127257dc9e7a96d48accf331c27af24b76f718dd00381817c",
    "cudart-llama-bin-win-cuda-13.5-x64.zip": "sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba",
}


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    meta_path = STAGE / "STAGE.json"
    if not meta_path.is_file():
        print(f"gate-b13418-stage: FAIL missing {meta_path}")
        return 1
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"gate-b13418-stage: FAIL STAGE.json unreadable: {exc}")
        return 1
    if meta.get("tag_name") != TAG:
        print(f"gate-b13418-stage: FAIL tag_name is {meta.get('tag_name')!r}, want {TAG!r}")
        return 1
    if meta.get("target_commitish") != COMMIT:
        print(f"gate-b13418-stage: FAIL target_commitish is {meta.get('target_commitish')!r}, want {COMMIT!r}")
        return 1
    assets = {a.get("name"): a for a in meta.get("assets", [])}
    for name, digest in ASSETS.items():
        rec = assets.get(name)
        if not rec:
            print(f"gate-b13418-stage: FAIL STAGE.json does not record asset {name}")
            return 1
        if rec.get("digest") != digest:
            print(f"gate-b13418-stage: FAIL {name} digest {rec.get('digest')!r}, want {digest!r}")
            return 1
        zip_path = STAGE / name
        if not zip_path.is_file():
            print(f"gate-b13418-stage: FAIL missing {zip_path}")
            return 1
        got = sha256(zip_path)
        if got != digest.split(":", 1)[1]:
            print(f"gate-b13418-stage: FAIL {name} local sha256 {got} != {digest}")
            return 1
        if rec.get("local_sha256") not in (None, got):
            print(f"gate-b13418-stage: FAIL {name} STAGE.json local_sha256 disagrees with file")
            return 1
    for exe in ("llama-cli.exe", "llama-bench.exe"):
        if not (STAGE / "bin" / exe).is_file():
            print(f"gate-b13418-stage: FAIL missing bin/{exe}")
            return 1
    try:
        out = subprocess.run(
            [str(STAGE / "bin" / "llama-cli.exe"), "--version"],
            capture_output=True, text=True, timeout=60,
        )
    except Exception as exc:
        print(f"gate-b13418-stage: FAIL llama-cli --version could not run: {exc}")
        return 1
    text = (out.stdout or "") + (out.stderr or "")
    if "build 13418" not in text:
        print(f"gate-b13418-stage: FAIL llama-cli --version does not report build 13418: {text.strip()!r}")
        return 1
    print("gate-b13418-stage: OK - b13418 staged, both assets checksum-verified, build 13418 runs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
