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

## Recommendations - laptop

No laptop hardware profile is recorded in the lab. The transferable rules, conditional on
class:

- **8 GB VRAM class:** 4-bit 7-9B dense fully on GPU (~5-6 GiB), q8_0 KV, context 8-16K.
  MoE expert offload to CPU is not practical on laptop thermals; 30B MoE offload is slow.
- **12 GB VRAM class:** same as DARKTEXAS for models, but expect fewer cores and thermal
  throttling; batch/CPU-offload runs should be unattended, not interactive.
- **Prompt cost matters more on battery/thermal:** minimal tool surface + q8_0 KV + short
  prompts avoid long prefill that heats and throttles; CPU-MoE decode pegs every core.
- **If 50-series (sm_120):** use a recent llama.cpp build; verify the backend column.
- **No laptop measurement exists:** record hardware (GPU/VRAM, RAM, CPU threads) before
  reusing any number here - the 12 GB / 64 GB results are DARKTEXAS's.
