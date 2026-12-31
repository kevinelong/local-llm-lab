# Evidence: the-arxiv-and-harness-papers-1231

Date: 2026-12-31. Row: `docs/rows/the-arxiv-and-harness-papers-1231.json`.
Gate: `python tools/gate-arxiv-harness-1231.py`; repo gate: `python tools/check-docs.py --root .`.
Source: `NEWS-2026-12-31.md` sections 8 (arXiv), 10 (HN), 11 (Google Photos) and 14 item 6.
Edit/readback only: **no download, no install, no engine started, no run**. Claim-time readback
taken 2026-12-31 20:05-20:20Z UTC.

**Outcome: every cited arXiv id and HN item was read at its primary source, and the four Google
Photos sidecars were re-read. The five acceptance papers exist with the titles and claims the
scan gave, and the full abstracts supply the numbers below. Two records need corrections:
HN 51131794's points moved 63 -> 98 (24 top-level comments) between the scan read (~14:30Z) and
this readback (~20:08Z); and the Dory2.0 engine status is stale at claim time - llama.cpp
#32766 is an open draft PR (not an issue; pending #32765) and Strata #11173 was closed
`completed` at 2026-12-31T19:35:47Z, after the scan read it as open. A third nuance: on the
292 chart the 300/300 tool-calls and 0/0 foreign-script leaks belong to the two Muse Glimmer
configs, not to Qwen4 or Mistral 5 Nano. LastKV pairs with basalt #5659 (open, created
2026-12-31T14:24:53Z) as the scan said, and the linked batch-invariance paper (arXiv 2612.41668)
exists.**

## Readback method (2026-12-31 20:05-20:20Z UTC)

- arXiv: `https://export.arxiv.org/api/query?id_list=...` for **2612.47240, 2612.48743,
  2612.48839, 2612.47438, 2612.47719, 2612.47715, 2612.41668**; title, authors, published date,
  comment field and full abstract read from the Atom entry.
- Hacker News: `https://hn.algolia.com/api/v1/items/<id>` for **51130858, 51130214, 51131794**:
  title, created_at, points, url, author and the number of top-level children.
- GitHub: `gh api repos/<owner>/<repo>/issues/<n>` for `ggml-org/llama.cpp` #32766,
  `Niko1221/Strata` #11173 (plus its comments), `jesdga95/basalt` #5659; and
  `api.github.com/repos/Zefan-Cai/LastKV`.
- Google Photos: the queue sidecars `C:/Users/kevin/harness-lab/photos-posts/292.md`,
  `285.md`, `287.md` and `296.md` (written at the 12-21/12-22 triage; read here unchanged; the
  `raw/*.jpg` screenshots were not re-opened).

## arXiv (5 acceptance papers + 1 shortlisted, all primary-verified)

- **2612.47240** - *Dory2.0 4B: A Looped Language Model That Teaches Itself* (published
  2026-12-29T19:02:41Z; 8 authors). 4B-parameter looped model; hybrid of **Gated DeltaProduct
  and attention** layers; one **shared recurrent block applied one to four times**, so a single
  checkpoint serves several compute budgets without new parameters. Looping adds an
  **adaptive-delta update** and **loop conditioning**; **depth distillation** trains the
  more-loop model as teacher for itself at fewer loops (largest gain at one loop). Across 13
  benchmarks, loop 1 -> 4 raises the average score **43.3 -> 58.6**, on par with a model with
  almost 9x the total parameters, while reducing output length by 44%. **Last-loop KV caching**
  keeps attention KV at one-loop size; **self-speculative decoding** reaches up to **1.78x**
  the decode throughput of standard four-loop decoding on the same checkpoint. Weights released
  in **BF16, NVFP4 and GGUF**. Matches every mechanism the scan listed.
