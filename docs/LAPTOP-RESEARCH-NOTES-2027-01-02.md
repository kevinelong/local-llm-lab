# Laptop notes from research, 2027-01-02

For the 8 GB RTX 4060 Laptop (sm_89 Ada, 16 GB RAM). Sources: `NEWS-2027-01-02.md`
(daily scan, 18.6 h) and `NEWS-2027-01-01.md` (the 24 h before). Every claim below carries
its source line in those files; nothing here was re-run on the laptop today.

## What changed that reaches the laptop

- **llama.cpp newest stageable tag is now `b13895`** (2027-01-01T21:49:14Z, 35 assets).
  Use it instead of the b13762/b13810 builds for the next laptop run. Carried since our last
  build: `#36297` = CUDA MMQ kernel for Q4_K/Q5_K MoE experts (`MUL_MAT_ID`, prompt
  processing; RTX 30/40/50 card shape - Ada is covered) **in b13886**; `#36253` HIP/CUDA
  `get_rows` in b13887; `#36172` CUDA aligned 32-bit loads for MXFP4 in MMVQ/MMQ in b13894
  (`NEWS-2027-01-02.md` §1).
- **Muse-Glimmer 1.5 30B derivative wave**: 30+ new GGUF/NVFP4/MLX repos in the window
  (`NEWS-2027-01-02.md` §7/§12). Our staged True-8GB pack (`verycoololiver/Muse-Glimmer-1.5-30B-8GB-GGUF`,
  rev `a67d1fb4...`) is still the measured baseline; the quant-improvement row
  (`muse-glimmer-true8gb-quantization-improvement`) is the place a better pack would land.

## Cautions - do not change the laptop recipe without these in mind

- **`--moe-cache-fit` OOM at ~30K-token prompts** (`#36504` open 01-01, PR `#36561` 01-02):
  auto-fit misses the CUDA `MUL_MAT_ID` fallback scratch -> CUDA OOM at the first ~30K-token
  prompt. Reported on RTX 5060 Laptop 8 GB, Windows 11, CUDA 13.5. On the 8 GB laptop keep
  prompts under ~30K with `--moe-cache-fit`, or drop the flag, until the PR lands
  (`NEWS-2027-01-02.md` §1).
- **Strata: stay on 0.1.97 (or 0.1.94) for Qwen4-35B-A3B on the 8 GB RTX 4060 Laptop.**
  `#13293` (open, 01-02T04:52Z): 0.1.101 is still **26 % slower than 0.1.94** with default
  8 GB args, **16 % slower after dropping `--prefill-head-alias`**; 0.1.97 was fine. 0.1.99
  and 0.1.101 both affected. Do not bump the laptop engine to 0.1.101 for this model
  (`NEWS-2027-01-02.md` §2).
- **CPU MoE slot independence**: `#36555` open + PR `#36556` (01-02T04:24Z) - one
  llama-server slot's logprobs depend on the prompt in another slot on MoE/CPU (tiled path
  switches at 8 routed rows/expert). The laptop's Qwen4 recipe IS CPU-shared MoE: for the
  swarm `-np 4` runs, do not read logprobs across slots as independent, and record if
  `-np 1` vs `-np 4` differs (`NEWS-2027-01-02.md` §1).
- **x86 AVX2/AVX1 q8_0 dot overflow on -128**: `#36536` (open, 01-01T20:53Z) - `_mm256_sign_epi8`
  wraps y == -128; affects x86 without AVX-VNNI-INT8. The laptop is a Raptor Lake i9-13950HX
  (AVX2, AVX-VNNI); only matters if a model has q8_0 **weights** - the q8_0 KV cache is a
  different path. Watch, do not act until reproduced there (`NEWS-2027-01-02.md` §1).

## No-download probes the laptop can run on the staged build (minutes)

`NEWS-2027-01-02.md` §15 item 2 lists probes on the existing staged build, no download:

1. numeric tool-call precision (`1e-05`, 16+ digit ints, `#36476`; Ollama `#21226` twin);
2. constrained-decoding failure is an error, not silent (`#36481`, LLGuidance=ON only);
3. `chat_template_kwargs` / `enable_thinking` overrides (`#36442`/`#36447`);
4. cross-slot CPU-MoE logprob stability with `-np 2` (`#36555`/`#36556`);
5. `--moe-cache-fit` 30K fit vs an explicit control (`#36504`/`#36561`).

These need only the laptop's already-staged `llama-server` (b13895 or the staged build) and a
small model; they fit the 9 GiB / 8 GiB gates.

## Still owed on the laptop

- **`laptop-swarm-single-vs-planner-reviewer-2027-01-01`** is blocked on the desktop on
  purpose. Run it from the laptop per `docs/LAPTOP-NEXT-STEPS-SWARM-2027-01-01.md` (command,
  gates, result shape, ledger command); write `results/laptop-swarm-<date>.json` in this
  repo and push.
- **`muse-glimmer-true8gb-quantization-improvement`** was blocked on the laptop (needs
  desktop/TPU for `llama-imatrix --dkl-probe`) and is now being worked on the desktop;
  the laptop's part stays the fit/speed/serve checks in `docs/MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md`.

## Repo change to be aware of

- `AGENTS.md` in this repo was rotated on 2027-01-02: entries before 2026-12-20 moved
  verbatim to `docs/AGENTS-ARCHIVE-2026.md`. The file had grown to 1.44 MB and is
  auto-loaded into every omp session here (it pushed the daily scan past the 1M-token
  context). Pull before the next laptop session here.
