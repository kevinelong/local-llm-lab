# Evidence: expert-cache-hit-and-ttft-readback

Date: 2026-12-28. Row: `docs/rows/expert-cache-hit-and-ttft-readback.json`.

Read-only row: no engine was started, no model loaded, no inference or download ran. The
numbers below come from existing logs and result files under `C:/Users/kevin/ai_bench` and
`results/`, plus `llama-server.exe --help` and a string scan of the staged
`llama-server-impl.dll` to establish what the build exposes (no model load).

## The claim being checked (photos-posts/052.md and 053.md)

`photos-posts/053.md` (capture 2026-10-19, Strata engine 0.1.44.1 on one 16 GB RTX 5080,
sm_120) reports three serving quantities worth checking against our own runs:

| quantity | 053 value |
|---|---|
| Time to first token (TTFT) | 1.27 / 8.52 / 33.45 s at 4K / 32K / 128K prompt |
| Inter-token latency p50 | 7.5 ms |
| Expert cache hit rate | 0.891 / 0.837 / 0.841 |

`photos-posts/052.md` (RTX 3060 12 GB dashboard) shows decode 45.4 t/s, prefill 933 t/s,
context fill 24 %, 3,307 experts cached, and a per-request "VRAM HIT RATE" column of
63.0-73.6 %. The row asks whether our own local-serving runs record TTFT, inter-token latency
p50 and expert cache hit, and to name explicitly which of the three the build does not expose.

## What our staged builds expose (checked, not guessed)

### llama.cpp b13418 and b13515 (`ai_bench/staged-llamacpp-b13418/bin`, `.../staged-llamacpp-b13515/bin`)

- **Per-request response `timings` block** (OpenAI-compatible response): `cache_n`, `prompt_n`,
  `prompt_ms`, `prompt_per_token_ms`, `prompt_per_second`, `predicted_n`, `predicted_ms`,
  `predicted_per_token_ms`, `predicted_per_second`. There is no `ttft` key and no per-token
  latency distribution: `predicted_per_token_ms` is the mean `predicted_ms / predicted_n`.
- **Server log `slot print_timing` lines** for the same request: `prompt eval time = 560.18 ms
  / 199 tokens (2.81 ms per token, 355.24 tokens per second)`, `eval time = 850.90 ms / 86
  tokens (10.01 ms per token, 99.89 tokens per second)`, `total time = 1411.08 ms / 285 tokens`;
  and during a long stream `n_gen = 301, tg = 99.80 t/s, tg_3s = 100.14 t/s`. Means and
  windowed rates, not percentiles.
- **`--metrics` flag exists** in both builds: `llama-server.exe --help` prints
  `--metrics  enable prometheus compatible metrics endpoint (default: disabled)` (b13418 line
  661 of the help text, b13515 line 671). A string scan of `llama-server-impl.dll` in both
  builds finds the metric names `prompt_tokens_total`, `prompt_seconds_total`,
  `prompt_tokens_cached_total`, `tokens_predicted_total`, `tokens_predicted_seconds_total`,
  `n_busy_slots_per_decode`, `prompt_tokens_seconds`, `predicted_tokens_seconds`,
  `prompt_cache_disk_*` totals and `spec_decode_num_drafts_total` /
  `spec_decode_num_draft_tokens_total` / `spec_decode_num_accepted_tokens_total`. The same scan
  finds **0 occurrences** of `ttft`, `time to first`, `histogram`, `quantile`, `percentile`,
  `moe...cache` or `hit rate`. So the Prometheus endpoint exposes counters and gauges only:
  no TTFT field, no latency percentiles, no expert-cache hit rate. None of our recorded runs
  passed `--metrics` (grep over `cache-ladder-20261115`, `cache-share-20261115`,
  `agent-harness-readbacks-20261219`, `muse-glimmer-20261219` and
  `queue-20261016-shortlist` returned 0 occurrences).
- **Expert cache hit** is printed only when the MoE cache is on and the context is freed:
  at load `CUDA0 MoE cache size = 4095.56 MiB for 17280.00 MiB of host experts, 0% of the
  misses on the CPU` and `40 layers, q4_K: 2426 slots (23.7%, 7.6 tokens worth)`, and at clean
  exit `llama_moe_cache: ubatch <= 8: hits = 31053, misses = 10868 (0 on the CPU), hit rate =
  74.08%, uploaded = 18339.75 MiB` followed by `large batches: 56277 experts copied from the
  cache, 31655.81 MiB`. `cache-ladder-20261115/hits.sh` records the mechanism: the line is
  emitted when the context is freed, so the ladder's request servers (force-stopped) never
  print it, and a companion `llama-cli` start per rung (clean exit, same flags, same prompt)
  is what captures it.
