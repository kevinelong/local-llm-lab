# Evidence: the-llamacpp-gate-names-b13810-and-its-readbacks

Date: 2026-12-30. Source: `NEWS-2026-12-29.md` sections 1, 13 and 14; the measured
records `results/b13793/repack-repeats.json` and `results/b13810/results.json`
(`docs/evidence/repack-arm-repeats.md`, `docs/evidence/the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack.md`);
and a live GitHub API re-check at claim time (2026-12-30T08:58Z UTC). Edit only; no
download, engine start, or benchmark was run for this row.

## Change

`DECLARATION-TEMPLATE.md` now names the 2026-12-30 llama.cpp build gate and the
12-29 tag/release map and open readbacks:

- Section 1 `llama_cpp_version` row: the build gate is **`b13810`** (newest stageable,
  commit `2bbde6cd123cb9e344cb7fe4f58746c7f28a204d`, tree 22:59:01Z, published
  **2026-12-29T23:46:57Z**, **36 assets**, `#36115`), **superseding `b13801`**, with the
  claim-time refresh (newest tag `b13812`, tag-only release 404, `#36281` OpenVINO) and
  the 12-29 tag/release map for b13801 through b13810, the flat repack results, and the
  open readbacks/VOIDs.
- Section 6 gained `llama_cpp_build_gate_1230` (full map, claim-time refresh, measured
  repack rows, readbacks); `llama_cpp_build_gate_1229` (`b13801`) stays as history.
- Section 11 copy-paste block: `llama_cpp_gate: "b13810"` with the claim-time tags in
  the comment.
- Section 12 gained one compact boundary row for the b13802-b13812 features
  (`#36163`, `#36206`, `#36186`, `#33411`, `#35735`, `#35700`, `#36133`, `#36115`,
  `#36281`), and the existing `#33248` / `#34469` / `#36076` / `#36187` / `#36188` /
  `#36199` / `#36124` / `#36127` / `#36108` / `#36160` rows were re-checked and remain
  current.
- Provenance paragraph records the 2026-12-30 addition and that no run was taken.
- `tools/gate-llamacpp-b13810.py` checks the evidence, the declaration gate line, the
  map, the flat repack records, the readbacks and the claim-time refresh.

## Claim-time refresh (latest wins)

Live API reads at 2026-12-30T08:58Z UTC (`gh api repos/ggml-org/llama.cpp/releases?per_page=20`,
`git/matching-refs/tags/b138`, `releases/tags/<tag>`, `commits/<tag>`, `compare`):

| tag | published_at | assets | target_commitish |
|---|---|---:|---|
| **b13810** | 2026-12-29T23:46:57Z | 36 | 2bbde6cd123cb9e344cb7fe4f58746c7f28a204d |
| b13809 | 2026-12-29T23:27:56Z | 36 | 836b3d2dc0e0247302759e9afa6eedb00b78f383 |
| b13808 | 2026-12-29T22:25:08Z | 36 | 3e9bf4a132b462e7400ad94fc9e012d27633d1df |
| b13807 | 2026-12-29T22:04:01Z | 1 | fb37e36ad41c5be9f3a2c2953e81856ae8a52bf5 |
| b13806 | 2026-12-29T21:25:52Z | 36 | 333ab2e26dcde7a169f85dade54aa1de3845265d |
| b13805 | 2026-12-29T16:46:01Z | 36 | 7bbd213072979b31829186d401fdfd8bd917e655 |
| b13804 | 2026-12-29T16:25:38Z | 36 | 756c589e3d7ad73e9165fb89d1070f691fc6159f |
| b13802 | 2026-12-29T15:48:59Z | 36 | cf8334daa97a30a5ec5bae9c16469afbf5999e58 |
| b13801 | 2026-12-29T13:35:55Z | 36 | 2342220a621866a309498e003a894d5083ec8909 |

- **Newest tag: `b13812`** - `refs/tags/b13812` exists, commit
  `e5a20b0c0a5a891c64dcd2b03514d39d8821fbe6` (2026-12-30T08:36:17Z, `openvino: fixes,
  perf improvements, speculative decoding fixes, CPU offload, NPU vision input (#36281)`),
  and `compare/b13810...master` is **ahead 2, behind 0** (so `b13812` = `master`).
  Its release endpoint answers **404**: **`b13812` is tag-only** and has no assets.
- **Newest stageable tag and newest release object: `b13810`** - published
  **2026-12-29T23:46:57Z**, **36 assets**, commit
  `2bbde6cd123cb9e344cb7fe4f58746c7f28a204d` (`mtmd : use direct depthwise conv in
  mobilenetv5 (#36115)`). `b13810` remains the build gate: it is the newest build with
  Windows CUDA release assets, and the staging/benchmark rows already target it.
