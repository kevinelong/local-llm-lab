# Evidence: hf-atomicchat-card-move-and-sweep-clusters

Date: 2026-12-31. Source: `NEWS-2026-12-31.md` section 7 (Hugging Face) and section 14
shortlist item 4. Edit/readback only: **no download, no model loaded, no engine
started, no run**. Claim-time refresh: live Hugging Face API reads on **2026-12-31
between 19:50Z and 19:58Z UTC** (`/api/models/<repo>`,
`/api/models/<repo>/tree/<rev>?recursive=true`, `/api/models/<repo>/commits/main`,
raw `README.md` at three revisions, and `search` existence checks).

## Change

- `docs/evidence/hf-atomicchat-card-move-and-sweep-clusters.md` (this file) is new.
- `DECLARATION-TEMPLATE.md` section 2 gained a dated 2026-12-31 paragraph recording
  the AtomicChat card-only revision move and the 12-31 sweep clusters, and stating
  that **no pack declaration changed** (nothing downloaded or staged, no new
  `pack_revision` pin); the Provenance tail records this edit.
- `tools/gate-hf-1231.py` already existed at base and was not modified.

## AtomicChat/Qwen4-35B-A3B-GGUF: the revision moved, card-only

The 12-31 scan recorded `AtomicChat/Qwen4-35B-A3B-GGUF` moving
`d6be179a3b6b -> 8e0c58c2d6f9` while every other tracked pack stayed unchanged.
The **claim-time refresh** confirms the head is still
**`8e0c58c2d6f9e7d6702cf4b4e00803530802c250`** (it did not move again):

| Readback (claim time, 2026-12-31 ~19:52Z UTC) | Value |
|---|---|
| `sha` | `8e0c58c2d6f9e7d6702cf4b4e00803530802c250` |
| `lastModified` | `2026-12-30T19:28:28.000Z` |
| `gated` / `private` | `false` / `false` |
| `siblings` (files) | 161 |
| tree entries (`recursive=true`) | **221** (60 directories + 161 files) |
| tree total bytes | **1,052,473,529,970 B** (unchanged) |
| downloads / likes | 1,375,148 / 208 |

Commits on `main` (newest first, claim time):

| Commit | Date (UTC) | Title |
|---|---|---|
| `8e0c58c2d6f9e7d6702cf4b4e00803530802c250` | 2026-12-30T19:28:28Z | Update the app link in the model card |
| `7b3fe564f40a77040a9ab92e8919d617279f6705` | 2026-12-30T15:43:01Z | Update the app link in the model card |
| `d6be179a3b6b9611b4a9e220afe36ac774a41db3` | 2026-12-25T13:09:44Z | Update the API link in the model card |

The tree read at each of the three revisions shows the move is **card-only**, and
at claim time it is in fact a **round-trip that leaves the tree byte-identical to
`d6be179a3b6b`**:

- `d6be179a3b6b -> 7b3fe564f4`: **1 path differs, `README.md`** (58,125 B, oid
  `f2175671b94b2dc13ac224711ff7fff23236c332`) -> (58,158 B, oid
  `7003193526c91ac63f2a54213b99d3895e157ba2`). The `README.md` diff changes **four
  link URLs** (lines 18, 24, 32, 89) from `https://atomic.chat/...` to
  `https://github.com/AtomicBot-ai/Atomic-Chat?...`.
- `7b3fe564f4 -> 8e0c58c2d6f9`: **1 path differs, `README.md`** (58,158 B, oid
  `7003193526c9...`) -> back to (58,125 B, oid `f2175671b94b...`).
- `d6be179a3b6b -> 8e0c58c2d6f9`: **0 paths differ** - every one of the 221 entries
  has the same oid and size, and the total is 1,052,473,529,970 B at all three
  revisions except the transient `7b3fe564f4` (+33 B on `README.md` only).

