# Evidence: b13418 benchmarked on the Qwen4 pack against b13385

Date: 2026-12-17. Task: `the-b13418-build-is-benchmarked-on-the-qwen-pack`.
Latest-build test per the 2026-12-15 rule (test the latest, not the backlog): llama.cpp **b13418**
against **b13385**, same repack pair as the b13333 row (default repack vs `--repack 0`,
`llama-bench -p 512 -n 128 -r 3`, CUDA RTX 5070). All numbers below were measured in one session
on 2026-12-17; raw JSON is `results/b13418/repack-pair.json`.

## Builds

| build | version string | commit | release asset sha256 |
|---|---|---|---|
| **b13418** | `1.2.0-dev (build 13418, commit b06819177)` | `b06819177df7a0d97d7dbe69a9247c018278393d` | `llama-b13418-bin-win-cuda-13.5-x64.zip` `e330e083e2f7087127257dc9e7a96d48accf331c27af24b76f718dd00381817c` |
| **b13385** | `1.2.0-dev (build 13385, commit 451ada150)` | `451ada150871b11dc8efd4c0111421797f6323ea` | `llama-b13385-bin-win-cuda-13.5-x64.zip` `07ac73971ebe64a455cc4448b61ff6a323b79a61e80ed50e13fae8e7986a7980` |

Both staged under `C:/Users/kevin/ai_bench/staged-llamacpp-b13418/bin` and
`C:/Users/kevin/ai_bench/staged-llamacpp-b13385/bin`; staged manifests (`STAGE.json`) record the
checksum matches against the GitHub release; the cudart zip sha256
`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` is identical for both.

## Model (the staged Qwen pack)

`D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` - ggml-org
Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB (`qwen4exp 35B.A3B Q4_K - Medium`, 55.52 B params):

| shard | bytes | sha256 |
|---|---:|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | 10,948,032 | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | 27,989,660,224 | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | 4,897,230,240 | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

All three sha256 match the published ggml-org hashes (`3541f3a4...`, `5adee87d...`, `70d8ede7...`).

## Gates and placement

- Free physical 33.48-33.75 GiB (floor 9), commit free 19.74-19.84 GiB (floor 8), read before each arm.
- GPU: RTX 5070 12,199 MiB, compute capability 12.0; CPU backend `ggml-cpu-alderlake.dll`.
- `ollama ps` empty, no `llama-server` or Strata process; one inference workload at a time.
- Flags every arm: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3`.
- `llama-bench --help` in b13418 lists `--repack <0|1>` (default 1) and no `--no-repack`; the off
  arm is `--repack 0`, the same pair the b13333 row ran.

## Command lines and results

All four arms exited 0; each row is the mean ± standard deviation printed by `llama-bench` over
`-r 3` repetitions.

| build | arm | pp512 t/s | tg128 t/s | exit |
|---|---|---:|---:|---:|
| b13418 | default (repack on) | **460.53 ± 58.58** | **48.79 ± 0.43** | 0 |
| b13418 | `--repack 0` | **454.34 ± 65.86** | **48.38 ± 0.19** | 0 |
| b13385 | default (repack on) | **454.97 ± 60.64** | **48.75 ± 0.53** | 0 |
| b13385 | `--repack 0` | **449.72 ± 59.56** | **48.64 ± 0.41** | 0 |

Commands (only the binary path and `--repack 0` vary):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13418/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13418/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
C:/Users/kevin/ai_bench/staged-llamacpp-b13385/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13385/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
```

## Reading

1. **b13418 default vs b13385 default: flat within noise.** pp512 460.53 against 454.97
   (**+1.2 %**), inside the ±58-61 standard deviations; tg128 48.79 against 48.75 (**+0.08 %**),
   inside the ±0.43-0.53 standard deviations. No regression and no measurable gain on this pack.
2. **The repack arm is also flat on the CUDA placement.** `--repack 0` vs default: b13418 454.34 vs
   460.53 pp512 (-1.3 %) and 48.38 vs 48.79 tg128 (-0.8 %); b13385 449.72 vs 454.97 (-1.2 %) and
   48.64 vs 48.75 (-0.2 %). All differences sit inside the repetition std; the CPU repack GEMM is
   not the path these `-ngl 99 -ncmoe 40` runs are bound by.
3. **Cross-session drift is larger than the build difference.** The 2026-12-16 b13385 session
   (`results/qwen4-b13385-2026-12-16.md`) read 438.52 ± 60.43 pp512 and 45.72 ± 0.35 tg128; today
   the same b13385 build reads 454.97 / 48.75 (+3.8 % / +6.6 %). Only the same-session pair is
   compared above.
4. **Limits.** `-r 3` per arm, one session, one prompt shape; pp512 spread (±59-66) is ~13 %, so
   prefill changes below ~10 % are not resolvable here. No quality/identity claim was made or
   measured in this row (the b13333 pure-CPU KLD result stands for `--repack` numerically).

## Check run after the last edit

```
$ python tools/gate-b13418-results.py
gate: OK - b13418 repack pair recorded against b13385
$ python tools/gate.py --quick
```