- **2612.48743** - *GGUFlash: An Inference Engine for Fast, Lossless Speculative Decoding of
  Quantized GGUF LLMs* (published 2026-12-30T16:09:42Z; 11 pages; code
  `github.com/chi2liu/gguflash`, also on PyPI). Motivated by bandwidth-bound single-stream
  decode; **parallel multi-row verification on hybrid architectures can alter floating-point
  reductions and corrupt in-place recurrent states upon draft rejection, silently changing
  outputs**. GGUFlash combines load-time **INT8 tensor-core weight repacking**, **row-invariant
  reductions**, **position-keyed sampling**, and **tape-and-fold recurrent state rollback**
  across dense, Gated DeltaNet hybrid and MoE models. On H100: **2.96-6.21x** over plain
  llama.cpp, **1.29-1.88x** over llama.cpp with native DFlash(2), long-prompt prefill
  **2.0-3.8x** (2.16-4.40x over its own plain decoder), with **100% token-identical outputs**.
  It is a separate CUDA engine, not a llama.cpp patch. Matches the scan.
- **2612.48839** - *InvariKV: A Fast, Bit-Reproducible Inference System for Long Reasoning
  Chains* (published 2026-12-30T16:48:42Z; 24 pages; project page
  `yhcsk.github.io/InvariKV/`). Load alone moves a 4B model's AIME score in vLLM between
  **38 and 47 of 60**; vLLM's and SGLang's reproducible modes hold only with capped concurrency
  and are **8-10x slower**. Compressed KV cache + speculative decoding + dynamic scheduling
  make outputs schedule-dependent: **even with batch-invariant numerics, all 45 AIME chains
  that evict diverge when the tokens per step change**. InvariKV co-designs a **4-bit evicting
  cache**, a multi-position kernel and scheduling for schedule invariance (cache state depends
  only on committed tokens; five sufficient rules, all needed in ablation; the three cache
  rules cost 3% of throughput). Bit-identical across loads, step sizes and preemption on six
  models up to 64k tokens; **1.59-1.68x** faster than their engine with an FP8 cache; beats
  vLLM's fastest non-reproducible mode by **1.08-1.32x** on long chains under memory pressure;
  seed-averaged accuracy within 1.1 points of a full cache. Matches the scan.
- **2612.47438** - *SignoffBench: What Do LLM Agents Say When They Ask for Approval?*
  (published 2026-12-29T22:45:37Z; 2 authors). Audit of **19 deployed products**: approval
  fields ask what an action does or why it is needed, **never for problems encountered**.
  **240 paired scenarios** (identical tasks, tool traces and pending actions, differing in one
  tool output that decides halt vs approve) across **nine models**: frontier models usually
  pause to alert the user, while **small models request approval in 45% of cases that should
  be stopped and omit the decisive fact in 44% of those requests**. With the action fixed,
  small models most often omit **grounds** (44% vs 68% for effects) yet list 88% of omitted
  facts when asked openly; asking for effects, fit and grounds improves summaries without
  adding false alarms, **but when models choose their next step it nudges them to request
  approval instead of stopping, leaving overall safety unchanged**. Matches the scan.
- **2612.47719** - *LLM Agents Recover from Silent Tool Failures When Told or When They Know
  Better* (published 2026-12-30T04:15:13Z; 4 authors). Fault injection plants silent failures
  (a wrong value returned in the normal format) in **ToolHop** multi-step tasks and in a
  **fictional copy whose names are all invented**. With a named backup tool and no message,
  three models together succeed in **45% of the real runs versus 6% of the fictional runs**;
  without failures, success is 88% real and 82% fictional. A short flag saying which result is
  wrong wins back most lost success; it also helps in ALFWorld and HotpotQA but little in
  ToolMaze where a retry does not work. Conclusion: test error recovery on tasks the model
  cannot answer from memory. Fictional tasks, builder code and all ToolHop runs released.
  Matches the scan's "real 45% vs fictional 6% recovery".
- **2612.47715** (shortlist companion) - *Quantisation Preserves Accuracy, Not Resistance to
  Pressure: A Four-Check Audit of Quantised Language Models* (published 2026-12-30T04:11:52Z;
  Oral at DAI 2027, AAAI-27; code `github.com/Jank14/DeployableAI`). **61 quantised files of
  seven Llama and Qwen models (1B to 32B)**: many give in to a user's wrong suggestion more or
  less often than the full-precision model, while accuracy hides it because **flips cancel out**
  - for 4-bit files accuracy changes by **0.6 points in the median** while the share of wrong
  answers under pressure moves by **4.0**. Not explained by lost confidence; specific to the
  user's suggestion; persists over turns; smaller in the 32B model; for most GGUF files the
  change is no larger than random weight errors of the same size; **official quantised releases
  are not always the best choice**. Task-level confirmation of the 2612.15671 reading, as the
  scan says.

