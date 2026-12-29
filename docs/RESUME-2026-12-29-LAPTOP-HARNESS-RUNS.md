# Resume notes: laptop harness runs (#1 harness_swap, #2 harness-compare) — 2026-12-29

Written 2026-12-29 at pause ("pause work as soon as it's safe") before a possible reboot.
Nothing was running at pause: `rm-1` (swap pilot) cancelled, `llama-qwen4` server stopped, port 8000 closed,
GPU 0 MiB, no `llama-server` / `harness_swap` / `opencode` / arm-wrapper processes. An unrelated interactive
`omp.exe` tree (PID 15808, under its own PowerShell tab) was deliberately left alone.

## Machine facts (laptop)

- RTX 4060 Laptop 8 GB, 15.65 GiB visible RAM, i9-13950HX, Windows 10.0.26340. Free physical at idle ~6.9 GiB.
- Engine: `C:\Users\kevin\tools\llama-b13762\bin\llama-server.exe` (llama.cpp b13762).
- Model: `C:\Users\kevin\models\qwen4-35b-a3b-ud-iq2-xxs\UD-IQ2_XXS\Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf`
  (two shards; pass the `00001-of-00002` file).
- Server flags (hybrid, 13 of 41 MoE layers on GPU, ~34 tok/s): `-ngl 99 -ncmoe 28 -fa on -ctk q8_0 -ctv q8_0 -c 32768 -t 16 -b 2048 -ub 512 --jinja`.
- Start/stop: `C:\Users\kevin\local-llm\start-server-qwen4-35b-a3b.cmd` / `stop-llama-server.cmd` (port 8000).
- Repos live under `C:\Users\kevin\source\`; junction `C:\Users\kevin\local-llm-lab` -> `source\local-llm-lab` exists
  (the swap tasks' acceptance paths are absolute). Desktop repos are at `C:\Users\kevin\<name>`.
- Arm wrappers: `C:\Users\kevin\local-llm\omp_qwen4_arm.py` and `opencode_qwen4_arm.py` (both talk to port 8000,
  use `--untrusted-project` / hide `AGENTS.md` for the 844 KB local-llm-lab prompt).
- The desktop (plan loop) pushes to both repos frequently: `git fetch` and rebase before every push.
- User instruction during this run: **post results to the repo as you go** (commit rows/artifacts to `main` as they land).
  In this omp session, commit with the eval `commit` namespace (`d = await commit.draft(repo=...)`; JSONL written by
  scripts is "unrecorded" -> `await d.take(path)`; then `d.commit(...)`; then `git rebase origin/main` + `git push`).

## #1 harness_swap pilot — 6 of 12 cells done, published

Artifact: `local-llm-lab/results/harness-swap-laptop-2026-12-29.jsonl` (committed and pushed; HEAD `e939fc6`,
6 rows). Commits: `460902f`, `e9aa700`, `7de810d`, `e939fc6`.

| task | omp | opencode |
|---|---|---|
| check-docs-status-vocabulary | ok · 555.2 s · 25,460 tok | ok · 75.9 s |
| gradient-probe-tag-dropped | ok · 494.7 s · 22,590 tok | ok · 174.7 s |
| repeats-alpha-loosened | **VOID** (TIMEOUT after 900 s) | ok · 236.3 s |

Remaining cells (7): `(repeats-alpha-loosened, omp)` retry, and both arms of `repeats-mcnemar-constant`,
`repeats-threads-accepted`, `repeats-void-ignored`.

Notes on the rules (`tools/harness_swap.py`):
- `sign_test` is exact two-sided over discordant pairs only: `p = 2*sum_{i<=min(b,c)} C(b+c,i)/2^(b+c)`.
  With 6 tasks a RESOLVED verdict needs a 6-0 sweep (`p = 0.03125`); 5-0 is 0.0625 (NOT RESOLVED).
- A TIMEOUT row has `ok: null` and `error: "harness did not complete (None): TIMEOUT after 900s"`; `completed()`
  excludes it (it is retried under `--skip-existing`), and `verdict()` returns **VOID** if any row in the list it is
  given carries an error starting with "harness". So the final verdict must be computed over **latest row per
  `(task, arm, rep)`** from the JSONL (see snippet below), not over the file as-is and not over a resumed
  invocation's `res` (which holds only the new rows).
- omp passed `repeats-alpha-loosened` in 525 s in pilot4 (2026-12-29 01:34) but timed out here at 900 s.
  Resume with `--agent-timeout 1800` (the 4 complete cells finished in <=555 s, so the larger cap only affects the
  unfinished cells; say so when reporting).

Resume command:

```cmd
C:\Users\kevin\local-llm\start-server-qwen4-35b-a3b.cmd
cd C:\Users\kevin\local-llm-lab
python tools\harness_swap.py --tasks C:/Users/kevin/local-llm-lab/experiments/harness-swap/tasks ^
  --repo C:/Users/kevin/local-llm-lab ^
  --arm "omp=python C:/Users/kevin/local-llm/omp_qwen4_arm.py {prompt}" ^
  --arm "opencode=python C:/Users/kevin/local-llm/opencode_qwen4_arm.py {prompt}" ^
  --reps 1 --agent-timeout 1800 --grade-timeout 120 --skip-existing ^
  --out C:/Users/kevin/local-llm-lab/results/harness-swap-laptop-2026-12-29.jsonl
