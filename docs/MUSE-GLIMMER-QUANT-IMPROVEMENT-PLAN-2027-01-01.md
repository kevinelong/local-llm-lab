# Muse Glimmer 1.5 30B True-8GB quantization improvement plan (task for Claude)

Date: 2027-01-01. Row: `docs/rows/muse-glimmer-true8gb-quantization-improvement.json`.
Gate: `tools/gate-muse-glimmer-quant-improvement.py`.
Result: `results/muse-glimmer-true8gb-quantization-improvement-2027-01-01.json`.
Evidence: `docs/evidence/muse-glimmer-true8gb-quantization-improvement.md`.

## Task for Claude (read this whole document first)

Improve the quantization of Muse Glimmer 1.5 30B for the 8 GB RTX 4060 Laptop at equal or
smaller file size than the current True-8GB GPTQ pack. The current file is already a
hand-tuned 2.308 bpw mix made with full-Hessian block-256 GPTQ on a TPU; the realistic wins
are **measured-KL bit allocation, per-tensor type overrides, newer llama.cpp quant types, and
(if compute allows) full-layer GPTQ or end-to-end scale distillation**. Do **not** requantize
the existing GPTQ GGUF (`llama-quantize --allow-requantize` warns of severe quality loss) and do
not change serving flags alone.

Work on a machine that can hold the high-precision source: the laptop has 15.65 GiB RAM and
cannot load BF16 30B (~61 GB); use the desktop (RTX 5070 12 GB, 64 GB RAM) or cloud/TPU. The
laptop is for the 8 GB fit, speed, and final serve checks. One inference workload at a time;
keep the lab's RAM/GPU gates; record every command, hash, and result.

## Baseline facts (measured, do not redo the download)

- Pack: `verycoololiver/Muse-Glimmer-1.5-30B-8GB-GGUF`, revision
  `a67d1fb4ba42ec9e60d43a38b1c9abd319030127`, file `muse-glimmer-1.5-30b-true8gb-gptq.gguf`,
  **8,048,719,488 B**, sha256
  `99db661508e49ec7678f360c60a3182c314bd2d796bfbb61c6d107652e0be70f` (verified).
  Local path: `C:/Users/kevin/models/muse-glimmer-1.5-30b-true8gb/`.
- License: Apache-2.0 (base `meta-models/Muse-Glimmer-1.5-30B`), vision is separate; our
  tests are text-only.
- Our measurement (`results/muse-glimmer-1.5-30b-true8gb-laptop-2027-01-01.json`): llama.cpp
  b13810 (commit `2bbde6cd1`), vendor 8 GB flags
  `-ngl 99 -ot "^token_embd\.weight=CPU" -fit off -b 256 -ub 256 -fa on -t 16 --jinja`,
  53/53 layers on GPU; 32K `q8_0` KV fits **7,571 used / 386 MiB free** at start and
  **7,577 / 380** after a 28K request; 28K **726.1 pp / 22.21 tg**; llama-bench (3 reps)
  **685.68 pp512 / 26.45 tg128**; commit available 4.16-4.40 GiB at server start (2.28-2.85
  after the 28K request), commit limit constant 26.67 GiB; chat with `--jinja` -> `OK`
  (369 chars of reasoning at default effort). Short-512 output sha256 `617db266d8...`,
  long-28K output sha256 is in the result JSON.
- The 30/30 quality battery has **not** been run on this True-8GB file. The desktop ran it on
  the 15.69 GB Unsloth `UD-Q4_K_XL` pack (30/30, b13515, `--fit on`, 35/53 layers on GPU,
  10.2 tok/s) - do not treat that as the True-8GB score.

### Parsed tensor mix of the current True-8GB file (731 tensors, 27.855B params, 2.308 bpw)

