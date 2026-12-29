# Evidence: b13793 benchmarked on the Qwen4 pack against b13762

Date: 2026-12-29 (Windows local, UTC-8). Task:
`the-b13793-build-is-benchmarked-on-the-qwen-pack`.

Latest-build test per the 2026-12-15 rule: llama.cpp **b13793** (`e7cf04479`) against **b13762**
(`5b90097e9`), the same repack pair as the b13762 row (default repack vs `--repack 0`,
`llama-bench -p 512 -n 128 -r 3`, CUDA RTX 5070). Raw llama-bench output is
`results/b13793/repack-pair.json`; the unedited per-arm markdown prints are in
`C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bench-logs/` and
`C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bench-logs/b13762-20261229b-*.json` (`*.json` = stdout,
`*.err` = stderr).

## Latest tag re-checked at claim time

At 2026-12-29T10:16Z the llama.cpp releases list read: **b13795** (published 2026-12-29T10:14:14Z,
1 asset then, ubuntu cudart only), **b13793** (07:26:41Z, 36 assets), b13792 (00:07:23Z, 31 assets),
b13791 (12-28T23:52:06Z, 36 assets), b13789 (12-28T23:31:17Z, 2 assets). Re-checked at 10:36Z:
b13795 now has 18 assets, including `cudart-llama-bin-win-cuda-13.5-x64.zip`, but still **no**
`llama-b13795-bin-win-*-x64.zip` (only ubuntu, macos, android and linux llama builds), so **b13793
is still the latest stageable Windows CUDA tag** and this row's pair is b13793 vs b13762 as its
acceptance fixes it.

## Builds

| build | version string | commit | release asset sha256 |
|---|---|---|---|
| **b13793** | `1.2.0-dev (build 13793, commit e7cf04479)` | `e7cf044795a45a80a7882f2399a462ab7135e521` | `llama-b13793-bin-win-cuda-13.5-x64.zip` `e0e1c673cfb817618de6046e97704a85313448d50eaa020bfa7c5f176627edba` |
| **b13762** | `1.2.0-dev (build 13762, commit 5b90097e9)` | `5b90097e94a23f164010a16d061eb2eb60646785` | `llama-b13762-bin-win-cuda-13.5-x64.zip` `bfe7038508203c453f15a1e7b6f75c8c05102462f057679a28d20818f948f406` |

Staged under `C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bin` and
`.../staged-llamacpp-b13762/bin`; both carry the same cudart sha256
`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` (the b13793 staging row
verified both zips against their GitHub digests). `llama-bench --help` exposes only `--repack <0|1>`
(default 1) in both builds; the off arm is `--repack 0`.

## Model (the staged Qwen pack)

`D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` - ggml-org
Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB (`qwen4exp 35B.A3B Q4_K - Medium`, 55.52 B params).
All three shards were re-hashed again in this session (sha256sum, 64.9 s) and match:

| shard | bytes | sha256 |
|---|---:|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | 10,948,032 | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | 27,989,660,224 | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | 4,897,230,240 | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

## Gates and placement

- Before the sequence: free physical 33.48 GiB (floor 9), commit free 22.39 GiB (floor 8); after:
  33.28 / 21.95 GiB. GPU 1971 MiB idle -> 1952 MiB after. `ollama ps` empty, no `llama-server` or
  Strata process, WSL Stopped; one inference workload at a time.
- GPU: RTX 5070 12,227 MiB (nvidia-smi), compute capability 12.0, driver 13.4 (CUDA runtime 13.4);
  CPU backend `ggml-cpu-alderlake.dll`; CPU Intel Core Ultra 9 285 (8P+16E), `-t 16`.
- Flags every arm: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3`.
- Placement: `-ncmoe 40` keeps 40 MoE layers' experts host-resident (same layout as the b13762
  and b13759 rows).

## Command lines and results (the recorded runs)

All arms exited 0. Recorded entry per arm: the **third warm default invocation (r3)** for each
build (symmetric position after the cold load; the other warm invocations are in `repeats`), and
the single interleaved `--repack 0` invocation. Each row is the mean ± standard deviation printed
by `llama-bench` over `-r 3` repetitions.

| build | arm | pp512 t/s | tg128 t/s | exit |
|---|---|---:|---:|---:|
| b13793 | default (repack on), r3 | 435.59 ± 60.57 | 47.07 ± 0.58 | 0 |
| b13793 | `--repack 0` | 431.00 ± 60.33 | 42.97 ± 0.28 | 0 |
| b13762 | default (repack on), r3 | 438.74 ± 58.34 | 47.03 ± 0.47 | 0 |
| b13762 | `--repack 0` | 424.01 ± 52.39 | 44.19 ± 1.87 | 0 |

Commands (only the binary path and `--repack 0` vary):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
```