- **`llama-bench`** (the b13418 row, `results/b13418/repack-pair.json`) records only
  `pp512_mean`/`pp512_std` and `tg128_mean`/`tg128_std` per arm (b13418 default
  460.53 +/- 58.58 pp512 and 48.79 +/- 0.43 tg128; `--repack 0` 454.34 +/- 65.86 and
  48.38 +/- 0.19) - no TTFT, no p50, no cache hit.
- **DFlash run records** (`results/b13385/attn-input/run.jsonl`) carry only `gen_ts`,
  `prompt_ts`, `predicted_n`, `draft_n`, `draft_accepted`, `hash`, `wall_s` - no TTFT, p50 or
  cache-hit fields.

### Strata 0.1.47 engine logs (`C:/Users/kevin/ai_bench/staged-strata-0.1.47/logs`)

The `strata serve:` request lines carry timing and the per-request expert cache hit together
(`staged-strata-0.1.47/logs/chunk-4096.log`, engine 0.1.47, q2_0 pack, started 2026-10-26
14:59:59, `--prefill 4096`):

```
strata serve: prompt 19769 tokens = 0 reused + 19769 read in 25948 ms (761.9 tok/s), 36 generated in 2790 ms (12.9 tok/s), drafts accepted 20 of 33, 2 checkpoints
strata serve: decode expert cache hit rate: 57.6% (11041 hits / 19161 lookups); 841 more read by the GPU over PCIe or from another GPU (4.2% of all 20002 routed)
```

- **TTFT** is the prompt read time `read in 25948 ms` (25.95 s for 19,769 tokens at 761.9
  tok/s). Earlier in the same log a short prompt read 68 tokens in 4789 ms (14.2 tok/s) and
  after the cache was warm a prompt with 19,764 reused tokens read 55 tokens in 2121 ms.
- **Decode** is a mean rate only (`36 generated in 2790 ms (12.9 tok/s)`) - no per-token
  distribution or percentile.
- The CLI-style log in `strata-20261007-v8/oms-events/strata-server.log` line 16 prints
  `[strata] done: 99 tokens in 16 s (82.4 tok/s) (stop, cancel=False), expert cache 54.9% hit
  (+18.0% of the routed experts over PCIe)` and prompt-read progress lines (`[strata] reading
  the prompt: 9,851 tokens, 10 s so far`), again with no p50.

## Numbers recorded from our own local-serving runs

| metric | value | source file (existing, under ai_bench or results/) | build / arm |
|---|---|---|---|
| TTFT-shaped (prompt eval) | prompt eval time **560.18 ms** / 199 tokens (355.24 tok/s); response `timings.prompt_ms` **679.06** (293.05 tok/s), `prompt_n` 199; later warm requests 268.88 ms / 210 tokens (781.01 tok/s) and 849.61 ms / 1171 tokens (1378.28 tok/s) | `C:/Users/kevin/ai_bench/agent-harness-readbacks-20261219/probe-server.log` line 265; `.../agent-harness-readbacks-20261219/llama-server.jsonl` lines 265-267, 296-298; `.../agent-harness-readbacks-20261219/probe.json` | llama.cpp **b13515** (3e3b48794), Inkling-2-Mini UD-IQ2_XXS on RTX 5070 12 GB |
| TTFT-shaped (prompt read) | prompt 19,769 tokens read in **25948 ms** (761.9 tok/s) | `C:/Users/kevin/ai_bench/staged-strata-0.1.47/logs/chunk-4096.log` line 83 | Strata **0.1.47** engine, q2_0 pack, `--prefill 4096` |
| TTFT-shaped (older tracked row) | `prompt_ms` **267.456** (21 tokens), 593.556 (276), 150.707 (26), 237.191 (21), 592.779 (276); `predicted_per_token_ms` 37.457, 20.445, 19.712, 40.885, 17.215 | `results/2026-09-20/summary.json` (`timings` blocks) | 2026-09-20 local llama-server runs (build not recorded in that file) |
| inter-token latency p50 | **not exposed** and **not recorded** in any existing log/result; nearest recorded number is the mean per-token time **9.954 ms** (`predicted_per_token_ms`, 86 tokens over 846.084 ms = 100.46 tok/s), 9.86-10.02 ms/token in the slot logs, and 12.9 tok/s (= about 77.5 ms/token mean) for Strata | `.../agent-harness-readbacks-20261219/probe.json`; `llama-server.jsonl` lines 266, 297, 328; `staged-strata-0.1.47/logs/chunk-4096.log` line 83 | b13515 / Strata 0.1.47 |
| expert cache hit | **74.08 %** (31,053 hits / 10,868 misses, 0 on CPU, 18,339.75 MiB uploaded) at 4096 MiB; **80.32 %** at 5,376 MiB (33,669 / 8,252); **82.63 %** at 6,144 MiB (34,638 / 7,283); 0 MiB has no cache line | `C:/Users/kevin/ai_bench/cache-ladder-20261115/logs/hits-4096.log` lines 188-189, 410-411; `hits-5376.log` line 411; `hits-6144.log` line 410 | llama.cpp **b12383** (c56be864f), Qwen3.6-35B-A3B Q4_K_M, `--cpu-moe --moe-cache-mib N`, 19,717-token prompt, n=128 |
| expert cache hit (structured) | `hit_rate` **74.08** (`hits` 31053, `misses` 10868, `cache_mib_granted` 4095.56); 74.25 with share 0.5 (4,178 of 10,793 misses on CPU); 0.95 arms null (those starts died at warmup) | `C:/Users/kevin/ai_bench/cache-share-20261115/hitsummary-S0c.json`, `hitsummary-S05c.json`; `logs/hits-S0c.log` lines 188-189, 410-411; `logs/hits-S05c.log` line 410; `RESULTS.md` section 5 | llama.cpp b12383 (c56be864f), same pack and prompt |
| expert cache hit (Strata) | **57.6 %** (11,041 hits / 19,161 lookups; 841 more over PCIe = 4.2 % of 20,002 routed); same log earlier requests 37.6 %, 20.2 %, 46.4 %; CLI display **54.9 % hit** | `staged-strata-0.1.47/logs/chunk-4096.log` lines 69, 75, 84, 90; `strata-20261007-v8/oms-events/strata-server.log` line 16 | Strata 0.1.47 engine, q2_0 pack; CLI log from engine 0.1.39 run |

