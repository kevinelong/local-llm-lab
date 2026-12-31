# Evidence: ollama-comfyui-colibri-blocks-updated-1231

Date: 2026-12-31. Source: `NEWS-2026-12-31.md` sections 3 (Ollama), 4 (ComfyUI), 5 (Colibri)
and section 14 shortlist item 5. Edit/readback only: **no download, no install, no engine
started, no run**. Claim-time refresh: live GitHub API reads on **2026-12-31 between 20:00Z
and 20:05Z UTC** (`repos/ollama/ollama`, `repos/Comfy-Org/ComfyUI`, `repos/JustVugg/colibri`:
releases, issues/PRs, PR merge state, commits), plus the host `ollama --version`.

## What changed

- `docs/evidence/ollama-comfyui-colibri-blocks-updated-1231.md` (this file) is new. It records
  the three blocks (**Ollama**, **ComfyUI**, **Colibri**) with the 12-31 items, each with its
  state at claim time and its readback, against the pins (Ollama release 0.40.26 / lab pin
  0.40.6; ComfyUI v0.50.0; Colibri v2.5.0).
- `tools/gate-ollama-comfyui-colibri-1231.py` strengthened from the base stub (which checked
  only the 14-token list) to the task gate: it now also requires the release pins, the 12-31
  item numbers and states, the claim-time section, the host-version note and the no-download
  statement.
- **`DECLARATION-TEMPLATE.md` was NOT edited.** This row's declared files are the gate and
  this evidence file only, and `DECLARATION-TEMPLATE.md` is outside the declaration, so the
  blocks below carry the exact text a template-edit row would lift into section 1c (Ollama),
  section 1d (ComfyUI), section 6 (determinism/readback fields), section 11 (copy-paste
  block) and section 12 (VOID boundaries). No existing template block was changed or
  contradicted.

## Claim-time refresh (live, 2026-12-31 20:00-20:05Z UTC)

### Releases: all three unchanged, pins stand

| repo | newest release | published_at | created_at | prerelease | assets | previous |
|---|---|---|---|---|---|---|
| `ollama/ollama` | **v0.40.26** | 2026-12-24T04:43:37Z | 2026-12-24T04:00:55Z | false | - | v0.40.25 (12-19T09:09:59Z) |
| `Comfy-Org/ComfyUI` | **v0.50.0** | 2026-12-23T23:44:35Z | 2026-12-22T20:09:13Z | false | 5 | v0.49.0 (12-15T01:20:26Z) |
| `JustVugg/colibri` | **v2.5.0** | 2026-12-28T15:20:13Z | 2026-12-28T11:34:12Z | false | 95 | v2.4.0 (12-06T22:21:28Z) |

No newer release on any of the three at claim time, so every pin from the scan stands:
Ollama release **0.40.26** (changelog `v0.40.25...v0.40.26`, llama.cpp pin recorded 12-24 as
**b13665**), lab installed pin **0.40.6**, ComfyUI **v0.50.0**, Colibri **v2.5.0**.

Host readback at claim time: `ollama --version` on this Windows box reports **0.40.22**
(`C:\Users\kevin\AppData\Local\Programs\Ollama\ollama.exe`). That is the auto-updated host
binary, **not** the declared 0.40.6 lab pin, and is recorded here so the two numbers are not
conflated.

Main-branch heads at claim time (context only, not a release):
- Ollama: `313a585ec0` (2026-12-31T19:54:35Z, `app/ui: accept folder-wide edit approvals in file
  tools (#21121)`) - past the 06:30Z scan window, so the scan's "13 commits, 46 items" is the
  scan window, not the day.
- ComfyUI: `507b58302b` (2026-12-31T09:47:44Z, `Update PyTorch installation commands for CUDA
  and ROCm (#18784)`).
- Colibri: `250de8cee0` (2026-12-28T11:32:59Z, merge of `#3644`) - **0 commits in the 12-31
  window**, unchanged.

### Ollama items at claim time

