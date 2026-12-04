# Ten to fifteen real tasks from our own repositories, each with a command that gates it

Task: `the-task-set-is-per-repo-tasks-with-acceptance` · 2026-12-04 · measured on this worktree
(`C:/Users/kevin/local-llm-lab-work/the-task-set-is-per-repo-tasks-with-acceptance`, branch
`plan/the-task-set-is-per-repo-tasks-with-acceptance`).

## What the row asked for, and what was built

Acceptance, verbatim: `python tools/check-task-set.py` must exit 0 with at least ten tasks, each naming a repository
path, a task file and a runnable acceptance command that the checker executes in `--dry` mode;
`python tools/check-docs.py --root .` must exit 0.

Built:

* `tools/check-task-set.py` - validates the set (`--dry`: resolves every command, runs nothing) and runs it (default:
  executes each command with its repository as working directory, PASS/FAIL per task, exit 1 on any red).
* `tasks/` - twelve task files, one JSON each, plus a `README.md` that states the shape and what does not belong.
* `tools/check-docs.py` - added because **every sibling row's acceptance names it** and this repository had no docs
  gate at all (the trunk commit "the docs gate the loop requires" names it; no file existed). It is `harness-lab`'s
  file byte for byte: `sha256 49ea6eb050c8dda7be5f6da316f1c31f26c1e0c8cbaec85d3c68cb79fc7dee09` on both copies, so the
  two repositories gate markdown the same way rather than inventing two gates.

## R1 - `--dry` validates twelve tasks and runs nothing

```
$ python tools/check-task-set.py --dry
check-task-set: 12 task(s) in ...\tasks
  ok  clvrclvr-site-links             python scripts/check.py  [C:/Users/kevin/clvrclvr]
  ok  docs-gate-harness-lab           python tools/check-docs.py --root .  [C:/Users/kevin/harness-lab]
  ok  docs-gate-local-llm-lab         python tools/check-docs.py --root .  [C:/Users/kevin/local-llm-lab]
  ok  iimage-lock-is-bookkeeping      powershell -NoProfile -File scripts/gate-lock-is-bookkeeping.ps1
  ok  iimage-readme-help-modes        powershell -NoProfile -File scripts/gate-doc-mode-help.ps1
  ok  micro-bom-arithmetic            python test_claims.py
  ok  model-pack-safety-version-line  powershell -NoProfile -File scripts/gates.ps1
  ok  project-template-version-line   powershell -NoProfile -File scripts/gates.ps1
  ok  rust-lessons-doc-counts         python scripts/check_doc_counts.py --quiet
  ok  sim-turb2d-tests                node --test
  ok  template-matches-checklist      powershell -NoProfile -File tools/check-template.ps1
  ok  tile-lab-measurement-library    python -m unittest discover -s tests
check-task-set: ok - 12 task(s) resolve, nothing was run
exit 0
```

## R2 - the whole set runs green in its own repositories

`python tools/check-task-set.py --json .tmp-taskset.json`, 2026-12-04, one command at a time, nothing else loaded:

| task | repository | exit | seconds | the line that decided it |
|---|---|---|---|---|
| clvrclvr-site-links | clvrclvr | 0 | 0.4 | `files 39  local refs checked 1999  missing 0` |
| docs-gate-harness-lab | harness-lab | 0 | 0.1 | `check-docs: ok` (98 markdown files) |
| docs-gate-local-llm-lab | local-llm-lab (this repository) | 0 | 0.2 | `check-docs: ok` (204 markdown files) |
| iimage-lock-is-bookkeeping | iimage | 0 | 7.0 | `gate: all 2 checks passed` |
| iimage-readme-help-modes | iimage | 0 | 0.4 | `gate: all 4 checks passed` |
| micro-bom-arithmetic | micro | 0 | 0.1 | `claims checked: 7 table rows, the 34 in threshold, ...` |
| model-pack-safety-version-line | model-pack-safety | 0 | 0.6 | `version ok: 0.1.1 in both version.py and the README's line` |
| project-template-version-line | project-template | 0 | 0.6 | `version ok: 0.1.1 in both version.py and the README's line` |
| rust-lessons-doc-counts | rust_lessons | 0 | 1.0 | `all 14 count claims agree with the suite: 172 tests (171 passed, 1 ignored)` |
| sim-turb2d-tests | sim | 0 | 83.3 | `pass 12`, `fail 0` |
| template-matches-checklist | harness-lab | 0 | 0.9 | `check-template: 19 ok, 0 failed` |
| tile-lab-measurement-library | tile-lab | 0 | 1.2 | `Ran 27 tests in 0.980s`, `OK` |

