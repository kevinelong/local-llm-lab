# Evidence: agent-harness-readbacks-and-cheap-fts5-memory-test

Date: 2026-12-19. Row: `docs/rows/agent-harness-readbacks-and-cheap-fts5-memory-test.json`.
Result JSON: `results/fts5-memory-test-2026-12-19.json`.

**Outcome: four agent/harness readbacks are recorded (TinkerBench, Vals IBM Bob, CommunityKV, Next Olmo,
plus the title-only LongMemEval-v2 FTS5 claim), and one cheap local test ran on the staged
Inkling-2-Mini UD-IQ2_XXS pack via llama.cpp b13515: the same 30/30 battery under a single SQLite FTS5
tool vs the current 11-tool surface scored 30/30 with 30/30 clean_finish on both, while the 11-tool
surface cost +987.2 prompt tokens per task (4.4x) and +24.2 completion tokens per task on average.
One inference workload at a time was kept; nothing was downloaded.**

## Pack correction (row wording)

The row wording named "the staged q2_0 pack". Checked on disk before starting: it is gone. On 2026-12-07
the 2026-12-07 reclamation deleted `C:\Users\kevin\ai_bench\staged-strata-20261005` (the Strata engine
v0.1.39 and `Strata-data\packs`, including `q2_0`) and `C:\Users\kevin\ai_bench\staged-strata-q2-0-20261007`
(the Qwen3.8-Flash-Next GSQ-RCO Q2_0 shards + mmproj) - see `DISK-2026-12-07.md` and
`instruments/deleted-staging-20261207/DELETED.md`. The DELETED note records that `fsutil hardlink list`
showed one link per shard and per pack file, so no other path holds them; provenance is kept in
`instruments/deleted-staging-20261207/qwen38-q2-20261007-staged.json` and `q2_0-staging-plan.json`.
The row says "one run, no download", so the deleted pack was not re-fetched.

The staged pack actually present is the runbook's other staged item, `unsloth` Inkling 2 Mini
UD-IQ2_XXS + mmproj-F16 at `D:/models/inkling-2-mini`:

- `Inkling-2-Mini-UD-IQ2_XXS.gguf` 8,486,237,632 B, sha256
  `2f953a44281cf861b19ccfdb2ce65f7648e1e92bda4af3729893604fd907c544` (matches the 2026-11-22
  record `2f953a44...d907c544`); `inkling2_loop`, 24 blocks, embedding 2304, 128 experts / 8 used,
  loop count 3 over blocks 6-18, 744 tensors, train context 1,048,576 (`llama-server.jsonl`).
- `mmproj-F16.gguf` 639,348,160 B, sha256 `3bff75ffeb2d6e0371ba7bd42e30d26a7d98aea681fa44b03b5a20891cfa2c5f`
  (not loaded; text-only test).

The row JSON wording is corrected to name this pack and record the 2026-12-07 deletion. The result JSON
keeps `q2_0_pack_absent` as a separate object so the substitution is not silent.

## Readbacks (recorded 2026-12-19; source: NEWS-2026-12-19b.md, HN 12-19 in window)

