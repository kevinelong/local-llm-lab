# Evidence: arxiv-gp-readbacks-2026-12-29

Date: 2026-12-29. Row: `docs/rows/arxiv-and-gp-crosschecks-for-1229.json`.
Gate: `python tools/gate-1229-arxiv-gp-readbacks.py`; repo gate: `python tools/check-docs.py --root .`.
Sources: `NEWS-2026-12-29.md` sections 4, 8, 10, 11 and 14 (item 7). Edit/readback only, no run.

**Outcome: every cited paper, HN thread, Google Photos sidecar and GitHub item was re-read at its
primary source. All six papers exist with the titles the scan gave; two records need corrections -
the HN point/comment counts have moved since the scan (both moved up in points, down in top-level
comments as displayed by the Algolia `items` endpoint), and HN 51088806's arXiv paper is titled
"Stop Overvaluing Multi-Agent Debate -- We Must Rethink Evaluation and Embrace Model Heterogeneity",
not the submission title the scan quoted. The ComfyUI items are open PRs created 2026-12-29, not
merged; Strata #12231 is an open feature request created 2026-12-29T10:51:54Z.**

## Readback method (2026-12-29 ~20:00Z)

- arXiv: `https://export.arxiv.org/api/query?id_list=<id>` for each id; title, abstract, updated date
  read from the entry.
- HN: `https://hn.algolia.com/api/v1/items/<id>` for title, points, created_at, url, children count
  (top-level children; the `comments` field is not returned by this endpoint).
- GitHub: `gh api repos/<owner>/<repo>/issues/<n>` for state, created_at, body and
  `pull_request.merged_at`.
- Google Photos: queue sidecars `C:/Users/kevin/harness-lab/photos-posts/221.md` and `229.md`
  (written by the 12-29 triage, read here unchanged; `raw/221.jpg`, `raw/229.jpg` not re-opened).

## arXiv (6 papers, all primary-verified)

- **2612.41716** - *Solo or Spawn: Do Coding Agents Delegate When It Pays Off?* (updated
  2026-12-25T03:34:39Z). SoS benchmark of delegation decisions on **15 CI repair tasks**; eight
  coding systems compared with working alone and a predefined parallel split. Five systems complete
  every repair when free to choose; for each, a task where an alternative strategy matches success
  while cutting estimated time or model cost by at least half. Separate experiment: explicitly
  asking Claude Opus 5.5 to use subagents gives consistent delegation on three tested tasks, but a
  clear waiting-time reduction on only one under the same CPU budget. Matches the scan's one-line
  description (coding-agent delegation economics).
- **2612.44250** - *Same Weights, Different Tokens: How Silent Library Changes Distort Multilingual
  Evaluation* (updated 2026-12-28T04:53:33Z). Hugging Face Transformers **5.6.0 up to but not
  including 5.18.0** cut vowel signs and other combining marks from letters when loading official
  Qwen3.5 and Qwen3.8 models, no error raised, English ids unchanged; disabling one branch in 5.6.0
  restores the ids. Holding weights, text, prompt and scoring fixed: Belebele Qwen3.5-4B loses
  **18.1 points** averaged over 12 affected languages and **32.9 points in Tamil**, dropping from
  first to third of seven models. Library version as an undeclared variable, as the scan states.
- **2612.41823** - *Will It Flip? Single-Run Detection of Answer Flips in Greedy LLM Inference*
  (updated 2026-12-25T06:16:37Z). Repeated greedy inference can flip because dynamic batching changes
  the order of non-associative float reductions near tied candidates; the standard remedy
  (batch-invariant inference) must be applied to every query and slows all of them. Proposes
  single-run flip detection from one run. Matches the determinism/near-tie axis the scan flagged.
- **2612.42290** - *DSpine2: Scaling Speculative Decoding with Hybrid Linear-Sparse Context and
  Layer-Wise Propagation* (updated 2026-12-25T17:10:36Z). Parallel block drafter for hybrid
  linear-attention models: SWA draft caches add serving overhead, complicate PD disaggregation and
  degrade on distant context-retrievable tokens, while drafters sharing only target attention
  caches miss query-resolved representations in target linear states; introduces Dual-Path
  (context within the trunk plus layer-wise propagation). **Cross-check: Strata #12231**
  (`[Engine] Support DSpine2 speculative decoding for Qwen4-35B-A3B and DeepSeek-V4.1-Flash`,
  **open**, created **2026-12-29T10:51:54Z**) links `github.com/Tencent/DSpine` and
  `tencent/Qwen4-35B-A3B-DSpine2-b8`, reports a workflow-weighted mean acceptance length of
  **4.242 (greedy) / 4.143 (sampling T=0.6)** on SpecDiag vs **2.884 for RadixArk DFlash2**
  (+43.7% acceptance at the same draft budget) and +59.2% over native MTP-617. These are the
  issue's (third-party / publisher) numbers, not a lab measurement.