## Same-session repeats (recorded alongside the pair)

Order: cold first b13793 default, then interleaved pairs b13793/b13762 default (r1), b13793/b13762
`--repack 0`, default r2 pair, default r3 pair, default r4 pair, default r5 pair. Every observation
is in `runs`/`repeats` in `repack-pair.json`.

| build | arm | warm default runs (pp512 t/s) | warm default runs (tg128 t/s) | mean / median over 5 warm runs |
|---|---|---|---|---:|
| b13793 | default | 407.21, 426.73, 435.59, 454.35, 441.97 (cold first: 148.73) | 43.03, 45.41, 47.07, 46.95, 46.93 (cold: 33.20) | 433.17 / 435.59 pp512; 45.88 / 46.93 tg128 |
| b13762 | default | 415.40, 440.38, 438.74, 432.32, 436.58 | 46.27, 47.03, 47.03, 46.78, 46.85 | 432.68 / 436.58 pp512; 46.79 / 46.85 tg128 |

Excluding each build's first warm invocation (r2-r5), which still carried the post-cold recovery on
b13793: b13793 mean 439.66 pp512 / 46.59 tg128 against b13762 437.01 / 46.92 (**+0.6 % / -0.7 %**).
The b13762 arm reproduces the earlier same-day session (`results/b13762/repack-pair.json`:
default 436.96 / 47.09): today's b13762 warm median 436.58 / 46.85 is -0.1 % / -0.5 %.

## Reading

1. **Verdict: b13793 neither improves on nor regresses from b13762 on this pack and flags; the two
   builds are equal within noise.** Recorded r3 pair: pp512 435.59 against 438.74 (**-0.7 %**),
   tg128 47.07 against 47.03 (**+0.1 %**). Five warm default invocations: pp512 mean 433.17 against
   432.68 (**+0.1 %**), tg128 mean 45.88 against 46.79 (**-2.0 %**), and that tg128 gap is entirely
   b13793's first warm run (43.03) still recovering after the cold load - it read 45.41, 47.07,
   46.95, 46.93 on the next four, against b13762's flat 46.27-47.03; excluding the first warm run the
   means are 46.59 against 46.92 (**-0.7 %**). `--repack 0`: pp512 431.00 against 424.01 (**+1.6 %**),
   tg128 42.97 against 44.19 (**-2.8 %**), one invocation each. Every pp512 standard deviation is
   ±50-82 (~12-19 %) and the warm tg128 ranges overlap (b13793 46.93-47.07 after its first warm run
   against b13762 46.27-47.03); no difference here exceeds the measurement spread.
2. **Repack arm still unresolved.** On b13793 default 435.59 / 47.07 against `--repack 0`
   431.00 / 42.97; on b13762 438.74 / 47.03 against 424.01 / 44.19 - a single invocation per arm with
   ±52-60 pp512 spread, exactly as recorded on 2026-12-28 and 2026-12-29.
3. **Cold-vs-warm state, as before.** The first run after staging read 148.73 / 33.20 (cold OS
   cache), inside the 162-195 pp512 / 33-35 tg128 band recorded for b13418, b13759 and b13762. The
   first warm b13793 invocation still climbed (407.21 -> 426.73 -> 435.59 pp512, 43.03 -> 45.41 ->
   47.07 tg128); by r3-r5 both builds sit in the same 432-454 pp512 / 46.9-47.1 tg128 band.
4. **Limits.** `-r 3` per invocation, one session, one prompt shape, one model; pp512 spread
   ±50-82 (~12-19 %) dominates every pp512 ratio; one invocation per `--repack 0` arm; no quality or
   text-identity claim was made or measured in this row; run-to-run state (OS standby cache, other
   application working sets) is the dominant covariate and is declared above.

## Check run after the last edit

```
$ python tools/gate-b13793-results.py
gate: OK - b13793 repack pair recorded against b13762
gate_exit=0
$ python tools/check-docs.py --root .
check-docs: 337 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-b13793-build-is-benchmarked-on-the-qwen-pack
check-docs: 47 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```
