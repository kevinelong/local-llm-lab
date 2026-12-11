# Two bits of Qwen 4: the UD-IQ2_XXS pack on the facts/paper instrument (measured 2026-12-05)

Row `the-2-bit-qwen4-pack-is-scored-on-the-quality-instrument`. The speed row (`a-35b-moe-on-this-card-is-measured`)
put `unsloth/Qwen4-35B-A3B-GGUF` UD-IQ2_XXS on this card at **126.04 tok/s tg128** and named the gap itself: 2.06 bpw,
mixed IQ2_XXS/IQ2_XS/IQ2_S expert types, and a 2026-12-04 third-party warning that Qwen4 is harder to quantise than
3.6/3.8 at the same bpw. This is the same pack on the same instrument that scored Qwen3-Coder-30B-A3B IQ4_XS and
Ternary Bonsai 27B Q2_0, twice per form.

## Verdict, first

| form / metric | **Qwen4-35B-A3B UD-IQ2_XXS** | Qwen3-Coder-30B-A3B IQ4_XS (band) | Ternary Bonsai 27B Q2_0 (band) |
|---|---|---|---|
| facts listed (asked 25) | **24** (25th cut by the 512-token cap) | 24 | 25 |
| facts grounded | **1.000** (24/24) | 1.000 | 1.000 |
| facts numeric rate | **1.000** (19/19 figures traceable) | 0.895 | 0.929 |
| paper words (mean of 3 seeds) | **395** (cut by the same cap) | 414 | 412 |
| paper grounding | **0.952** | 1.000 | 0.947 |
| paper on-subject / distinct topics | **3/3, 1** | 3/3, 1 | 3/3, 1 |

**It lands inside the recorded band on every axis but paper length, and above it on the numeric one.** Listed facts and
grounding land exactly at the Coder end (24, 1.000); the numeric rate is **1.000 against 0.895 and 0.929**, the sharpest
check the instrument has (only 4+ digit or decimal figures count, and each must occur in the pinned corpus). Paper
grounding is between the two (0.952 vs 0.947 and 1.000). The one number outside is paper length - **395 words against
412/414** - and it is the instrument's 512-token reply cap, not a shorter paper: the reply stops mid-sentence
("...would place the"), as Bonsai's band run does ("...and mind are"), while the Coder band run happened to finish a
sentence at 414. **"Two bits of Qwen 4" does not cost measurable quality on this instrument**; the 2026-12-04 warning is
not reproduced here at this bit width on these two forms.

## The pack and the engine

- Pack: `D:/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf` (+ shard 2), from
  `unsloth/Qwen4-35B-A3B-GGUF` revision `85a51187d937d87d799be9a10fa30732ee31432c`, UD-IQ2_XXS, 21.78 GiB in two shards,
  both sha256-verified in the speed row.
- Engine: `llama.cpp 1.1.1-dev, build 12994, commit c3e91d61a`, Clang 22.1.8, Windows x64, CUDA backend, driver 617.24 -
  the same binary that measured the speed row and the Bonsai band row, so the engine is not a variable between them.
- Served as the acceptance states: `-ngl 99 -ncmoe 16 -t 16 -fa on -c 8192 --port 11436`. `llama-bench`'s `-ncmoe 16`
  cell is the cheapest one that clears this lab's 0.5 GiB free-VRAM floor (8,884 MiB peak, 3,315 MiB free) and reads
  85.94 tok/s; here the card showed **2,722 MiB free while serving** (10,980 MiB free before load, so the server plus
  the desktop take ~9.5 GiB) - above the 0.5 GiB floor, unlike the ncmoe 0 cell (419 MiB free).
- Gates while serving: **27.72 GiB free physical of 63.46** (floor 9), **29.97 GiB free commit of a 78.96 GiB limit**
  (floor 8). One inference workload; nothing else loaded.

## The precondition this template imposed, and how `enable_thinking=false` was delivered

The acceptance names temperature 0 with `enable_thinking=false`. Temperature and seed come from the instrument
(`TEMPERATURE = 0`, `SEED = 20261009`); `enable_thinking` could not be sent the way the instrument sends it, and the
reason is in this pack's chat template, not in the instrument.

The template (read back from `/props`; its own header says *"Qwen4 Jinja chat template for compatibility only"*) accepts
exactly four effort levels - `xhigh`, `high`, `low`, `off` - and refuses any other combination:

