# Evidence: the-2-bit-qwen4-pack-is-scored-on-the-quality-instrument
(measured 2026-12-05; branch `plan/the-2-bit-qwen4-pack-is-scored-on-the-quality-instrument`)

Row acceptance: `python instruments/knowledge-deep-mirror/knowledge_deep.py --model <qwen4 pack served at -ngl 99 -ncmoe 16>
--forms facts,paper` twice per form, and `docs/QWEN4-IQ2-XXS-QUALITY-2026-12-06.md` must say whether the pack lands inside
the recorded bands (Coder IQ4_XS: 24/25, 1.000, 0.895; 414 words, 1.000 - Bonsai Q2_0: 25/25, 1.000, 0.929; 412 words,
0.947) at temperature 0 with `enable_thinking=false`.

## 1. Environment

```
llama.cpp 1.1.1-dev (build 12994, commit c3e91d61a), Clang 22.1.8, Windows x86_64, CUDA backend
model: D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf (+ 00002), unsloth/Qwen4-35B-A3B-GGUF @ 85a51187
server: -ngl 99 -ncmoe 16 -t 16 -fa on -c 8192 --host 127.0.0.1 --port 11436 --chat-template-kwargs {"enable_thinking": false}
```

Gates: GPU 10,980 MiB free before load; while serving 2,722 MiB free of 12,227, driver 617.24; free physical 27.72 GiB of
63.46 (floor 9); commit free 29.97 GiB of a 78.96 GiB limit (floor 8). One inference workload.

`/v1/models` answers; `/props` reports `reasoning_effort_levels: ['low','high','xhigh']`, `reasoning_effort_rejected:
['minimal','medium','max']`, and a template whose header reads "Qwen4 Jinja chat template for compatibility only".

## 2. Why `enable_thinking=false` is a server default here (measured, not chosen)

Instrument default path (`--knob nested`, nested `reasoning_effort: none` + `enable_thinking: false`):

```
HTTP 500 {"error":{"code":500,"message":"... Jinja Exception: Unexpected reasoning effort none. Supported efforts are
xhigh, high, low and off."}}
```

`reasoning_effort: low` with the switch:

```
HTTP 500 "... Jinja Exception: Conflicting thinking settings: enable_thinking=false with reasoning_effort=low."
```

`enable_thinking: false` alone, and top-level `reasoning_effort: none` plus the switch, both answer **200** with
content-only replies. The template's own branch is `enable_thinking=false -> effort='off'`.

Server default applied (`--chat-template-kwargs '{"enable_thinking": false}'`), read back through `/apply-template`
(POST `{"messages":[{"role":"user","content":"hi"}]}`):

```
<|im_start|>system
Reasoning effort is set to off.<|im_end|>
<|im_start|>user
hi<|im_end|>
<|im_start|>assistant
<think></think>
```

So every request through this server renders with thinking off, and the instrument's top-level `reasoning_effort: none`
does not reach the template as a conflicting level (200, content only). `--no-thinking` is inert under `--knob top`
(`knowledge_run.py:173-180`: the switch is added only in the `nested` branch).

## 3. Runs (command shape and labels)

```
python instruments/knowledge-deep-mirror/knowledge_deep.py --url http://127.0.0.1:11436 --model local \
  --label qwen4-facts-c --forms facts --knob top --no-thinking --timeout 600
python instruments/knowledge-deep-mirror/knowledge_deep.py --url http://127.0.0.1:11436 --model local \
  --label qwen4-paper-c --forms paper --knob top --no-thinking --timeout 900
```
and the same with labels `qwen4-facts-d` / `qwen4-paper-d`. Labels `a`/`b` ran the identical commands before the server
default was set; all four runs per form produced identical scored blocks.

Printed:

```
facts : 24 listed, grounded 1.000, numeric 1.0, ungrounded 0
paper : 3 papers, mean 395 words, on-subject 3, distinct topics 1, grounded 0.952
```

Result files (copied to `C:/Users/kevin/AppData/Local/Temp/omp-scratch/q4-quality/`):

| file | sha256 of scored `forms` block | facts listed / grounded / numeric | paper words / grounded / topics |
|---|---|---|---|
| knowledge-deep-result-qwen4-facts-a.json | 6b440857755b20a2… | 24 / 1.000 / 1.000 | - |
| knowledge-deep-result-qwen4-facts-b.json | 6b440857755b20a2… | 24 / 1.000 / 1.000 | - |
| knowledge-deep-result-qwen4-facts-c.json | 6b440857755b20a2… | 24 / 1.000 / 1.000 | - |
| knowledge-deep-result-qwen4-facts-d.json | 6b440857755b20a2… | 24 / 1.000 / 1.000 | - |
| knowledge-deep-result-qwen4-paper-a.json | 454d3311f5992be4… | - | 395 / 0.952 / 1 |
| knowledge-deep-result-qwen4-paper-b.json | 454d3311f5992be4… | - | 395 / 0.952 / 1 |
| knowledge-deep-result-qwen4-paper-c.json | 454d3311f5992be4… | - | 395 / 0.952 / 1 |
| knowledge-deep-result-qwen4-paper-d.json | 454d3311f5992be4… | - | 395 / 0.952 / 1 |

