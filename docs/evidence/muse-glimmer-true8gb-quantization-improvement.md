# Evidence: muse-glimmer-true8gb-quantization-improvement

Date: 2027-01-02 (desktop run; supersedes the 2027-01-01 laptop attempt, kept below as
reference). Row: `docs/rows/muse-glimmer-true8gb-quantization-improvement.json`.
Plan: `docs/MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md`.
Result JSON: `results/muse-glimmer-true8gb-quantization-improvement-2027-01-01.json`.
Gate: `tools/gate-muse-glimmer-quant-improvement.py` (exits 0 on this blocked record).

**Outcome: blocked.** On the desktop (RTX 5070 12 GB, 63.46 GiB RAM, Windows, llama.cpp b13876
commit `6ea86e841`) the Muse Glimmer 1.5 30B True-8GB baseline was reproduced against Q8_0 gold
logits on WikiText-2 (20x512) and a new disjoint multi-domain holdout (108x512), with the 32K
q8_0 fit, speed and the 30-task battery measured on the same host. Six candidates were built
from the Unsloth Q8_0 high-precision source at the same byte budget using llama.cpp's
imatrix-based quantizer (`--target-scoring estimated` and explicit tensor-type overrides,
including the vendor's exact per-tensor type mix). **Every candidate regressed on WikiText-2**
against the vendor's full-Hessian GPTQ baseline; several beat the baseline on the holdout, but
the gate requires no regression on both sets, so none is accepted. The only lever that could
plausibly close the remaining ~3 % WikiText-2 gap - `--target-scoring measured` via
`llama-imatrix --dkl-probe` - cannot run on this box: the probe skips every tensor whose source
type is not F32/F16/BF16 (it probes nothing on the 27.58 GiB Q8_0 source) and forces non-mmap
full residency (`load_mode=none`) of a 51.9 GiB BF16/F16 model, which does not fit this desktop's
commit headroom (~15 GiB free of 72 GiB) or 63.46 GiB RAM with the desktop resident, and 418
per-tensor 2x512-token probes would run at host-BF16 speed (hours). The one inference rule was
kept throughout: one llama-server / llama-perplexity / llama-quantize / llama-imatrix process at
a time, GPU idle between runs.

## Baseline (current True-8GB GPTQ file)

- File: `C:/Users/kevin/models/muse-glimmer-1.5-30b-true8gb/muse-glimmer-1.5-30b-true8gb-gptq.gguf`
  (`verycoololiver/Muse-Glimmer-1.5-30B-8GB-GGUF` rev `a67d1fb4ba42ec9e60d43a38b1c9abd319030127`),
  **8,048,719,488 B, sha256 `99db661508e49ec7678f360c60a3182c314bd2d796bfbb61c6d107652e0be70f`**,
  27.855B params, 2.308 bpw, 731 tensors (IQ2_XXS 265 / 22.860B params, Q4_K 103 / 1.026B, Q8_0
  26, IQ2_XS 22 / 1.234B, Q3_K 2 / 2.690B = token_embd + output, F32 313).
- Source for candidates: `unsloth/Muse-Glimmer-1.5-30B-GGUF` rev `3fd47b689ebdc2e160b537717cae869a85e1811a`
  `Muse-Glimmer-1.5-30B-Q8_0.gguf`, 29,612,982,336 B, sha256
  `3ecb6a111c87cd1ebf51898b2f5472d2d4faeb639ca9dfa058d34fac19a3e77f` (verified). Unsloth BF16 GGUF
  is 55,725,521,120 B (not downloaded); official `meta-models/Muse-Glimmer-1.5-30B` BF16 is
  55.49 GiB (12 safetensors, not downloaded).
- Engine: llama.cpp b13876 (`build 13876`, commit `6ea86e841`), Windows CUDA.
- **Corpora** (`C:/Users/kevin/ai_bench/muse-glimmer-quant-20270102/`):
  - WikiText-2 raw test `wiki-test.raw` 1,299,261 B sha256
    `a6f23df4148d59ae891819f5b155171aed6295bbd97a77216418155696f83c9a` (20 x 512 scored);
  - new holdout `holdout-multidomain-20270102.txt` 212,202 B sha256
    `2aba2836465f01b298270feb40fb8543e8e285091db045b9711df61fc680745e` (code/math/GSM8K/BBH/
    JSON rows/notes/tool-prose, 108 x 512 = 55,296 tokens, disjoint from calibration; the
    2027-01-01 `holdout-multidomain.txt` sha256 `c66e4b63...` is no longer on disk);
  - calibration `calib-mixed-20270102.txt` 434,269 B sha256
    `a33a611352d25ad3a43734cced3eb2257cd1c05bd2ed36a849661b8e6782140f` (~92 % WikiText-2 train
    for the first 160 chunks) and `calib-diverse2-20270102.txt` 1,682,234 B sha256
    `40dbac14e7b39ea29f0d4bb7281b7ce72e93e3841b87f09412021ed0e0982b20` (interleaved wiki/code/docs).
- **Gold logits** (Q8_0 source, `llama-perplexity --fit on --save-all-logits`): WikiText-2
  20 x 512 -> `gold-wiki-20x512.logits` 2,060,971,380 B, gold PPL **7.4042 +/- 0.27955**;
  holdout 108 x 512 -> `gold-holdout-20270102.logits` 11,129,245,364 B, gold PPL **3.0808 +/-
  0.03940**.
- **KLD / perplexity** (baseline vs Q8_0 gold; `llama-perplexity -c 512 -b 512 -ub 512 -t 1
  -ngl 99 -ot "^token_embd\.weight=CPU" -fit off -fa on --no-warmup --kl-divergence
  --kl-divergence-base <gold>`, `-t 1` for the baseline/candidate runs):
  - **WikiText-2 20 x 512**: Mean PPL(Q) **9.893650 +/- 0.377228**, Mean PPL(base) 7.384340,
    ratio 1.339815; mean KL divergence **0.382276 +/- 0.010960**, median KLD **0.144715**,
    same top-p **76.863 +/- 0.591 %**. (Vendor reference: PPL 9.7481, KLD 0.3851/0.1451,
    top-1 76.61 % - protocol reproduced.)
  - **Holdout 108 x 512**: Mean PPL(Q) **4.187123 +/- 0.058176**, Mean PPL(base) 3.079624,
    ratio 1.359622; mean KLD **0.344879 +/- 0.003736**, median KLD **0.095971**, same top-p
    **80.850 +/- 0.237 %**.
- **32K q8_0 fit** (desktop, `llama-server -ngl 99 -ot "^token_embd\.weight=CPU" -fit off -c
  32768 -ctk q8_0 -ctv q8_0 -b 256 -ub 256 -fa on -t 16 --jinja --reasoning-effort low`):
  **9,307 MiB used / 2,637 MiB free** at load, 9,317 / 2,627 after a 28,701-token request
  (12,227 MiB card). The 2027-01-01 laptop (8,188 MiB card) read 7,571/386 at load and
  7,577/380 after 28K.
- **Speed** (desktop): `llama-bench` 3 reps -> **pp512 1,665.22 +/- 5.15 tok/s, tg128 60.67 +/-
  0.11 tok/s**; llama-server 28,701-token prompt -> **long_pp 1,484.19 tok/s** (19,338 ms),
  **long_tg 46.21 tok/s** (64 tokens, 1,363 ms). Laptop 2027-01-01: 685.68 / 26.45 / 726.08 /
  22.21.
- **30-task battery** (10 tasks x 3 runs, temperature 0.0, seed 0, max_tokens 640,
  `benchmarks/quality-pass-2026-11-22.py --runs 3 --max-tokens 640 --seed 0`, vendor flags):
  **desktop 29/30** - `no_invention` run 1 failed ("neither declined nor dated"), runs 2-3
  passed; the 2027-01-01 laptop run of the same battery was **30/30**. Log
  `battery-base-desktop.log`, JSON `battery-base-desktop.json`.

## What was tried for improvement

All candidates are built from `Muse-Glimmer-1.5-30B-Q8_0.gguf` with
`llama-quantize --allow-requantize` (required only because the source is itself Q8_0; **none is
requantized from the existing GPTQ True-8GB file** - `requantized_from_existing: false`).

Importance matrices computed on the Q8_0 model (`llama-imatrix --fit on -fa on -t 24
--process-output -ofreq 20 -c 512 -b 512 -ub 512 --chunks N`):
- **mixed**: 160 chunks = 81,920 tokens, `imatrix-q8-mixed-20270102.gguf` 26,858,304 B sha256
  `20e91428163cd051afb8d1123ea9d1672e55fc782e976a6c79c7afb6c55f043d`, calib PPL 6.0151.
- **diverse**: 200 chunks = 102,400 tokens, `imatrix-q8-diverse2-20270102.gguf` 26,858,336 B
  sha256 `0d9acb8f86d3a81a6f96378fc8267ddf433709befba8d694ade81e03129e1656`, calib PPL 5.0417.

| candidate | bytes | sha256 (12) | types / allocation | WikiText-2 20x512: PPL / mean KLD / median KLD / top-1 | holdout 108x512: PPL / mean KLD / median KLD / top-1 | verdict |
|---|---|---|---|---|---|---|
| **baseline GPTQ** | 8,048,719,488 | `99db6615...` | vendor mix | **9.894 / 0.3823 / 0.1447 / 76.86 %** | **4.187 / 0.3449 / 0.0960 / 80.85 %** | reference |
| A | 8,048,670,784 | `d4f5ecc4...` | estimated, sub-2-bit allowed, mixed imatrix: IQ3_XXS 130, IQ2_XXS 101, **IQ1_S 81** (all 52 attn_gate + 29 ffn_gate), IQ2_XS 60, IQ2_S 26, IQ3_S 18, Q2_K 2 (token_embd) | 10.501 / 0.4392 / 0.2095 / 74.45 % | not run | rejected |
| B | 8,184,409,920 | `c09ad359...` | vendor-mix override file v1: pattern `output.weight` regex-matched `attn_output.weight` (52 tensors -> Q3_K), over budget by 135.7 MB | not run | not run | discarded (method fault, fixed with anchored escaped patterns) |
| C | 8,048,734,016 | `2d42d265...` | vendor's exact per-tensor mix, 418 anchored overrides (IQ2_XXS 265, Q4_K 103, Q8_0 26, IQ2_XS 22, Q3_K 2), mixed imatrix | 10.475 / 0.4589 / 0.2194 / 73.53 % | 4.075 / 0.3226 / 0.1068 / 81.39 % | rejected |
| D | 8,048,734,016 | `4e5f51fe...` | vendor mix + diverse imatrix | 10.508 / 0.4713 / 0.2323 / 73.28 % | not run | rejected |
| **E** (kept) | 8,048,687,424 | `03be7bc1...` | estimated, `--target-exclude IQ1_S,IQ1_M,Q1_0,TQ1_0,TQ2_0,PTQ1_0,Q2_0,Q2_K`, mixed imatrix: IQ2_XXS 215 (17.71B), IQ3_XXS 103 (1.74B), IQ2_XS 52 (1.31B), IQ2_S 47 (5.75B; 43 ffn_down), Q3_K 1 (token_embd), output IQ2_XXS | **10.203 / 0.4027 / 0.1956 / 75.16 %** | **3.787 / 0.2380 / 0.0651 / 83.87 %** | rejected (best; holdout all better, WikiText-2 all worse) |
| F | 8,047,259,712 | `5846cf84...` | E mix + output.weight Q4_K, ffn_down all IQ2_XXS | 10.338 / 0.4410 / 0.2019 / 74.24 % | 3.937 / 0.2878 / 0.0919 / 82.28 % | rejected |
| G | 8,045,865,280 | `cfd31696...` | E mix + SWA K/V Q4_K, global K/V Q8_0 (baseline precision), 8 ffn_down IQ2_S->IQ2_XXS | 10.238 / 0.4036 / 0.1893 / 75.55 % | 3.781 / 0.2341 / 0.0627 / 84.06 % | rejected (best holdout, best WikiText-2 median/top-1 of candidates) |

Commands (exact): candidate E (and A) used
`llama-quantize.exe --allow-requantize --imatrix imatrix-q8-mixed-20270102.gguf --target-size 8048719488 --target-scoring estimated [--target-exclude IQ1_S,IQ1_M,Q1_0,TQ1_0,TQ2_0,PTQ1_0,Q2_0,Q2_K] --max-buffer-size 2048 Muse-Glimmer-1.5-30B-Q8_0.gguf <out>.gguf`;
candidates C/D/F/G used `--tensor-type-file override-*.txt <out>.gguf IQ2_XXS` with anchored
escaped regex overrides for all 418 non-F32 tensors. Candidate E is kept at
`D:/models/muse-glimmer-1.5-30b-improved/candE.gguf`; A/C/D/F/G were deleted from the 21 GB-free
D: volume after recording (they are reproducible from the override files / commands and the
scratch logs `quant*.log`, `kld-*-*.log`).

### Findings

1. **The quantizer gap is the wall, not the type mix.** Replicating the vendor's exact
   per-tensor type mix with our imatrix-only quantizer (candidate C) gave WikiText-2 PPL
   10.475 vs the GPTQ baseline 9.894 on the same mix - a 5.9 % PPL penalty attributable to
   GPTQ error feedback / vendor calibration, not to the mix. Candidate E's estimated
   allocation recovers half of that (10.203, +3.1 % PPL, +5.3 % mean KLD, +1.7 pt top-1) but
   its median KLD is still 0.1956 vs 0.1447.
2. **Holdout vs WikiText-2 asymmetry.** All candidates that were evaluated on the holdout
   (C, E, F, G) beat the GPTQ baseline on mean KLD and top-1, and E/G/F on most or all four
   metrics (G: PPL 3.781 vs 4.187, mean KLD 0.234 vs 0.345, median 0.063 vs 0.096, top-1
   84.06 % vs 80.85 %). The vendor GPTQ file is relatively stronger on WikiText-2 and weaker
   on code/JSON/mixed text; our imatrix quants are the reverse. The gate requires no
   regression on *both* sets, so this does not pass.
3. **Sub-2-bit types (IQ1_S on attn_gate / ffn_gate) hurt** (candidate A: 10.501 vs E 10.203).
4. **LM-head upgrade did not pay for ffn_down loss** (F: output Q4_K, ffn_down IQ2_XXS -> worse
   on both sets). **K/V at baseline precision helped median KLD/top-1 slightly** (G: median
   0.189 vs E 0.196, top-1 75.55 vs 75.16) but cost ffn_down precision, leaving PPL worse
   than E.
5. **`--dkl-probe` infeasible here.** `tools/imatrix/imatrix.cpp` (commit `6ea86e841`,
   lines ~1975-2000) skips any tensor whose file type is not F32/F16/BF16 - nothing is probed
   on the Q8_0 source - and forces `LLAMA_LOAD_MODE_NONE` (full residency, ~2470-2476) for a
   BF16/F16 source: 51.9 GiB vs ~15 GiB free commit, ~63.5 GiB total RAM, and 418 tensor
   probes x 2 x 512 tokens would take hours with most layers on CPU. So `--target-scoring
   measured` could not be used.
6. **Method fault recorded.** When D: filled to 100 % during candidate F's first
   quantization, `llama-quantize` exited 0, printed the correct `quant size 7661.94 MiB`
   summary, and left a truncated 5.7 GB file whose header parsed as zero tensors. The rebuild
   after freeing space parsed correctly (8,047,259,712 B). Every later candidate was checked
   for exact byte size and header parse before evaluation.

## 2027-01-01 laptop reference (kept)

The earlier laptop run (llama.cpp b13810, RTX 4060 Laptop 8 GB, 15.65 GiB RAM) measured the
same baseline on a reduced 1x512 protocol: WikiText-2 20x512 PPL 9.7846; WikiText-2 chunk-1
KLD 0.309277/0.061207/87.451 %; holdout chunk-1 0.482193/0.313285/69.412 %; 30/30 battery;
32K q8_0 fit 7,577/380 MiB; 28K 726.08 pp / 22.21 tg; llama-bench 685.68/26.45. Its candidate1
(8,048,670,752 B, sha256 `fe4fd59b...`) scored PPL 10.4039. Superseded for this row by the
desktop 20x512 and 108x512 measurements; kept in `laptop_2027_01_01_reference` and
`experiments` of the result JSON.

## Not done, and why

- `llama-imatrix --dkl-probe` / `--target-scoring measured` from a BF16 source (or GPTQ /
  Hessian error-feedback tooling, SBSB scale distillation): needs a host that can hold the
  ~52 GiB BF16 model fully resident and run 418 probe decodes at GPU speed - a 96+ GB RAM
  machine (or the vendor's TPU pipeline); not possible on this 63.46 GiB desktop with ~15 GiB
  commit headroom.
- A 65k-token held-out set (vendor protocol): the 108x512 holdout (55,296 tokens) is the
  locally measured substitute; 128x512 would be ~2 min more on this GPU but was not needed
  because all candidates already fail on WikiText-2.
- Battery and fit on a candidate: not run because no candidate passed the quality bar (the
  gate only scores candidates that pass quality).

## What is now fragile / left on disk

- Scratch at `C:/Users/kevin/ai_bench/muse-glimmer-quant-20270102/`: Q8_0 gold logits
  (`gold-wiki-20x512.logits` 2.06 GB, `gold-holdout-20270102.logits` 11.13 GB), imatrix
  files (26.9 MB each), corpora, logs, override files, `battery-base-desktop.json`,
  `bench-base-desktop.json`.
- Model files outside the repo: baseline on C: (`C:/Users/kevin/models/muse-glimmer-1.5-30b-true8gb/`),
  Q8_0 source on C: (`C:/Users/kevin/models/muse-glimmer-1.5-30b-q8/`, 27.6 GiB), kept candidate
  E on D: (`D:/models/muse-glimmer-1.5-30b-improved/candE.gguf`, 8.0 GB; D: 28 GB free after
  cleanup, C: 72 GB free). Candidate A/C/D/F/G were deleted; they are reproducible from the
  override files and commands above.
- The desktop baseline battery scored 29/30 (`no_invention` run 1) vs 30/30 on the laptop; a
  candidate needs >= whatever baseline number is recorded, and the desktop re-run is the
  same-host number.
- Any resumed attempt should start at `--target-scoring measured` on a host that can hold
  the BF16 model, or use a GPTQ/Hessian quantizer (not present in llama.cpp b13876).