So a sha test sees the move and a size test does not; **no GGUF or other weight
file changed at any commit** (`README.md` is the only path that ever differed). The
same 221-entry tree total of 1,052,473,529,970 B matches the 12-25 record.

## Tracked list: otherwise unchanged by sha + lastModified

Every other tracked pack was re-read through `/api/models/<repo>` at claim time and
matches its recorded sha and lastModified:

| Repo | sha (12 chars) | lastModified (UTC) | downloads | Matches |
|---|---|---|---|---|
| `unsloth/Qwen4-35B-A3B-GGUF` | `e1bd2361e113` | 2026-12-29T06:20:50Z | 50,615,288 | yes (71 files) |
| `strata-engine/Qwen4-35B-A3B-Strata` | `7075570aadec` | 2026-12-10T09:05:17Z | 3,096,519 | yes |
| `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` | `5b8788d17dd2` | 2026-12-22T13:31:42Z | 8,377,118 | yes |
| `unsloth/Inkling-2-Mini-GGUF` | `8078d149286e` | 2026-11-23T16:29:50Z | 9,010,462 | yes (first read ConnectionResetError, retry ok) |
| `strata-engine/Inkling-2-Mini-Strata` | `5623ceb47d7a` | 2026-11-26T19:24:32Z | 3,179 | yes |
| `ggml-org/Qwen3.6-35B-A3B-GGUF` | `52f9f9b8052f` | 2026-11-12T11:11:39Z | 374,308 | yes |
| `ggml-org/Qwen3.8-Flash-Next-GGUF` | `77ee938bb701` | 2026-12-01T17:55:52Z | 56,836 | yes |
| `unsloth/Qwen3.8-Flash-Next-GGUF` | `f5d175de2cf7` | 2026-11-13T10:49:42Z | 9,812,729 | yes |
| `Xylolabs/Qwen4-35B-A3B-GSQ-RCO-GGUF` | `2b358cf30fb1` | 2026-12-29T14:42:59Z | 19,042 | yes |
| `FermionResearch/Neutrino-2` | `1c3d929300a9` | 2026-12-27T00:07:01Z | 19,361 | yes |
| `paulccg/Neutrino-2-GGUF` | `9e3823348611` | 2026-12-26T13:23:24Z | 15,530 | yes |
| `shurenberg23/Neutrino-2-GGUF` | `e46a18d06103` | 2026-12-25T19:55:21Z | 19,533 | yes |
| `strata-engine/Qwen3.8-Flash-Next-Strata` | - | - | - | **unverified**: HTTP 401 Unauthorized at claim time (third consecutive scan) - not "unchanged" |

## The 12-31 created-in-window sweep clusters

The scan's created-in-window sweep (Hugging Face `models?sort=createdAt`, new-1000
page, **12-30T08:53Z -> 12-31T14:28Z**, the 1000-row cap = **lower bound**) found
these cluster counts; only the clusters the acceptance names are repeated here, the
rest of the list stays in `NEWS-2026-12-31.md` section 7:

- **Qwen4: 13** repos
- **Muse-Glimmer: 13** repos
- **DeepSeek: 12** repos (V4.1-Flash-1214 waves: QuantWise-v5-Basalt,
  FITQ2-2.96bpw, BVT HYB E4M3, DSpine2-FLARE, Engram-CP2)
- **MiniCPM: 8** repos (MiniCPM-o 5.5 Uncensored, NVFP4, ROCmFPX; MiniCPM5-15B-A2.5B
  RP-Uncensored i1)
- **Strata: 4** repos - the new `Asystemoffields/*-StrataMoE` family (Qwen4-35B-A3B,
  Qwen3.6-35B-A3B, DeepSeek-Coder-V2-Lite, DeepSeek-V2-Lite)
- **Xylolabs GLM-5.4-Basalt** (`Xylolabs/GLM-5.4-Basalt`)
- **Dory2.0 4B CPU ports** (`MattBright/Dory2.0-4B-CPU-optimised`,
  `AegonInfer/Nemotron-Dory2.0-4B-S`); Dory 3 repos in the window
