# tasks/ - real work with a command that decides it

Why this directory exists. Every quality number this lab owns is knowledge-shaped: the 414-check ranked suite, the
1,100-item knowledge set, the coding batteries. They can tell you a model reproduces a known answer. They cannot tell
you whether a model or a harness can do a *repository task*, because no task in this lab had an acceptance command a
machine could run. This directory holds ten to fifteen such tasks, all of them real work in repositories we own, each
pointing at the file that states the work and at the one command that turns the work from claimed to decided.

The second reason is the harness swap. A set whose gates are commands measures "can this harness leave the repository
green" the same way for every harness, because the gate is not ours to grade.

## The shape of one task

`tasks/<id>.json`, one task per file, `id` equal to the file stem:

```json
{
  "id": "micro-bom-arithmetic",
  "title": "The bill of materials recomputes from its own stated geometry, so a figure cannot move in an edit",
  "repo": "C:/Users/kevin/micro",
  "task": "NOTES.md",
  "acceptance": "python test_claims.py",
  "why": "what the command proves, and the number it printed when it was measured"
}
```

* `repo` - absolute path to one of our repositories. Absolute on purpose: the set spans several repositories and a
  relative path would silently mean "under this one".
* `task` - the file inside that repository that states or contains the work. The checker refuses a task file that is
  missing, absolute, or climbs out of the repository with `..`.
* `acceptance` - one command, run with the repository as its working directory. Its first token must be a program this
  lab already runs unattended, and any token naming a script file must exist on disk.
* `why` - what a red means and what a green means, with the measurement that produced it. A task without this is a
  command somebody hopes works.

## Running it

```
python tools/check-task-set.py --dry      # validate the set and resolve every command; run nothing
python tools/check-task-set.py            # run every command in its repository, PASS/FAIL per task
python tools/check-task-set.py --only micro-bom-arithmetic --timeout 60
```

`--dry` is the mode the plan row's acceptance names. It is not decoration: it is the only cheap way to notice that a
repository moved, a task file was renamed, or a command now starts with something a click is needed for.

Whole set measured 2026-12-04: twelve commands, all green, the slowest `node --test` in `sim` at 83.3 s and the fastest
`python test_claims.py` in `micro` at 0.1 s; 95.8 s of gate time for the set.

## Adding one, and what does not belong

Add a task when there is work in a repository that a command can decide: a gate script, a checker, a test file that
pins a documented number. Do not add a task whose acceptance is a linter over the task set itself, a command that needs
a desktop or a model, or one that passes by testing nothing - the `sim` entry is the model to copy, because its tests
extract the real Solver out of the shipped HTML and fail loudly when a section marker is renamed.

Keep the set between ten and fifteen. The checker treats both ends as a failure, so pruning is a decision, not drift.
