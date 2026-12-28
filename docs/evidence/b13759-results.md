# Evidence: b13759 benchmarked on the Qwen4 pack against b13418

Date: 2026-12-28 (Windows local, UTC-8). Task:
`the-b13759-build-is-benchmarked-on-the-qwen-pack`.

Latest-build test per the 2026-12-15 rule: llama.cpp **b13759** (`fb64e154a`) against **b13418**
(`b06819177`), the same repack pair as the b13418 row (default repack vs `--repack 0`,
`llama-bench -p 512 -n 128 -r 3`, CUDA RTX 5070). Raw llama-bench JSON is
`results/b13759/repack-pair.json`; the unedited per-arm outputs are in
`C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bench-logs/` (`final-*.json`, `verbose-*.log`).

## Latest tag re-checked before running

At 2026-12-28 21:30Z the GitHub releases list read: newest tag **b13760**
(`2026-12-28T20:46:08Z`, **0 assets**, target `5f73971935fcf0c8a5fbd422d6423b9213c26948`), then
**b13759** (`2026-12-28T16:03:08Z`, **36 assets**), `b13758`, `b13755`, `b13754`. b13760 is
tag-only (no downloadable assets; the same shape b13755/b13516 had), so **b13759 remains the newest
tag with release assets** and is the build measured here.

## Builds

| build | version string | commit | release asset sha256 |
|---|---|---|---|
| **b13759** | `1.2.0-dev (build 13759, commit fb64e154a)` | `fb64e154a6a6a0615c3520a5c24559a80794fd2d` | `llama-b13759-bin-win-cuda-13.5-x64.zip` `ffcb26f303f1f82b21b5a3188fda4d15f9f1eca3924e033c3659e7bd56329d0e` |
| **b13418** | `1.2.0-dev (build 13418, commit b06819177)` | `b06819177df7a0d97d7dbe69a9247c018278393d` | `llama-b13418-bin-win-cuda-13.5-x64.zip` `e330e083e2f7087127257dc9e7a96d48accf331c27af24b76f718dd00381817c` |

Both staged under `C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bin` and
`.../staged-llamacpp-b13418/bin`; the cudart zip sha256
`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` is identical for both.
`llama-bench --help` in b13759 exposes only `--repack <0|1>` (default 1); the off arm is
`--repack 0`, matching the b13418 row.

## Model (the staged Qwen pack)

`D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` - ggml-org
Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB (`qwen4exp 35B.A3B Q4_K - Medium`, 55.52 B params).
All three shards were re-hashed on 2026-12-28 and match the published values:

| shard | bytes | sha256 |
|---|---:|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | 10,948,032 | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | 27,989,660,224 | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | 4,897,230,240 | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

## Gates and placement

- Before the final four-arm sequence: free physical 32.86 GiB (floor 9), commit free 21.03 GiB
  (floor 8); after: 36.16 GiB / 24.71 GiB. No llama-server or Strata process, `ollama ps` empty,
  WSL Stopped; one inference workload at a time.
- GPU: RTX 5070 12,199 MiB, compute capability 12.0, driver 617.24, CUDA runtime 13.4; CPU backend
  `ggml-cpu-alderlake.dll`; CPU Intel Core Ultra 9 285 (8P+16E), `-t 16`.
- Flags every arm: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3`.
- Placement (verbose load, both builds identical): 41/41 layers offloaded, `CUDA0 model buffer
  2581.46 MiB`, host-resident expert buffers `CPU_Mapped ... 10986.57 MiB` plus the other mapped
  buffers for `-ncmoe 40`; `CUDA0 compute buffer 524.09 MiB`.

## Command lines and results (the recorded runs)

All four arms exited 0; each row is the mean ± standard deviation printed by `llama-bench` over
`-r 3` repetitions.

| build | arm | pp512 t/s | tg128 t/s | exit |
|---|---|---:|---:|---:|
| b13759 | default (repack on) | 289.23 ± 81.17 | 36.95 ± 1.08 | 0 |
| b13759 | `--repack 0` | 407.93 ± 59.88 | 37.33 ± 2.22 | 0 |
| b13418 | default (repack on) | 180.00 ± 43.66 | 32.38 ± 3.02 | 0 |
| b13418 | `--repack 0` | 191.74 ± 42.45 | 33.04 ± 3.14 | 0 |

Commands (only the binary path and `--repack 0` vary):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
C:/Users/kevin/ai_bench/staged-llamacpp-b13418/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13418/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
```

## Same-session repeats (recorded alongside the pair)

The session was not quiet: repeated default-flag runs (same commands, `-r 3` each) split by build
consistently. Every observation is in `runs`/`repeats` in `repack-pair.json`.

