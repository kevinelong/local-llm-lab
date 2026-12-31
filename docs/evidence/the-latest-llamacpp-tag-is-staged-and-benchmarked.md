# Evidence: newest llama.cpp tag b13876 checksum-staged, repack pair (default vs --repack 0) measured on the Qwen4 Q4_K_M pack

Date: 2026-12-31 (Windows local, UTC-8; ~20:10Z at claim)

Task: `the-latest-llamacpp-tag-is-staged-and-benchmarked`

## Claim-time re-check (latest wins)

`https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=6` read at claim time
(2026-12-31 ~12:10 local / ~20:10Z):

| tag | published_at | assets | target_commitish |
|---|---|---:|---|
| v1.3.0 | 2026-12-31T14:33:09Z | 1 | e805ea6e42950253a1e01e3eb66f7fb147d5648b |
| **b13876** | **2026-12-31T18:47:34Z** | **35** | **6ea86e84164929ef675bc0dbbfaef131f9117427** |
| b13875 | 2026-12-31T18:26:55Z | 35 | 08bf0f46550c84abdc97bd94e34c944899a69e69 |
| b13874 | 2026-12-31T18:10:31Z | 35 | 7b4e98e2c4df963fdcaed2dacd6cbd200a3d1ed1 |
| b13871 | 2026-12-31T17:36:03Z | 35 | 10bca5f4060f04e1841e6d40a8161a193834b123 |
| b13870 | 2026-12-31T17:13:22Z | 35 | 621e704f5143386f4639770ad9c48aad1491a1af |

b13876 is the newest build tag and the newest stageable release at claim time (v1.3.0 is
newer by created time but carries only 1 source asset, no Windows binaries). The row title
names b13876; no newer stageable tag appeared at claim time, so no re-targeting was needed.

## Staging and checksum verification

Staged fresh (not previously present) into `C:/Users/kevin/ai_bench/staged-llamacpp-b13876/`,
beside the previous `staged-llamacpp-b*` directories, from the GitHub release assets
(`https://github.com/ggml-org/llama.cpp/releases/download/b13876/...`). Release metadata
saved as `release-b13876.json`; both zip and cudart extracted into `bin/` (56 files).

| asset | bytes | GitHub digest (sha256) | local sha256 | match |
|---|---:|---|---|---|
| `llama-b13876-bin-win-cuda-13.5-x64.zip` | 231,363,123 | `83a8d1fc8f03d32928b0164de5635c90f0840c0a56d1191c085c7d4e78de1e63` | same | **true** |
| `cudart-llama-bin-win-cuda-13.5-x64.zip` | 426,314,199 | `c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` | same | **true** |

`STAGE.json` records `tag_name b13876`, `target_commitish
6ea86e84164929ef675bc0dbbfaef131f9117427`, both assets with `digest`, `local_sha256`,
`size`, `match: true`, and the `--version` reading. The cudart digest is the same file every
recent b-tag has shipped (`c2bf4cc2...`).

Build, from the extracted binary:

```
$ C:/Users/kevin/ai_bench/staged-llamacpp-b13876/bin/llama-cli.exe --version
version: 1.3.0-dev (build 13876, commit 6ea86e841)
built with Clang 22.1.8 for Windows x86_64
```

`llama-bench.exe` from the same `bin/` reports `build_number` 13876 and `build_commit`
`6ea86e841` in every invocation's JSON output; its `--help` exposes `--repack <0|1>`
(default 1), and the JSON `repack` field reads `true` on every default arm and `false` on
every `--repack 0` arm, so the arm is confirmed by the binary rather than assumed.

## Model (the staged Qwen pack)

`D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` - ggml-org
Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB (`qwen4exp 35B.A3B Q4_K - Medium`, 55.52 B params).
All three shards were re-hashed in this session (sha256sum, 32 s) and match the
b13810/b13793/b13762 record:

| shard | bytes | sha256 |
|---|---:|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | 10,948,032 | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | 27,989,660,224 | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | 4,897,230,240 | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

## Gates and placement

Read from Windows itself, not assumed:

- **Before** the recorded invocations: free physical **33,185 MiB (32.41 GiB)** against the
  9 GiB gate; commit free **19,294 MiB (18.84 GiB)** against the 8 GiB gate; GPU 2,479 MiB
  used at 0 %. Ollama resident but idle (pid 58384 on 11434), no `llama-server`, no Strata,
  WSL Ubuntu Stopped, no second benchmark process.
- **After** the sixth invocation: free physical **33,624 MiB (32.84 GiB)**, commit free
  **19,966 MiB (19.50 GiB)**, GPU 2,347 MiB at 0 %; no benchmark process left.
- One inference workload at a time: the six recorded invocations ran serially, one at a time,
  nothing else loaded. A discarded warm-up invocation (default arm) preceded them.
- GPU: NVIDIA GeForce RTX 5070 12,227 MiB (llama-bench reports 12,199 MiB), compute
  capability 12.0, driver/runtime 13.4; CPU backend `ggml-cpu-alderlake.dll`; CPU Intel Core
  Ultra 9 285 (8P+16E, 24 logical), `-t 16`; Windows 10.0.26300.
- Flags every arm: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3` - the
  same placement and flags as the b13810/b13793 rows (`-ncmoe 40` keeps 40 MoE layers'
  experts host-resident).

## Command lines

Only `--repack 0` varies between the two arms:

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13876/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 -o json
C:/Users/kevin/ai_bench/staged-llamacpp-b13876/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 -o json --repack 0
```

