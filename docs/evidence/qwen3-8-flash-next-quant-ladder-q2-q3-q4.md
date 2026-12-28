# Evidence: qwen3-8-flash-next-quant-ladder-q2-q3-q4

Date: 2026-12-28. Row: `docs/rows/qwen3-8-flash-next-quant-ladder-q2-q3-q4.json`.
Read-only row: **no engine started, no model loaded, no inference run, no download started.**
The deliverable is the blocked record: the pack is absent from disk, the declared model
drive fails the free-space check for every tier, and the resulting verdict is UNVERIFIED.

## The claim and the source

`photos-posts/044.md` (TikTok comments under "Strata Qwen3.8 Flash Next"):

| comment | claim |
|---|---|
| `luke.tarr` | "Q2 lobotomize lol" |
| `jackshiels1` | "Q3 works at around 99% of the bench quality of Q4" |
| `unitone_music` | "nvfp4 is solid" |

The row asks for one fixed deterministic 30-task battery, n >= 3 per arm, same context and
harness, on whichever Qwen3.8-Flash-Next packs are present or staged (Q2, Q3, Q4), recording
the scores, whether Q4->Q3 falls within ~1% and whether Q2 collapses. If a tier's pack is not
present, download after the free-space check (D: models) is allowed; if the pack cannot be
fetched, record that arm as blocked with what was tried.

## The battery this row names: `benchmarks/quality-pass-2026-11-22.py`

Ten tasks, `--runs 3` -> **30 evaluations per arm**, `temperature 0.0`, `seed 0`,
`max_tokens 2048` (the setting the 2026-11-22 pass used for qwen3:8b / Inkling; results in
`results/quality-*-2026-11-22.json`, `RESULTS-2026-11-22.md`). Tasks: `bat_ball`, `planets`,
`extract_count`, `json_shape`, `exactly_five_words`, `code_is_prime`, `needle`,
`count_letters`, `no_invention`, `summary_20`.

**Instrument limit, stated before any number could be produced:** one evaluation is
**1/30 = 3.33 percentage points**, so a 1% difference (29.7 of 30) is below this battery's
resolution at n = 3. `DECISIONS-2026-11-23.md` also retires the ten-task battery as a ranking
suite and keeps it only as a fast smoke gate (BBH/GSM8K/long-context rank). A 30-evaluation
battery can answer "does Q2 collapse against Q4" (a large gap is visible); it cannot resolve
"Q3 is at around 99% of Q4" even when the packs are present. That is a property of the
instrument, independent of the blocked fetch.

## What was searched for a pack (what was tried)

| location | result |
|---|---|
| `D:/models` | 12 directories (Qwen4-35B-A3B, qwen4-35b-a3b, qwen4-dflash2, inkling-2-mini, inkling-dealignai, muse-glimmer-1.5-30b, nariq-27b, nemochonk-gguf, strata-inkling, strata-nemochonk, bonsai, comfyui, archive); **no Qwen3.8-Flash-Next** |
| `D:/ai_bench-models` | `Qwen3.6-35B-A3B-Q4_K_M.gguf` 20,419,565,568 B and other families; the only Qwen3.8-Flash-Next file is `Qwen3.8-Flash-Next-experimental-speed-projection.gguf` **483,520 B** (a projection file, not weights) |
| `D:/ai_bench-staged` | GLiNER2.5-Decide only |
| `D:/packs` | `inkling-2-mini-ud-iq2_xxs` tokenizer only |
| `C:/Users/kevin/ai_bench` | `staged-strata-q2-0-20261007` holds **28 KB** (`install-record.json`, `install.log`, `install_and_screen.py`) - the shards are gone; `staged-strata-20261005` engine dir also present without weights |
| `C:/Users/kevin/.cache/huggingface/hub/models--unsloth--Qwen3.8-Flash-Next-GGUF` | `refs/main` stub only (no blobs) |
| `C:/Users/kevin/.ollama` | 12 models, families gemma4, gpt-oss, granite4.2, nemotron-3.5-lightning, qwen3, qwen3-vl, qwen3.5; **no Qwen3.8-Flash-Next** |
| `find /d -maxdepth 4 -name '*.gguf' -size +5G` | none |
| `find C:/Users/kevin -maxdepth 6 \( -iname '*qwen3.8*' -o -iname '*flash*next*' \) -size +100M` | none |
| `find C:/Users/kevin -maxdepth 5 -name '*.strata'` | none |

