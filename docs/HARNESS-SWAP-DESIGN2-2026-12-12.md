# Second design batch, the budget in the verdict, and a path leak (2026-12-12)

## What was added

Three tasks built to discriminate, each validated feature-absent / plausible-partial / reference-fix with a regression
suite (check-docs, repeats selftest, gradient probe):

| task | the hard part | why a narrow fix dies |
|---|---|---|
| `effect-threshold-holds-for-every-size` | the rule, not an example | hidden sweep: 0.5/2/5/9% must be refused, 10.5/15/25% resolved, plus noisy 6% and 20% |
| `rename-without-an-alias` | a rename with a second consumer | a compatibility alias passes the visible test; hidden requires the old name to be gone from both files |
| `one-count-three-places` | breadth | the gate's list, the prose count and the report line must all agree |

The verdict now carries a **budget** computed from the run's own rows - `runs`, `tokens`, `cost_usd`, `seconds`,
`tokens_per_task`, `usd_per_task`, and `usd_per_solved` (**cost per task the arm actually solved**, not per pair it won).

## Result: it saturated

**18 sessions, 18 passes.** Every task 3/3 on both arms, zero `visible_only`, zero regressions broken.

| arm | solved | tokens (median/run) | $ total | $/task | seconds |
|---|---:|---:|---:|---:|---:|
| omp | **3/3** | 406,542 | 0.733 | **0.244** | 1,279 |
| codex | **3/3** | 737,377 | 1.147 | 0.382 | **622** |

- **Correctness: `NOT RESOLVED`, 0 discordant pairs.** The goal for this round - two more discriminating tasks and one
  where omp fails deterministically - was **not achieved**. The property sweep, the alias ban and the three-place count
  were hard to *pass* for a careless fix (the partial fixes fail them by construction), but both arms are careful enough
  that none of them failed a single rep.
- **Latency: codex 2.06x faster** (mean 142.1 s vs 69.1 s), consistent with every earlier round.
- **Cost: codex spends 1.81x the tokens and 1.56x the money per solved task** - the trade the budget column exists to
  state. Sampling ~406k tokens/run for omp against ~737k for codex is now measured, not inferred.
- **0 of 18 broke a regression**, so the suite is not yet doing discriminating work either: it catches damage that did
  not happen.

## A path leak, and what it costs the previous round

An agent's edit was found **in the real repository**: `instruments/repeats.py` carried the "--n is one run and one run
is not a sample" guard, in omp's own words, from the 2026-12-11 design round. Cause: the prompt printed the acceptance
command as an **absolute path under `C:\Users\kevin\local-llm-lab`**, so an unsandboxed arm could walk to the real
checkout and edit it. (codex was protected only by its own `workspace-write` sandbox.)

- **Fixed**: graders are copied into the work tree and referenced relatively (`.graders/grade_visible.py`); no absolute
  path under the repository reaches an arm any more. Verified green selftest and this run's clean tree.
- **Consequence for the 2026-12-11 design round: contaminated.** Copies are made from the repository, so once an arm had
  edited the real `repeats.py`, later copies of that same round started with the guard already in place - which inflates
  exactly the `repeats-refuses-one-run` task. That round's per-task numbers (`omp 2/3`, `codex 3/3`) must not be quoted
  until it is re-run. The repository is restored and the current tree is clean.

## What the seat now knows about itself

| axis | discrimination so far |
|---|---|
| one-marker repairs (6 tasks) | none - both 6/6 |
| multi-file + hidden second test (6 tasks) | none in 3 reps; one `visible_only` at n=1 that did not reproduce |
| decision tasks, price/date (3 tasks) | **yes, 0/3 vs 3/3** - but that round is the contaminated one and needs a re-run |
| property / alias / breadth (3 tasks, this round) | none - both 3/3 |
| latency | consistent: codex ~1.5-2x faster |
| cost | consistent: codex 1.5-2.5x dearer per solved task |

The axis that has not been tried is **ambiguity**: every task here has a checkable contract, so a careful harness can
always satisfy it. A rubric-judged task, or a task whose right answer is a judgement ("which of these three fixes is
least surprising?"), is the next honest place to look - and it needs a grader that is not a script returning 0.

Files: `experiments/harness-swap/tasks-design2/` (three tasks with seed, partial, reference fix, two graders),
`results/harness-swap-design2-2026-12-12.jsonl` (18 rows with usage), `tools/harness_swap.py` (budget, relative graders).
