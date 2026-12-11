# Flags, paired (flags-paired-stage2) - stage 2, N=9

Measured **2026-12-11** with `instruments/repeats_grid.py`, one inference workload at a time.
Model `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`; baseline `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16`.

Control (baseline, 5 runs): ['36.78', '36.38', '35.43', '36.78', '35.84'] (spread 3.7 %).

Verdict rule per cell: sign test p < 0.05, paired 95 % CI excludes 0, |effect| >= 10 %.

**Multiplicity declared before the run:** 11 cells -> family-wise (Bonferroni) threshold **0.0045**. With N=9 the smallest reachable sign-test p is 0.0039, so stage 1 can screen but only stage 2 (N=9, p_min 0.0039) can be called family-wise.

| cell | baseline tok/s | cell tok/s | delta | 95 % CI | p | verdict |
|---|---:|---:|---:|---|---:|---|
| offload ncmoe=32 | 36.55 | 42.11 | +15.2 % | +5.03..+6.09 | 0.0039 | **RESOLVED** |

Every cell above is N paired runs, not one invocation. The rows are in the JSONL beside this doc.