- **TinkerBench** (Thinking Machines Lab, Dec 18 2026; HN 2026-12-19T13:08:54Z, 2 pts; page read):
  20 fine-tuning tasks built with Proximal. The agent picks the base model, prepares the data, builds
  evals and runs the fine-tune; the score is the mean Pareto lift (0-100) of the fine-tuned model vs
  cost. Top scores: **GPT-6.3 Astra 31.4**, Fable 5.2 28.7, **Opus 5.5 26.9**, GPT-6.2 Astra 24.6,
  Gemini 4 Neon 24.2, GPT-6.2 Sol 19.7, Gemini 4 Carbon 18.2, Haiku 5.5 16.5, Kimi K3.1 Pro 12.4,
  Amazon Ergo 1.0 11.4, Sonnet 5 11.2, **DeepSeek V4.1 Flash 11.1**, **Inkling 2 Small 11.0**.
  Best agents fine-tune to improve task performance by **30% at 1% of a frontier model's inference
  cost**. Local applicability: remote fine-tuning service, no local test; supports reporting verified
  outcomes and cost (the same argument as the lab's tokens-per-task line), not raw token counts.

- **Vals IBM Bob** (Vals AI research, 2026-12-19T13:50:50Z, 2 pts; page read): IBM Bob (Bob Shell 2.1.0)
  on a **22-task SWE-bench Multimodal** screen (22 of 480 chosen for predictive power across 25
  leaderboard models). **Bob resolved 5/22 (~30% projected)**, below the lowest of the 25 models;
  Claude Opus 5.5 **18/22 (70.2%)**, GPT-6.3 Astra 10/22 (43.1%), MiniMax-M3 6/22 (33.3%);
  **sampling error ~6 points**; Bob missed three tasks that at least 22 of 25 models resolve. The
  harness/agent wrapper matters as much as the model. Local applicability: supports re-reading our
  30/30 single-run scores with the same caution - a 22-task screen has ~6 points sampling error, and
  our 30/30 is 10 tasks x 3 runs (and as the 2026-11-22 pass noted, one point on a formatting
  constraint separates the top).

- **CommunityKV** (Amazon Science, 2026-12-19T12:46:26Z, 1 pt; NeurIPS): training-free sparse attention
  that groups tokens via the Leiden algorithm on a token graph. On LongBench v2 with Qwen3-8B at a
  4,096-token budget: **31.1% vs 31.4% full attention** (Quest 24.7%, GraphKV 3.4%); **1.55-1.71x faster**
  generating 32,768 tokens from 131,072-token contexts; throughput up to **71% higher** vs dense;
  graph memory overhead cut from as much as **82% of the KV cache to ~15%**. Method, not implemented
  in any local engine; **readback only**, no local test.

- **Next Olmo** (Google Cloud blog, 2026-12-19T14:09:28Z, 2 pts): **72.6B total / 4.1B active hybrid
  MoE**; LatentMoE (1536-wide residual projected into 768 latent, 2x smaller dispatch) + Kimi Delta
  Attention (KDA) + emergent modularity (EMO); 3,072 TPU v4 chips, 14T tokens in 17.8 days;
  ~70% less pretraining compute than dense Olmo 3 32B; OlmoBaseEval 69.1 (+7.7 points); mid-training
  context 8K -> 256K (32x); serving preview on Ironwood (TPU v7x). Architecture reference only; not
  runnable locally (TPU-trained, 72.6B).

- **The local target claim**: "Agent with simple FTS5 tool tops LongMemEval-v2" (andrewcyuan.com,
  2026-12-19T13:50:27Z, 2 pts, 1 comment). The page is JS-rendered: **title-only, body unread, not
  citable beyond the title**. The test below is the cheap local probe of the tool-surface part this
  lab can run; it does not reproduce LongMemEval-v2 (no corpus or labels here).

## The local test

### Environment and gates

- Engine: **llama.cpp b13515** (`build 13515 (3e3b48794)`, Clang 22.1.8, Windows x86_64, CUDA),
  staged at `C:/Users/kevin/ai_bench/staged-llamacpp-b13515` (the b13516 tag is tag-only).
- Command: `llama-server.exe -m D:/models/inkling-2-mini/Inkling-2-Mini-UD-IQ2_XXS.gguf --host
  127.0.0.1 --port 8080 -c 8192 -ub 512 -fa on -ngl 99 -np 1 --jinja -lv 4`.
  Load: 49/49 layers on CUDA0 (RTX 5070, 12,199 MiB reported / 11,035 MiB free at start); n_ctx 8192,
  `kv_unified false`, f16 KV (256 MiB non-SWA + 240 MiB SWA); server ready in **5.58 s**.
- One inference rule: Ollama on 127.0.0.1:11434 idle with no model (`/api/ps` models: []), WSL Ubuntu
  **Stopped**, port 8080 free, no `llama-server` running before start. One server session served both
  surfaces; session wall **197.3 s** (surface walls 83.2 s and 108.2 s).
- Gates before start (2026-12-19T22:42:04Z): **physical 33.29 GiB of 63.46 free** (floor 9), **commit
  28.57 GiB free** of a 77,261,959,168 B limit (floor 8), GPU 1,128 MiB used / 10,816 MiB free.
- After cleanup (2026-12-19T22:45:38Z, `gates-after-cleanup.json`): physical **33.25 GiB**, commit
  **28.46 GiB**, GPU **1,129 MiB used / 10,815 MiB free**, no `llama-server` process, port 8080 free,
  Ubuntu Stopped. (`gates-after.json` was sampled inside the runner's `finally` ~1 s after `terminate()`
  while the process was still releasing VRAM and its listener; the settled reading is the cleanup one.)

### Battery

`benchmarks/quality-pass-2026-11-22.py` (sha256 `b0e49e4e...07de9`), the lab's ten fixed tasks x
three runs, temperature 0, seed 0, `max_tokens 2048`; every request sends `cache_prompt: false`.
Score comes from the battery's own mechanical scorers (including executing `is_prime`). One request
per row per surface = 30 requests per surface (60 total). If the model calls a tool, the runner
executes it and feeds the result back, up to 4 tool rounds. `clean_finish` here is: no transport/server
error, `finish_reason == "stop"`, final content non-empty, tool rounds not exhausted.

### The two tool surfaces

1. **`single_fts5_tool`** - one tool, `fts5_memory(action: add|search, query, text, limit)`, backed by a
   **real SQLite FTS5 virtual table** (sqlite 3.45.1), seeded with the battery's ferry passage, the
   archive/needle passage, the council summary and a lab note. Search executes `MATCH` with quoted OR
   terms and returns up to `limit` source/snippet entries. Compact tool JSON: **359 chars**.
2. **`current_tool_surface`** - the **11 tools this session's harness exposes**: `read`, `bash`,
   `edit`, `eval`, `glob`, `grep`, `task`, `wait`, `todo`, `web_search`, `write`, with minimal JSON
   schemas. Compact tool JSON: **2,437 chars**. `read`/`write`/`edit`/`glob`/`grep` execute inside a
   run sandbox; `todo`/`wait` are acknowledged; `bash`/`eval`/`task`/`web_search` return a declared
   refusal (`{"error": "not executed in the 30/30 battery run"}`) because the battery needs no shell.

The Inkling chat template (6,868 chars) renders `tool_declare` as a system block and accepts tool calls
in the `<|message_model|>name<|content_invoke_tool_json|>{"name":...,"args":...}` form; llama.cpp
b13515 with `--jinja` parses that into OpenAI `tool_calls` (verified in `probe.json`).

## Results

| metric | `single_fts5_tool` | `current_tool_surface` |
|---|---:|---:|
| tools declared | 1 | 11 |
| compact tool JSON chars | 359 | 2,437 |
| battery | **30/30 (100%)** | **30/30 (100%)** |
| per task | all `[1, 1, 1]` | all `[1, 1, 1]` |
| `clean_finish` | **30/30** | **30/30** |
| `finish_reason` | stop 30/30 | stop 30/30 |
| errors / `length` | 0 / 0 | 0 / 0 |
| tool calls made | **3** (`fts5_memory` search x3 on `no_invention`, empty matches) | **3** (`web_search` x3 on `no_invention`, declared refusal) |
| tool rounds (total) | 33 | 33 |
| prompt tokens per task (mean) | **289.9** | **1,277.1** (+987.2; 4.4x) |
| completion tokens per task (mean) | **249.2** | **273.4** (+24.2; 1.10x) |
| total tokens per task (mean) | **539.1** | **1,550.5** (+1,011.4; 2.88x) |
| wall for 30 rows | 83.2 s | 108.2 s |

Per-task tokens (mean of 3 runs; prompt / completion):

| task | single prompt | single completion | current prompt | current completion |
|---|---:|---:|---:|---:|
| bat_ball | 210 | 172 | 1,103 | 95 |
| planets | 193 | 99 | 1,086 | 96 |
| extract_count | 275 | 52 | 1,168 | 233 |
| json_shape | 209 | 121 | 1,102 | 115 |
| exactly_five_words | 187 | 131 | 1,080 | 90 |
| code_is_prime | 202 | 542 | 1,095 | 457 |
| needle | 423 | 184 | 1,316 | 396 |
| count_letters | 192 | 274 | 1,085 | 213 |
| no_invention | 730 | 469 | 2,565 | 477 |
| summary_20 | 278 | 448 | 1,171 | 562 |

Readings:

- **Score and clean_finish are unchanged**: both surfaces 30/30, 30/30 `clean_finish`, all `finish=stop`,
  no errors. That matches the 2026-11-22 no-tool baseline for the same pack (`RESULTS-2026-11-22.md`,
  llama.cpp b12611: 30/30 at max_tokens 2048). On this saturated battery the tool surface moves cost,
  not correctness.
- **Prompt tokens are almost entirely the tool declaration**: every single-round task costs
  **+893 prompt tokens** under the 11-tool surface (e.g. `bat_ball` 210 -> 1,103; `needle` 423 -> 1,316),
  which is the 2,437-char `tool_declare` block minus the 359-char one. This is the omher "lean tool
  surface" claim in the measurable local form: fewer declared tools, smaller prompt.
- **Completion tokens moved both ways**: mean +24.2, but per-task swings are large (`bat_ball` 172 -> 95,
  `extract_count` 52 -> 233, `needle` 184 -> 396, `summary_20` 448 -> 562). Within a surface all three
  runs agree, so this is deterministic for temperature 0 / seed 0 and driven by the changed system
  context changing the model's reasoning length - not by tool execution (only 3 of 30 rows per surface
  called a tool). Under b13515 the model returns `reasoning_content` (e.g. 484 chars for a `$0.05`
  answer) and it is counted in `completion_tokens`; the 2026-11-22 b12611 run recorded `reasoning_chars 0`,
  so completion-token levels are not comparable across those two runs.
