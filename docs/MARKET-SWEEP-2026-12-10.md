# Sweep: the 2026-12-10 harvest (22 new items, 9 with transcripts)

Source: the Watch Later list, harvested 2026-12-10 by `harness-lab/tools/watch-later-harvest` through the Playwright
profile (`harvest.py --lister browser --limit 40 --comments all`). Bundle:
`C:\Users\kevin\Downloads\watch-later-transcripts-2026-12-10.zip` — **9 transcripts, 22 videos with every comment**.
Manifest diff: 22 ids not seen before (last good harvest 2026-12-05).

**Thirteen of the 22 have no transcript because YouTube answered HTTP 429 (Too Many Requests), not because the videos have
no captions.** The comments were fetched for all 22; a second run later tonight or tomorrow will fill the captions (the
harvest is idempotent and the manifest already records the ids).

Every number below is `UNVERIFIED` until one of our runs reproduces it. Sources are the watch page,
`https://www.youtube.com/watch?v=<id>`.

## The nine transcripts

| # | video (id, uploaded) | the claim worth testing here | verdict |
|---|---|---|---|
| 1 | *Qwen 4 35B at 700 Tokens a Second: As Good as the Big Models?* (Y_LugvAKQ-Y, 12-08) | 700 tok/s single stream at **250k / 262,144** context; quant and VRAM guidance for a 24 GB card | **Row R1** — name the kernel and the build before the number |
| 2 | *Everything You Need to Know About Looped Qwen 4 35B A3B* (El7YRX-d_e4, 12-06) | "runs once through all 40 layers"; **~90 tok/s** normal, **~55 tok/s at three passes**; Strata ships an optional loop file | **Row R2** — looped vs unlooped, measured or refused by the gate |
| 3 | *Is Qwen 4 Better Than Qwen 3.8 Flash Next? 10 Tests* (9qIUURHG-OE, 12-07) | **136 vs 141 tok/s**; **29 tok/s with 8 GB on the card**; 32 GB file against 108 GB; "makes one up about 20% of the time against 47% for Flash Next" | the 8 GB rung belongs to the existing 12 GB row; the hallucination pair needs our instrument |
| 4 | *Qwen 4 Without a GPU: 35B at 19 Tokens/s on a $16 Xeon* (Uzqa1tA9m38, 12-07) | **19 tok/s**, 36 GB file, 48/64 GB RAM, "30% faster" on the same CPU | **Row R4** — compared with our CPU-MoE number, or refused as not comparable |
| 5 | *Someone Wrote an OS That Only Runs an LLM - in 50KB!!! (llm.asm)* (OPjbqDwxKBU, 12-05) | Qwen3 0.6B, weights in the repo's own ASM, "about a 10% speed up" | **Row R3** — read the repo for the tricks |
| 6 | *Qwen4 35B A3B in 12GB of VRAM* (n-8J_oWPonc, ~12-09) | the class our table is missing | **already have**: `a-35b-moe-on-this-card-is-measured` (21.78 GiB IQ2_XXS on 12 GB, engine b12994) is the proof |
| 7 | *Stop Looking for Qwen 4 35B Quants: I Just Found the Best One* (YOKiEg61svk, ~12-09) | a quant ranking | **already have**: `the-2-bit-qwen4-pack-is-scored-on-the-quality-instrument` + the IQ2_XXS measurement |
| 8 | *You Don't Need 24GB VRAM for Qwen 4 Anymore (70+ tok/s)* (jA69flmcTXk, 12-06) | unsloth quants, 70+ tok/s, "prediction layer ... cheat sheet bolted onto layer two" | same subject as #6; the offload claim is a flag question for `the-flags-are-searched-not-guessed` |
| 9 | *This Commodore 64 Game Shouldn't Be Possible* (HsqAYqMKlyw, 12-07) | raycasting on a 1 MHz CPU: 69 % of rays stored, 34 % fewer rays, 6.5 % budget left by unrolling every store | **rejected as a row** — no project of ours is a C64 renderer; the unrolling pattern is recorded here, nothing more |

