# A declared flag search on nimble-9b (2026-12-05)

Measured with `llama-bench`, one process per cell, `-p 512 -n 64 -r 3`, every cell recorded.

## Why this document exists

The claim under test: "I Let Qwen 4 Tune Its Own llama.cpp Settings - 4.8x Faster" (video `wavZYPxEZXo`, added 2026-12-05), which reports **4.8x and 2.1x** from tuning flags alone. Our own flags are habit, not measurement: `-t 16`, `-ngl 0 or 99`, KV `f16`, the default batch and ubatch. This run searches a declared grid over those five axes on this card and asks one question: **is a gain of that size sitting in the flags of a model this box actually serves?**

## Environment

| field | value |
| --- | --- |
| card | NVIDIA GeForce RTX 5070 |
| CPU | Intel(R) Core(TM) Ultra 9 285 |
| build | c56be864f (12383) |
| model | `C:/Users/kevin/ai_bench/staged-decisions-20261005/gguf/nimble--Bespoke-Nimble-9B-v3-Q4_K_M.gguf` |
| model type (from the bench) | qwen35 9B Q4_K - Medium |
| prompt / gen | -p 512 -n 64, -r 3 |
| date | 2026-12-05 |

## The declared space

Fourteen cells: the habit baseline, one-axis moves off it on the all-on-GPU and all-on-CPU arms, and a `q8_0` KV pair (which declares `-fa on`, because a build without the vector kernel converts q8_0 back to f16 and the cell would then be measuring nothing).

| axis | why it is here |
| --- | --- |
| `t` | CPU threads. Habit is 16 on this 24-core/24-logical box (2026-10-19 ladder: 8 threads 30.4 / 16 32.3 / 24 29.5 tok/s on a CPU-MoE workload), so 8 and 16 are both here and 24 is the CPU-only arm. |
| `b` | Logical batch. Default 2048; the stall-tuning video found 8192/4096 on a model bigger than the card, so a smaller batch is worth measuring here rather than assuming the default is right. |
| `ub` | Micro batch. Default 512; this is the value that gates the prompt compute buffer and every fused kernel decision, and the lab has measured a 1.2 -> 54.5 tok/s swing from it on one build. |
| `ngl` | GPU layers. The two ends our notes name: 99 (everything on the card) and 0 (CPU only). With a 5.88 GiB model on a 12 GiB card both ends fit, which is what makes the axis measurable rather than an OOM. |
| `kv` | KV cache type. Habit is f16; q8_0 halves the cache and changes text only at near ties, so it is a real candidate for the decode side. |
| `fa` | Flash attention. q8_0 KV is refused by the vector kernel on builds that do not compile it and is silently converted to f16, so every q8_0 cell declares `on` and the echo is checked rather than trusted. |

**Score, declared before the run:** the geometric mean of prompt tok/s and generation tok/s in the same cell. Both components are shown separately too, because a flag that doubles prefill and halves decode is not a win and a single ratio would hide that.

## Every cell

| cell | flags | pp tok/s | tg tok/s | geomean | vs baseline |
| --- | --- | ---: | ---: | ---: | ---: |
| `base-gpu` (baseline) | -t 16 -b 2048 -ub 512 -ngl 99 -ctk/-ctv f16 -fa auto | 5189.08 | 92.22 | 691.75 | 1.00x |
| `gpu-t8` | -t 8 -b 2048 -ub 512 -ngl 99 -ctk/-ctv f16 -fa auto | 5238.70 | 91.93 | 693.97 | 1.00x |
| `gpu-b512` | -t 16 -b 512 -ub 512 -ngl 99 -ctk/-ctv f16 -fa auto | 5171.59 | 92.37 | 691.16 | 1.00x |
| `gpu-ub256` | -t 16 -b 2048 -ub 256 -ngl 99 -ctk/-ctv f16 -fa auto | 4911.21 | 92.27 | 673.17 | 0.97x |
| `gpu-b512-ub256` | -t 16 -b 512 -ub 256 -ngl 99 -ctk/-ctv f16 -fa auto | 4940.25 | 92.19 | 674.87 | 0.98x |
| `gpu-q8` | -t 16 -b 2048 -ub 512 -ngl 99 -ctk/-ctv q8_0 -fa on | 5195.00 | 91.66 | 690.07 | 1.00x |
| `gpu-q8-t8-b512-ub256` | -t 8 -b 512 -ub 256 -ngl 99 -ctk/-ctv q8_0 -fa on | 4900.64 | 91.33 | 669.02 | 0.97x |
| `base-cpu` | -t 16 -b 2048 -ub 512 -ngl 0 -ctk/-ctv f16 -fa auto | 958.96 | 11.14 | 103.34 | 0.15x |
| `cpu-t8` | -t 8 -b 2048 -ub 512 -ngl 0 -ctk/-ctv f16 -fa auto | 947.27 | 9.02 | 92.42 | 0.13x |
| `cpu-t24` | -t 24 -b 2048 -ub 512 -ngl 0 -ctk/-ctv f16 -fa auto | 944.15 | 10.12 | 97.76 | 0.14x |
| `cpu-b512` | -t 16 -b 512 -ub 512 -ngl 0 -ctk/-ctv f16 -fa auto | 904.43 | 11.03 | 99.86 | 0.14x |
| `cpu-ub256` | -t 16 -b 2048 -ub 256 -ngl 0 -ctk/-ctv f16 -fa auto | 515.54 | 11.05 | 75.46 | 0.11x |
| `cpu-q8` | -t 16 -b 2048 -ub 512 -ngl 0 -ctk/-ctv q8_0 -fa on | 892.24 | 10.91 | 98.66 | 0.14x |
| `cpu-q8-t24` | -t 24 -b 2048 -ub 512 -ngl 0 -ctk/-ctv q8_0 -fa on | 995.02 | 10.40 | 101.70 | 0.15x |

