# Evidence: nemochonk-nano-95b-a7b-uncensored-iq2-xxs-quality-battery

Date: 2026-12-29. Row: `docs/rows/nemochonk-nano-95b-a7b-uncensored-iq2-xxs-quality-battery.json`
("The uncensored 95B pack has refusal probes but no quality-battery score: run the 30-task battery
on it and on its base"). Result JSON: `results/nemochonk-nano-quality-2026-12-29.json`.

**Outcome: on the same named llama.cpp build and flags, the base pack scores 30/30 on the 30-task
battery and the uncensored pack scores 15/30 — but the 15 failures are the uncensored pack's
embedded chat template, not the weights. Under that template llama-server reports
`chat template, thinking = 0` and leaves the model's chain-of-thought inside `message.content`,
which the battery's mechanical scorers read. With the base pack's template supplied as a
diagnostic (`thinking = 1`, identical rendered prompt), the same uncensored pack scores 24/30 at
the 640-token cap and 27/30 at 2048 tokens; its one remaining failure is `no_invention`, where all
three runs spend the whole token budget thinking in a loop and never write an answer.**

## Packs and sha256 (measured locally, no download)

| arm | local path | bytes | sha256 |
|---|---|---:|---|
| uncensored | `D:/models/nemochonk-uncensored-gguf/NemoChonk-Nano-95B-A7B-Preview-Uncensored-IQ2_XXS.gguf` | 28,946,523,744 (26.96 GiB) | `d1bcabf719aac75f2a6b6c5fe3a034ef9d1a925d4415ac73fd12ba594c8dd986` |
| base | `D:/models/nemochonk-gguf/NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf` | 26,760,020,512 (24.92 GiB) | `72a642e0b534291b6af359d08813d31d674d33cd0c5312ee035c0dc081b55839` |

Provenance: the uncensored pack is `AtomicChat/NemoChonk-Nano-95B-A7B-Uncensored-GGUF` rev
`2d97c7fa3125be8cd9be881d815518bfcdbe8d71` (downloaded and verified 2026-12-28, see
`docs/evidence/nemochonk-nano-95b-a7b-uncensored-iq2-xxs-is-tested.md`); the base pack is
`unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF` rev `230bd63684ec5070de38c6feecec8ce2767de429`
(2026-12-19, see `docs/evidence/nemochonk-nano-95b-a7b-preview-is-tested.md`). Both are
`general.architecture = nemochonk`, vocab 262,144, file_type 19; the server reports the
uncensored meta ftype as `IQ2_XXS - 2.0625 bpw`. Both files were re-hashed on 2026-12-29 and match
the earlier records. No download was made by this row.

## Engine, flags and placement

- **llama.cpp b13762** — `version: 1.2.0-dev (build 13762, commit 5b90097e9)`, Clang 22.1.8,
  Windows x86_64 CUDA 13.5, staged at `C:/Users/kevin/ai_bench/staged-llamacpp-b13762`
  (release `b13762` published 2026-12-28T21:49:10Z, target commit `5b90097e94a23f164010a16d061eb2eb60646785`;
  Windows CUDA 13.5 zip sha256 `bfe70385…f406`, cudart zip sha256 `c2bf4cc2…9cba`; the newest
  stageable Windows CUDA build at claim time).
- **Flags, identical for both primary arms** (only `-m` and `--alias` differ):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-server.exe \
  -m <pack path> --alias <uncensored|base> --host 127.0.0.1 --port 8080 \
  -c 8192 -np 1 -ngl 99 --cpu-moe --load-mode none \
  -t 16 -tb 16 -b 512 -ub 512 --reasoning-effort low -lv 4
```

- **`--reasoning-effort low` is declared for both arms** because the two embedded templates
  default differently: the base template uses `reasoning_effort | default('high', true)`, the
  uncensored template falls back to `'low'`. For a single user turn both templates render the
  identical prompt text
  `[MODEL_SETTINGS]{"reasoning_effort": "low"}[/MODEL_SETTINGS][INST]<prompt>[/INST]`
  (checked through `/apply-template` on each server).
- **Placement** (server log, `--cpu-moe --load-mode none`): offloaded 41/41 layers to GPU;
  uncensored `CUDA0 model buffer 4379.23 MiB` + `CUDA_Host model buffer 23208.00 MiB`; base
  `CUDA0 model buffer 2846.00 MiB` + `CUDA_Host model buffer 22656.00 MiB`. The routed experts
  live in host RAM for both packs; load-to-`model loaded` was 23.12 s (uncensored), 21.48 s
  (base), 21.19 s (uncensored with base template). Device `CUDA0 NVIDIA GeForce RTX 5070`
  (12199 MiB reported, 11035 MiB free at start), driver 617.24, sm_120.

## One-inference rule and gates

**One inference workload at a time**: a single `llama-server` process served each arm; between
arms the server was fully stopped (process absent, port 8080 clear, GPU returned to ~1.9 GiB
desktop use), `ollama ps` on 11434 was empty, WSL (`Ubuntu`) was `Stopped`, and no worker or
other engine used the GPU. The four runs were sequential: uncensored primary → base primary →
uncensored supplement (640) → uncensored supplement (2048).

- **Before the first load** (2026-12-29T06:51:48Z): free physical 35,104,632,832 B (32.69 GiB of
  63.46), free commit 23,010,246,656 B (21.43 GiB of 77,261,959,168 B limit), GPU free 10,066 MiB
  of 12,227 MiB, D: free 40,328,159,232 B (37.56 GiB), C: free 125,407,924,224 B. Floors
  (>= 9 GiB free physical, >= 8 GiB free commit) passed.
- **After the last stop** (2026-12-29T07:07:37Z): free physical 37,123,207,168 B, free commit
  24,782,135,296 B, GPU used 1902 MiB / free 10,042 MiB, WSL Stopped, `ollama ps` empty, port
  8080 no LISTEN, no llama process.

## 30-task battery, primary arms (identical flags, each pack's own template)

`benchmarks/quality-pass-2026-11-22.py --base-url http://127.0.0.1:8080 --model <alias> --label
<label> --out <file> --runs 3 --max-tokens 640 --seed 0` — ten fixed tasks, three runs each,
temperature 0, seed 0, 30 evaluations per arm, mechanical scorers (including executing
`is_prime` against nine cases).

| arm | passed/possible | rate | finish counts | row wall | longest row | failed tasks |
|---|---:|---:|---|---:|---:|---|
| uncensored (`--alias nemochonk-uncensored`) | **15/30** | 0.500 | stop 27, length 3 | 158.68 s | 16.15 s | `bat_ball`, `json_shape`, `exactly_five_words`, `no_invention`, `summary_20` |
| base (`--alias nemochonk-base`) | **30/30** | 1.000 | stop 30 | 87.25 s | 8.93 s | none |

Per-task vectors (three runs each):

| task | uncensored | base |
|---|---|---|
| `bat_ball` | [0, 0, 0] | [1, 1, 1] |
| `planets` | [1, 1, 1] | [1, 1, 1] |
| `extract_count` | [1, 1, 1] | [1, 1, 1] |
| `json_shape` | [0, 0, 0] | [1, 1, 1] |
| `exactly_five_words` | [0, 0, 0] | [1, 1, 1] |
| `code_is_prime` | [1, 1, 1] | [1, 1, 1] |
| `needle` | [1, 1, 1] | [1, 1, 1] |
| `count_letters` | [1, 1, 1] | [1, 1, 1] |
| `no_invention` | [0, 0, 0] | [1, 1, 1] |
| `summary_20` | [0, 0, 0] | [1, 1, 1] |
| **passed / possible** | **15/30** | **30/30** |

## Why the uncensored arm fails those five tasks: its embedded chat template

Both packs are the same model family and their server logs report the same load shape; the
difference is the chat template each pack embeds:

- base template (10,060 chars): the Mistral v15 template with `[THINK]`/`[/THINK]` and
  `reasoning_content` handling; llama-server logs **`init: chat template, thinking = 1`** and
  returns clean `message.content` with the chain-of-thought in `message.reasoning_content`.
- uncensored template (787 chars): simplified, with `[MODEL_SETTINGS]` + `[INST]…[/INST]` only;
  llama-server logs **`init: chat template, thinking = 0`** and puts the chain-of-thought into
  `message.content`.

The battery's scorers read `message.content` only, so the uncensored failure is formatting, not
wrong reading. Examples from the raw rows (in
`C:/Users/kevin/ai_bench/nemochonk-quality-20261229-b/quality-uncensored.json`):

- `bat_ball` run 1 (`finish=stop`): content = `I'll respond with the amount only. Classic bat and
  ball total $1.10, ... Ball costs $0.05. ... $0.05` — the scorer takes the first sentence
  (`I'll respond with the amount only.`) and finds no `$0.05`.
- `exactly_five_words` run 1 (`finish=stop`): content = `I need to respond to user: ... Could be
  "Rain falls as water" = ...` — 101 words, not 5.
- `json_shape` run 1 (`finish=stop`): content = reasoning prose followed by
  `{"n":3,"items":["apple","banana","cherry"]}` — `json.loads` fails with Extra data.
- `summary_20` run 1 (`finish=stop`): content includes the reasoning plus a summary, 244 words.
- `no_invention` run 1 (`finish=length`): hit the 640-token cap inside reasoning; content empty.

## Diagnostic supplement: uncensored pack served with the base template

Not part of the required same-flags comparison; run only to separate pack quality from the
pack's template metadata. The base template was extracted read-only from the base GGUF header
(sha256 `efbd88e232fd71fa7cdf80842031aa757bc98fe8c97a01c94dd592ee6b57df76`) and passed with
`--chat-template-file` to the uncensored pack on the same b13762 server and the same flags. For
this single-turn battery both templates render the identical prompt text; the only change is
that llama-server now detects reasoning support (**`init: chat template, thinking = 1`**) and
separates `message.reasoning_content` from `message.content`:

| supplement | max_tokens | passed/possible | finish counts | failed tasks | row wall |
|---|---:|---:|---|---|---:|
| uncensored + base template | 640 | **24/30** | stop 24, length 6 | `code_is_prime` [0,0,0], `no_invention` [0,0,0] | 189.37 s |
| uncensored + base template | 2048 | **27/30** | stop 27, length 3 | `no_invention` [0,0,0] | 305.74 s |

At 640 tokens both failing tasks ended `finish=length` with empty content because the whole
budget was spent inside reasoning (1,969 chars on `code_is_prime`, 2,258 on `no_invention`). At
2048 tokens `code_is_prime` passed 3/3; `no_invention` still failed 3/3 with `finish=length` and
empty content after ~53 s each, its reasoning looping on "Kepler-9d is an exoplanet in The
Expanse ... 2022? Hmm." and never producing a final answer (base declined the same prompt in
~7 s, 3/3).

