# Evidence: the-ttft-probe-measures-first-response-latency-and-inter-delta-p50

Date: 2026-12-28. Row: `docs/rows/the-ttft-probe-measures-first-response-latency-and-inter-delta-p50.json`.
Measured on the RTX 5070 12 GB / Core Ultra 9 285 / 63.46 GiB RAM / Windows 10.0.26300 box.

## What was built

`tools/ttft-latency-probe.py` is a client-side probe that derives three fields from SSE chunk
arrival times:

| field | definition |
|---|---|
| `ttft_ms` | first `delta` event's `t_ms` minus the `request` event's `t_ms` |
| `itl_p50_ms` | median of consecutive `delta` `t_ms` gaps (even count: mean of the two middle values, the same definition as the gate's `_median`) |
| `tokens` | number of `delta` lines in the capture |

Modes:

- `--selftest` runs a synthetic capture (request 0 ms, five deltas at 120, 130, 140, 150, 160 ms,
  done at 170 ms) through the parser, replays it through a temp file to prove the file path agrees,
  checks an even-count median case (gaps 10 and 30 -> 20) and the error paths (no request, no delta,
  unknown event), and prints the summary JSON. Exit 0, output:
  `{"duration_ms": 160.0, "itl_max_ms": 10.0, "itl_mean_ms": 10.0, "itl_min_ms": 10.0, "itl_n": 4, "itl_p50_ms": 10.0, "tokens": 5, "ttft_ms": 120.0}`.
- `--replay <capture>` reads a JSONL capture whose lines are
  `{"t_ms": int, "event": "request"|"delta"|"done"}` with optional `"text"` on a delta, and prints
  one JSON object carrying `ttft_ms`, `itl_p50_ms` and `tokens` (plus `itl_mean_ms`, `itl_min_ms`,
  `itl_max_ms`, `itl_n`, `duration_ms`).
- `--live` streams one OpenAI-compatible chat request over HTTP with `"stream": true`, timestamps
  each SSE `data:` chunk at `http.client` line arrival (`time.perf_counter()` relative to the send,
  rounded to whole ms), writes the capture and a result JSON, and prints the same summary;
  `--replay-check` re-reads the written capture and asserts the three fields match. Stdlib only
  (`http.client`, `json`, `urllib.parse`), no third-party imports.

Why a client-side probe: `docs/evidence/expert-cache-hit-and-ttft.md` established that llama.cpp
b13418/b13515 response `timings` expose only means (`prompt_ms`, `predicted_per_token_ms`) and the
Prometheus `--metrics` endpoint has no `ttft`/histogram/quantile strings, so `ttft_ms` and
`itl_p50_ms` are not available server-side from our staged build; they exist only if the client
timestamps chunk arrival.

## Gate result

`python tools/gate-ttft-probe.py` -> `gate: OK - ttft-latency-probe selftest and replay report
ttft_ms, itl_p50_ms and tokens` (exit 0). The gate's own synthetic capture (request 0 ms, five
deltas at 120..160 ms step 10, done at 170 ms) replays to `ttft_ms` 120.0, `itl_p50_ms` 10.0,
`tokens` 5, all exact against the gate's 1 ms tolerance.
`python tools/check-docs.py --root .` -> `check-docs: ok` (exit 0).

## Live measurement

One inference workload at a time (Ollama on 11434 held no loaded model; `ollama ps` empty), one
server session, no download.

| field | value |
|---|---|
| build | llama.cpp `b13515` (`1.2.0-dev`, build 13515, commit `3e3b48794`), `C:/Users/kevin/ai_bench/staged-llamacpp-b13515/bin/llama-server.exe` |
| pack | `D:/models/inkling-2-mini/Inkling-2-Mini-UD-IQ2_XXS.gguf`, 8,486,237,632 B, arch `inkling2_loop` (24 blocks, 128 experts, loop 6..18 x3) |
| flags | `--host 127.0.0.1 --port 18090 -c 8192 -ub 512 -fa on -ngl 99 -np 1 --jinja -lv 4` (same flags as the 2026-12-19 readback probe) |
| server ready | 7.15 s |
| request | `POST /v1/chat/completions`, `stream: true`, `temperature 0`, `seed 0`, `max_tokens 64`, `chat_template_kwargs: {"enable_thinking": false}`, prompt "List the integers from 1 to 50 separated by single spaces. Output only the numbers." |
| runs | 3 sequential requests to the same server, each with its own capture (`--live ... --no-thinking --capture-out ... --out ... --replay-check`) |