- **2612.43567** - *Loop-Aware Compression for Looped Mixture-of-Experts: Pass-Stratified Expert
  Pruning and L2-Anchored Differentiable GGUF Block-Scale Distillation* (updated
  2026-12-23T19:56:44Z). Studies **Inkling-2-Mini, 26.4B**, where one weight set serves several
  passes; first and third passes share 9 of their top-32 experts vs 29 at an interior layer.
  LA-REAP (pass-specific rankings + visual-input quota) at 64 of 128 experts/layer reduces mean
  forward KL from 0.5793 to 0.5193 on the selection set, but WikiText-2 divergence rises slightly
  (0.3918 -> 0.3954); LA-Quant retains all experts and its **7.74 GB** checkpoint passes **140 of
  164 HumanEval** vs 146 for an 8-bit reference, and 50.5% vs 66.5% on a 200-item HellaSwag subset.
  Directly relevant to our `inkling2_loop` family, as the scan says.
- **2612.43858** - *Noted, Not Checked: A Colleague's Answer Can End an LLM Agent's Search for
  Evidence* (Noted Not Checked; updated 2026-12-27T18:26:01Z). When archived results may be quoted, a colleague's
  **false note cuts evidence checking from 97% to 27%** of runs in scientific data analysis across
  seven models; without that permission the note still cuts it to **51%**. Runs that skip the data
  almost always repeat the error, runs that use it rarely do (15 of 603). The effect holds in four
  further analysis domains; higher reasoning effort eases but does not solve it. Agent/multi-agent
  anchoring item, as the scan states.
- Also named in the scan and not re-read in full here: 2612.41996, 2612.43564, 2612.42216 and the
  KV/spec-decode list. They are not part of this row's acceptance.

## Hacker News (4 items, primary-verified; counts corrected)

Read at ~20:04Z; the scan read them earlier at 12-29T13:01Z, so score drift is expected and is
recorded rather than hidden.

| id | title | created (UTC) | scan read at ~13:30Z | readback 20:04Z | url |
|---|---|---|---|---|---|
| 51103021 | Ask HN: Why Build a Software Factory? | 2026-12-29T13:01:28Z | 32 pts, 56c | **49 pts, 36 top-level c** | (Ask HN) |
| 51101985 | Anthropic removes Claude feature that silently scanned your devices | 2026-12-29T11:12:53Z | 247 pts, 91c | **554 pts, 44 top-level c** | theverge.com .../anthropic-claude-umber-finch-module-device-scanner |
| 51095366 | State of the Swarm: Q4 2026 | 2026-12-28T22:16:56Z | 1 pt | 1 pt, 0 comments | jeremycai.com/writing/swarms-december-26 |
| 51088806 | Swarm of agents don't seem to perform better than single ones | 2026-12-28T15:10:53Z | 1 pt | 1 pt, 0 comments | arxiv.org/abs/2502.08788 |

Corrections recorded:

- **51103021**: 32 -> 49 points (still rising); the scan's "56c" is not reproducible from the
  Algolia `items` endpoint, which returns **36 top-level children** at read time (the scan's figure
  may have counted nested replies or a different moment). Body is a 25-year CRUD developer asking
  why anyone would want a "software factory"; substance of the thread unchanged.
- **51101985**: 247 -> **554 points**; 91c -> **44 top-level children**. The linked URL is The
  Verge (`.../1063167/anthropic-claude-umber-finch-module-device-scanner`); the item text is a
  shortened axios link on the same story. The scan's description (Claude umber finch module device
  scanner; top comment about the server sending back what it wants to an agent with local
  permissions) is consistent with the item read.
- **51088806's arXiv id is 2502.08788**, but that paper's actual title is **"Stop Overvaluing
  Multi-Agent Debate -- We Must Rethink Evaluation and Embrace Model Heterogeneity"** (v3, first
  published 2025-02-12). "Swarm of agents don't seem to perform better than single ones" is the
  submitter's title, not the paper's. The abstract does support the paraphrase: across 5 MAD methods,
  9 benchmarks and 4 models, MAD often fails to outperform single-agent baselines (CoT,
  Self-Consistency) despite more inference-time compute, and model heterogeneity consistently
  improves it.
- 51090589 (`Re: Agent - fast Rust coding agent and library for swarms`, satmihir/re-agent) is
  2026-12-28T17:08:22Z, 1 pt, 0 comments - in window, as listed.

## Google Photos (2 cross-checks, sidecars re-read)

- **221** - `arif.ardia493` (quoting `aithreads`), captured 2026-12-25 11:51:05 PM, 5.9K views:
  **jcode**, a Rust coding-agent harness (MIT), claimed **24,011 GitHub stars**, runs many agents in
  parallel via **one shared background process**, Ten headless sessions claimed at **62 MiB total**
  ("extra sessions under 1 MiB each"). Repo URL truncated in the post; claim is second-hand and
  unverified (no repo identified beyond "jcode"; GitHub search needed before any test). Sidecar
  `221.md` matches the scan.
