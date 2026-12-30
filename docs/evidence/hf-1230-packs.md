# Evidence: the-hf-1230-uncensored-qwen4-and-glimmer-packs-are-recorded

Date: 2026-12-30. Source: the 2-hourly release poll `logs/release-poll-new.md` (run
2026-12-30 00:05:02 PST / 08:05Z) and a **claim-time Hugging Face API read** of all eight
repos at **2026-12-30T09:15Z UTC** (`/api/models/<repo>` plus
`/api/models/<repo>/tree/main?recursive=true`, same read repeated at 09:15:35Z for the
revision shas, gated flags and file counts). Edit/readback only: **no download, no
model loaded, no engine started, no run**.

## Change

- `docs/evidence/hf-1230-packs.md` (this file) is new.
- `DECLARATION-TEMPLATE.md` section 2 gained a dated 2026-12-30 paragraph recording the
  surveyed creations and stating that **no declaration was made** (nothing staged or
  downloaded, no `pack_revision` pin added); the provenance tail records this edit.
- `tools/gate-hf-1230.py` already existed at base and was not modified.

## Claim-time refresh (latest wins, 2026-12-30T09:15Z UTC)

All eight repos exist at claim time and **none is gated** (`gated: false` for every one;
no 404, nothing absent). Revisions are the full 40-character commit shas returned by the
API at claim time. "GGUF stageable" means at least one `.gguf` file is present in the
tree and the repo is ungated; "non-GGUF" means no `.gguf` file exists; "empty / not
stageable" means the repo has no weight files at all at claim time.

| Repo | Revision sha | Created (UTC) | Last modified (UTC) | Gated | Files | GGUF files | Classification |
|---|---|---|---|---|---:|---:|---|
| `Eyesix/Muse-Glimmer-1.5-30B-eoc-GGUF` | `8d59877d3b7190561cd3e08ac253c62a9e361425` | 2026-12-30T08:04:56Z | 2026-12-30T08:27:35Z | no | 3 | 1 | **GGUF stageable** (ungated) |
| `loyaltdsgrdg/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF` | `b431d85ae336ace87035b42344fc49fdab3966e4` | 2026-12-30T07:50:19Z | 2026-12-30T07:50:19Z | no | 54 | 46 | **GGUF stageable** (ungated, GSQ-RCO GGUF quants) |
| `SleeeepyZhou/Qwen4-35B-A3B-Core-6B-Uncensored` | `3eee92a789c6eca40e89bd9aff071ba1e0a93be8` | 2026-12-30T07:48:09Z | 2026-12-30T07:48:09Z | no | 1 | 0 | **Empty repo / not stageable** (only `.gitattributes`, README 404) |
| `yangyang686/NemoChonk-Nano-95B-oMLX-turbo` | `085cea370c693b72224eb1a270537a6d3e0f4db9` | 2026-12-30T07:58:43Z | 2026-12-30T07:58:45Z | no | 11 | 0 | **Non-GGUF** (oMLX patch scripts, no weights) |
| `xolang/xo-atlas-95b-a3b-mxfp4` | `997d2b7eece433f04c95807a2cc73be2c1bfaf2e` | 2026-12-30T07:55:59Z | 2026-12-30T07:56:30Z | no | 29 | 0 | **Non-GGUF** (MXFP4 safetensors + xollm runtime) |
| `sanlux/Qwen4-35B-A3B-Uncensored-MXFP8-Basalt` | `72501ce16b6399c94e1fe6b1a60a5f06c11f9f6a` | 2026-12-30T07:50:44Z | 2026-12-30T08:46:42Z | no | 4 | 0 | **Non-GGUF** (single `.basalt` pack) |
| `rSalone/Agent-Venus-125BA6B-uncensored-85GB-GGUF` | `9991d8a3b9680c674328703e0f8d5f59f4907313` | 2026-12-30T08:04:58Z | 2026-12-30T08:08:18Z | no | 3 | 0 | **GGUF-named but empty at claim time / not stageable** (README only, no `.gguf` uploaded) |
| `intel-ai/Inkling-2-Small-MXFP4-AutoRound` | `cd320c8906ab39f41c1e3687bb28196dc8d141c7` | 2026-12-30T08:01:39Z | 2026-12-30T08:02:27Z | no | 60 | 0 | **Non-GGUF** (24 MXFP4 safetensors shards + patches) |

## Per-repo detail

### Eyesix/Muse-Glimmer-1.5-30B-eoc-GGUF

- Revision `8d59877d3b7190561cd3e08ac253c62a9e361425`; created 2026-12-30T08:04:56Z,
  lastModified 08:27:35Z; `gated: false`; 3 files, 1 GGUF.