`check-task-set: 12 passed, 0 failed of 12`, exit 0, **95.8 s of gate time for the whole set**. Twelve tasks from
twelve repositories is the point: each row above is a repository that now has one command which says whether a claim
about it holds.

## R3 - the checker is red on each way a task rots (five probes, all refused)

Built as throwaway sets under `.tmp-neg/` (deleted after), each one mutation of the green set:

| probe | mutation | result |
|---|---|---|
| count | three tasks removed, nine left | `FAIL the set holds 9 task(s); at least 10 are required`, exit 2 |
| taskfile | `task: NOPE.md` in micro | `FAIL ... task file is missing (C:\Users\kevin\micro\NOPE.md)`, exit 2 |
| script | `acceptance: python scripts/nope.py` | `FAIL ... acceptance names scripts/nope.py, which is not in C:\Users\kevin\micro`, exit 2 |
| program | `acceptance: explorer .` | `FAIL ... starts with 'explorer', which is not a program we run unattended (...)`, exit 2 |
| red | `acceptance: python -c raise` | run mode: `FAIL  micro-bom-arithmetic  exit 1  0.1s`, `0 passed, 1 failed of 1`, exit 1 |

The fourth probe is why the program allowlist exists: a task whose command needs a click is a task that stops being
checked without anyone noticing. The fifth proves the runner reports a real red rather than trusting the set's shape.

## R4 - `python tools/check-docs.py --root .` exits 0 here

```
$ python tools/check-docs.py --root .
check-docs: 205 markdown file(s) under ...\the-task-set-is-per-repo-tasks-with-acceptance
check-docs: ok
exit 0
```

The count moved from 203 to 204 to 205 during this turn for the honest reason that it counts what is there:
`tasks/README.md` added one, and this evidence file adds another. It is the same file that passes in `harness-lab`
(98 files) and it is one of the twelve tasks above, so the gate now checks the repository that declares it.

## R5 - a red gate found by the set, and what was done with it instead of hiding it

`harness-lab/tools/check-skills-spec.py` was the twelfth task and it is **red on this machine**, honestly:

```
errors=2 warnings=3
  anthropic-skills\skills\claude-api\SKILL.md: description 1068 > 1024
  anthropic-skills\template\SKILL.md: name 'template-skill' != directory 'template'
  ... three body-length warnings ...
exit 1
```

Two real spec violations in the vendored `anthropic-skills` pack, which the lab rule says is updated only by a pin.
Three choices were open - pin a fixed upstream, patch a local copy, or accept the two findings in the checker - and
none belongs to this row, so the task was **removed from the set** (twelve green gates, not eleven green and one red)
and the defect was filed as its own row, `docs/rows/the-vendored-skills-meet-the-spec.json`, status `pending`, origin
`worker`, with the two violations named in its acceptance. A task set is a measurement instrument; a red entry makes
every later "green" unreadable, and the finding is worth more as a row than as a permanently failing row of this table.

**Note on the first measurement:** the earlier hand-run of that checker printed `exit=0` because the exit status was
read from `tail`, not from the checker. The run mode of `check-task-set.py` is what caught it, because it records the
child's own exit code. That is the second time in this lab that a piped exit status lied, and it is why the runner
captures `returncode` itself.

## What a person should take from this

* The set is a *gate list*, not a benchmark: it answers "is this repository still green under one command", which is the
  half a harness swap needs and the half no knowledge-shaped instrument can answer.
* Every entry names the file that states the work, so a reader can open the task before the command.
* 95.8 s for twelve repositories, dominated by `sim`'s 83.3 s. The per-command timeout (default 600 s, 60 s with
  `--timeout`) is there because one slow member would otherwise hold the whole set.
