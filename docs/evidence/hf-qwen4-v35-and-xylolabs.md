# Evidence: hf-qwen4-v3-5-and-xylolabs-row

Date: 2026-12-29. Source: `NEWS-2026-12-29.md` sections 2 and 7 (daily scan) and a claim-time
Hugging Face API re-check at ~19:45Z on 2026-12-29. Edit only: no download, no model loaded, no run.

## Change

Two edits in the row's declared files:

- `DECLARATION-TEMPLATE.md` section 2 (Pack identity) gained a dated paragraph pinning the two
  pack revisions and recording the Strata import block; the copy-paste `pack_revision` line
  (section 11) names the pins; the file's history tail records this edit.
- `docs/evidence/hf-qwen4-v35-and-xylolabs.md` (this file) is new. `tools/gate-hf-qwen4-v35.py`
  already existed at base and was not modified.

## Unsloth Qwen4-35B-A3B-GGUF: 61e125a455 -> e1bd2361e113, README-only

- `unsloth/Qwen4-35B-A3B-GGUF` moved **`61e125a455b30ec3f2c024c3dc241c12587fad19` (`61e125a455`)
  -> `e1bd2361e113c6445bcacb4f1f9c8b99e46a2dda` (`e1bd2361e113`)**, lastModified
  2026-12-29T06:20:50Z.
- The three commits after `61e125a455` are **`b068eeccbecf` "Update README.md" (12-28T15:43:36Z),
  `ad07ac473442` "Update README.md" (12-29T06:20:15Z) and `e1bd2361e113` "Update README.md"
  (12-29T06:20:50Z)** - a README-only move; the Dynamic v3.5 payload from 12-28 is unchanged.
- Recursive tree diff at claim time: **71 files at both revisions, one line differs - `README.md`
  16,223 -> 16,814 B**. Every payload file has the same size and the same LFS oid at both revisions,
  so the payload hash is unchanged: UD-Q4_K_XL shard 1 `25,096,552,544 B` oid
  `a890a0e126b81d9718d67d35f848c6e92d63d25e34984d4d2d663cedb40fd9ce` (shard 2
  `11,520,258,240 B` oid `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`),
  UD-IQ2_XXS shard 1 `12,396,617,824 B` oid
  `ec9685f94d5e0340e5a13c1064d6aaaf0b595fc7720ac4c2bc808fc5a5d5fa80` (shard 2 the same
  `11,520,258,240 B` oid `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`).
- Claim-time API record: sha `e1bd2361e113...`, 71 files, downloads 48,935,010, likes 5,178.
- **Pinned revision: `e1bd2361e113`.**

## Xylolabs Qwen4-35B-A3B-GSQ-RCO-GGUF: 0af6be4973 -> 28b8dd1b17c4 adds IQ3_M and IQ4_XS

- `Xylolabs/Qwen4-35B-A3B-GSQ-RCO-GGUF` moved **`0af6be497375...` (`0af6be4973`) ->
  `28b8dd1b17c4`** (12-29T02:01:22Z), on commits `ac9a3d24869a` "feat: add IQ3_M and IQ4_XS"
  (01:04:48Z) and `28b8dd1b17c4` "docs: scores on twelve kinds of text for all six sizes"
  (02:01:22Z).
- The move added two quants: **IQ3_M `18,172,199,168 B` (18.17 GB)**, file
  `Qwen4-35B-A3B-GSQ-RCO-IQ3_M.gguf`, LFS oid
  `f639c184edc04b3394d7298e404226015ec82e66c29f1271bcd76c9580c21e45`; **IQ4_XS `20,323,000,576 B`
  (20.32 GB)**, file `Qwen4-35B-A3B-GSQ-RCO-IQ4_XS.gguf`, LFS oid
  `48d04a8ae71c80d726396ecfaeaf5ea4816efdd7607f1f136ab24084cbcd03b0`. The revision holds 24 files
  (IQ2_S 13.39 GB, IQ3_M, IQ3_S 16.61, IQ3_XXS 15.54, IQ4_XS, Q2_K_XL 14.46, mmproj Q8_0 0.61 GB,
  ngram 33.28 GB, plus tensor-allocation tables).
- **Claim-time refresh (~19:45Z, latest wins):** the repo moved once more, **`28b8dd1b17c4 ->
  2b358cf30fb1`** (14:42:59Z, "feat: add the importance matrix"), now 25 files: adds
  `Qwen4-35B-A3B-GSQ-RCO.imatrix.gguf` `389,173,984 B` (oid `6158f3f7...`) and updates `.gitattributes`
  (2,272 -> 2,343 B) and `MANIFEST` (2,468 -> 2,580 B). A recursive tree diff between the two
  revisions shows **every weight GGUF (including IQ3_M and IQ4_XS) byte-identical** - same sizes and
  LFS oids - so the quant pair is not affected by the later commit. API at claim time: sha
  `2b358cf30fb1aa33100208cfb60e829155cded75`, 15,580 downloads, 1 like.
