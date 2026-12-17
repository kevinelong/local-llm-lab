# b13385 Qwen4 DFlash2 attn_input mid draft n-max sweep (3, 5, 6) (2026-12-16)

Build b13385 (`451ada150`), RTX 5070, Qwen4-35B-A3B Q4_K_M + b13385-converted attn_input DFlash2 Q8_0.
Prompt: `Write a short Python function that adds two numbers.`, 128 tokens, `--temp 0 --seed 0`, `-st`, `--verbose`.
Same-session sequential runs, 3 per arm. `draft=accepted/total`.

| n_max | run | exit | gen t/s | prompt t/s | draft accepted/total | content len | reasoning len | hash |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3 | 1 | 0 | 51.03 | 33.32 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 3 | 2 | 0 | 51.3 | 33.05 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 3 | 3 | 0 | 51.08 | 32.87 | 89/111 (80.18 %) | 272 | 158 | af5534587317 |
| 5 | 1 | 0 | 48.9 | 33.11 | 95/155 (61.29 %) | 266 | 131 | 1964aa27903b |
| 5 | 2 | 0 | 50.28 | 32.95 | 95/155 (61.29 %) | 266 | 131 | 1964aa27903b |
| 5 | 3 | 0 | 50.73 | 32.34 | 95/155 (61.29 %) | 266 | 131 | 1964aa27903b |
| 6 | 1 | 0 | 49.34 | 32.59 | 98/164 (59.76 %) | 283 | 149 | 0f4249d70237 |
| 6 | 2 | 0 | 50.87 | 30.71 | 98/164 (59.76 %) | 283 | 149 | 0f4249d70237 |
| 6 | 3 | 0 | 50.79 | 31.03 | 98/164 (59.76 %) | 283 | 149 | 0f4249d70237 |

Means:
- **n_max=3** (n=3): generation mean **51.137 t/s** [51.03, 51.3, 51.08]; prompt mean 33.080 t/s; draft acceptance pooled **267/333 = 80.18 %** (per-run ['89/111', '89/111', '89/111']); hashes `['af5534587317']`.
- **n_max=5** (n=3): generation mean **49.970 t/s** [48.9, 50.28, 50.73]; prompt mean 32.800 t/s; draft acceptance pooled **285/465 = 61.29 %** (per-run ['95/155', '95/155', '95/155']); hashes `['1964aa27903b']`.
- **n_max=6** (n=3): generation mean **50.333 t/s** [49.34, 50.87, 50.79]; prompt mean 31.443 t/s; draft acceptance pooled **294/492 = 59.76 %** (per-run ['98/164', '98/164', '98/164']); hashes `['0f4249d70237']`.