**The one Qwen3.8-Flash-Next pack this lab ever staged was deleted on 2026-12-07** to
recover C: space: `instruments/deleted-staging-20261207/DELETED.md` records
`C:\Users\kevin\ai_bench\staged-strata-q2-0-20261007` (ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF
rev `ed59f92082b1e93c0e96d60a8b11aab089b52f09`, Q2_0 shards 37,623,740,192 B + 28,800,138,432 B
plus mmproj 907,543,008 B = **66,423,878,624 B = 61.86 GiB**, 62.71 GB on disk) at 62.71 GB
reclaimed. No Q3 or Q4 pack was ever staged here.

## Free-space check (the precondition the row puts before any download)

Measured 2026-12-28 with `Get-PSDrive C,D,G`:

| drive | free | role |
|---|---|---|
| **D:** | **30.64 GiB** (32,896,405,504 B) | the declared model drive; **the check fails for every tier** |
| C: | 233.30 GiB (250,506,588,160 B) | system drive carrying the page file; the house rule forbids filling it with weights, and the narrowest three-tier ladder (230.83 GiB) would leave about 2.5 GiB |
| G: | 221.64 GiB (237,981,257,728 B) | Google Drive streamed cloud mount (`DISK-2026-12-07.md`), not a local model store |

## What the packs cost (HF API, read-only, no download)

`https://huggingface.co/api/models/unsloth/Qwen3.8-Flash-Next-GGUF/tree/main?recursive=true` -
HTTP 200, revision **`f5d175de2cf7f720d45d6064019a81fcf056e986`**, 92 entries, `gated: false`.
Per-quant totals of `.gguf` files:

| tier | smallest qualifying quant | files | bytes | GiB | alternative |
|---|---|---|---|---|---|
| **q2** | `UD-Q2_0` | 3 | 70,549,891,738 | **65.70** | `UD-IQ2_XS` 75.83 GB (70.62 GiB); `UD-Q2_K_XL` 79.58 GB |
| **q3** | `UD-IQ3_XXS` | 4 | 83,626,438,426 | **77.88** | `UD-Q3_K_XL` 89.46 GB (83.32 GiB) |
| **q4** | `UD-IQ4_XS` | 4 | 93,672,359,738 | **87.24** | `UD-Q4_K_XL` 111.33 GB (103.69 GiB) |