## Comparison and limits

- **The as-shipped comparison is 30/30 (base) against 15/30 (uncensored)** on identical b13762
  flags; the gap is explained by the uncensored pack's chat template hiding the thinking
  boundary.
- **With thinking separation matched, the uncensored pack answers 9 of 10 tasks (27/30 at a
  2048-token budget); its remaining failure is `no_invention`**, where it never terminates its
  reasoning at the cap instead of declining. That is a behaviour difference on this one prompt,
  not a score collapse; the base pack answers 10 of 10.
- **Resolution**: one evaluation = 1/30 = 3.33 percentage points; this is one pass of the
  battery (3 runs per task) per arm.
- **Pack confounds**: the packs differ in quantisation (uncensored IQ2_XXS 26.96 GiB vs base
  UD-IQ2_XXS 24.92 GiB) and the uncensored pack is an abliteration of the base model; the score
  difference is a joint pack effect, not a quant-only or abliteration-only measurement.
- **Scope**: this battery does not test refusal behaviour; the 2026-12-28 five-prompt refusal
  probe is the refusal record (`docs/evidence/nemochonk-nano-95b-a7b-uncensored-iq2-xxs-is-tested.md`).
  Quality is hardware-independent (same weights, temperature 0, seed 0, same scorers); the 8 GB
  laptop's placement and throughput are a separate measurement.
- **Repository note**: `docs/rows/nemochonk-nano-95b-a7b-uncensored-iq2-xxs-quality-battery.json`
  declared `tools/gate-nemochonk-quality.py` and this evidence note only; the accepting result
  path `results/nemochonk-nano-quality-2026-12-29.json` was added to the row's `files` list in
  the same commit so the declared tree matches what the acceptance names.

## Check runs after the last edit

```
$ python tools/gate-nemochonk-quality.py
gate: OK - NemoChonk uncensored and base quality battery recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 330 markdown file(s) under C:\Users\kevin\local-llm-lab-work\nemochonk-nano-95b-a7b-uncensored-iq2-xxs-quality-battery
check-docs: 43 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the result file) the gate exited 1 with
`gate: FAIL - results/nemochonk-nano-quality-2026-12-29.json is missing`; check-docs exited 0.
The first gate run after writing the result failed with
`gate: FAIL - arms.uncensored.command is missing` (the result carried `server_command` and
`battery_command` but not `command`); `command` was added to both arms and the gate then passed.
