# Evidence: llama.cpp b13762 staged with checksum-verified Windows CUDA assets

Date: 2026-12-28 (Windows local, UTC-8)

Task: `the-latest-llamacpp-tag-b13762-is-staged-with-checksum-verified-assets`

## Claim-time re-check (rule: latest wins)

`gh api repos/ggml-org/llama.cpp/releases?per_page=10` at 2026-12-28T22:45Z (14:45 local):

| tag | published_at | assets | target_commitish |
|---|---|---:|---|
| b13773 | 2026-12-28T22:36:04Z | 13 | 9c19a8afd114b8ebb6ba2f95385e04df4213af9c |
| **b13762** | 2026-12-28T21:49:10Z | 36 | 5b90097e94a23f164010a16d061eb2eb60646785 |
| b13760 | 2026-12-28T20:46:08Z | 0 | (tag object only) |
| b13759 | 2026-12-28T16:03:08Z | 36 | fb64e154a6a6a0615c3520a5c24559a80794fd2d |

b13773 is newer but ships only 13 assets and **no `llama-b13773-bin-win-cuda-13.5-x64.zip`**: its
only `win` assets are `cudart-llama-bin-win-cuda-12.4-x64.zip`,
`cudart-llama-bin-win-cuda-13.5-arm64.zip` and `cudart-llama-bin-win-cuda-13.5-x64.zip`. There is no
Windows CUDA x64 llama build to stage, so **b13762 remains the latest stageable Windows CUDA
tag** and the row's target is unchanged. (b13773's win cudart digest
`sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` is the same file as b13762's.)

## What was staged

Staging directory: `C:/Users/kevin/ai_bench/staged-llamacpp-b13762` (C: drive; C: 115 GiB free at
claim, 114 GiB after staging). `staged-llamacpp-b13759` and `staged-llamacpp-b13418` untouched.

Release metadata read from GitHub at claim time (`release-b13762.json`, 69,580 B, HTTP 200):

| field | value |
|---|---|
| tag_name | b13762 |
| published_at | 2026-12-28T21:49:10Z |
| target_commitish | 5b90097e94a23f164010a16d061eb2eb60646785 |
| assets | 36 |

Two Windows CUDA 13.5 x64 assets downloaded from
`https://github.com/ggml-org/llama.cpp/releases/download/b13762/`:

| asset | size (B) | GitHub digest | local sha256 | match |
|---|---:|---|---|---|
| llama-b13762-bin-win-cuda-13.5-x64.zip | 230,808,991 | sha256:bfe7038508203c453f15a1e7b6f75c8c05102462f057679a28d20818f948f406 | bfe7038508203c453f15a1e7b6f75c8c05102462f057679a28d20818f948f406 | true |
| cudart-llama-bin-win-cuda-13.5-x64.zip | 426,314,199 | sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | true |

The cudart digest is unchanged from b13759/b13418
(`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba`). The llama zip grew
230,176,538 -> 230,808,991 B (+632,453 B) from b13759.

Both zips were extracted flat into `bin/` (53 + 3 = 56 files: llama-cli.exe, llama-bench.exe,
llama-server.exe, ggml-cuda.dll, ggml-cpu-*.dll, cublas/cublasLt/cudart DLLs), same layout as
`staged-llamacpp-b13759/bin/`.

`STAGE.json` written in the same shape as `staged-llamacpp-b13759/STAGE.json` (tag_name,
published_at, target_commitish, assets with size + digest + local_sha256 + match, version_output,
version_reading).

## Version check

```
$ C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-cli.exe --version
version: 1.2.0-dev (build 13762, commit 5b90097e9)
built with Clang 22.1.8 for Windows x86_64
```

(`version.txt` kept in the stage directory; commit prefix `5b90097e9` matches `target_commitish`
`5b90097e94a23f164010a16d061eb2eb60646785`.)

## Gate

```
$ python tools/gate-b13762-stage.py
gate-b13762-stage: OK - b13762 staged, both assets checksum-verified, build 13762 runs
exit 0
```

`tools/gate-b13762-stage.py` already existed on the branch base (committed with the row by
`b3b9fa0`) and was not modified; it checks tag_name, target_commitish, both asset digests against
the local files, bin/llama-cli.exe and bin/llama-bench.exe presence, and `"build 13762"` in
`llama-cli --version`.

## Not done, and why

- No benchmark, model load or build was run in this row; staging only.
- `scripts/plan-status.ps1 -Set ... -Note ...` was not run: the script is absent from this worktree,
  from `C:/Users/kevin/local-llm-lab/scripts/` (only `register-harvest-task.ps1`) and from
  `harness-lab/tools`, same as recorded for the 12-28 gate row. The result line is in the turn note
  and this file; `plan-state.db` untouched.

## What is now fragile

- b13773's Windows CUDA build asset may still be uploading (the b13762 asset count itself moved
  30 -> 36 while it was being read on 12-28). If a `llama-b13773-bin-win-cuda-13.5-x64.zip` appears,
  the next staging row should target b13773, not b13762.
- `tools/gate-b13762-stage.py` hard-codes b13762's tag, commit and digests; a re-target edits or
  replaces it in that row's own declared file.
