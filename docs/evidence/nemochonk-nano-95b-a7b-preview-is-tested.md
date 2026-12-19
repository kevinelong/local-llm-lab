# Evidence: nemochonk-nano-95b-a7b-preview-is-tested

Date: 2026-12-19. Row: `docs/rows/nemochonk-nano-95b-a7b-preview-is-tested.json` ("NemoChonk Nano
95B-A7B Preview (Compact) is loaded and measured once, with disk and RAM gates recorded").
Result JSON: `results/nemochonk-nano-2026-12-19.json`.

**Outcome: the Compact pack was downloaded to D:, loaded once on Strata 0.2.35 / `strata-nemochonk`
0.1.85, and measured on one prompt; the same prompt was also run on llama.cpp b13515 with the
Unsloth `UD-IQ2_XXS` GGUF for the token-parity column. Prompt tokenisation is identical (2,999 of
2,999 ids); greedy output agrees for the first 31 tokens and then diverges because the two packs
are different quantisations.** One inference workload at a time was kept throughout.

## Headline measurements

| arm | prompt tokens | prompt tok/s | generated tokens | finish | decode tok/s | VRAM peak | RAM (process) | load |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Strata 0.2.35 `strata-nemochonk` 0.1.85, Compact `.strata` | 2,999 | 418.62 | 512 | length (cap) | 48.99 | 12,401,508,352 B (11.55 GiB) | pinned 29.02 GiB; working set 30.12 GiB; private 41.46 GiB | 49.98 s to READY |
| llama.cpp b13515, Unsloth UD-IQ2_XXS GGUF, `--cpu-moe --load-mode none` | 2,999 | 853.51 | 497 | EOS | 39.20 (496 eval runs, 12.65 s) | 5,771,362,304 B (5.38 GiB) | working set 23.12 GiB; private 27.80 GiB | 38.94 s |

The command that produced the Strata row:

```
strata-nemochonk.exe --serve --model D:/models/strata-nemochonk/NemoChonk-Nano-95B-A7B-Compact.strata --ctx 8192
```

(`DONE 512 2999 7164.05 10450.84 length 0 0 0 75594 153530 0 0`: 512 tokens made over
10,450.84 ms = 48.99 tok/s; prompt 2,999 tokens over 7,164.05 ms = 418.62 tok/s; total 512 tokens
made = 512 / 10.45084 s; expert cache hits 75,594 of 153,530 lookups = 49.24 %.)

The instrument was the lab's standard-v1 4K request `performance-prompt-4k-r1` (12,990 content
chars) rendered with the pack's own `chat_template.jinja` at `reasoning_effort=high` under Tekken
v15. **That renders to 2,999 prompt tokens, not 4,096** - the standard-v1 prompt was sized for a
different tokenizer; the measured prompt token count is 2,999 on both engines.

## Free disk check and downloads

Weights were kept on **D:**. Free disk measured before any download (2026-12-19T17:14Z):
**D: 117,533,126,656 B (109.46 GiB) free**, C: 239,278,395,392 B free. Downloads total
66,205,108,288 B (~61.7 GiB) against that; D: after all downloads was **52,552,105,984 B
(48.94 GiB) free** (D: dropped by 64,981,020,672 B; the 57.4 MB engine and control zips were
staged on C: under `C:/Users/kevin/ai_bench/staged-strata-0.2.35/`).

| file | source (repo / revision) | size (B) | sha256 (verified) |
|---|---|---:|---|
| `NemoChonk-Nano-95B-A7B-Compact.strata` | `strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata` rev `179144617d86d5c0580faeff2a267a61358ce809` (2026-12-19T13:07:16Z) | 38,153,666,560 | `27d479070590101277acbeed0efdc0c525b0ee06bbc5b14d464e208560a60812` (matches repo `SHA256SUMS.txt`) |
| `NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf` | `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF` rev `230bd63684ec5070de38c6feecec8ce2767de429` | 26,760,020,512 | `72a642e0b534291b6af359d08813d31d674d33cd0c5312ee035c0dc081b55839` (matches HF LFS oid) |
| `strata-nemochonk-0.1.85-windows-x86_64-cuda-cuda13.tar.gz` | GitHub `Niko1221/Strata` release `v0.2.35` | 505,039,471 | `b7ddc9cfb202db87e16cb8a74ce34fa302429abd698c7656b28b210dda12a31a` (matches release digest) |
| `strata-control-0.1.85-windows-x86_64.zip` | same release | 63,938,706 | `f31c7dc6de6d907797736df7f40160b2a53d430ef9b95dd7ed3a5656678fd1e0` (matches release digest) |
| `llama-b13515-bin-win-cuda-13.5-x64.zip` | GitHub `ggml-org/llama.cpp` release `b13515` (commit `3e3b48794`, 2026-12-19T14:25:25Z) | 240,402,271 | `ccd0f296f0d44c6ce1b26598066762de0e42276328cac14fe08d4ec22fed752a` (matches release digest) |
| `cudart-llama-bin-win-cuda-13.5-x64.zip` | same release | 426,314,199 | `c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` (matches release digest) |
| `tokenizer/` (9 files: tekken.json 33,528,416; tokenizer.json 22,176,222; chat_template.jinja; config files) | same Strata rev | 55,716,569 (+ 11,549,482 converted dir `tokenizer-strata`) | verified against `tokenizer/SHA256SUMS.txt` |

