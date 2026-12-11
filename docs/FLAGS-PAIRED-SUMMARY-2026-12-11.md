# Flags, paired - the whole grid, every cell a paired comparison (2026-12-11)

The flags row measured one `llama-bench` invocation per cell and then could not trust it: the same `-ncmoe 32` read
42.48 in the grid, 26.09/34.81 in a confirmation, and 1.14x median in a triple. This re-asks **every cell of the same
declared grid** with `instruments/repeats_grid.py`, the grid arm of the repeat protocol.

## Method (declared before any cell ran)

- Baseline `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16`; each cell is the baseline with that cell's flags applied.
- Session: discarded warm-ups, then a **control** of the baseline (the void check), then **N interleaved pairs**
  (baseline, cell, baseline, cell, ...) per cell - drift lands on both arms, never on one.
- Per-cell verdict: sign test p < 0.05 **and** paired 95 % CI excludes 0 **and** |effect| >= the declared **10 %**
  practical threshold. Anything else is NOT RESOLVED.
- **Multiplicity declared, not discovered:** 11 cells -> Bonferroni 0.05/11 = **0.0045**. A sign test can reach only
  2/2^N, so N=6 (p=0.03125) can never clear it and **N=9 (p=0.0039) can**. Hence **stage 1 screens at N=6, stage 2
  confirms survivors at N=9** - and only stage 2 is a family-wise claim.
- Session tolerance: stage 1 ran while a VM was consuming ~9.6 cores, so its control tolerance was raised to a
  declared **10 %**; stage 2 ran quiet with the strict **5 %**.

## Stage 1 - eight cells (N=6)

| cell | baseline tok/s | cell tok/s | delta | 95 % CI | p | verdict |
|---|---:|---:|---:|---|---:|---|
| offload ncmoe=24 | 16.74 | 10.47 | **-37.5 %** | -11.11..-1.43 | 0.0312 | RESOLVED (a loss) |
| offload ncmoe=32 | 16.85 | 19.56 | **+16.1 %** | +1.14..+4.29 | 0.0312 | RESOLVED (screen) |
| kv q8_0 | 18.07 | 17.33 | -4.1 % | -1.26..-0.23 | 0.2188 | NOT RESOLVED |
| batch 512 | 19.08 | 18.91 | -0.9 % | -0.93..+0.58 | 1.0000 | NOT RESOLVED |
| batch 2048 ub 128 | 19.50 | 19.61 | +0.6 % | -0.28..+0.50 | 0.6875 | NOT RESOLVED |
| flash-attn off | 20.09 | 20.20 | +0.5 % | -0.70..+0.91 | 0.6875 | NOT RESOLVED |
| threads 8 | 19.75 | 21.42 | **+8.4 %** | +0.95..+2.39 | 0.0312 | NOT RESOLVED - below the 10 % threshold |
| threads 24 | 20.09 | 19.04 | -5.3 % | -1.62..-0.49 | 0.0312 | NOT RESOLVED - below the threshold |
| best-of: ncmoe 32 (duplicate) | 18.84 | 22.24 | **+18.0 %** | +3.00..+3.79 | 0.0312 | RESOLVED (screen) |
| best-of: ncmoe 32 + kv q8_0 | 27.86 | 34.99 | +25.6 % | -0.83..+15.11 | 0.0312 | NOT RESOLVED - CI crosses 0 |

## Stage 2 - the survivor, family-wise (N=9, quiet)

Warm-ups 36.75/36.47/36.92 (discarded); control **36.78 / 36.38 / 35.43 / 36.78 / 35.84** (spread 3.7 %).

| cell | baseline tok/s | cell tok/s | delta | 95 % CI | p | verdict |
|---|---:|---:|---:|---|---:|---|
| **offload ncmoe=32** | **36.55** | **42.11** | **+15.2 %** | **+5.03..+6.09** | **0.0039** | **RESOLVED** |

Pair differences: +5.58, +4.49, +6.29, +5.70, +4.92, +4.89, +6.38, +6.29, +5.51 - **9 of 9**, p=0.0039 < 0.0045, so it
survives the multiplicity correction over the eleven cells. This is the one flag decision the grid supports.

## What the paired grid overturns

| cell | single-shot said | paired says | why it matters |
|---|---|---|---|
| **ncmoe=24** | +35 % (35.07 vs 26.00) | **-37.5 %** | the single cell was measured while the card was not yet under the same pressure; paired, moving 8 more layers' experts onto a 12 GB card is a large *loss* |
| **kv q8_0** | -15 % (22.11 vs 26.00) | -4.1 %, p=0.22 | the first number was noise; q8_0 is not measurably worse here |
| **threads 8** | +23 % (31.88 vs 26.00) | +8.4 % | significant, consistent, but below the declared 10 % - recorded as "real and small", not as a decision |
| **threads 24** | -39 % (15.80 vs 26.00) | -5.3 % | same: the direction is right, the size was an artefact |
| **ub 128** | prefill collapses 325 -> 139 | decode +0.6 % | the protocol measures **decode**; the prefill claim is untouched and still single-shot |
| **ncmoe=32** | +63 % (42.48 vs 26.00) / 1.14x median | **+15.2 %** (CI +5.0..+6.1) | the real number, family-wise |

## The machine is part of the number

Stage 1 ran with `qemu-system-x86_64` using ~9.6 cores: the baseline drifted **16.8 -> 19.5 tok/s within one batch**
and 18.8 -> 27.9 in the next. Stage 2 ran with the VM gone: **36.6 tok/s**, and one warm-up was still not enough (first
control 35.4 vs 37.2 - it voided at 5.2 %). The fix is three warm-ups, and that is now the tool's documented
behaviour by example. The paired design protects the *comparison* against these drifts; nothing protects the *absolute*
rate, which is why every table above carries its state.

## Reproduce

```
python instruments/repeats_grid.py --bench <llama-bench.exe> --model <Q4_K_M pack> --n 6 --stage 1a --control-runs 5 --control-tol 0.10 --only "<cells>"
python instruments/repeats_grid.py --bench ... --n 9 --stage 2 --warmup 3 --control-runs 5 --control-tol 0.05 --only "offload ncmoe=32"
```

Selftest: `python instruments/repeats_grid.py --selftest` proves +18 % resolved, a -50 % cell resolved as a loss, +2 %
refused, rows complete, and the N=6/N=9 vs Bonferroni arithmetic.