- Single file `Muse-Glimmer-1.5-30B-eoc.gguf` **10,384,134,400 B (10.38 GB)**, LFS oid
  `0cf13fd2e1ef5ee3cdfb90b1b0b55bb6424afbca4ed5bff97b3f9643cdbebf93`; 1 file
  `Muse-Glimmer-1.5-30B-eoc.gguf` is the whole model (no mmproj/sidecars).
- Licence apache-2.0; base `meta-models/Muse-Glimmer-1.5-30B`; README claims
  **2.982 bpw** effective, 81.4 % smaller than BF16, aimed at 16 GB unified-memory
  systems; llama.cpp/Ollama usage. Companion tier named: `Eyesix/Muse-Glimmer-1.5-30B-eoc-min-GGUF`.
- **Classification: GGUF stageable** (ungated). Not downloaded; not staged.

### loyaltdsgrdg/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF

- Revision `b431d85ae336ace87035b42344fc49fdab3966e4`; created and lastModified
  2026-12-30T07:50:19Z; `gated: false`; 54 files, 46 GGUF, 755,471,641,262 B total.
- **GSQ-RCO GGUF quants** at root (all two-shard, shared shard 2 11,520,258,240 B LFS oid
  `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`):
  **IQ2_S** 13,386,391,840 + 11,520,258,240 B; **IQ3_S** 16,613,949,728 + 11,520,258,240 B;
  **IQ3_XXS** 15,537,914,144 + 11,520,258,240 B; **Q2_K_XL** 14,462,927,136 + 11,520,258,240 B;
  **UD-IQ4_XS** 20,516,282,464 + 11,520,258,240 B; **UD-Q2_K_XL** 16,161,538,144 +
  11,520,258,240 B; **UD-Q3_K_XL** 19,360,743,520 + 11,520,258,240 B; **UD-Q4_K_XL**
  24,719,106,144 + 11,520,258,240 B; **UD-Q5_K_XL** 27,838,636,640 + 15,360,344,256 B;
  **UD-Q8_K_XL** 40,530,169,952 + 21,760,487,616 B.
  Plus `mmproj-Qwen4-35B-A3B-BF16.gguf` 902,822,144 B and a root LoRA
  `lora/Qwen4-35B-A3B-Uncensored-Heretic-v3-LoRA.gguf` 199,645,536 B.
- Older `v1/` (UD-Q4_K_XL pair + LoRA 139,269,920 B) and `v2/` (same quant set with 512-expert
  shard 2 21,760,487,616 B + LoRA 208,461,088 B) trees retained; licence apache-2.0;
  base `Qwen/Qwen4-35B-A3B`. README claims a custom Heretic fork, official 2026-12-07 MTP
  update, and v3 modifies 0 of 40 routed experts (44 2D projection tensors only).
- **Classification: GGUF stageable** (ungated, GSQ-RCO GGUF quants). Not downloaded; not staged.

### SleeeepyZhou/Qwen4-35B-A3B-Core-6B-Uncensored

- Revision `3eee92a789c6eca40e89bd9aff071ba1e0a93be8`; created and lastModified
  2026-12-30T07:48:09Z; `gated: false`; 1 file (`.gitattributes` 1,519 B), 0 GGUF.
- Raw README returns HTTP 404; no weights and no model card exist at claim time.
- **Classification: empty repo / not stageable, non-GGUF (no files)**. Not downloaded.

### yangyang686/NemoChonk-Nano-95B-oMLX-turbo

- Revision `085cea370c693b72224eb1a270537a6d3e0f4db9`; created 07:58:43Z, lastModified
  07:58:45Z; `gated: false`; 11 files, 0 GGUF, 63,698 B total.
- Files: `LICENSE`, `NOTICE`, `README.md`, `start.sh`, and six Python scripts under
  `turbo/` (`chondau.py`, `haimay.py`, `nhieucau.py`, `omlx_nhan.py`, `thua.py`, `vong.py`).
- README states explicitly **"There are no model weights here, only code"**; it is a patch
  for oMLX on Apple Silicon (M4 Max numbers: prompt 941 -> 1,190-1,361 tok/s), not a
  stageable model. Licence apache-2.0.
- **Classification: non-GGUF** (Apple MLX/oMLX code only). Not downloaded.

### xolang/xo-atlas-95b-a3b-mxfp4

- Revision `997d2b7eece433f04c95807a2cc73be2c1bfaf2e`; created 07:55:59Z, lastModified
  07:56:30Z; `gated: false`; 29 files, 0 GGUF, 53,565,275,978 B total (53,512,280,006 B
  safetensors).
- Format: 15 `model-0000N.safetensors` shards + `mtp.safetensors` 1,799,451,648 B +
  `engram-fp8/` adapter/token map + `config.json` + `bin/xollm-darwin-arm64.tar.gz` and
  `bin/xollm-windows-amd64.zip`. Licence `other` (`mistral-5-ecosystem-open-weight-license`);
  base `mistralai/NemoChonk-Nano-95B-A7B-Preview`.