Provenance notes: the Strata repo head moved after the row's scan to
`d0bfcb0caf0f74feb6537c84bc82a1efff98fb36` (README-only, 14:40:41Z) - the Compact file's LFS oid and
size are identical at both revisions, and the download URL pinned `179144617d`. The engine's
`--version` prints `strata-nemochonk 0.1.85 (ncx runtime, NemoChonk .strata v3.1, CUDA)`; its
`engine-component.json` build id is `3be015c49a0c+cuda13.0-win-x86_64`. The llama.cpp binary is
the newest **release object**; **`b13516` is tag-only (release 404)**, so the row's `b13516` was
satisfied by `b13515`, which differs from `b13516` only by `#26460` (KV cache re-created when FA
resolves disabled). `llama-cli --list-devices` named `CUDA0: NVIDIA GeForce RTX 5070` and the
build reported `AVX_VNNI = 1`, `ARCHS = 750,800,860,890,900,1030,1200,1210`.

## One-inference rule and gates

- **One inference workload at a time**: the Strata run held the slot alone (Ollama on 11434 was idle
  with no model loaded; no WSL; no other engine). The llama.cpp runs were sequential after Strata
  finished and exited; after each run `strata-nemochonk` and `llama*` processes were confirmed
  absent and the GPU returned to ~1 GiB desktop use. No workers ran.
- **Admission gates (recorded before each load)** - Strata: 36,325,863,424 B (33.83 GiB) free
  physical, 30,401,802,240 B (28.31 GiB) free commit (limit 77,261,959,168 B), 10,126,098,432 B
  (9.43 GiB) free VRAM of 12,217 MiB. llama.cpp: 37,711,785,984 B (35.12 GiB) free physical,
  31,348,162,560 B (29.2 GiB) commit limit 77,261,959,168 B, 10,976 MiB free VRAM. Both pass the
  >=9 GiB physical / >=8 GiB commit floors.
- **RAM during the Strata run (recorded, and it is a Compact limit)**: the engine's own plan pinned
  **29.02 GiB RAM** ("pinned RAM 29.02 GiB"). System free physical fell to 2,277,122,048 B
  (2.12 GiB) and free commit to 1,197,588,480 B (1.12 GiB); Windows grew the commit limit
  77,261,959,168 -> 92,371,619,840 B (+15.11 GB pagefile) while the engine ran. The request
  completed and the engine exited 0 (no crash); the full recovery to 35.12 GiB free physical /
  29.2 GiB commit was measured before llama.cpp started. The mid-run minima are recorded as
  measured facts, not as a pass of the pre-load floor.
- **RAM during the llama.cpp run**: 12,529,274,880 B (11.67 GiB) free physical minimum, 1,516,634,112 B
  (1.41 GiB) free commit minimum with the commit limit unchanged at 77,261,959,168 B (no pagefile
  growth). Process working set peak 24,830,259,200 B (23.12 GiB), private 29,853,978,624 B (27.80 GiB).
  VRAM peak 5,771,362,304 B (5.38 GiB), free VRAM minimum 6,752,829,440 B (6.29 GiB).
