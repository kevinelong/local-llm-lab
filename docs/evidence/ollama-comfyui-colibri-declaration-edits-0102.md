# Evidence: ollama-comfyui-colibri-declaration-edits-0102

Date: 2027-01-02. Source: `NEWS-2027-01-02b.md` sections 3 (Ollama), 4 (ComfyUI),
5 (Colibri), 14 and 15 shortlist item 6. Edit/readback only: **no download, no install, no
engine started, no run**. Claim-time refresh: live GitHub API reads on **2027-01-02 between
17:00Z and 17:05Z UTC** (`repos/ollama/ollama`, `repos/Comfy-Org/ComfyUI`,
`repos/JustVugg/colibri`: releases, issues/PRs, PR merge state, PR files, commits), plus the
host `ollama --version`.

## What changed

- `docs/evidence/ollama-comfyui-colibri-declaration-edits-0102.md` (this file) is new. It
  records the three blocks (**Ollama**, **ComfyUI**, **Colibri**) with the 01-02 items, each
  with its state at claim time and its readback, against the pins (Ollama release 0.40.26 /
  lab pin 0.40.6; ComfyUI v0.50.0; Colibri v2.5.0).
- `tools/gate-ollama-comfyui-colibri-0102.py` strengthened from the base stub to the task
  gate: it now also requires the three release pins, the 01-02 item numbers and states, the
  claim-time statement, the no-download statement and the not-edited-template note.
- **`DECLARATION-TEMPLATE.md` was NOT edited.** This row's declared files are the gate and
  this evidence file only, and `DECLARATION-TEMPLATE.md` is outside the declaration, so the
  blocks below carry the exact text a template-edit row would lift into section 1c (Ollama),
  section 1d (ComfyUI), section 6 (readback fields), section 11 (copy-paste block) and
  section 12 (VOID boundaries). No existing template block was changed or contradicted.

## Claim-time refresh (live, 2027-01-02 17:00-17:05Z UTC)

### Releases: all three unchanged, pins stand

| repo | newest release | published_at | created_at | prerelease | assets |
|---|---|---|---|---|---|
| `ollama/ollama` | **v0.40.26** | 2026-12-24T04:43:37Z | 2026-12-24T04:00:55Z | false | 16 |
| `Comfy-Org/ComfyUI` | **v0.50.0** | 2026-12-23T23:44:35Z | 2026-12-22T20:09:13Z | false | 5 |
| `JustVugg/colibri` | **v2.5.0** | 2026-12-28T15:20:13Z | 2026-12-28T11:34:12Z | false | 95 |

No newer release on any of the three at claim time, so every pin from the scan stands:
Ollama release **0.40.26**, lab installed pin **0.40.6**, ComfyUI **v0.50.0**, Colibri
**v2.5.0**.

Host readback at claim time: `ollama --version` on this Windows box reports **0.40.22**.
That is the auto-updated host binary, **not** the declared 0.40.6 lab pin, and is recorded
here so the two numbers are not conflated.

Main-branch heads at claim time (context only, not a release):
- Ollama: `400c778049` (2027-01-02T06:26:36Z, `llama.cpp: version bump b13895 (#21242)`).
  Two commits since 2027-01-02T00:00Z - `d63854be06` (`#21243`, 06:26:27Z) and
  `400c778049` (`#21242`, 06:26:36Z). **Zero commits in the 09:05-14:40Z scan window**, so
  the scan's "0 commits, 12 items" stands; the b13895 bump had already merged before it.
- ComfyUI: `756a14f758` (2027-01-02T00:36:06Z, `Update nvidia portable to cu135 + python
  3.14 and remove torchaudio. (#18809)`). One commit since 00:00Z, **zero in the window**.
- Colibri: `250de8cee0` (2026-12-28T11:32:59Z, merge of `#3644`). **0 commits in the
  window.**

### Ollama items at claim time

| item | kind | state | merged_at | created_at (UTC) | comments | title |
|---|---|---|---|---|---|---|
| **#21255** | issue | **open** | - | 2027-01-02T13:10:53Z | 0 | model/parsers: LagunaParser flushes <tool_call> as plain text when a non-final chunk ends with '<' |
| **#21256** | PR | **open, unmerged** | null | 2027-01-02T13:10:56Z | 0 | model/parsers: avoid premature laguna think-prefix flush before tool_call |
| **#21259** | PR | **open, unmerged** | null | 2027-01-02T14:11:19Z | 0 | agent: stop retrying malformed tool calls after two corrections |
| **#21260** | PR | **open, unmerged** | null | 2027-01-02T14:11:30Z | 0 | agent: let a follow-up question recover from context overflow |
| **#21261** | PR | **open, unmerged** | null | 2027-01-02T14:19:46Z | 0 | agent: keep the current user's images when resuming from a summary |
| **#21247** | PR | **open, unmerged** | null | 2027-01-02T07:16:07Z | 1 | agent: prevent context recovery panic after compaction |
| **#21248** | PR | **open, unmerged** | null | 2027-01-02T07:16:36Z | 0 | agent: match synthetic compaction tool calls by sentinel ID |
| **#21257** | PR | **open, unmerged** | null | 2027-01-02T13:57:08Z | 0 | parser: allow escaped triple quotes in Modelfile values |

