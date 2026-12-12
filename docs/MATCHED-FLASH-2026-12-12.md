> **Corrected 2026-12-12 (later the same day):** this round's codex failures (0/3, 0/3) were caused by the runner
> launching the codex arm through `cmd.exe`, which mangled the quoted task prompt. With the prompt delivered on stdin,
> codex scores **8/9** on the same tasks - see `docs/MATCHED-V2-2026-12-12.md`. The latency reversal here still holds;
> the correctness claim in this file does not.

# The matched pair: both arms on DeepSeek Flash (2026-12-12)

Every earlier round compared two tiers - omp on `deepseek-v4-pro`, codex on `deepseek/deepseek-v4-flash` - and attributed
the difference to the harness. This round removes that confound.

## Setup

- **omp**: `--model deepseek/deepseek-v4-flash --thinking low`, and its rows record `model: deepseek-v4-flash`, so the
  tier is evidenced per run.
- **codex**: `-c model_reasoning_effort="low"` on its configured `deepseek/deepseek-v4-flash` through the local router.
  Its JSON stream carries no model field, so **its tier is configured rather than observed** - the one asymmetry left,
  and the reason this is "matched as far as the arms allow".
- Three rubric tasks x 3 reps x 2 arms = **18 sessions**, same graders, regression suite on every run, no tampering.

## Result

| task | omp | codex | omp median | codex median |
|---|---|---|---|---|
| decide-the-threshold | **3/3** | 0/3 | 54 s | 87 s |
| pick-the-least-surprising-fix | **3/3** | 0/3 | 41 s | 57 s |
| incident-note | 2/3 | 1/3 | **33 s** | 48 s |

- **Per rep: omp 8/9, codex 1/9. Per task: omp solved 2/3, codex 0/3.** Paired verdict `NOT RESOLVED` (a_wins 2, b_wins 0,
  n=3, p=0.5) - three tasks cannot certify a one-sided sweep, and the honest statement is the rate, not the verdict.
- **The speed advantage was the model, and it is now reversed.** At matched tier omp is faster on all three tasks
  (54/41/33 s against 87/57/48 s). Every earlier "codex is 2-3x faster" belonged to `deepseek-v4-pro` vs `flash`, not to
  the harness - the within-harness test predicted exactly this (2.73x from the model alone).
- **Tokens**: omp holds ~407-423k per run; codex ranges 230k-925k, i.e. up to 2.2x the tokens for a *worse* result.
- **Money**: omp $0.664 for 2 solved tasks ($0.33 each); codex $0.604 for zero. Cheap does not mean economical.

## The failures, which are the real finding

codex's failures at matched tier are identical to its failures at pro:
- `decide-the-threshold`: three `visible_only` runs, each vetoed `no-invented-paths` - it cites files that do not exist
  (score 0.769 against the 0.8 threshold).
- `pick-the-least-surprising-fix`: it never emitted the required `Recommendation: A|B|C` line at all (two runs failed the
  visible check; one wrote it but still missed the hidden criteria).
- `incident-note`: one pass, one run with no verbatim quote; omp lost one rep the same way, so that task is the one place
  both arms are weak.

A cheaper model did not cause these: they are about *how the run is scoped* - whether the agent checks that a path
exists, that the required line is present, and that the quote is verbatim. That is a harness behaviour, and it survives
the tier match.

## What this fixes

The model is now a recorded column (`usage.model`) and a declared factor in the arms, not an inherited default. The
earlier tables should be read as **model comparisons with a harness difference mixed in**; this table is the harness
comparison, with its one stated asymmetry (codex's tier configured, not observed).

Files: `results/matched-flash-2026-12-12.jsonl` (18 rows), `tools/harness_swap.py` (model recorded per row).
