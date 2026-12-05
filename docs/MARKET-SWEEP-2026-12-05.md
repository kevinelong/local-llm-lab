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
