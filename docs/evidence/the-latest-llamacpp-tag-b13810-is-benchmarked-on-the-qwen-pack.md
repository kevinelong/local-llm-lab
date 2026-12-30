# Evidence: llama.cpp b13810 benchmarked on the Qwen4 pack - default repack vs --repack 0

Date: 2026-12-29 (Windows local, UTC-8; 2026-12-30 UTC)

Task: `the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack`

## Claim-time re-check (latest wins)

`https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=8` read at claim time
(2026-12-29 ~18:45 local / 2026-12-30T02:45Z):

| tag | published_at | assets | target_commitish |
|---|---|---:|---|
| **b13810** | 2026-12-29T23:46:57Z | 36 | 2bbde6cd123cb9e344cb7fe4f58746c7f28a204d |
| b13809 | 2026-12-29T23:27:56Z | 36 | 836b3d2dc0e0247302759e9afa6eedb00b78f383 |
| b13808 | 2026-12-29T22:25:08Z | 36 | 3e9bf4a132b462e7400ad94fc9e012d27633d1df |
| b13807 | 2026-12-29T22:04:01Z | 1 | fb37e36ad41c5be9f3a2c2953e81856ae8a52bf5 |
| b13806 | 2026-12-29T21:25:52Z | 36 | 333ab2e26dcde7a169f85dade54aa1de3845265d |

b13810 is the newest release, carries 36 assets, and is the newest stageable tag. It was already
staged by the staging row at `C:/Users/kevin/ai_bench/staged-llamacpp-b13810` (checksum-verified
zip sha256 `2a3cc52466584f68a44306c59bdb2bafd0f6af91611ba20de95c5ce8e1aa39d8`, cudart
`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba`; `tools/gate-b13810-stage.py`
exits 0). No new staging was needed.

## Build

```
$ C:/Users/kevin/ai_bench/staged-llamacpp-b13810/bin/llama-cli.exe --version
version: 1.2.0-dev (build 13810, commit 2bbde6cd1)
built with Clang 22.1.8 for Windows x86_64
```

`llama-bench.exe` from the same `bin/` reports `build_number` 13810 and `build_commit`
`2bbde6cd1` in every invocation's JSON output; its `--help` exposes `--repack <0|1>`
(default 1), and the JSON `repack` field reads `true` on every default arm and `false` on every
`--repack 0` arm, so the arm is confirmed by the binary rather than assumed.

## Model (the staged Qwen pack)

`D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` - ggml-org
Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB (`qwen4exp 35B.A3B Q4_K - Medium`, 55.52 B params).
All three shards were re-hashed in this session (sha256sum, 24 s) and match the b13793/b13762
record:

| shard | bytes | sha256 |
|---|---:|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | 10,948,032 | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | 27,989,660,224 | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | 4,897,230,240 | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

## Gates and placement

All ten gates/floor conditions were read from Windows itself, not assumed:

- **Before** the six recorded invocations: free physical **31,643 MiB (30.90 GiB)** against the
  9 GiB gate; commit free **21,040 MiB (20.55 GiB)** against the 8 GiB gate; GPU 1,980 MiB used
  at 0 %. Ollama resident but idle (`ollama.exe` 58384), no `llama-server`, no Strata, WSL Ubuntu
  Stopped, no second benchmark process.
- **After** the sixth invocation: free physical **31,709 MiB (30.97 GiB)**, commit free
  **21,137 MiB (20.64 GiB)**, GPU 1,993 MiB at 0 %; no benchmark process left.
- One inference workload at a time: the six invocations ran serially, one at a time, nothing else
  loaded. Before them, the pack was loaded once by a discarded warm-up invocation (below).
- GPU: NVIDIA GeForce RTX 5070 12,227 MiB (llama-bench reports 12,199 MiB), compute capability
  12.0, driver/runtime 13.4; CPU backend `ggml-cpu-alderlake.dll`; CPU Intel Core Ultra 9 285
  (8P+16E, 24 logical), `-t 16`; Windows 10.0.26300.
- Flags every arm: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3` - the same
  placement and flags as the b13793/b13762 rows (`-ncmoe 40` keeps 40 MoE layers' experts
  host-resident).

## Command lines

Only `--repack 0` varies between the two arms:

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13810/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 -o json
C:/Users/kevin/ai_bench/staged-llamacpp-b13810/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 -o json --repack 0
```

Order: **default, repack0, default, repack0, default, repack0** - three invocations per arm,
interleaved. Every invocation exited 0; wall time 19.2-21.4 s each. Raw JSON per invocation and
stderr are under `C:/Users/kevin/ai_bench/staged-llamacpp-b13810/bench-logs/`
(`b13810-json-arm<N>-<arm>.json`, `.err`, and `b13810-interleaved-raw.json`). The discarded
warm-up (default, markdown output, before `-o json` was added) read pp512 300.57 ± 22.37 t/s,
tg128 44.68 ± 0.67 t/s and warmed the OS file cache; the recorded sequence therefore starts from
a warm cache. Between-invocation statistics in `results/b13810/results.json` are computed over
the three invocation means; each invocation itself prints the mean ± sd over `-r 3`
repetitions.