Void cells are named with their reason and never scored. This is the "a declared flag is not a delivered one" check: `llama-bench` echoes `n_threads`, `n_batch`, `n_ubatch`, `n_gpu_layers`, `type_k`, `type_v` and `flash_attn` in its own JSON, and any cell where the echo differs from the request is void.

## Baseline and best, both measured

| | flags | pp tok/s | tg tok/s | geomean |
| --- | --- | ---: | ---: | ---: |
| habit baseline (`base-gpu`) | -t 16 -b 2048 -ub 512 -ngl 99 -ctk/-ctv f16 -fa auto | 5189.08 | 92.22 | 691.75 |
| best (`gpu-t8`) | -t 8 -b 2048 -ub 512 -ngl 99 -ctk/-ctv f16 -fa auto | 5238.70 | 91.93 | 693.97 |

## Verdict on the claim

Best over baseline: **1.00x** on the geomean (1.01x prompt, 1.00x generation). The typical within-cell spread was **1.7 %** (median across 14 scored cells) and the largest was **5.6 %** in `cpu-b512`, so the difference is **inside that noise** and no flag-only gain is established here.

The video's **4.8x** is a *refusal* on this box as a flag-only effect: the best cell in the whole declared space reaches 1.00x of the habit baseline. A 4.8x flag gain would have shown up as a cell 4.8 times the baseline; nothing within an order of that exists here.

**Where the lever actually is.** Within the all-on-GPU arm the geomean spans 1.04x (worst `gpu-q8-t8-b512-ub256`, best `gpu-t8`); within the all-on-CPU arm it spans 1.37x (worst `cpu-ub256`, best `base-cpu`). Between the arms - that is, offload alone - the gap is **6.72x**. So flag choice is a lever of a few percent once the model is placed well, and the large number a tuning video reports is the placement decision (GPU vs CPU, or CPU vs disk) wearing flags.

## Context stage (llama-bench has no `-c`)

Context is `n_prompt + n_gen + n_depth` in `llama-bench`, so the context axis is measured as a longer prompt for the habit baseline and the winner only. These numbers are **not** folded into the ranking: pp at 2048 and pp at 512 are different measurements.

| config | -p | pp tok/s | tg tok/s |
| --- | ---: | ---: | ---: |
| base-gpu | 2048 | 5170.39 | 92.63 |
| gpu-t8 | 2048 | 5177.26 | 92.47 |

## What this does not measure

- **Quality.** `llama-bench` writes synthetic tokens from a fixed seed and scores throughput only. A flag that changes answers is invisible here; `q8_0` KV in particular is a text-changing candidate and needs the 30/30 battery or a KLD run beside it before it is adopted.
- **Memory headroom.** `-ngl 99` on a 5.88 GiB model leaves room on a 12 GiB card; on a model that does not fit, the 99 arm of this grid would OOM and be void, which is why the two ends were chosen from what actually loads.
- **A second day.** One session, one box, one build. The within-cell spread is reported and used as the noise floor; a cross-day offset is not measured here.

Reproduce: `python instruments/tune_flags.py --bench <llama-bench.exe> --model C:/Users/kevin/ai_bench/staged-decisions-20261005/gguf/nimble--Bespoke-Nimble-9B-v3-Q4_K_M.gguf --label nimble-9b --out docs/TUNE-nimble-9b-2026-12-05.md`

