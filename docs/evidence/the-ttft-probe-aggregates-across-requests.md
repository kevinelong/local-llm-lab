# Evidence: the-ttft-probe-aggregates-across-requests

Date: 2026-12-28. Row: `docs/rows/the-ttft-probe-aggregates-across-requests.json`.
No model run, no server, no download: every number here comes from `--selftest` and from the
saved 2026-12-28 captures already on disk under `C:/Users/kevin/ai_bench/ttft-probe-20261228/`.

## What changed

`tools/ttft-latency-probe.py` carries a new `--aggregate <file> [<file> ...]` mode. It closes the
Limitations line of
`docs/evidence/the-ttft-probe-measures-first-response-latency-and-inter-delta-p50.md`: per-run
`itl_p50_ms` existed, cross-request aggregation did not.

Each input file is sniffed from its content:

- a **result JSON** object carrying `ttft_ms`, `itl_p50_ms` and `tokens` (as written by `--live --out`);
- a **JSONL capture** in the tool's existing capture format, replayed through the tool's own
  `summarize_events` (so a capture and its result JSON produce the same per-run values).

`--aggregate` prints one JSON object with these fields:

| field | meaning |
|---|---|
| `run_count` | number of files aggregated |
| `runs` | per-run list, each `{ttft_ms, itl_p50_ms, tokens, source}` where `source` is the path as passed |
| `ttft_ms_mean` | arithmetic mean of the per-run `ttft_ms` |
| `ttft_ms_p50` | median of the per-run `ttft_ms` (even count: mean of the two middle values) |
| `ttft_ms_min` | smallest per-run `ttft_ms` |
| `ttft_ms_max` | largest per-run `ttft_ms` |
| `itl_p50_ms_min` | smallest per-run `itl_p50_ms` |
| `itl_p50_ms_max` | largest per-run `itl_p50_ms` |
| `itl_p50_ms_p50` | median of the per-run `itl_p50_ms` |

Error path: a missing or unreadable file exits 2 (`ttft-latency-probe: error: <path>: no such file`)
naming the file; an empty file, non-JSON, a result JSON without numeric `ttft_ms`/`itl_p50_ms`/`tokens`,
or a capture without a request/delta also exits 2 naming the file.

## Checks run after the last edit

| check | result |
|---|---|
| `python tools/ttft-latency-probe.py --selftest` | exit 0; original summary line unchanged (`ttft_ms` 120.0, `itl_p50_ms` 10.0, `tokens` 5) plus new aggregate assertions |
| `python tools/gate-ttft-aggregate.py` | `gate: OK - ttft-latency-probe --aggregate reports ttft/itl aggregates across runs` (exit 0) |
| `python tools/gate-ttft-probe.py` | `gate: OK` (exit 0), the earlier row's gate still passes |
| `python tools/check-docs.py --root .` | `check-docs: ok` (exit 0) |
| `--aggregate` on a missing path (`absent-q9.jsonl`) | exit 2, stderr names `absent-q9.jsonl` |

`--selftest` now also proves the aggregate arithmetic on synthetic inputs before printing its
summary:

- three captures with `ttft_ms` 100/200/300 and 10 ms delta gaps -> `run_count` 3, `ttft_ms_mean`
  200.0, `ttft_ms_p50` 200.0, `ttft_ms_min` 100.0, `ttft_ms_max` 300.0, `itl_p50_ms_p50` 10.0;
- four result JSON files with `ttft_ms` 100/200/300/400 and `itl_p50_ms` 9/10/11/12 -> even-count
  `ttft_ms_p50` 250.0 (mean of 200 and 300), `itl_p50_ms_p50` 10.5 (mean of 10 and 11),
  `itl_p50_ms_min` 9.0, `itl_p50_ms_max` 12.0;
- a missing file raises and the message names the file.

## Aggregate of the saved 2026-12-28 captures

The three live captures from the earlier row (`capture-q1.jsonl` ttft 520 ms, `capture-q2.jsonl`
80 ms, `capture-q3.jsonl` 91 ms; each 62 tokens, `itl_p50_ms` 9 ms) were aggregated with the new
mode:

```
python tools/ttft-latency-probe.py --aggregate \
  C:/Users/kevin/ai_bench/ttft-probe-20261228/capture-q1.jsonl \
  C:/Users/kevin/ai_bench/ttft-probe-20261228/capture-q2.jsonl \
  C:/Users/kevin/ai_bench/ttft-probe-20261228/capture-q3.jsonl
```

| field | value |
|---|---:|
| `run_count` | 3 |
| `ttft_ms_mean` | **230.33333333333334** |
| `ttft_ms_p50` | **91.0** |
| `ttft_ms_min` | 80.0 |
| `ttft_ms_max` | 520.0 |
| `itl_p50_ms_min` | 9.0 |
| `itl_p50_ms_max` | 9.0 |
| `itl_p50_ms_p50` | **9.0** |

Per-run `ttft_ms` was [520.0, 80.0, 91.0], sorted [80.0, 91.0, 520.0]; the median is 91.0, the mean
is 691/3 = 230.333..., and the range is 80.0..520.0. The first run is the cold prompt cache and the
other two are warm-prefix runs, so the mean is pulled by the cold run while the p50 (91.0) sits with
the warm pair.

The same aggregate from the three saved result JSON files (`result-q1.json`..`result-q3.json`)
returned identical values (per-run 520.0/80.0/91.0, `itl_p50_ms` 9.0 each, tokens 62 each), which
confirms the capture replay and result-JSON paths agree.

## Limitations

- `itl_p50_ms_p50` is the median of the per-request medians, not a pooled median over all 183
  inter-delta gaps; the per-run `itl_p50_ms` and its definition live in the earlier evidence file.
- `tokens` is carried per run in `runs`; the aggregate does not sum tokens.
- A capture with a single delta has `itl_p50_ms` `null` and is excluded from the `itl_p50_ms_*`
  aggregates (they are `null` if no run has a gap); the saved captures all have 62 tokens.
- `runs[].source` is the path as passed on the command line.