## Thirteen comment-only items

| video (id) | what it is | verdict |
|---|---|---|
| *Qwen 4 Just Got Up to 80 % Faster at Long Context on Your NVIDIA GPU* (fzb3DEpmzL4) | llama.cpp CUDA long-context speed-up; its **comments carry the usable numbers**: 87 tok/s at 128k q8 on an RTX 3060 12 GB with 1800 tok/s prefill; 249 tok/s on a 5070 Ti 16 GB with "basalt"; one commenter: "with sparse attention which is a massive sacrifice and totally voids the purpose of using a long context" | **feeds R1** (the kernel and the trade-off named) |
| *NEW Strata AI is INSANE! (FREE)* (VK7yZDnQQpQ) | the Strata engine, again | already tracked in today's news (`local-llm-lab/NEWS-2026-12-10.md` §9-§13); R2 names its loop file |
| *I Tested IBM's Free Docling V2 Models on 110 Pages* (8YHbaulLXAM) | document parsing | **rejected** — no project of ours parses documents; it would be a new project, not a row |
| *Qwen 4, but 100 % uncensored... it's insane* (xvBzC-o7LcA), *I Tested The BEST New Uncensored Local AI Model* (_nO4_HcBVmM) | abliterated variants | **rejected as rows** — the quality instrument already answers "is this pack worse"; no new instrument needed |
| *Qwen 4 35B A3B versus Qwen 3.8 Flash Next* (wuLCsQ12R-k) | same comparison as #3 | duplicate source, no row |
| *I Reverse Engineered 3 Polymarket Bots That Made $4.3M* (LgarA3zdif4) | prediction-market bots | **rejected** — outside every project |
| *I put ChatGPT, Claude, Gemini and Grok in a Trading Tournament* (uJOXkz3qgw8) | model trading tournament | **rejected** for the same reason; the "which model" framing is not a lab question |
| *We need to immediately switch to Post-Quantum Cryptography* (TE45gpyGLH8) | PQC | **rejected** |
| *The iconic Western Electric 500D* (cTyfKjPaHeI) | vintage telephony | **rejected** |
| *Yes this is what we're covering during game jam on day 1* (sjTlVO35_ik) | a game-jam clip | **rejected** |
| *HappyWan Just BROKE AI Video (Beats Seedance 2.5!)* (1GB8MGnRo_I) | a video model beating Seedance 2.5 | **for `local-video-models`, not here**: recorded as a cross-project candidate, nothing started |

## Rows filed (four, smallest first)

| row | why it exists |
|---|---|
| `the-long-context-speed-claims-name-their-kernel` | three videos and one comment thread quote long-context speeds that only exist with a particular kernel; the row is a reading, not a benchmark |
| `the-loop-file-shape-is-measured-not-assumed` | "loop the model through 40 layers again" appears as a user-facing feature (Strata's loop file) with numbers attached; we have never measured it |
| `the-50kb-asm-engine-is-read-for-its-tricks` | an engine small enough to read in an evening, with a claimed 10 % |
| `the-cpu-only-baseline-is-compared-with-ours-by-name` | the CPU number in the wild (19 tok/s) against ours (32.3 tok/s, `-t 16`), with the differences named |

**Already-have sweep (the useful half):** #6, #7 and #8 are the same question the 12 GB row and the quality instrument
already answer, and the Strata items are in today's news. That is three of nine transcripts where the market's item maps
to a test we can point at, which is the outcome this sweep is for.

## What the comments added

The harvest's rationale is that the highest-liked comment is where the outlier lives. In this batch that held twice:

- `fzb3DEpmzL4` — the video's number is a CUDA speed-up; the comments name the actual measurements on consumer cards and
  the trade-off ("sparse attention ... voids the purpose"), which is the part R1 must record.
- `El7YRX-d_e4` — the looped-model video's numbers (90 → 55 tok/s at three passes) are the only loop measurements in the
  batch, and R2's acceptance keeps them as the claimed side.

No other thread produced a number that survives to a row.