Readback detail (bodies, files and comment read at claim time):

- **#21255** (open issue) + **#21256** (open PR, `Fixes #21255`; head `8e79d75a07`, 1 commit,
  2 files, +25/-9: `model/parsers/laguna.go`, `model/parsers/laguna_test.go`) - **LagunaParser
  `<tool_call>` flushed as plain text at a chunk boundary**. In `LagunaParser.consumeContent`
  (`model/parsers/laguna.go` lines 236-244) the code checks `overlap(acc, lagunaThinkingOpenTag)`
  and flushes `acc[:len(acc)-overlapLen]` as plain `content` **before** matching complete
  `<tool_call>`, `</think>`, `<user>` or standalone JSON tool calls. Because `Init` sets
  `p.thinkingSuppressed = !p.thinkingEnabled`, the `thinkingEnabled || thinkingSuppressed`
  branch is always true, and `"<"` is a prefix of `<think>`. Any non-final chunk in content
  state that contains `<tool_call>` and ends with `<` (issue example:
  `"<tool_call>get_weather\n<"` followed by
  `"arg_key>location</arg_key>\n<arg_value>Paris</arg_value>\n</tool_call>"`) flushes the
  `<tool_call>` tag into `content`, dropping the tool call and leaking raw markup. The
  bottom of `consumeContent` (lines 309-321) already computes the same overlap after
  full-tag matching, so the early flush is redundant; #21256 removes it and adds
  `TestLagunaParserToolCallChunkEndingWithThinkPrefix` (author reports 35 Laguna parser
  tests pass). **Not merged.**
- **#21259** (open PR; head `56824a52a5`, 1 commit, 2 files, +21/-1: `agent/model_errors.go`,
  `agent/session_retry_test.go`) - **malformed tool-call retry cap 2 corrections**. The
  agent asks a model to correct a malformed tool call **twice**; the next parse error still
  looked like a transient HTTP 500, so the agent could resend the same request **three more
  times** without new information. #21259 keeps recognized tool-call parse errors out of
  the transient retry path so **the third failure reaches the caller**; rate limits and
  other server errors keep their retry budget. Regression test uses LFM2 and DeepSeek V4.1
  parser errors: on main a fourth scripted response hides the error; with the change both
  stop after **three requests** and emit no transient retry events. **Record the exact
  shape: two correction prompts, three requests total - not two total attempts. Not
  merged.**
- **#21260** (open PR; head `3ab595b8e1`, 1 commit, 2 files, +58/-0: `agent/session.go`,
  `agent/interject_test.go`) - **follow-up question after context recovery**. A caller
  using `Session.Interject` can send the next question as soon as the agent answers the
  first; if that first answer needed context recovery, an overflow on the follow-up
  immediately ended the run even when earlier messages could be compacted. Resets the
  recovery flag when a new message arrives after an answer; keeps the one-attempt limit
  while the agent is working on the same task, including instructions added between tool
  rounds. Scripted client reproduces on the fourth request; with the fix the second question
  gets its own summary and retry, and same-turn cases still return the second overflow.
  **Not merged.**
- **#21261** (open PR; head `51214c1baa`, 1 commit, 2 files, +90/-3:
  `agent/compaction_run.go`, `agent/run_policy_test.go`) - **images kept when resuming from
  a summary**. If a vision model reaches its output limit while comparing two images, the
  continuation request contained the question but **neither image**; same after context
  overflow following a tool round. The summary prompt intentionally leaves out image data,
  and recovery rebuilt the active request from text alone. Keeps the original user messages
  together with their attachments when the task contains images; appends the continuation
  instruction to a copy of the last user message; text-only tasks keep the existing prompt;
  earlier images and tool calls stay out of the replay. Regression test inspects the
  continuation after a length limit, a context overflow after a tool call, and a follow-up
  sent between tool rounds. **Not merged.**
- **#21247** (open PR; head `34fd2a6f48`, 2 commits, 3 files, +136/-3:
  `agent/compaction_run.go`, `agent/session.go`, `agent/verification_test.go`; updated
  09:31:06Z) - **context-recovery slice-bounds panic after compaction**. `runCompactionStep`
  replaced `r.messages` but left `r.turnStart` at the pre-compaction offset; an interjection
  sets `r.turnStart = len(r.messages)`, a direct answer plus compaction shrinks
  `len(r.messages)` below it, auto-verification runs, and if the verification request hits
  a context-length error `recoverContext` slices `r.messages[:r.turnStart]` out of bounds.
  The head resets `r.turnStart = 0` on compaction and guards the split with
  `r.turnStart > 0 && r.turnStart <= len(r.messages)` (comment at 09:31:06Z: tightened so a
  post-compaction `r.turnStart == 0` falls back to compacting `r.messages`, adding
  `TestRecoverContextAfterCompactionWithZeroTurnStart`; original regression
  `TestAutoVerifyOverflowAfterInterjectAndCompaction`). **Not merged.**
