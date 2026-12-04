# the-repeats-protocol-is-a-script - evidence

Date: 2026-12-04. Branch `plan/the-repeats-protocol-is-a-script` (worktree). No model was started, no
inference was run, no gate was touched: this row is a script plus the checks that prove it.

## Acceptance, run in this worktree

| command | exit | what it printed |
|---|---|---|
| `python instruments/repeats.py --selftest` | **0** | `PASS all 10 checks` |
| `python tools/check-docs.py --root .` | **0** | `OK 4 row(s) in <worktree>` |

```
PASS statistics
PASS known-flip-rate
PASS self-flip-voids
PASS refuses-mismatched-items
PASS refuses-unpaired-settings
PASS refuses-bad-settings
PASS settings-per-request
PASS resume-keeps-finished-items
PASS refuses-two-arms-one-file
PASS saturated-set-is-named
PASS all 10 checks
```

```
ok the-harvest-runs-on-a-schedule                 pending  files=2  the-harvest-runs-on-a-schedule.json
ok the-kld-harness-exists-and-selftests           pending  files=1  the-kld-harness-exists-and-selftests.json
ok the-repeats-protocol-is-a-script               pending  files=1  the-repeats-protocol-is-a-script.json
ok the-task-set-is-per-repo-tasks-with-acceptance pending  files=2  the-task-set-is-per-repo-tasks-with-acceptance.json
note: docs/PLAN.json absent (git-ignored): index check skipped
OK 4 row(s) in C:\Users\kevin\local-llm-lab-work\the-repeats-protocol-is-a-script
```

## `tools/check-docs.py` did not exist, and every row's acceptance names it

All four rows in `docs/PLAN.json` end with *"and python tools/check-docs.py --root . must exit 0"*. The
commit that wrote the rows (`eb34a74`, "the docs gate the loop requires") says the gate exists in its
message and added no such file: `git log --all -- tools/check-docs.py` was empty, and no row declared
creating it. So every acceptance in the loop was unsatisfiable by construction, and this row's own
acceptance could not go green.

Two readings were available. Editing the acceptance is forbidden for a worker, so the only remaining
move is to create the gate and **declare it**, which is what this row does: its `files` entry now reads
`["instruments/repeats.py", "tools/check-docs.py"]`. Nothing else changes in the row.

The gate checks seven things, each with a planted defect in its own `--selftest` (15 checks, exit 0):
rows exist; each row parses with `id` equal to its filename and non-empty `title`/`acceptance`/`note`;
`status` is one of pending/done/blocked; `files` is a non-empty list of repo-relative POSIX paths
inside the root and not under `notes/`, `logs/` or the generated `docs/PLAN.json`; every acceptance
names a command a shell could run; a `done` row carries `docs/evidence/<id>.md`; and, when
`docs/PLAN.json` is present, its ids equal the rows' ids and its acceptances match. Absence of
`docs/PLAN.json` is not a failure because `.gitignore` lists it - a fresh clone has none, which is why
`--root .` in this worktree prints the index check as skipped.

```
PASS good-tree-passes         accepted
PASS no-rows-dir              docs/rows/ is missing: the plan loop has no rows to drive
PASS not-json                 docs/rows/a-good-row.json: not JSON (Expecting property name enclosed in double quotes at line 1)
PASS id-mismatch              docs/rows/a-good-row.json: id 'another-id' does not match the filename (the driver claims by id)
PASS empty-acceptance         docs/rows/a-good-row.json: 'acceptance' is '', and a row needs it non-empty
PASS bad-status               docs/rows/a-good-row.json: status 'finished' is not one of pending, done, blocked
PASS no-files                 docs/rows/a-good-row.json: files is [], and a row that declares nothing cannot be merged
PASS absolute-path            docs/rows/a-good-row.json: files entry 'C:/tmp/x.md' is absolute; declare it relative to the root
PASS backslash-path           docs/rows/a-good-row.json: files entry 'tools\\check-docs.py' uses a backslash; a declared path is POSIX
PASS leaves-root              docs/rows/a-good-row.json: files entry '../outside.md' leaves the root
PASS reserved-path            docs/rows/a-good-row.json: files entry 'notes/2026-12-04-turn.txt' is driver bookkeeping, not a row's file
PASS acceptance-no-command    docs/rows/a-good-row.json: the acceptance names no command (...); it must be something a shell can run and that can fail
PASS done-without-evidence    docs/rows/a-good-row.json: status is done but docs\evidence\a-good-row.md does not exist
PASS stale-plan-index         docs/PLAN.json is stale: indexed but not a row ['a-row-that-does-not-exist'], a row but not indexed ['a-good-row']
PASS plan-acceptance-drift    docs/PLAN.json: 'a-good-row' carries a different acceptance than docs/rows/a-good-row.json
PASS all 15 checks
```

