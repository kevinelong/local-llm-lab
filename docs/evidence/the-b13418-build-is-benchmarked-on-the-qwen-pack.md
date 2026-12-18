# Evidence: the-b13418-build-is-benchmarked-on-the-qwen-pack

Measured 2026-12-17. The latest llama.cpp tag **b13418** (`b06819177`) was benchmarked on the
staged Qwen4-35B-A3B Q4_K_M pack against **b13385** (`451ada150`) in one session, with and without
`--repack`, `llama-bench -p 512 -n 128 -r 3`, `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512`.

## What was measured

| build | arm | pp512 t/s | tg128 t/s | exit |
|---|---|---:|---:|---:|
| b13418 | default (repack on) | 460.53 ± 58.58 | 48.79 ± 0.43 | 0 |
| b13418 | `--repack 0` | 454.34 ± 65.86 | 48.38 ± 0.19 | 0 |
| b13385 | default (repack on) | 454.97 ± 60.64 | 48.75 ± 0.53 | 0 |
| b13385 | `--repack 0` | 449.72 ± 59.56 | 48.64 ± 0.41 | 0 |

- **b13418 default vs b13385 default: flat within noise** (+1.2 % pp512, +0.08 % tg128, both
  inside the repetition std).
- **Repack arm flat on the CUDA placement** (-1.3 % / -0.8 % on b13418; -1.2 % / -0.2 % on
  b13385, all inside std).
- **Cross-session drift exceeds the build difference**: b13385 read 438.52 / 45.72 in the
  2026-12-16 session against 454.97 / 48.75 today (+3.8 % / +6.6 %).

## Model and build hashes

- Model: `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`
  (ggml-org Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB):
  - shard 1 `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c`
  - shard 2 `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634`
  - shard 3 `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7`
- Build b13418: commit `b06819177df7a0d97d7dbe69a9247c018278393d`; release asset
  `llama-b13418-bin-win-cuda-13.5-x64.zip` sha256
  `e330e083e2f7087127257dc9e7a96d48accf331c27af24b76f718dd00381817c`.
- Build b13385: commit `451ada150871b11dc8efd4c0111421797f6323ea`; release asset
  `llama-b13385-bin-win-cuda-13.5-x64.zip` sha256
  `07ac73971ebe64a455cc4448b61ff6a323b79a61e80ed50e13fae8e7986a7980`.

Gates before each arm: free physical 33.48-33.75 GiB (floor 9), commit free 19.74-19.84 GiB
(floor 8); `ollama ps` empty, no llama-server or Strata process; one inference workload at a time.

## Proof

- Structure: `results/b13418/repack-pair.json` (4 runs, commands, exit codes, means/std, model
  sha256, build hashes); narrative `docs/evidence/b13418-results.md`.
- `python tools/gate-b13418-results.py` exits 0.
- `python tools/gate.py --quick` exits 0.

## Not done, and why

- No `--no-repack` flag: `llama-bench --help` in b13418 exposes only `--repack <0|1>` (default 1),
  so the off arm is `--repack 0`, matching the b13333 pair.
- No quality/identity measurement: this row is the throughput repack pair only; the b13333
  pure-CPU KLD result is unchanged.
- Raw per-arm `.out` logs left in `C:/Users/kevin/tmp/b13418-bench/` (outside the declared files);
  their numbers are copied into the JSON.
