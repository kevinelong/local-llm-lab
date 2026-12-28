# Evidence: the-llamacpp-gate-names-b13759-and-its-readbacks

Date: 2026-12-28. Source: `NEWS-2026-12-28.md` section 1 (the 12-28 scan, read ~14:30Z)
and a live API re-check at claim time (~22:00Z 12-28). Edit only; no download, engine
start, or benchmark was run for this row.

## Change

`DECLARATION-TEMPLATE.md` now names the 2026-12-28 llama.cpp build gate and the open readbacks:

- Section 1 `llama_cpp_version` row: the build gate is **`b13762` / `b13759`** (§6
  `llama_cpp_build_gate_1228`), superseding the 12-19 gate (`b13516` / `b13515`, kept
  as history). The older feature boundary `>= b12383` (`#31775`) stays in force below it.
- Section 6 gained `llama_cpp_build_gate_1228`:
  - **Newest tag and release object at claim time: `b13762`** - commit `5b90097e94`,
    tag 2026-12-28T20:38:14Z, published **2026-12-28T21:49:10Z**, **30 assets at read and
    still uploading** (25 -> 26 -> 28 -> 30 across four reads within 6 minutes), `#35686`
    `model: Support MiniCPM-o 5.5 (text and vision)`. Named because the row note says a
    newer tag than b13759 is named instead.
  - **Row-named release `b13759`** - commit `fb64e154a6`, tag 2026-12-28T15:39:10Z,
    published **2026-12-28T16:03:08Z**, **36 assets**, `#35585` `app: run llama serve
    without a model as the service` (llama serve with no model ran a separate foreground
    router that `llama service` / `llama serve -hf` could not see).
  - **`b13761` is tag-only** - commit `e87e6459b5`, 18:39:08Z, release **404**, `#35548`
    `CUDA: few-row MMQ for F8_E4M3 MUL_MAT_ID` (merged 18:39:09Z).
  - **`b13760`** has a release object (20:46:08Z) with **0 assets** - `#34310` `CUDA:
    pipeline quantized MoE MMQ` (Q4_K/Q5_K/IQ4_XS + Q8_1, fused gate/up+SwiGLU).
  - **`b13758`** (`df263f8d22`, published 15:04:56Z, 36 assets) carries **`#33248`
    `llama_moe_cache: add disk-backed host cache`**, adding **`--moe-cache-host-mib`**
    (host RAM tier `GGUF -> host tier -> device cache`, `--moe-cache-fit` picks it, no tier
    for layers already pinned by `-lm none|mlock|dio` or whose experts all fit the device
    cache; pinned in chunks up to 512 MiB, overflow pageable, then cut with a warning) -
    a flag on our `--cpu-moe` cache path, so the §12 boundary row was added. Also in
    `b13758`: `#36048` (converter, merged 14:35:38Z) and `#36114` (UI).
  - **`b13755` was tag-only at the 14:30Z scan** and its release object landed
    **14:35:56Z** (36 assets, `#35798` plamo2 `ssm_out`); the acceptance's "b13755/b13750
    are tag-only or absent" is recorded as: b13755 tag-only at scan, release object now
    present; **`b13750`, `b13746`, `b13756` and `b13757` do not exist** (commits and
    matching-refs both absent).
  - **`master` `b66ba09334` is ahead 12 of `b13762`** (compare ahead 12 / behind 0): all
    Vulkan (#34721, #35040, #35264, #35595, #35902, #35935, #35945, #35987, #35529,
    #35992), hexagon (#35758) and `#36021` cpp-httplib 0.73.0 - none on our CUDA/CPU path.
    `v1.2.0` unchanged (2026-12-16T10:52:54Z).
  - Open readbacks recorded from the 12-28 scan (none tested here):
    - `#36124` (open, 13:23Z) + fix PR `#36127` (open): `llama-quantize` fp16 super-block
      scale `d` underflows to 0 on small-magnitude blocks (max|w| < ~1.22e-4 Q6_K,
      1e-5-2e-5 Q4_K/Q5_K; weights erased, 100-298 % RMS error; floor 2^-24, normal output
      byte-identical). Encoder-only; our `q2_0` pack is not a K-quant.
    - `#36076` (open): `--swa-full` + RAM prompt cache silently changes output (5/8
      answers, logprob shift 1.744 vs 0/8, 0.015) -> VOID identity row.
    - `#36108` (open): shared-prefix deadlock with `-np 4 -kvu --swa-full` -> VOID for
      shared-prefix multi-slot; `--parallel 1` unaffected.
    - First tags in the window: `#33975` BF16 activations `b13733`, `#32458` top-k from
      logits `b13735`, `#35361` Inkling BF16 fusions `b13743`, `#35898` prompt-cache save
      `b13744`, `#36083` scheduler reservation after vision `b13745`.
    - Open PRs not in a tag: `#36100` Inkling relative distances in graph (H100 pp 1.8x
      64k / 2.4x 256k / 2.8x 512k, +1.7 GiB compute at 256k/ub 2048), `#36110` ggml-cpu F32
      ADD chain fusion (tg128 +1-3 %, bit-identical), `#36112` skip SWA-bounded DFlash
      prefill batches.
- Section 11 copy-paste block gained `llama_cpp_gate: "b13762/b13759"`.
- Section 12 gained boundary rows for `#35585` (first tag b13759), `#33248` (`--moe-cache-host-mib`,
  first tag b13758), `#34310` (b13760, 0 assets), `#35548` (b13761 tag-only), `#35686` (b13762),
  and the `#36124`/`#36127`, `#36076` and `#36108` readback/VOID rows.
- Provenance paragraph records the 2026-12-28 addition and that no run was taken.
- `tools/gate-llamacpp-b13759.py` now requires the refreshed facts: b13759 (fb64e154a6,
  16:03:08Z, 36 assets, #35585), newest b13762 (5b90097e94, 21:49:10Z, #35686), b13761
  tag-only (#35548), b13760 0 assets (#34310), b13758 / #33248 / --moe-cache-host-mib,
  absent b13750/b13746/b13756/b13757, master ahead 12 (b66ba09334), and the readbacks
  #36124/#36127, #36076, #36108, #35898, #36083, #35361, #33975, #32458.

## Method note (API gotcha recorded)

`gh api repos/ggml-org/llama.cpp/commits/b13763` answered with commit `b13763b45b`
(dated 2026-12-21) - a tag-shaped name resolved as a SHA **prefix**, not a tag. Tag
existence and tag commits were therefore taken from `git/refs/tags/<name>` and
`git/matching-refs/tags/b137`; `commits/<tag>` was used only for names confirmed to exist
as refs. Releases list was read with `releases?per_page=12`, not `releases/latest`
(which returns only the non-prerelease v1.2.0).

## Check run after the last edit

```
$ python tools/gate-llamacpp-b13759.py
gate: OK - llama.cpp gate names b13762 newest / b13759 release and the required readbacks
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 327 markdown file(s) under ...\the-llamacpp-gate-names-b13759-and-its-readbacks
check-docs: 40 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) the gate's required strings missing from `DECLARATION-TEMPLATE.md` were
`b13759, fb64e154a6, 16:03:08Z, #35585, b13762, 5b90097e94, 21:49:10Z, #35686, b13755, b13761, e87e6459b5, #35548, b13760, #34310, b13750, b13746, b13756, b13757, b13758, #33248, --moe-cache-host-mib, ahead 12, b66ba09334, #36124, #36127, #36076, #36108, #35898, #36083, #35361, #33975, #32458`
(and `0 assets` absent), so the gate failed at base and passes after the edit.

## Row-status note

The brief's `scripts/plan-status.ps1` call could not be run: the script is absent from this
worktree and from `C:/Users/kevin/local-llm-lab` (`scripts/` holds only
`register-harvest-task.ps1`), and `harness-lab/tools` has no `plan-status.ps1`. The
`logs/plan-state.db` file exists and was not hand-edited (the brief forbids recording 'done'
and names the script as the writer). The one-line result is therefore recorded here and in
the turn note; the driver's own record stands as-is.
