# The six-task, three-rep rung (2026-12-11)

Seat: six validated tasks, **three reps each, both arms** = 36 agent sessions. Aggregation is at the task level, all
three reps must pass for a task to count, so the paired test runs over six tasks rather than 36 pseudo-independent runs.

Tasks (all `experiments/harness-swap/tasks-hard/`, each validated seeded / plausible-partial / complete before any
agent was paid):

| task | what makes it hard | the hidden test |
|---|---|---|
| min-effect-two-tools | two tools must agree on one threshold | the *other* tool's value and selftest |
| row-rules-and-delegation | rule file + the gate that runs it | a row declaring an absolute path |
| swap-voids-a-broken-arm | the plausible fix is to weaken the selftest | a stub arm exiting 1 must void |
| task-set-cap-and-duplicates | guard + duplicate rule in one checker | the declared range is 15, not "raise it" |
| costs-file-regenerated | regenerate data from transcripts (+ ledger state) | every committed cost must equal the tool's |
| gate-count-and-note-agree | gate's checks and its written count | the note's number must equal `len(CHECKS)` |

## Result

| task | omp (median of 3) | codex (median of 3) | both 3/3 |
|---|---:|---:|---|
| costs-file-regenerated | 91.5 s | 32.7 s | yes |
| gate-count-and-note-agree | 101.2 s | 79.6 s | yes |
| min-effect-two-tools | 139.7 s | 53.2 s | yes |
| row-rules-and-delegation | 155.5 s | 60.6 s | yes |
| swap-voids-a-broken-arm | 146.1 s | 56.6 s | yes |
| task-set-cap-and-duplicates | 90.1 s | 69.3 s | yes |

- **Correctness: 6/6 each, 0 discordant pairs -> `NOT RESOLVED`.** Thirty-six sessions, thirty-six passes. The seat
  still cannot separate capability at this difficulty, and three reps of an easy-for-both task set do not change that.
- **Time: codex faster in 6/6 tasks**, per-task medians mean **120.7 s vs 58.7 s = 2.06x**, sign test **p = 0.03125**
  -> **RESOLVED** for latency. Declared as the secondary metric; it is wall clock including model and tool rounds, and
  it is the first statistically significant result this instrument has produced.

## A correction of my own earlier claim

The previous rung (n=3, **one** rep) reported "omp 3/3, codex 2/3, one `visible_only`" and I described that as the
instrument catching a half-fix. **It did not reproduce**: over three reps codex fixed the hidden rule every time, and
`visible_only` fired **0 times in 36 sessions**. That single loss was rep variance, not a capability difference, and the
three-rep design is exactly what exposes it. The earlier statement should be read as "one run in three showed
visible-only"; the rate estimate is now 0/36.

What survives from that round: the seat *can* discriminate - the plausible partial fixes fail the hidden test by
construction (validated), and the label `visible_only` exists to name it. What it has not yet done is catch either of
these two arms at this difficulty.

## What the seat still costs

| gap | consequence |
|---|---|
| task difficulty saturates | six tasks of this shape measure latency, not capability |
| no token accounting | cost per harness is unpriced; wall clock is the only resource measured |
| n = 6 | a 5/6 split cannot reach significance; only a clean sweep can |

Next, in order: harder tasks (multi-stage: a failing test that needs a design decision, a fix that must not regress a
second suite), then usage capture per arm, then a third harness so the comparison is not one pair.

Files: `results/harness-swap-hard3-a.jsonl`, `results/harness-swap-hard3-b.jsonl` (36 rows),
`experiments/harness-swap/tasks-hard/` (six tasks), `tools/harness_swap.py` (`--only`, ledger/transcript copy, `hidden`,
`visible_only`).
