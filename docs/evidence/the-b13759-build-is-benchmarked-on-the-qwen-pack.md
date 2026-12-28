# Evidence: the-b13759-build-is-benchmarked-on-the-qwen-pack

Measured 2026-12-28 (Windows local, UTC-8). The latest llama.cpp tag with release assets,
**b13759** (`fb64e154a`, published 2026-12-28T16:03:08Z; `b13760` is newer but tag-only with 0
assets), was benchmarked on the staged Qwen4-35B-A3B Q4_K_M pack against **b13418**
(`b06819177`) in one session, with and without `--repack`, `llama-bench -p 512 -n 128 -r 3`,
`-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512`.

## What was measured (the recorded four-arm pair)

| build | arm | pp512 t/s | tg128 t/s | exit |
|---|---|---:|---:|---:|
| b13759 | default (repack on) | 289.23 ± 81.17 | 36.95 ± 1.08 | 0 |
| b13759 | `--repack 0` | 407.93 ± 59.88 | 37.33 ± 2.22 | 0 |
| b13418 | default (repack on) | 180.00 ± 43.66 | 32.38 ± 3.02 | 0 |
| b13418 | `--repack 0` | 191.74 ± 42.45 | 33.04 ± 3.14 | 0 |

- **Verdict: b13759 improves on b13418 in this session, no regression in either metric.**
  Default arms: pp512 +60.7 %, tg128 +14.1 %; same-session medians of six default runs each:
  pp512 429.84 vs 193.34 (2.22x), tg128 42.07 vs 34.10 (+23.4 %); ranges disjoint in both metrics.
- **Mechanism is the skipped startup mmap prefetch, not a kernel speedup:** b13418 load 17.5-21.1 s
  and ~7.8 GB disk reads during a run; b13759 load 5.8-7.3 s and ~0.1 GB on warm runs; b13759's
  first cold run read 169.77 / 32.96 (b13418 band). Between the tags is #35518
  (`38eff1303a`, merged 2026-12-25, first tag b13698), which skips the mmap prefetch when MoE
  experts are host-resident (`-ncmoe 40`).
- **Repack arm unresolved:** default vs `--repack 0` differences sit inside the run-to-run spread
  on both builds.
- **Against the 2026-12-17 b13418 record (460.53 / 48.79):** not comparable across sessions; today
  b13759 warm repeats read 427-449 / 42.1-42.8 and today's b13418 never exceeds 195.49 / 34.40.

## Model and build hashes

- Model: `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`
  (ggml-org Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB), all three sha256 re-hashed 2026-12-28:
  - shard 1 `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c`
  - shard 2 `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634`
  - shard 3 `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7`
- Build b13759: commit `fb64e154a6a6a0615c3520a5c24559a80794fd2d`; release asset
  `llama-b13759-bin-win-cuda-13.5-x64.zip` sha256
  `ffcb26f303f1f82b21b5a3188fda4d15f9f1eca3924e033c3659e7bd56329d0e`.
- Build b13418: commit `b06819177df7a0d97d7dbe69a9247c018278393d`; release asset
  `llama-b13418-bin-win-cuda-13.5-x64.zip` sha256
  `e330e083e2f7087127257dc9e7a96d48accf331c27af24b76f718dd00381817c`.

Gates: free physical 32.86 GiB before the pair (floor 9), commit free 21.03 GiB (floor 8), after
36.16 / 24.71 GiB; `ollama ps` empty, no llama-server or Strata process, WSL Stopped; one
inference workload at a time.

## Proof

- Structure: `results/b13759/repack-pair.json` (4 recorded runs with command, exit code, reps,
  pp512/tg128 mean±std; same-session repeats list; model sha256; build hashes; summary).
- Narrative: `docs/evidence/b13759-results.md`.
- `python tools/gate-b13759-results.py` exits 0.
- `python tools/check-docs.py --root .` exits 0.

## Not done, and why

- No quality/identity measurement: throughput repack pair only.
- No single-commit A/B of #35518: the mechanism is named from the source diff plus the measured
  load-time and disk-read split, not from a reverted build.
- Raw per-arm JSON/monitor logs left in
  `C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bench-logs/` (outside the declared files).
