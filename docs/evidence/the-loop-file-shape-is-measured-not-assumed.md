# the-loop-file-shape-is-measured-not-assumed

**Refused, and named: there is no looped pack to measure.** This row cannot run as written, and the reason is not the
memory gate.

## What is published as "looped Qwen 4 35B A3B"

Checked 2026-12-10 against Hugging Face and the repository's own file list:

- `Shokou1/Looped-Qwen4-35B-A3B-3x-q4` ships **the standard `ggml-org` Q4_K_M GGUF** (`models/ggml-org-Q4_K_M/
  Qwen4-35B-A3B-Q4_K_M.gguf` plus its `mtp-` file) and **`llama-qwen4-loop.patch`** - the loop count lives in a *patched
  engine*, not in the weights. Tags: `recurrent-depth`, `weight-sharing`, `looped-transformer`.
- Other publishers of the same idea (`sliderforthewin`, `rapid-mlx`, `TheBi11iona1re`, `SargeDev`, `Shokou1`) ship either
  MLX/safetensors or their own GGUF names, none of which is the pack this row's acceptance names.
- **llama.cpp has no loop parameter**: `llama-bench -h` on this machine's build shows no loop or repeat-layers flag, and a
  search of `ggml-org/llama.cpp` PRs for looped/qwen4exp returned nothing.

So "the same pack unlooped and at 1/2/3 passes" is not a measurement llama.cpp can make: the three-pass arm requires
building a third-party patched engine, and the one-pass arm of a *looped* pack does not exist because the pack is the
unlooped one.

## The other two obstacles, measured

| obstacle | measurement (2026-12-10) |
|---|---|
| no CUDA toolchain to build the patched engine | `nvcc` is absent on Windows (no `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA`) and in WSL (`no-nvcc-in-wsl`) - a patched CUDA build cannot be produced here |
| the verified CPU pack is no longer on disk | the 21.78 GiB `Qwen4-35B-A3B-UD-IQ2_XXS` that the 12-05 evidence measured is not under `D:\ai_bench-models` or `C:\Users\kevin\ai_bench` any more (only its run scripts remain), so a re-run needs a 22 GB download |

**The memory and disk gates are not the obstacle, and that is recorded rather than used as an excuse:** free physical
**32.09 GiB** (gate 9), commit headroom **32.79 GiB** (gate 8), `D:` free **36 GB** - a 22 GB pack would have fitted.

## What would make this row runnable

1. A llama.cpp checkout at a commit the `llama-qwen4-loop.patch` applies to, in WSL, and a CUDA toolkit there (or a
   Windows CUDA toolkit) - **absent today**.
2. The 21.78 GiB `UD-IQ2_XXS` pack re-downloaded and re-verified (`check-packs.ps1`), which the 12-05 evidence proved once
   already (sha256 of both shards, `514843cf…` / `419b9385…`).
3. Then the four arms the acceptance names, with the claimed side (90 tok/s unlooped, 55 tok/s at three passes, from
   `El7YRX-d_e4`) beside ours - on **CPU** if no CUDA build exists, and the row says exactly that when it lands.

Until (1) and (2) hold, the row stays **blocked** and no number is quoted from the video as if it were ours.
