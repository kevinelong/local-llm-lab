# Laptop (8 GB VRAM RTX) — benchmark kit (2026-12-29)

Quality is measured here on the desktop (same weights, temp 0, seed 0, same scorer - the 30-task
battery `benchmarks/quality-pass-2026-11-22.py` and the knowledge-deep instrument). The laptop's
job is **performance**: tok/s, fit placement, RAM, and whether a pack loads and answers at all.
Send back the numbers below; they get recorded in `results/` beside the desktop quality scores.

## First: record the machine (before any figure means anything)

- GPU model + VRAM (exact name from `nvidia-smi`), RAM GiB, CPU + threads, Windows build.
- llama.cpp build (`llama-cli.exe --version` -> `build NNNNN (commit)`); Strata version if used.
- Free disk on the model drive.

## Commands (llama.cpp, any recent tag; b13759+ is best - see `#35518` mmap-prefetch skip)

Per arm, use `-p 512 -n 128 -r 3` (median of runs) and the same thread count:

```
# 1) 8 GB order #1: Qwen4-35B-A3B UD-IQ2_XXS (two shards; pass 00001-of-00002)
llama-bench.exe -m Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf ^
  -ngl 99 -ot "\.ffn_.*_exps\.=CPU" -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3

# same pack, hybrid: 13 of 41 MoE layers on GPU (the 43.84 tok/s 8 GB recipe) - record the -ot list used
# same pack, naive -ngl 10 (for the 13.01 tok/s reference point)

# 2) 8 GB order #2: NemoChonk-Nano-95B-A7B GSQ-RCO IQ3_S on Strata 0.2.44
#    (record --max-context, --kv, --prefill, --vram-reserve-mib and whether DMTP drafting was on)

# 3) uncensored if needed: Qwen4-35B-A3B uncensored 4-bit / NemoChonk uncensored IQ2_XXS
```

Also record whether `-ot "\.ffn_.*_exps\.=CPU"` fits VRAM without spill (watch the output) and RAM
use at run time. On battery, note whether the run throttles (clock drop) - one batch run only.

## What to send back (JSON - paste into `results/laptop-8gb-<date>.json`)

```json
{
  "machine": {"gpu": "", "vram_gib": 8, "ram_gib": 0, "cpu": "", "threads": 0, "windows": "", "free_disk_gib": 0},
  "engine": "llama.cpp b13759 (commit)",
  "arms": [
    {"label": "qwen4-ud-iq2-xxs-ot-exps-cpu", "pack": "unsloth/Qwen4-35B-A3B-GGUF UD-IQ2_XXS",
     "command": "...", "fit": "layers/GPU, experts CPU", "pp512_tok_s": 0.0, "tg128_tok_s": 0.0, "notes": ""}
  ]
}
```

Packs we do not know whether the laptop has: nothing is downloaded by the laptop - use the same
files the desktop scored (share over the tailnet or copy the GGUF and verify sha256).
