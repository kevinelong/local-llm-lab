# Evidence: muse-glimmer-1-5-30b-is-tested-on-llama-cpp

Date: 2026-12-19. Row: `docs/rows/muse-glimmer-1-5-30b-is-tested-on-llama-cpp.json` ("Muse Glimmer 1.5
30B is tested on llama.cpp with its quant, fit placement and RAM recorded"). Result JSON:
`results/muse-glimmer-1-5-30b-2026-12-19.json`.

**Outcome: `unsloth/Muse-Glimmer-1.5-30B-GGUF` `UD-Q4_K_XL` (15.69 GB) was downloaded to D: at revision
`2f2d818a542e31d00203291df69713c8fbbf11bf`, sha256 verified against the HF LFS oid, loaded once on
llama.cpp b13515 with `--fit on`, and measured: `--fit` placed 35/53 layers on CUDA0 and 18 repeating
layers CPU_Mapped; uniform throughput probe median **10.2 tok/s**; the 30/30 battery scored **30/30**
(three runs of each of ten tasks, all `finish=stop`).** One inference workload at a time was kept
throughout.

## Free disk check and download

- **Free disk measured before any download** (2026-12-19T18:15:21Z, `C:/Users/kevin/ai_bench/muse-glimmer-20261219/gates-before.txt`):
  **D: 52,552,105,984 B (48.94 GiB) free**, C: 235,730,636,800 B (219.54 GiB) free. The pack is
  15,686,273,120 B (14.61 GiB), so it fits on D: with room to spare; weights live on D: per the disk
  rule. **D: after the download: 36,865,830,912 B (34.33 GiB) free** (dropped 15,686,273,072 B).
- Pack: `unsloth/Muse-Glimmer-1.5-30B-GGUF`, revision
  `2f2d818a542e31d00203291df69713c8fbbf11bf` (lastModified 2026-12-19T09:15:33Z),
  file `Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf`, **download_bytes 15,686,273,120**.
- **sha256 `638bff03d01a73b9a6efb869f8044e629f42664e947d1fc41956cdc192d584fa`** computed on the
  downloaded file and **matches the HF LFS oid** for that revision. Path:
  `D:/models/muse-glimmer-1.5-30b/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf`.
- GGUF metadata (read from the header, `gguf_meta.py`): `general.architecture = muse-glimmer`, 52
  blocks, `embedding_length 6656`, `feed_forward_length 19968`, `head_count 32`, `head_count_kv 2`,
  `sliding_window 2048`, `context_length 1048576`, `n_expert = 0` (dense 30B class, file_type 14 =
  `Q4_K - Small` / UD-Q4_K_XL). The pack README states `UD-Q4_K_XL` is a near-lossless conversion of
  Meta's INT4 QAT weights and that Muse Glimmer 1.5 defaults to `xhigh` reasoning effort; the chat
  template maps `reasoning_effort` `low/medium/high/xhigh` to `8/32/256/512`.

## Engine and one-inference rule

- **Engine: llama.cpp b13515** — `build_info b13515-3e3b48794`, commit `3e3b487943`, Windows CUDA
  13.5 x64, staged at `C:/Users/kevin/ai_bench/staged-llamacpp-b13515` (staged by the prior NemoChonk
  row; `b13516` is tag-only with release 404, so b13515 is the newest release object in the
  b13489..b13516 Muse Glimmer support band). `llama-server` log: `CUDA0 : NVIDIA GeForce RTX 5070
  (12199 MiB, 11035 MiB free)`.
- **One inference workload at a time:** Ollama on 127.0.0.1:11434 was idle with no model loaded, WSL
  was stopped (`Ubuntu Stopped`), no other engine, port 8080 was clear before start, and a single
  `llama-server` served the throughput probe and then the 30/30 battery sequentially. A Windows
  sampler recorded RAM/GPU every ~1 s; only this one server used the GPU.
- **Cleanup:** the server was stopped after the battery (`o2ctl services stop`, no `llama-server`
  process, no listener on 8080); GPU returned from 11,093–11,244 MiB used to **1,148 MiB used / 10,796
  MiB free**, and RAM returned to 37,386,760,192 B free physical / 31,353,884,672 B free commit.

## --fit placement

Command:

```
llama-server.exe -m D:/models/muse-glimmer-1.5-30b/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf \
  --host 127.0.0.1 --port 8080 -c 8192 --fit on --reasoning-effort low -np 1 -lv 4
```

`--fit on` (no `-ngl` set) fit the model into the 12,227 MiB card in 2.27 s and reported (verbatim
from `llama-server.jsonl`):

- `common_params_fit_impl: projected to use 14606 MiB of device memory vs. 11035 MiB of free device memory`
- `common_params_fit_impl: cannot meet free memory target of 1024 MiB, need to reduce device memory by 4595 MiB`
- `common_params_fit_impl: set ngl_per_device[0].n_layer=35`
- `common_params_fit_impl:   - CUDA0 (NVIDIA GeForce RTX 5070): 35 layers,   9923 MiB used,   1111 MiB free`
- `load_tensors: offloading output layer to GPU` / `offloading 34 repeating layers to GPU` / `offloaded 35/53 layers to GPU`
- `load_tensors: CUDA0 model buffer size = 9551.12 MiB`
- `load_tensors: CPU_Mapped model buffer size =` **3,318.39 + 4 x 259.70 + 1,038.79 = 5,394.68 MiB** (18 repeating layers on the CPU side)
- `llama_kv_cache: CUDA0 KV buffer size = 72.00 + 62.50 = 134.50 MiB`, `CPU KV buffer size = 32.00 + 35.00 = 67.00 MiB`
- `sched_reserve: CUDA0 compute buffer size = 210.92 MiB`, `CUDA_Host compute buffer size = 75.53 MiB`

So on this 12 GB card a 30B dense 4-bit model is a **partial offload**: 35 of 53 layers (9,551 MiB of
weights) on GPU, 18 repeating layers (5,395 MiB) CPU_Mapped, 8,192-token context, one slot
(`n_ctx_slot = 8192`, `kv_unified = 'false'`), `n_threads = 24` (Batch 24).

## RAM and GPU envelope

| state | phys free | commit free | GPU used / free |
|---|---:|---:|---:|
| before load (`gates-before.txt`) | 36,848,218,112 B (34.32 GiB) | 31,269,003,264 B (29.12 GiB) | 1,063 / 10,881 MiB |
| after load, idle | 22,249,787,392 B (20.72 GiB) | 20,538,638,336 B (19.13 GiB) | 11,093 / 851 MiB |
| min during throughput probe (56 samples) | 22,513,770,496 B (20.97 GiB) | 20,408,758,272 B (19.01 GiB) | max 11,181 / min free 763 MiB |
| min during 30/30 battery (186 samples) | 30,428,651,520 B (28.34 GiB) | 18,832,527,360 B (17.54 GiB) | max 11,244 / min free 700 MiB |
| after server stop | 37,386,760,192 B | 31,353,884,672 B | 1,148 / 10,796 MiB |

The admission gates (>=9 GiB physical / >=8 GiB commit) passed before load. During the speed probe
free physical bottomed at **20.97 GiB** and free commit at **19.01 GiB**; during the battery free
commit bottomed at **17.54 GiB** (the commit limit stayed 77,261,959,168 B — no pagefile growth).
`free_ram_bytes` recorded in the result JSON is the after-load idle free physical (22,249,787,392 B).

## Throughput probe (uniform)

`benchmarks/speed-probe-2026-11-22.py --base-url http://127.0.0.1:8080 --model
Muse-Glimmer-1.5-30B-UD-Q4_K_XL --runs 3 --max-tokens 400` (one fishing-harbour paragraph prompt,
temperature 0, 16-token warmup not measured, 176 prompt tokens):

| run | generated tokens | seconds | tok/s |
|---|---:|---:|---:|
| 1 | 400 | 38.4 | 10.4 |
| 2 | 400 | 39.3 | 10.2 |
| 3 | 400 | 39.3 | 10.2 |
| **median** | | | **10.2** |

That is about twice the row's expected 4-5 tok/s — `--fit` keeps 35/53 layers on the RTX 5070 and the
remaining 18 layers run CPU_Mapped on the 64 GB dual-channel host. Engine log confirms ~10.0 tok/s
per decode (`eval time ... 611 tokens ... 9.95–10.08 tokens per second`).

## 30/30 battery result

`benchmarks/quality-pass-2026-11-22.py --base-url http://127.0.0.1:8080 --model
Muse-Glimmer-1.5-30B-UD-Q4_K_XL --label muse-glimmer-UD-Q4_K_XL --out
C:/Users/kevin/ai_bench/muse-glimmer-20261219/quality-out.json --runs 3 --max-tokens 640 --seed 0`
(temperature 0, ten fixed tasks, three runs each, mechanical scorers incl. code execution):

**30/30 (100.0 %), all 30 rows `finish=stop`, wall 411.7 s, longest row 61.59 s.**

| task | vector |
|---|---|
| `bat_ball` | [1, 1, 1] |
| `planets` | [1, 1, 1] |
| `extract_count` | [1, 1, 1] |
| `json_shape` | [1, 1, 1] |
| `exactly_five_words` | [1, 1, 1] |
| `code_is_prime` | [1, 1, 1] (function executed against 9 cases) |
| `needle` | [1, 1, 1] (`Azure-4471`) |
| `count_letters` | [1, 1, 1] |
| `no_invention` | [1, 1, 1] (declined) |
| `summary_20` | [1, 1, 1] (18, 20, 20 words) |

Declared reasoning setting: served with **`--reasoning-effort low`** (template value 8). The model's
template defaults to `xhigh` (512) and llama.cpp's server logs `thinking = 1`; `low` keeps the
reasoning trace short (e.g. `bat_ball` ~350-370 characters of reasoning; `summary_20` runs 2-3 spent
611 tokens reasoning before writing a 20-word answer and still finished `stop`). The known open
llama.cpp issue for this model (`#35211`: `-rea off` still thinks on Muse Glimmer 1.5) was not relied
on; low effort was the declared setting. Raw replies/prompts are in `quality-out.json` outside the
repo.

## Limits and notes

- **Dense 30B host-RAM class**: `--fit` leaves 18 of 52 repeating layers on the CPU side (5.4 GiB of
  weights CPU_Mapped); decode is ~10 tok/s at 8192 context, not a VRAM-resident speed.
- **No vision and no drafter**: `mmproj` (3.85 GB BF16) and the `dflash` drafter (1.88 GB) are
  separate files and were not downloaded; `--fit` placed the text model only.
- Open readbacks from the 12-19 scan that were not tested here: `#35154` (SWA KV cache types; 4-bit
  KV not yet in llama.cpp), `#35211` (reasoning with `-rea off`), `#35215` (Metal only). Context was
  8192 with default f16 KV; no quantised KV was used.
- The 30/30 battery's comparability note from the 2026-11-22 pass holds: reasoning models need
  `--reasoning-effort` declared, which is recorded here (`low`).

## Check run after the last edit

```
$ python tools/gate-muse-glimmer-test.py
gate: OK - Muse Glimmer 1.5 30B test result and limits are recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 299 markdown file(s) under ...\muse-glimmer-1-5-30b-is-tested-on-llama-cpp
check-docs: 28 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base before this turn's files existed, `python tools/gate-muse-glimmer-test.py` exited 1
(`gate: FAIL - results/muse-glimmer-1-5-30b-2026-12-19.json is missing`).

## Raw evidence (outside the repo, on this box)

- `C:/Users/kevin/ai_bench/muse-glimmer-20261219/gates-before.txt` (free disk / RAM / GPU before download)
- `C:/Users/kevin/ai_bench/muse-glimmer-20261219/sha256.txt` (downloaded file sha256)
- `C:/Users/kevin/ai_bench/muse-glimmer-20261219/llama-server.jsonl` (full `-lv 4` server log incl.
  fit lines, load_tensors, KV/compute buffers and per-request timings)
- `C:/Users/kevin/ai_bench/muse-glimmer-20261219/speed-probe.txt`, `samples-speed.txt`
- `C:/Users/kevin/ai_bench/muse-glimmer-20261219/quality-out.json`, `battery.out.txt`,
  `battery.summary.txt`, `samples-battery.txt`
- `C:/Users/kevin/ai_bench/muse-glimmer-20261219/gguf_meta.py`, `chat_template.jinja`,
  `README-Muse-Glimmer.md`
- Weights: `D:/models/muse-glimmer-1.5-30b/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf`; engine:
  `C:/Users/kevin/ai_bench/staged-llamacpp-b13515/`.
