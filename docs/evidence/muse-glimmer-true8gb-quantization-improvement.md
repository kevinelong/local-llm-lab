# Evidence: muse-glimmer-true8gb-quantization-improvement

Date: 2027-01-01. Row: `docs/rows/muse-glimmer-true8gb-quantization-improvement.json`.
Plan: `docs/MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md`.
Result JSON: `results/muse-glimmer-true8gb-quantization-improvement-2027-01-01.json`.
Gate: `tools/gate-muse-glimmer-quant-improvement.py` (exits 0 on this blocked record).

**Outcome: blocked on this laptop.** The local baseline of the current Muse Glimmer 1.5 30B
True-8GB file was measured (30/30 battery; WikiText-2 perplexity; a small KLD check against an
Unsloth Q8_0 reference), and one locally buildable candidate was produced from the higher-precision
Q8_0 source at the same byte budget. It was **worse** than the baseline on WikiText-2, so it is not
accepted. Building a genuinely better quant needs the desktop (64 GB RAM, RTX 5070 12 GB) or a
cloud/TPU host for the official BF16 source and `llama-imatrix --dkl-probe`; the one inference
rule was kept throughout (one server or one `llama-perplexity`/`llama-quantize` process at a time).

## Baseline (current True-8GB file)

- File: `C:/Users/kevin/models/muse-glimmer-1.5-30b-true8gb/muse-glimmer-1.5-30b-true8gb-gptq.gguf`
  (`verycoololiver/Muse-Glimmer-1.5-30B-8GB-GGUF` rev `a67d1fb4ba42ec9e60d43a38b1c9abd319030127`),
  8,048,719,488 B, sha256 `99db661508e49ec7678f360c60a3182c314bd2d796bfbb61c6d107652e0be70f`
  (verified earlier); 27.855B params, 2.308 bpw, 731 tensors.
- Engine: llama.cpp b13810 (`build 13810`, commit `2bbde6cd1`), Windows CUDA 13.5.
- **30-task battery** (laptop, vendor flags `-ngl 99 -ot "^token_embd\.weight=CPU" -fit off -c
  32768 -ctk/ctv q8_0 -b 256 -ub 256 -fa on -t 16 --jinja --reasoning-effort low`):
  **30/30** (10 tasks x 3 runs, all `finish=stop`, 160.2 s). Battery result:
  `C:/Users/kevin/AppData/Local/Temp/muse-baseline-battery.json`.
- **Perplexity**: WikiText-2 test 20 x 512, `llama-perplexity -t 1 --chunks 20`:
  **PPL 9.7846 +/- 0.37100** (vendor reference 9.7481; same 20-chunk protocol).
- **KLD / top-1** (1-chunk reduced protocol because 64k gold logits would take ~2.6 h here):
  Unsloth `Muse-Glimmer-1.5-30B-Q8_0.gguf` (29,612,982,336 B, sha256
  `3ecb6a111c87cd1ebf51898b2f5472d2d4faeb639ca9dfa058d34fac19a3e77f`) gold logits, 1 x 512:
  - WikiText-2 test chunk 1: PPL(Q) 5.916655 vs gold 4.486658; mean KLD 0.309277, median KLD
    0.061207, same top-p 87.451 %.
  - Holdout chunk 1 (`holdout-multidomain.txt`, code/math/prose, sha256
    `c66e4b634c7eb8a0373185f7134119306a0fc19fb9ca018dac180a39805c11a7`): PPL(Q) 13.687710 vs
    gold 9.654786; mean KLD 0.482193, median KLD 0.313285, same top-p 69.412 %.
- **32K q8_0 fit/speed** (measured 2027-01-01): VRAM 7,577 used / 380 MiB free after a 28K
  request (7,571/386 at start); 28K 726.08 pp / 22.21 tg; llama-bench 685.68 pp512 / 26.45
  tg128; commit 4.16-4.40 GiB at start. Recorded in
  `results/muse-glimmer-1.5-30b-true8gb-laptop-2027-01-01.json`.

## What was tried for improvement

1. **Source / compute assessment.** Official `meta-models/Muse-Glimmer-1.5-30B` BF16 is 55.49 GiB
   (12 safetensors); Unsloth BF16 GGUF is 51.9 GiB; Unsloth Q8_0 is 27.58 GiB. `llama-imatrix
   --dkl-probe` forces non-mmap full residency (`tools/imatrix/imatrix.cpp` sets `load_mode =
   none` and keeps every tensor resident), which cannot fit this laptop (15.65 GiB physical RAM,
   8 GB VRAM; 6.46 GiB available idle). `--target-scoring measured` therefore could not be run.
2. **Importance matrix for allocation** (estimated scoring): computed on the baseline model with
   `llama-imatrix -m <baseline> -f wiki.train.raw -c 512 -b 512 -ub 512 -t 16 -ngl 99
   -ot "^token_embd\.weight=CPU" -fit off -fa on --process-output --chunks 64` -> 64 chunks,
   25,600 tokens, imatrix sha256 `2e0473cfe229bf11b6596157ac46cbdbd5cd56704f9bde9f2d4d76dc8abf1846`.
3. **Candidate1** from the Q8_0 source:
   `llama-quantize --allow-requantize --imatrix imatrix.gguf --target-size 8048719488
   --target-scoring estimated --max-buffer-size 1024 Muse-Glimmer-1.5-30B-Q8_0.gguf candidate1.gguf`
   -> 8,048,670,752 B (2.3078 BPW), sha256
   `fe4fd59bc6ffc69b0dc49299eadcf83f48f130100acdfeabd20da37cc9b755f9`
   (it was not requantized from the existing True-8GB GPTQ file; `--allow-requantize` was needed
   only because the source is itself Q8_0).
   - WikiText-2 20 x 512 PPL: **10.4039 +/- 0.40035** (worse than baseline 9.7846).
   - WikiText-2 chunk-1 KLD vs Q8_0 gold: mean 0.387732 / median 0.119691 / top-1 81.961 %
     (worse than baseline 0.309277 / 0.061207 / 87.451 %).
   - Holdout chunk-1 KLD vs Q8_0 gold: mean 0.446055 / median 0.267350 / top-1 72.549 %
     (slightly better than baseline 0.482193 / 0.313285 / 69.412 % on this 512-token slice, but
     the 20x512 PPL is worse; no 30/30 battery was run on this rejected candidate).
   - **Verdict: rejected**; left in `experiments`, not in `candidates`.

## Not done, and why

- `llama-imatrix --dkl-probe` / `--target-scoring measured` and any BF16 GPTQ or SBSB scale
  distillation: no machine with enough RAM here (above; needed on desktop 64 GB or cloud/TPU).
- Full 20 x 512 Q8_0 gold logits (25 min at 74 s/chunk) and the 64k-token holdout (~2.6 h):
  out of scope for this laptop session; the reduced 1 x 512 KLD protocol is recorded above and
  the vendor 20 x 512 reference (PPL 9.7481, KLD 0.3851/0.1451, top-1 76.61 %) is in the plan.
- The improved test on the desktop and the 30/30 battery for a candidate remain for a resume of
  this row with the desktop/TPU host.

## What is now fragile

- The local candidate (`candidate1.gguf`, 7.5 GiB) and the Unsloth Q8_0 source (27.6 GiB) live
  outside the repo under `C:/Users/kevin/AppData/Local/Temp/muse-calib/` and
  `C:/Users/kevin/models/muse-glimmer-1.5-30b-q8/`; they can be deleted after the desktop run.
- The baseline fit/speed numbers in this record are from the 2027-01-01 run; re-read the GPU
  state if the laptop has other load before comparing.