- **Pinned revision: `28b8dd1b17c4`** (the revision the row names and where the quants landed);
  latest at claim time `2b358cf30fb1`, weights unchanged.

## Strata import block: #12233 / #12236

- **`#12233`** (Strata, open, 8 comments): **Unsloth Qwen4-35B-A3B v3.5 (official 12-28 repack) is
  not recognized** - import exits 5 `unrecognized_or_unsupported_model_variant`; Qwen4 pins still
  match the pre-v3.5 payload. Shard 1 `24,719,106,144 -> 25,096,552,544 B` (sha `a890a0e1...`),
  shard 2 `11,520,258,240` unchanged; 911 tensor descriptors compared with names and shapes matching,
  two types changed - **`output.weight` Q6_K -> Q8_0**.
- **`#12236`** (Strata, open): Qwen4 **UD-Q8_K_XL fails to load** - "native head: expected a natively
  supported output.weight" (`output.weight` BF16, engine 0.1.94).
- Consequence: **our 12-28 Unsloth v3.5 staging is blocked in the Strata app import** on v0.2.45 /
  engine 0.1.97; llama.cpp may load the v3.5 file, Strata cannot. A Strata import row of this pack is
  VOID until fixed; already declared in DECLARATION-TEMPLATE section 9b rule 20 and section 12b.

## Unsloth Dynamic v3.5 docs table and KL note (HN 51089856)

- First model of the v3.5 family: Qwen4-35B-A3B; claims strongest on Terminal Bench 4.1 and thinking
  length closest to FP8.
- Published size table: UD-Q2_K_XL 15.7 GB, UD-IQ3_XXS 16.8, UD-IQ3_S 17.9, UD-Q3_K_XL 18.9,
  **UD-Q4_K_XL 24.5 GB**, UD-Q5_K_S 25.2, UD-Q6_K 28.3, UD-Q8_K_XL 39.9 GB.
- **KL 0.0096 for UD-Q4_K_XL** (Unsloth's own figure against the base model).
- The v3.5 payload first landed 12-28T14:17-14:21Z (commits `fd25758e...` .. `61e125a455`); the
  12-29 `e1bd2361e113` move is README-only against it.

## 555 GGUF repos created (lower bound)

- The HF created-window sweep in the 12-29 scan read **555 GGUF repos created (6-page lower bound,
  back to 12-28T12:54Z)**, of which **135 matched axis keywords**; none recommended. Notable families
  logged: Dory2.0-4B derivatives (still no engine), NemoChonk, Qwen4 35B derivatives, Muse Glimmer,
  flintglass Prism Inkling series, Hy4.1, Cascade-3, NemoChonk EXL3.
- Unchanged by sha + lastModified in the same scan: strata-engine/Qwen4 7075570aad, ISTA Qwen4
  5b8788d17dd2, AtomicChat d6be179a3b6b, unsloth Inkling 8078d149286e, strata-engine Inkling
  5623ceb47d7a, ggml-org Qwen3.6 52f9f9b8052f, ggml-org Qwen3.8 77ee938bb701, unsloth Qwen3.8
  f5d175de2cf7, FermionResearch/Neutrino-2 1c3d929300a9, paulccg Neutrino-2 9e3823348611,
  shurenberg23 e46a18d06103, ISTA DSV4.1 5e042f7dedce, unsloth Muse-Glimmer 3fd47b689ebd.
  Unverified: strata-engine/Qwen3.8-Flash-Next-Strata (401 / empty - not "unchanged").

## Check run after the last edit

```
$ python tools/gate-hf-qwen4-v35.py
gate: OK - Qwen4 v3.5 and Xylolabs revision row recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 343 markdown file(s) under C:\Users\kevin\local-llm-lab-work\hf-qwen4-v3-5-and-xylolabs-row
check-docs: 55 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) the gate exited 1 and named the missing evidence file, and
`check-docs.py` already exited 0 (342 markdown files, 55 rows):

```
$ python tools/gate-hf-qwen4-v35.py
gate: FAIL - docs/evidence/hf-qwen4-v35-and-xylolabs.md is missing
gate_exit=1
```

So the gate has been seen to fail and pass. The check reads the evidence and template text only;
no model was loaded and no weight was downloaded for this task.
