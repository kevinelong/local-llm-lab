# Evidence: qwen4-iq2-xxs-knowledge-b13762

Date: 2026-12-29. Row: `docs/rows/the-qwen4-iq2-xxs-knowledge-score-is-remeasured-on-b13762.json`
("The Qwen4-35B-A3B UD-IQ2_XXS knowledge-deep facts/paper score is re-measured on the staged llama.cpp
b13762 so both instruments read one build"). Result JSON:
`results/qwen4-iq2-xxs-knowledge-b13762-2026-12-29.json`.

**Outcome: on staged llama.cpp b13762 (build 13762, commit 5b90097e9) with thinking off and the current
2048-token reply cap, the Qwen4-35B-A3B UD-IQ2_XXS pack lists 26 facts (all 26 grounded 1.000, numeric
rate 1.000, 17/17 figures traceable, finish stop), writes a 511-word paper on 3 of 3 seeds (grounded
1.000, 0 truncated), and the second run is byte-identical. Against the 2026-12-05 b12994 record
(24 of 25 facts, grounded 1.000, numeric rate 1.000, paper 395 words, paper grounding 0.952 at the
512-token reply cap), every difference is explained by the reply cap and corpus change - the build
itself does not move the knowledge-deep score: the 2026-12-11 recap on b12994, same 2048 cap and same
corpus, already read 509 words / 0.923; b13762 reads 511 words / 1.000 on a different paper topic.**

## Measured numbers on b13762 (2026-12-29)

| form / metric | this run, b13762 (2048 cap, corpus 805ec714) | 2026-12-05 b12994 record (512 cap, corpus 05e8091a) | 2026-12-11 b12994 recap (2048 cap, corpus 805ec714) |
|---|---:|---:|---:|
| facts listed (asked 25) | **26** (not truncated, finish stop) | 24 (25th cut by cap) | not run |
| facts grounded | **1.000** (26/26) | 1.000 (24/24) | - |
| facts numeric rate | **1.000** (17/17 figures, 16 lines with figures) | 1.000 (19/19) | - |
| paper mean words (3 seeds) | **511** (511, 511, 511) | 395 (cut by cap) | 509 |
| paper grounding | **1.000** (20/20 sentences) | 0.952 | 0.923 |
| paper on-subject / distinct topics | 3/3, 1 | 3/3, 1 | 3/3, 1 |
| paper truncated / counted | 0 / 3 | truncated by cap | 0 / 3 |
| repeat identical | **true** (forms sha256 `13c628cf…` both runs) | true | - |

Both runs (`qwen4-knowledge-b13762-run1`, `run2`) produced the identical `forms` block:
`13c628cfecc158c2732bec43cf14055211613e6bd9dafca1d268172fea50c4ff` (17,972 bytes). Temperature 0,
seed 20261009. Paper topic line: "The Subsurface Aquifer Network of Mars: A Key to Future Human
Settlement"; the three seeded papers are byte-identical. Paper numeric claims are 2 with 1 traceable
(numeric rate 0.5 on this topic); paper numeric rate is not the gated axis and is recorded for
completeness.

## Does b13762 change the 2026-12-05 numbers at the 2048-token cap?

No, not beyond what the cap and corpus already changed on b12994.

- The 2026-12-05 record (`docs/QWEN4-IQ2-XXS-QUALITY-2026-12-06.md`, build b12994, 512-token cap,
  scratch corpus inner sha `05e8091a…`) had facts 24 of 25 (the 25th cut at 512 tokens), grounded
  1.000, numeric rate 1.000, paper 395 words (cut mid-sentence), grounding 0.952.
- The 2026-12-11 recap re-ran the paper form on the same b12994 with the instrument's raised 2048 cap
  and the committed mirror corpus (inner sha `805ec714…`): 509 words, grounding 0.923, 0 truncated.
  So the 395 -> ~510 move is the reply cap (plus the corpus), not the engine.
- On b13762 with that same 2048 cap and same corpus (`805ec714…`): facts 26 listed, grounded 1.000,
  numeric rate 1.000; paper 511 words, grounding 1.000. The facts form had no 2048-token baseline on
  b12994, so the 24 -> 26 listed move is build + cap + corpus together; the paper difference against
  the b12994 recap is +2 words and two more grounded sentences of 20 on a different topic, with one
  paper sample per run (identical across repeats) and no evidence the build is responsible.
- The corpus differs between the 2026-12-05 record (`05e8091a…`, scratch copy) and the committed
  mirror corpus used here (`805ec714…`, the same one the 2026-12-11 recap used). The 2026-12-05
  numbers therefore cannot be compared to today's without naming both the cap and the corpus.

## Pack, engine and command

- Pack shards re-hashed on 2026-12-29, matching the 2026-12-29 quality-battery record:
  - `D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf` 11,876,524,128 B,
    sha256 `514843cfeff9b3d621db01b91ede4607b8796b2a3ad84a22120914bbc1cfa295`
  - `D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf` 11,520,258,240 B,
    sha256 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
  - `unsloth/Qwen4-35B-A3B-GGUF` revision `85a51187d937d87d799be9a10fa30732ee31432c`, UD-IQ2_XXS
    (IQ2_XXS - 2.0625 bpw), 21.78 GiB. No download was made.
- Engine: llama.cpp b13762, `version: 1.2.0-dev (build 13762, commit 5b90097e9)`, Clang 22.1.8,
  Windows x86_64, CUDA 13.5, staged at `C:/Users/kevin/ai_bench/staged-llamacpp-b13762` (release
  published 2026-12-28T21:49:10Z, target commit `5b90097e94a23f164010a16d061eb2eb60646785`; zip
  sha256 `bfe70385…f406`, cudart `c2bf4cc2…9cba`). Same staged build as the 2026-12-29 quality
  battery.
- Server command (port 8080, no other engine resident):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-server.exe \
  -m D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf \
  --alias qwen4-35b-a3b-iq2_xxs --host 127.0.0.1 --port 8080 \
  -c 8192 -np 1 -ngl 99 -ncmoe 16 -t 16 -fa on \
  --chat-template-kwargs '{"enable_thinking": false}' -lv 4
```

- Instrument command (run from a scratch copy of `instruments/knowledge-deep-mirror/`, so no result
  file lands in the repo directory; the script and corpus are unchanged):

```
python C:/Users/kevin/ai_bench/qwen4-knowledge-20261229/instrument/knowledge_deep.py \
  --url http://127.0.0.1:8080 --model qwen4-35b-a3b-iq2_xxs \
  --knob top --no-thinking --forms facts,paper --seeds 3 \
  --label qwen4-knowledge-b13762-run1   # and -run2 for the repeat
```

- Reasoning setting: **thinking off**, delivered the same way as the 2026-12-05 record. The server's
  template default is `enable_thinking=false`, and the instrument sends top-level
  `reasoning_effort: none` (`--knob top --no-thinking`). `POST /apply-template` on the live server
  rendered:

```
<|im_start|>system
Reasoning effort is set to off.<|im_end|>
<|im_start|>user
hi<|im_end|>
<|im_start|>assistant
<think></think>
```

  The think block is pre-closed and the scored replies carry content only.
- Placement (server log, mmap): 42/42 layers offloaded; `CUDA0 model buffer size = 7282.81 MiB`;
  CPU_Mapped 2112.00 + 1184.00 + 272.81 + 10986.57 MiB; CUDA0 KV 160.00 + 40.00 MiB, RS 63.09 MiB,
  compute 176.64 MiB. Card used 9900 of 12227 MiB while serving = **2327 MiB free**, above the
  0.5 GiB floor; 8 generated replies (2 facts + 6 papers, 658 tokens for each paper and 523 for the
  first facts) all ended `truncated = 0`; decode ~82-85 tok/s.

## One-inference rule and gates

**One inference workload at a time**: one `llama-server` process served both instrument runs
sequentially; `ollama /api/ps` was empty throughout, WSL (`Ubuntu`) was `Stopped`, no other engine or
worker used the GPU. The server was tree-killed and the machine re-checked.

| phase | UTC | free physical GiB (floor 9) | commit headroom GiB (floor 8) | GPU used / free MiB | state |
|---|---|---:|---:|---|---|
| before | 2026-12-29T09:38:51Z | 33.60 | 22.31 | 1901 / 10326 | port 8080 clear, no llama process |
| while serving | 2026-12-29T09:40:40Z | 22.34 | 12.44 | 9900 / 2327 | above the 0.5 GiB free-VRAM floor |
| after stop | 2026-12-29T09:40:54Z | 33.89 | 22.66 | 1901 / 10326 | no LISTEN on 8080, no llama process |

Commit headroom is `FreeVirtualMemory` of the 71.96 GiB limit; physical is `FreePhysicalMemory` of
63.46 GiB. `server_stopped` true: port 8080 has no LISTEN, no `llama-server.exe` remains, GPU back to
1901 MiB desktop use. D: 37.56 GiB and C: 113.46 GiB free throughout.

## Limits

- Three variables changed between the 2026-12-05 record and this run (build b12994 -> b13762, reply
  cap 512 -> 2048, corpus `05e8091a…` -> `805ec714…`); only the paper form has a b12994 control at
  the new cap and corpus (the 2026-12-11 recap, 509 words / 0.923). The facts form has no such
  control, so the facts change is attributed to cap+corpus+build together.
- One facts list and one paper topic, each repeated twice identically. The grounding check is coarse
  (proper noun or figure present in the pinned corpus), not truth, and the paper's numeric rate is
  1/2 here although it is not the gated axis.
- Context was 8,192 tokens, single slot, one request at a time; no long-context, tool-call or agent
  behaviour is measured by this instrument.

## Check runs after the last edit

```
$ python tools/gate-qwen4-knowledge-b13762.py
gate: OK - Qwen4 IQ2_XXS knowledge-deep re-measured on b13762
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: ok
docs_exit=0
```

## Raw evidence (outside the repo, on this box)

- `C:/Users/kevin/ai_bench/qwen4-knowledge-20261229/instrument/knowledge-deep-result-qwen4-knowledge-b13762-run1.json`
  and `…-run2.json` (full instrument results, including the paper reply texts)
- `C:/Users/kevin/ai_bench/qwen4-knowledge-20261229/llama-server.log` (`-lv 4`)
- `C:/Users/kevin/ai_bench/qwen4-knowledge-20261229/gates-before.txt`, `gates-while-serving.txt`,
  `gates-after.txt`, `apply-template.json`