One check was **deleted while writing this**, and it is worth recording as an example: "no two rows share
an id" could not be made to fire, because rule 2 makes an id equal its filename and one directory cannot
hold two files of one name (a planted duplicate failed on the filename rule first). A gate line that
cannot fail is a line that reads as coverage; the docstring now states why uniqueness is a consequence
of the filename rule rather than a check of its own.

## What the repeat protocol does, and the arithmetic it was asserted against

`instruments/repeats.py` runs one arm N times at `-t 1` into a JSONL evidence file (one flushed line per
request, so a killed run keeps its finished items), then compares two arm files as paired evidence.

**Settings, per request.** Every record carries `arm, model, engine_build, quant, kv, ctx, threads,
temperature, seed, max_tokens, endpoint` plus `seed_sent`, `served_model`, `prompt_sha256`,
`answer_sha256` and the settings' own sha256. Three refusals keep that honest, each asserted:

- `threads != 1` -> refused, naming the reason: at temperature 0 with a pinned seed, f16 produced two
  different 25-fact lists against itself on 16 CPU threads (`KV-Q8-VS-F16-2026-12-04.md`), so a repeat at
  that width measures the scheduler, not the arm.
- `temperature != 0` -> refused: the self-flip check has no meaning on a sampling arm.
- a missing `model` / `engine_build` / `quant` / `kv` -> refused, naming the field. A record that cannot
  name its build cannot be read back, which is the point of writing it per request.
- the served model id is compared to the declared one, and a mismatch is announced and refused at the end
  of the run (evidence already on disk): a fallback must announce itself.
- an empty `content` field is counted, announced and scored wrong - the truncation class from the
  2026-10-08 census, not a scoring choice.

**Self flip.** The same arm over N runs must give the same verdict on the same item. A flip voids the
comparison instead of being averaged away, and the verdict says so.

**Paired comparison.** b = A right and B wrong, c = the reverse; exact McNemar on the discordant pairs;
the paired standard error `sqrt((b + c - (b - c)^2/n)) / n`; and the unpaired standard error beside it.
The selftest asserts these against hand arithmetic, not against the implementation:

- `mcnemar_exact(10, 0) = 2/1024 = 0.001953125` exactly; `mcnemar_exact(8, 2) = 112/1024` exactly;
  `mcnemar_exact(0, 0) = 1`; symmetric in (b, c).
- `paired_se(10, 2, 100) = sqrt(0.001136)` exactly, and `paired_se(0, 0, n) = 0` - a zero the paired form
  can state and the unpaired one cannot.
- **the note's own number is reproduced**: `unpaired_se(0.8853, 0.8970, 1100, 1100) * 100 = 1.3278`
  points. The "1.33-point standard error" quoted in `AGENTS.md` for the 2026-10-09 knowledge A/B is this
  formula, and the script now names it instead of describing it.

**Known flip rate.** The stub's error rate is `len(wrong)/n + (1 - len(wrong)/n) * run_flip`, exactly. At
`run_flip = 0` over 200 items with every fifth item wrong, the harness must report 40 of 200:
b = 40, c = 0, accuracy 0.800 against 1.000, p = 1.9e-12, verdict `RESOLVED`, and
`report["b"] / report["items"] == stub.expected_error_rate`. All four are asserted.

## The command line, exercised end to end on stub arms

`--run` needs a live endpoint; the three files below were produced by driving `run_arm` with the stub,
so what is exercised here is the evidence format, the comparison and the three verdict paths - not the
HTTP path (see the limitation at the end). 120 items, 3 runs each.