- **The FTS5 tool path works**: on `no_invention` 3/3 the single-tool surface called
  `fts5_memory(action=search, query="Kepler-9d moon crewed landing")`, the SQLite FTS5 query returned
  `{"matches": []}`, the tool result was fed back, and the model still declined and finished `stop`.
  On the current surface the same 3 rows called `web_search` (declared refusal) and also declined.

## What this does and does not establish

- It **does not test LongMemEval-v2**: we have no LongMemEval-v2 corpus or labels, and the source
  article's body was unread (JS-rendered). The battery is ten short self-contained tasks, not a
  long-memory benchmark. The FTS5 tool was exercised for real only on `no_invention` (empty matches);
  that is a tool-path smoke test, not evidence that an FTS5 memory beats long-memory agent designs.
- It **does establish**, on the staged pack: the 11-tool surface costs ~+987 prompt tokens per request
  over a single FTS5 tool (4.4x prompt tokens, 2.88x total tokens per task) with identical 30/30 score
  and 30/30 `clean_finish`, and tool calling parses and executes through this template and build.
- **Not tested**: the staged q2_0 Strata pack (deleted 2026-12-07); no download was made. A five-tool
  surface (the omher schedule) was not run; only the single FTS5 tool and the current 11-tool surface
  the row asked to compare. `bash`/`eval`/`task`/`web_search` were refused by design.
