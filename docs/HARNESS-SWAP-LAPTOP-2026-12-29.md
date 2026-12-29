# Harness swap on the 8 GB laptop: omp vs opencode on the six seeded repairs (2026-12-29)

Question: on the laptop's local model, does either harness fix the lab's six seeded repairs better than the other?

Machine: RTX 4060 Laptop 8 GB, 15.65 GiB RAM, i9-13950HX, Windows 10.0.26340.
Model: `Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf` (2 shards, unsloth UD-IQ2_XXS), served by
llama.cpp **b13762** (`C:\Users\kevin\tools\llama-b13762\bin\llama-server.exe`) with the hybrid placement
`-ngl 99 -ncmoe 28 -fa on -ctk q8_0 -ctv q8_0 -c 32768 -t 16 -b 2048 -ub 512 --jinja`
(~34 tok/s generation when the host is not paging; 5.9 GiB VRAM).

Arms (same wrapper scripts as the rest of the laptop work, same prompt text, each in its own copy):
- `omp` 19.8.16 - `omp_qwen4_arm.py`: `omp.exe --cwd <copy> --untrusted-project --config omp-swap.yml
  --model local/qwen4-35b-a3b --thinking low --no-skills --no-extensions --no-session --mode=json -p <prompt>`
- `opencode` 1.15.4 - `opencode_qwen4_arm.py`: `opencode run --dir <copy> --dangerously-skip-permissions
  -m local/qwen4-35b-a3b <prompt>` (project AGENTS.md hidden for the session)

Method: `tools/harness_swap.py --tasks experiments/harness-swap/tasks --reps 1 --agent-timeout 1800
--grade-timeout 120` (acceptance + hidden grader run by the tool outside the copy), 1 rep per task.
The first pass ran with `--agent-timeout 900`; omp timed out at 900 s on `repeats-alpha-loosened`
(recorded as a void row, retried). The four cells that completed under 900 s finished in <=555 s, so the
1800 s cap only changed the unfinished cells.

## Result

| task | omp | opencode |
|---|---|---|
| check-docs-status-vocabulary | ok · 555.2 s · 25,460 tok | ok · 75.9 s |
| gradient-probe-tag-dropped | ok · 494.7 s · 22,590 tok | ok · 174.7 s |
| repeats-alpha-loosened | ok · 1261.3 s · 50,176 tok | ok · 236.3 s |
| repeats-mcnemar-constant | ok · 652.3 s · 6,550 tok | ok · 1157.0 s |
| repeats-threads-accepted | ok · 550.0 s · 27,604 tok | ok · 469.7 s |
| repeats-void-ignored | ok · 449.4 s · 30,616 tok | ok · 1238.7 s |

- **Correctness: `NOT RESOLVED`** - 6/6 tasks solved by both arms (0 discordant pairs, exact sign p = 1.0).
  Same ceiling as the desktop 2026-12-11 six-task run: these one-marker repairs cannot separate two capable
  harnesses. The paired test needs a sweep; none occurred.
- **Time (secondary, n=6, one run per task, includes model latency):** opencode faster on 4/6
  (`check-docs-status-vocabulary`, `gradient-probe-tag-dropped`, `repeats-alpha-loosened`,
  `repeats-threads-accepted`), omp faster on 2/6 (`repeats-mcnemar-constant`, `repeats-void-ignored`);
  mean **omp 660.5 s vs opencode 558.7 s** (sign p = 0.219, not significant).
- **Tokens / price:** omp reported 162,996 tokens over the 6 tasks (25,460-50,176 per task); at the tool's
  declared DeepSeek tariff ($0.15/$0.60 per 1M) that is $0.0344 for the run, a placeholder price - the model
  was served locally at no cost. opencode reports no usage (`usage_source: none`), so its tokens are 0/unknown.
- **0 grader tampering, 0 regressions** on either arm.

## Host caveats found while running

- **llama-server memory grows and the host thrashes.** At load the server held ~8 GiB private commit;
  as sessions ran it grew to ~14.2 GiB on a 15.65 GiB machine, leaving no room and dropping generation from
  34 tok/s to 6-11 tok/s (prompt eval 578 -> 24 tok/s) with ~150 MB/s of page-in from the NVMe. A server
  restart restores the fast state. One cell (`repeats-threads-accepted` omp, chunk 3) was cancelled mid-run
  for this reason and re-run after restart.
- **A timed-out arm leaves a grandchild.** `harness_swap.run_cmd` uses `subprocess.run(timeout=...)`, which
  kills the python wrapper but not the `omp.exe` it spawned (inheriting stdout); the call blocks until the
  orphan finishes. That is why the 900 s timeout row records 959.2 s. The row is `ok: null` (void) and is
  retried by `--skip-existing`.
- The repo copy drift of 2026-12-29 (desktop pushed 32 commits during the run) touched no swap task,
  instrument or acceptance (checked with `git diff`), so rows stay comparable.

File: `results/harness-swap-laptop-2026-12-29.jsonl` (13 rows: 12 complete, plus the superseded void row of
`repeats-alpha-loosened` omp at 900 s).
