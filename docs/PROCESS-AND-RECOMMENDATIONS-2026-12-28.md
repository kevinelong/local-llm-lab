# Process and recommendation changes learned by 2026-12-28

What the recent measurements (12-19 -> 12-28) say about how to run the lab and what to
recommend on this box, and what would carry to a laptop. Every item names the evidence
it rests on.

## The machine (DARKTEXAS)

| component | detail |
|---|---|
| GPU | RTX 5070, 12 GB GDDR7, Blackwell sm_120 (~11.5 GB usable) |
| CPU / RAM | Core Ultra 9 285, 24 threads; 64 GB DDR5 (63.46 GiB visible, 67.46 GiB commit) |
| Disk today | D: 30.64 GiB free (model drive); C: 233.3 GiB free (system/page file) |
| OS | Windows 11, WSL (shut down when idle) |

The binding constraints are **12 GB VRAM**, **64 GiB RAM (maxed)**, and **D: free space**.
D:, not RAM, is the gate that blocks work most often now.

## What changed in process and recommendations

1. **Check disk before queuing a row.** The 2026-12-28 quant-ladder row
   (`results/qwen3.8-quant-ladder-2026-12-28.json`) was recorded **UNVERIFIED/blocked**:
   no Q2/Q3/Q4 pack on disk, smallest tier needs 65.70 GiB, narrowest three-tier ladder
   230.83 GiB (177.2 GiB after deduplicating the shared shard), against **30.64 GiB free on
   D:**. A row whose inputs cannot fit should not be queued; evict first (the 12-11 eviction
   reclaimed 127 GiB by deleting a three-generation-old model - see `DISK-2026-12-11-EVICTION.md`).
   Weights stay on D:, never C:.

2. **The tool surface is a first-order cost.** The FTS5 memory test
   (`results/fts5-memory-test-2026-12-19.json`, staged Inkling-2-Mini UD-IQ2_XXS, llama.cpp
   b13515): both the single-FTS5-tool surface and the current 11-tool surface scored 30/30
   with clean_finish 30/30, but prompt tokens per task were **289.9 (single tool) vs 1,277.1
   (current surface) - 4.4x fewer**. Prefer one narrow tool per task in agent harnesses;
   the tool list is where prompt cost grows.

3. **Flag tuning is not the lever; placement is.** The declared 14-cell search on nimble-9b
   (`docs/TUNE-nimble-9b-2026-12-05.md`) found best-over-baseline **1.00x** geomean (noise
   1.7 %); all-on-GPU arm spans 1.04x, all-on-CPU 1.37x, but **between** arms (offload) is
   **6.72x**. Do not chase flag-tuning videos. Two side results stand: `-ctk/-ctv q8_0` costs
   **0 %** speed and halves KV; `-ub 256` costs 3 %.

4. **Keep draft depth at 3.** b13385 `attn_input` drafter, n=3 runs per arm: n_max 3 is
   fastest (50.95-51.78 t/s); 1 and 2 are clearly slower (40.9, 45.9); 4-7 cluster within
   session noise (49.7-50.7). llama-cli's default of 3 is right.

5. **Long context: q8_0 KV is the default at >=64K, but certify quality separately.** KV q8_0
   vs f16 (`KV-Q8-VS-F16-2026-12-04.md`): at 128K the loader shows **24.00 GiB f16 vs 12.75
   GiB q8_0**, no measurable speed change; a temperature-0 repeat on 16 CPU threads produced
   a different fact list, so quality is unverified by sampled text - certify with KLD at `-t 1`.

6. **The engine spread is ~4x; use llama.cpp for speed and Strata only with a measured reason.**
   Same Inkling-2-Mini file: llama.cpp 67.4 tok/s, Strata 28.3 (our GGUF) / 17.1 (SQ-10),
   Colibri 23.5. Strata's own SQ-10 pack also fabricated a year at 17.1 tok/s.

7. **Big MoE is CPU-batch, not interactive.** gpt-oss-120b (63 GB) ran CPU-only at **7.1
   tok/s cold / 12-15 warm**, prompt 4.2 t/s -> a 1,000-token prompt costs ~4 minutes. Useful
   for overnight batch jobs, not interactive work.

8. **Serving telemetry: llama.cpp exposes means, not TTFT percentiles or expert-cache hit rate.**
   `expert-cache-hit-and-ttft.md` (2026-12-28): `--metrics` has counters/gauges only; no `ttft`,
   no histogram/percentile, no MoE cache-hit gauge. The MoE cache line prints only at clean
   context free (`hits/misses/hit rate`). Dashboards claiming per-request TTFT / p50 / expert
   cache hit cannot be reproduced from this build without a wrapper measuring first-token time
   and parsing the exit line.

