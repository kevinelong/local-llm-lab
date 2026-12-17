# b13385 Qwen4 DFlash2 attn_input low draft n-max sweep (1, 2, 3) (2026-12-16)

Build b13385 (`451ada150`), RTX 5070, Qwen4-35B-A3B Q4_K_M + b13385-converted attn_input DFlash2 Q8_0.
Prompt: `Write a short Python function that adds two numbers.`, 128 tokens, `--temp 0 --seed 0`, `-st`, `--verbose`.
Same-session sequential runs, 3 per arm. `draft=accepted/total`.

| n_max | run | exit | gen t/s | prompt t/s | draft accepted/total | content len | reasoning len | hash |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1 | 0 | 40.65 | 30.96 | 59/68 (86.77 %) | 303 | 131 | 94fceaf33e63 |
| 1 | 2 | 0 | 40.96 | 32.67 | 59/68 (86.77 %) | 303 | 131 | 94fceaf33e63 |
| 1 | 3 | 0 | 41.15 | 33.17 | 59/68 (86.77 %) | 303 | 131 | 94fceaf33e63 |
| 2 | 1 | 0 | 45.7 | 32.94 | 78/97 (80.41 %) | 303 | 131 | 94fceaf33e63 |
| 2 | 2 | 0 | 45.56 | 32.47 | 78/97 (80.41 %) | 303 | 131 | 94fceaf33e63 |
| 2 | 3 | 0 | 46.48 | 33.04 | 78/97 (80.41 %) | 303 | 131 | 94fceaf33e63 |
| 3 | 1 | 0 | 50.22 | 32.8 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 3 | 2 | 0 | 51.46 | 33.0 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 3 | 3 | 0 | 51.17 | 32.73 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |

Means:
- **n_max=1** (n=3): generation mean **40.920 t/s** [40.65, 40.96, 41.15]; prompt mean 32.267 t/s; draft acceptance pooled **177/204 = 86.76 %** (per-run ['59/68', '59/68', '59/68']); hashes `['94fceaf33e63']`.
- **n_max=2** (n=3): generation mean **45.913 t/s** [45.7, 45.56, 46.48]; prompt mean 32.817 t/s; draft acceptance pooled **234/291 = 80.41 %** (per-run ['78/97', '78/97', '78/97']); hashes `['94fceaf33e63']`.
- **n_max=3** (n=3): generation mean **50.950 t/s** [50.22, 51.46, 51.17]; prompt mean 32.843 t/s; draft acceptance pooled **267/333 = 80.18 %** (per-run ['89/111', '89/111', '89/111']); hashes `['af5534587317']`.