- `b13803` is **absent** (no tag in `matching-refs`, release 404) and `b13811` does not
  exist either; tag list `b1380, b13800, b13801, b13802, b13804, b13805, b13806,
  b13807, b13808, b13809, b1381, b13810, b13812` plus older pattern matches
  (`b1382`, `b1383`, ...) which are not 12-29 tags.
- `compare/b13801...b13810` = **ahead 9, behind 0**; `compare/b13801...b13812` = ahead
  11, behind 0. `releases/latest` is still **`v1.2.0`** (2026-12-16T10:52:54Z).

## 12-29 tag/release map for b13801 through b13810

**10 tags, 9 release objects** (`b13803` absent). Commit times from `commits/<tag>`,
published from the releases list:

| tag | commit | tree time (UTC) | release object | assets | PR / change |
|---|---|---|---:|---:|---|
| b13801 | 2342220a62 | 12-29 13:09:30Z | 13:35:55Z | 36 | `#35863` Spark2.6 chat template + 4B type label |
| b13802 | cf8334daa9 | 12-29 15:25:48Z | 15:48:59Z | 36 | `#36163` CUDA avoid unnecessary loop overhead in small-K MMVQ |
| b13803 | - | - | **absent** | - | no tag, no release |
| b13804 | 756c589e3d | 12-29 15:57:40Z | 16:25:38Z | 36 | `#36186` CI/tests/backends fixes (HRX, Metal, OpenVINO, test-backend-ops) |
| b13805 | 7bbd213072 | 12-29 16:04:25Z | 16:46:01Z | 36 | `#36206` jinja: add `loop.changed` |
| b13806 | 333ab2e26d | 12-29 17:49:15Z | 21:25:52Z | **36** | `#33411` HIP wmma mmq-few kernel, CDNA mfma port |
| b13807 | fb37e36ad4 | 12-29 21:35:42Z | 22:04:01Z | **1** | `#35735` ggml-hrx: enable Windows CI on Strix Halo / R9700 - release carries only `cudart-llama-b13807-bin-ubuntu-cuda-12.8-x64.tar.gz` (no llama build, no Windows asset; stage-only in practice) |
| b13808 | 3e9bf4a132 | 12-29 22:00:07Z | 22:25:08Z | 36 | `#35700` server: create disk prompt cache files with mode 0600 |
| b13809 | 836b3d2dc0 | 12-29 22:56:38Z | 23:27:56Z | 36 | `#36133` server: use `/completion` media marker in `/apply-template` prompts |
| **b13810** | **2bbde6cd12** | 12-29 22:59:01Z | **23:46:57Z** | **36** | **`#36115` mtmd: use direct depthwise conv in mobilenetv5** |

Notes that matter to a later reader:

- **`b13806` was tag-only at the 12-29 scan's 18:00Z read (release 404) and now has 36
  assets.** A release object can land hours after the tag (published 21:25:52Z, commit
  17:49:15Z), so "newest tag" and "newest stageable release" must both be re-read at
  claim time; a tag-only entry can become a release later.
- **`b13807` is a 1-asset release** (Ubuntu cudart only) - not a Windows stageable
  build. The only tag-only entries in the b13801-b13810 range are `b13803` (absent) and
  `b13812` (above the range, tag-only at the 12-30 claim-time read).

## Measured repack results (both flat)

Two local rows were already measured on this box and are cited by the gate:

- **b13793: default repack vs `--repack 0` was flat.** `results/b13793/repack-repeats.json`
  (`docs/evidence/repack-arm-repeats.md`), Qwen4-35B-A3B-Q4_K_M, RTX 5070 12 GB,
  `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3`, three invocations
  per arm after one discarded warm-up per arm, interleaved:
  **default 444.36 ± 2.04 t/s pp512 / 47.36 ± 0.26 t/s tg128 against `--repack 0`
  445.17 ± 2.50 / 47.38 ± 0.03** - difference **-0.18 % / -0.04 %**, both smaller than the
  between-invocation spread of repeating the same arm (pp512 sd 2.04/2.50, range
  4.06/5.00; tg128 sd 0.26/0.03). The earlier single-invocation pair (435.59/47.07
  against 431.00/42.97) is superseded by these repeats.
- **b13810: default repack vs `--repack 0` was flat.** `results/b13810/results.json`
  (`docs/evidence/the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack.md`),
  same pack and flags, three invocations per arm, interleaved: **default
  436.98 ± 5.04 pp512 / 46.25 ± 1.79 tg128 against `--repack 0` 411.14 ± 59.38 /
  46.05 ± 1.54**; medians 436.50 vs 441.87 pp512 (+1.2 %) and 46.51 vs 46.59 tg128. The
  -5.9 % mean pp512 gap is one outlier invocation (342.70 t/s, arm 4; the other two
  repack0 invocations read 448.86 and 441.87), and every pp512 invocation carries a
  ±44.7-65.0 t/s (~13-15 %) within-run sd, about 12x the non-outlier arm gap. Verdict in
  the row: **flat within the measurement spread; the repack question remains unresolved
  on this pack and flags** (no build-level regression or gain from b13793 to b13810).
  Both rows carry only throughput; no quality or text-identity claim was measured.