9. **Measurement discipline:** the ten-task battery (30 evals) is retired as a ranking
   instrument (`DECISIONS-2026-11-23.md`); 1% claims are below its 3.33-point granularity.
   n=8 is 20 points wrong at n=30 (coding ladder 0.2). Temperature 0 is not deterministic on
   16 CPU threads (KV note above) - use `-t 1` or repeated runs.

10. **Loop-pass (Qwen4) is not a recommendation.** Passes 2/3 degrade corpus perplexity
    3.2827 -> 3.4791 -> 3.8832 and cost prefill (~27%); NaN fixed 12-14, quality not.

11. **Research pipeline lessons:** Watch Later harvest failed silently for 4 days (expired
    cookie; fixed 12-28, manifest 88 -> 130 videos) - check `COOKIES-EXPIRED.txt` and ledger
    yield rows, not just scan exit codes. The Google Photos queue is checked daily but only
    reported: scans must triage the backlog (042-085 triaged 12-28) and report
    "0 untriaged", not the backlog size.

## Recommendations today - this box

- **Default interactive model:** Qwen3.6-35B-A3B Q4_K_M on llama.cpp with MoE experts on CPU
  (the provisioned configuration in `README.md` §1); fast local coder: 9B fully on GPU
  (coding ladder 0.7/0.6/0.2 vs 27B 0.6/0.7/0.2 at 13x wall time); cloud model when quality
  matters.
- **Engine:** latest staged llama.cpp (b13515+/b13755 family), check the backend column when
  testing new CUDA builds.
- **Serve:** `-fa on -ctk/-ctv q8_0` at >=64K context, `-t 16`, `-ub 512`; don't tune flags
  further. Add `--metrics` only if you need counters; wrapper-measure TTFT.
- **Agent harness:** narrow tool surface per task (single tool where possible, 4.4x fewer
  prompt tokens).
- **Disk:** D: is the gate - evict before queuing; don't queue ladder measurements that need
  >30 GiB.

## Recommendations - laptop (8 GB VRAM RTX)

The laptop is an 8 GB VRAM RTX (class confirmed by Kevin 2026-12-28). **A first-party
measurement now exists** (`results/laptop-8gb-2026-12-28.json`); the third-party rigs below
are still listed as same-shape references but have not been repeated here.

**Laptop commands + JSON to send back: `docs/LAPTOP-8GB-BENCH-KIT.md`.** Quality is scored on the
desktop (same weights, temp 0, seed 0, same scorer); the laptop reports performance and placement.

### First-party: RTX 4060 Laptop 8 GB, 15.65 GiB RAM, i9-13950HX (measured 2026-12-28)

`results/laptop-8gb-2026-12-28.json`: **NVIDIA GeForce RTX 4060 Laptop GPU, 8188 MiB VRAM,
15.65 GiB RAM, 13th Gen Intel Core i9-13950HX (16 threads)**, Windows 10.0.26340. Model:
`unsloth/Qwen4-35B-A3B-GGUF` UD-IQ2_XXS (23,916,876,064 B, 2 shards, sha256-verified),
llama.cpp **b13762** (commit 5b90097e9, CUDA 13.5 Windows x64), `llama-bench` flags
`-t 16 -fa on -b 2048 -ub 512 -p 512 -n 128 -r 3`. Model drive is **C: NVMe** — **D: on this
machine is the Realtek PCIE Card Reader / SD card (92.6 MB/s)**.

| arm | storage | pp512 tok/s | tg128 tok/s |
|---|---|---|---|
| `-ngl 99 -ncmoe 28` (13/41 MoE layers on GPU, 28 on CPU) | C: NVMe | **259.49** | **35.34** |
| `-ngl 99 -ot "\.ffn_.*_exps\.=CPU"` | C: NVMe | 242.16 | 23.18 |
| `-ngl 99 -ot "\.ffn_.*_exps\.=CPU"` | D: SD card | 36.66 | 10.68 |
| `-ngl 10` (naive) | C: NVMe | 88.21 | 12.69 |

- **NVMe, not SD card:** the same `-ot exps=CPU` arm reads **36.66 pp512 / 10.68 tg128** off
  the SD card against **242.16 / 23.18** off C: NVMe (5-6x slower). Keep the weights on the
  NVMe; an SD-card-class model drive is unusable for 20+ GB MoE packs.
- **Winning arm is `-ncmoe 28`** (hybrid 13/41 MoE layers on GPU): 259.49 pp512 / 35.34 tg128
  beats `-ot exps=CPU` (242.16 / 23.18) and naive `-ngl 10` (88.21 / 12.69).