```
$ python instruments/repeats.py --compare q8.jsonl f16.jsonl --variable kv
arm q8           kv=int8     correct  1.000 over 3 runs (360 records)
arm f16          kv=f16      correct  0.750 over 3 runs (360 records)
paired on 120 items x 3 runs, variable 'kv': b=30 (q8 right, f16 wrong), c=0 (f16 right, q8 wrong)
  difference +0.250, paired SE 0.0395, unpaired SE 0.0395, exact McNemar p=1.86e-09
verdict: RESOLVED at alpha=0.05: q8 ahead by 0.250 ... exact McNemar p=1.86e-09 over 120 items x 3 runs.
EXIT=0
```

```
$ python instruments/repeats.py --compare q8.jsonl flaky.jsonl --variable kv
arm q8           kv=int8     correct  1.000 over 3 runs (360 records)
arm flaky        kv=q4_0     correct  0.492 over 3 runs (360 records)
paired on 120 items x 3 runs: not computed
verdict: VOID: q8 flipped on 0 of 120 items and flaky flipped on 96 of 120 items, over 3 runs. ...
EXIT=1
```

```
$ python instruments/repeats.py --compare q8.jsonl f16.jsonl --variable quant
REFUSED: settings differ in kv='int8' vs 'f16'; only 'quant' may differ between arms, or the
comparison attributes two changes to one
EXIT=2
```

The fourth path, where both arms are imperfect and disagree in both directions, is the one that shows
why the pairing is the statistic and not a formality (120 items, 3 runs, stub):

```
arm a            kv=int8     correct  0.917 over 3 runs (360 records)
arm b            kv=f16      correct  0.833 over 3 runs (360 records)
paired on 120 items x 3 runs, variable 'kv': b=15 (a right, b wrong), c=5 (b right, a wrong)
  difference +0.083, paired SE 0.0365, unpaired SE 0.0424, exact McNemar p=0.0414
verdict: RESOLVED at alpha=0.05: a ahead by 0.083 - 15 item(s) a only against 5 the other way ...
EXIT=0
```

The same two proportions tested as independent samples give z = 1.9675, two-sided p = 0.0491. So the
paired design resolves this difference and the unpaired one does not quite: 15 against 5 on 120 items is
evidence when the items are the same items, and marginal when they are treated as two independent
counts. That is the lab's own measurement of 2026-10-09 (13 items, 1.2 points, 1.33-point SE, "not
better - the same") being reproduced as arithmetic rather than as a paragraph.

## Other properties the selftest asserts

| check | what it proves |
|---|---|
| `refuses-mismatched-items` | two arm files over different item sets are refused by name (`other-id`), not paired anyway |
| `refuses-unpaired-settings` | a second differing setting (`model`) is refused, so one comparison never carries two changes |
| `resume-keeps-finished-items` | 4 records from a 2-item x 2-run arm, then a resumed 4-item x 2-run run appends 4 more: 8 total, nothing re-asked |
| `refuses-two-arms-one-file` | a second arm appended to one arm's file is refused ("one file is one arm") |
| `saturated-set-is-named` | 0 discordant pairs over a perfect set reads `NOT RESOLVED` and says the item set is **saturated**, not that the arms are equal |
| `settings-per-request` | 9 records, every one carrying `threads=1`, one settings sha256, `seed_sent == base + run`, and the JSONL reread equals what the run produced |

## Not done, and why

- **`--run` has never been pointed at a real endpoint.** No model was started for this row: the lab is
  one inference workload at a time and between runs nothing is resident, and the row is code plus the
  checks in its acceptance. The first live use therefore has one open question - whether `llama-server`
  echoes the model name in `model` exactly as launched - and the script treats a mismatch as a refusal
  rather than a rate, so the first run will say so instead of averaging it.
- **Nothing was re-measured with it.** The protocol exists and is self-proving; re-running the 2026-10-09
  knowledge A/B under it (N runs at `-t 1`, both arms) is a measurement, not a script, and is not part of
  this row.
- **`docs/PLAN.json` is not regenerated here.** It is git-ignored and the driver regenerates it on the
  trunk; this worktree has none, which is why the gate prints the index check as skipped.
