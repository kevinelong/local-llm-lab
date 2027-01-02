# Tool-call, grammar and determinism probes on b13876 (Qwen4-35B-A3B-Q4_K_M)

Task: `tool-call-grammar-determinism-probes-b13876`, 2027-01-02.

## Verdict

Build **b13876** (`llama-server.exe` from `llama-b13876-bin-win-cuda-13.5-x64.zip`,
`1.3.0-dev (build 13876, commit 6ea86e841)`, sha256
`83a8d1fc8f03d32928b0164de5635c90f0840c0a56d1191c085c7d4e78de1e63`, staged at
`C:/Users/kevin/ai_bench/staged-llamacpp-b13876`) probed with
**Qwen4-35B-A3B-Q4_K_M** (`D:/models/Qwen4-35B-A3B-Q4_K_M/`, 3 shards, qwen4exp,
40 blocks, 256 experts top-8). 11 items recorded, each with an outcome in
`results/tool-probes-b13876.json`.

Verdict: **7 observed, 4 not applicable** (the four not-applicable items are
Vulkan-only `#36587`, LLGuidance-ON-only `#36481`, and the two Ollama-only
items `#21255`/`#21259`; the equivalent streaming-tool-call probe run on b13876
for `#21255` was not observed).

| item | outcome | what the probe showed |
|---|---|---|
| `#21255` (Ollama LagunaParser `<tool_call>` chunk split) | **not applicable** on b13876; equivalent streaming probe **not observed** | LagunaParser is Ollama Go code, not in llama.cpp; installed Ollama is 0.40.22. b13876 llama-server streaming tool call across token chunks: 23 SSE chunks, 8 `tool_call` argument deltas, zero `<tool_call>`/`<parameter` markup in content, arguments `{"enabled":true,"expr":"hello world"}`, `finish_reason: tool_calls`. |
| `#21259` (Ollama agent retry cap 2) | **not applicable** | Ollama agent loop (`ollama run -x`); b13876 llama-server has no agent correction loop; PR #21259 open, installed Ollama 0.40.22 (v0.40.26 unchanged per scan). |
| `#36597` (EOG inside thinking -> empty content + `finish_reason: stop`) | **observed** | `logit_bias {248046:100}` (`<|im_end|>`) at the first position after the template opened thinking: HTTP 200, `finish_reason: "stop"`, `content: ""`, no `reasoning_content`, 1 token. Control: reasoning + content, `finish_reason: stop`, 38 tokens. Same with `reasoning_budget_tokens: 131072`. |
| `#36587` (Vulkan radix TOP_K nondeterminism) | **not applicable** | CUDA-only release: `--list-devices` = CUDA0 RTX 5070 only; `bin/` has `ggml-cuda.dll` + cpu DLLs, no `ggml-vulkan.dll`. PR open. |
| `#36476` (JSON-schema/tool number truncation) | **observed** | `1e-5` -> `{"lr":1e-0}`; `175928847299117063` -> `{"user_id":1759288472991170}` (16 digits). HTTP 200, valid JSON. |
| `#36481` (LLGuidance silent disable) | **not applicable** | Build has `LLAMA_LLGUIDANCE=OFF` (`llama-common.dll`: "llguidance (cmake -DLLAMA_LLGUIDANCE=ON) is not enabled"); grammar `%llguidance start: "hi"` returns HTTP 400 "Failed to initialize samplers: failed to parse grammar: llguidance is not enabled". |
| `#36442` (enable_thinking type mask / kwarg leaks over reasoning_effort) | **observed** (claims 1, 2) | `enable_thinking: null` -> HTTP 200, thinking ON (open think tag, `reasoning_content`); string `"yes"` -> 400; `1`, `0`, `[]`, `{}` reach Jinja and 500 (`Unexpected enable_thinking 1...`, filter error). `reasoning_effort: "none"` alone -> "Reasoning effort is set to off", closed think, no reasoning; plus `chat_template_kwargs.enable_thinking: true` -> "Reasoning effort is set to high", open think, `reasoning_content` present. |
| `#36447` (client passthrough overrides operator defaults) | **observed** | `verbose: true` returned `__verbose` (prompt, generation_settings, counters) with operator verbosity 0; `max_tokens: 4` + `n_predict: 24` -> 24 tokens; with operator `-n 8`: `max_tokens: 24` -> 24 tokens, `n_predict: 24` -> 24 tokens, no limit -> 8 tokens; `id_slot: 0` and `unknown_key` accepted. |
| `#36503` (BF16 `ple_conv1d` loses direct depthwise conv on CUDA) | **observed** on our own pack | shard 3 `blk.1.ple_conv1d.weight` is 4x8192 **BF16**; b13876 CUDA log: `layer 1 is assigned to device CUDA0 but direct depthwise conv is assigned to device CPU` + `direct depthwise conv not supported, set to disabled`. Not limited to ISTA GSQ-RCO. |
| `#36555` (cross-slot logprobs, CPU MoE) | **observed** | `--cpu-moe -np 2`: slot 0 first-token logprob changed in 8/8 paired trials vs its identical solo run; solo repeats bit-identical. See caveat below. |
| `#36556` (PR: average rows per expert for tiled MUL_MAT_ID) | **not applicable as patch result** | PR open; b13876 has the unpatched `ggml_tiled_min_batch(cne1)` (`rows >= 8`) at `ggml/src/ggml-cpu/tiled/tiled.cpp:1245`. |

