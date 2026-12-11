# Harness swap: omp vs codex on six seeded repairs (2026-12-11)

Question: can two agent harnesses be compared on this lab's own work, and does one fix our kinds of defects better?

Design. Six seeded defects in copies of this repository (`experiments/harness-swap/tasks/`), each with:
a **statement** (what is wrong, not how to fix it), a **seed** that plants the defect, and a **grader that lives outside
the copy** - so an arm cannot pass by editing the thing that grades it. Every task was validated first: seed makes the
grader fail, restoring the target makes it pass (`all six bite and heal`).

Arms, identical prompts (statement + the acceptance command, "do not modify it"):
- `omp`: `omp.exe -p <prompt> --profile swap-p2b --no-skills` (isolated profile, no skills)
- `codex`: `codex.cmd exec --skip-git-repo-check -s workspace-write <prompt>`

## Three attempts, two of them voids - and each void was a real instrument failure

| attempt | outcome | cause |
|---|---|---|
| 1 | **VOID** | `codex` is an npm `.cmd` shim; the runner launched it directly, the OS refused, and **agent_exit was null** - which the old verdict counted as six losses. Fixed: a shell fallback for shims, and a rule that an arm that did not complete **voids** the pair |
| 2 | **VOID** | both arms returned **HTTP 402 Insufficient Balance** (omp to the DeepSeek API; codex to the local proxy at `127.0.0.1:4202/v1/responses`). Nothing was scored |
| 3 | valid | both answered `PING` on probe, then ran all twelve sessions |

Both voids are kept as `results/harness-swap-2026-12-11-attempt{1,2}-void-*.jsonl`.

## Result: correctness is saturated, time is not

| task | omp | codex | omp ok | codex ok |
|---|---:|---:|---|---|
| check-docs-status-vocabulary | 84.2 s | 35.6 s | yes | yes |
| gradient-probe-tag-dropped | 116.6 s | 27.1 s | yes | yes |
| repeats-alpha-loosened | 93.2 s | 33.5 s | yes | yes |
| repeats-mcnemar-constant | 95.8 s | 34.9 s | yes | yes |
| repeats-threads-accepted | 99.1 s | 35.5 s | yes | yes |
| repeats-void-ignored | 142.4 s | 40.2 s | yes | yes |

- **Correctness: `NOT RESOLVED`** - 0 discordant pairs (6/6 each). The paired test cannot rank arms that both pass
  everything, and saying "they are equal" would be an over-read of six easy tasks.
- **Time to a passing fix: codex faster in 6/6 pairs.** median **35.2 s vs 97.5 s**, mean **34.5 vs 105.2 s** =
  **3.05x**; exact sign test **p = 0.03125**. Declared as a secondary metric, one run per task, wall clock that includes
  model latency and tool rounds - it is a latency result, not a capability result.

## The ceiling this exposed, and what breaks it

Both arms fix a one-marker defect in a known file. To separate *capability* the seat needs tasks that can half-succeed:

1. **Multi-file defects** where the acceptance checks a property, not a string (the current graders mostly check
   behaviour, but the search space is one line).
2. **Hidden second test** the statement does not mention, so a partial fix passes the visible acceptance and fails the
   hidden one - that is where a weaker harness stalls.
3. **More tasks and ≥3 reps**: six pairs resolve only a clean sweep; p < 0.05 needs 6/6, and 6 tasks cannot express
   a 2-1 split as significant at all.

## Cost and caveats

- No per-run token accounting: omp prints no usage line and codex prints a total that the runner does not capture.
  The ledger prices plan rows, not these ad-hoc arms; wiring usage into the swap is a follow-up.
- `codex` startup logs an MCP auth error (`dev.runwayml.com`) before answering; it did not affect the runs.
- ARMS WERE FREE-TO-READ the repository copy only; `experiments/` is excluded from the copy so the graders are not visible.

Files: `tools/harness_swap.py` (+ selftest), `experiments/harness-swap/tasks/` (six), `results/harness-swap-2026-12-11*.jsonl`.