- **Serve recipe** (llama-server, b13762, smoke `["ok","391"]`):
  `-ngl 99 -ncmoe 28 -fa on -ctk q8_0 -ctv q8_0 -c 16384 -t 16 -b 2048 -ub 512 -np 1 --jinja
  --alias qwen4-35b-a3b`. Load 6.0 s, 5,795 MiB VRAM used / 2,162 MiB free, llama-server
  7.24 GiB private, **0.28 GiB free physical after load** (16 GiB RAM binds before the 8 GB
  card); speed probe median 34.1 tok/s (28.5 / 34.1 / 35.0).
  **Do not pass `--reasoning off` in the launch default:** omp sends `reasoning_effort=low`
  and the Qwen4 template raises on `enable_thinking=false` + `reasoning_effort=low`.
- **Quality on the same pack** (scored on the desktop, same weights): knowledge-deep 26 facts,
  1.0 grounded, 0.913 numeric, repeat identical; 10x3 battery 27/30 (one `extract_count`
  miss, answered "Twelve" where the scorer requires digits). Same-JSON desktop comparisons:
  b13759 Q4_K_M `-ncmoe 40` 36.95 tg128 / 289.23 pp512; IQ2_XXS b12994 126.04 tg128.

### Muse Glimmer 1.5 30B True-8GB: measured, no improvement found (2027-01-02)

The vendor's 8 GB file (`verycoololiver/Muse-Glimmer-1.5-30B-8GB-GGUF` rev `a67d1fb4`,
`muse-glimmer-1.5-30b-true8gb-gptq.gguf`, 8,048,719,488 B, 27.855B params, 2.308 bpw) is a
full-Hessian GPTQ quant, not an imatrix quant. We tried to beat it at the same byte budget
from Unsloth's Q8_0 source (27.58 GiB) with llama.cpp b13876's imatrix quantizer
(`--target-scoring estimated`, six candidates including the vendor's exact per-tensor type
mix, 81,920-token mixed imatrix): **all six regressed on WikiText-2** (baseline 9.894 ->
best candidate 10.203; the same candidate improved the multi-domain holdout 4.187 -> 3.787,
but the gate requires no regression on both sets). The `--target-scoring measured` lever
(`llama-imatrix --dkl-probe`) cannot run here: it probes nothing on a Q8_0 source and forces
non-mmap full residency of the 51.9 GiB BF16/F16 model, which exceeds this box's commit
headroom and 63.46 GiB RAM. **Recommendation: keep the vendor True-8GB GPTQ file as-is on the
8 GB laptop** (30/30 battery on the laptop; desktop b13876 29/30, WikiText-2 PPL 9.894, KLD
0.382/0.145/top-1 76.86 %, holdout 4.187; 32K q8_0 fit 9,307/2,637 MiB on the 12 GB card,
7,571/386 MiB on the 8 GB card). Only a GPTQ/scale-distillation rebuild on a 96+ GB host or
the official BF16 source is likely to improve it. Evidence:
`docs/evidence/muse-glimmer-true8gb-quantization-improvement.md`,
`results/muse-glimmer-true8gb-quantization-improvement-2027-01-01.json`.

### Try in this order (updated 2026-12-29 from the 12-28/29 research)

1. **Qwen4-35B-A3B UD-IQ2_XXS / IQ3, MoE experts on CPU** (or Strata 0.1.75.1 + Control
   0.1.75.2). Best third-party 8 GB numbers (the first-party 4060 Laptop row is above): RTX 5060 Laptop 8 GB + 14 GiB RAM, b12973, 32K
   q8_0 KV: `-ngl 99 -ot "\.ffn_.*_exps\.=CPU"` **37.23 tok/s**; hybrid 13/41 MoE layers on
   GPU **43.84 tok/s**; naive `-ngl 10` only 13.01. RTX 4070 Laptop 8 GB + 31.2 GiB RAM,
   UD-IQ4_XS, Strata 0.1.75.1+Control 0.1.75.2: **64.0 tok/s @ 8-20K, 66.2 @ 20-40K**.
   **RAM cliff:** 8 GB + 32 GB RAM ≈ 120 tok/s vs 8 GB + 16 GB ≈ 20 tok/s (Bruno Vega).
   Uncensored 4-bit variant on 8 GB + 32 GB RAM: ~51 tok/s Strata vs 30 llama.cpp, 4-bit
   24.7 GB = ~3 GB card + RAM, 11.5 GB lookup table on SSD; refusals 2/208 vs base 206/208
   (YouTube uploaders, self-reported).
2. **NemoChonk-Nano-95B-A7B GSQ-RCO IQ3_S on Strata 0.2.44** — vendor row on **RTX 4060
   8 GB**: **44.4 tok/s decode, 1,102.8 tok/s prefill**, +60 % prefill / +15 % decode vs
   0.2.42, 14/14 exact. Needs 32 GB RAM; DMTP-5 default drafting is gated on >= 11.5 GiB
   VRAM, so drafting is likely off on an 8 GB card.