| build | arm | runs (pp512 t/s) | runs (tg128 t/s) | median pp512 / tg128 |
|---|---|---|---|---:|
| b13759 | default | 169.77, 449.04, 429.84, 427.38, 435.62, 289.23 | 32.96, 42.22, 41.57, 42.82, 42.07, 36.95 | 429.84 / 42.07 |
| b13418 | default | 162.85, 195.49, 188.06, 193.74, 193.34, 180.00 | 33.32, 34.40, 32.46, 34.10, 34.27, 32.38 | 193.34 / 34.10 |
| b13759 | `--repack 0` | 448.29, 407.93 | 42.87, 37.33 | 428.11 / 40.10 |
| b13418 | `--repack 0` | 183.97, 191.74 | 33.19, 33.04 | 187.86 / 33.12 |

Distribution-free reading of the six default runs per build: pp512 ranges are disjoint (lowest
warm b13759 289.23 > highest b13418 195.49); tg128 ranges are disjoint (lowest b13759 36.95 >
highest b13418 34.40). The very first b13759 default run (169.77 / 32.96) was taken with the model
file not yet in the OS standby cache and matches b13418's band.

## Reading

1. **Verdict: in this session b13759 improves on b13418, with no regression in either metric.**
   On the recorded pair, default arms: pp512 289.23 against 180.00 (**+60.7 %**), tg128 36.95
   against 32.38 (**+14.1 %**). Repack-0 arms: pp512 407.93 against 191.74 (**+112.8 %**), tg128
   37.33 against 33.04 (**+13.0 %**). On the same-session medians of all six default runs:
   pp512 429.84 against 193.34 (**2.22x**), tg128 42.07 against 34.10 (**+23.4 %**). The direction
   holds in every same-session observation (6/6 default runs each build, 2/2 repack-0).
2. **What the difference is (and is not).** It is not a compute-kernel speedup: the very first
   b13759 run on a cold file cache read 169.77 / 32.96, the same band as b13418. It tracks the
   mmap startup prefetch. `llama-bench -v` load times: b13418 17.47 s then 21.06 s; b13759 5.80 s
   then 7.28 s. Disk reads sampled at 1 s during a `-r 1` run: b13418 7.81 GB total, peak
   1.96 GB/s; b13759 0.10 GB, peak 0.07 GB/s. Between the two tags, llama.cpp contains
   **#35518** (`38eff1303a14f3a2e8fd0f8a3258622b5d633299`, merged 2026-12-25, first tag b13698 per
   the 2026-12-25 scan): *skip startup mmap prefetch when MoE experts are host-resident* - it
   sets `prefetch = false` when host `exps.weight` tensors exist, which is exactly our `-ncmoe 40`
   placement. So b13418 prefetches the whole 30.63 GiB file at load (then still re-reads ~7.8 GB
   from disk during the run on this 63 GiB box), while b13759 skips the prefetch and serves warm
   pages from the OS cache. Named as the likely mechanism from the source diff plus the measured
   load/IO split; not a single-commit A/B (no build with #35518 reverted was made).
3. **Repack arm unresolved, as before.** On b13759: default median 429.84 / 42.07 against
   `--repack 0` 428.11 / 40.10 (final pair 289.23 / 36.95 against 407.93 / 37.33) - the default
   arm fell lower in the final pair than either repack-0 run, and the spread exceeds the difference.
   On b13418: 180.00 / 32.38 against 191.74 / 33.04. No repack effect is resolvable at `-r 3` here.
4. **Against the 2026-12-17 record.** `results/b13418/repack-pair.json` recorded b13418 at
   460.53 / 48.79 (default) and b13385 at 454.97 / 48.75. Today b13759's warm repeats reach
   427-449 pp512 (3-7 % below 460.53) and 42.1-42.8 tg128 (~13 % below 48.79), while today's
   b13418 never exceeds 195.49 / 34.40. Absolute numbers are therefore not comparable across
   sessions; only the same-session pair is used for the verdict, and the 12-17 record is noted,
   not re-interpreted as a build regression.
5. **Limits.** `-r 3` per arm, one session, one prompt shape, one model; pp512 spread is ±42-81
   (~13-23 %) and tg128 ±0.4-3.7; no quality or text-identity claim was made or measured in this
   row; run-to-run state (OS standby cache, other application working sets) is the dominant
   covariate and is declared above.

## Check run after the last edit

```
$ python tools/gate-b13759-results.py
gate: OK - b13759 repack pair recorded against b13418
$ python tools/check-docs.py --root .
check-docs: ... markdown file(s) under ...
check-docs: ... row(s), ...
check-docs: ok
```