```

(The tool writes one row after each `(task, arm)` finishes; commit+push new rows as they land; rebase first.)
Then stop the server (`C:\Users\kevin\local-llm\stop-llama-server.cmd`) and compute the verdict over the latest row
per cell:

```cmd
cd C:\Users\kevin\local-llm-lab
python -c "import json,importlib.util as u; s=u.spec_from_file_location('hs','tools/harness_swap.py'); m=u.module_from_spec(s); s.loader.exec_module(m); rows=[json.loads(l) for l in open(r'results/harness-swap-laptop-2026-12-29.jsonl',encoding='utf-8') if l.strip()]; latest={}; [latest.__setitem__((r['task'],r['arm'],r['rep']), r) for r in rows]; print(json.dumps(m.verdict(list(latest.values()), [('omp',''),('opencode','')]), indent=1))"
```

If a cell's latest row is still a TIMEOUT at 1800 s the pair is VOID by the tool's own rule; either raise the cap
again or record the result as VOID with the reason. Publish the final verdict in a commit message and/or a short
dated note (the desktop convention is a `results:` commit plus the verdict in its body).

## #2 harness-compare laptop profile — patch committed on a branch, NOT yet run

Repo `harness-lab` (desktop path `C:\Users\kevin\harness-lab`), laptop checkout `C:\Users\kevin\source\harness-lab`.
Branch `laptop-harness-compare-profile` @ `37ddd90` (pushed; `master` untouched; local checkout is on that branch,
clean; local `master` is behind origin). Master's last laptop commit before the branch was `a7cbd4b`.

Patch (`tools/harness-compare.py`, `tools/check-task-set.py`):
- `--llama <path>` overrides the server binary (default list is still the desktop `D:/build/llamacpp-b12611/...`).
- `--llama-args "<flags>"` (or a JSON list) appends server args; `Server` line added to the report; recorded in
  results meta as `llama`, `llama_args`.
- `--min-free-gib`, `--min-commit-gib` override the 9/8 GiB gates for this host; recorded in meta as `min_free_gib`,
  `min_commit_gib` and rendered as `Load gates for this host`.
- `check-task-set.py --seed-selftest --only <comma ids>`; `harness-compare`'s `task_set_is_seeded(root, wanted)`
  proves only the `--tasks` subset (so `--preflight` and `--run` validate what the run will drive).
- `--preflight` now also fails on `no llama-server at ...` and prints the gates it used.
- Verified so far: `python -m py_compile` on both files; unit checks of `parse_llama_args`, `resolve_llama`,
  `preflight_problems`; `check-task-set.py --seed-selftest --only nope` refuses unknown ids.

Why the subset (the "laptop task-validation" point): the 3 `docs-gate-*` tasks' acceptance is
`python tools/check-docs.py --root .`, whose `check-goals-doc` requires every backticked absolute path in
`docs/GOALS-AND-LOOP-STRATEGY-2026-12-17.md` to exist (~25 desktop-only project trees, plus `C:\Users\kevin\harness-lab`
itself). On the laptop every clean copy is red, so those 3 tasks cannot be scored here. The other 9 tasks are
machine-independent (`check-claims.py --root .` and `check-task-set.py --root .`), and `python tools/check-task-set.py
--root .` is green on the laptop today (12 tasks, 81 rows).

Not yet done for #2:
1. `python tools/harness-compare.py --selftest` on the laptop. Expected to FAIL (pre-existing, not from the patch) on
   the 3 docs-gate tasks for the `check-goals-doc` reason above; confirm the failure is only that and that no patched
   code path fails the other assertions (stub matrix, preflight, report).
2. Measure the load gates with the server stopped (free physical ~6.9 GiB; commit headroom not measured yet), pick
   `--min-free-gib` / `--min-commit-gib` ~1 GiB below the measured values, and run `--preflight`:
   ```cmd
   cd C:\Users\kevin\source\harness-lab
   python tools\harness-compare.py --preflight ^
     --model C:/Users/kevin/models/qwen4-35b-a3b-ud-iq2-xxs/UD-IQ2_XXS/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf ^
     --llama C:/Users/kevin/tools/llama-b13762/bin/llama-server.exe ^
     --llama-args "-ngl 99 -ncmoe 28 -fa on -ctk q8_0 -ctv q8_0 -b 2048 -ub 512" ^
     --harnesses plain,omp,opencode --ctx 32768 --timeout 900 ^
     --min-free-gib <X> --min-commit-gib <Y> ^
     --tasks claims-gate-evidence-without-date,claims-gate-missing-evidence,claims-gate-undated-claim,rows-gate-absolute-path,rows-gate-bad-status,rows-gate-id-mismatch,rows-gate-missing-files,tasks-gate-id-mismatch,tasks-gate-missing-seed
   ```
3. `--run` with the same flags plus `--port 8099` (default; the 8000 server must be stopped - `machine_load()` counts
   any `llama-server.exe` as resident inference and preflight refuses) and
   `--out docs/HARNESS-COMPARE-2026-12-29-laptop.md`. `--run` starts its own llama-server, writes results to
   `docs/HARNESS-COMPARE-2026-12-29-laptop.results.jsonl`, and is resumable: rerun the same command with
   `--results docs/HARNESS-COMPARE-2026-12-29-laptop.results.jsonl` (completed `(harness, task, seed)` cells are
   skipped, refused-only cells retried). Expect it to run longer than one 1-hour tool job on this host; run in
   chunks and commit rows/report as they land.
   - 3 arms x 9 tasks; up to 2 sessions x 900 s each. Desktop's 2026-12-07 run (Qwen3-Coder-30B, 12 tasks) took
     plain 3.4 min, omp 24.6 min, opencode 37 min total; the 2-bit laptop model is much slower (omp needed
     495-555 s per swap task; opencode 76-236 s).
   - The `omp` arm in harness-compare writes its own models.yml with `--thinking off` (unlike the swap pilot's
     wrapper, which uses `--thinking low`); the opencode arm config has no output limit.
4. Report the outcome (report written by the tool; `docs/HARNESS-COMPARE-2026-12-29-laptop.md`), commit and push the
   branch (and note whether the branch is merged to master or left for review). The desktop's gate/nightly does not
   run on this checkout.

## Session recovery hint

Yesterday's transcript was found after the reboot via the `session://` listing
(`01a2c074-0427-7720-9f81-7a5e56122426` = "🤖 OMP: Locate omp and install LLM agent"), and this run's transcript is
"🔁 REBOOT: Find where we left off".