## Commands and probe shapes

Build/device readback:

```sh
C:/Users/kevin/ai_bench/staged-llamacpp-b13876/bin/llama-server.exe --list-devices
C:/Users/kevin/ai_bench/staged-llamacpp-b13876/bin/llama-server.exe --version
ollama --version; curl -s http://127.0.0.1:11434/api/version; ollama ps
python gguf_tensors.py D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf ple_conv1d
```

Server 1 (tool/grammar/thinking probes, 4 slots, n_ctx_slot 8192, KV unified):

```sh
llama-server.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
  -ngl 99 -ncmoe 40 -fa on -t 12 -c 8192 --port 8382 --host 127.0.0.1 --jinja
python results/b13876/probe_main.py
```

Probe bodies (temperature 0, `max_tokens` small; full requests are captured in the
saved responses and `main-summary.json`):

- `#36476`: `/v1/chat/completions` with `tools` + forced `tool_choice`:
  - `train(lr: number)`, prompt "Train with a learning rate of 1e-5." -> `{"lr":1e-0}`
  - `ban_user(user_id: integer)`, prompt "Ban the user 175928847299117063." -> `{"user_id":1759288472991170}`
- `#36481`: `grammar: "%llguidance start: \"hi\""` -> HTTP 400.
- `#36442`: `chat_template_kwargs.enable_thinking` = `true/false/"yes"/1/0/null/[]/{}` with `verbose: true`;
  then `reasoning_effort: "none"` alone vs with `chat_template_kwargs: {"enable_thinking": true}`.
- `#36447`: `max_tokens: 4, n_predict: 24, verbose: true, id_slot: 0, cache_prompt: false, unknown_key: ...`
  on the default server; then ceiling requests on the `-n 8` server.
- `#36597`: `chat_template_kwargs: {"enable_thinking": true}, verbose: true, max_tokens: 48`
  (control) and the same with `logit_bias: {"248046": 100}` (`<|im_end|>` id from
  `POST /tokenize {"content":"<|im_end|>"}` -> `[248046]`); also with
  `reasoning_budget_tokens: 131072`. Prompt tail for both: `<|im_start|>assistant\n<think>` (open).
- `#21255` class (streaming): `stream: true`, `tools: [set_guard(enabled, expr)]`, forced
  `tool_choice`, prompt "Call set_guard with enabled true and expr 'hello world'.":
  23 SSE chunks, 8 argument fragments, `markup_in_content: []`, assembled
  `{"enabled":true,"expr":"hello world"}`, `finish_reason: tool_calls`.

Server 2 (`--cpu-moe -np 2 -n 8 -c 4096`, 2 slots, n_ctx_slot 2048):