- **Sampling**: one surface pass each (30 requests per surface, 3 runs per task), temperature 0, seed 0;
  the row asked for one run and no download.

## Raw evidence (outside the repo, on this box)

All under `C:/Users/kevin/ai_bench/agent-harness-readbacks-20261219/`:

- `fts5_surface_test.py` - the runner (battery import, two surfaces, FTS5 memory, sandboxed handlers)
- `fts5-test-raw.json` - all 60 rows with content, reasoning, usage, finish, tool calls, per-surface summaries
- `run.out.txt` - full run stdout
- `llama-server.jsonl` - `-lv 4` engine log (fit lines, load_tensors, KV sizes, per-request timings)
- `probe.json`, `probe-server.log` - the one-shot tool-call probe
- `gates-before.json`, `gates-after.json`, `gates-after-cleanup.json` - gate readings
- `fts5_memory.sqlite`, `sandbox/` - the FTS5 store and the current-surface sandbox

## Check run after the last edit

```
$ python tools/gate-agent-harness-1219.py
gate: OK - agent harness readbacks and FTS5 memory test are recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 300 markdown file(s) under C:\Users\kevin\local-llm-lab-work\agent-harness-readbacks-and-cheap-fts5-memory-test
check-docs: 28 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base before these files existed, `python tools/gate-agent-harness-1219.py` exited 1
(`gate: FAIL - docs/evidence/agent-harness-readbacks-and-cheap-fts5-memory-test.md is missing`).
