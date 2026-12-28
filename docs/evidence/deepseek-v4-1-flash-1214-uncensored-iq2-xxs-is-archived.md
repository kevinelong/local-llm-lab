# Evidence: deepseek-v4-1-flash-1214-uncensored-iq2-xxs-is-archived

Date: 2026-12-28. Row: `docs/rows/deepseek-v4-1-flash-1214-uncensored-iq2-xxs-is-archived.json`
("DeepSeek V4.1 Flash 1214 Uncensored IQ2_XXS (198.85 GiB, 10 shards) is archived to D: with per-file
sha256 verification and a manifest; not loaded or run").
Result JSON: `results/deepseek-1214-uncensored-archive-2026-12-28.json`.

**Outcome: the smallest published pack of DeepSeek V4.1 Flash 1214 Uncensored
(`Xylolabs/DeepSeek-V4.1-Flash-1214-Uncensored-GGUF`, quant IQ2_XXS, 10 shards, 213,512,115,296 bytes =
198.85 GiB) was archived to D: with every shard's sha256 verified against the HF LFS oids and a manifest
written beside the files. This is an archive-only row: the pack was not loaded, not benchmarked, and no
model was run.**

## Pack and destination

| field | value |
|---|---|
| repo | `Xylolabs/DeepSeek-V4.1-Flash-1214-Uncensored-GGUF` |
| revision | `4fa29e0843aaafb08144969725ea8f04a37cfa67` (lastModified 2026-12-28T14:57:18Z) |
| quant | IQ2_XXS |
| shards | 10 (`IQ2_XXS/DeepSeek-V4.1-Flash-1214-Uncensored-IQ2_XXS-0000N-of-00010.gguf`) |
| total size | 213,512,115,296 bytes (198.849 GiB) |
| destination | `D:/models/deepseek-v4-1-flash-1214-uncensored-iq2-xxs` (shards under `IQ2_XXS/`) |
| manifest | `D:/models/deepseek-v4-1-flash-1214-uncensored-iq2-xxs/manifest.json` and `SHA256SUMS.txt` |
| download log | `D:/models/deepseek-v4-1-flash-1214-uncensored-iq2-xxs/download.log` |

## Free-disk check

Free disk on D: was measured with `shutil.disk_usage('D:/')` before the download started and again after
all shards were verified:

| point | UTC | D: free bytes | D: free GiB |
|---|---:|---:|---:|
| before download | 2026-12-28T20:02:48Z | 253,840,322,560 | 236.407 |
| after download and verification | 2026-12-28T20:44:24Z | 40,328,163,328 | 37.559 |

D: held 236.4 GiB free against a 198.85 GiB pack, leaving 37.56 GiB free; the download finished in
~39.5 minutes using `HF_HUB_ENABLE_HF_TRANSFER=1 hf download ... --revision
4fa29e0843aaafb08144969725ea8f04a37cfa67 --include "IQ2_XXS/*.gguf" --local-dir ...` (exit 0). No other
drive was written.

## Per-file sha256 verification

Each shard's size was checked and its local `sha256sum` (computed by `hashlib.sha256` over the full file)
was compared against the HF LFS `oid` from the revision-pinned tree API
(`/api/models/Xylolabs/DeepSeek-V4.1-Flash-1214-Uncensored-GGUF/tree/main?recursive=true&revision=4fa29e0843aaafb08144969725ea8f04a37cfa67`).
All 10 matched, and the sizes sum to the expected total:

| shard | bytes | sha256 (HF LFS oid = local) |
|---|---:|---|
| 00001 | 5,779,328 | `15d0a139805fd2281fefbf3e34e609faeff9b71a628a010b458325a803fca146` |
| 00002 | 20,398,429,344 | `1b72f7531a0524a06ddafb5798aefb301f0b70a2282f75ccf1c52f84529b46f5` |
| 00003 | 18,262,928,512 | `db0fef180f127370612f29dc73eaad9b7dc12b8c83bebeb8fae459e072632e12` |
| 00004 | 18,241,495,296 | `9393beb5105abd627168d0e85671edda0b805c2093e44881854beada4136ba93` |
| 00005 | 18,257,685,664 | `6f4514af8c89a19ee213e502b0c1e9e1be4777f80fe069c4367f311b36bcc1f9` |
| 00006 | 18,252,308,896 | `b7c88536471c8a1d0e0c3053786d48907d398783b75c4ae04fc3c4cdfa3982d4` |
| 00007 | 18,252,308,896 | `23169f331d2b2996a24cc06295a4394e97a4f195556a444bc919ed84ccc5d3e3` |
| 00008 | 18,263,122,464 | `ab351946e38b37b3aace53d1ecf267aea8ccc2cb99ad4da91f47d00596b64e74` |
| 00009 | 19,064,137,280 | `4b9419e096a080c8450ae2db6842c8f982ebea9cdbfd4eac96821d19822264c5` |
| 00010 | 64,513,919,616 | `0d2bf604eadcc4de52b4a740605fc7de0ad83f3db87165dbb3af94c19405e21a` |
| **total** | **213,512,115,296** | all 10 verified |

The manifest (`manifest.json`) records the repo, revision, quant, each shard's name/path/size/sha256, the
verified local digest and the total; `SHA256SUMS.txt` lists the standard `sha256sum` lines for the shards.

## Nothing was loaded or run

- Not loaded into any engine; no GPU or host RAM was allocated for weights.
- Not benchmarked: no prompt, no generation, no inference workload ran for this row.
- Not run: `run=false`, `loaded=false`, `benchmarked=false` in the result JSON.

This entry is archive-only (the pack is 198.85 GiB against 12 GB VRAM and cannot run here).

## Gate

`python tools/gate-deepseek-archive.py` exits 0 (checks the result JSON fields, the 10 shards, the total,
free disk before > pack > free disk after, destination on D:, and this note's statements); `python
tools/check-docs.py --root .` exits 0.