Notes on the numbers:

- The b13515 probe's slot log (`probe-server.log` line 265, task 0, 199 tokens) and its response
  `timings.prompt_ms` (`probe.json`, `prompt_n` 199) give 560.18 ms and 679.06 ms for the same
  task - a 118.88 ms difference between the two measurement points; both are prompt timings,
  neither is an end-to-end client TTFT.
- The prompt cache (`cache_n` in `timings`, `prompt_tokens_cached_total` in `--metrics`, Strata
  `reused`) is **not** the expert cache: `probe.json` has `cache_n` 0, and Strata's `reused`
  (19,764 in the warm request on line 89) measures prompt-prefix reuse while the decode expert
  cache hit rate is a separate line (46.4 % on line 90).
- `queue-20261016-shortlist/result-ttft-mlock-ab.json` shows why wall time and prompt time are
  different numbers: `first_request_total_s` 1.09 / 1.12 s against `prompt_ms` 719.3 / 724.3 ms
  for 187 tokens (b11810 / b11823).

## Absent metrics, and where that was checked

- **Inter-token latency p50: not exposed by llama.cpp b13418/b13515 or Strata 0.1.47, and not
  recorded in any existing log or result.** Checked: the response `timings` keys
  (`probe.json`); `slot print_timing` lines (`llama-server.jsonl`); the `--metrics` help line
  and the `llama-server-impl.dll` metric catalogue (no `histogram`, `quantile`, `percentile`
  or `ttft` strings in either build); `llama-bench` JSON keys (`results/b13418/repack-pair.json`);
  the Strata `strata serve:` line (`staged-strata-0.1.47/logs/chunk-4096.log`). Every one reports
  means or totals only.
- **TTFT is only a prompt-eval time**, not a wall-clock request-to-first-token time: the
  server reports `timings.prompt_ms` / `slot print_timing` prompt eval time and Strata reports
  `read in M ms`; queue and HTTP latency are not part of any recorded field.
- **Expert cache hit rate is absent from the `--metrics` endpoint** and is printed by llama.cpp
  only on context free (clean `llama-cli` exit), not by the request servers we force-stop; the
  b13515 Inkling run has no `--moe-cache-mib` (experts on the GPU) and its `llama-server.jsonl`
  has 0 `llama_moe_cache` lines. Strata does expose it per request
  (`decode expert cache hit rate:`), so for Strata it is present.

## Not done, and why

No inference, engine start, download or install was performed; the row is read-only. A p50 was
not retro-computed because no existing log stores per-token timestamps; computing it would
need a new run recording SSE chunk arrival times or per-token server timing.

## Check run after the last edit

```
$ python tools/gate-ttft-cache-hit-readback.py
gate: OK - TTFT / p50 / expert-cache-hit readback recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 314 markdown file(s) under ...
check-docs: 32 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before this file) the gate exited 1 with
`gate: FAIL - docs/evidence/expert-cache-hit-and-ttft.md is missing`; check-docs exited 0.