## Readbacks and VOIDs recorded (re-checked 12-30, still open/unchanged)

- **`#33248` host MoE cache (`--moe-cache-host-mib`)**: first tag **`b13758`**
  (`#33248` disk-backed host cache; 512 MiB pinned chunks; `--moe-cache-fit` may pick
  it). **Engages only at `-ub` <= 32** (falls back to mmap at `-ub 1024` / with
  `ngram-mod`). Our `--cpu-moe` arms run `-ub 512` and are outside it; a row using it
  declares `-ub` and the host-tier line.
- **`#34469` (`--swa-full` keep-all cells, first tag `b13791`) and `#36076`
  closed-unretested**: `#36076` (`--swa-full` + RAM prompt cache silently changes
  output: 5/8 answers, logprob shift 1.744 vs 0/8, 0.015) was **closed 12-29T12:09:39Z
  by its reporter citing `#34469`, not independently retested on a release**. A
  `--swa-full` + RAM prompt-cache identity row keeps the VOID caveat until re-measured.
- **`#36187` / `#36188` Windows shared-GPU-memory prompt-cache OOM** (both open):
  Windows CUDA shared graphics memory (~half RAM, 15.56 GB on 32 GB) counts
  `cudaHostRegister` of a saved chat prompt cache, then a copy OOMs; fix PR `#36188`
  skips temporary host registration on Windows when the batched copy kernel is unused.
  Same class as our 10-22 WDDM shared-segment note; declare shared-segment usage / OOM
  with prompt-cache save.
- **`#36199` SWA unified KV multi-ubatch** (open): SWA model with `kv_unified=true`,
  `n_seq_max` 4, >512 new tokens in one batch drops window cells during `prepare()`
  (gemma-3-270m F16, M4, build 13368; 13/20 rounds logits differ, max 4.488); `-np 1`
  likely unaffected. Declare `kv_unified` and `n_seq_max` on any SWA row.
- **`#36124` / `#36127` K-quant encoder fp16 super-block scale underflow** (issue open,
  PR `#36127` open): `llama-quantize` K-quants from small-magnitude weights can erase a
  block (`d = 0`); encoder-only, our `q2_0` pack is not a K-quant encoder output.
- **`#36108` open with fix PR `#36160` open**: `--swa-full` shared-prefix multi-slot
  deadlock (`-np 4 -c 65536 -kvu --swa-full`); `--parallel 1` is not affected.
- **New in the b13802-b13812 builds (declared in §12):** `#35735` b13807 (HRX CI),
  `#35700` b13808 (disk prompt cache files mode 0600), `#36133` b13809 (`/completion`
  media marker in `/apply-template`), `#36115` b13810 (mtmd mobilenetv5 direct depthwise
  conv), `#36281` b13812 (OpenVINO fixes/perf, tag-only). None touches our single-GPU
  CPU-MoE `q2_0` or Qwen4 Q4_K_M llama-bench path.

## Method notes (API gotchas retained)

- `gh api repos/ggml-org/llama.cpp/releases?per_page=20` is the newest-by-`published_at`
  list; `releases/latest` returns only the non-prerelease `v1.2.0`.
- Tags must come from `git/matching-refs/tags/b138` (or `git/refs/tags/<name>`); the
  matching-refs prefix also matches older short names (`b1382`, `b1383`, `b1387`) -
  filter to `b138\d\d`.
- A release object can appear after the tag (b13806: 404 at 18:00Z 12-29, 36 assets at
  08:58Z 12-30), and an asset count can grow after publication (b13807: 1 asset).
- A tag can exist with **no** release object (b13812, b13803 absent): "newest tag" is
  not "newest stageable build". Latest wins at claim time: newest stageable is b13810,
  newest tag is b13812.

## Check run after the last edit

```
$ python tools/gate-llamacpp-b13810.py
gate: OK - llama.cpp gate names b13810 and its readbacks
exit 0

$ python tools/check-docs.py --root .
check-docs: 353 markdown file(s) under ...\the-llamacpp-gate-names-b13810-and-its-readbacks
check-docs: 60 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) `docs/evidence/the-llamacpp-gate-names-b13810-and-its-readbacks.md`
did not exist, so `tools/gate-llamacpp-b13810.py` failed with
`gate: FAIL - docs/evidence/the-llamacpp-gate-names-b13810-and-its-readbacks.md is missing`,
and `DECLARATION-TEMPLATE.md` still named the 12-29 gate `b13801`.

## Row-status note

The driver's own bookkeeping records the row; this evidence file is the proof for the
merge. No engine was started and no model was downloaded. `scripts/plan-status.ps1` is not
present in this worktree, so the one-line result is recorded in the turn note and here.
