# Evidence: gate-llamacpp-newest-tag-and-its-readbacks

Date: 2026-12-31. Source: `NEWS-2026-12-31.md` sections 1, 13, 14 and 15; and a live
GitHub API re-check at claim time (2026-12-31T19:45Z UTC). Edit only: **no download,
build, engine start or benchmark was taken for this row.**

## Change

`DECLARATION-TEMPLATE.md` now names the 2026-12-31 llama.cpp build gate, superseding
the 12-30 gate `b13810`, and records the 12-31 tag/release map and the readbacks/VOIDs:

- Section 1 `llama_cpp_version` row: the build gate is **`b13876`** (newest tag and
  newest release, commit `6ea86e84164929ef675bc0dbbfaef131f9117427`, tree 18:19:59Z,
  published **2026-12-31T18:47:34Z**, **35 assets**, `#36074`), superseding `b13810`;
  `v1.3.0` is a real release (2026-12-31T14:33:09Z, 1 source asset) whose `#36418` bump
  is `b13865`; the 12-31 tag/release map (b13833-b13876); the readbacks/VOIDs from
  `NEWS-2026-12-31.md` section 13; the measured flat repack rows are kept as the
  12-30 gate's builds (no repack run was taken for `b13876`).
- Section 6 gained `llama_cpp_build_gate_1231` (full gate statement, v1.3.0, map
  summary, readbacks/VOIDs); `llama_cpp_build_gate_1230` stays as history.
- Section 11 copy-paste block: `llama_cpp_gate: "b13876"` with the claim-time tags in
  the comment.
- Section 12 gained one boundary row for the b13837-b13866 changes and the
  `#36351` VOID on builds >= `b13842` plus the open readbacks.
- The provenance paragraph records the 2026-12-31 addition and that no run was taken.
- `tools/gate-llamacpp-1231.py` checks the evidence, the declaration gate line (b13876
  named, b13810 marked superseded), the readbacks and the claim-time refresh.

## Claim-time refresh (latest wins)

Live API reads at 2026-12-31T19:45Z UTC
(`gh api repos/ggml-org/llama.cpp/releases?per_page=100`,
`git/matching-refs/tags/b138`, `commits/<tag>`, `compare`, `releases/tags/v1.3.0`,
`releases/latest`, `issues/<n>`):

- **Newest tag and newest release: `b13876`** - commit
  `6ea86e84164929ef675bc0dbbfaef131f9117427` (18:19:59Z,
  `sycl: stop the DPAS FA kernel at the end of each grouped K/V row list (#36074)`),
  published **2026-12-31T18:47:34Z**, **35 assets**, `prerelease: true` (all rolling
  b-tags are prereleases by construction). `compare/b13876...master` is **identical**,
  so `b13876` = `master`. It is the newest build with Windows CUDA assets and is the
  build gate.
- **`v1.3.0` is now a real release**: created 2026-12-31T14:33:03Z, published
  **2026-12-31T14:33:09Z**, `prerelease: false`, **1 source asset**
  (`nightly-tag.txt`, 7 B). `releases/latest` = `v1.3.0`. The `#36418` bump
  (`llama.cpp : bump version to 1.3.0`, merged 2026-12-31T13:50:46Z) is carried by
  **`b13865`** (`f1abd29bce`, commit 13:51:02Z), whose release object is published
  **14:33:22Z** with 35 assets. The 12-31 scan (14:30Z) read `b13865` as **tag-only**
  (release 404) and no v1.3.0 release; both landed 12 s apart at 14:33Z, minutes after
  that scan closed - the tag-before-release pattern recorded 12-15 and 12-22.
- **The 12-31 scan's items stand and are updated by the refresh**: the scan saw newest
  **`b13863`** (12-31T14:00:52Z, 35 assets, `13deddeab3`, `sync : ggml`) and tag-only
  `b13865`; at 19:45Z the newest is `b13876` and `b13865` has its 35-asset release.
- `#36345` (DFly2 with quantized KV cache + mmproj) was **master-only** at the 12-31
  scan (`7d9b57b782`); at the refresh that commit **is `b13866`** (release
  2026-12-31T14:46:49Z, 35 assets), so it is in a tag from `b13866` onward.
- Absent numbers in the range (no tag, no release): `b13834`, `b13835`, `b13859`,
  `b13860`, `b13861`, `b13862`, `b13864`, `b13867`, `b13872`, `b13873`.

## 12-31 tag/release map for b13833 through b13876

**34 tags, 34 release objects** in the range; **35 assets each except `b13836`
(1 asset: `cudart-llama-b13836-bin-ubuntu-cuda-12.8-x64.tar.gz` only, no Windows
build)**. Commit shas are the tag object targets; tree times from `commits/<tag>`,
published times from the releases list:

| tag | commit | tree time (UTC) | published (UTC) | assets | PR / change |
|---|---|---|---:|---:|---|
| b13833 | 2a9fb59e7b | 2026-12-30T13:56:08Z | 2026-12-30T14:48:33Z | 35 | `#35351` SYCL: merge fp32 & fp16 code path in one built package |
| b13836 | 0447d8f3f1 | 2026-12-30T15:18:29Z | 2026-12-30T16:02:41Z | **1** | `#36126` CUDA: add fusion debug API for test-fusion |
| b13837 | 46974534e2 | 2026-12-30T16:21:36Z | 2026-12-30T16:53:48Z | 35 | **`#36267` CUDA: do not read misaligned MUL_MAT views in pairs (fix)** |
| b13838 | 1a8720b6ac | 2026-12-30T17:56:31Z | 2026-12-30T18:24:12Z | 35 | `#35597` server: do not share prompt between questions on non-causal decision models |
| b13839 | 1c95548286 | 2026-12-30T18:20:01Z | 2026-12-30T18:49:19Z | 35 | `#36324` tests: use the MUL_MAT error limit in test_mul_mat_vec_strided |
| b13840 | 4943bdb97e | 2026-12-30T18:44:04Z | 2026-12-30T19:08:17Z | 35 | `#36333` jinja: handle negative width in indent filter |
| b13841 | f9400339c0 | 2026-12-30T19:11:11Z | 2026-12-30T19:45:22Z | 35 | **`#35929` speculative: add native DFly2 drafting for HY4 Flash** |
| b13842 | 627e27c65c | 2026-12-30T19:18:00Z | 2026-12-30T20:01:57Z | 35 | `#36248` server: wake the yield worker only when a task is queued |
| b13843 | d2b107c85f | 2026-12-30T22:25:58Z | 2026-12-30T22:52:57Z | 35 | **`#35853` server: fix Anthropic `/v1/messages` streaming content block lifecycle** |
| b13844 | 4a14631660 | 2026-12-30T23:39:07Z | 2026-12-31T00:04:10Z | 35 | `#33607` mtmd: add core support for Granite Docling V2 (part 1) |
| b13845 | c3aa3983ec | 2026-12-31T02:32:06Z | 2026-12-31T03:21:48Z | 35 | `#35830` sycl: remove pragmas used to suppress compiler warnings |
| b13846 | 5c5040fe46 | 2026-12-31T02:32:54Z | 2026-12-31T03:35:56Z | 35 | `#35256` sycl: rank each top_k_rows pick in its own sub-group |
| b13847 | a5c78a0e66 | 2026-12-31T02:33:49Z | 2026-12-31T03:51:46Z | 35 | `#36144` sycl: fix SSM_CONV for non-contiguous inputs |
| b13848 | 5f650e9858 | 2026-12-31T02:34:24Z | 2026-12-31T04:10:31Z | 35 | `#35472` sycl: replace deprecated barrier with group_barrier, tidy warnings |
| b13849 | 43f93ee8f1 | 2026-12-31T02:35:24Z | 2026-12-31T04:41:47Z | 35 | `#36010` sycl: fix alignment of bf16 in MAT_MUL m=1,k=1 oneDNN path |
| b13850 | 75a8b7209d | 2026-12-31T05:43:10Z | 2026-12-31T06:17:03Z | 35 | `#36316` vulkan: use radix select for more TOP_K shapes |
| b13851 | 328e4c9272 | 2026-12-31T05:46:40Z | 2026-12-31T06:36:22Z | 35 | `#35859` vulkan: optimize matrix-vector multiplications for Intel Xe2 |
| b13852 | 9bee005774 | 2026-12-31T06:30:46Z | 2026-12-31T06:52:26Z | 35 | `#36373` openvino: resolve view inputs in SSM_CONV |
| b13853 | 12994e6f6b | 2026-12-31T09:27:27Z | 2026-12-31T12:06:28Z | 35 | **`#36325` CUDA: avoid F16 overflow of the flash attention accumulators** |
| b13854 | 6333c16d0b | 2026-12-31T09:57:01Z | 2026-12-31T12:27:33Z | 35 | `#36349` jinja: support multiple attributes in sort |
| b13855 | 2698071151 | 2026-12-31T10:25:16Z | 2026-12-31T12:46:12Z | 35 | `#36261` mtmd: use direct depthwise conv in yasa2 |
| b13856 | d360e91ee6 | 2026-12-31T10:54:03Z | 2026-12-31T13:08:54Z | 35 | `#36384` metal: fix misaligned MUL_MAT views |
| b13857 | 456ae7db98 | 2026-12-31T10:54:10Z | 2026-12-31T13:28:12Z | 35 | `#36385` metal: use F32 accumulator for BF16 flash attention |
| b13858 | c5d32a1369 | 2026-12-31T11:19:17Z | 2026-12-31T13:42:47Z | 35 | `#36400` jinja: allow `default()` without a fallback value |
| b13863 | 13deddeab3 | 2026-12-31T13:16:54Z | 2026-12-31T14:00:52Z | 35 | `sync : ggml` (the 12-31 scan's newest release) |
| b13865 | f1abd29bce | 2026-12-31T13:51:02Z | 2026-12-31T14:33:22Z | 35 | `#36382` jinja negative step/none slice **+ carries `#36418` v1.3.0 bump** (tag-only at the 12-31 scan) |
| b13866 | 7d9b57b782 | 2026-12-31T14:01:30Z | 2026-12-31T14:46:49Z | 35 | **`#36345` speculative: DFly2 with a quantized KV cache and an mmproj** (master-only at the scan) |
| b13868 | 23db1f55f1 | 2026-12-31T15:40:17Z | 2026-12-31T16:11:13Z | 35 | `#36424` jinja: ignore none attribute in array filters |
| b13869 | 08b5e678f2 | 2026-12-31T15:51:37Z | 2026-12-31T16:32:31Z | 35 | `#36426` jinja: accept integer indices in selectattr/rejectattr |
| b13870 | 621e704f51 | 2026-12-31T16:34:16Z | 2026-12-31T17:13:22Z | 35 | `#34984` vulkan: add the lookup, fill and book ops of the MoE cache |
| b13871 | 10bca5f406 | 2026-12-31T16:34:51Z | 2026-12-31T17:36:03Z | 35 | `#35120` mtmd: bound decoded image dimensions in helper |
| b13874 | 7b4e98e2c4 | 2026-12-31T17:21:13Z | 2026-12-31T18:10:31Z | 35 | `#36405` vulkan: fix Xe2 architecture constant in the int8 coopmat matmul shader |
| b13875 | 08bf0f4655 | 2026-12-31T17:31:43Z | 2026-12-31T18:26:55Z | 35 | `#36435` jinja: support the `le` test and comparison aliases in filters |
| **b13876** | **6ea86e8416** | 2026-12-31T18:19:59Z | **2026-12-31T18:47:34Z** | **35** | **`#36074` sycl: stop the DPAS FA kernel at the end of each grouped K/V row list (= `master`)** |

Notes for a later reader:

- **Tag-only at the scan is not tag-only at the claim time.** `b13865` answered release
  404 at the 12-31 scan and got its 35-asset release at 14:33:22Z; every other tag in
  the range also has a release object now. A row's gate names the newest tag **at its
  own claim time**, and the gate script accepts any tag >= `b13876`.
- **`b13836` is a 1-asset release** (Ubuntu cudart only) - not a Windows stageable
  build. All other releases in the range carry the 35-asset set (Windows CUDA 13.5
  included).
- `compare/b13833...b13876` = ahead 43, behind 0; `compare/b13876...master` =
  identical.
- No repack, benchmark, or quality run was taken on `b13876`; the measured flat
  repack pairs stay the 12-30 gate's builds (`results/b13793/repack-repeats.json`,
  `results/b13810/results.json`).

