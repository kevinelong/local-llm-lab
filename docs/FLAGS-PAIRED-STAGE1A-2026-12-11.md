# Flags, paired (flags-paired-stage1a) - stage 1a, N=6

Measured **2026-12-11** with `instruments/repeats_grid.py`, one inference workload at a time.
Model `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`; baseline `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16`.

Control (baseline, 5 runs): ['16.80', '17.06', '17.26', '16.55', '17.72'] (spread 6.9 %).

Verdict rule per cell: sign test p < 0.05, paired 95 % CI excludes 0, |effect| >= 10 %.

**Multiplicity declared before the run:** 11 cells -> family-wise (Bonferroni) threshold **0.0045**. With N=6 the smallest reachable sign-test p is 0.0312, so stage 1 can screen but only stage 2 (N=9, p_min 0.0039) can be called family-wise.

| cell | baseline tok/s | cell tok/s | delta | 95 % CI | p | verdict |
|---|---:|---:|---:|---|---:|---|
| offload ncmoe=24 | 16.74 | 10.47 | -37.5 % | -11.11..-1.43 | 0.0312 | **RESOLVED** |
| offload ncmoe=32 | 16.85 | 19.56 | +16.1 % | +1.14..+4.29 | 0.0312 | **RESOLVED** |
| kv q8_0 | 18.07 | 17.33 | -4.1 % | -1.26..-0.23 | 0.2188 | **NOT RESOLVED** |
| batch 512 | 19.08 | 18.91 | -0.9 % | -0.93..+0.58 | 1.0000 | **NOT RESOLVED** |
| batch 2048 ub 128 | 19.50 | 19.61 | +0.6 % | -0.28..+0.50 | 0.6875 | **NOT RESOLVED** |

Every cell above is N paired runs, not one invocation. The rows are in the JSONL beside this doc.