- **Strata engine plan and tier lines (verbatim from the engine log)**:
  - `ARCH NVIDIA GeForce RTX 5070: sm_120, 48 SMs, L2 48 MiB, VRAM 11.9 GiB (discrete) -> class BW-small, table: RTX 5080/5070 Ti/5070/5060 Ti ... prefill chunk 1024; CPU experts only on slow host links; ... reserve 0.375 GiB, drafting default off`
  - `PLAN: context 0.78 + trunk 4.33 + state 0.32 + scratch 1.57 + experts 4.54 (pool 1458) = 11.54 GiB of budget 11.91 GiB`
  - `CPU expert timing: 3 jobs 386 us (median of 16) vs 3 slab copies 259 us (6.1 MiB at 24.6 GB/s): CPU experts OFF (keep if <= 1.00 x copy)`
  - `experts: POOL 1269 exact-size hot slots + 128 scratch x 3.19 MiB (3.92 GiB VRAM), pinned RAM 29.02 GiB, seeded 1269 hot experts in 37.9s`
  - `READY: trunk 4.33 GiB + experts 3.92 GiB (pool) + state 0.10 GiB; GPU used 11.91 GiB of 11.91 GiB (plan 11.54 GiB, delta 384 MiB); load 49.3s`
  - `INFO engine=ncx-serve-0 arch=nemochonk backend=cuda gpus=1 blocks=44 vocab=262144 chunk=2048 vram_experts=1397/14336 expert_slots=1397 experts=14336 expert_cache_mib=0 mtp=0 images=0 prefix_cache=1`
  - `PP 2999 2999 7164.03 418.62` then `DONE 512 2999 7164.05 10450.84 length 0 0 0 75594 153530 0 0`
  - Prefill detail: `22.09 GiB of expert slabs uploaded in 7.23s = 3.06 GiB/s (3.28 GB/s) average, 10054 expert copies`; 846 hot slots (65 % of the hot region) were borrowed for the prompt and restored in 30 ms.
  - So 1,397 of 14,336 expert slabs (9.7 %) fit in VRAM; the rest of the experts are served from pinned RAM over the 24.6 GB/s host link (CPU expert compute was timed slower than the copy path and turned off). `mtp=0` (the optional DMTP5 shard was not downloaded or used).

## llama.cpp arm and token parity

```
llama-completion.exe -m D:/models/nemochonk-gguf/NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf \
  -f prompt4k-llama.txt -no-cnv -n 512 -c 8192 --temp 0 --seed 42 --top-k 0 --top-p 1.0 --min-p 0.0 \
  --repeat-penalty 1.0 -ngl 99 --cpu-moe -t 16 -tb 16 -b 512 -ub 512 --load-mode none
```

`--cpu-moe` with no `-ot` (per `#35042`), `--load-mode none` as the row names, greedy (`temp 0`,
`top_k 0`, `top_p 1.0`, `min_p 0`, `repeat_penalty 1.0`). `prompt4k-llama.txt` is the same rendered
prompt text with the leading `<s>` removed so that llama.cpp's automatic BOS token (id 1)
reproduces the exact 2,999 Strata prompt ids - verified with `llama-tokenize --ids`: identical
2,999/2,999 ids. llama.cpp reported (log `common_perf_print`): `load time = 38943.76 ms`,
`prompt eval time = 3513.74 ms / 2999 tokens (853.51 tokens per second)`,
`eval time = 12652.03 ms / 496 runs (25.51 ms per token, 39.20 tokens per second)`,
`total time = 16499.93 ms / 3495 tokens`, `samplers time = 175.62 ms / 3496 tokens`
(3,496 - 2,999 = 497 generated tokens; the stream ended with `</s>`, printed `[end of text]`).

Two earlier llama runs were made with the wrong mode and are kept but **not** used for parity:
`llama-cli` and `llama-completion` both default into the interactive "conversation mode" when the
model has a chat template; the `llama-cli` attempt evaluated 3,002 prompt tokens (a wrap of the
same text) and read 37.6 tok/s generation, and `llama-completion` without `-no-cnv` reported
3,002 prompt tokens / 38.17 tok/s (511 runs). Only the `-no-cnv` raw run has the identical 2,999
prompt tokens and is the reported llama row.

**Token parity (greedy, temperature 0, both engines on the same 2,999 prompt ids):**

- Prompt: **2,999/2,999 token ids identical** (tokenizer `tekken-num3`/Tekken v15, control tokens
  32-37 at the same ids; the rendered prompt text is byte-identical apart from the BOS that llama.cpp
  adds itself).
- Greedy output: **identical for the first 31 tokens** (including token 34 `[THINK]`, `I need
  respond to user. Should analyze prompt...`), then **diverges at token index 31**: llama.cpp
  emitted id 30390 `" alpha"`, Strata emitted id 1418 `" \""`.