## Readbacks and VOIDs recorded (issue state checked live 12-31T19:45Z UTC)

- **`#36267` fixed in `b13837`** (closed 2026-12-30T16:21:37Z): CUDA no longer reads
  misaligned `MUL_MAT` views in pairs. The 12-30 gate's defect row lifts at `b13837`.
- **`#35929` in `b13841`** (closed 2026-12-30T19:11:12Z): native DFly2 drafting for
  HY4 Flash.
- **`#35853` in `b13843`** (closed 2026-12-30T22:25:59Z): Anthropic `/v1/messages`
  streaming content-block lifecycle fix.
- **`#36325` in `b13853`** (closed 2026-12-31T09:27:28Z): CUDA avoids F16 overflow of
  the flash attention accumulators - a numerics change on the CUDA FA path; a row
  crossing `b13853` cannot claim text identity from an older build on that path.
- **`#36345` in `b13866`** (closed 2026-12-31T14:01:31Z): DFly2 with a quantized KV
  cache and an mmproj. At the 12-31 scan this was **master-only** (not in a tag); the
  commit `7d9b57b782` is `b13866`, so it is legal from `b13866` onward.
- **VOID/readback `#36351` (open, `#36375` and `#36415` open PRs):** on builds
  **>= `b13842`** the server erases all context checkpoints between the oldest one
  and the last `--ctx-checkpoints-min-step` tokens on a **side branch** (a cached
  count of 1 against 9,065 in the report). A multi-turn `cached_tokens` / `reused`
  row on a build >= `b13842` **must declare the build and
  `--ctx-checkpoints-min-step`** until `#36375` or `#36415` lands.
