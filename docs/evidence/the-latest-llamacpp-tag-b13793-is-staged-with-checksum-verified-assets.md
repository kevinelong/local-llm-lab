# Evidence: llama.cpp b13793 staged with checksum-verified Windows CUDA assets

Date: 2026-12-29 (Windows local, UTC-8)

Task: `the-latest-llamacpp-tag-b13793-is-staged-with-checksum-verified-assets`

## Claim-time re-check (rule: latest wins)

`gh api repos/ggml-org/llama.cpp/releases?per_page=5` at 2026-12-29T10:16Z (02:16 local):

| tag | published_at | assets | target_commitish |
|---|---|---:|---|
| b13795 | 2026-12-29T10:14:14Z | 1 | b20d25c0039729d5377509de1e1cd3fb6fe7e910 |
| **b13793** | 2026-12-29T07:26:41Z | 36 | e7cf044795a45a80a7882f2399a462ab7135e521 |
| b13792 | 2026-12-29T00:07:23Z | 31 | 4ce0974e706b419540b3b3e94d08210963761654 |
| b13791 | 2026-12-28T23:52:06Z | 36 | fb89eb95f8936e56d5ca22241a37f5cb1075dadb |
| b13789 | 2026-12-28T23:31:17Z | 2 | d28954c3cdfdc2ffb4c10aa79f0b979a03362a64 |

b13795 is newer but ships **one** asset only, `cudart-llama-b13795-bin-ubuntu-cuda-12.8-x64.tar.gz`;
it has no `llama-b13795-bin-win-cuda-13.5-x64.zip` and no Windows cudart. There is no Windows CUDA
x64 llama build to stage, so **b13793 remains the latest stageable Windows CUDA tag** and the row's
target is unchanged. (b13792 also has a Windows CUDA 13.5 x64 pair; it is older than b13793.)

## What was staged

Staging directory: `C:/Users/kevin/ai_bench/staged-llamacpp-b13793` (C: drive; 114 GiB free before and
after staging). `staged-llamacpp-b13762`, `staged-llamacpp-b13759` and `staged-llamacpp-b13418` untouched.

Release metadata read from GitHub at claim time (`release-b13793.json`, 69,665 B, HTTP 200):

| field | value |
|---|---|
| tag_name | b13793 |
| published_at | 2026-12-29T07:26:41Z |
| target_commitish | e7cf044795a45a80a7882f2399a462ab7135e521 |
| assets | 36 |

Two Windows CUDA 13.5 x64 assets downloaded from
`https://github.com/ggml-org/llama.cpp/releases/download/b13793/`:

| asset | size (B) | GitHub digest | local sha256 | match |
|---|---:|---|---|---|
| llama-b13793-bin-win-cuda-13.5-x64.zip | 230,871,160 | sha256:e0e1c673cfb817618de6046e97704a85313448d50eaa020bfa7c5f176627edba | e0e1c673cfb817618de6046e97704a85313448d50eaa020bfa7c5f176627edba | true |
| cudart-llama-bin-win-cuda-13.5-x64.zip | 426,314,199 | sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | true |

The cudart digest and size are unchanged from b13762
(`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba`). The llama zip grew
230,808,991 -> 230,871,160 B (+62,169 B) from b13762.

Both zips were extracted flat into `bin/` (56 files: llama-cli.exe, llama-bench.exe, llama-server.exe,
ggml-cuda.dll, ggml-cpu-*.dll, cublas/cublasLt/cudart DLLs), same layout as
`staged-llamacpp-b13762/bin/`.

`STAGE.json` written in the same shape as `staged-llamacpp-b13762/STAGE.json` (tag_name,
published_at, target_commitish, assets with size + digest + local_sha256 + match, version_output,
version_reading).

## Version check

```
$ C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bin/llama-cli.exe --version
version: 1.2.0-dev (build 13793, commit e7cf04479)
built with Clang 22.1.8 for Windows x86_64
```

(`version.txt` kept in the stage directory; commit prefix `e7cf04479` matches `target_commitish`
`e7cf044795a45a80a7882f2399a462ab7135e521`.)

## Gate

```
$ python tools/gate-b13793-stage.py
gate-b13793-stage: OK - b13793 staged, assets checksum-verified, build 13793 runs
exit 0
```

`tools/gate-b13793-stage.py` already existed on the branch base (committed with the row by
`0ee7b29`) and was not modified; it checks tag_name, target_commitish, both asset digests against
the local files, bin/llama-cli.exe and bin/llama-bench.exe presence, and `"build 13793"` in
`llama-cli --version`.

## Not done, and why

- No benchmark, model load or build was run in this row; staging only. The benchmark row
  (`the-b13793-build-is-benchmarked-on-the-qwen-pack`) is separate.
- `scripts/plan-status.ps1 -Set ... -Note ...` was not run: the script is absent from this worktree
  and from `C:/Users/kevin/local-llm-lab/scripts/`, same as recorded for the 12-28 and 12-29 b13762
  rows. The result line is in the turn note and this file; `plan-state.db` untouched.

## What is now fragile

- b13795's Windows CUDA build asset may still be uploading (its asset count is 1 at 10:14Z, three
  minutes after publication). If a `llama-b13795-bin-win-cuda-13.5-x64.zip` appears, the next staging
  row should target b13795, not b13793.
- `tools/gate-b13793-stage.py` hard-codes b13793's tag, commit and digests; a re-target edits or
  replaces it in that row's own declared file.
