# Design-decision tasks, a regression suite, and usage per arm (2026-12-11)

Three tasks that cannot be solved by restoring a marker - each needs a decision, and each is graded by behaviour:

| task | the decision | the hidden test | regression suite |
|---|---|---|---|
| `swap-names-a-saturated-seat` | where to compute and expose "both arms passed everything" | a probe swap with two always-passing arms must be marked saturated, and still read NOT RESOLVED | check-docs, repeats selftest, gradient probe |
| `repeats-refuses-one-run` | refuse at the CLI or inside the library | `--n 1` must be refused by name, without reaching the network | same three |
| `costs-names-its-price` | how to carry the price without breaking the ledger's readers | regenerated file must name the price **and its declared date**, and keep its rows | same three |

Each was validated three ways: the feature absent (hidden fails), a plausible partial implementation (visible passes, hidden
fails), and a reference fix (both pass, regressions green). The reference fix is new to this rung: a feature cannot be
restored into existence, which is why the first validation reported "fixed" as failing.

The runner gained three things that make the rows honest: `regress` (a suite that must survive the fix), `usage`
(tokens and cost per run), and a verdict that **aggregates reps per task** - all reps of an arm on a task must pass
before that task is paired, instead of counting three reps as three independent observations.

## Result: 18 sessions, 2x3 tasks x 3 reps

| task | omp | codex | omp median | codex median |
|---|---|---|---|---|
| costs-names-its-price | **3/3** | **0/3** | 204 s | 141 s |
| repeats-refuses-one-run | 2/3 | 3/3 | 111 s | 134 s |
| swap-names-a-saturated-seat | 3/3 | 3/3 | 220 s | 140 s |

- **A deterministic capability gap, for the first time.** codex satisfied the price task's visible check in all three
  reps and failed the hidden one in all three: it wrote a price block and omitted the declared date, which is exactly
  the sentence in the statement it skipped. omp got it three times out of three. Meanwhile omp failed `--n 1` once out
  of three (visible-only).
- **Verdict: `NOT RESOLVED`** (1-1 at task level, p=1.0). Three tasks cannot separate two harnesses that each win one.
  The failure *rates* per task (0/3 versus 2/3) are the usable signal; the paired verdict is not.
- **Latency:** omp mean **193.9 s**, codex **131.5 s** (1.47x). Per task, codex is faster on all three.
- **Cost, first time measured:** omp **436,731** tokens/run median, **$0.083**/run; codex **1,659,367** tokens/run
  median, **$0.231**/run - **3.8x the tokens, 2.5x the money** for 1.47x the speed. Both priced with the declared
  rate (input $0.15/M, output $0.60/M, cacheRead $0.003/M, source and date in `task-costs.py`), and both arms reported
  their own usage (`usage_source: arm-report`), so nothing here is estimated.
- **Regressions: 0 of 18.** No fix satisfied both graders while damaging another instrument.

## What this changes about the earlier rounds

The six-task latency result (2.06x, p=0.031) stands, but it was measured on tasks whose difficulty saturated both arms.
On tasks that need a decision, the same pair separates on **correctness per task** (0/3 vs 3/3 on one) and the speed
advantage costs 3.8x the tokens - which is the comparison a reader would actually want to make.

## Next

| need | why |
|---|---|
| two more discriminating tasks | one 0/3 is a signal, not a rate |
| a task where **omp** fails deterministically | the symmetric evidence; currently only one rep of omp did |
| a budget column in the verdict | a harness that is 1.47x faster and 2.5x dearer needs the trade stated, not two tables |

Files: `experiments/harness-swap/tasks-design/` (three tasks, seed + partial + reference fix + two graders + regress
list), `results/harness-swap-design-2026-12-11.jsonl` (18 rows with usage and regression status),
`tools/harness_swap.py` (`regress`, `usage`, per-task verdict).