| item | kind | state | merged_at | updated_at (UTC) | title |
|---|---|---|---|---|---|
| **#21145** | issue | **open** | - | 2026-12-31T03:50:55Z | llm: enable GPU backend sampling per request to avoid copying full-vocab logits to CPU |
| **#21149** | issue | **open** | - | 2026-12-31T09:16:24Z | Model load is aborted when the first client disconnects, even if another client waits for the same model |
| **#21151** | PR | **open** | - | 2026-12-31T10:21:09Z | server: keep loading a model while another request waits for it |
| **#21122** | issue | **open** | - | 2026-12-30T21:25:58Z | Truncated tool call (max_tokens / num_predict) returns HTTP 500 "llama-server returned invalid tool call arguments" instead of finish_reason "length" |
| **#21124** | PR | **open** | - | 2026-12-31T00:19:35Z | server: drop incomplete tool calls at token limit on OpenAI endpoints |
| **#21119** | PR | **open** | - | 2026-12-30T15:08:34Z | llm: allow keeping the vision projector on CPU per model |
| **#21130** | PR | **open** | - | 2026-12-31T14:39:31Z | renderers: only treat standalone /think tokens as thinking toggles |
| **#21127** | PR | **closed, unmerged** | null | 2026-12-31T01:08:06Z | model/parsers: advance DeepSeek V4.1 parser past invalid tool call blocks |

Readback detail (bodies read at claim time):

- **#21145** (open issue; implementation lives in PR **#20527**, `llm: enable per-request
  backend sampling on GPU llama-server runners`, also **open, unmerged**): regular generation
  on GPU runners copies the full-vocabulary logits to the host and samples on CPU every decode
  step (~151k vocab x 4 B x active slots for Qwen3). Proposal: enable GPU `backend_sampling`
  per request when `len(s.gpus) > 0 && s.options.NumGPU != 0` and the request uses no
  incompatible feature (grammar / JSON schema / `response_format`, llama-server tool-call
  grammars, pre-sampling `logprobs`). Per-request rather than a CLI flag so grammar/tool-call
  requests are neither rejected nor warned, CPU-only runners are unchanged, and both
  `/completion` and `/v1/chat/completions` are covered. Author's A/B (`ollama serve`, 1x RTX
  PRO 5000 72 GB Blackwell, `qwen3:8b` Q4_K_M, `num_ctx=4096`, `num_predict=128`, 3 rounds):
  +4.7 % at `OLLAMA_NUM_PARALLEL=4, repeat_penalty=1.0` up to **+107.7 % (2.08x)** at
  `OLLAMA_NUM_PARALLEL=16, repeat_penalty=1.1`. Not merged; our Ollama rows are CPU/CLI, so
  unaffected.
- **#21149** (open issue) + **#21151** (open PR, `Fixes #21149`): the model load was tied to
  the request that started it, so a disconnecting first client aborted the load while a second
  client waited for the same model. Measured by the reporter (`gpt-oss:20b`, RTX 3090, model
  file in page cache; client B asks 1 s after A; two runs each): A stays **3.1 / 3.1 s**
  against A leaves **5.7 / 5.7 s (+84 %)**. #21151 tracks requests with a live context and
  cancels a load only once none can use the runner; `mismatchReason` is split out of
  `needsReload`; `pendingReqCh` order unchanged. Not merged. Relevant only if a scan shells
  into Ollama while a load is in progress; no rate row here.
- **#21122** (open issue) + **#21124** (open PR, `Part of #21122`): when generation hits
  `max_tokens` (OpenAI API) or `num_predict` (native API) mid tool call, a model without a
  native Ollama parser returns HTTP 500 `llama-server returned invalid tool call arguments for
  "bash": unexpected end of JSON input` (non-streaming), an error chunk (streaming), or
  `{"error": ...}` (native `/api/chat`) instead of `finish_reason: "length"`; a model with a
  native parser (`qwen3.5:9b`) behaves correctly. Root cause in #21124: `llm/llama_server.go`
  already drops unfinished tool calls at `DoneReasonLength` when `req.DropIncompleteToolCalls`
  is true, but `server/routes.go` `handleNativeChat` only enabled it for Anthropic requests;
  #21124 adds `openAIRequestKey{}` and `IsOpenAIRequest`. **Pin 0.40.6 predates both** - this
  is the tool-call + cap class of our own battery (`max_tokens 2048` on the 30/30 run): a
  truncated answer reads as a transport error, not a length stop.
