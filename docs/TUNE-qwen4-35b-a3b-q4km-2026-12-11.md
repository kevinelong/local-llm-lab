# TUNE qwen4-35b-a3b-q4km - flags searched, not guessed

Measured **2026-12-11** with `C:\Users\kevin\tmp\llama-loop\build-ninja\bin\llama-bench.exe`, one inference workload at a time.
Model: `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`, engine build `?`.
Gates before every arm: free physical >= 9 GiB, commit headroom >= 8 GiB.

## The grid, declared before the run

Baseline (our habit for this pack): `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16`

| cell | flags | pp512 tok/s | tg128 tok/s |
|---|---|---:|---:|
| baseline | `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16` | 325.26 | 26.00 |
| offload ncmoe=24 | `-ngl 99 -ncmoe 24 -fa on -b 2048 -ub 512 -t 16` | 486.15 | 35.07 |
| offload ncmoe=32 | `-ngl 99 -ncmoe 32 -fa on -b 2048 -ub 512 -t 16` | 393.34 | 42.48 |
| flash-attn off | `-ngl 99 -ncmoe 40 -fa off -b 2048 -ub 512 -t 16` | 327.40 | 25.58 |
| kv q8_0 | `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16 -ctk q8_0 -ctv q8_0` | 310.29 | 22.11 |
| batch 512 | `-ngl 99 -ncmoe 40 -fa on -b 512 -ub 512 -t 16` | 387.08 | 27.10 |
| batch 2048 ub 128 | `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 128 -t 16` | 138.88 | 22.96 |
| threads 8 | `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 8` | 291.11 | 31.88 |
| threads 24 | `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 24` | 289.55 | 15.80 |
| best-of: ncmoe 32 + threads 16 | `-ngl 99 -ncmoe 32 -fa on -b 2048 -ub 512 -t 16` | 390.46 | 41.59 |
| best-of: ncmoe 32 + kv q8_0 | `-ngl 99 -ncmoe 32 -fa on -b 2048 -ub 512 -t 16 -ctk q8_0 -ctv q8_0` | 379.66 | 22.47 |

## Result

- **baseline** `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16`: pp 325.26, tg **26.00** tok/s
- **best** `-ngl 99 -ncmoe 32 -fa on -b 2048 -ub 512 -t 16` (offload ncmoe=32): pp 393.34, tg **42.48** tok/s
- ratio **1.63x** on decode (and 393.34 vs 325.26 pp)
- A gain this large is worth a confirmation run of baseline and best in both orders before it is quoted.

Every cell above is recorded, including the ones that lost. Re-run with the same command to reproduce.

## Confirmation - the 1.63x did not survive it, and that is the result

The tool asked for a confirmation of baseline vs best in both orders before quoting. It was run twice.

**B/A/A/B, r=5** (`-p 0 -n 128`): baseline 26.11, best **26.09**, best **34.81**, baseline 19.99.
The same config read 42.48 in the grid and 26.09/34.81 here - a 26-42 spread on one flag setting.

**Interleaved A/B x3, with `nvidia-smi memory.used` captured before every arm** (1,852-1,862 MiB used, i.e. stable,
not VRAM pressure from another process):

| iteration | `ncmoe 32` tg | `ncmoe 40` tg |
|---|---|---|
| 1 | 24.43 | 23.54 |
| 2 | 27.85 | 22.71 |
| 3 | 26.87 | 24.06 |
| **median** | **26.87** | **23.54** |

So on this pack (Q4_K_M 30.63 GiB), this card (RTX 5070, 12,199 MiB) and this engine (`59b7165`, CUDA 13.5.79):

- **`-ncmoe 32` is worth about 1.14x on decode, median** (26.87 vs 23.54), and the spread between individual runs is
  **-10 % to +20 %** on the same setting. Anything closer than ~20 % cannot be ranked by a single llama-bench cell.
- **The grid's 1.63x and 42.48 tok/s were an outlier**, not a finding. Quoted as a gain it would be wrong, which is
  exactly what this row exists to stop.
- **The video's 4.8x is refused on this substrate**: no flag cell moved the number by more than ~1.2x, and the largest
  movers were the ones that cost a whole axis (`-ub 128` collapsed prefill 325 -> 139; `-t 24` halved decode 26 -> 15.8).
- The failure mode is now named: **single-cell grids on this laptop GPU cannot separate 10-20 % differences**, because
  run-to-run variance is the same size. The instrument that fixes it is the pending row
  `the-repeats-protocol-is-a-script` (N runs at `-t 1`, paired comparison) - this measurement is its motivation, not a
  substitute.

Every number above is a recorded cell: the grid table, both confirmation orders, and the interleaved triple.

## Confirmed later the same day, through the repeat protocol

The paired follow-up is `docs/REPEATS-ncmoe-32-vs-40-2026-12-11.md`: **7/7 pairs won, +18.0 % (CI +2.17..+4.35 tok/s),
sign test p=0.0156, RESOLVED** against a declared 10 % threshold, with a 1.2 % control spread after a discarded warm-up.
So the honest number for `-ncmoe 32` vs `40` on this pack is **about +18 %**, not the 1.14x median this document
reported from a triple and not the 1.63x a single cell showed. The first protocol attempt was **VOID** (8.3 % control
spread from charging clock ramp-up to the control), which is why the tool now discards a warm-up run.

## Superseded by the paired grid

The whole grid was re-asked with every cell **paired** against the baseline (`docs/FLAGS-PAIRED-SUMMARY-2026-12-11.md`).
The single-shot numbers in the table at the top of this document are kept as history; the decisions are the paired
ones: `-ncmoe 32` **+15.2 %** (9/9, p=0.0039, family-wise over 11 cells), `-ncmoe 24` **-37.5 %**, `q8_0` -4.1 % (not
resolved), `threads 8` +8.4 % (real, below the 10 % threshold), `threads 24` -5.3 %, `ub 128` decode +0.6 % with the
prefill claim still single-shot.