- **#21248** (open PR; head `1b4edb8de1`, 1 commit, 2 files, +87/-14: `agent/compactor.go`,
  `agent/compactor_test.go`) - **synthetic compaction tool calls matched by sentinel ID**.
  `isCompactionToolCall` matched any assistant message with a tool call whose function name
  was `"summary"`, ignoring `CompactionToolCallID`, content/thinking and parallel sibling
  tool calls; `splitCompactionMessages` skipped such a message even when not paired with a
  synthetic compaction result, deleting the assistant tool call and leaving orphaned
  `role: "tool"` results in retained history. Now requires the exact synthetic shape
  (assistant role, empty `Content`/`Thinking`, single tool call with `ID ==
  CompactionToolCallID` and `Name == CompactionToolName`), requires `ToolCallID`,
  `ToolName` and `CompactionSummaryMessagePrefix` in `IsCompactionToolResult`, and strips a
  pair only when immediately followed by a matching result. Regression
  `TestCompactionPreservesNonCompactionSummaryToolCalls`. **Not merged.**
- **#21257** (open PR, 2 commits, 2 files, +3/-3: `parser/parser.go`,
  `parser/parser_test.go`; `Fixes #5715`) - **Modelfile escaped triple quotes**.
  Triple-quoted Modelfile values already worked as delimiters, but a literal triple quote
  inside the value followed by whitespace ended the value early. #21257 allows escaping a
  literal triple-quote inside triple-quoted values as `\"\"\"`; parsing unescapes it and
  writing a Modelfile back escapes inner triple quotes so values round-trip; existing
  Modelfiles parse exactly as before. Test `TestParseEscapedTripleQuotes` (author: `go test
  ./parser/...` passed in a Codespace). **Not merged.**
- Also open PRs in window (scan detail, states checked): #21253 UI host case-insensitive
  match (open), #21252 Modelfile directory literal path (open), #21251 TUI Page Down with no
  matches (open), #21254 docs num_ctx/seed defaults (open), #21250 README MATE (open),
  #21258 docs CUDA_VISIBLE_DEVICES mixed-GPU warning (open).
- **No release; no CUDA item; no bump.** The 01-02 items are parser and agent-harness
  shape; the tool-call chunk-boundary case is a cheap deterministic test for the tool-call
  battery (no run taken here).

### ComfyUI items at claim time

| item | kind | state | merged_at | created_at (UTC) | comments | title |
|---|---|---|---|---|---|---|
| **#18817** | PR | **open, unmerged** | null | 2027-01-02T10:05:06Z | 2 (bots) | Exclude PyAV 19.2.0, it breaks MP3 encoding |
| **#18816** | issue | **open** | - | 2027-01-02T09:12:30Z | 0 | TypeError: FastTokenizer.__call__() got an unexpected keyword argument 'truncation' is:issue |
| **#18819** | issue | **open** | - | 2027-01-02T14:19:35Z | 0 | validate models and their python dependencies separately |
| **#18815** | PR | **open, unmerged** | null | 2027-01-02T09:11:11Z | 0 | [Partner Nodes] feat(VideoRebirth): add Bach 1.0 Pro nodes |

Readback detail (bodies, files and comments read at claim time):

