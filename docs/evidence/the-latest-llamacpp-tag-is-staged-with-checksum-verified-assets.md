# Evidence: the-latest-llamacpp-tag-is-staged-with-checksum-verified-assets

Date: 2026-12-17. Task: stage the newest llama.cpp tag `b13418` (Windows CUDA 13.5 x64 release
assets) under `C:/Users/kevin/ai_bench/staged-llamacpp-b13418` with checksum verification.

## What was staged

Release metadata (`release-b13418.json`, fetched from
`https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b13418`):

- `tag_name`: `b13418`
- `target_commitish`: `b06819177df7a0d97d7dbe69a9247c018278393d`
- `published_at`: `2026-12-17T14:19:32Z`

Disk before download: C: 213.88 GiB free, D: 112.06 GiB free; the two zips total
656,374,762 B (0.61 GiB) plus 56 extracted files in `bin/`.

Both assets downloaded to `staged-llamacpp-b13418/` and sha256-checked against the release digest:

| asset | size (B) | release digest | local sha256 | match |
|---|---:|---|---|---|
| `llama-b13418-bin-win-cuda-13.5-x64.zip` | 230,060,563 | `sha256:e330e083e2f7087127257dc9e7a96d48accf331c27af24b76f718dd00381817c` | `e330e083e2f7087127257dc9e7a96d48accf331c27af24b76f718dd00381817c` | yes |
| `cudart-llama-bin-win-cuda-13.5-x64.zip` | 426,314,199 | `sha256:c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` | `c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` | yes |

Note recorded because it cost a re-download: when this turn opened, `staged-llamacpp-b13418/` already
held the cudart zip (complete, hash matched) and a truncated `llama-b13418-...zip` of 192,409,600 B
(sha256 `dbb0d00c...`, not the release digest). It was removed and re-downloaded with `curl -fL`;
the fresh file is 230,060,563 B with the matching digest.

Extraction: both zips extracted flat into `staged-llamacpp-b13418/bin/` (same layout as
`staged-llamacpp-b13333/bin`), 56 files = 53 from the llama zip + 3 CUDA DLLs from the cudart zip
(`cublas64_13.dll`, `cublasLt64_13.dll`, `cudart64_13.dll`). `bin/llama-cli.exe` and
`bin/llama-bench.exe` are present (9,728 B thin launchers beside their `-impl.dll`).

`STAGE.json` written with `staged_at_local`, `purpose`, `release_api`, `tag_name`, `published_at`,
`target_commitish`, `assets` (name, size, digest, local_sha256, match), `version_output`,
`version_reading` (`build_id` 13418, `commit` b06819177, `gate_satisfied` true).

## Version reading

```
$ bin/llama-cli.exe --version
version: 1.2.0-dev (build 13418, commit b06819177)
built with Clang 22.1.8 for Windows x86_64
```

## Check run after the last edit

```
$ python tools/gate-b13418-stage.py
gate-b13418-stage: OK - b13418 staged, both assets checksum-verified, build 13418 runs
gate exit=0
```

No benchmark was run and no model was loaded in this row; the gate reads `STAGE.json`, hashes both
zips and runs `llama-cli --version` only. `tools/gate-b13418-stage.py` already carried the
acceptance checks in the row's seed commit `f2311e6` and was not modified by this turn.
