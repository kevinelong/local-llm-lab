# the-instrument-does-not-cut-its-own-answers

Row: `the-instrument-does-not-cut-its-own-answers`. Measured 2026-12-11; the instrument's cap was raised after the quality document was written, so the
re-run is the evidence that a cut reply is no longer averaged into a length it never reached.

## 1. The cap logic proves itself

```
$ python instruments/knowledge-deep-mirror/knowledge_deep.py --cap-selftest
PASS a fact list that finished is not marked
PASS the deep forms get a larger allowance than the multiple-choice form  deep=2048 mmlu=512
8 of 8 checks passed
```

Exit 0: a reply ending with `finish_reason=length` is marked truncated and excluded from the length comparison, and
the deep forms carry a larger allowance (2048) than MMLU (512).

## 2. The paper form re-run on the Qwen4 IQ2_XXS pack

Server: the lab's 59b7165 build, `-ngl 99 -ncmoe 16 -t 16 -fa on -c 8192`, no thinking. Gates at load: 31.53 GiB free
physical, 24.77 GiB commit free.

```
paper  : 3 papers, 3 counted, mean 509 words, on-subject 3, distinct topics 1, grounded 0.923
forms.paper.excluded_truncated = 0
rows[0..2].truncated = false, false, false ; words 509, 509, 509
corpus_sha256 = 805ec7147ef8f490...
```

Three replies, none truncated, so the mean length is a measurement of the replies rather than of the cap.

## 3. What the number is not

509 words is not a better model than the earlier 395. The cap changed (512 -> 2048 for deep forms) **and** the corpus
changed (`805ec714...` against `05e8091a...` in the recorded bands), so the two lengths are not comparable; the
quality doc records the re-run with that caveat. The fact that 509 is identical across the three seeds at temperature 0
is itself worth knowing: this pack is deterministic on this prompt, which the repeats protocol would formalise.