- **#21119** (open PR) addresses **#21108** (open issue, 0.40.26: large-context model with a
  DFlash draft spills to CPU, 46/53 layers, ~5x slower, while the vision projector stays on
  the GPU): `PARAMETER mmproj_offload false` in a Modelfile or
  `"options": {"mmproj_offload": false}` keeps a supported vision projector on CPU, trading
  image speed for text/draft VRAM; with the reported 1638 MiB projector the default 2662 MiB
  target applies before opting out and no projector padding after; the GPU fit reservation is
  skipped when `LLAMA_ARG_MMPROJ_OFFLOAD=0`; draft estimate, default margin and Gemma 3n
  safeguard stay; `LLAMA_ARG_FIT_TARGET=512` remains a separate server-wide override. Not
  merged.
- **#21130** (open PR) fixes **#21056** (open issue): `resolveThinking` and `stripThinkToggles`
  matched `/think` and `/no_think` as **substrings anywhere** in user/system content, so a path
  like `src/thinking/plan.py` was mangled to `srcing/plan.py` and thinking was enabled despite
  `think:false` (nemotron-3-nano). The fix requires a standalone whitespace-delimited token;
  paths, `</think>` tags and other substrings are preserved; "Hello /no_think" still works.
  Not merged.
- **#21127**: closed **unmerged** (0 fix) - no parser recovery for DeepSeek V4.1 invalid tool
  call blocks to rely on.
- Also open/created (scan detail, not individually re-read except by number/state above):
  #21161 recent update crashing (no detail), #21128 `replicate_per_gpu`, #21141 agent approvals
  relative paths, #21160 ignore hidden dirs in skill folders, #21159 keep tool param order in
  Responses, #21155 laguna string args newlines, #21154 functiongemma nested params, app PRs
  #21138/#21137/#21133/#21132/#21131.
- **No release; no CUDA-side item for our 12 GB card; no bump.**

### ComfyUI items at claim time

| item | kind | state | merged_at | updated_at (UTC) | title |
|---|---|---|---|---|---|
| **#18770** | PR | **closed, merged** | **2026-12-31T09:24:31Z** | 2026-12-31T09:24:37Z | [Partner Nodes] feat(Qwen): add Qwen-Image 3.5 |
| **#18769** | issue | **open** | - | 2026-12-31T00:42:22Z | [Windows ROCm][gfx1151] Wan2.2 5B sampling followed by GPU timeout (0x117) with DynamicVRAM enabled |
| **#18786** | issue | **open** | - | 2026-12-31T11:18:51Z | Generic 3D VAE decode can retry with a tile larger than the memory available after reload |
| **#18787** | PR | **open** | - | 2026-12-31T11:39:49Z | Size 3D VAE decode retries using free memory after reload |

Readback detail (bodies read at claim time):

- **#18770 merged 2026-12-31T09:24:31Z** (merge commit `d23ff2d42f`, `[Partner Nodes] feat(Qwen):
  add Qwen-Image 3.5 (#18770)`; base `master`, head `9d0b88594f`, 6 commits, 3 files,
  +135/-29). Body: adds `qwen-image-3.5` as a model option to the **`Qwen Image 3 Text to
  Image`** and **`Qwen Image 3 Edit`** nodes; the 3.0 options and saved workflows are
  unchanged. T2I: `background` `auto` or `transparent`. Edit: up to **10 reference images** and
  a `mode`: `standard`, `consistent` (tries to keep everything outside the requested edit
  unchanged) or `transparent`. Also marks `Hy3D: 3D Texture Edit` and `Hy3D: Model to UV`
  **deprecated** (saved workflows still load). **Main-only**: v0.50.0 was published
  12-23T23:44:35Z and #18770 merged 12-31, so v0.50.0 itself does not carry the node; a
  Qwen-Image 3.5 row needs a build after the merge **and** the model staged - **not
  downloaded here** (a new model acquisition, gated; image track still gated on port 8006).
- **#18769** (open issue): Windows + ROCm gfx1151 + Wan2.2 TI2V 5B FP16 (UMT5 XXL FP8,
  Wan2.2 VAE, 1280x704, 361 frames, batch 1, 24 fps; 20 steps, CFG 5, uni_pc, simple,
  denoise 1) with **DynamicVRAM enabled** -> screen went black, WATCHDOG dump about 4 min
  after the sampler started, header 0x117, parameter 2 `amdkmdag.sys+0x1c1900`; shorter
  241-frame job completed. **ROCm-only, not our sm_120**; reporter calls it an incident
  report, not a verified mechanism.
- **#18786** (open issue) + **#18787** (open PR): generic 3D VAE decode can retry with a tile
  larger than the memory available after reload; #18787 sizes 3D VAE decode retries using free
  memory after reload. Not merged.