- **#18817** (open PR; head `658934ec96`, 1 commit, 1 file `requirements.txt` +1/-1) -
  **exclude PyAV 19.2.0: it breaks MP3 encoding**. PyAV 19.2.0 (released 2027-01-01) fails
  with `MemoryError: [Errno 12] Cannot allocate memory: 'avcodec_send_frame()'` when the MP3
  encoder (`libmp3lame`) is flushed at higher bitrates. Local test, stereo audio at 44.1 and
  48 kHz: 192 and 320 kbit/s always failed, 64 and 96 kbit/s worked; `audio_input_to_mp3`
  uses **320 kbit/s**. WAV, AAC and H.264 are not affected; **19.1.0 works**. Likely cause
  per author: the FFmpeg build of 19.2.0 uses FLAME as its MP3 library
  (PyAV-Org/pyav-ffmpeg#284), and FLAME needs a bigger flush buffer than FFmpeg gives it
  (marcoarment/flame#7). New installs get 19.2.0 because `requirements.txt` asks for
  `av>=17.1.0`; since then three tests in
  `tests-unit/comfy_api_nodes_test/audio_conversions_test.py` fail on master and on pull
  requests. The PR excludes only 19.2.0 so a fixed release is picked up again; a PyAV issue
  was filed (PyAV-Org/PyAV#2666). Comments are two bots (Socket dependency diff showing
  `av@19.2.0` resolving to 19.1.0, CodeRabbit summary); no maintainer reply. **Not merged.**
- **#18816** (open issue, 0 comments) - **FastTokenizer `truncation` TypeError report is
  malformed**; correction to the scan. The title literally ends with ` is:issue` and the
  body is the unfilled issue template repeating the error string under Expected Behavior,
  Actual Behavior, Steps to Reproduce and Debug Logs, with the "tried disabling custom
  nodes" box unchecked. There is no model, tokenizer, version, stack trace or reproduction,
  and nothing identifies whether the error is in ComfyUI core or a custom node. The only
  fact carried forward is the error string `TypeError: FastTokenizer.__call__() got an
  unexpected keyword argument 'truncation'`; do not cite it as a confirmed ComfyUI
  tokenizer defect.
- **#18819** (open issue, feature request) - **validate models and their python dependencies
  separately**. Running ComfyUI on multiple machines with the models folder on a network
  share: when a model is not installed locally the related python scripts are not pulled
  in. Proposal: when model installation is verified, also check the scripts are installed
  and flag the model as not installed; when downloading a model, if the file exists with the
  same size skip the download and only install the scripts. No CUDA/12 GB item.
- **#18815** (open PR; head `aedd20b72b`, 1 commit, 2 files, +588/-0, both new) -
  **`[Partner Nodes] feat(VideoRebirth): add Bach 1.0 Pro nodes`**: adds
  `comfy_api_nodes/apis/videorebirth.py` (+33) and `comfy_api_nodes/nodes_videorebirth.py`
  (+555). The body is only the API node PR checklist (API node scope, pricing update
  ticked and Metronome rate cards updated, QA unchecked); no prose description, no model
  size or VRAM numbers. It is a hosted partner/API node path, not a local engine item; the
  name "Bach 1.0 Pro" comes from the title and file names. **Not merged.**
- Scan-only #18818 (open PR, docs: clarify SeedVR2 still-image batching in the input
  tooltip, 1 file +1/-1, no inference change).
- **v0.50.0 unchanged**; **no CUDA/12 GB item**; the image track stays gated on port 8006;
  no bump.

### Colibri items at claim time

| item | kind | state | merged_at | created_at (UTC) | comments | title |
|---|---|---|---|---|---|---|
| **#3727** | PR | **open, unmerged** | null | 2027-01-02T10:57:49Z | 0 | ui: a refused POST keeps its 403 when a body came with it |
| **#3726** | PR | **open, unmerged** | null | 2027-01-02T10:57:46Z | 0 | ui: a numbered list keeps its numbers, an escaped pipe stays in its cell |

Readback detail (bodies and files read at claim time):

- **#3727** (open PR; head `6e6e76c537`, 1 commit, 2 files, +59/-13:
  `ui/server.py` +21/-13, `c/tests/test_ui_cross_site_post.py` +38) - **refused POST keeps
  its 403 when a body came with it**. The UI server's Origin and Host refusals, and the
  page-only refusals of `/agents`, `/models` and `/app`, answer **403** with the request's
  body unread; a connection closed with bytes unread is reset by the system and the client
  can lose the answer. On Windows `test_ui_cross_site_post` failed this way in 4 of 13 runs
  on `dev` (`ConnectionAbortedError`, WinError 10053). `8b2ad288` had fixed this for
  `/doc/extract` by reading a small body first; that code is now one helper used by all of
  these refusals. A body over 1 MiB, or one of unclear length, stays unread as before, so a
  client sending one can still lose the 403. Author's validation: a new test posts 200 kB
  bodies to each refused route and expects only 403s (fails for all five routes on `dev`
  with the fix all pass; `/doc/extract` already passed); 15 `test_ui_cross_site_post` runs
  on Windows 11 pass; `test_ui_*.py` on Windows 11 Python 3.12: 236 tests, no failures, 31
  skipped. **Not merged.**