- **229** - `linroex` (machine-translated from Chinese), captured 2026-12-25 11:37:31 PM, 1.9K
  views: agent conversation logs + **"Harbor"** automatic evaluation over 128 GB-class open models;
  question bank is programming bugs with standard answers generated by Opus. Ranking: **Mistral 5
  Nano** best, **Glimmer 1.5** second (slow), **Qwen4 35B and Inkling 2 Mini** same tier ("minor
  issues"); reply: for personal assistants Qwen4 35B and Inkling 2 Mini suffice (e.g. Hermes).
  **No numbers, test counts, quant names or pass criteria**; "Harbor" not identified precisely.
  Sidecar `229.md` matches the scan.

## ComfyUI (2 PRs, primary-verified; image covariates)

- **#18735** *Fix EasyCache malloc_graph allocation safety and in-place input mutation* - **open**
  PR, created **2026-12-29T11:55:40Z**, not merged; closes **#18492**. Three bugs in
  `comfy_extras/nodes_easycache.py`: (1) models that wrap `WrappersMP.DIFFUSION_MODEL` in
  `malloc_graph` (MiniMaxH3Model, MiniMaxH3ImageModel, LTXAVModel, Krea2, QwenImage21) captured
  EasyCache's persistent cross-step cache tensors and skipped-step outputs inside the allocation
  graph -> arena reuse corruption on replay (`ForecastCacheHolder.observe` already guards with
  `comfy.model_prefetch.pause_malloc_graph()`); (2) in-place mutation of caller input `x`
  (`x[batch_slice] += ...`) when `calculate_input` returns `x` un-copied (`CONST` / `FLOW_AV` /
  `V_PREDICTION_DDPM`), fixed by `x = x.clone()`; (3) wrong dict indexed on the audio-mismatch
  error. Reported pre-fix test failures: `x` mutated 2.1 -> -0.9375, video 0.0 -> 1.0/2.0; after
  fix 8 passed in 6.37 s.
- **#18736** *Sparse attention: add spark-attn-adaptive method* - **open** PR, created
  **2026-12-29T12:17:29Z**, not merged. Adds `spark-attn-adaptive` to `BlockSparseAttention`:
  Spark-Attn key-grouped blocks + per-row summary with Sol-Attn adaptive `tau` instead of fixed
  `keep_percent`, `t^4` taper from `tau_min` to `tau` over high-noise steps. Published table,
  MiniMax-H3 1344x768 10 s 20 steps on RTX PRO 6000: Dense 330.6 s; `spark-attn-adaptive`
  (tau 1.95, tau_min 0.80) 167.3 s (1.98x), YUV SSIM 0.671 / PSNR 17.04 dB; `spark-attn`
  (keep_percent 10) 168.8 s (1.96x), 0.622 / 15.96 dB; `sol-attn` 153.3 s (2.16x), 0.537 /
  13.58 dB. Recommended settings at ~1.4x / ~1.65x / ~2.0x quality/balanced/fast.

## Declarations this feeds (agent-harness / evaluation rows)

- Library version is an undeclared variable: 2612.44250 gives a concrete case (Transformers
  5.6.0-5.18.0 + Qwen3.5/3.8, up to -32.9 Tamil points, no error) alongside our "build = numerical
  configuration" rule.
- Greedy flips: 2612.41823 formalises the near-tie flip and the cost of batch-invariant remedies;
  our determinism/VOID rows should keep quoting the build and the batch/ubatch.
- Delegation: 2612.41716 says free-form agent delegation does not automatically beat solo or a
  fixed split on 15 CI repair tasks; 2612.43858 says a colleague's note cuts evidence checking
  97% -> 27% (seven models), which bears on multi-agent and shared-board designs.
- Looped MoE: 2612.43567 is on our Inkling-2-Mini (`inkling2_loop`) family, with a 7.74 GB
  LA-Quant checkpoint and 140/164 HumanEval (vendor-reported, not locally tested).
- DSpine2: 2612.42290 + Strata #12231 (open, 12-29) names DSpine2 as a potential drafter for
  Qwen4-35B-A3B and DeepSeek-V4.1-Flash; issue reports +43.7% acceptance over RadixArk DFlash2
  under sampling on SpecDiag (third-party numbers); no local measurement.
- HN 51103021 (software-factory skepticism), 51095366 (State of the Swarm Q4 2026), 51088806
  (Stop Overvaluing Multi-Agent Debate, 2502.08788), 51101985 (Anthropic removed a silent device
  scanner) are recorded as agent/harness context; none is a lab measurement.
- Google Photos 221 (jcode shared background process, 62 MiB/10 sessions claim) and 229 (linroex
  agent-log evaluation via Harbor, no numbers) are second-hand cross-checks; no test scheduled
  until the missing artifacts (repo URL, question bank) exist.
- ComfyUI #18735/#18736 are image-track covariates (EasyCache allocation safety / in-place
  mutation; adaptive sparse-attention tau) - both open PRs, nothing merged; the ComfyUI image pair
  remains gated on port 8006.

## Verification

- `python tools/gate-1229-arxiv-gp-readbacks.py` -> exit 0 (`gate: OK`).
- `python tools/check-docs.py --root .` -> exit 0.