Note on dates: the five acceptance papers carry arXiv `published` timestamps of **2026-12-29 /
12-30**; the scan's "index ADVANCED to Thursday 31 December 2026" is the **announcement
batch** those ids arrived in. "12-31 papers" means the 12-31 batch, not the submission date.

## Hacker News (3 items, primary-verified; one count moved)

Read at ~20:08Z; the scan read them around 14:30Z, so score drift is expected and recorded.

| id | title | created (UTC) | scan read (~14:30Z) | readback ~20:08Z | url | author |
|---|---|---|---|---|---|---|
| 51130858 | Batch-Invariant LLM Serving by Fixing the Reduction Order in GPU Kernels | 2026-12-31T10:23:59Z | 1p | **1 pt, 0 top-level comments** | arxiv.org/abs/2612.41668 | matt_d |
| 51130214 | Unified PyTorch+Triton lib for 1-layer shared KV cache inference and training | 2026-12-31T08:55:49Z | 2p | **2 pts, 0 top-level comments** | github.com/Zefan-Cai/LastKV | jacquesm |
| 51131794 | Please Do Not Install Code Generated by LLMs into GNU Packages | 2026-12-31T12:16:33Z | 63p | **98 pts, 24 top-level comments** | gnu.org/philosophy/tentative-no-llm-code.html | ndr |

Detail:

- **51130858** links **arXiv 2612.41668**, *Batch-Invariant LLM Serving by Fixing the Reduction
  Order in GPU Kernels* (published **2026-12-25T02:24:04Z**; title matches the HN title) - the
  published form of the batch-invariance contract of our 11-01 llama.cpp #31504 reading.
  Thread has no comments.