- **#3726** (open PR; head `84ff4f5cb2`, 1 commit, 2 files, +87/-2: `ui/index.html` +7/-2,
  `c/tests/test_ui_markdown_lists_tables.py` +80) - **UI markdown lists and tables**. Two
  rendering bugs in the chat page's markdown (`mdBlock` in `ui/index.html`): (1) a numbered
  list restarts at 1 - a blank line, a nested list, a wrapped line or a code block between
  two steps ends the list and the next `<ol>` started at 1, so `1. a`, `2. b`, `3. c` with
  blank lines read 1, 1, 1; the list now starts at its first item's number
  (`<ol start="N">`); (2) an escaped pipe splits its table cell - `| a \| b | or |` became
  three cells under a two-column header; a pipe after an odd run of backslashes is now
  text, after an even run it still ends the cell. Both rules existed in the old web
  dashboard (#2384, #2366). Not covered: nested lists are still drawn as separate lists, and
  a list whose every item is written `1.` with blank lines still shows 1, 1, 1. Author's
  validation: new `c/tests/test_ui_markdown_lists_tables.py` runs the page's functions under
  node (fails on `dev`, passes with the fix); `test_ui_*.py` on Windows 11 Python 3.12: 240
  tests, no failures, 31 skipped; `ui/markdown_tables.test.cjs` passes; generated HTML
  checked, not a browser. **Not merged.**
- **#3725** stays open as the newest engine PR: `hy4: Hy4.1-flash ISTA GGUFs, and the
  DFly2.1 drafter (schema 2) on the CUDA chain` (10 commits, 23 files, +3981/-264, created
  08:22:18Z) - no engine item in the 01-02 window.
- **v2.5.0 unchanged** (12-28T15:20:13Z, 95 assets), 0 commits; nothing changes the gated
  Colibri probe plan (not installed, 0 B downloaded, unsigned installers, gated on Kevin).

## block 1 - ollama

Text ready to lift into `DECLARATION-TEMPLATE.md` section 1c/6 (not yet in it; see "What
changed"):

**2027-01-02 - `v0.40.26` unchanged since 12-24T04:43:37Z; installed pin stays `0.40.6`;
zero commits and 12 items in the scan window (all parser/agent/docs; all open, none merged).**
Claim-time refresh: newest release still **v0.40.26** (16 assets), no bump; main head
`400c778049` (#21242 b13895 bump, 06:26Z) is before the window; host `ollama --version` read
**0.40.22** (host binary, not the pin). Readbacks:

- **`#21255`** (issue, **open**) + **`#21256`** (PR, **open, unmerged**) - `LagunaParser`
  flushes `<tool_call>` as plain text when a non-final chunk ends with `<`: `consumeContent`
  (`model/parsers/laguna.go` 236-244) flushes the think-open-tag overlap before matching
  complete `<tool_call>`/`</think>`/`<user>`/JSON tool calls, and the condition is always
  true because `thinkingSuppressed = !thinkingEnabled`; `"<"` is a prefix of `<think>`, so a
  chunk like `"<tool_call>get_weather\n<"` leaks raw markup into `content` and drops the
  call. #21256 removes the redundant early flush and adds
  `TestLagunaParserToolCallChunkEndingWithThinkPrefix`. A streamed tool call split on a
  chunk boundary is a deterministic, cheap test for the tool-call battery.
- **`#21259`** (PR, **open, unmerged**) - malformed tool-call retry cap: after **two
  corrections** the next parse error still looked like a transient HTTP 500 and the agent
  could resend the same request **three more times**; recognized tool-call parse errors now
  stay out of the transient retry path, so **the third failure reaches the caller** (three
  requests total, not two); rate limits and other server errors keep their retry budget;
  regression uses LFM2 and DeepSeek V4.1 parser errors. Pin 0.40.6 predates.
- **`#21260`** (PR, **open, unmerged**) - a follow-up question sent through
  `Session.Interject` after an answer that needed context recovery ended the run on the
  follow-up's overflow; the recovery flag is reset when a new message arrives after an
  answer, keeping the one-attempt limit within a task. Pin 0.40.6 predates.
- **`#21261`** (PR, **open, unmerged**) - images are now kept when resuming from a
  summary: a vision model reaching its output limit or overflowing after a tool round sent
  a continuation with the question but **neither image**; original user messages keep their
  attachments, the continuation instruction is appended to a copy of the last user message,
  earlier images and tool calls stay out of the replay. Pin 0.40.6 predates.
- **`#21247`** (PR, **open, unmerged**) - `recoverContext` slice-bounds panic after an
  interjection and compaction (auto-verification path): resets `r.turnStart = 0` on
  compaction and guards the slice with `r.turnStart > 0 && r.turnStart <= len(r.messages)`;
  regression `TestAutoVerifyOverflowAfterInterjectAndCompaction` plus
  `TestRecoverContextAfterCompactionWithZeroTurnStart`. Pin 0.40.6 predates.
- **`#21248`** (PR, **open, unmerged**) - match synthetic compaction tool calls by sentinel
  `CompactionToolCallID` instead of function name `"summary"`, so a real or hallucinated
  tool call named `summary` is not skipped (previously leaving orphaned `role: "tool"`
  results). Pin 0.40.6 predates.
- **`#21257`** (PR, **open, unmerged**) - Modelfile escaped triple quotes: `\"\"\"` inside a
  triple-quoted value parses as a literal triple quote and round-trips through
  `Modelfile.String()`; existing Modelfiles parse as before. Pin 0.40.6 predates.
- Also open (scan detail): #21253 UI host case, #21252 Modelfile directory as literal path,
  #21251 TUI Page Down with no matches, #21254 docs num_ctx/seed defaults, #21250 README
  MATE, #21258 docs CUDA_VISIBLE_DEVICES mixed-GPU warning.

Fields (would join section 6):

| Field | Why it exists | Readback |
|---|---|---|
| `ollama_laguna_tool_call_chunk_boundary` | **New 2027-01-02.** `#21255` issue open + `#21256` PR open unmerged: a non-final chunk ending with `<` after `<tool_call>` flushes the markup as text and drops the tool call on Laguna models. A streamed tool-call row on Laguna declares the Ollama version and whether the chunk sequence was split; VOID for tool-call fidelity until merged. | Ollama version + model parser + chunk boundary sequence |
| `ollama_agent_tool_call_retry_cap` | **New 2027-01-02.** `#21259` PR open unmerged: malformed tool-call parse errors were retried into the transient HTTP 500 path, three resends after two corrections; the fix ends at the third failure (three requests). Pin 0.40.6 predates. A retry/loop audit counts requests and transient retry events and names the Ollama version. | Ollama version + parser error model + request count + retry events |
| `ollama_agent_context_recovery` | **New 2027-01-02.** `#21260`, `#21261`, `#21247`, `#21248` all PR open unmerged: follow-up overflow after a recovered answer ends the run; a vision continuation after a limit/overflow drops the user's images; auto-verification hits a slice-bounds panic after interjection and compaction; synthetic compaction tool calls were matched by name `"summary"`. A long/vision agent row records the Ollama version and the recovery path; pin 0.40.6 predates all four. | Ollama version + interjection/compaction/vision path + image presence + retry count |
| `ollama_modelfile_triple_quote_escape` | **New 2027-01-02.** `#21257` PR open unmerged: triple-quoted Modelfile values ended early at a literal triple quote followed by whitespace; `\"\"\"` escape and round-trip added. A Modelfile round-trip row records the Ollama version; pin 0.40.6 predates. | Ollama version + Modelfile form |

## block 2 - comfyui

Text ready to lift into `DECLARATION-TEMPLATE.md` section 1d/6 (not yet in it):

**2027-01-02 - no release; `v0.50.0` unchanged (created 12-22T20:09:13Z, published
12-23T23:44:35Z, 5 assets); zero commits in the window and 5 items (all open, none merged).**
Main head `756a14f758` (01-02T00:36:06Z, `#18809` portable cu135 + python 3.14, torchaudio
removed) is the only 01-02 commit and is before the window. Readbacks:

- **`#18817`** (PR, **open, unmerged**, 1 file `requirements.txt` +1/-1) - **exclude PyAV
  19.2.0, it breaks MP3 encoding**. PyAV 19.2.0 (released 2027-01-01) fails with
  `MemoryError: [Errno 12] Cannot allocate memory: 'avcodec_send_frame()'` when the MP3
  encoder (`libmp3lame`) is flushed at higher bitrates: stereo 44.1/48 kHz at 192 and
  320 kbit/s always failed, 64/96 kbit/s worked; `audio_input_to_mp3` uses 320 kbit/s. WAV,
  AAC and H.264 unaffected; 19.1.0 works. Likely cause: FFmpeg build of 19.2.0 uses FLAME
  as its MP3 library (pyav-ffmpeg#284) needing a bigger flush buffer (flame#7). New installs
  resolve 19.2.0 from `requirements.txt` `av>=17.1.0`; three tests in
  `tests-unit/comfy_api_nodes_test/audio_conversions_test.py` fail on master and PRs. The
  PR excludes only 19.2.0. **Audio/MP3 covariate for ACE Music/audio nodes; VOID on a fresh
  install resolving av 19.2.0 until merged.**
- **`#18816`** (issue, **open**, 0 comments) - **FastTokenizer truncation TypeError** report
  is malformed: the title ends with a literal `is:issue` and the body is the unfilled
  template repeating `TypeError: FastTokenizer.__call__() got an unexpected keyword
  argument 'truncation'` in every field (no model, version, stack trace or steps). Only the
  error string is carried; it is not evidence of a confirmed ComfyUI tokenizer defect.
- **`#18819`** (issue, **open**, feature request) - validate models and their python
  dependencies separately: with the models folder on a network share, a model not installed
  locally does not pull its scripts; proposal is to flag the model as not installed and
  install only the scripts when the file size already matches.
- **`#18815`** (PR, **open, unmerged**, 2 new files +588/-0:
  `comfy_api_nodes/apis/videorebirth.py`, `comfy_api_nodes/nodes_videorebirth.py`) -
  **`[Partner Nodes] feat(VideoRebirth): add Bach 1.0 Pro nodes`**; body is the API node
  checklist only, no prose description or model/VRAM numbers; a hosted partner/API node
  path, not a local engine item.
- Scan-only #18818 (open PR, docs SeedVR2 still-image batching tooltip, +1/-1).
- **No CUDA/12 GB item; image track remains gated on port 8006; no bump.**

Fields (would join section 6):

| Field | Why it exists | Readback |
|---|---|---|
| `comfyui_pyav_19_2_0_mp3` | **New 2027-01-02.** `#18817` PR open unmerged: PyAV 19.2.0 (released 2027-01-01) raises `MemoryError: [Errno 12] ... 'avcodec_send_frame()'` on MP3 encode at 192/320 kbit/s (`audio_input_to_mp3` uses 320); WAV/AAC/H.264 unaffected; 19.1.0 works; `requirements.txt` `av>=17.1.0` resolves 19.2.0 on a fresh install. An audio/MP3 row records the `av` version and VOID until `av != 19.2.0`. | ComfyUI build + PyAV version + MP3 bitrate |
| `comfyui_fasttokenizer_truncation_report` | **New 2027-01-02.** `#18816` open issue with the unfilled template and `is:issue` in the title: `TypeError: FastTokenizer.__call__() got an unexpected keyword argument 'truncation'`; no reproduction, model or version. Recorded as an unverified report, not a defect. | none - do not cite as a ComfyUI defect without a stack/build |
| `comfyui_partner_node_videorebirth` | **New 2027-01-02.** `#18815` PR open unmerged: `VideoRebirth` Bach 1.0 Pro partner nodes in `comfy_api_nodes/apis/videorebirth.py` and `nodes_videorebirth.py` (+588); hosted API node, not a local engine path. | ComfyUI build + API node availability |

## block 3 - colibri

Text ready to lift beside the gated Colibri probe (Colibri has no section of its own):

**2027-01-02 - `v2.5.0` unchanged (created 12-28T11:34:12Z, published 12-28T15:20:13Z, 95
assets); 0 commits; 2 items (both UI/gateway PRs, both open, unmerged); no engine item in
this window.** Main head `250de8cee0` (12-28T11:32:59Z). Readbacks:

- **`#3727`** (PR, **open, unmerged**, `ui/server.py` +21/-13,
  `c/tests/test_ui_cross_site_post.py` +38) - **a refused POST keeps its 403 with a body**.
  Origin and Host refusals, and the page-only refusals of `/agents`, `/models` and `/app`,
  answered 403 with the request's body unread; closing with bytes unread resets the
  connection, and on Windows `test_ui_cross_site_post` failed 4 of 13 runs on `dev`
  (`ConnectionAbortedError`, WinError 10053). `8b2ad288` had fixed `/doc/extract` by reading
  a small body first; now one helper covers all these refusals. A body over 1 MiB or of
  unclear length stays unread, so a client sending one can still lose the 403. Author's
  validation: 200 kB POST bodies to each refused route expect only 403s (all pass with the
  fix); 15 Windows runs pass; 236 `test_ui_*.py` tests pass (31 skipped).
- **`#3726`** (PR, **open, unmerged**, `ui/index.html` +7/-2,
  `c/tests/test_ui_markdown_lists_tables.py` +80) - **UI markdown lists**: `mdBlock` in
  `ui/index.html` restarted a numbered list at 1 after a blank line/nested list/wrapped
  line/code block (`1. a`, `2. b`, `3. c` with blank lines read 1, 1, 1) and split a table
  cell at an escaped pipe (`| a \| b | or |` became three cells); a pipe after an odd run
  of backslashes is now text, after an even run still ends the cell; `<ol start="N">` is
  emitted for a resumed list. Old dashboard had both rules (#2384, #2366). Not covered:
  nested lists still separate, all-`1.` lists still 1, 1, 1. Author's validation: new node
  test fails on `dev` and passes with the fix; 240 `test_ui_*.py` tests pass (31 skipped);
  generated HTML checked, not a browser.
- **`#3725`** (`hy4: Hy4.1-flash ISTA GGUFs, and the DFly2.1 drafter (schema 2) on the CUDA
  chain`) is still the newest engine PR, open, 10 commits / 23 files (+3981/-264) - no
  engine item in the 01-02 window.
- **No release since v2.5.0; nothing changes the gated probe plan** (not installed, 0 B
  downloaded, unsigned installers, gated on Kevin).

Fields (would join section 6):

| Field | Why it exists | Readback |
|---|---|---|
| `colibri_ui_refused_post_403_body` | **New 2027-01-02.** `#3727` PR open unmerged: 403 refusals for Origin/Host and `/agents`, `/models`, `/app` close with the request body unread; on Windows the client can lose the 403 (`ConnectionAbortedError` WinError 10053, 4/13 runs). Bodies up to 1 MiB are read before refusing; over 1 MiB or unclear length still unread. A UI HTTP-status test on v2.5.0 names the Colibri version and body size; VOID for refused-POST 403 checks until merged. | Colibri version/build + request route + body size + OS |
| `colibri_ui_markdown_lists_pipes` | **New 2027-01-02.** `#3726` PR open unmerged: chat page `mdBlock` (`ui/index.html`) restarts numbered lists at 1 at breaks and splits a table cell at an escaped pipe (`\|`); odd/even backslash runs distinguished, `<ol start="N">` added. A UI markdown row on v2.5.0 records the Colibri version; VOID for numbered-list/escaped-pipe fidelity until merged. | Colibri version/build + markdown input |

## VOID boundaries (proposed section 12 rows; not yet in the template)

| Boundary | State | Readback |
|---|---|---|
| **Ollama streamed tool call split on a chunk boundary (Laguna models)** | **VOID for tool-call fidelity until `#21256`** | `#21255` open issue, `#21256` open PR: a non-final chunk ending with `<` after `<tool_call>` flushes the markup into plain text and drops the call. Pin 0.40.6 predates. | Ollama version + parser + chunk boundary |
| **Ollama malformed tool-call retry count / loop audit** | **expects 3 requests (2 corrections), with no transient retries, only after `#21259`** | `#21259` open PR: parse errors previously entered the transient HTTP 500 retry path (three extra resends); third failure now reaches the caller. Pin 0.40.6 predates. | Ollama version + request count + retry events |
| **Ollama follow-up after context recovery / compaction** | **VOID for long agent runs until `#21260`, `#21247`, `#21248`** | `#21260`: a follow-up overflow ended the run after a recovered answer; `#21247`: `recoverContext` slice-bounds panic after interjection and compaction; `#21248`: synthetic compaction tool calls matched by name `summary`, leaving orphaned tool results. Pin 0.40.6 predates. | Ollama version + interjection/compaction path + recovery count |
| **Ollama vision continuation after a limit or overflow** | **VOID for image fidelity until `#21261`** | `#21261` open PR: continuation request contained the question but neither image after a length limit / context overflow after a tool round; earlier images and tool calls stay out of the replay. Pin 0.40.6 predates. | Ollama version + images present in continuation |
| **ComfyUI MP3 encoding on a fresh install resolving PyAV 19.2.0** | **VOID until `#18817` or `av != 19.2.0`** | `#18817` open PR: PyAV 19.2.0 `MemoryError` at 192/320 kbit/s (`audio_input_to_mp3` 320); WAV/AAC/H.264 unaffected; 19.1.0 works; `av>=17.1.0` resolves 19.2.0. | ComfyUI build + `av` version + bitrate |
| **ComfyUI FastTokenizer `truncation` TypeError as a defect** | **unverified report, not a VOID source** | `#18816` open issue: unfilled template body, `is:issue` in title, no model/version/stack. | build + stack trace required |
| **Colibri refused POST (Origin/Host, `/agents`, `/models`, `/app`) with a small body** | **VOID for 403 delivery on v2.5.0 until `#3727`** | `#3727` open PR: 403 returned with body unread -> Windows client can lose the answer (WinError 10053, 4/13 runs); bodies > 1 MiB or unclear length still unread. | Colibri version + route + body size + OS |
| **Colibri UI markdown numbered lists / escaped pipes** | **VOID for rendering fidelity on v2.5.0 until `#3726`** | `#3726` open PR: numbered lists restart at 1 and escaped pipes split table cells; nested lists and all-`1.` lists not covered. | Colibri version + markdown input |

## Copy-paste block delta (proposed section 11; not yet in the template)

- `ollama_release: "v0.40.26"` (unchanged since 2026-12-24T04:43:37Z, 16 assets; claim-time
  refresh 2027-01-02 17:00Z: no newer release; pin 0.40.6; host 0.40.22; readbacks `#21255`/
  `#21256`, `#21259`, `#21260`, `#21261`, `#21247`, `#21248`, `#21257` - all open/unmerged).
- `comfyui_release: "v0.50.0"` (published 2026-12-23T23:44:35Z, 5 assets; `#18817` open PR
  exclude PyAV 19.2.0 for MP3, `#18816` open malformed FastTokenizer report, `#18819` open
  feature request, `#18815` open VideoRebirth partner-node PR).
- `colibri_release: "v2.5.0"` (published 2026-12-28T15:20:13Z, 95 assets; `#3727` open PR
  refused-POST 403 body, `#3726` open PR UI markdown lists/tables; `#3725` open Hy4.1 engine
  PR unchanged).

## What was NOT done, and why

- **`DECLARATION-TEMPLATE.md` was not edited**: the row's declared files are
  `tools/gate-ollama-comfyui-colibri-0102.py` and this evidence file; the template is
  outside the declaration, and the merge check blocks any path the row never declared. The
  blocks above are the exact text to lift into sections 1c/1d/6/11/12 if the manager queues
  that edit; nothing in the template is stale from this row's point of view.
- **No download (0 B), no install, no engine start, no benchmark, no Ollama run.** The only
  local command run against an installed binary was `ollama --version` (read-only, reports
  0.40.22 - the host binary, not the 0.40.6 pin).
- **`scripts/plan-status.ps1` was not run**: the script is absent from this worktree and
  from `C:/Users/kevin/local-llm-lab/scripts/` (only `register-harvest-task.ps1` is there,
  and no `plan-status*` file is under `tools/`), as the 12-31 and 01-02 rows also recorded.
  `logs/plan-state.db` was untouched. The one-line result is in the turn note and in this
  file.

## Check run after the last edit

```
$ python tools/gate-ollama-comfyui-colibri-0102.py
gate: OK - Ollama, ComfyUI and Colibri 01-02 blocks recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 375 markdown file(s) under C:\Users\kevin\local-llm-lab-work\ollama-comfyui-colibri-declaration-edits-0102
check-docs: 76 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

Base before the edits: `python tools/gate-ollama-comfyui-colibri-0102.py` exited 1
(`gate: FAIL - docs/evidence/ollama-comfyui-colibri-declaration-edits-0102.md is missing`);
`python tools/check-docs.py --root .` exited 0.

## Limitations

- All states are as read at **2027-01-02 17:00-17:05Z UTC**; anything merged, closed or
  released after that time is not reflected. The scan's counts (Ollama 0 commits/12 items,
  ComfyUI 0 commits/5 items, Colibri 0 commits/2 items) are the 09:05-14:40Z window; claim
  time shows the same zero commits in the window and the two Ollama 06:26Z commits before
  it.
- Nothing here was measured on this box: every rate, symptom and file count is from the
  issue/PR bodies, PR file lists and release metadata read over the GitHub API, not a local
  run.
- The Ollama host binary (0.40.22) is not the declared 0.40.6 pin and was not exercised.
- `#18816` carries only the error string: it cannot be turned into a test target until a
  real report with a build and stack exists.