- Other in-window items (scan detail): #18788 PyTorch memory closest-point mesh, #18773 LoKr
  Conv1d/3d weight layout round-trip, #18775 LTX-2 audio, #18777 ImageInvert mask (merged
  `efec4b05cd`), #18778 date tokens in filename, #18774 closed, #18776 Kandinsky3D request;
  main also carries `#18740` (Quiver/Google nodes to Comfy Router, `986ebad894`) and `#18784`
  (PyTorch install commands for CUDA/ROCm, merged 09:47:45Z, `507b58302b`).
- **v0.50.0 unchanged** (12-23T23:44:35Z, 5 assets). **No CUDA/12 GB item; the image covariate
  list does not grow; no bump.**

### Colibri items at claim time

| item | kind | state | merged_at | updated_at (UTC) | title |
|---|---|---|---|---|---|
| **#3689** | PR | **open, unmerged** | null | 2026-12-30T22:59:28Z | feat(muse-glimmer): Meta Muse Glimmer 1.5 30B engine (CPU baseline + CUDA chain + vision + DFlash-2 scaffolding) |
| **#3687** | PR | **closed, merged** | 2026-12-31T10:59:10Z | 2026-12-31T10:59:10Z | nemochonk cuda: grid-type experts on tensor cores from registers, decode on two streams |
| **#3695** | PR | **open** | - | 2026-12-31T10:44:03Z | gateway: `COLI_THINK_LOOP=1` ends a reasoning block that repeats itself |
| **#3694** | PR | **open** | - | 2026-12-31T10:43:02Z | gateway: Mistral 5 Nano's thinking budget closes with `[/THINK]` |

Readback detail (body read at claim time):

- **#3689 open, unmerged** (`merged_at: null`; head `0ecf392675`, 48 commits, 56 files,
  +5803/-65; `Closes #3526`, and #3526 itself is still **open** - "[Feature]: Support Meta Muse
  Glimmer 1.5 30B (muse-glimmer architecture)"). Summary from the body: **CPU text engine** -
  52-layer dense, GQA 32/2, SWA-2048 ring KV on 3/4 layers, gated attention, QK-norm, softcap
  logits (scale-then-tanh, llama.cpp/vLLM parity); `coli import` GGUF support; ATEM tool-call
  parser; **CUDA chain** `COLI_CUDA_CHAIN` with runtime geometry guard (M2); ROCm/HIP via the
  shared backend; vision tower mmproj with `MG_MAX_IMAGE_TOKENS` cap (refuse-not-truncate);
  **DFlash-2** GGUF drafter importer (`c/tools/muse_glimmer_dflash_import.py`) with tap
  scaffolding and an `MG_DFLASH` knob, GPU runtime documented as a planned follow-up; docs and
  tests. This would give Colibri a **second architecture beyond Qwen** on its CUDA chain;
  unmerged and unreleased, so a future probe would need a source build at least for this
  branch (and the Muse Glimmer model, gated).
- **#3687 closed at the scan, now recorded merged** 2026-12-31T10:59:10Z (nemochonk CUDA
  grid-type experts on tensor cores from registers, decode on two streams).
- **#3695** (`COLI_THINK_LOOP=1`), **#3694** (Mistral 5 Nano thinking budget), plus scan-only
  #3696 NC_PROMOTE 64 on V100, #3698 nemochonk MXFP4 CPU int8, #3697 nemochonk Mistral 5
  Flash 422B, #3693 `coli tune` mirrored drives, #3685 SYCL two-card expert decode Qwen4 GGUF,
  #3684 make VK=1 shaders bug, #3686 make install Vulkan shaders, #3690 docs Qwen tool calls
  in chat text.
- **v2.5.0 unchanged** (12-28T15:20:13Z, 95 assets, 0 commits in window). **No release since
  v2.5.0; nothing changes the gated probe plan.**

## Block 1 - Ollama (12-31 items, recorded; block text for section 1c/6)

Text (not yet in `DECLARATION-TEMPLATE.md`; see "What changed"):

