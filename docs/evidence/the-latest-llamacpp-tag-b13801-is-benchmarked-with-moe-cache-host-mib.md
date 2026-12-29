# Task evidence: the-latest-llamacpp-tag-b13801-is-benchmarked-with-moe-cache-host-mib

Date: 2026-12-29. Branch `plan/the-latest-llamacpp-tag-b13801-is-benchmarked-with-moe-cache-host-mib`.
The measurement evidence is `docs/evidence/b13801-moe-cache-host.md`; raw numbers are
`results/b13801/moe-cache-host.json`.

## What ran

1. Claim-time latest check (20:2xZ): newest tag b13806 (tag-only, release 404); newest release
   **b13805** (published 2026-12-29T16:46:01Z, 36 assets, commit `7bbd213072979b31829186d401fdfd8bd917e655`).
2. Staged `C:/Users/kevin/ai_bench/staged-llamacpp-b13805` (llama zip sha256 `7d44b7b4...fe8df` and
   cudart `c2bf4cc2...e9cba` digest-verified); `llama-cli --version` = 1.2.0-dev (build 13805, commit
   7bbd21307). `STAGE.json` and `version.txt` written.
3. `llama-bench` rejects `--moe-cache-host-mib` in b13805 (exit 1), so 18 serial `llama-completion`
   runs: 4 arms x 3 interleaved repeats (host tier at -ub 32 and -ub 512; device-cache-only controls at
   both -ub) + 2 no-cache controls x 3 repeats; 512-token prompt, -n 129 -> pp512 and tg128; gates
   before/after every arm above 9 GiB physical / 8 GiB commit; one inference workload at a time.
4. Results summary: host tier allocated and used at **both** -ub 32 (host hits 7269, 17.83%, fallback 0)
   and -ub 512 (host hits 2964, 37.06%, fallback 0, 225 tensors/126.56 MiB served from the host cache in
   large batches). pp512 55.43 / 174.93 tok/s; tg128 41.48 / 49.85 tok/s. Host tier vs device cache only:
   tg128 +10.8% at ub 32, +4.9% at ub 512 (ranges disjoint); pp512 -6.2% / -3.3% (ub 32 ranges overlap).
   vs no cache: ub 512 tg +7.9%, ub 32 tg -8.5%. The "#33248 effective only at -ub <= 32" claim did not
   reproduce as an engagement gate for mmap'd host experts in b13805; the ub <= 32 limit is the hard
   requirement for experts not in host memory.

## Checks run (after the last code/data edit)

```
$ python tools/gate-b13801-moe-cache.py
gate: OK - b13805 host MoE cache pair recorded (ub32 pp512 55.43 / tg128 41.48; ub512 pp512 174.93 / tg128 49.85)
exit 0
$ python tools/check-docs.py --root .
check-docs: 348 markdown file(s) under ...
check-docs: 55 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
exit 0
```

## Notes

- `scripts/plan-status.ps1` does not exist in `C:/Users/kevin/local-llm-lab` (only
  `scripts/register-harvest-task.ps1` is there, and no `plan-status*` file is under `tools/` or `scripts/`),
  so the row result could not be written with it; the result is in this evidence, the turn note and the
  results JSON.
- Worktree left clean on the branch; not merged or pushed; no shared docs (`docs/RESUME.md`, README,
  `docs/PLAN.json`) were edited.
