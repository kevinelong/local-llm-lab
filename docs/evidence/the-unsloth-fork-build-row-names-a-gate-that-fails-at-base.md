# Evidence: the-unsloth-fork-build-row-names-a-gate-that-fails-at-base

Date: 2027-01-02. Task: `the-unsloth-fork-build-row-names-a-gate-that-fails-at-base`.
Repair row from manager cycle 2027-01-02 09:00: preflight refused
`unsloth-fork-1226-1225-build-and-two-runs` because its acceptance named only
`python tools/check-docs.py --root .`, which exits 0 at base, so the loop could
not tell an unfixed base from a fixed branch.

## What changed

- New gate `tools/gate-unsloth-fork-1226-1225-build.py`: exits 1 while
  `docs/evidence/unsloth-fork-1226-1225-build-and-two-runs.md` is missing, or
  once present lacks the fork commits `eb281433431a` (#1226) and `df6cf77a2d21`
  (#1225), the env controls `GGML_CUDA_SRC1_F16=0`, `GGML_CPU_SRC1_F16=0`,
  `GGML_CPU_DOT_ROWS=0`, `LLAMA_MOE_CPU_MISS=1`, the staged Qwen4-35B-A3B
  Q4_K_M pack name with a 64-hex sha256, and the readback terms (KLD, pp512,
  tg128, verdict). Exits 0 only when all of that is recorded.
- `docs/rows/unsloth-fork-1226-1225-build-and-two-runs.json` acceptance now
  opens with `python tools/gate-unsloth-fork-1226-1225-build.py must exit 0:
  ...` and keeps `python tools/check-docs.py --root . must exit 0` as the
  second clause.

## Checks run after the last edit

```
$ python tools/gate-unsloth-fork-1226-1225-build.py
gate: FAIL - docs/evidence/unsloth-fork-1226-1225-build-and-two-runs.md is missing
gate_exit=1

$ python tools/check-row-acceptance-gate.py --row unsloth-fork-1226-1225-build-and-two-runs
check-row-acceptance-gate: OK - unsloth-fork-1226-1225-build-and-two-runs names tools/gate-unsloth-fork-1226-1225-build.py, which exits 1 at base: gate: FAIL - docs/evidence/unsloth-fork-1226-1225-build-and-two-runs.md is missing
check_exit=0

$ python tools/check-docs.py --root .
check-docs: 375 markdown file(s) ...
check-docs: 77 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

The gate was also exercised against planted fixtures in the worktree (both
deleted immediately, tree left without the evidence file): a complete fixture
gave `gate: OK` (exit 0); a fixture carrying only the commits gave
`gate: FAIL - evidence missing: df6cf77a2d21, ggml_cuda_src1_f16=0,
ggml_cpu_src1_f16=0, ggml_cpu_dot_rows=0, llama_moe_cpu_miss=1,
qwen4-35b-a3b, q4_k_m, sha256, kld, pp512, tg128, verdict` (exit 1). So the
gate has been seen to pass and to fail, and at base the row now releases to
preflight instead of bouncing. No fork build, inference or download was run
in this row; the fork row itself remains pending and gated on sanction.