3. **Cascade-3 30B-A3B IQ4_NL (~18.9 GB) on RTX 4060 8 GB**: 37-41 tok/s (Qwen4 lean with
   DFlash2 48-58). **Muse Glimmer 1.5 30B 8GB-GGUF** on RTX 3070 8 GB + 32 GB RAM: ~27 tok/s
   with an inside-layer expert split (default spec path crashes; Linux recommended).
   **Mistral 5 Nano 95B-A7B 2-bit (28.9 GB)**: Strata 0.2.41 reported ~3.3x faster on 8 GB
   VRAM (T4 15 GB + 12.7 GB RAM numbers, not an 8 GB row).

- **8 GB traps from the latest scans:** Strata **0.1.94** `#12118` on Windows with
  Qwen3.8-Flash-Next — auto KV-spill pins 3.09 GiB host RAM, arena 3.72 GiB short, prefill
  **841 -> 55-68**, decode **43.6 -> 2.9-12 tok/s**; control is
  `STRATA_KV_AUTO_RESIDENT=0`. `#12052` `CpuMoeMissPool` latches `pcie_frac 1.00` on 2x
  RTX 3060 Ti 8 GB (52-54 vs 25-29 tok/s). `#12095`: CUDA/HIP multi-column IQ4_XS is no
  longer bitwise equal to single-column (since 0.2.37, ~39 % outputs differ, near-tie flips
  with drafting) — don't compare cross-quant bitwise. llama.cpp `#36110` CPU-MoE F32 ADD
  fusion (+1-3 % tg128 on Qwen3.6-35B-A3B) is merged but not in a tag as of b13762; `#35518`
  (first tag b13698) skipped startup mmap prefetch for host-resident MoE experts and gave
  +60 % pp512 on the 12 GB box — use a recent build (`b13759` is the newest tag with assets).

- **Default interactive model:** 4-bit 7-9B dense fully on GPU (~5-6 GiB), q8_0 KV, context
  8-16K. This is the safe default; anything bigger is a measured decision.
- **Qwen4-35B-A3B (MoE) on 8 GB: put experts on CPU, not naive layer offload.** Third-party
  RTX 5060 Laptop 8 GB + 14 GiB RAM (UD-IQ2_XXS, b12973, 32K Q8_0 KV): naive `-ngl 10`
  **13.01 tok/s** at 4.39 GB; `-ngl 99 -ot "\.ffn_.*_exps\.=CPU"` **37.23 tok/s** at 3.73 GB
  (less VRAM); hybrid 13/41 MoE layers on GPU **43.84 tok/s** at 6.38 GB; 128K context with
  `-ot exps=CPU` **36.02 tok/s** at 5.07 GB. MoE offload to CPU *is* the recipe on 8 GB; only
  the all-dense offload is the thermal problem.
- **8 GB 4070 Laptop / 31.2 GiB RAM, UD-IQ4_XS, Strata 0.1.75.1 + Control 0.1.75.2**, MTP
  `spec 3`, `--max-context 262144 --kv int8 --kv-resident 32768 --expert-cache auto
  --prefill 4096`: **64.0 tok/s @ 8-20K, 66.2 @ 20-40K**. **Avoid Control 0.1.77 on 8 GB:**
  same rig/engine with Control 0.1.77 halved decode to **27.0 / 24.8 tok/s** (arena double
  count of `--ram-keep-gib`); pin Control or revert it (issue `#8820`).
- **Strata on 8 GB:** `STRATA_RAM_KEEP_GIB=0`, `STRATA_RESIDENT_HEADROOM_GIB=2`,
  `--vram-reserve-mib 640` (not 1024 - it eats the cache on 8 GB) -> 32K **2,137 prefill /
  53.6 decode**, 200K **1,848 / 50.3**; DFlash2 + `--kv-resident 8192/16384 --prefill 4096`
  gave **47.9 -> 68.4/75.3 tok/s** with 128K int8 KV fitting (`#9431`); stock 8 GB tune turns
  drafting off and uses `--kv-resident 4096`.
- **Prompt cost matters more on battery/thermal:** minimal tool surface + q8_0 KV + short
  prompts; CPU-MoE decode pegs every core. Long prefill heats and throttles; batch runs
  unattended only.
- **If 50-series (sm_120):** recent llama.cpp build, verify the backend column; one
  third-party 8 GB sm_120 report ran 127K recall across Basalt/Strata/Atomic/llama.cpp.
- **Record the laptop's own numbers** (GPU model, VRAM, RAM, CPU threads) before treating any
  figure here as a laptop result - DARKTEXAS 12 GB / 64 GB numbers do not transfer. Done for
  the RTX 4060 Laptop 8 GB above (`results/laptop-8gb-2026-12-28.json`).
