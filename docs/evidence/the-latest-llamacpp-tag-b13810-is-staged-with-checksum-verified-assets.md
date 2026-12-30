# Evidence: llama.cpp b13810 staged with checksum-verified Windows CUDA assets

Date: 2026-12-29 (Windows local, UTC-8; 2026-12-30 UTC)

Task: `the-latest-llamacpp-tag-b13810-is-staged-with-checksum-verified-assets`

## Claim-time re-check (latest wins)

`gh api repos/ggml-org/llama.cpp/releases?per_page=5` at 2026-12-30T01:51Z
(2026-12-29 17:51 local):

| tag | published_at | assets | target_commitish |
|---|---|---:|---|
| **b13810** | 2026-12-29T23:46:57Z | 36 | 2bbde6cd123cb9e344cb7fe4f58746c7f28a204d |
| b13809 | 2026-12-29T23:27:56Z | 36 | 836b3d2dc0e0247302759e9afa6eedb00b78f383 |
| b13808 | 2026-12-29T22:25:08Z | 36 | 3e9bf4a132b462e7400ad94fc9e012d27633d1df |
| b13807 | 2026-12-29T22:04:01Z | 1 | fb37e36ad41c5be9f3a2c2953e81856ae8a52bf5 |
| b13806 | 2026-12-29T21:25:52Z | 36 | 333ab2e26dcde7a169f85dade54aa1de3845265d |

b13810 is the newest release and carries 36 assets, including both Windows CUDA 13.5 x64
assets. It remains the latest stageable tag at claim time.

## What was staged

Staging directory: `C:/Users/kevin/ai_bench/staged-llamacpp-b13810` (C: drive; 113 GiB free
before staging). Earlier stage directories were not modified.

Release metadata saved as `release-b13810.json` from
`https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b13810`:

| field | value |
|---|---|
| tag_name | b13810 |
| published_at | 2026-12-29T23:46:57Z |
| target_commitish | 2bbde6cd123cb9e344cb7fe4f58746c7f28a204d |
| assets | 36 |

Two Windows CUDA 13.5 x64 assets downloaded from
`https://github.com/ggml-org/llama.cpp/releases/download/b13810/`:

| asset | size (B) | GitHub digest | local sha256 | match |
|---|---:|---|---|---|
| llama-b13810-bin-win-cuda-13.5-x64.zip | 230,791,162 | sha256:2a3cc52466584f68a44306c59bdb2bafd0f6af91611ba20de95c5ce8e1aa39d8 | 2a3cc52466584f68a44306c59bdb2bafd0f6af91611ba20de95c5ce8e1aa39d8 | true |
| cudart-llama-bin-win-cuda-13.5-x64.zip | 426,314,199 | sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | true |

The cudart zip is byte-identical to b13805's (`c2bf4cc2...`); the llama zip is
230,791,162 B against b13805's 230,797,161 B (-5,999 B).

Both zips were extracted flat into `bin/` (56 files: llama-cli.exe, llama-bench.exe,
llama-server.exe, ggml-cuda.dll, ggml-cpu-*.dll, cublas/cublasLt/cudart DLLs), same layout as
`staged-llamacpp-b13805/bin/`. `STAGE.json` written in the same shape as
`staged-llamacpp-b13805/STAGE.json`.

## Version check

```
$ C:/Users/kevin/ai_bench/staged-llamacpp-b13810/bin/llama-cli.exe --version
version: 1.2.0-dev (build 13810, commit 2bbde6cd1)
built with Clang 22.1.8 for Windows x86_64
```

The version line is written to **stderr** on this Windows build (stdout is empty, return code 0);
`version.txt` in the stage directory holds the captured output.

## Gate

The existing gate read only `subprocess.run(...).stdout`, so on first run it failed with
`llama-cli --version does not report a build number: ''` even though `--version` printed the
build to stderr. `tools/gate-b13810-stage.py` was changed to combine stdout and stderr before
matching `build <N>`. Nothing else in the gate was relaxed.

```
$ python tools/gate-b13810-stage.py
gate: OK - staged-llamacpp-b13810 staged, commit 2bbde6cd12, build 13810
exit 0
```

## Not done, and why

- No benchmark, model load or build was run in this row; staging only. The benchmark row is
  separate.
- `scripts/plan-status.ps1 -Set ... -Note ...` was not run: the script is absent from this
  worktree and from `C:/Users/kevin/local-llm-lab/scripts/`. The one-line result is recorded in
  the turn note and this file; `plan-state.db` was not touched.

## What is now fragile

- A newer stageable tag can appear at any time (b13810 was published 2026-12-29T23:46:57Z, less
  than two hours before this claim). The next staging row should re-check `releases` and target
  the newest tag with Windows CUDA 13.5 x64 assets.
- The gate accepts any staged `staged-llamacpp-b<N>` with `N >= 13810`, so a later staging
  directory will supersede this one automatically.