```
POST with chat_template_kwargs {"reasoning_effort": "none", "enable_thinking": false}
  -> HTTP 500  Jinja Exception: Unexpected reasoning effort none. Supported efforts are xhigh, high, low and off.
POST with chat_template_kwargs {"reasoning_effort": "low", "enable_thinking": false}
  -> HTTP 500  Jinja Exception: Conflicting thinking settings: enable_thinking=false with reasoning_effort=low.
```

The instrument's default path (`--knob nested`, `reasoning_effort: none`) is therefore rejected by this template, and its
`--no-thinking` switch only exists inside that same nested branch - so `--no-thinking` is inert with `--knob top` (code
reading, `knowledge_run.py:173-180`). Two ways out exist without editing the instrument, and one was used:

1. **Used: `enable_thinking=false` as the server's template default**, `--chat-template-kwargs '{"enable_thinking": false}'`,
   with `--knob top` so the request stops sending the rejected nested level (its top-level `reasoning_effort: none` is
   accepted; measured 200). Verified structurally, not inferred - `POST /apply-template` renders the conversation this
   server actually builds:

   ```
   <|im_start|>system
   Reasoning effort is set to off.<|im_end|>
   <|im_start|>user
   hi<|im_end|>
   <|im_start|>assistant
   <think></think>
   ```

   `effort = 'off'` is what the template's `enable_thinking=false` branch sets, and the think block is pre-closed, so
   nothing is generated inside it. The scored replies contain `content` only (no `reasoning_content`).

2. Not used: a code change to send `chat_template_kwargs.enable_thinking` without a level. It would make the request
   itself carry the switch, but it edits the instrument, which this row does not declare.

**Declared difference from the band runs**: both band rows were taken with `--knob nested` and their own templates, which
accept `none`; this row ran `--knob top` with the switch at the server. Everything else - prompts, forms, scoring,
temperature, seed, corpus (`sha256 05e8091a…`), reply cap - is identical, and the instrument's own result JSON records
`temperature: 0, seed: 20261009`.

## The runs

Twice per form, same server, in this order (`python instruments/knowledge-deep-mirror/knowledge_deep.py --url
http://127.0.0.1:11436 --model local --knob top --no-thinking --label qwen4-<form>-<run> --forms <form>`):

| run | form | facts listed | grounded | numeric | paper words | paper grounded | topics |
|---|---|---|---|---|---|---|---|
| c | facts | 24 | 1.000 | 1.000 | - | - | - |
| d | facts | 24 | 1.000 | 1.000 | - | - | - |
| c | paper | - | - | - | 395 | 0.952 | 1 (3/3 on-subject) |
| d | paper | - | - | - | 395 | 0.952 | 1 (3/3 on-subject) |

**Both repeats are byte-identical** (`sha256` of the scored `forms` block: facts `6b440857755b20a2…` in all runs, paper
`454d3311f5992be4…` in all runs). Two earlier pairs taken before the server default was set (labels `a`/`b`) produced the
same bytes, so the switch's *effect* is visible in the template and its *result* is the same content: at temperature 0
this pack is deterministic on both forms here (byte-identical content across all four runs per form).

Length is the cap, not the model. The instrument sends `max_tokens: 512` for both forms (items are declared
`suite='mmlu'`, `knowledge_run.py:160`), and this server logs `eval time = 6087 ms / 512 tokens` for each paper and each
facts reply. Consequences visible in the artifacts: the facts reply ends on line 24, *"Mars has a thin atmosphere composed
of"* - the 25th fact was being written when the cap hit - and the paper ends mid-sentence. Both bands were taken through the
same cap: **Bonsai's band paper also ends mid-sentence** ("...radiation, and isolation on the human body and mind are"),
which is why 412 words; the Coder's ended on a sentence at 414. So the honest reading of "395 words" is "the cap arrived
about 4 % sooner in tokens-per-word", not "a shorter argument".

## What the facts list actually says, and its limit

The 24 complete facts are the famous, checkable spine of the corpus - distance (228 million km), the two moons and Asaph
Hall (1877), the 24 h 37 min sol, Olympus Mons at ~22 km, Valles Marineris at 4,000 km, Mariner 4 (1965), Mars 3 (1971),
Viking 1 (1976), Pathfinder-era orbiters (1997-2006), Spirit and Opportunity (2004), Curiosity in Gale (2012), Mars Express
(2003), Phoenix (2008), InSight (2018), Perseverance in Jezero (2021), Ingenuity's first flight (April 19, 2021) - every one
of the 19 distinct figures traceable to the pinned corpus, none invented.