**2026-12-31 - `v0.40.26` unchanged since 12-24; installed pin stays `0.40.6`; 13 commits and
46 items in the scan window.** Claim-time refresh: newest release still **v0.40.26**
(2026-12-24T04:43:37Z), no bump. Host `ollama --version` at claim time read **0.40.22** (host
binary, not the pin). Readbacks and states at claim time (all still open except #21127):

- **`#21145`** (issue, **open**; implementation PR **`#20527` open, unmerged**) - GPU backend
  sampling per request: regular GPU generation copies full-vocab logits to host and samples on
  CPU every step; enable llama-server `backend_sampling` per request on GPU runners
  (`len(s.gpus)>0 && NumGPU!=0`) except grammar/JSON schema/`response_format`/tool-call
  grammars/pre-sampling logprobs; author A/B on RTX PRO 5000 / `qwen3:8b` Q4_K_M: +4.7 % to
  **+107.7 %** (2.08x at `OLLAMA_NUM_PARALLEL=16`, `repeat_penalty=1.1`). Our Ollama rows are
  CPU/CLI, unaffected. A GPU-backed Ollama row is not comparable across the merge.
- **`#21149`** (issue, **open**) + **`#21151`** (PR, **open**, fixes it) - model load aborted
  when the first client disconnects even if another client waits: `gpt-oss:20b` RTX 3090
  measured 3.1 s vs **5.7 s (+84 %)** for client B when A leaves; scheduler tracks requests
  with a live context and cancels the load only when none can use the runner. A load-latency
  row with a second waiting client is VOID until merged.
- **`#21122`** (issue, **open**) + **`#21124`** (PR, **open**) - truncated tool call
  (`max_tokens`/`num_predict`) returns **HTTP 500 "llama-server returned invalid tool call
  arguments"** instead of `finish_reason: "length"` on the GGUF template path (no native
  Ollama parser); streaming gets an error chunk and `/api/chat` `{"error": ...}`. Root cause:
  `DropIncompleteToolCalls` was enabled only for Anthropic requests in `handleNativeChat`.
  **Pin 0.40.6 predates both**; the tool-call + cap class of our battery (a truncated answer
  reads as a transport error, not a length stop).
- **`#21119`** (PR, **open**, addresses **`#21108`** open) - `mmproj_offload false` per model
  (`PARAMETER` in a Modelfile or `options`): keeps the vision projector on CPU; addresses
  0.40.26 large-context + DFlash draft spilling to CPU (46/53 layers, ~5x slower) with the
  projector on GPU; 1638 MiB projector example, 2662 MiB default target before opting out, no
  projector padding after; `LLAMA_ARG_FIT_TARGET=512` stays separate. Not merged.
- **`#21130`** (PR, **open**, fixes **`#21056`** open) - standalone `/think` tokens only:
  `/think` and `/no_think` were matched as substrings anywhere, mangling
  `src/thinking/plan.py` to `srcing/plan.py` and enabling thinking despite `think:false`;
  whitespace-delimited tokens required; paths and `</think>` preserved. Not merged.
- **`#21127`** closed **unmerged** (DeepSeek V4.1 parser past invalid tool call blocks) - no
  fix to rely on. Other items: #21161 (crash, no detail), #21128, #21141, #21160, #21159,
  #21155, #21154, #21138/#21137/#21133/#21132/#21131 (app).
- **Applicability: no bump, no run.** None of the 12-31 items changes a recorded row; the
  tool-call/cap finding joins the tool-call block; two-argument tool-call assertion remains
  the instrument.

Fields (would join section 6):

