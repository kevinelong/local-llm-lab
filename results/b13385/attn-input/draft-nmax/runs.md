# b13385 Qwen4 DFlash2 attn_input draft n-max sweep (2026-12-16)

Build b13385 (`451ada150`), RTX 5070, Qwen4-35B-A3B Q4_K_M + b13385-converted attn_input DFlash2 Q8_0.
Prompt: `Write a short Python function that adds two numbers.`, 128 tokens, `--temp 0 --seed 0`, `-st`, `--verbose`.
Same-session sequential runs, 3 per arm. `draft=accepted/total`.

| n_max | run | exit | gen t/s | prompt t/s | draft accepted/total | content len | reasoning len | hash |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3 | 1 | 0 | 51.64 | 33.66 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 3 | 2 | 0 | 51.9 | 33.49 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 3 | 3 | 0 | 51.81 | 33.33 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 4 | 1 | 0 | 47.83 | 32.97 | 92/136 (67.65 %) | 303 | 131 | 94fceaf33e63 |
| 4 | 2 | 0 | 50.29 | 33.23 | 92/136 (67.65 %) | 303 | 131 | 94fceaf33e63 |
| 4 | 3 | 0 | 50.83 | 33.35 | 92/136 (67.65 %) | 303 | 131 | 94fceaf33e63 |
| 7 | 1 | 0 | 50.61 | 33.18 | 100/174 (57.47 %) | 303 | 131 | 94fceaf33e63 |
| 7 | 2 | 0 | 50.85 | 33.35 | 100/174 (57.47 %) | 303 | 131 | 94fceaf33e63 |
| 7 | 3 | 0 | 50.69 | 32.83 | 100/174 (57.47 %) | 303 | 131 | 94fceaf33e63 |

Means:
- **n_max=3** (n=3): generation mean **51.783 t/s** [51.64, 51.9, 51.81]; prompt mean 33.493 t/s; draft acceptance pooled **267/333 = 80.18 %** (per-run ['89/111', '89/111', '89/111']); hashes `['af5534587317']`.
- **n_max=4** (n=3): generation mean **49.650 t/s** [47.83, 50.29, 50.83]; prompt mean 33.183 t/s; draft acceptance pooled **276/408 = 67.65 %** (per-run ['92/136', '92/136', '92/136']); hashes `['94fceaf33e63']`.
- **n_max=7** (n=3): generation mean **50.717 t/s** [50.61, 50.85, 50.69]; prompt mean 33.120 t/s; draft acceptance pooled **300/522 = 57.47 %** (per-run ['100/174', '100/174', '100/174']); hashes `['94fceaf33e63']`.
