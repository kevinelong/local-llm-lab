# Evidence: the-llamacpp-gate-names-b13801-and-its-readbacks

Date: 2026-12-29. Source: `NEWS-2026-12-29.md` sections 1, 13 and 14 (the 12-29 scan)
and a live GitHub API re-check at claim time (2026-12-29 ~18:00Z). Edit only; no
download, engine start, or benchmark was run for this row.

## Change

`DECLARATION-TEMPLATE.md` now names the 2026-12-29 llama.cpp build gate and the open
readbacks/VOIDs from the 12-29 scan:

- Section 1 `llama_cpp_version` row: the build gate is **`b13801`** (row-named 12-29-scan
  tag) with the claim-time refresh (newest tag `b13806`, newest release `b13805`) and the
  12-29 VOID/readback list, superseding the 12-28 gate (`b13762` / `b13759`, kept as history
  in §6). The older feature boundary `>= b12383` (`#31775`) stays in force below it.
- Section 6 gained `llama_cpp_build_gate_1229` (the full tag/release map, claim-time
  refresh, first tags, and the readbacks/VOIDs below).
- Section 11 copy-paste block: `llama_cpp_gate: "b13801"` with the claim-time tags in the
  comment.
- Section 12 gained/updated the boundary rows: `#35930` VOID lifted at `b13789` (`#36012`),
  `#33248` host MoE cache first tag `b13758` with the `-ub` <= 32 precondition, `#34469`
  first tag `b13791`, `#36076` closed-unretested, `#36187`/`#36188` Windows shared-GPU-memory
  prompt-cache OOM, `#36199` SWA unified KV multi-ubatch, `#36124`/`#36127` still open,
  `#36108` still open with fix PR `#36160` open.
- Provenance paragraph records the 2026-12-29 addition and that no run was taken.
- `tools/gate-llamacpp-b13801.py` strengthened to require the claim-time refresh facts
  (`b13806`, `b13805`, `b13804`, `b13802`, `b13803`, `#36206`, `#36163`, `#36186`, `#33411`,
  `18 tags`, `16 release`, `b13758`, `b13789`, `b13791`, `#36012`, `#36160`).

## Claim-time refresh (latest wins)

The row note says to re-check the GitHub API for the newest tag/release before editing.
Live API reads at 2026-12-29 ~18:00Z:

- **Newest tag: `b13806`** - commit `333ab2e26d` = `master` (committed 2026-12-29T17:49:15Z),
  `#33411` HIP wmma mmq-few kernel and CDNA mfma port; **tag-only** (release endpoint 404,
  no assets). It is the newest tag but has no release object.
- **Newest release object: `b13805`** - commit `7bbd213072`, published
  **2026-12-29T16:46:01Z**, **36 assets**, `#36206` jinja `loop.changed`.
- Then `b13804` (`756c589e3d`, 2026-12-29T16:25:38Z, 36 assets, `#36186` CI/tests HRX/Metal/
  OpenVINO), `b13802` (`cf8334daa9`, 2026-12-29T15:48:59Z, 36 assets, `#36163` CUDA small-K
  MMVQ loop overhead); **`b13803` is absent** (no tag in `git/matching-refs/tags/b138`, release
  endpoint 404).
- The row-named scan tag `b13801` (commit `2342220a62`, published 2026-12-29T13:35:55Z,
  **36 assets**, `#35863` Spark2.6 chat template + 4B type label) was `master` at the scan
  and is now 4 commits behind `b13805` / 5 behind `b13806` (`compare/b13801...b13805`:
  ahead 4, behind 0; `compare/b13805...master`: ahead 1, behind 0).
- The newest build with release assets to stage is therefore **`b13805`**; the newest tag
  overall is **`b13806`** (tag-only). The gate records both and keeps `b13801` as the
  row-named scan target, so the name does not silently lose the scan's tag.

## 12-28/29 tag/release map (the scan window)

**18 tags, 16 release objects** over `b13755`-`b13801` (checked with
`git/matching-refs/tags/b13` and `releases/tags/<name>`):

- Tags: `b13755, b13758, b13759, b13760, b13761, b13762, b13773, b13774, b13782, b13789,
  b13791, b13792, b13793, b13795, b13797, b13799, b13800, b13801`.
- **`b13761` and `b13782` are tag-only** (release objects 404): `b13761` commit
  `e87e6459b5` (`#35548` CUDA few-row MMQ for F8_E4M3 `MUL_MAT_ID`), `b13782` commit
  `abbbdd18b3` (`#34978` Metal fa-vec table rebuild).
- Odd asset counts: **`b13760` 0 assets** (`#34310` CUDA pipeline quantized MoE MMQ),
  **`b13789` 2 assets** (`#36012` RoPE K-shift fix), **`b13792` 31 assets** (`#36129`
  OpenCL Intel FA), **`b13795` 18 assets** (`#36177` Microsoft BitNet b1.58 2B4T); the rest
  have 36 assets (`b13755`'s release object landed 12-28T14:35:56Z, `#35798` plamo2
  `ssm_out`).
- Absent tags in the range: `b13756, b13757, b13764, b13765, b13767-b13769, b13772,
  b13775-b13781, b13783-b13788, b13794, b13796, b13798`.
- **`b13793` is already bench-flat vs `b13762`** (`results/b13793/repack-pair.json`): the
  lab's latest local bench is b13793, measured equal to b13762 within noise before the
  12-29 gate moved on to b13801.
- `v1.2.0` unchanged (2026-12-16).