That is a **grounding** result, not a truth result: the instrument cannot tell a true sentence from a well-grounded false
one, and this list is exactly the subset of Mars facts an encyclopedia corpus can confirm. A higher numeric rate than the
two bands (19/19 vs 0.895/0.929) is partly **which** figures each model chose - all three packs cite the same famous
events, so the check is close to saturated on this subject. It is reported as measured, not as a general claim about
2-bit factuality.

## Readings

- **Speed and quality are not a trade on this pack at this instrument**: 126 tok/s decode (ncmoe 0) or 85.94 (ncmoe 16)
  with facts 24/25, grounded 1.000, numeric 1.000 and a 395-word paper at 0.952 - equal to or above both band packs on
  every facts axis (Bonsai's 0.947 and the Coder's 1.000 bracket the paper grounding from below and above). The
  2026-12-04 "Qwen4 is harder to quantise" warning is **not visible here**.
- **The one axis where it is measurably different is paper grounding**: 0.952 against the Coder's 1.000, equal to Bonsai's
  0.947 within one sentence of 21. That is the axis to watch on a harder topic, not the numeric one.
- **The instrument saturates on Mars facts** at this class of model - three packs, three 24-25/25 lists, all grounded. A
  discriminating follow-up is a facts list on a topic the corpus does not hand over so easily, or the KLD harness.

## NOT established here

- **Truth.** Grounding is coarse by design and stated so in the instrument's own docstring; nothing here says the 24
  facts are *correct*, only that they name corpus entities and cite corpus figures.
- **Anything beyond the 512-token cap.** Both forms are truncated replies; a paper that is allowed 900 tokens and a facts
  list that finishes 25 are not in this row, and the band numbers share the same cap.
- **Long context, tool calls, or agent work.** Two single-turn prose forms on one server at 8,192 tokens of context.
- **A KLD measurement.** This is a task-shaped instrument; the KLD harness (`instruments/kld_compare.py`) is the
  distribution-shaped one and was not run.
- **That `-ncmoe 16` is the right serving cell for agent work.** It is the cell the acceptance names and the cheapest that
  clears the VRAM floor; ncmoe 1/2 prefilled ~22 % faster in the speed row but leave 445/439 MiB free.

## Artifacts

- Commands and raw results: `docs/evidence/the-2-bit-qwen4-pack-is-scored-on-the-quality-instrument.md` (the eight scored
  JSONs are copied to `C:/Users/kevin/AppData/Local/Temp/omp-scratch/q4-quality/`, which is scratch, not committed).
- Server log: `C:/Users/kevin/AppData/Local/Temp/omp-scratch/q4-quality-server2.log`; the probe that showed the template's
  500s is reproduced in the evidence file.
- The mirror ships code only; the pinned corpus (`knowledge-deep-corpus-20261010.json`, sha256 `c41ba5b6…`, the file the
  instrument asserts) and `rescore.py` live in the non-repository scratch area
  `C:/Users/kevin/ai_bench/new-items-20261007/` and were copied in for the run, then removed.

## Re-run 2026-12-11: the cap no longer cuts, and 509 is not a model change

The instrument's reply cap was raised for the long forms after this document was written (`e9dd81a`, `994e12e`,
2026-12-05 11:30/14:24) - a reply that ends with `finish_reason=length` is now marked truncated and **excluded from
the length comparison** instead of being averaged. The paper form was re-run once to prove that on this pack:

```
python instruments/knowledge-deep-mirror/knowledge_deep.py --url http://127.0.0.1:11441   --model qwen4-35b-a3b-iq2_xxs --label qwen4-paper-recap-2026-12-11 --forms paper --seeds 3 --no-thinking --knob top
paper  : 3 papers, 3 counted, mean 509 words, on-subject 3, distinct topics 1, grounded 0.923
```

From the result JSON (`knowledge-deep-result-qwen4-paper-recap-2026-12-11.json`):

| field | value |
|---|---|
| `forms.paper.excluded_truncated` | **0** |
| `rows[0..2].truncated` | `false`, `false`, `false` |
| `rows[*].words` | 509, 509, 509 |
| `corpus_sha256` | `805ec7147ef8f490…` |

**509 is not a smarter model than 395.** Two things changed at once: the cap (2048 for deep forms, so the paper is no
longer cut mid-sentence) and the **corpus** (`805ec714…` here against `05e8091a…` in the bands), so the number cannot
be compared to the 395/412/414 row above. What the re-run does establish is the acceptance's point: a reply is no
longer averaged into a length it did not reach - three replies, none truncated, and the length is the instrument's
measurement rather than its cap.
