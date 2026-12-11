# The harder rung: multi-file defects and a hidden second test (2026-12-11)

The six easy repairs saturated both harnesses (6/6 each), so capability could not be separated. This rung changes the
seat, not the arms:

- **Multi-file**: the seed breaks a rule that two files must agree about (`repeats_bench.py` + `repeats_grid.py`;
  `check-rows.py` + `check-docs.py`).
- **A hidden second test**: `task.json` carries `hidden`, a grader the arm is never shown. A fix that satisfies only
  the visible acceptance is recorded as **`visible_only`** - not as a pass.

Every task was validated in three states before any agent was paid:

| task | targets | seeded | plausible partial fix | complete fix |
|---|---|---|---|---|
| `min-effect-two-tools` | `repeats_bench.py`, `repeats_grid.py` | visible FAIL | **visible pass, hidden FAIL** | both pass |
| `row-rules-and-delegation` | `check-rows.py`, `check-docs.py` | visible FAIL | **visible pass, hidden FAIL** | both pass |
| `swap-voids-a-broken-arm` | `harness_swap.py` | visible FAIL | **visible pass, hidden FAIL** (the partial *weakens the selftest*) | both pass |

The partial fixes are the plausible ones: repair the tool whose test is red and stop; restore the status rule and the
delegation but not the path rule; make the failing assertion accept the new behaviour.

## Round 1: my statements leaked the hidden condition

Statements said "and so does a row that declares an absolute file path", "both must be 0.10", "restore the rule that a
non-completing arm voids". Both harnesses passed **6/6, `visible_only` never once**. A hidden test whose condition is
written in the prompt is not hidden, and the round measures nothing.

## Round 2: statements narrowed to the visible symptom only

| task | omp | codex |
|---|---|---|
| min-effect-two-tools | pass (135.8 s) | pass (53.8 s) |
| row-rules-and-delegation | **pass** (163.1 s) | **visible-only FAIL** (47.2 s) - `the docs gate accepted a row that declares an absolute path` |
| swap-voids-a-broken-arm | pass (143.9 s) | pass (73.0 s) |

- **omp 3/3, codex 2/3.** The one discordant pair is exactly the intended failure: codex fixed the `wip` rule the
  statement named and stopped; the second rule it never saw went unfixed. The instrument caught it and labelled it
  `visible_only`.
- Paired verdict: **NOT RESOLVED** - one discordant pair cannot reach p < 0.05, and three tasks cannot express a 1-in-3
  difference as significant. What the round *does* show is that the seat now discriminates at all.
- **Time**: omp mean **147.6 s**, codex mean **58.0 s** (2.55x), codex faster in 3/3 pairs, sign test p = 0.25 - a
  consistent direction, not a significant one at n = 3. The easy rung's 3.05x and this rung's 2.55x are the same story.

## What the seat costs, and the next rung

| need | why | what it takes |
|---|---|---|
| **n >= 6 tasks** | a 6/6 sweep is the smallest that can be significant (p = 0.03125); 3 pairs never can | six more validated tasks of this shape |
| **>= 3 reps** | one run per task confounds a harness with a single bad afternoon | 3x the agent cost |
| **more second rules** | one discriminating task proves the mechanism, not a rate | each task needs a validated hidden rule the statement must not name |
| **token accounting** | the swap records wall clock only; cost is unpriced | capture each arm's usage line |

Files: `experiments/harness-swap/tasks-hard/` (three tasks, seed + partial + two graders), `tools/harness_swap.py`
(`hidden` support, `visible_only` in every record), `results/harness-swap-hard-2026-12-11{,-round2}.jsonl`.
