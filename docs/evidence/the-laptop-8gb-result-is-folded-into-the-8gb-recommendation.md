# Evidence: the-laptop-8gb-result-is-folded-into-the-8gb-recommendation

Date: 2026-12-29. Source: `results/laptop-8gb-2026-12-28.json` (committed cf6db2d,
arrived through the repo from the laptop). Edit only; no download, engine start, or
benchmark was run for this row.

## Change

`docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md`, "Recommendations - laptop (8 GB VRAM RTX)":

- The intro no longer says "No first-party measurement exists on it yet"; it cites
  `results/laptop-8gb-2026-12-28.json` and keeps the third-party rigs as same-shape
  references only.
- New subsection **"First-party: RTX 4060 Laptop 8 GB, 15.65 GiB RAM, i9-13950HX
  (measured 2026-12-28)"** names the machine (NVIDIA GeForce RTX 4060 Laptop GPU, 8188
  MiB VRAM, 15.65 GiB RAM, 13th Gen Intel Core i9-13950HX, 16 threads, Windows
  10.0.26340), the model (unsloth/Qwen4-35B-A3B-GGUF UD-IQ2_XXS, 23,916,876,064 B, 2
  shards, sha256-verified), the engine (llama.cpp b13762, commit 5b90097e9, CUDA 13.5
  Windows x64) and the `llama-bench` flags `-t 16 -fa on -b 2048 -ub 512 -p 512 -n 128 -r 3`.
- An arm table records all four arms from the JSON:
  - **`-ncmoe 28`** hybrid, 13/41 MoE layers on GPU, C: NVMe: **259.49 pp512 / 35.34 tg128**
    (winning arm);
  - **`-ot "\.ffn_.*_exps\.=CPU"`** on **C: NVMe**: **242.16 / 23.18**;
  - the same **`-ot exps=CPU`** on **D: SD card** (Realtek PCIE Card Reader, 92.6 MB/s):
    **36.66 / 10.68**;
  - naive `-ngl 10` on C: NVMe: 88.21 / 12.69.
- **NVMe-not-SD-card rule** is kept as an explicit bullet: same arm 36.66/10.68 on the SD
  card against 242.16/23.18 on C: NVMe (5-6x slower); weights stay on the NVMe.
- **Serve recipe** carried with its numbers: `-ngl 99 -ncmoe 28 -fa on -ctk q8_0 -ctv q8_0
  -c 16384 -t 16 -b 2048 -ub 512 -np 1 --jinja --alias qwen4-35b-a3b`, load 6.0 s, 5,795
  MiB VRAM used / 2,162 MiB free, 7.24 GiB private, 0.28 GiB free physical after load,
  speed probe median 34.1 tok/s, smoke `["ok","391"]`, and the JSON's note: **do not pass
  `--reasoning off`** in the launch default (omp sends `reasoning_effort=low`; the Qwen4
  template raises on `enable_thinking=false` + `reasoning_effort=low`).
- Same-pack quality from the JSON (knowledge-deep 26 facts / 1.0 grounded / 0.913 numeric,
  repeat identical; 10x3 battery 27/30 with one `extract_count` "Twelve" miss) and the
  same-JSON desktop comparisons (b13759 Q4_K_M `-ncmoe 40` 36.95 tg128 / 289.23 pp512;
  IQ2_XXS b12994 126.04 tg128).
- Item 1 of "Try in this order" relabelled its numbers "Best third-party 8 GB numbers (the
  first-party 4060 Laptop row is above)" and the closing "Record the laptop's own numbers"
  bullet notes the 4060 Laptop row is now done.
- `tools/gate-laptop-8gb-recommendation.py` already required every string above and was left
  unchanged.

## Verification

- Before the edit: `python tools/gate-laptop-8gb-recommendation.py` exited 1 (missing
  `laptop-8gb-2026-12-28.json`, `RTX 4060 Laptop`, `-ncmoe 28`, `259.49`, `35.34`,
  `242.16`, `23.18`, `36.66`, `10.68`).
- After the last edit: `python tools/gate-laptop-8gb-recommendation.py` exited 0
  (`gate: OK - laptop 8 GB measured numbers are in the recommendation`).
- `python tools/check-docs.py --root .` exited 0 (350 markdown files, 58 rows).
- Cross-check against the JSON: `hybrid-ncmoe28-nvme` 259.49 / 35.34,
  `ot-exps-cpu-nvme` 242.16 / 23.18, `ot-exps-cpu-sdcard` 36.66 / 10.68; machine GPU/RAM/CPU
  strings and the server note match the JSON verbatim.

## Not done, and why

No measurement was run: the row is an edit that folds an existing repo artifact into the
recommendation. The gate script was not extended because its existing checks already name
every required string.
