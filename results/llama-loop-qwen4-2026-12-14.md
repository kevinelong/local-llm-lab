# Qwen4 loop-pass patch (`QWEN4_LOOP_PASSES`) - build and benchmark, 2026-12-14

## Pins

- Engine: `C:/Users/kevin/tmp/llama-loop`, branch `qwen4-loop` at `3eaabb58b9474471076a99fef3d2f3902b788035`
  (upstream base `59b716523f1ba73be12a9f0f51eb4c072b7fa523`), built as llama.cpp **b12974-3eaabb58b**,
  CUDA 13.5, ARCHS 1200, MSVC 14.44, Ninja, `build-ninja` (incremental rebuild after the commit, 12 s).
- Private repo: `https://github.com/kevinelong/llama-loop`, branch `qwen4-loop`.
- Model: `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` (split 3 files, 30.63 GiB,
  55.52 B params, 40 layers, no MTP; `qwen4exp`, block_count 40, nextn_predict_layers absent).
  - 00001 `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c`
  - 00002 `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634`
  - 00003 `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7`
- Host: RTX 5070 12 GB, driver 617.24, 63.46 GiB RAM. Gates before runs: **35.75 GiB free physical**,
  **26.51 GiB commit free**, WSL stopped, Ollama listening with no models resident (`api/ps` empty).
  GPU showed 9.3 GiB used by desktop WDDM processes (2.6 GiB free); `-ncmoe 40` keeps all MoE experts on CPU
  and `-ngl 99` keeps the rest on GPU, which loaded and ran in every arm.
- `QWEN4_LOOP_PASSES` was verified live from the verbose CLI log:
  - 1 -> no loop log, `n_layer_all = 40`
  - 2 -> `Qwen4 loop: 2 passes over layers 20..23, 44 graph steps, 44 independent cache addresses, 40 parameter layers`
  - 3 -> `Qwen4 loop: 3 passes over layers 20..23, 48 graph steps, 48 independent cache addresses, 40 parameter layers`

## Throughput (llama-bench, n = 3 independent process runs per arm, `-r 3` each)

Flags: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 -o jsonl`.
Artifact: `results/llama-loop-qwen4-bench-20261214.jsonl`.

| arm | pp512 t/s (mean; 3 runs) | values | tg128 t/s (mean; 3 runs) | values |
|---|---:|---|---:|---|
| passes=1 (baseline) | 433.15 | 391.95 / 457.58 / 449.92 | 45.17 | 42.89 / 46.27 / 46.35 |
| passes=2 | 661.77 | 648.08 / 672.79 / 664.44 | 39.98 | 39.49 / 40.22 / 40.25 |
| passes=3 | 637.93 | 633.93 / 639.25 / 640.62 | 37.30 | 37.10 / 37.49 / 37.30 |

- Decode: **-11.5 % (2 passes) and -17.4 % (3 passes)** against passes=1, monotone in all 3 runs.
- Prefill is **+52.8 % / +47.3 % FASTER** with 2/3 passes, consistent across all runs and in the earlier
  12-11 files (`arms-out.txt`: tg 34.12 / 31.50 / 29.70; `pp-out.txt`: pp 381 / 611 / 556). More layers should
  not be faster; this is recorded as an unexplained anomaly, not a win, because the output is numerically
  invalid (below).
- Prior 12-11 measurements in `C:/Users/kevin/tmp/{arms-out,pp-out,rev-out}.txt` are superseded by this run
  (same direction, new build commit and model hashes pinned here).

## Quality / correctness (the loop breaks the model as implemented)

Corpus: `C:/Users/kevin/tmp/qwen4-loop-corpus.txt` = `llama-loop/README.md` + `llama-loop/docs/build.md`,
56,188 B, sha256 `0d59668a6d6cdd1b5c11fbe4726323a691661970ccba008fe5a91f4bb6674031`.

llama-perplexity (`-ngl 99 -ncmoe 40 -t 16 -fa on -c 512 -f corpus`):

| arm | PPL (`-b 2048` default, n_seq=4) | PPL (`-b 512 -ub 512`, n_seq=1) |
|---|---|---|
| passes=1 | 3.2858 +/- 0.09198 | 3.2827 +/- 0.09165 |
| passes=2 | **-nan on all 30 chunks** (`Unexpected negative standard deviation of log(prob)`) | **-nan on all 30 chunks** |
| passes=3 | **-nan on all 30 chunks** | not rerun |

- Same NaN at `-c 128 -b 128 -ub 128` on a 1.2 KB prompt: passes=1 PPL 1.6581 +/- 0.23343; passes=2 `[1]-nan`.
- `llama-cli` on that 1.2 KB prompt (`-c 2048 -n 16 --temp 0 -st -f`):
  - passes=1: coherent continuation ("The user has pasted what appears to be the beginning of the llama.cpp README...")
  - passes=2: `3333333333333333`
  - passes=3: `3333333333333333`
- Short prompt ("The capital of France is", n=24) produced different but superficially plausible thinking text
  in all three arms, so short prompts do not reveal the breakage.

## Reading

- The patch builds, loads, and executes its declared schedule (44 / 48 steps, log-verified). Decode slows
  roughly linearly (4 extra layers = -11.5 %, 8 extra = -17.4 %).
- passes=2/3 are **not usable**: NaN logits in perplexity on every chunk and degenerate repeated-token
  generation on real text. More passes cost decode speed and destroy logits; nothing here supports quality
  improvement. Loose end: why prefill is faster with more passes, and whether a residual/hc scale or a
  per-layer state is the NaN source.
