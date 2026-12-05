# A declared llama.cpp flag search, measured (the-flags-are-searched-not-guessed, 2026-12-05)

## Why it exists

The row's source is "I Let Qwen 4 Tune Its Own llama.cpp Settings - 4.8x Faster" (`wavZYPxEZXo`, added
2026-12-05), which reports **4.8x and 2.1x** from tuning llama.cpp flags. Our own flags are habit: `-t 16`,
`-ngl 0 or 99`, KV `f16`, the default batch and ubatch. Either a gain of that size sits unclaimed in the flags of a
model this box serves, or the claim does not transfer - and both answers need a measurement, not an opinion.

## What was built

`instruments/tune_flags.py` - a declared 14-cell grid over threads / batch / ubatch / KV type / offload, one
`llama-bench` process per cell, every cell recorded, scored on the **geometric mean of prompt and generation tok/s
from the same cell** (declared before the run; the components are printed separately because a flag that doubles
prefill and halves decode is not a win).

It refuses, each by name, so a wrong number cannot be produced quietly:

- a cell whose bench process fails -> `bench failed: exit N`;
- no prompt row / no generation row -> `no pp row` / `no tg row`;
- a non-finite or non-positive rate -> `bad rate`;
- **a flag that was asked for and not delivered** -> `not delivered: <axis> asked X, bench ran Y`. `llama-bench`
  echoes `n_threads`, `n_batch`, `n_ubatch`, `n_gpu_layers`, `type_k`, `type_v` and `flash_attn` in its own JSON, so
  the echo is compared with the request. This is the lab's standing lesson (a declared flag is not a delivered one)
  made mechanical: a `q8_0` KV cell silently converted back to `f16` by a build without the vector kernel is
  **void**, never a `q8_0` result.

Context is declared as a separate stage, because `llama-bench` has no `-c`: its context is
`n_prompt + n_gen + n_depth`, so the context axis is a longer prompt (`-p 2048`) for the baseline and the winner,
reported beside the grid and never folded into the ranking (pp at 2048 and pp at 512 are different measurements).

## Proof 1 - the acceptance command: `python instruments/tune_flags.py --selftest`

```
$ python instruments/tune_flags.py --selftest
ok    reader: ok cell reads pp and tg
ok    reader: spread is the larger relative stddev
ok    refusal: bench failure named
ok    refusal: no tg row
ok    refusal: not delivered names the axis
ok    refusal: q8_0 not delivered
ok    search: known best found
ok    search: the habit baseline is not the winner on this surface
ok    search: a void cell is kept and named, never scored
ok    noise: a big spread suppresses the gain verdict
ok    report: baseline named with its numbers
ok    report: best named with its numbers
ok    report: every declared cell appears
ok    report: a void cell is named as void
ok    report: verdict sentence present
ok    report: non-ASCII would be visible here
selftest: ok (16 checks: a known best found, five named refusals, the noise rule, the report)
exit=0
```

The "known best" check is the part that makes this a test rather than a smoke run: a stub runner returns a rate
surface whose best cell is `b 512 / ub 256 / ngl 99 / f16`, and the search must find exactly that cell from the rates
alone. Two more stub defects are planted and must be caught: a cell whose process exits 3 is kept and named, never
scored; and a flat surface with a 90 % within-cell spread must come back `inside the noise` rather than as a gain.

## Proof 2 - the real run, on this card

`llama-bench` build `c56be864f (12383)`, NVIDIA RTX 5070 (12,227 MiB), Intel Core Ultra 9 285, model
`nimble--Bespoke-Nimble-9B-v3-Q4_K_M.gguf` (5.88 GiB, `qwen35 9B Q4_K`), `-p 512 -n 64 -r 3`, one process per cell.
The report the tool wrote is `docs/TUNE-nimble-9b-2026-12-05.md`; this section quotes it.