| type | tensors | params | size | bpw | where |
|---|---:|---:|---:|---:|---|
| IQ2_XXS | 265 | 22.860B | 5.489 GiB | 2.06 | all 52 `ffn_gate`/`ffn_up`, 44 `ffn_down`, 39 each `attn_q`/`attn_gate`/`attn_output` |
| Q3_K | 2 | 2.690B | 1.076 GiB | 3.44 | `token_embd.weight` + `output.weight` (551 MiB each - 14 % of the file) |
| Q4_K | 103 | 1.026B | 0.537 GiB | 4.50 | all 39 SWA K/V, 13 global `attn_output`, 13 global `attn_q`/`attn_gate`, boundary `ffn_down` etc. |
| IQ2_XS | 22 | 1.234B | 0.332 GiB | 2.31 | 6 boundary `ffn_down`, 8 global `attn_q`/`attn_gate` |
| Q8_0 | 26 | 0.044B | 0.044 GiB | 8.50 | all 13 global K/V |
| F32 | 313 | 0.001B | 0.005 GiB | 32.00 | norms (exact `1.0 + w` centered RMSNorms) |
| **total** | **731** | **27.855B** | **7.484 GiB** | **2.308** | zero 1-bit tensors |

How the author built it (from the HF README, quoted facts - treat as vendor claims to check):
TPU v5e-8, 128 GiB HBM; full-rank input Hessians across all 52 layers + `output.weight` over
131,072 calibration tokens (OpenCoder, rStar-Coder, GSM8K train, UltraChat, WikiText-2 train;
claimed zero test overlap); Safe Block-256 Exact-GGML GPTQ (`actorder=True`, llama.cpp native
quantizers) with a per-projection validation gate (won 678/678 projections); "zero-1-bit
architectural protection" by heuristics. Engine was llama.cpp b13710.

Vendor evaluation (WikiText-2 test, 20 x 512 = 10,240 tokens, vs Q8_0 gold PPL 7.2659):

| model | size | mean PPL | PPL ratio | mean KLD | median KLD | top-1 |
|---|---:|---:|---:|---:|---:|---:|
| this True-8GB GPTQ | 7.496 GiB | 9.7481 | 1.345x | 0.3851 | 0.1451 | 76.61 % |
| Ristretto-Universal-True8GB | 7.491 GiB | 10.0181 | 1.382x | 0.3931 | 0.1929 | 75.90 % |
| Unsloth UD-IQ2_XXS (10+ GiB tier) | 10.003 GiB | 7.7821 | 1.074x | 0.0942 | 0.0344 | 88.65 % |
| KLDQ-v4-MCKP-IQ3_XXS (10+ GiB) | 10.418 GiB | 7.7159 | 1.065x | 0.0939 | 0.0293 | 88.29 % |

The vendor also claims a 65,536-token disjoint multi-domain holdout: val_PPL 10.2392 vs BF16
teacher 9.9080 (1.033x), val_KLD 0.23316, top-1 83.64 %. **The two tables disagree sharply
(1.345x vs 1.033x) - the first task is to reproduce both protocols on our side before
optimising.** Also note the vendor's only hardware measurement is a Tesla T4 (295.4 pp / 8.60
tg at 32K; 32K q8_0 peak 7,603 MiB on an 8,192 MiB card).

## Do not do

- Do not `llama-quantize --allow-requantize` the current IQ2_XXS/IQ2_XS/Q3_K/Q4_K file; requirement
  is `requantized_from_existing: false`.
- Do not use the 15.69 GB UD-Q4_K_XL file or a 2-bit quant as the quantization source for a
  "best" claim; use official BF16 (or a documented higher-precision source) and record it.
- Do not tune serve flags instead of the weights; the serving recipe is already fixed (see the
  laptop doc / `start-server-qwen4-35b-a3b.cmd` for Qwen4; Muse uses the vendor flags above).
- Do not trust one 10,240-token WikiText-2 number; evaluate both protocols plus the 30-task
  battery and held-out domains.
- Do not delete the mmproj or claim vision was tested; this task is text-only.

## Plan

### 0. Independent baseline evaluation (required before any candidate)

Run on the current file; record commands, engine build, date, host, and hashes.