Order: **default, repack0, default, repack0, default, repack0** - three invocations per arm,
interleaved. Every invocation exited 0; wall time 19.0-19.4 s each. Raw JSON per invocation
and stderr are under `C:/Users/kevin/ai_bench/staged-llamacpp-b13876/bench-logs/`
(`b13876-json-arm<N>-<arm>.json`, `.err`, `b13876-interleaved-raw.json`, runner
`run-b13876.py`). The discarded warm-up (default, `-o json`, before the recorded sequence)
read pp512 463.98 ± 67.15 t/s, tg128 47.97 ± 0.80 t/s and warmed the OS file cache; the
recorded sequence therefore starts from a warm cache. Between-invocation statistics in
`results/b13876/repack-pair.json` are computed over the three invocation means; each
invocation itself prints the mean ± sd over `-r 3` repetitions.

## Results

Per invocation (mean ± sd over the `-r 3` repetitions printed by llama-bench):

| arm | invocation | pp512 t/s | tg128 t/s | wall s |
|---|---|---:|---:|---:|
| default | 1 | 456.71 ± 62.21 | 48.50 ± 0.69 | 19.4 |
| repack0 | 2 | 462.21 ± 62.86 | 48.15 ± 0.64 | 19.3 |
| default | 3 | 463.00 ± 62.99 | 47.78 ± 0.57 | 19.2 |
| repack0 | 4 | 461.83 ± 63.43 | 47.80 ± 0.23 | 19.3 |
| default | 5 | 462.73 ± 63.67 | 47.81 ± 0.63 | 19.1 |
| repack0 | 6 | 460.46 ± 57.24 | 47.93 ± 0.36 | 19.0 |

Summary over the three invocations per arm:

| arm | pp512 mean ± sd (t/s) | pp512 inv. means | pp512 median | tg128 mean ± sd (t/s) | tg128 inv. means | tg128 median |
|---|---|---|---:|---|---:|---:|
| **default** (repack on) | **460.81 ± 3.55** | 456.71, 463.00, 462.73 | 462.73 | **48.03 ± 0.41** | 48.50, 47.78, 47.81 | 47.81 |
| **repack0** (`--repack 0`) | **461.50 ± 0.92** | 462.21, 461.83, 460.46 | 461.83 | **47.96 ± 0.18** | 48.15, 47.80, 47.93 | 47.93 |

## Verdict

**On llama.cpp b13876 the repack pair is flat; the repack default changed nothing
measurable on this pack, flags and n = 3 invocations per arm.**

1. **pp512.** Default mean 460.81 t/s against `--repack 0` 461.50 t/s is **-0.15 %** on the
   means; medians 462.73 against 461.83 (**+0.19 %**). Both arms sit in the same 456.7-463.0
   t/s band, with between-invocation sd 3.55 (default) and 0.92 (repack0), and every
   invocation's within-run sd is 57-64 t/s (12-14 %) over its `-r 3` repetitions. The
   arms overlap; no pp512 repack effect is measurable.
2. **tg128.** Default mean 48.03 t/s against `--repack 0` 47.96 t/s (**+0.14 %**), medians
   47.81 against 47.93 - the arms overlap across their invocation ranges (default
   47.78-48.50, repack0 47.80-48.15). Within-invocation sd is 0.57-0.69 t/s on default and
   0.23-0.64 t/s on `--repack 0`, same size as the 0.07 t/s difference. **tg128 is equal
   between arms in this build.**
3. **Against the earlier rows.** The b13810 pair read 436.98 / 46.25 default against 411.14
   / 46.05 `--repack 0` over three invocations (with one pp512 outlier in repack0), b13793
   read 435.59 / 47.07 against 431.00 / 42.97 single-invocation, and the 2026-12-29 repeat
   row read 444.4 vs 445.2 pp512 and 47.36 vs 47.38 tg128. Today's b13876 default (460.81 /
   48.03) and repack0 (461.50 / 47.96) sit ~5 % above the b13810 band on pp512 and ~4 %
   above on tg128 - consistent with the b13810 default arm's own 436.98-462.73 spread and
   day-to-day variance; no build-level regression or gain is claimed from a cross-day
   comparison.
4. **Limits.** `-r 3` per invocation, three invocations per arm, one session, one prompt
   shape, one model, one card, warm OS cache (a discarded warm-up load preceded the
   sequence). pp512 within-invocation spread is ±57-64 t/s (12-14 %) and dominates every
   pp512 ratio. No quality or text-identity claim was made or measured in this row;
   llama-bench measures throughput only. GPU clock/thermal state and ambient host activity
   remain the dominant covariate and are declared above (wall times 19.0-19.4 s, same flags
   throughout).

## Check run after the last edit

```
$ python tools/gate-b13876-bench.py
gate: OK - newest llama.cpp tag staged (checksums) and repack pair measured
gate_exit=0
$ python tools/check-docs.py --root .
check-docs: 362 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-latest-llamacpp-tag-is-staged-and-benchmarked
check-docs: 66 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

## Not done, and why

- `scripts/plan-status.ps1` is absent from this worktree and from `C:/Users/kevin/local-llm-lab/scripts/`
  (the earlier staging row recorded the same). The one-line result is in this file and the
  turn note; `plan-state.db` was not touched.
- No newer stageable tag appeared at claim time (b13876 remained newest with binaries), so
  no further staging was done.
- Models were not deleted or modified; the staged b13876 directory and the Qwen4 pack were
  read only. D: free space was not touched by staging (the zips went to C:, 117 GiB free
  before; the two zips total 614 MiB).
