# Evidence: ollama-v0-40-26-declaration-and-tool-call-block

Date: 2026-12-29. Source: `NEWS-2026-12-29.md` §3 (Ollama) and §14 shortlist item 5,
plus a live GitHub API re-check of the Ollama releases and the four named items at
claim time (2026-12-29 ~19:20Z). Declaration edit only; no download, install, engine
start or benchmark was run for this row.

## Claim-time refresh (live, latest wins)

`gh api repos/ollama/ollama/releases?per_page=5`:

| tag | prerelease | published_at | created_at |
|---|---|---|---|
| **v0.40.26** | false | **2026-12-24T04:43:37Z** | 2026-12-24T04:00:55Z |
| v0.40.25 | false | 2026-12-19T09:09:59Z | 2026-12-19T07:55:59Z |
| v0.40.24 | false | 2026-12-17T22:05:01Z | 2026-12-18T01:35:11Z |
| v0.40.23 | false | 2026-12-14T20:48:44Z | 2026-12-16T20:31:46Z |
| v0.40.22 | false | 2026-12-05T16:41:42Z | 2026-12-10T23:47:56Z |

So the newest release is still **v0.40.26**, unchanged since 12-24, as the scan
reported. Its release body (`releases/tags/v0.40.26`) carries: more reliable tool
calling with Muse Glimmer 1.0 and 1.5 (#20728, #20855), MLX prompt cache kept when a
client edits a reply (#20855), faster streaming of long Responses-API replies (#20733),
`/v1/chat/completions` no longer errors when an earlier tool call has empty arguments
(#20595), macOS install script (#16640), cloud auth docs (#20763); changelog
`v0.40.25...v0.40.26`. The 12-24/25 notes record the llama.cpp pin as **b13665**.

Issue/PR state re-checked live at claim time (`gh api repos/ollama/ollama/issues/<n>`):

| item | state at 12-29 ~19:20Z | title |
|---|---|---|
| **#21046** | **open, issue** | qwen4 parser drops the rest of a reply after a `<tool_call>` token in plain text (no tools in the request) |
| **#21039** | **open, PR** | openai: keep parallel function calls together in Responses history |
| **#21027** | **open, PR** | llama: ship CUDA kernels as machine code |
| **#21038** | **open, PR** | llm: automatically cache MoE experts on GPUs with limited memory |

None merged or closed since the scan, so no wording was overtaken by a newer state.

The declared lab pin remains **0.40.6** (as in the config/notes). For completeness, the
host `ollama --version` on this Windows box was read at claim time and reports
**0.40.22**; it is the auto-updated host binary, not the declared pin, and is recorded
here so the two numbers are not conflated.

## Change

`DECLARATION-TEMPLATE.md` now records Ollama v0.40.26 and the 12-29 tool-call findings:

- **§1c (Dated Ollama release declarations)** gained a **2026-12-29** entry, newest
  first: **v0.40.26** stable (created 12-24T04:00:55Z, published 12-24T04:43:37Z,
  `prerelease: false`, llama.cpp **b13665**), unchanged since 12-24; the release body
  summary above; the **0.40.6 pin** and the host 0.40.22 note; and the readbacks:
  - **`#21046`** (open) - qwen4 parser **tail** drop: when plain text contains a literal
    `<tool_call>` token and the request has **no tools**, the qwen4 parser drops the
    rest of the reply after the token. A qwen4 row with a plain-text `<tool_call>` and
    no tools asserts the full reply (tail survives) or declares the parser.
  - **`#21039`** (open PR) - openai: keep **parallel** function calls together in
    Responses history. Until merged, a Responses-API row with parallel tool calls is
    VOID for parallel-call history fidelity and declares that it reassembles the group.
  - **`#21027`** (open PR) - llama: ship CUDA kernels as **machine code** (SASS rather
    than PTX/JIT); would change what "which PTX/JIT" a version name means, so a build
    identity row names the kernel payload form once it lands.
  - **`#21038`** (open PR, stacked on `#20883`) - auto **MoE expert cache** for GPUs
    with limited memory: **Linux CUDA, single discrete GPU, one slot**; triggers when
    routed expert weights >= 2x total VRAM and context <= 16K; counts CPU expert
    buffers in `/api/ps`; comment says compute 80 % misses on CPU. Not merged; our box
    is Windows + `--cpu-moe` in llama.cpp, not Ollama.
  - Also created: `#21044`, `#21024`, `#21040`; carried: `#20993`, `#20982`/`#20984`,
    `#20970`, `#20986`/`#20983`, `#20997`, `#20976`/`#20989`/`#20980`/`#20987`, `#20966`.
  - Applicability: **no bump, no run** (v0.40.26 unchanged since 12-24; nothing here
    changes a recorded row; the existing two-argument tool-call assertion stays the
    instrument).
- **§6 (Determinism)** gained a dated block **"2026-12-29 - Ollama v0.40.26 tool-call,
  tail and parallel-call findings (new fields)"** with four fields:
  `qwen4_parser_tool_call_tail`, `parallel_function_calls_responses_history`,
  `ollama_moe_auto_expert_cache`, `cuda_kernels_machine_code`, each with its why and
  readback.
- **§11 (Copy-paste block)**: `ollama_release` updated to `"v0.40.26"` with the
  12-24 stability, llama.cpp b13665, the 0.40.6 pin and the four open items.
- **Provenance paragraph** records the 2026-12-29 Ollama addition and that no run was
  taken.

`tools/gate-ollama-04026.py` was strengthened from the stub: it now requires both
`DECLARATION-TEMPLATE.md` and the evidence file to carry `0.40.26`, `0.40.6`, `#21046`,
`#21039`, `#21027`, `#21038` and the words tool/tail/parallel, and requires the
declaration to carry the detail tokens `unchanged`, `12-24`, `qwen4`, `<tool_call>`,
`Responses`, `machine code`, `Linux CUDA`, `one slot`.

## Check run after the last edit

```
$ python tools/gate-ollama-04026.py
gate: OK - Ollama v0.40.26 declaration and tool-call/tail/parallel block recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 342 markdown file(s) under .../ollama-v0-40-26-declaration-and-tool-call-block
check-docs: 55 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

Base before the edit: `python tools/gate-ollama-04026.py` exited 1
(`gate: FAIL - docs/evidence/ollama-v0-40-26-declaration-and-tool-call-block.md is
missing`); `python tools/check-docs.py --root .` exited 0.

## Limitation

No download, install, engine start, benchmark or Ollama run was performed; the only
network reads were the Ollama releases/issues API at claim time. The host binary
version (0.40.22) was read, and is not the declared 0.40.6 pin. Every claim above is
from the 12-29 scan or that live API re-check, not a measurement on this box.
