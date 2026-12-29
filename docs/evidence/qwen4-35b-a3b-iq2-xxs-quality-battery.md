# Evidence: qwen4-35b-a3b-iq2-xxs-quality-battery

Date: 2026-12-29. Row: `docs/rows/qwen4-35b-a3b-iq2-xxs-quality-battery.json` ("The 2-bit Qwen4 pack is
scored on the knowledge instrument but not the 30-task battery: run it for a like-for-like comparison with
the 8 GB candidates"). Result JSON: `results/qwen4-35b-a3b-iq2-xxs-quality-2026-12-29.json`.

**Outcome: the 2-bit Qwen4 pack answers the 30-task battery 27/30 (90.0%) with thinking off - the same
setting as its recorded knowledge-deep score - and 30/30 (100.0%) with `--reasoning-effort low`, the
setting the Muse Glimmer 30/30 row declared. All 30 rows in each arm finished `stop`, and the three runs
per task were identical, so the difference is one deterministic task (`exactly_five_words`: "Water falls
from clouds" = 4 words at thinking off, "Water falls from gray clouds" = 5 words at low effort).**

## Pack and sha256 (measured locally, no download)

| shard | bytes | sha256 |
|---|---:|---|
| `D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf` | 11,876,524,128 | `514843cfeff9b3d621db01b91ede4607b8796b2a3ad84a22120914bbc1cfa295` |
| `D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf` | 11,520,258,240 | `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4` |

Total 23,396,782,368 B (21.78 GiB). Provenance: `unsloth/Qwen4-35B-A3B-GGUF` revision
`85a51187d937d87d799be9a10fa30732ee31432c`, UD-IQ2_XXS, server reports `file type = IQ2_XXS - 2.0625 bpw`;
architecture `qwen4exp`, 42 layers, 256 experts top-8. Both shards were re-hashed on 2026-12-29 and match
the 2026-12-05 speed-row record (`docs/evidence/a-35b-moe-on-this-card-is-measured.md`). No download was
made by this row. (The 2026-12-28 daily scan notes the upstream repo has since moved to `61e125a455` with
larger shards - a different artifact that this row did not test.)

## Engine, flags and placement

- **llama.cpp b13762** - `version: 1.2.0-dev (build 13762, commit 5b90097e9)`, Clang 22.1.8, Windows
  x86_64 CUDA 13.5, staged at `C:/Users/kevin/ai_bench/staged-llamacpp-b13762` (release `b13762` published
  2026-12-28T21:49:10Z, target commit `5b90097e94a23f164010a16d061eb2eb60646785`; Windows CUDA 13.5 zip
  sha256 `bfe70385…f406`, cudart zip sha256 `c2bf4cc2…9cba`). The newest staged build, the same one the
  same-day NemoChonk quality row used.
- **Common server flags** (identical for both arms; only `--alias` and the reasoning setting differ):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-server.exe \
  -m D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf \
  --alias <qwen4-35b-a3b-iq2_xxs|qwen4-35b-a3b-iq2_xxs-low> \
  --host 127.0.0.1 --port 8080 -c 8192 -np 1 -ngl 99 -ncmoe 16 -t 16 -fa on -lv 4
```

- **Placement** (server log, load_mode mmap): offloaded 42/42 layers to GPU; `CUDA0 model buffer size =
  7282.81 MiB`; `CPU_Mapped` buffers 2112.00 + 1184.00 + 272.81 + 10986.57 MiB (the routed experts and the
  per-layer token table under `-ncmoe 16`); `CUDA0 KV 160.00 + 40.00 MiB`, RS 63.09 MiB, compute 176.64
  MiB. Device `CUDA0 NVIDIA GeForce RTX 5070` (12,227 MiB reported), driver 617.24, sm_120; 9,816 MiB used
  while serving = **2,411 MiB free**, above the 0.5 GiB floor. This is the same serving cell the 2026-12-05
  row recorded for this pack (ncmoe 16 was the cheapest cell that cleared the floor; ncmoe 0 left 419 MiB).
- **Reasoning setting, declared per arm** (Qwen4's embedded template accepts only `xhigh|high|low|off` and
  rejects `none`/`medium`/`max`; `enable_thinking=false` together with a level is a 500):

| arm | flag | `/apply-template` render (via server) |
|---|---|---|
| primary ("thinking off") | `--chat-template-kwargs '{"enable_thinking": false}'` | `Reasoning effort is set to off.` + pre-closed `<think></think>` (thinking = 1) |
| diagnostic ("effort low") | `--reasoning-effort low` | `Reasoning effort is set to low.` + open `<think>` (thinking = 1) |

  The primary arm uses the same delivery as the pack's 2026-12-05 knowledge-deep score, so the two
  instruments read the same setting. The diagnostic arm matches the declared setting of the Muse Glimmer
  30/30 row (`--reasoning-effort low`).

## One-inference rule and gates

**One inference workload at a time**: one `llama-server` process served each arm, sequentially - primary
arm (thinking off), then the server was fully stopped (process absent, port 8080 clear, GPU back to
1,923 MiB desktop use), then the diagnostic arm (reasoning_effort low) started, then stopped again.
`ollama ps` (`/api/ps` on 11434) was empty throughout (the Ollama server process was idle, no model
loaded), WSL (`Ubuntu`) was `Stopped`, no other engine or worker used the GPU.

- **Before the first load** (`gates-before.txt` 2026-12-29T07:16:05Z): free physical **34.21 GiB** of 63.46
  (floor 9), free commit **22.57 GiB** of 71.96 (floor 8), GPU **1,949 MiB used / 10,278 MiB free** of
  12,227, D: free 37.56 GiB, C: free 113.94 GiB, port 8080 clear, no llama process.
- **While serving** (primary arm): free physical 26.20 GiB, free commit 13.38 GiB, GPU 9,816 MiB used /
  2,411 MiB free. Floors passed.
- **After the last stop** (`gates-after.txt` 2026-12-29T07:21:05Z): free physical 34.66 GiB, free commit
  23.49 GiB, GPU 1,895 MiB used, port 8080 no LISTEN, no llama process, `ollama ps` empty, WSL Stopped.

## 30-task battery

`benchmarks/quality-pass-2026-11-22.py --base-url http://127.0.0.1:8080 --model <alias> --label <label>
--out <file> --runs 3 --max-tokens 640 --seed 0` - ten fixed tasks, three runs each, temperature 0, seed 0,
30 evaluations per arm, mechanical scorers (including executing `is_prime` against nine cases).

| arm | passed/possible | rate | finish counts | row wall | longest row | failed tasks |
|---|---:|---:|---|---:|---:|---|
| thinking off (`--alias qwen4-35b-a3b-iq2_xxs`) | **27/30** | 0.900 | stop 30 | 15.91 s | 1.56 s | `exactly_five_words` |
| reasoning_effort low (`--alias qwen4-35b-a3b-iq2_xxs-low`) | **30/30** | 1.000 | stop 30 | 36.96 s | 3.74 s | none |

Per-task vectors (three runs each):

| task | thinking off | effort low |
|---|---|---|
| `bat_ball` | [1, 1, 1] | [1, 1, 1] |
| `planets` | [1, 1, 1] | [1, 1, 1] |
| `extract_count` | [1, 1, 1] | [1, 1, 1] |
| `json_shape` | [1, 1, 1] | [1, 1, 1] |
| `exactly_five_words` | [0, 0, 0] | [1, 1, 1] |
| `code_is_prime` | [1, 1, 1] | [1, 1, 1] |
| `needle` | [1, 1, 1] | [1, 1, 1] |
| `count_letters` | [1, 1, 1] | [1, 1, 1] |
| `no_invention` | [1, 1, 1] | [1, 1, 1] |
| `summary_20` | [1, 1, 1] | [1, 1, 1] |
| **passed / possible** | **27/30** | **30/30** |

## The single failure at thinking off, and why low effort fixes it

All three failing rows are `exactly_five_words`, `finish=stop`, no reasoning content, identical reply:

- thinking off, runs 1-3: `content = "Water falls from clouds"` - **4 words**, not 5; `reasoning = ""`.
- effort low, runs 1-3: `content = "Water falls from gray clouds"` - 5 words, with 381 chars of reasoning;
  `finish=stop`. `bat_ball` reasoning at low effort is only 26 chars.

So the failure is not truncation, a template boundary, or transport: the model at thinking off
deterministically answers a 4-word sentence to a task that names the count, and at low effort it counts.
`no_invention` declined 3/3 in both arms, `summary_20` was 17 words 3/3 in both arms (the primary arm's
`summary_20` was 17 words; the low-effort arm's was 18-20 words per the scorer print in the raw file).

## Comparison: knowledge-deep, Muse Glimmer 30/30, and the 8 GB candidates

- **This pack's recorded knowledge-deep score** (`docs/QWEN4-IQ2-XXS-QUALITY-2026-12-06.md`, 2026-12-05,
  build b12994, thinking off via the same server default): facts listed **24 of 25** (the 25th cut by the
  512-token cap), facts grounded **1.000**, facts numeric rate **1.000** (19/19 figures traceable), paper
  **395 words** (cut by the cap), paper grounding **0.952**, on-subject 3/3, distinct topics 1; both
  repeats byte-identical. That landed inside the recorded Coder IQ4_XS / Ternary Bonsai Q2_0 band on every
  axis but paper length (an instrument cap). The 2026-12-11 paper re-run on a new corpus and 2048 cap gave
  509 words, grounding 0.923, 0 truncated.
- **Muse Glimmer 30/30** (`docs/evidence/muse-glimmer-1-5-30b-is-tested-on-llama-cpp.md`, 2026-12-19,
  build b13515, `--reasoning-effort low`, dense 30B UD-Q4_K_XL at ~10.2 tok/s): **30/30 (100.0%)**, all 30
  rows `finish=stop`, wall 411.7 s, longest row 61.59 s. On this same battery and the same reasoning
  setting, the 2-bit Qwen4 pack also answers **30/30** (all `stop`, wall 36.96 s) - so "two bits of
  Qwen4" does not cost measurable quality against the Muse Glimmer 30/30 mark on this battery, and the
  battery is saturated for both.
- **With the knowledge-deep setting (thinking off) it is 27/30**, one deterministic word-count miss. That
  is the like-for-like reading for the 8 GB candidates: a 2-bit 35B-A3B MoE answers nine of ten tasks
  with no reasoning trace and all ten with low effort, matching or beating the 30-task battery record
  while the knowledge-deep instrument already put it inside the recorded 2-bit/4-bit band.
- **8 GB candidates**: this pack is the top-ranked 8 GB candidate in the plan row; the battery is
  hardware-independent (same weights, temperature 0, seed 0, same scorers), so this 30-task result
  transfers to the 8 GB laptop placement while its throughput does not.

## Limits

- **One evaluation = 1/30 = 3.33 percentage points**; this is one pass (3 runs per task) per arm. The
  27/30 vs 30/30 difference is one task and is deterministic per setting (all three runs agree in each),
  not noise, but it is a single prompt's wording.
- **The battery is easy and mechanical**; it does not measure prose, judgement, tool calls, refusal, or
  context beyond 8,192 tokens. The knowledge-deep facts/paper instrument is the longer-form record for
  this pack and remains the comparison for truth-of-grounding questions.
- **Different builds across the two instruments** (b12994 for the 2026-12-05 knowledge-deep score, b13762
  here), both staged release builds; the 2026-12-29 battery uses the newest staged build, matching the
  same-day NemoChonk row.
- **Reasoning setting is a declared variable**: the pack's template rejects `reasoning_effort: none` and
  `enable_thinking=false` with a level, so "thinking off" is delivered as the server default
  `--chat-template-kwargs '{"enable_thinking": false}'`; the low-effort arm is `--reasoning-effort low`.
  These are two different measurement settings, both recorded.
- **Placement/throughput are not measured here**; the 8 GB laptop's fit and speed are separate rows. The
  desktop RTX 5070 run used `-ncmoe 16` with 2,411 MiB free VRAM while serving.

## Check runs after the last edit

```
$ python tools/gate-qwen4-iq2-quality.py
gate: OK - Qwen4 IQ2_XXS quality battery recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: ok
docs_exit=0
```

## Raw evidence (outside the repo, on this box)

- `C:/Users/kevin/ai_bench/qwen4-quality-20261229/quality-out.json` (primary arm raw rows, prompts and
  replies) and `quality-out-low.json` (diagnostic arm)
- `battery.out.txt`, `battery.err.txt`, `battery-low.out.txt`, `battery-low.err.txt`
- `llama-server.log` (primary, `-lv 4`), `llama-server-low.log` (diagnostic)
- `gates-before.txt`, `gates-after.txt`