| run | ttft_ms | itl_p50_ms | tokens | itl mean / min / max (ms) | duration_ms | finish_reason |
|---:|---:|---:|---:|---|---:|---|
| 1 (cold prompt cache) | **520** | **9** | **62** | 8.92 / 8 / 11 | 1064 | length |
| 2 (warm prefix) | **80** | **9** | **62** | 8.89 / 8 / 10 | 622 | length |
| 3 (warm prefix) | **91** | **9** | **62** | 8.92 / 8 / 10 | 635 | length |

Cross-check against the server's own `slot print_timing` lines in the same session (`server.log`):

- run 1: `prompt eval time = 476.53 ms / 34 tokens (14.02 ms per token)`, `eval time = 581.29 ms
  / 64 tokens (9.23 ms per token)` -> client `ttft_ms` 520 ms sits 43.5 ms above the server prompt
  eval time (HTTP/tokenisation/template overhead), and client `itl_p50_ms` 9 ms sits against the
  server's 9.23 ms mean per token.
- run 2: `prompt eval time = 35.33 ms / 4 tokens`, `eval time = 576.34 ms / 64 tokens (9.15 ms per
  token)`, with `restored context checkpoint (pos_min = 29, pos_max = 29, ...)` (the prompt cache
  held the 30-token prefix) -> client `ttft_ms` 80 ms.
- run 3: `prompt eval time = 36.61 ms / 4 tokens`, `eval time = 578.91 ms / 64 tokens (9.19 ms per
  token)` -> client `ttft_ms` 91 ms.

The client `ttft_ms` therefore measures what the user experiences (request sent -> first streamed
delta), including the transport and template work the server's `prompt_ms` excludes; the warm runs
show the prompt-cache effect on TTFT (520 -> 80/91 ms) while `itl_p50_ms` stays 9 ms.

Raw artifacts (outside the repo, under `C:/Users/kevin/ai_bench/ttft-probe-20261228/`):
`capture-q1.jsonl`, `capture-q2.jsonl`, `capture-q3.jsonl`; `result-q1.json`, `result-q2.json`,
`result-q3.json`; `summary.json`; `gates-before.json`, `gates-after-load.json`, `gates-after.json`;
`server.log`; runner `run_live.py`.

Replaying the saved captures reproduces the results exactly:
`python tools/ttft-latency-probe.py --replay C:/Users/kevin/ai_bench/ttft-probe-20261228/capture-q2.jsonl`
-> `ttft_ms` 80.0, `itl_p50_ms` 9.0, `tokens` 62.

## Gates and cleanup

- Before start: physical free **34.23 GiB** / commit free **23.11 GiB** (floors 9 / 8 GiB), GPU
  1,996 of 12,227 MiB used, port 18090 free.
- After load: physical free **25.85 GiB** / commit free **13.32 GiB**, GPU 10,690 MiB used.
- After the three requests: physical free **25.41 GiB** / commit free **12.77 GiB**, GPU 10,794
  MiB used (server still resident).
- Server tree killed (`taskkill /F /T`), port 18090 closed verified (`port_closed_after: true`);
  the staged server left no listener. No gate was changed, no download ran, no other app closed.

## Limitations

- `tokens` is the number of streamed delta chunks (lines with non-empty `content` or
  `reasoning_content` in live mode), as the capture contract defines. With speculative decoding or
  server-side chunk coalescing one chunk can carry more than one token; this session ran no drafter
  (`-np 1`, no `--spec-type`), and the server's own `predicted_n` / `eval time = 64 tokens` against
  62 streamed deltas is the known off-by-two between generated tokens and content-bearing deltas.
- `t_ms` in a live capture is rounded to whole milliseconds; `--replay` accepts int or float.
- `itl_p50_ms` is a per-request median over 61 inter-delta gaps; a single request's p50 is
  reproducible here (9 ms in all three runs) but the tool does not aggregate across requests.