```sh
llama-server.exe -m .../Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
  -ngl 99 --cpu-moe -fa on -t 12 -c 4096 -np 2 -n 8 --port 8382 --jinja
python results/b13876/probe_crossslot.py
```

- `#36447` ceiling on `-n 8`: `max_tokens: 24` -> 24 tokens; `max_tokens: 4 + n_predict: 24`
  -> 24 tokens; no limit field -> 8 tokens.
- `#36555` cross-slot: `/completion` with `n_predict: 1, temperature: 0, logprobs: 1,
  id_slot: 0/1, cache_prompt: false`; solo A vs concurrent A on slot 0 + B on slot 1
  (`threading.Barrier`). Prompts of 105/132/172/208 tokens; solo repeat identical
  (`-0.3336336314678192` twice). Paired slot-0 logprobs (8/8 changed):
  - 105 tok: solo -0.3336336314678192 -> paired -0.3442802429199219 (different prompt) / -0.2184988409280777 (same prompt)
  - 132 tok: solo -0.34116145968437195 -> paired -0.33588066697120667 / -0.33133503794670105
  - 172 tok: solo -0.8462017774581909 -> paired -0.9177554845809937 / -0.8417708277702332
  - 208 tok: solo -0.5133163928985596 -> paired -0.5289846062660217 / -0.39517709612846375
  - Server log: paired tasks launch together (e.g. tasks 128/129; prompt eval finishes
    at 1.51.862 s / 1.51.863 s), so both slots share the same server batch.
- CPU-only isolation arm (`-ngl 0 -np 2 -n 8`, server 3): 5/5 paired cases changed too,
  including 1-token prompts ("Hello"/"world": solo -1.256331205368042 vs paired
  -1.201412320137024; solo repeat identical; "Hi"/"ok"; "1"/"2"; 105-token and 172-token
  pairs). **Caveat:** at 1 token per slot the combined batch has 2 tokens, so no expert
  can reach the 8-row tiled threshold (`ggml_tiled_min_batch(rows) = rows >= 8`)  -  the
  cross-slot logprob dependency on b13876 is therefore broader than the tiled-MoE
  threshold described in `#36555`, and `#36556`'s average-rows check alone is not shown
  to fix the 1-token case.

Server 4 (`-ngl 0 -np 2 -n 8 -c 4096`): raw outputs in
`results/b13876/raw/probes/crossslot-cpuonly.json`, `crossslot-tiny-control.json`,
`crossslot-short-control.json`.

## Environment

Windows 10.0.26300; RTX 5070 12227 MiB (driver 617.24); Intel Core Ultra 9 285, `-t 12`;
one llama-server at a time, each stopped between shapes; no download; `ollama ps` empty;
gates at start/end: 33.15 / 63.46 GiB physical free, 3.95 GiB commit used of 8.5 GiB
pagefile + 63.46 GiB RAM, GPU 1332 MiB idle, WSL stopped.

## Raw artifacts

All under `results/b13876/raw/probes/`: `props-qwen4.json`, `main-summary.json`,
`crossslot-summary.json`, `crossslot-cpuonly.json`, `crossslot-tiny-control.json`,
`36476-lr.json`, `36476-ban.json`, `36481-llguidance.json`, `36481-build-llguidance.txt`,
`36442-claim1-*.json`, `36442-claim2-*.json`, `36447-passthrough.json`,
`36447-ceiling-*.json`, `36597-thinking-control.json`, `36597-eog-in-thinking.json`,
`36597-eog-in-thinking-budget.json`, `21255-stream-tool-call.sse.txt`,
`36503-ple_conv1d.txt`, `36587-devices-and-build.txt`, `gpu.txt`, `ollama-runtime.txt`,
`server-qwen4.log`, `server-qwen4-cpumoe.log`, `server-qwen4-cpuonly.log`,
`crossslot-L*.json`; issue bodies fetched to `results/b13876/raw/gh-*.json`; b13876
source slices in `results/b13876/raw/` (`server-common-b13876.cpp`,
`tiled-b13876.cpp`, `llguidance-b13876.cpp`, `sampling-b13876.cpp`).

Gate: `python tools/gate-tool-probes-13876.py` and `python tools/check-docs.py --root .`.