- Lengths: llama.cpp stopped on EOS at **497 tokens** and finished the answer
  (`...No content-based search is needed. </s>`); Strata hit the `-n 512` cap at **512 tokens**
  mid-thinking (`finish=length`).
- The two arms are **different quantisations** of Mistral's NemoChonk Nano 95B-A7B Preview (Strata
  Compact: 2.92 bpw routed experts, 6.19 bpw token embedding, 8.19 bpw shared/output; Unsloth
  UD-IQ2_XXS: 2.06 bpw file), so token-for-token greedy equality past a near-tie was not expected.
  What parity this row can claim is the identical prompt tokenisation and a 31-token identical
  greedy prefix; the answer content is the same (both describe 211 `recordNNNNNN: payload` lines
  and lookup by ID).

## Compact limits (pack and run)

- **Compact is the smaller of the two official packs**: 38,153,666,560 B (35.53 GiB) against Ultra
  50,699,124,736 B (47.22 GiB). The pack card states Compact's routed experts are **2.92 bpw**
  (Ultra 4.02), token embedding 6.19 bpw (Ultra 8.19), shared expert 8.19 bpw, overall ~3.21 bits
  per parameter. Vendor quality on their `Golden-36` (5,760 tokens): **Compact KLD mean 0.0418,
  top-1 94.58 %, 3/3,274 high-confidence flips**; Ultra 0.0097 / 98.25 % / 0. Compact is the
  quantisation cost, not a free size win.
- **Memory floor stated by the pack card**: 10 GB VRAM + 32 GB system RAM minimum, 12 GB VRAM +
  32 GB RAM recommended; context auto-steps down to 32-64K on 12-16 GB cards (we ran `--ctx 8192`).
  The vendor's speed table has **no Windows 12 GB / RTX 5070 row** (RTX 5090 / PRO 6000 / M5 Max /
  R9700 / Arc B70 / Strix Halo only), so the 48.99 tok/s here is the first Windows 12 GB row this
  lab has.
- **What the 35.53 GiB pack means on this 64 GiB box**: only 1,397 of 14,336 expert slabs (9.7 %)
  fit the 12,227 MiB card; the engine's default plan pinned **29.02 GiB of RAM**, which pushed
  free physical to **2.12 GiB** and free commit to **1.12 GiB**, and Windows grew the pagefile by
  **15.11 GB** during the run. That is the practical Compact limit on this machine: it fits and
  runs (load 49.98 s ready), but it consumes nearly all host commit for the duration of the
  request. `CPU experts` were timed slower than the PCIe copy path (386 us vs 259 us) and left off.
- **No draft tokens and no vision** were used (DMTP5 1.00 GiB and Vision 1.62 GiB shards were not
  downloaded); `mtp=0 images=0` in the engine INFO line. Context 8192; KV in the plan line is
  0.78 GiB.

## Check run after the last edit

```
$ python tools/gate-nemochonk-test.py
gate: OK - NemoChonk Nano 95B-A7B test result, gates and limits are recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 298 markdown file(s) under .../nemochonk-nano-95b-a7b-preview-is-tested
check-docs: 28 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base before this turn's files existed, `python tools/gate-nemochonk-test.py` exited 1
(`gate: FAIL - results/nemochonk-nano-2026-12-19.json is missing`).

## Raw evidence (outside the repo, on this box)

- `C:/Users/kevin/ai_bench/staged-strata-0.2.35/result-strata-compact-4k.json` and
  `.json.engine.log` (full engine log incl. plan/READY lines and the 512 `T` token ids)
- `C:/Users/kevin/ai_bench/staged-strata-0.2.35/result-llama-completion-raw.json`, `llama-raw.log`,
  `llama-raw.out.txt` (llama.cpp `-no-cnv` run; perf lines and raw output)
- `C:/Users/kevin/ai_bench/staged-strata-0.2.35/prompt4k-ids.json`, `prompt4k.txt`,
  `prompt4k-llama.txt` (rendered prompt and its 2,999 ids)
- `C:/Users/kevin/ai_bench/staged-strata-0.2.35/gates-before.txt` (free disk / RAM / VRAM before
  the downloads)
- Weights on D:: `D:/models/strata-nemochonk/` (Compact pack + tokenizer), `D:/models/nemochonk-gguf/`
  (UD-IQ2_XXS GGUF); engines staged under `C:/Users/kevin/ai_bench/staged-strata-0.2.35/` and
  `C:/Users/kevin/ai_bench/staged-llamacpp-b13515/`.