Every result records `corpus_sha256 = 05e8091aab2b…`, `sampling = {temperature: 0, seed: 20261009, seeds_repeats: 3}`.

## 4. The truncation (why 24 facts and 395 words)

Server log, both forms: `eval time = 6087.43 ms / 512 tokens`, `6087 ms / 512`, `6144.47 ms / 512`, `6199.70 ms / 512`,
`6145.49 ms / 512`, `6125.92 ms / 512` - every reply stopped on the instrument's `max_tokens: 512` (items are declared
`suite='mmlu'`; `knowledge_run.py:160`). Visible in the artifacts:

- facts, last of the 24 counted lines: `Mars has a thin atmosphere composed of` (38 chars, no ending) - fact 25 was cut.
- paper, last words: `A crewed mission beginning in the 2040s would place the` - cut mid-sentence.
- band comparison, Bonsai's recorded paper ends `...the effects of microgravity, radiation, and isolation on the human body
  and mind are` (also cut, 412 words); the Coder's ends `...inspires future generations to pursue STEM careers.\n\n`
  (complete, 414 words).

## 5. The 24 complete facts (Qwen4 run `facts-c`; identical in all runs)

```
Mars has a mean distance from the Sun of about 228 million kilometers.
Mars has two moons named Phobos and Deimos, discovered by Asaph Hall in 1877.
The surface of Mars appears red due to iron oxide in the soil.
Mars has a day length of approximately 24 hours and 37 minutes.
Olympus Mons on Mars is the tallest volcano in the solar system at about 22 kilometers high.
Valles Marineris on Mars is a canyon system stretching over 4,000 kilometers long.
NASA's Mariner 4 spacecraft flew past Mars on July 14, 1965.
Mariner 4 returned the first close-up images of Mars in 1965.
The Soviet Union's Mars 3 spacecraft achieved the first soft landing on Mars on December 2, 1971.
Viking 1 was the first spacecraft to successfully land and operate on Mars on July 20, 1976.
The Mars Global Surveyor operated from 1997 to 2006.
The Mars Exploration Rover Spirit landed on Mars on January 4, 2004.
The Mars Exploration Rover Opportunity landed on Mars on January 25, 2004.
Opportunity operated on Mars for over 14 years before losing contact in 2018.
The Mars Curiosity rover landed in Gale Crater on August 6, 2012.
Curiosity uses a radioisotope thermoelectric generator powered by plutonium-238.
The Mars Reconnaissance Orbiter arrived at Mars in March 2006.
The European Space Agency's Mars Express arrived at Mars on December 25, 2003.
The Phoenix lander touched down on Mars on May 25, 2008.
The InSight lander touched down on Mars on November 26, 2018.
The Perseverance rover landed in Jezero Crater on February 18, 2021.
Perseverance collected its first Martian rock sample on August 6, 2021.
The Ingenuity helicopter made its first flight on Mars on April 19, 2021.
Mars has a thin atmosphere composed of
```

Score block: `numeric_claims 19, numeric_ok 19, numeric_rate 1.0, facts_with_numbers 18, facts_ungrounded 0,
facts_grounded 24, words 292`.

## 6. The paper (run `paper-c`, seed 0; all three seeds and both runs identical)

Topic line: `The Case for a Manned Mission to Mars by 2040`. `words 395, sentences 21, paragraphs 5,
vword_coverage 0.68, grounded 0.952, numeric_claims 3, numeric_ok 0, numeric_rate 0.0`.

The 0.0 numeric rate is not a band axis and is not a quality signal: the instrument's `figures()` rule counts only 4+ digit
or decimal numbers, and this paper's only countable figures are **`2040` three times** - a future date no corpus page
carries, so none traces. The metrics table in the doc quotes grounding, the gated axis.

## 7. What would falsify this

- A second topic (not Mars) where the corpus does not hand over the famous dates: if the numeric 1.000 falls to the band's
  0.9, the "not visible here" verdict is about the subject, not the quantisation.
- Raising `max_tokens` for both forms on all three packs: if Qwen4's paper grounding falls below 0.947 on a finished
  paper, the cap is hiding the quality difference rather than truncating equally.
- Two more Qwen4 packs at the same bpw from other publishers (`AtomicChat/...AD-IQ2_XXS`, 2026-12-05): if they score the
  same, the number is this geometry's; if they score lower, it is this publisher's.