## Results

Per invocation (mean ± sd over the `-r 3` repetitions printed by llama-bench):

| arm | invocation | pp512 t/s | tg128 t/s | wall s |
|---|---|---:|---:|---:|
| default | 1 | 442.24 ± 57.27 | 47.90 ± 0.90 | 19.3 |
| repack0 | 2 | 448.86 ± 59.98 | 47.25 ± 0.61 | 19.2 |
| default | 3 | 432.20 ± 58.36 | 44.35 ± 1.04 | 20.0 |
| repack0 | 4 | 342.70 ± 44.65 | 44.31 ± 0.38 | 21.4 |
| default | 5 | 436.50 ± 57.16 | 46.51 ± 0.66 | 19.7 |
| repack0 | 6 | 441.87 ± 64.97 | 46.59 ± 0.53 | 19.5 |

Summary over the three invocations per arm:

| arm | pp512 mean ± sd (t/s) | pp512 inv. means | pp512 median | tg128 mean ± sd (t/s) | tg128 inv. means | tg128 median |
|---|---|---|---|---:|---|---:|
| **default** (repack on) | **436.98 ± 5.04** | 442.24, 432.20, 436.50 | 436.50 | **46.25 ± 1.79** | 47.90, 44.35, 46.51 | 46.51 |
| **repack0** (`--repack 0`) | **411.14 ± 59.38** | 448.86, 342.70, 441.87 | 441.87 | **46.05 ± 1.54** | 47.25, 44.31, 46.59 | 46.59 |

## Verdict

**On llama.cpp b13810 the repack pair is flat within the measurement spread; the open repack
question from b13793 is not closed by this build - it stays unresolved on this pack and flags.**

1. **pp512.** Default mean 436.98 t/s against `--repack 0` 411.14 t/s is **-5.9 %** on the means,
   but the whole difference is one outlier invocation: repack0 arm 4 read **342.70 t/s** where its
   other two invocations read 448.86 and 441.87 t/s (mean of those two 445.37 t/s, **+1.9 %** over
   default). Medians are 436.50 against 441.87 (**+1.2 %**). Every pp512 invocation carries a
   within-run sd of **44.7-65.0 t/s (13-15 %)**, roughly **12x** the +1.9 % between-arm gap
   excluding the outlier, and the arm 4 outlier's own sd (±44.65) is the same size as every other
   arm's. No reproducible pp512 repack effect is measurable at n = 3 invocations per arm.
2. **tg128.** Default mean 46.25 t/s against `--repack 0` 46.05 t/s (**-0.4 %**), medians 46.51
   against 46.59 t/s - the two arms overlap across their invocation ranges (default 44.35-47.90,
   repack0 44.31-47.25). Within-invocation sd is 0.66-1.04 t/s on default and 0.38-0.61 t/s on
   `--repack 0`; both between-invocation sd (1.79 / 1.54) are larger than the arm difference.
   **tg128 is equal between arms in this build.**
3. **Against the earlier rows.** The b13793 pair read 435.59 / 47.07 default against 431.00 / 42.97
   `--repack 0` (single invocation per arm), and the 2026-12-29 repeat row read 444.4 vs 445.2
   pp512 and 47.36 vs 47.38 tg128. Today's b13810 default (436.98 / 46.25 over three invocations)
   and repack0 (median 441.87 / 46.59) sit in the same band as those rows - no build-level
   regression or gain on this pack is visible either.
4. **Limits.** `-r 3` per invocation, three invocations per arm, one session, one prompt shape,
   one model, one card, warm OS cache (a discarded warm-up load preceded the sequence). pp512
   spread is ±45-65 t/s (13-15 %) within each invocation and dominates every pp512 ratio; one
   repack0 invocation is an outlier and is kept in the mean rather than dropped. No quality or
   text-identity claim was made or measured in this row; llama-bench measures throughput only.
   GPU clock/thermal state and ambient host activity remain the dominant covariate and are
   declared above (wall times 19.2-21.4 s, same flags throughout).

## Check run after the last edit

```
$ python tools/gate-b13810-results.py
gate: OK - b13810 results recorded for default vs repack0
gate_exit=0
$ python tools/check-docs.py --root .
check-docs: 351 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack
check-docs: 58 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

## Not done, and why

- `scripts/plan-status.ps1` is absent from this worktree and from `C:/Users/kevin/local-llm-lab/scripts/`
  (the staging row recorded the same). The one-line result is in this file and the turn note;
  `plan-state.db` was not touched.
- No newer tag appeared at claim time (b13810 remained newest), so no further staging was done.
- Models were not deleted or modified; the staged b13810 directory and the Qwen4 pack were read only.
