# Sweep: the 2026-12-05 harvest (nine transcripts)

Source: the Watch Later list, harvested 02:40 with the cookie file; manifest diff gave nine new videos, no comments (the job's
`--comments` flag landed after that run - from tonight's 02:40 it is `all`).

| # | video (id, added) | claim worth testing here |
|---|---|---|
| 1 | *I Let Qwen 4 Tune Its Own llama.cpp Settings - 4.8x Faster* (wavZYPxEZXo) | 4.8x and 2.1x from tuning llama.cpp flags. **Row: `the-flags-are-searched-not-guessed`** - a declared grid over threads, batch, ctx, KV type, offload, measured with llama-bench. |
| 2 | *Qwen 4 35B on a 16GB GPU - Day-One llama.cpp Install & Benchmarks* (dOk2T0bw5dg) | a 35B-A3B on a card one step above ours. **Row: `a-35b-moe-on-this-card-is-measured`** - our table has Bonsai 64.80, gpt-oss hybrid 20.07, Coder IQ4 CPU 31.33, and no Qwen-4-class entry. |
| 3 | *Qwen 4 35B first tests - 16GB local LLM setup* (zM61AQc_ptM) | same class; second source for the row above. |
| 4 | *Best Harness for Qwen 4 35B - I Tested All Five* (-E93hc41CPs) | five harnesses, one model - exactly the harness-swap measurement we keep deferring. It needs our own task set, which now exists (12 gates). |
| 5 | *AI Coding Harnesses Are Dumb - I Should Know, I Built One* (GdE0MDdXM7Q) | harness design; read for the "which harness" row rather than tested separately. |
| 6 | *Qwen 4 Independent Benchmarks (good; not as strong as claimed)* (Vr4JF87sWK4) | the verification stance we use: a claim that is true but weaker than the announcement. |
| 7 | *Qwen 4 35B vs Claude Opus: Free Local AI Tested* (fLcLeMZ1g10) | head-to-head framing; no row without a task set run. |
| 8 | *Qwen 4-27B & DeepSeek V5 leaked, Gemini 4 Krypton* (6_soKQIYmBs) | news, no action. |
| 9 | *Libra TTS - This Tiny 300M AI Model Generates Shockingly Realistic Speech* (XtdkKuSDStA) | a new project candidate (local TTS), not a lab row: file it as a research topic for the next sweep, do not start it tonight. |

**Discipline:** every number above is `UNVERIFIED` until one of our runs reproduces it. Two rows filed; the harness comparison waits
for the task set to be run once against a fixed model, and the TTS model is a project idea, not a measurement.

---

# Measured: row 2, the 35B-A3B class on 12 GB (2026-12-05)

`docs/evidence/a-35b-moe-on-this-card-is-measured.md` carries the whole run. Short form:

- **Pack**: `unsloth/Qwen4-35B-A3B-GGUF` @ `85a51187`, **UD-IQ2_XXS**, 21.78 GiB in two shards, both sha256-verified;
  preflight `check-packs.ps1` **PASS 2/2** (`tensor-end == file-size`, `padding=0`, template `50383841…`; shard 2 warns
  `no-chat-template`, which is correct for a non-first shard).
- **Engine**: `llama.cpp 1.1.1-dev build 12994 (c3e91d61a)`, CUDA, `-t 16 -fa on`, the same binary the Bonsai row used.
  Architecture string is **`qwen4exp`** (41 blocks, 256 experts, top-8, 1M ctx) - the Qwen3.8-Flash-Next graph, so no fork.
- **Placement is the whole story**: the 10.73 GiB **Engram table stays in host RAM** (`CPU_Mapped`, lazy read, prefetch), so
  only the 10.6 GiB backbone is asked of the card.

| `-ncmoe` | pp512 | tg128 | peak VRAM | free |
|---|---|---|---|---|
| **0 (all on card)** | **2,466 median** (n=14; two at 3,794/3,864) | **126.04 ± 0.96** | 11,780 MiB | 419 MiB |
| 2 | 3078.82 | 119.82 | 11,760 | 439 |
| 8 | 1951.74 | 103.01 | 10,290 | 1,909 |
| **16 (clears the floor)** | 1415.77 | **85.94** | 8,884 | 3,315 |
| 40 (all MoE on CPU) | 803.73 | 56.51 | 3,311 | 8,888 |
| CPU only | 626.06 | 21.31 | - | - |

**The answer to the acceptance's question: yes, it beats both.**

- **Bonsai 27B at 64.80 tok/s**: **126.04 vs 64.80 = 1.95x decode**, and **2,466 vs 1594 = 1.55x prefill** (median; two of
  fourteen runs read 3,794/3,864 and are recorded as unexplained outliers, not averaged), on a pack 2.9x its size. Even the
  floor-clearing `-ncmoe 16` cell (85.94) is 1.31x Bonsai.
- **gpt-oss at 20.07**: **6.3x**. Caveat carried from the evidence file: **20.07 has no measured row in this repository** -
  the recorded gpt-oss numbers here are 7.1 tok/s cold (120b, CPU) and 12-15 warm (server). Against either, 126 is ahead;
  what is missing is the cell that produced 20.07, not the comparison.
- **Coder-30B-A3B IQ4_XS at 31.33 (CPU)**: 4.0x on the GPU path - but **0.68x** with no GPU (21.31), so this pack is not a
  CPU fallback.

**Two things this row cost and taught.** A single-connection download measured **1.56 MB/s**; 24 range-parallel connections
measured ~70 MB/s, which is what made a 23.4 GB fetch affordable. And the first ladder, run sequentially and ending at
`-ncmoe 0`, read **10.33 tok/s** for that last cell - an 11.9x "collapse" that three standalone repeats refuted at 126.0-126.3.
**A cell that runs last after nine 20 GB loads is not the cell that runs first**: cells are interleaved, one process each, and
the ends of any ladder are re-run alone before a number is quoted.

**Limit stated, not implied**: this is a speed row. Quality at 2.06 bpw is untested here, and the 2026-12-04 sweep's own
warning stands ("Qwen4 35B-A3B is difficult to quantize... much higher KLD at the same BPW"). Filed as its own row.
