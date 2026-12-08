# Deleted 2026-12-07: Strata v0.1.39 and Qwen3.8 Flash Next Q2_0 staging

Both directories were removed from `C:\Users\kevin\ai_bench` on Kevin's instruction, to recover C: space after the
volume hit 0 bytes free earlier the same day.

| path | size | contents |
|---|---|---|
| `C:\Users\kevin\ai_bench\staged-strata-20261005` | 65.72 GB | Strata engine v0.1.39 (`engine-bin`, `engine-src`, `strata-windows-x64.zip`) and `Strata-data` (`packs\experts.bin` 31.64 GB + 23.42 GB, `dense.bin` 1.37 GB x2, `mtp` 6.5 GB) |
| `C:\Users\kevin\ai_bench\staged-strata-q2-0-20261007` | 62.71 GB | Qwen3.8-Flash-Next GSQ-RCO Q2_0 shards (36.24 GB + 27.88 GB) and `mmproj` 0.87 GB |

Measured: C: free 186.68 GB -> **315.15 GB**; D: unchanged at 127.47 GB. `fsutil hardlink list` on the Qwen shards and
mmproj showed one link each, so the whole directory size was freed; the Strata packs were likewise single-linked.

Provenance is preserved beside this file:

- `strata-20261005-STAGED.json` - engine repo `Niko1221/Strata`, tag `v0.1.39`, commit
  `6f32ec070f23ced9f50e704d854d775da52591ab`, asset sha256 `a862bcfa...3813a`.
- `qwen38-q2-20261007-staged.json` - repo `ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF`, revision
  `ed59f92082b1e93c0e96d60a8b11aab089b52f09`, per-shard sha256 and download URLs.

Both are re-fetchable from those records. Not deleted: the smaller `staged-strata-0.1.47`, `staged-strata-20261007` and
`staged-strata-20261008` directories (4.67 GB total), the candidate evidence, and every `candidates-*` ledger.