| Field | Why it exists | Readback |
|---|---|---|
| `ollama_gpu_backend_sampling` | **New 2026-12-31.** `#21145` issue open, implementation `#20527` PR open: per-request GPU backend sampling for GPU runners excludes grammar/JSON/`response_format`/tool grammars/pre-sampling logprobs; CPU runners unchanged; author +4.7 % to +107.7 % (RTX PRO 5000, qwen3:8b). A GPU Ollama timing row names the pin and whether backend sampling is in its build. | Ollama version + runner GPU/NumGPU + request features (grammar/tools/logprobs) |
| `ollama_load_aborted_client_disconnect` | **New 2026-12-31.** `#21149` issue open + `#21151` PR open: first client disconnect aborts the model load while another client waits (+84 %, 3.1 -> 5.7 s, gpt-oss:20b RTX 3090). A load-latency row with a waiting second client is VOID until merged; single-client rows unaffected. | concurrent-client setup + Ollama version |
| `ollama_truncated_tool_call_http500` | **New 2026-12-31.** `#21122` issue open + `#21124` PR open: a tool call truncated at `max_tokens`/`num_predict` returns HTTP 500 "invalid tool call arguments" (stream error chunk / `/api/chat` error) instead of `finish_reason: "length"` on the GGUF template path without a native parser. Pin 0.40.6 predates both; a capped tool-call row records whether it got length or a transport error. | Ollama version + model parser + `max_tokens`/`num_predict` + finish_reason or HTTP status |
| `ollama_mmproj_offload_false` | **New 2026-12-31.** `#21119` PR open (addresses `#21108` open, 0.40.26 DFlash draft spills 46/53 layers to CPU ~5x slower with the projector on GPU): `mmproj_offload false` keeps a supported vision projector on CPU per model and drops the projector fit reservation. A 0.40.26 large-context DFlash row with a vision projector declares `mmproj_offload` and is VOID for speed until merged. | Ollama version + `mmproj_offload` + draft + context |
| `ollama_standalone_think_tokens` | **New 2026-12-31.** `#21130` PR open fixes `#21056` open: `/think` and `/no_think` matched as substrings anywhere in user/system content (`src/thinking/plan.py` -> `srcing/plan.py`; thinking enabled despite `think:false`). A prompt containing a path or text with `/think` is not prompt-fidelity-comparable until merged; a row records whether content carried such a substring. | prompt content + Ollama version + `think` setting |

## Block 2 - ComfyUI (12-31 items, recorded; block text for section 1d/6)

Text (not yet in `DECLARATION-TEMPLATE.md`):

**2026-12-31 - no release; `v0.50.0` unchanged (12-23T23:44:35Z, 5 assets); 4 commits, 21
items; `#18770` merged 12-31T09:24:31Z as main-only.** Newest published release remains
**v0.50.0**; the 12-31 commits are on `master` only (`d23ff2d42f` Qwen-Image 3.5, `507b58302b`
PyTorch install commands). Readbacks at claim time:

- **`#18770`** PR **merged 2026-12-31T09:24:31Z** - **`[Partner Nodes] feat(Qwen): add
  Qwen-Image 3.5`**: adds `qwen-image-3.5` to the **`Qwen Image 3 Text to Image`** and
  **`Qwen Image 3 Edit`** nodes (3.0 options and saved workflows unchanged); T2I
  `background` `auto`/`transparent`; Edit up to **10 reference images** with `mode`
  `standard`/`consistent`/`transparent`; marks `Hy3D: 3D Texture Edit` and `Hy3D: Model to
  UV` deprecated (workflows still load). **Not in `v0.50.0`** - a Qwen-Image 3.5 row needs a
  build after the merge and the model staged (not downloaded; gated on 8006).
- **`#18769`** issue **open** - Windows + ROCm gfx1151 + Wan2.2 5B + DynamicVRAM: sampling
  then GPU timeout `0x117` in `amdkmdag.sys` (WATCHDOG dump ~4 min after sampler start,
  1280x704, 361 frames; a 241-frame job completed). **ROCm-only, not our sm_120**; an
  incident report, mechanism unverified.
- **`#18786`** issue **open** + **`#18787`** PR **open** - generic 3D VAE decode retry tile
  larger than memory available after reload; #18787 sizes retries using free memory after
  reload. Not merged.
- Also in window: #18788, #18773 LoKr Conv1d/3d round-trip, #18775 LTX-2 audio, #18777
  ImageInvert mask (merged), #18778 date tokens in filename, #18774 closed, #18776
  Kandinsky3D. **No CUDA/12 GB item; image covariate list does not grow; no bump.**

Fields (would join section 6):

| Field | Why it exists | Readback |
|---|---|---|
| `comfyui_qwen_image_35_node` | **New 2026-12-31.** `#18770` merged 12-31T09:24:31Z (main-only, not in `v0.50.0`): `qwen-image-3.5` option on the `Qwen Image 3 Text to Image` and `Qwen Image 3 Edit` partner nodes; T2I `background` auto/transparent; Edit up to 10 reference images with `mode` standard/consistent/transparent; Hy3D nodes deprecated. A Qwen-Image 3.5 row names a build with the merge and the staged model (gated). | ComfyUI build/commit + model present + node option |
| `comfyui_3d_vae_decode_retry_tile` | **New 2026-12-31.** `#18786` issue open + `#18787` PR open: generic 3D VAE decode can retry with a tile larger than memory available after reload; #18787 sizes the retry from free memory after reload. A 3D VAE decode row on a build without the PR declares the retry tile and free memory after reload. | ComfyUI build + free memory after reload + VAE path |
| `comfyui_wan22_rocm_gfx1151_timeout` | **New 2026-12-31.** `#18769` issue open: Windows + ROCm gfx1151 + Wan2.2 5B + DynamicVRAM -> GPU timeout 0x117 in `amdkmdag.sys`. AMD-only, not our sm_120; a ROCm gfx1151 Wan2.2 row is VOID for hangs until resolved. | OS + ROCm + GPU arch + dynamic VRAM + Wan2.2 settings |

