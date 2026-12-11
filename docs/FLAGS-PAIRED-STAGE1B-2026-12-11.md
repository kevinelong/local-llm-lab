# Flags, paired (flags-paired-stage1b) - stage 1b, N=6

Measured **2026-12-11** with `instruments/repeats_grid.py`, one inference workload at a time.
Model `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`; baseline `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16`.

Control (baseline, 5 runs): ['20.94', '20.60', '20.30', '20.35', '20.56'] (spread 3.1 %).

Verdict rule per cell: sign test p < 0.05, paired 95 % CI excludes 0, |effect| >= 10 %.

**Multiplicity declared before the run:** 11 cells -> family-wise (Bonferroni) threshold **0.0045**. With N=6 the smallest reachable sign-test p is 0.0312, so stage 1 can screen but only stage 2 (N=9, p_min 0.0039) can be called family-wise.

| cell | baseline tok/s | cell tok/s | delta | 95 % CI | p | verdict |
|---|---:|---:|---:|---|---:|---|
| flash-attn off | 20.09 | 20.20 | +0.5 % | -0.70..+0.91 | 0.6875 | **NOT RESOLVED** |
| threads 8 | 19.75 | 21.42 | +8.4 % | +0.95..+2.39 | 0.0312 | **NOT RESOLVED** |
| threads 24 | 20.09 | 19.04 | -5.3 % | -1.62..-0.49 | 0.0312 | **NOT RESOLVED** |
| best-of: ncmoe 32 + threads 16 | 18.84 | 22.24 | +18.0 % | +3.00..+3.79 | 0.0312 | **RESOLVED** |
| best-of: ncmoe 32 + kv q8_0 | 27.86 | 34.99 | +25.6 % | -0.83..+15.11 | 0.0312 | **NOT RESOLVED** |

Every cell above is N paired runs, not one invocation. The rows are in the JSONL beside this doc.

