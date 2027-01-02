# Evidence: the-latest-llamacpp-tag-b13915-is-staged-with-checksum-verified-assets

Date: 2027-01-02. Task: stage the latest stageable llama.cpp tag numbered >= b13915 (Windows CUDA 13.5 x64
release assets) under `C:/Users/kevin/ai_bench/` with checksum verification and a STAGE.json in the
`staged-llamacpp-b13876` shape.

## Claim-time recheck: b13917 staged, not b13915

The row pooled b13915 (the first tag carrying #36394 fused radix TOP_K, plus #35454, #35455, #36538, #36086)
and said latest wins at claim time. Re-reading `https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=15`
at claim time (2027-01-02T15:30Z) showed two newer full-asset tags:

- **b13917** published `2027-01-02T15:23:24Z`, 35 assets, target_commitish
  `0ef1b2fa3ecc28d46507f290e1ebeef3b2c6360a`
- b13916 published `2027-01-02T15:06:16Z`, 35 assets

GitHub compare `b13915...b13917`: `status=ahead, ahead_by=2, behind_by=0`:

```
a63d4d3e82 deepseek41 : rebuild the small-batch mask when the window mask changes (#34914)
0ef1b2fa3e dflash : pick DFlash2 candidates on the CPU when the lm_head is split (#36372)
```

So b13917 is b13915 plus two commits and carries #36394 and the rest of the b13915 set. b13917 was staged
(the gate accepts any staged build `N >= 13915`); b13915 was not staged.

## Release metadata

Fetched from `https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b13917` into
`C:/Users/kevin/ai_bench/staged-llamacpp-b13917/release-b13917.json`:

- `tag_name`: `b13917`
- `published_at`: `2027-01-02T15:23:24Z`
- `target_commitish`: `0ef1b2fa3ecc28d46507f290e1ebeef3b2c6360a`
- assets: 35, including both Windows CUDA 13.5 x64 zips

Disk before download: C: 72.7 GiB free (`Get-PSDrive C` 78,012,190,720 B), D: 27.8 GiB free
(29,910,081,536 B). The two zips total 658,172,323 B (0.61 GiB) plus 56 extracted files in `bin/`, all on C:.

## Checksum verification

Both assets downloaded sequentially (one download workload at a time) with `curl -fL --retry 3` to
`C:/Users/kevin/ai_bench/staged-llamacpp-b13917/`. Local sha256 (sha256sum and Python hashlib) equals the
GitHub release asset digest:

| asset | size (B) | release digest | local sha256 | match |
|---|---:|---|---|---|
| `llama-b13917-bin-win-cuda-13.5-x64.zip` | 231,858,124 | `sha256:f4aeb55af4e3c9d22eab19b45cc3c03068a50e39a61e1a6d6c7ea8892c45f091` | `f4aeb55af4e3c9d22eab19b45cc3c03068a50e39a61e1a6d6c7ea8892c45f091` | yes |
| `cudart-llama-bin-win-cuda-13.5-x64.zip` | 426,314,199 | `sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` | `c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` | yes |

Extraction: both zips contain flat file lists (53 llama files + 3 CUDA DLLs: `cublas64_13.dll`,
`cublasLt64_13.dll`, `cudart64_13.dll`) and were extracted flat into `staged-llamacpp-b13917/bin/` (56 files,
same layout as `staged-llamacpp-b13876/bin`).

Files in `C:/Users/kevin/ai_bench/staged-llamacpp-b13917/`:

- `STAGE.json` - fields: `staged_at_local`, `purpose`, `release_api`, `tag_name`, `published_at`,
  `target_commitish`, `assets` (name, size, digest, local_sha256, match), `version_output`,
  `version_reading` (`build_id` 13917, `commit` `0ef1b2fa3`, `gate_satisfied` true)
- `release-b13917.json` - release API payload
- `version.txt`
- the two zip files
- `bin/` (56 files)

## Version reading

```
$ C:/Users/kevin/ai_bench/staged-llamacpp-b13917/bin/llama-cli.exe --version
version: 1.3.0-dev (build 13917, commit 0ef1b2fa3)
built with Clang 22.1.8 for Windows x86_64
```

(exit 0; printed to stderr on this Windows build)

## Checks run after the last edit

```
$ python tools/gate-b13915-stage.py
gate: OK - staged-llamacpp-b13917 staged, commit 0ef1b2fa3e, build 13917
gate exit=0
$ python tools/check-docs.py --root .
check-docs: ok
docs exit=0
```

The gate hashes both zips on disk, compares STAGE.json's `local_sha256` with the recorded GitHub digest and
`match: true`, checks the 40-hex `target_commitish`, and runs `bin/llama-cli.exe --version` to confirm
build 13917. No model was loaded and no benchmark was run in this row.