## Readbacks and VOIDs recorded

- **`#35930` VOID lifted at `b13789`** - `#36012` "do not re-apply the RoPE magnitude factor
  on K-shift" fixes `#35930` (`build_rope_shift` re-applied `rp.attn_factor` on already-roped
  keys at every KV context shift, compounding key norms; Ollama `#19457` twin). Context-shift
  only: our rows run `-c 32768` without shift and are unaffected.
- **`#33248` (first tag `b13758`) host MoE cache `--moe-cache-host-mib`** - disk-backed host
  tier between model files and the device expert cache, 512 MiB pinned chunks,
  `--moe-cache-fit` may pick it; engagement precondition **`-ub` <= 32** (falls back to mmap
  at `-ub 1024` / with `ngram-mod`). Our `--cpu-moe` arms run `-ub 512`, outside it; a row
  using it declares `-ub` and the host-tier line.
- **`#34469` (first tag `b13791`) `--swa-full` keep-all cells; `#36076` closed-unretested** -
  `#34469` keeps all SWA cells with `--swa-full` for slot save/restore. Issue `#36076`
  (`--swa-full` + RAM prompt cache silently changes output: 5/8 answers changed, largest
  first-token logprob shift 1.744 vs 0/8, 0.015) was closed 2026-12-29T12:09:39Z by its
  reporter citing `#34469`, **not independently retested on a release**. A `--swa-full` +
  RAM prompt-cache identity row keeps the VOID caveat until re-measured.
- **`#36187`/`#36188` Windows shared-GPU-memory prompt-cache OOM** (both open) - Windows CUDA
  shared graphics memory (~half RAM, 15.56 GB on a 32 GB box) counts `cudaHostRegister` of a
  saved chat prompt cache, then a copy OOMs. Flags in the report: `-fit off -ngl 99
  -ncmoe 26 --moe-cache-mib 3000 -ub 2048 -b 2048 -ctxcp 4 -fa -ctk q8_0 -ctv q8_0 -np 1
  -lm none -c 65536 -cram 4096` (our flag shape). Fix PR `#36188` skips temporary host
  registration on Windows when the batched copy kernel is unused. Same class as the 10-22
  WDDM shared-segment note; declare shared-segment usage / OOM with prompt-cache save.
- **`#36199` SWA unified KV multi-ubatch** (open) - SWA model in unified KV cache drops
  window cells during multi-ubatch `prepare()`: gemma-3-270m F16, M4, build 13368,
  `kv_unified=true`, `n_seq_max` 4, >512 new tokens in one batch -> 13/20 rounds logits
  differ (max 4.488); `-np 1` likely unaffected. Declare `kv_unified` and `n_seq_max` on any
  SWA row.
- **`#36124` / `#36127` K-quant encoder underflow still open** (confirmed 12-29): any pack
  built by `llama-quantize` K-quants from small-magnitude weights (max|w| < ~1.2e-4 Q6_K,
  1e-5-2e-5 Q4_K/Q5_K) can have super-block scale `d` rounded to zero and the block erased;
  `#36127` floors `d`/`dmin` at 2^-24. Encoder-only; our `q2_0` pack is not a K-quant.
- **`#36108` open with fix PR `#36160` open** (confirmed 12-29): shared-prefix multi-slot
  deadlock (`-np 4 -c 65536 -kvu --swa-full`); `--parallel 1` not affected.
- Open PRs recorded not merged: `#36193` AVX2 Q4_K for non-AVX-VNNI CPUs, `#36131` DFlash2
  best-first lattice tree, `#36153` moe-cache ROCm internal ops, `#36149` `--moe-cache-fit`
  iGPU, `#36164` MMVQ OOB clamp, `#36194` MXFP6_E2M3 CPU type, `#36189` counting sort
  `ggml_cuda_mul_mat_id`, `#36154` CPU dist sampler, `#36138` server conflicting token-limit
  aliases, `#36134` CUDA clamp pool2d OOB, `#36130` AVX-512 IQ2_XXS, `#36198` SWA layers
  with different window sizes, `#36197` Vulkan skip -1 expert IDs, `#36172` CUDA aligned
  loads MXFP4.

## Method notes (API gotchas retained)

- `gh api repos/ggml-org/llama.cpp/releases?per_page=40` is the newest-by-`published_at`
  list; `releases/latest` returns only the non-prerelease `v1.2.0`.
- Tags must come from `git/matching-refs/tags/b13` or `git/refs/tags/<name>`; a hex-like
  name such as `b13763` resolves as a SHA prefix through `commits/<tag>`.
- `b13806` is a real tag (matching-refs) with no release object, the same tag-only shape
  as `b13761` and `b13782`; `b13803` is absent from both.

## Check run after the last edit

```
$ python tools/gate-llamacpp-b13801.py
gate: OK - llama.cpp gate names b13801 and its readbacks
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 340 markdown file(s) under ...\the-llamacpp-gate-names-b13801-and-its-readbacks
check-docs: 55 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) `docs/evidence/the-llamacpp-gate-names-b13801-and-its-readbacks.md`
did not exist, so `tools/gate-llamacpp-b13801.py` failed with
`gate: FAIL - docs/evidence/the-llamacpp-gate-names-b13801-and-its-readbacks.md is missing`,
and `DECLARATION-TEMPLATE.md` still named the 12-28 gate `b13762`/`b13759`.

## Row-status note

The driver's own bookkeeping records the row; this evidence file is the proof for the
merge. No engine was started and no model was downloaded.