- also counted in the window (for context): Gemma 8, Qwen3.8 5, NemoChonk 3, Ling-3,
  Inkling 3, Hy4 3, Cascade 1

Claim-time existence/spelling checks (HF model API and search) against the named
examples:

| Repo | sha | created (UTC) | lastModified (UTC) | files | downloads |
|---|---|---|---|---|---:|---:|
| `Asystemoffields/Qwen4-35B-A3B-StrataMoE` | `04e1c28ba599410eb426654e648c08afa96ccd01` | 2026-12-31T09:19:56Z | 2026-12-31T09:41:51Z | 4 | 0 |
| `Asystemoffields/Qwen3.6-35B-A3B-StrataMoE` | `c50feaeba4af615b336991f9f1adfca1542aa6a3` | 2026-12-31T09:48:37Z | 2026-12-31T18:37:08Z | 4 | 0 |
| `Asystemoffields/DeepSeek-Coder-V2-Lite-Instruct-StrataMoE` | `e78c15b8615420a0f9d6932403676be6f783bf1a` | 2026-12-31T09:11:03Z | 2026-12-31T09:19:53Z | 4 | 0 |
| `Asystemoffields/DeepSeek-V2-Lite-Chat-StrataMoE` | `2cc3eb9c59b9e79ebd34ea0eab5b0b5f6725a2e6` | 2026-12-31T10:07:40Z | 2026-12-31T10:13:54Z | 4 | 0 |
| `MattBright/Dory2.0-4B-CPU-optimised` | `84d96f0fc6b216aa10548a6e89e4e6d5c72b7d08` | 2026-12-31T08:59:45Z | 2026-12-31T11:02:44Z | 5 | 0 |
| `Xylolabs/GLM-5.4-Basalt` | `001de288d9ba198aa94e26dfc09b80ee53c02c86` | 2026-12-31T13:33:15Z | 2026-12-31T13:58:00Z | 11 | 0 |

`search=Asystemoffields` returned **15 repos** at claim time (so the family has
grown past the 4 the scan counted inside its window; all with 0 downloads).

**None recommended**: all are unmeasured derivatives; the Dory2.0 4B CPU build is a
third-party port of a model with no installed engine path (`#32766` and Strata
`#11173` still open).

## Nothing downloaded, no declaration changed

- **No download was taken** for any of these repos: only Hugging Face API JSON and
  the small `README.md` text at three revisions were read; no weights, LFS blobs or
  binaries were fetched.
- **DECLARATION-TEMPLATE.md records that no pack declaration changed** (dated
  2026-12-31, section 2): `AtomicChat/Qwen4-35B-A3B-GGUF` is a Hub watch entry whose
  bytes at `8e0c58c2d6f9` are identical to `d6be179a3b6b` (0 differing tree paths),
  so no `pack_revision` pin changes; no sweep-cluster repo is staged or queued, and
  no row names a download from this edit.

## Check run after the last edit

(base, before the edit)

```
$ python tools/gate-hf-1231.py
gate: FAIL - docs/evidence/hf-atomicchat-card-move-and-sweep-clusters.md is missing
gate_exit=1

$ python tools/check-docs.py --root .
check-docs: 358 markdown file(s) under C:\Users\kevin\local-llm-lab-work\hf-atomicchat-card-move-and-sweep-clusters
check-docs: 66 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

(after the edit; both gates re-run after this block was added and read the same)

```
$ python tools/gate-hf-1231.py
gate: OK - AtomicChat card move and sweep clusters recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 359 markdown file(s) under C:\Users\kevin\local-llm-lab-work\hf-atomicchat-card-move-and-sweep-clusters
check-docs: 66 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

The checks read repository text only; no model was loaded, no engine started and no
weight was downloaded for this task.