1. **Perplexity + KLD** with `llama.cpp` b13810 tools (or newer b13876 if staged):
   - Save a Q8_0 gold logits file for WikiText-2 test (20 x 512) and for a >= 64k-token disjoint
     multi-domain held-out set (code, math/reasoning, chat/agent/tool, prose; keep calibration
     material out of it). Use `-t 1` and the same tokenization/chunking for every arm.
   - `llama-perplexity.exe -m <model.gguf> -f <corpus.txt> -c 512 -t 1 --chunks 20 --kl-divergence --kl-divergence-base <gold.logits>`
     (check `llama-perplexity --help` for the exact `--save-all-logits` / `--kl-divergence-base`
     pairing in this build). Report ppl, mean KLD, median KLD, top-1.
   - The lab's `instruments/kld_compare.py` is the independent log-prob comparator
     (`--selftest` passes); use it to cross-check logits if you save them.
2. **30-task battery** on the current file (10 tasks x 3 runs, temperature 0, seed 0,
   max_tokens 640): `benchmarks/quality-pass-2026-11-22.py --base-url ... --model ... --label ... --out ... --runs 3 --max-tokens 640 --seed 0`
   (or the desktop's copy of the same script). Record `passed` / `possible` (30).
3. **32K q8_0 fit and speed on the laptop** (RTX 4060 Laptop, 8,188 MiB VRAM):
   - Start the server with `-ngl 99 -ot "^token_embd\.weight=CPU" -fit off -c 32768 -ctk q8_0
     -ctv q8_0 -b 256 -ub 256 -fa on -t 16 --jinja`; record nvidia-smi used/free at start and
     after a 28K request; check the 28K needle recall (vendor's 5/5 code-recall prompt) and
     llama-bench pp512/tg128.
   - Baseline expected from 2027-01-01: used/free 7,571/386 at start, 7,577/380 after 28K;
     28K 726.1 pp / 22.21 tg; llama-bench 685.68/26.45. Reconfirm if the box state changed.

### 1. Measure per-tensor sensitivity (what the vendor did not do)

On the machine holding the high-precision source, with the b13810 (or newer) toolchain:

```text
llama-imatrix.exe -m <source.gguf> -f <calibration.txt> -o imatrix.gguf \
  --dkl-probe --probe-chunks 2 --process-output -t 1
```

- `--dkl-probe` measures the degrade-one delta-KL of each tensor; it is stored in the imatrix
  and is what `llama-quantize --target-scoring measured` consumes.
- Calibration corpus (target: ~100k-131k+ tokens, disjoint from held-out): code (Python/C++),
  math/reasoning traces, chat/agent/tool-use and JSON, prose, WikiText-2 train. Keep
  held-out WikiText-2 test and the multi-domain set out of calibration.
- Save the imatrix file and its sha256; record the corpus files/word counts.

### 2. Quantize at the same byte budget with measured scoring

```text
llama-quantize.exe <source.gguf> <candidate.gguf> \
  --imatrix imatrix.gguf \
  --target-size 8048719488 \
  --target-scoring measured \
  --tensor-type-file <overrides.txt>
```

- `--target-size` (bytes) keeps the file at or below the current 8,048,719,488 B; the automatic
  selector chooses types from the measured dKLs. `--target-scoring measured` beats
  `estimated`; first run with no overrides, then add overrides.
- Check `llama-quantize --help` in the build for the new types supported by b13810:
  `Q1_0` (1.125 bpw), `IQ1_S` (1.56), `IQ1_M` (1.75), `TQ1_0` (1.69), `TQ2_0` (2.06),
  `PTQ1_0` (1.75), `Q2_0` (2.25), `IQ2_M` (2.70), plus `IQ2_XXS`/`IQ2_XS`/`IQ2_S`/
  `IQ3_XXS`/`IQ3_XS`/`Q3_K`/`IQ4_XS`/`Q4_K`. Exclude any type whose runtime support or 8 GB
  speed you have not verified (`--target-exclude`).
- Candidate bit-allocation hypotheses to test (each at the same byte target, scored on both
  eval sets, not just one):

  1. **Bulk upgrade**: 22.86B params (82 %) are IQ2_XXS. Spend bits on the highest-dKL tensors
     (likely first/last layers, `ffn_down` boundaries, attention) to IQ2_XS/IQ2_S/IQ3_XXS,
     funded by moving the lowest-dKL layers to 1-bit/ternary types (`IQ1_S`/`TQ1_0`/`IQ1_M`/
     `Q1_0`) or downshifting some Q4_K tensors. The author's "zero-1-bit" rule is a heuristic;
     test it.
  2. **Embedding/output**: `token_embd.weight` + `output.weight` are 2.690B params = 1.076 GiB
     (14 % of the file, Q3_K). Test Q2_K/IQ2_XXS/IQ4_XS vs Q4_K there by KLD; the output
     matrix may deserve more bits than the embedding (or vice versa).
  3. **Q4_K protection (103 tensors, 1.026B, 0.537 GiB)**: test lowering each group (39 SWA
     K/V, 13 global `attn_output`, global `attn_q`/`attn_gate`, boundary `ffn_down`); Q8_0 is
     only 44M params (0.044 GiB) for the 13 global K/V, so keep or test IQ4_XS for it.
  4. **Mixed type set**: try a second setting that leaves IQ1 types out, to separate the
     benefit of new low-bit types from improved allocation.
  5. **Quantizer strength (compute permitting)**: full-layer Hessian GPTQ with full-block
     Cholesky, tuned damping/actorder, rather than the vendor's 256-column blocks; and the
     author's own stated next step - end-to-end scale distillation / SBSB (block-scale
     calibration against teacher logits). Record TPU/GPU hours and source.
  6. **Calibration**: repeat the best allocation with a second calibration mix (more
     code/agent-tool vs prose) to check KLD stability; report both.

### 3. Evaluate every candidate identically

- Same two eval sets (WikiText-2 20 x 512 + >= 64k multi-domain holdout), Q8_0 gold logits,
  `-t 1`; same 30-task battery; same laptop 32K q8_0 fit/needle/speed tests; record bytes,
  sha256, type histogram, quantize command, imatrix sha256, and source.
- Keep all failed/partial experiments in an `experiments` array in the result JSON, but put
  only accepted candidates in `candidates` (the gate checks every entry there).

### 4. Acceptance (encoded in the gate)

- **Size**: `bytes <= 8,048,719,488` (current baseline); a new sha256.
- **Source**: `built_from` names official BF16 (or a documented higher-precision source), and
  `requantized_from_existing` is `false`.
- **Quality**: on both `wikitext2` and `holdout`, PPL / mean KLD / median KLD must be <= baseline
  and top-1 >= baseline, with at least one strict improvement. (Baseline is the same
  evaluation on the current file; vendor numbers are reference only.)
- **Battery**: `possible == 30` and `passed >= baseline.battery.passed`.
- **Fit**: 32K `q8_0` on the 8 GB laptop: `vram_used_mib <= 8000` and `vram_free_mib >= 100`;
  record context 32768 and `kv: "q8_0"`.
- **Speed**: `pp512`, `tg128`, `long_pp`, `long_tg` each >= 95 % of baseline.
- **Blocked**: if official BF16 or a machine with enough RAM cannot be obtained, write
  `outcome: "blocked"` with `blocked_reason`, a non-empty `tried` list, and still record the
  baseline evaluation fields (`baseline` with engine, both eval sets, battery, 32K fit, speed);
  explain the block in the evidence note. Do not requantize the existing file to avoid a block.
- **Docs**: `docs/evidence/muse-glimmer-true8gb-quantization-improvement.md` states the
  one-inference rule, baseline, 32K fit, battery, KLD/perplexity, sha256 (and anything tried
  for a blocked outcome); `python tools/check-docs.py --root .` exits 0.

## Result JSON contract

`results/muse-glimmer-true8gb-quantization-improvement-2027-01-01.json`:

```json
{
  "model": "Muse-Glimmer-1.5-30B-True8GB",
  "outcome": "improved | blocked",
  "baseline": {
    "path": "C:/Users/kevin/models/muse-glimmer-1.5-30b-true8gb/muse-glimmer-1.5-30b-true8gb-gptq.gguf",
    "bytes": 8048719488,
    "sha256": "99db661508e49ec7678f360c60a3182c314bd2d796bfbb61c6d107652e0be70f",
    "engine": "llama.cpp b13810 2bbde6cd1",
    "wikitext2": {"ppl": 0.0, "mean_kld": 0.0, "median_kld": 0.0, "top1": 0.0},
    "holdout": {"ppl": 0.0, "mean_kld": 0.0, "median_kld": 0.0, "top1": 0.0},
    "battery": {"passed": 0, "possible": 30},
    "fit32k": {"context": 32768, "kv": "q8_0", "vram_used_mib": 0, "vram_free_mib": 0},
    "speed": {"pp512": 0.0, "tg128": 0.0, "long_pp": 0.0, "long_tg": 0.0}
  },
  "candidates": [{
    "path": "C:/Users/kevin/models/muse-glimmer-1.5-30b-improved/candidate.gguf",
    "bytes": 0,
    "sha256": "<64 hex>",
    "built_from": "meta-models/Muse-Glimmer-1.5-30B BF16 (GGUF)",
    "requantized_from_existing": false,
    "quantize_command": "llama-quantize.exe ... --target-size 8048719488 --target-scoring measured --imatrix imatrix.gguf",
    "imatrix_sha256": "<64 hex>",
    "types": {"IQ2_XXS": 0, "...": 0},
    "wikitext2": {"ppl": 0.0, "mean_kld": 0.0, "median_kld": 0.0, "top1": 0.0},
    "holdout": {"ppl": 0.0, "mean_kld": 0.0, "median_kld": 0.0, "top1": 0.0},
    "battery": {"passed": 0, "possible": 30},
    "fit32k": {"context": 32768, "kv": "q8_0", "vram_used_mib": 0, "vram_free_mib": 0},
    "speed": {"pp512": 0.0, "tg128": 0.0, "long_pp": 0.0, "long_tg": 0.0}
  }],
  "experiments": [],
  "blocked_reason": "",
  "tried": []
}
```

Numbers above are placeholders; fill them with measured values. Keys inside `wikitext2`,
`holdout`, `battery`, `fit32k`, `speed` are required exactly as shown. `baseline.bytes` and
`baseline.sha256` must be the current file's values; every entry in `candidates` must pass all
checks (put rejected trials in `experiments`).

## Environment notes

- Laptop: RTX 4060 Laptop 8 GB (8,188 MiB), 15.65 GiB physical RAM, i9-13950HX; llama.cpp
  b13810 at `C:/Users/kevin/tools/llama-b13810` (`llama-imatrix.exe`, `llama-quantize.exe`,
  `llama-perplexity.exe`, `llama-server.exe`, `llama-bench.exe`); the 8 GB fit tests and 32K
  serve recipe are in `docs/LAPTOP-8GB-HOST-CACHE-AND-RAM-2026-12-29.md`.
- Desktop: RTX 5070 12 GB, 64 GB RAM (from `docs/evidence/muse-glimmer-1-5-30b-is-tested-on-llama-cpp.md`);
  use its staged llama.cpp build; D: is the model disk; check free disk before downloads.
- The lab's 30-task battery is `benchmarks/quality-pass-2026-11-22.py`; the KLD comparator is
  `instruments/kld_compare.py` (selftest passes). Run one inference workload at a time and
  shut down servers between arms.
- Full-fidelity source: `meta-models/Muse-Glimmer-1.5-30B` (HF, Apache-2.0). If gated access
  or the machine's RAM blocks a BF16 path, record the blocked outcome rather than requantizing
  the 2.3 bpw file.