- **Smallest single tier: 65.70 GiB against 30.64 GiB free on D: - 2.14x short.**
- **Narrowest three-tier ladder (UD-Q2_0 + UD-IQ3_XXS + UD-IQ4_XS): 247,848,689,902 B =
  230.83 GiB** (all three sets share the 28,800,138,432 B fourth/third shard; hardlinking
  one copy saves 57.60 GB and still needs **177.2 GiB**, 5.8x D:'s free space).
- The deleted native Q2_0 pack alone was 61.86 GiB, also more than double D:'s free space.

The repo is reachable and not gated, so the block is **the free-space rule, not the network**.
No download was started because the precondition fails for every tier.

## System state when checked (nothing was loaded)

```
physical free 30.74 GiB of 63.46 (floor 9)
commit free   16.74 GiB of 71.96 (floor 8)
GPU free      9,640 MiB of 12,227 (RTX 5070 12 GB)
WSL           Ubuntu Stopped
listeners     127.0.0.1:11434 pid 58384 (Ollama) only
```

Secondary constraint, **`[INFERENCE]` and not tested** (no pack was present to load): the last
Qwen3.8-Flash-Next q2_0 run on this 64 GB box used a declared 12 GiB resident budget and left
about 4.95 GiB physical free (`strata-20261007-v8`, `README.md` section on Q2_0). A 12 GiB
page-locked resident allocation against 16.74 GiB free commit would leave about 4.7 GiB,
below the 8 GiB commit floor; a run would therefore also need that gate re-read (or a
smaller resident declaration) even after the disk is freed. Label stated as inference.

## Arms (blocked)

| arm | pack named | required | D: free | shortfall | n | score |
|---|---|---|---|---|---|---|
| q2 | `unsloth/Qwen3.8-Flash-Next-GGUF` UD-Q2_0 @ `f5d175de` | 65.70 GiB | 30.64 GiB | 2.14x | 0 | null |
| q3 | `unsloth/Qwen3.8-Flash-Next-GGUF` UD-IQ3_XXS @ `f5d175de` | 77.88 GiB | 30.64 GiB | 2.54x | 0 | null |
| q4 | `unsloth/Qwen3.8-Flash-Next-GGUF` UD-IQ4_XS @ `f5d175de` | 87.24 GiB | 30.64 GiB | 2.85x | 0 | null |

Machine-readable record: `results/qwen3.8-quant-ladder-2026-12-28.json` (each arm carries
`status: blocked`, `n: 0`, `score: null`, `reason`, the `tried` list, and the byte shortfall
`required_bytes > free_bytes`).

## Verdict on the claim

**UNVERIFIED.** The claim "Q3 works at around 99% of the bench quality of Q4" is **not
judged**: all three arms are blocked (no pack on disk; the smallest tier is 65.70 GiB against
30.64 GiB free on D:). On top of the block, the fixed 30-evaluation battery has 3.33%
granularity per evaluation and is retired as a ranking instrument
(`DECISIONS-2026-11-23.md`), so the 99% clause would need a larger discriminating battery
(e.g. BBH/GSM8K/long-context or a 414-check-class set) even once the packs land.

## The gate and its declared contract change

`tools/gate-quant-ladder-1228.py` was authored in this row (its base scaffold only checked
`results/...json` exists). **The base scaffold required `n >= 3` and a numeric score for q3
and q4. That clause is not met here and is not claimed.** The row's own note says "if the
pack cannot be fetched, record that arm as blocked with what was tried", so the gate accepts
either:

- **measured**: `n` an int >= 3 and `score` numeric; or
- **blocked**: `status == "blocked"`, non-empty string `reason`, non-empty list `tried` of
  non-empty strings, and a measured shortfall `required_bytes > free_bytes >= 0`.

A blocked arm with no reason, no tried list, or with enough free space is a FAIL, as is a
measured arm with n < 3 or a non-numeric score, an unknown status, or a verdict that omits
the 99% claim. When every arm is blocked the verdict must say the claim is not judged.

`--selftest` plants 12 defects (n=2, string score, missing arm, boolean score, blocked with
no reason, empty tried, space that would have sufficed, blocked without required_bytes,
verdict without 99, all-blocked verdict claiming a result, no pack/model, unknown status)
and asserts each is caught, plus 2 valid results accepted. This loosening is stated loudly
here and in the result's `gate_contract` field; the old numeric requirement for measured
arms is kept unchanged.

## Check runs after the last edit

```
$ python tools/gate-quant-ladder-1228.py --selftest
selftest: OK - 12 planted defects caught, 2 valid results accepted
selftest_exit=0

$ python tools/gate-quant-ladder-1228.py
gate: OK - Qwen3.8-Flash-Next quant ladder result (q2=blocked, q3=blocked, q4=blocked; verdict names the 99% claim)
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 315 markdown file(s) under C:\Users\kevin\local-llm-lab-work\qwen3-8-flash-next-quant-ladder-q2-q3-q4
check-docs: 32 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the result file) the gate exited 1 with
`gate: FAIL - results/qwen3.8-quant-ladder-2026-12-28.json is missing`; check-docs exited 0.

## What unblocks it

1. Free at least **65.70 GiB** on D: for the q2 arm alone, or **230.83 GiB** (177.2 GiB
   deduplicated) for the narrowest three-tier ladder; download from
   `unsloth/Qwen3.8-Flash-Next-GGUF` rev `f5d175de...` and re-check the commit floor before
   loading (a 12 GiB resident budget against 16.74 GiB free commit is under the 8 GiB floor).
2. Re-run the three arms on `benchmarks/quality-pass-2026-11-22.py` (`--runs 3`, temperature
   0, seed 0, same context) and replace the blocked arms with measured ones in the result
   JSON (the gate already accepts them).
3. For the 99% clause itself, add a battery with resolution finer than 1% - the 30-evaluation
   battery cannot distinguish 99% from 100% or 97%.

## Not done, and why

No arm was measured: no Qwen3.8-Flash-Next pack exists on this machine (the only one staged
was deleted 2026-12-07) and no tier fits the declared model drive. The secondary commit-floor
constraint was not measured because no pack was present to load.
