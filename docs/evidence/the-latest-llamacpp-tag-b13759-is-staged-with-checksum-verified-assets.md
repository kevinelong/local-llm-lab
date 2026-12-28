# Evidence: llama.cpp b13759 staged with checksum-verified Windows CUDA assets

Date: 2026-12-28 (Windows local, UTC-8)

Task: `the-latest-llamacpp-tag-b13759-is-staged-with-checksum-verified-assets`

## What was staged

Staging directory: `C:/Users/kevin/ai_bench/staged-llamacpp-b13759` (C: drive; D: is being filled by
the DeepSeek archive). `staged-llamacpp-b13418` was left untouched as the benchmark baseline.

Release metadata read from GitHub at claim time (`release-b13759.json`, 81,493 B, HTTP 200):

| field | value |
|---|---|
| tag_name | b13759 |
| published_at | 2026-12-28T16:03:08Z |
| target_commitish | fb64e154a6a6a0615c3520a5c24559a80794fd2d |
| assets | 36 |

Two Windows CUDA 13.5 x64 assets downloaded from
`https://github.com/ggml-org/llama.cpp/releases/download/b13759/`:

| asset | size (B) | GitHub digest | local sha256 | match |
|---|---:|---|---|---|
| llama-b13759-bin-win-cuda-13.5-x64.zip | 230,176,538 | sha256:ffcb26f303f1f82b21b5a3188fda4d15f9f1eca3924e033c3659e7bd56329d0e | ffcb26f303f1f82b21b5a3188fda4d15f9f1eca3924e033c3659e7bd56329d0e | true |
| cudart-llama-bin-win-cuda-13.5-x64.zip | 426,314,199 | sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba | true |

The cudart digest is unchanged from b13418
(`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba`).

Both zips were extracted flat into `bin/` (56 files: llama-cli.exe, llama-bench.exe, llama-server.exe,
ggml-cuda.dll, ggml-cpu-*.dll, cublas/cublasLt/cudart DLLs).

`STAGE.json` written in the same shape as `staged-llamacpp-b13418/STAGE.json` (tag_name,
published_at, target_commitish, assets with digest + local_sha256 + match, version_output,
version_reading).

## Version check

```
$ C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bin/llama-cli.exe --version
version: 1.2.0-dev (build 13759, commit fb64e154a)
built with Clang 22.1.8 for Windows x86_64
```

## Gate

```
$ python tools/gate-b13759-stage.py
gate-b13759-stage: OK - b13759 staged, both assets checksum-verified, build 13759 runs
exit 0
```

`tools/gate-b13759-stage.py` already existed on the branch base and was not modified; it checks
tag_name, target_commitish, both asset digests against the local files, bin/llama-cli.exe and
bin/llama-bench.exe presence, and `"build 13759"` in `llama-cli --version`.

## Not done

No benchmark, model load, or build was run in this row; staging only. The follow-on rows
(`the-b13759-build-is-benchmarked-on-the-qwen-pack`,
`the-llamacpp-gate-names-b13759-and-its-readbacks`) are separate entries.
