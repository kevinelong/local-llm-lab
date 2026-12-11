# the-task-set-is-per-repo-tasks-with-acceptance

The row asked for at least ten real tasks from our own repositories, each naming a repository path, a task file and a
runnable acceptance command. The set already existed in `tasks/*.json` and its checker is this repository's own
`tools/check-task-set.py`; what was missing was the proof that it resolves and runs.

## Structure, proven by `--dry` (which validates and runs nothing)

```
$ python tools/check-task-set.py --dry
  ok  model-pack-safety-version-line   powershell -NoProfile -File scripts/gates.ps1        [C:/Users/kevin/model-pack-safety]
  ok  project-template-version-line    powershell -NoProfile -File scripts/gates.ps1        [C:/Users/kevin/project-template]
  ok  rust-lessons-doc-counts          python scripts/check_doc_counts.py --quiet            [C:/Users/kevin/rust_lessons]
  ok  sim-turb2d-tests                 node --test                                           [C:/Users/kevin/sim]
  ok  template-matches-checklist       powershell -NoProfile -File tools/check-template.ps1  [C:/Users/kevin/harness-lab]
  ok  tile-lab-measurement-library     python -m unittest discover -s tests                   [C:/Users/kevin/tile-lab]
  ...
check-task-set: ok - 12 task(s) resolve, nothing was run
exit 0
```

Twelve tasks across twelve repositories: each carries a `repo`, a `task` file and an `acceptance` command, and the
checker resolved every command without running it.

## One task actually executed, so "resolve" is not the whole claim

```
$ python tools/check-task-set.py --only docs-gate-local-llm-lab
  $ python tools/check-docs.py --root .
     check-docs: 417 markdown file(s) under C:\Users\kevin\local-llm-lab
     check-docs: 16 row(s), docs/PLAN.json absent (git-ignored): index check skipped
     check-docs: ok
  PASS  docs-gate-local-llm-lab  0.3s
check-task-set: 1 passed, 0 failed of 1
exit 0
```

A task set whose commands only *parse* is a list; this one runs a command against a real repository, in a stated time
budget (0.3 s for the docs gate), and says PASS.

## What it is for

The lab's quality numbers were all knowledge-shaped, so "which model codes better" had no answer. These twelve tasks
are real repairs in real repositories with a machine-run acceptance each - which is also the harness-swap
measurement the sweep kept deferring.

## A correction made in this turn

The first attempt vendored harness-lab's `check-task-set.py` over this repository's own, and deleted the flat
`tasks/*.json` in favour of a `tasks/<id>/task.json` shape it was never written for. Both were restored from git
before anything was committed; the file this evidence names is the repository's own checker, and the flat task files
are the set.
