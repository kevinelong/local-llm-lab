# Evidence: the-moe-cache-hit-line-is-parsed-from-a-clean-exit

Date: 2026-12-28. Row: `docs/rows/the-moe-cache-hit-line-is-parsed-from-a-clean-exit.json`.
Host: RTX 5070 12 GB / Core Ultra 9 285 / 63.46 GiB RAM / Windows 10.0.26300. This row is a
pure stdlib parser: **no engine was started, no model was loaded, no inference, download or
install ran**.

## What was built

`tools/moe-cache-hit.py` parses the llama.cpp MoE cache clean-exit lines (the pair recorded in
`docs/evidence/expert-cache-hit-and-ttft.md`) into one JSON object.

| field | source / definition |
|---|---|
| `hits` | `ubatch <= 8: hits = N` (int) |
| `misses` | `ubatch <= 8: misses = N` (int; the experts uploaded from the host) |
| `cpu_misses` | the `N on the CPU` count inside the misses parentheses |
| `hit_rate_pct` | `hit rate = N%` as printed by the engine |
| `hit_rate_check_pct` | `100 * hits / (hits + misses)` recomputed from the counters |
| `uploaded_mib` | `uploaded = N MiB` |
| `large_batch_experts` | `large batches: N experts copied from the cache` |
| `large_batch_mib` | the MiB figure on the large-batches line |
| `ubatch_line`, `large_batch_line`, `source` | line numbers and file path for traceability |

Modes:

- `--selftest` writes a synthetic clean-exit log (timestamped `0.28.522.606 I llama_moe_cache: …`
  lines, matching the real file), parses it through the file path and a timestamp-free copy,
  checks every field against expected values, checks that `hit_rate_pct` is within 0.1 of
  `hits / (hits + misses)`, checks the refusal for a log with no `llama_moe_cache` line, and
  checks the refusal for a log that has the ubatch line but no `large batches` line. Prints
  `selftest: OK` on stderr and one JSON object (carrying `hits`, `misses`, `hit_rate_pct`,
  `uploaded_mib`, `large_batch_experts`, `large_batch_mib`) on stdout, exit 0.
- `--parse <log>` reads a llama-cli / llama-server log and prints one JSON object on stdout.
  The regex accepts the real prefixed form (`llama_moe_cache: large batches: …`) and the
  unprefixed `large batches: …` form used in the row's quoted excerpt and the gate's synthetic
  log; the last counter pair in the file wins.
- **Named refusal**: a log with no `llama_moe_cache` ubatch line (a force-stopped server prints
  none) prints
  `moe-cache-hit: REFUSED - <log>: missing line "llama_moe_cache: ubatch <= 8: hits = N, misses = N (N on the CPU), hit rate = N%, uploaded = N MiB" - no clean context free was logged (a force-stopped server prints no llama_moe_cache line)`
  on stderr and exits 2. A log with the ubatch line but no large-batch line is likewise refused
  by name (`llama_moe_cache: large batches:`), exit 2.

## The measured line being parsed

Quoted from `docs/evidence/expert-cache-hit-and-ttft.md` and present verbatim in the real log
`C:/Users/kevin/ai_bench/cache-ladder-20261115/logs/hits-4096.log` lines 410-411
(llama.cpp b12383 `c56be864f`, Qwen3.6-35B-A3B Q4_K_M, `--cpu-moe --moe-cache-mib 4096`,
19,717-token prompt, n=128, clean exit):

```
0.28.522.606 I llama_moe_cache: ubatch <= 8: hits = 31053, misses = 10868 (0 on the CPU), hit rate = 74.08%, uploaded = 18339.75 MiB
0.28.522.610 I llama_moe_cache: large batches: 56277 experts copied from the cache, 31655.81 MiB
```

The row's acceptance quotes the two lines without the log prefix as:

```
llama_moe_cache: ubatch <= 8: hits = 31053, misses = 10868 (0 on the CPU), hit rate = 74.08%, uploaded = 18339.75 MiB
large batches: 56277 experts copied from the cache, 31655.81 MiB
```

Both forms parse to the same object.

## Outputs observed

`python tools/moe-cache-hit.py --selftest` (exit 0; `source` here is a temp file path):

```
selftest: OK
{"cpu_misses": 0, "hit_rate_check_pct": 74.075, "hit_rate_pct": 74.08, "hits": 31053, "large_batch_experts": 56277, "large_batch_line": 4, "large_batch_mib": 31655.81, "misses": 10868, "source": "<temp log>", "ubatch_line": 3, "uploaded_mib": 18339.75}
```

`python tools/moe-cache-hit.py --parse C:/Users/kevin/ai_bench/cache-ladder-20261115/logs/hits-4096.log`
(exit 0, the recorded clean-exit log, read-only):

```
{"cpu_misses": 0, "hit_rate_check_pct": 74.075, "hit_rate_pct": 74.08, "hits": 31053, "large_batch_experts": 56277, "large_batch_line": 411, "large_batch_mib": 31655.81, "misses": 10868, "source": "C:/Users/kevin/ai_bench/cache-ladder-20261115/logs/hits-4096.log", "ubatch_line": 410, "uploaded_mib": 18339.75}
```

`hits` 31053, `misses` 10868, `hit_rate_pct` 74.08, `uploaded_mib` 18339.75,
`large_batch_experts` 56277, `large_batch_mib` 31655.81; `100 * 31053 / (31053 + 10868)` =
74.075 %, 0.005 points from the engine's printed 74.08 % (within the 0.1 tolerance).

A log with no `llama_moe_cache` line (`llama_model_load: 40 layers, q4_K` plus a
`slot print_timing:` line) exits 2 and names the missing line:

```
moe-cache-hit: REFUSED - <log>: missing line "llama_moe_cache: ubatch <= 8: hits = N, misses = N (N on the CPU), hit rate = N%, uploaded = N MiB" - no clean context free was logged (a force-stopped server prints no llama_moe_cache line)
```

## Why no live run

The row's note makes a live clean-exit `llama-cli` run recording
`results/moe-cache-hit-2026-12-28.json` optional and gated. Not done: the tool is a pure text
parser and was verified against the recorded clean-exit log already on disk
(`hits-4096.log` lines 410-411, the exact lines the evidence doc quotes), plus a synthetic
log in `--selftest`, so no engine start or inference was needed to prove the contract.

## Check run after the last edit

```
$ python tools/moe-cache-hit.py --selftest
selftest: OK
{"cpu_misses": 0, "hit_rate_check_pct": 74.075, "hit_rate_pct": 74.08, "hits": 31053, "large_batch_experts": 56277, "large_batch_line": 4, "large_batch_mib": 31655.81, "misses": 10868, "source": "<temp log>", "ubatch_line": 3, "uploaded_mib": 18339.75}
selftest_exit=0

$ python tools/gate-moe-cache-hit.py
gate: OK - moe-cache-hit parses hits, misses, hit_rate_pct and refuses a log with no cache line
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 320 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-moe-cache-hit-line-is-parsed-from-a-clean-exit
check-docs: 35 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```