## Block 3 - Colibri (12-31 items, recorded; block text for the Colibri probe gate)

Text (not yet in `DECLARATION-TEMPLATE.md`; Colibri has no section of its own - this block
belongs beside the gated Colibri probe):

**2026-12-31 - `v2.5.0` unchanged (12-28T15:20:13Z, 95 assets); 0 commits; 16 items; PR
`#3689` open - Meta Muse Glimmer 1.5 30B engine.** Main head `250de8cee0` (12-28). Readbacks
at claim time:

- **`#3689` PR open, unmerged** (`Closes #3526`, which is still open) - `feat(muse-glimmer):
  Meta Muse Glimmer 1.5 30B engine`: **52-layer dense**, GQA 32/2, **SWA-2048** ring KV on 3/4
  layers, gated attention, QK-norm, softcap logits (scale-then-tanh, llama.cpp/vLLM parity);
  `coli import` GGUF; ATEM tool-call parser; **CUDA chain** `COLI_CUDA_CHAIN` with runtime
  geometry guard; ROCm/HIP shared backend; vision tower mmproj with `MG_MAX_IMAGE_TOKENS`
  cap (refuse-not-truncate); **DFlash-2** GGUF drafter importer with tap scaffolding and an
  `MG_DFLASH` knob (GPU runtime planned follow-up); docs and tests. Would give Colibri a
  second architecture beyond Qwen on its CUDA chain; **unmerged and unreleased** - a probe
  needs a source build at least for this branch.
- **`#3687` merged 2026-12-31T10:59:10Z** (nemochonk CUDA grid-type experts on tensor cores
  from registers, decode on two streams) - closed at the scan, recorded merged at claim time.
- **`#3695`** PR open `COLI_THINK_LOOP=1` (ends a reasoning block that repeats itself),
  **`#3694`** PR open Mistral 5 Nano thinking budget closes with `[/THINK]`; scan-only #3696,
  #3698, #3697, #3693, #3685, #3684, #3686, #3690.
- **No release since v2.5.0; nothing changes the gated probe plan.** The Colibri v2.5.0
  evidence (12-29) stands: not installed, 0 B downloaded, unsigned installers, gated on
  Kevin's go-ahead.

## VOID boundaries (proposed section 12 rows; not yet in the template)

| Boundary | State | Readback |
|---|---|---|
| **Ollama 0.40.6 tool call truncated at `max_tokens`/`num_predict`** | **expect HTTP 500, not `finish_reason: length`** (until `#21122`/`#21124`) | `#21122` open issue, `#21124` open PR: GGUF template path without a native parser returns HTTP 500 "invalid tool call arguments" (stream error chunk; `/api/chat` error). Pin 0.40.6 predates both. | Ollama version + model parser + cap + finish_reason/HTTP status |
| **Ollama 0.40.26 large-context DFlash draft with vision projector** | **VOID for speed until `#21119`/`#21108`** | `#21108` open: DFlash draft spills 46/53 layers to CPU (~5x slower) while the projector stays on GPU; `#21119` open PR adds `mmproj_offload false`. | Ollama version + `mmproj_offload` + draft + context |
| **Ollama prompt carrying `/think` text or a path like `src/thinking/plan.py`** | **VOID for prompt fidelity until `#21130`/`#21056`** | `#21130` PR open fixes `#21056` open: `/think`/`/no_think` matched as substrings anywhere (mangled `src/thinking/plan.py`, enabled thinking despite `think:false`). | Ollama version + prompt content + `think` setting |
| **Ollama model-load latency with a waiting second client** | **VOID until `#21151`** | `#21149` open: first client disconnect aborts the load even with a client waiting (+84 %, 3.1 -> 5.7 s, gpt-oss:20b RTX 3090); `#21151` open PR fixes. Single-client rows unaffected. | concurrent-client setup + Ollama version |
| **ComfyUI Qwen-Image 3.5 partner node** | **needs a build after v0.50.0 (merge 12-31T09:24:31Z) and the model staged** | `#18770` merged main-only, not in v0.50.0; model not downloaded; image track gated on 8006. | ComfyUI commit/build + model present + node option |
| **ComfyUI 3D VAE decode retry tile** | **needs build with `#18787`** | `#18786` open issue, `#18787` open PR: retry tile may exceed memory after reload. | ComfyUI build + free memory after reload |
| **ComfyUI Wan2.2 5B on Windows ROCm gfx1151 + DynamicVRAM** | **VOID for hangs (AMD-only)** | `#18769` open: GPU timeout 0x117 in `amdkmdag.sys`; not our sm_120. | OS + ROCm + GPU arch + dynamic VRAM |
| **Colibri Muse Glimmer 1.5 30B engine** | **needs an unmerged-branch source build (`#3689`) and the model (gated)** | `#3689` open PR (52-layer dense, SWA-2048, CUDA chain, vision, DFlash-2 scaffolding), closes `#3526` (open); unreleased since v2.5.0. | Colibri commit/branch + build + model staged |