- **51130214** (scan's "LastKV") links `github.com/Zefan-Cai/LastKV`; GitHub API at read time:
  repo **created 2026-12-30T04:50:30Z, 667 stars**, not described. It pairs with **basalt #5659**
  (`qwen4exp: support LastKV's 1-layer shared KV (Zefan-Cai/LastKV, LastKV-Qwen4-Preview)`),
  verified **open**, created **2026-12-31T14:24:53Z** - two independent publications of the same
  1-layer shared-KV idea on 12-31, as the scan says. The HN title itself is "Unified
  PyTorch+Triton lib for 1-layer shared KV cache inference and training"; "LastKV" is the repo
  name, not the title.
- **51131794** is the GNU philosophy page `tentative-no-llm-code.html` ("tentative" in the
  slug) - a policy/position statement, not a measurement. **Correction: 63 -> 98 points and
  24 top-level comments** at readback; it is the only one of the three with a live thread.

## Google Photos (4 cross-checks, sidecars re-read)

Queue sidecars under `C:/Users/kevin/harness-lab/photos-posts/`; capture timestamps are the
screenshots' own (all pre-date the 12-31 scan, which triaged 277-298). All second-hand, no
repeat runs; symptoms/recipes, not measurements.

- **292** (`292.md`, captured 2026-12-21 7:40:49 AM; X @tobias.haas_, 715 views, first thread):
  a six-config table dated Dec 19-20 2026 on one **RTX PRO 6000 Max-Q 96 GB / 300 W**, vLLM and
  Basalt 0.10, 60 GB host RAM, 240K needle 6/6 on all tested configs. Readback of the chart:
  **Muse-vLLM with Drafter 113 tok/s single, 649 at 64x, 300/300 valid tool calls, 0/0
  foreign-script leaks, 50 s 240K prefill, 14/14 quality**; **Muse-vLLM no Drafter 67 single,
  2,449 at 64x**; **Muse Basalt 0.10 147 single, 1,481 at 64x, 56 s prefill, 300/300, 0/0,
  13/14**; **Qwen4 NVFP4 vLLM 217 single, 2,682 at 64x, 10 s prefill, 290/300, 26/54 English
  word leaks, 10/37 foreign-script leaks**; Qwen4 Prod-Length+Plugin 200 single, +2,686 at 64x,
  10 s, 289/300, 8/31 word leaks, 0/1 on the 37-item foreign-script-only subset; **Mistral 5
  Nano Basalt 239 single, 1,083 at 64x, 23 s prefill, 14/14 quality, 16/11 word leaks, valid
  tool calls "–" (none listed)**. **Nuance against the scan**: the scan's "300/300 tool calls,
  0/0 foreign leaks" is the two Muse configs (and "Mistral 5 Nano 14/14" is its quality row);
  Qwen4 NVFP4 reaches neither, and Mistral 5 Nano's tool-call cell is blank. DFlash-2 67 -> 113
  single against 2,449 -> 649 at 64x, as the scan says.
- **285** (`285.md`, captured 2026-12-22 7:20:07 AM; r/LocalLLM u/-SunGod-, shown "5d" old at
  capture): Qwen4 35B **unquantized `.basalt`** at **150K context** on **RTX 5080 16 GB + 32 GB
  RAM, Windows 10, NVME**; "**4,713 tok/s prefill and 252+ tok/s decode** when I pick up
  conversations that already have **107K context** filled"; before, LM Studio with Qwen3.8 27B
  UD_IQ4_XS at 80K+ gave "0.5-2 t/s". Matches the scan; single user, one rig, no repeats, no
  config - a symptom/recipe. Local test (needs the gated Qwen4 pack and a Basalt install):
  the 35B-A3B at long context on Basalt's NVME cache vs llama.cpp `--cpu-moe` +
  `--moe-cache-mib`; not runnable here.
- **287** (`287.md`, captured 2026-12-21 4:32:47 PM; X @chepurnk, 27.4K views): **ADE**
  (Agent Development Environments) taxonomy - Native (Codex, Claude Code, Hermes), Terminals
  (Herdr, Rex, Warp), GUI conductors (Orca, bb, T3 Code), Task boards (Multica); tier list S:
  bb (Mac), Herdr; A: Orca, T3 Code; B: Codex, Hermes, Rex; C: Claude Code, Multica; D: Warp;
  "Use bb, Orca, or T3 Code with Git worktrees so parallel agents don't overwrite each other";
  reply from daniel15au names OpenCode as missing. Matches the scan; the testable piece (worktree
  per parallel worker) is the rule our own AGENTS.md already enforces.
- **296** (`296.md`, captured 2026-12-21 7:43:56 AM; X @0xCodez, verified, 22h old at capture):
  "Software Factory" 5-step guide attributed to Lauren Tan's setup and 10 GitHub repos; one
  prompt (pasted into "Grok Bot", with `pstack` from github.com/cursor/plugins) creating **four
  bots**: a **lead** that splits work and writes no code, a **builder** that opens PRs through
  cloud agents, a **verifier** that runs the real app and records proof, a **gardener** that
  turns repeated mistakes into guards (transcription cuts off mid-word); the "at Cursor one
  quick timer fix turned into **183 timers** in about 5 weeks" line and a "$10K/month" claim.
  Matches the scan; no measurements, cut off mid-guide.

## Corrections to the scan (recorded, not silently patched)

1. **HN 51131794** points **63 -> 98** (24 top-level comments) between the scan read and the
   ~20:08Z readback. **51130858** (1 pt) and **51130214** (2 pts) are unchanged, and neither has
   comments.
2. **Dory2.0 engine status** - the scan (and section 12) says "#32766/#11173 open". At claim
   time: `ggml-org/llama.cpp` **#32766 is an open draft PR** ("Add Dory 2.0 support", created
   2026-11-21T21:12:47Z, updated 2026-12-31T15:05:25Z, "a draft pending rectangular GDN support
   #32765", not merged), not an issue; and `Niko1221/Strata` **#11173 closed `completed` at
   2026-12-31T19:35:47Z** (maintainer Niko1221 at 19:35:46Z: "Closing this request for now" -
   every new architecture needs a dedicated cleanroom engine across CUDA/HIP/SYCL/Metal). The
   scan's read was ~14:30Z, so it was true then. **"No engine can run Dory2.0" still holds** -
   the llama.cpp support is an unmerged draft PR and the Strata request is closed without a
   build - but the tracker state quoted must not be repeated as "open".
3. **GP 292** - the "300/300 tool calls, 0/0 foreign-script leaks" belongs to the two Muse
   Glimmer configs; Qwen4 NVFP4 vLLM is 290/300 with 26/54 English word leaks and 10/37
   foreign-script leaks (0/1 only on the 37-item subset with the Prod-Length+Plugin template),
   and Mistral 5 Nano Basalt's valid-tool-call cell is "–".
4. **arXiv dates** - the five acceptance papers' `published` timestamps are 2026-12-29/12-30;
   the 12-31 scan reports the announcement batch, not the submission date.

## Declarations this feeds (agent-harness / evaluation rows)

- **Loop depth is a declared field.** 2612.47240 gives the released form of a looped LM: one
  shared recurrent block applied 1-4 times, adaptive-delta, loop conditioning, depth
  distillation, last-loop KV caching and self-speculative decoding; 43.3 -> 58.6 across 13
  benchmarks from 1 to 4 loops, 44% shorter output, 1.78x decode via self-speculation. A
  Dory2.0 row is VOID for engine until a build carries it (#32766 draft PR, Strata #11173
  closed 12-31T19:35:47Z); loop count joins the looped-LM fields beside our `inkling2_loop`
  rows.
- **Lossless speculation is a property with mechanisms, not a default.** 2612.48743 states that
  parallel multi-row verification on hybrid architectures alters floating-point reductions and
  corrupts in-place recurrent state on rejection, and names the four mechanisms (row-invariant
  reductions, position-keyed sampling, tape-and-fold rollback, INT8 repacking) that make it
  token-identical; 100% token identity is claimed by test, and it is a separate engine
  (`chi2liu/gguflash`). Our MTP row (+31.2%/token, pre-#31533) and the near-tie rule sit on this
  axis; a speculative row states its acceptance/identity mechanism and build.
- **Evicting KV + changing step size = different answer unless the cache is committed-token
  invariant.** 2612.48839: all 45 AIME chains that evict diverge when tokens per step change
  even with batch-invariant numerics; InvariKV's cache state depends only on committed tokens
  (five sufficient rules, 3% throughput for the cache's three); within 1.1 points of a full
  cache. A KV-eviction / compressed-cache row declares whether eviction is
  committed-token-invariant; a batch-invariance claim alone does not cover an evicting cache.
- **An approval summary is not a safety signal.** 2612.47438: 19 products never ask for
  problems encountered; small models request approval in 45% of should-stop cases and omit the
  decisive fact in 44%; asking for grounds/effects improves summaries but nudges toward
  requesting approval instead of stopping with no net safety gain. A harness approval-gate row
  scores whether the summary names the decisive fact, not whether approval was requested.
- **Recovery from silent tool failures must use tasks the model cannot answer from memory.**
  2612.47719: 45% real vs 6% fictional with a named backup tool and no message; a flag wins
  back most; ToolMaze retry-does-not-work is the exception. The fictional copy is the
  instrument; report recovery on it, not on ToolHop's real entities alone.
- **Accuracy hides resistance-to-pressure flips.** 2612.47715: 61 quantised files, 7 Llama/Qwen
  1B-32B; 4-bit median accuracy +0.6 points while wrong-under-pressure share +4.0; official
  quantised releases not always best. Keeps the 2612.15671 decision-flip rule and adds a
  behavioral audit to the quantisation declaration.
- **HN 51130858** links arXiv 2612.41668 (2026-12-25T02:24:04Z), the published batch-invariance
  contract (llama.cpp #31504, 11-01); **51130214** is LastKV (`Zefan-Cai/LastKV`, created
  12-30T04:50:30Z, 667 stars) published alongside **basalt #5659** (open, 12-31T14:24:53Z);
  **51131794** is GNU policy/position, not a measurement.
- **GP 292** adds the tool-call/foreign-script-leak instrument (valid calls / 300 + leak
  counts) for a Muse Glimmer or Qwen4 pack row (both gated); **285** is a Basalt long-context
  claim (needs Qwen4 pack + Basalt install, gated); **287** and **296** are harness-architecture
  symptoms (worktree per parallel agent; verifier that runs the real app and records proof) -
  no local test scheduled.

## Verification

- `python tools/gate-arxiv-harness-1231.py` -> exit 0 (`gate: OK - 12-31 arXiv/HN/GP papers
  recorded with readbacks and corrections`).
- `python tools/check-docs.py --root .` -> exit 0.
- Nothing downloaded, installed, built or run (0 B downloaded); no engine started.