- **`#36342` (open):** MoE-cache timing side channel - with `--moe-cache-fit` and a
  single slot, timing recovers the expert choice in 628/630 cases. Not a rate change;
  recorded as a privacy/side-channel property on cache rows (single-slot rate
  unaffected per `#35857`).
- **`#36379` (open):** `quantize_q8_0` ignores imatrix (`(void)quant_weights`).
  Quantizer-side only; the staged `q2_0` pack and any prebuilt Q8_0 GGUF are not
  affected. Twin in `ik_llama.cpp` `#3417`.
- **`#36378` (open PR):** `-ctki` / `--cache-type-k-indexer` for sparse-attention
  indexers (not merged into any tag at this read).
- **`#36376` (open):** GPT-OSS midnight template writes the date and invalidates the
  prompt cache; workaround `--chat-template-file`.
- **`#36365` / `#36366` / `#36368` (open / open / closed 2026-12-31T03:09:47Z):**
  `/infill` can build a prompt that exceeds the context; workaround `-b < -c`.
- **Not ours (not sm_120 / not our card):** `#36410` (HIP on Windows saturates GPU,
  starves DWM), `#36330` (AMD Windows incorrect free-VRAM probe spills into shared
  memory), `#36331` (open PR, CUDA few-row MMQ for IQ2_XXS/IQ2_XS/IQ2_S/IQ3_XXS - no
  tag, not our Q4_K_M/`q2_0` arms), `#36409` (sm_89 `ldmatrix` stale-address race in
  fattn-mma f16, not sm_120).
- **Older readbacks re-checked and unchanged:** `#33248` host MoE cache
  (`--moe-cache-host-mib`, first tag `b13758`, engages only at `-ub` <= 32), `#34469`
  (`b13791`) / `#36076` closed-unretested, `#36187`/`#36188` Windows shared-GPU-memory
  prompt-cache OOM, `#36199` SWA unified KV multi-ubatch, `#36124`/`#36127` K-quant
  underflow, `#36108`/`#36160` prefix-share deadlock.
- **`#36418`** (bump to 1.3.0) closed 2026-12-31T13:50:46Z; `v1.3.0` release exists
  (1 source asset `nightly-tag.txt`, 7 B) - a versioned release is a name, not a
  boundary: `v1.3.0`'s tree is `b13865`'s commit `f1abd29bce`.

## Method notes (API gotchas retained)

- `gh api repos/ggml-org/llama.cpp/releases?per_page=100` is the newest-by-`published_at`
  list; `releases/latest` returns only the **non-prerelease** `v1.3.0` (it returned
  `v1.2.0` until 2026-12-31T14:33:09Z, so "newest release" must come from the list,
  not `latest`).
- Tags come from `git/matching-refs/tags/b138`; filter to `b138\d\d` (the prefix also
  matches older short names).
- `gh api .../releases/tags/v1.3.0` returns the release object with 1 asset and
  `prerelease: false`; `gh --jq` on this host strips inner double quotes, so issue
  state was read in Python from the raw JSON.
- A tag can be **tag-only at one read and released hours (or minutes) later**
  (`b13865`: 404 at 14:30Z, 35 assets at 14:33:22Z; `v1.3.0` at 14:33:09Z) - latest
  wins at claim time.
- Issue/PR numbers above 36000 mix PRs and issues; `pull_request` presence
  distinguishes them (checked for each number cited here).

## Check run after the last edit

```
$ python tools/gate-llamacpp-1231.py
gate: OK - llama.cpp build gate names b13876 and its readbacks
exit 0

$ python tools/check-docs.py --root .
check-docs: 357 markdown file(s) under ...\gate-llamacpp-newest-tag-and-its-readbacks
check-docs: 66 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
exit 0
```

At base (before the edit) `docs/evidence/gate-llamacpp-newest-tag-and-its-readbacks.md`
did not exist, so `tools/gate-llamacpp-1231.py` failed with
`gate: FAIL - docs/evidence/gate-llamacpp-newest-tag-and-its-readbacks.md is missing`,
and `DECLARATION-TEMPLATE.md` still named the 12-30 gate `b13810`.

## Row-status note

The driver's own bookkeeping records the row; this evidence file is the proof for the
merge. No engine was started and no model was downloaded. `scripts/plan-status.ps1` is not
present in this worktree, so the one-line result is recorded in the turn note and here.
