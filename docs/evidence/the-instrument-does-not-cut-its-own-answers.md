# the-instrument-does-not-cut-its-own-answers - evidence

Date: 2026-12-05. Branch `plan/the-instrument-does-not-cut-its-own-answers` (worktree). **No model was loaded, no
inference was run and no GPU gate was touched**: the acceptance is a self-test over the marking rule, and the
paper form is driven by a stub responder that carries its own `finish_reason`. The pinned corpus, the engine and
the 12 GB card are not needed to answer the question this row asks.

## Acceptance, run in this worktree

| command | exit | what it printed |
|---|---|---|
| `python knowledge_deep.py --cap-selftest` | **0** | `8 of 8 checks passed` - a `finish_reason=length` reply is marked `truncated`, a cut paper contributes `mean_words=None counted=0`, a finished paper contributes `mean_words=59 counted=1`, the facts form records its own flag, and `deep=2048` against `mmlu=512` |
| `python tools/check-docs.py --root .` | **0** | `check-docs: ok` (221 markdown files, 12 rows) |
| `python -m py_compile knowledge_deep.py instruments/knowledge-deep-mirror/knowledge_deep.py instruments/knowledge-deep-mirror/knowledge_run.py` | **0** | - |
| mutation control, `is_truncated -> False` | **1** | three checks red, e.g. `FAIL a cut paper contributes no mean  mean_words=59 counted=1` |
| mutation control, mean over every row | **1** | four checks red, e.g. `FAIL a truncated reply is excluded from the length mean  {'mean_words': 407, 'excluded_truncated': 0, 'counted': 3}` |

## The self-test, verbatim

```
$ python knowledge_deep.py --cap-selftest
PASS a truncated reply is excluded from the length mean  {'mean_words': 413, 'excluded_truncated': 1, 'counted': 2}
PASS all-truncated reports no mean rather than zero  {'mean_words': None, 'excluded_truncated': 1, 'counted': 0}
PASS a reply ending finish_reason=length is marked truncated
PASS a cut paper contributes no mean  mean_words=None counted=0
PASS a finished paper is the one the mean counts  mean_words=59
PASS the fact list records its own truncation  25 listed
PASS a fact list that finished is not marked
PASS the deep forms get a larger allowance than the multiple-choice form  deep=2048 mmlu=512
8 of 8 checks passed
```

The three middle rows are the ones that matter, because they run **`run(['paper'], ...)` and `run(['facts'], ...)`
itself** - the real form code, the real aggregate - with a `StubResponder` that returns a fixed body and a declared
`finish_reason`. `run()` gained a `corpus_bundle` parameter so this needs no corpus on disk; the marking rule is
what is under test, not the 66 MB of pinned Wikipedia.

## The paper form, driven both ways

Same body (`STUB_PAPER`, 59 words), same code path, only `finish_reason` changing:

| `finish_reason` | `rows[0]['truncated']` | `counted` | `excluded_truncated` | `mean_words` |
|---|---|---|---|---|
| `length` | **True** | 0 | 1 | **None** |
| `stop` | False | 1 | 0 | **59** |

So "a re-run of the paper form reports mean words with no truncated reply" is answered by construction and by
execution: a reply the engine cut at the allowance never reaches a mean, and the form says how many it dropped
(`excluded_truncated`) and how many it counted (`counted`) rather than reporting a quieter number. `grounded` and
`mean_vword_coverage` are computed over the counted papers too, because a cut paper's grounding ratio describes the
cap.

**Not claimed:** no live re-run of the paper form against a model. That needs an engine and a load, and this row is
an instrument fix - the row that measures the paper length again owns that run.

## What was actually wrong (three defects, not one)

The 2026-12-05 measurement - a paper stopping mid-sentence at 395 words ("...would place the") and a 25th fact lost -
was attributed to the reply cap, and the partial fix that landed first (`e9dd81a`) added `summarize_lengths` and a
self-test that handed `truncated` in as a literal. Reading the code found the cap untouched and three live bugs:

1. **The cap was never raised, and could not have been.** `EngineResponder` chose `max_tokens` by
   `item['suite'] == 'mmlu'`, and the facts and paper forms were tagged `mmlu` (for their prompt template), so both
   ran on the multiple-choice allowance of **512 tokens**. The `max_tokens_math=1600` the driver passes applied to no
   form the deep instrument has, because nothing in it is a math item. Fixed with a `deep` suite and
   `max_tokens_deep=2048`, selected by an explicit `max_tokens(suite)` method.
2. **The paper form read the *facts* form's flag.** `papers` rows were stamped `'truncated': truncated_facts` - a
   local of the facts branch. With `--forms paper` alone that is a `NameError`; with both forms it marks every paper
   with whatever the fact list did. Now `is_truncated(responder)` is read immediately after each paper's own answer.
3. **The paper mean averaged cut replies.** `mean_words` was `sum(words)/len(papers)` regardless of the flag, so a
   395-word cut entered the mean as if it were a paper. Now every paper aggregate comes from `summarize_lengths`, and
   the facts form records `truncated` at all (it computed the variable and then dropped it).

The self-test could not have caught (2) or (3): it tested `summarize_lengths` with hand-written dicts. The rewrite
drives the forms instead, which is the only version that fails when the marking is removed - see the mutation rows
above.

## Why the mutation control is in this table

`tools/check-docs.py` says a gate nobody has seen fail is indistinguishable from one that cannot, and the same
applies here: the previous `--cap-selftest` exited 0 while the paper mean still averaged truncated rows. Both
mutations above are applied in-process, in a throwaway interpreter, to the already-imported module - no file is
edited to prove it, and the worktree is unchanged afterwards.

## Files touched

| path | change |
|---|---|
| `knowledge_deep.py` | **new**, a launcher onto the mirror by path (`importlib`), because the row's acceptance names this command from the repository root and two copies of a marking rule is how an instrument disagrees with itself |
| `instruments/knowledge-deep-mirror/knowledge_deep.py` | the three fixes, `is_truncated`, `summarize_lengths` used for real, `run(..., corpus_bundle=)`, the rewritten `--cap-selftest` |
| `instruments/knowledge-deep-mirror/knowledge_run.py` | `max_tokens_deep` and `max_tokens(suite)` |
| `instruments/knowledge-deep-mirror/README.md` | the change row: the cap, the marking, the self-test command |
| `instruments/README.md` | a `knowledge-deep-mirror/` row, which the index did not have at all |

`rescore.parse_answer`, which only the `reason` form uses, now imports conditionally: `rescore.py` lives in the
ai_bench scratch tree and is not in this repository, so without the guard no form can be imported at all - and the
self-test needs none of it.