## Copy-paste block delta (proposed section 11; not yet in the template)

- `ollama_release: "v0.40.26"` (stable, unchanged since 12-24T04:43:37Z; claim-time refresh
  2026-12-31 20:01Z: no newer release; pin 0.40.6; host 0.40.22; readbacks `#21145`,
  `#21149`/`#21151`, `#21122`/`#21124`, `#21119`, `#21130`, `#21127` closed unmerged).
- `comfyui_release: "v0.50.0"` (published 12-23T23:44:35Z; `#18770` Qwen-Image 3.5 partner
  node merged 12-31T09:24:31Z, main-only; `#18769` open, ROCm-only; `#18786`/`#18787` open).
- `colibri_release: "v2.5.0"` (published 12-28T15:20:13Z, 95 assets; PR `#3689` Muse
  Glimmer 1.5 30B engine open, unmerged; `#3687` merged 12-31T10:59:10Z).

## What was NOT done, and why

- **`DECLARATION-TEMPLATE.md` was not edited**: the row's declared files are
  `tools/gate-ollama-comfyui-colibri-1231.py` and this evidence file; the template is outside
  the declaration, and the merge check blocks any path the row never declared. The three
  blocks above are the exact text to lift into sections 1c/1d/6/11/12 if the manager queues
  that edit; nothing in the template is stale from this row's point of view.
- **No download (0 B), no install, no engine start, no benchmark, no Ollama run.** The only
  local command run against an installed binary was `ollama --version` (read-only).
- **`scripts/plan-status.ps1` was not run**: the script is absent from this worktree and from
  `C:/Users/kevin/local-llm-lab/scripts/` (only `register-harvest-task.ps1` is there, and no
  `plan-status*` file is under `tools/` or `harness-lab/tools/`), as the 12-31 llama.cpp rows
  also recorded. `logs/plan-state.db` was untouched. The one-line result is in the turn note
  and in this file.

## Check run after the last edit

```
$ python tools/gate-ollama-comfyui-colibri-1231.py
gate: OK - Ollama, ComfyUI and Colibri blocks updated
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 360 markdown file(s) under C:\Users\kevin\local-llm-lab-work\ollama-comfyui-colibri-blocks-updated-1231
check-docs: 66 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

Base before the edits: `python tools/gate-ollama-comfyui-colibri-1231.py` exited 1
(`gate: FAIL - docs/evidence/ollama-comfyui-colibri-blocks-updated-1231.md is missing`);
`python tools/check-docs.py --root .` exited 0.

## Limitations

- All states are as read at **2026-12-31 20:00-20:05Z UTC**; anything merged, closed or
  released after that time is not reflected. The scan's counts (Ollama 13 commits/46 items,
  ComfyUI 4 commits/21 items, Colibri 0 commits/16 items) are the 06:30Z scan window, not the
  day; claim time already shows Ollama main four commits past it.
- Nothing here was measured on this box: every rate, size and symptom is from the issue/PR
  bodies and release metadata read over the GitHub API, not a local run.
- The Ollama host binary (0.40.22) is not the declared 0.40.6 pin and was not exercised.