```
$ python instruments/tune_flags.py --bench .../llama-bench.exe --model .../nimble--Bespoke-Nimble-9B-v3-Q4_K_M.gguf \
    --label nimble-9b --out docs/TUNE-nimble-9b-2026-12-05.md --reps 3 --p 512 --n 64
base-gpu           pp 5189.08 tg 92.22
gpu-t8             pp 5238.70 tg 91.93
gpu-b512           pp 5171.59 tg 92.37
gpu-ub256          pp 4911.21 tg 92.27
gpu-b512-ub256     pp 4940.25 tg 92.19
gpu-q8             pp 5195.00 tg 91.66
gpu-q8-t8-b512-ub256 pp 4900.64 tg 91.33
base-cpu           pp 958.96 tg 11.14
cpu-t8             pp 947.27 tg 9.02
cpu-t24            pp 944.15 tg 10.12
cpu-b512           pp 904.43 tg 11.03
cpu-ub256          pp 515.54 tg 11.05
cpu-q8             pp 892.24 tg 10.91
cpu-q8-t24         pp 995.02 tg 10.40
ctx@2048 base-gpu   pp 5170.39 tg 92.63
ctx@2048 gpu-t8     pp 5177.26 tg 92.47
baseline base-gpu           -t 16 -b 2048 -ub 512 -ngl 99 -ctk/-ctv f16 -fa auto
best     gpu-t8             -t 8 -b 2048 -ub 512 -ngl 99 -ctk/-ctv f16 -fa auto
gain 1.00x geomean (pp 1.01x, tg 1.00x), noise 5.6 %, inside noise
wrote docs/TUNE-nimble-9b-2026-12-05.md
exit=0
```

**Verdict, as the document states it:** the best cell in the whole declared space reaches **1.00x** of the habit
baseline (typ. within-cell spread 1.7 %, largest 5.6 % in `cpu-b512`), so the difference is inside the noise and
**no flag-only gain is established**. The video's 4.8x is a **refusal** on this box as a flag effect.

**Where the lever is.** Within the all-on-GPU arm the geomean spans 1.04x; within the all-on-CPU arm 1.37x;
**between** the arms - offload alone - **6.72x**. So the large number a tuning video reports is the placement
decision (GPU vs CPU, vs disk) wearing flags, not a multiplier available on a setting that is already fitted to the
card. That is consistent with this lab's own history: the 2026-10-08 `--moe-cache-mib` ladder moved decode 47.4 ->
78.3 tok/s (+65%) and the `-ub` axis once moved a run 1.2 -> 54.5 tok/s - both are the *same* kind of lever (what
the engine reads per token, and where it reads it from), and both were found by measurement, not by a flag sweep on
an already-fitted configuration.

**The one cell worth keeping in mind:** `q8_0` KV cost 0.61 % of decode (92.22 -> 91.66) and no measurable prefill,
for half the cache - but this bench runs at 512 tokens of context, where the KV cache is a rounding error, so it
**cannot price the memory benefit**. It is a long-context candidate that needs a long-context run and a quality
check (the 2026-12-04 `KV-Q8-VS-F16` note already showed f16 is not self-identical at temperature 0 on this box).

## Proof 3 - the docs gate

```
$ python tools/check-docs.py --root .
check-docs: 215 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-flags-are-searched-not-guessed
check-docs: 9 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
exit=0
```

## A measurement lesson from this turn, kept because it changed a verdict's support

The first pass ran with `llama-bench --no-warmup` and `-r 2`. It produced the same *verdict* (no flag gain) from a
worse measurement: prefill read **4162 tok/s** on the baseline where the warmed run reads **5189** (+25 %), the
largest within-cell spread came out at **89.5 %** from one cold repetition, and the winner flip-flopped between
`base-gpu` and `gpu-t8` across executions. With the warm-up restored (the lab's own standing rule) and `-r 3`, the
spread is **1.7-5.6 %** and the top two cells are a genuine tie: two consecutive warmed runs picked `base-gpu` and
then `gpu-t8` at 1.00x. `--no-warmup` is therefore removed from the runner: a cold first repetition is an
instrument artifact, not a configuration property.

## What is not done, and why

- **No model bigger than the card.** The `-ngl` axis is the two ends a 5.88 GiB model can occupy on a 12 GiB card,
  which is what makes it measurable without an OOM; a model that streams experts from RAM or disk would add the
  `-ncmoe` / `-ot` axes and a much longer run. That belongs to a row with its own budget.
- **No quality check.** Throughput only; `q8_0` KV changes text at near ties and needs the 30/30 battery or a KLD
  run beside it before adoption.
- **One model, one build, one day.** The within-cell spread is measured and used as the noise floor; a cross-day
  offset is not measured here.

## What is now fragile

The 14 cells are a hand-declared list (`CELLS` in the instrument), so widening the grid is a diff to that list and
to the report's "declared space" table - the instrument will not invent axes. The `ECHO` map names the llama-bench
JSON fields per axis; if a future build renames `n_ubatch` or stops echoing `flash_attn`, the delivery check goes
silent rather than failing, which is the one check here that depends on the bench's own output shape.