- README warns that `mlx-lm`, `llama.cpp`, `Ollama`, `LM Studio` and `vLLM` **cannot load
  it directly**; it requires `xollm` (DTop-p adaptive routing, MXFP4 spine, MLX MTP,
  engram).
- **Classification: non-GGUF** (safetensors / xollm format, ~50 GiB, for 64-96 GB Apple
  Silicon or Vulkan workstations). Not downloaded.

### sanlux/Qwen4-35B-A3B-Uncensored-MXFP8-Basalt

- Revision `72501ce16b6399c94e1fe6b1a60a5f06c11f9f6a`; created 07:50:44Z, lastModified
  08:46:42Z; `gated: false`; 4 files, 0 GGUF, 61,741,685,731 B total.
- Single pack `Qwen4-35B-A3B-Uncensored-MXFP8.basalt` **61,741,666,707 B (57.50 GiB)**,
  LFS oid `2b6ee0736c3e71981afac1946f6eaf1e944de0c5dab48528f9900840a4c1b5a2`.
- Apache-2.0; base `OpenUncensored/Qwen4-35B-A3B-Uncensored` + `RadixArk/Qwen4-35B-A3B-Dflash2`;
  README says it needs **Basalt 0.7.0+** (NVIDIA Blackwell sm_120), built from
  OpenUncensored's abliterated Qwen4; adds MXFP8 + MTP + DFlash 2.
- **Classification: non-GGUF** (single `.basalt` native pack). Not downloaded.

### rSalone/Agent-Venus-125BA6B-uncensored-85GB-GGUF

- Revision `9991d8a3b9680c674328703e0f8d5f59f4907313`; created 08:04:58Z, lastModified
  08:08:18Z; `gated: false`; 3 files (`.gitattributes`, `LICENSE`, `README.md`),
  **0 GGUF files**, 7,621 B total.
- README advertises one file `Agent-Venus-125BA6B-uncensored-85GB.gguf`,
  **83,447,267,840 B**, SHA-256 `875c6753d8327506cf88fc0848f6fd38664b495dcb77df026221762c47d73dbe`,
  expert down IQ4_NL in 48 layers, gate/up IQ3_S/IQ3_XXS/IQ2_S mixes, run on one 32 GB GPU
  with Strata. Licence `other` (qwen-community-1.0); base `inclusionAI/Agent-Venus-125BA6B`.
- At claim time the file is **not present in the tree** (only README/LICENSE/.gitattributes),
  so it is **not stageable** yet; a refresh is needed once the upload lands.
- **Classification: GGUF-named but empty at claim time (not stageable, non-GGUF as stored)**.
  Not downloaded.

### intel-ai/Inkling-2-Small-MXFP4-AutoRound

- Revision `cd320c8906ab39f41c1e3687bb28196dc8d141c7`; created 08:01:39Z, lastModified
  08:02:27Z; `gated: false`; 60 files, 0 GGUF, 374,798,502,076 B total
  (374,768,275,544 B across 24 safetensors shards).
- Format: `mxfp4-pack-quantized` compressed-tensors / `llm_compressor` safetensors
  (`model-00001-of-00024.safetensors` .. `model-00024-of-00024.safetensors`), plus
  `patches/`, `tiktoken/`, eval results, configs. Apache-2.0;
  base `thinkingmachines/Inkling-2-Small` (resolved commit `885d78bfca61...`); AutoRound
  0.17.0 model-free conversion; README says stock `vLLM`/`transformers` need the included
  patches.
- **Classification: non-GGUF** (safetensors MXFP4, not llama.cpp/Ollama format). Not
  downloaded.

## Nothing downloaded, no declaration made

- **No download was made for any of the eight repos.** Only Hugging Face API JSON and the
  eight small READMEs were read; no weights, LFS blobs, or binaries were fetched.
- **DECLARATION-TEMPLATE.md records that no declaration was made**: none of these packs is
  staged, none enters a `pack_revision` pin, and no row was queued by this edit. The
  only GGUF-stageable candidates at claim time are `Eyesix/Muse-Glimmer-1.5-30B-eoc-GGUF`
  (10.38 GB, 2.982 bpw) and `loyaltdsgrdg/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`
  (GSQ-RCO quants, IQ2_S 24.91 GB pair up to UD-Q8_K_XL 62.29 GB pair); both stay
  candidate-only until a row names a download and D: space is checked.

## Check run after the last edit

```
$ python tools/gate-hf-1230.py
gate: OK - HF 12-30 packs recorded with revisions and classification
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 354 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-hf-1230-uncensored-qwen4-and-glimmer-packs-are-recorded
check-docs: 60 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) the gate exited 1 and named the missing evidence file:

```
$ python tools/gate-hf-1230.py
gate: FAIL - docs/evidence/hf-1230-packs.md is missing
gate_exit=1
```

The check reads the evidence and template text only; no model was loaded and no weight
was downloaded for this task.
