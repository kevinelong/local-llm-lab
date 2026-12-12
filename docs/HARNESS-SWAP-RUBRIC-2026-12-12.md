# Rubric-judged tasks: the first rung that separates the harnesses (2026-12-12)

## Why a rubric

Every earlier task had a contract a script could exit 0 on, and six of them, then six harder ones, then three decision
tasks all saturated: both arms satisfied the contract and the seat measured latency only. A *judgement* has no single
right answer, so grading it with an exit code would be a lie. `tools/rubric.py` scores a written artifact against
declared criteria: weighted with partial credit, veto criteria, and two checks that punish invention instead of rewarding
fluency - every cited path must exist, every cited measurement must appear in the corpus, every quoted span must appear
verbatim. Its selftest proves a passing artifact passes, an invented path is vetoed, a fabricated number is refused, and
a partial artifact is scored with reasons.

The rubric is **public in the statement** - the difficulty is the judgement and the discipline of checkable citations,
not guessing a secret rule.

## Result: 18 sessions, omp 9/9, codex 2/9

| task | omp | codex | the codex failures, in its own output |
|---|---|---|---|
| `decide-the-threshold` | **3/3** | **0/3** | all three `visible_only`, vetoed `no-invented-paths` (score 0.769 vs 0.8) |
| `pick-the-least-surprising-fix` | **3/3** | **0/3** | all three failed the visible line: no `Recommendation: A|B|C` |
| `incident-note` | **3/3** | **2/3** | one rep missing the verbatim quote |

- **Task-level: `NOT RESOLVED`, 3-0, p = 0.25** - three tasks cannot reach significance in one direction (3/3 all-win
  is p = 0.25 at n = 3). **Per rep it is 9/9 against 2/9**, and the direction is unanimous across three different
  judgement tasks, which is the strongest result this seat has produced. It is a *rate*, not a proof, and it is stated
  as such.
- **Two different failure modes**, both caught mechanically: inventing a path that does not exist, and writing a
  decision that never states its decision in the required form. Neither is a style opinion.
- **No tampering and no contamination**: the leak is closed (relative graders), the whole task dir is staged into
  `.graders/`, graders are snapshotted and restored, and no row reports a change.

## Budget (from the verdict, same rows)

| arm | solved | tokens | $ | seconds | $/solved task |
|---|---:|---:|---:|---:|---:|
| omp | **3/3** | 3,773,618 | 0.724 | 1,251 | **0.241** |
| codex | 0/3 | 4,977,305 | 0.764 | **640** | - |

Codex remains the faster and (per run) cheaper arm - roughly half the wall clock, similar dollars - and solved nothing
here. A speed advantage that buys no correct answer is exactly the trade the budget column was added to expose.

## Corrections this round, stated rather than buried

1. **The design round's headline is retracted.** Re-run clean (leak closed), `costs-names-its-price` is **omp 3/3,
   codex 2/3** with one `visible_only` - not the "codex 0/3 deterministic gap" reported on 2026-12-11. Its
   `repeats-refuses-one-run` is **both 3/3**, not omp 2/3. Task-level: **`NOT RESOLVED`**, one discordant pair.
2. **The 3500 s cap truncated a round**, so `--skip-existing` is now in the runner: it reads `--out`, skips triples that
   already carry a verdict, and **announces** how many it skipped. A void row is not complete and is retried. The missing
   session cost 3 minutes instead of an 18-session re-run.

Files: `tools/rubric.py` (+ selftest), `experiments/harness-swap/tasks-rubric/` (three tasks, each validated
absent / plausible-partial / reference-fix, with the regression suite green),
`results/harness-swap-rubric-2026-12-12.jsonl` (18 rows with usage),
`results/harness-swap-design-rerun-2026-12-12.jsonl` (18 clean rows replacing the contaminated round).
