# Evidence — the-docs-gate-is-vendored-into-the-repo (2026-12-04)

Task: `python tools/check-docs.py --root .` must exit 0 **and** `python tools/check-docs.py --selftest` must exit 0,
with `tools/check-docs.py` tracked here — so the command every row's acceptance names is both present and able to fail.

Machine: Windows 10.0.26300, `python` = `C:\Program Files\Python311\python.exe` (3.11.9), worktree
`C:\Users\kevin\local-llm-lab-work\the-docs-gate-is-vendored-into-the-repo` on branch
`plan/the-docs-gate-is-vendored-into-the-repo`. Nothing was loaded or started; no window was opened.

**Redaction convention, and why it is here.** A merge-conflict marker is a run of seven `<` and a run of seven `>`, and
this document is inside the tree that gate reads. The first draft of this file quoted both literally and
`python tools/check-docs.py --root .` **failed on it** — `FAIL docs\evidence\the-docs-gate-is-vendored-into-the-repo.md:
merge-conflict marker`, exit 1 — which is the instrument doing its job on its own description. Below, a marker is
written `7x<` / `7x>`; nothing else is changed, and the tool and its fixtures do carry the real characters.

## 1. What was already there, and what was missing

Two commits had carried half this row each, and neither was the gate its acceptances describe:

```
$ git log --oneline -1 -- tools/check-docs.py
a547f83 gate: the checker the registry calls now exists in this repository (it lived only in harness-lab, so every row failed its gate)

$ git log --oneline -1 -- tools/check-rows.py
757579e merge plan/the-repeats-protocol-is-a-script: N runs at -t 1 with a paired McNemar
```

- `a547f83` vendored the **51-line** copy of `C:/Users/kevin/harness-lab/tools/check-docs.py` — three document checks.
  `--root .` therefore passed; `--selftest` did not exist:

```
$ python tools/check-docs.py --selftest
usage: check-docs.py [-h] [--root ROOT]
check-docs.py: error: unrecognized arguments: --selftest
EXIT=2
```

- `67bee85` (the repeats row) wrote the **282-line** gate that reads `docs/rows/` with a 15-case `--selftest`, and
  declared `tools/check-docs.py` as its file. At merge the driver renamed it to `tools/check-rows.py`, because
  `a547f83` already held that name. Nothing in the tree referenced `check-rows.py` at HEAD — no acceptance, no task,
  no script — so the merge left two dialects of one idea, and the enforced one was the half with no selftest.

The row's own note said as much: *"A gate that also reads the rows is at branch plan/the-repeats-protocol-is-a-script,
commit 67bee85 - landing that one keeps a single gate rather than a second dialect."* It landed under a different name,
so the single gate had to be assembled here.

## 2. The change — one gate, one implementation, both halves selftested

`tools/check-docs.py` (the only file this row declares) now:

1. checks documents: every `*.md` parses as UTF-8 and carries neither end of a merge-conflict marker (`7x<` and
   `7x>`; a run of seven `=` is deliberately **not** a marker — it is a legal setext heading rule in markdown);
   `CONTINUE-HERE.md`/`STATE.md` carry a `YYYY-MM-DD`; no `docs/*.md` is empty; and **at least one `*.md` exists at
   all** — a wrong `--root` must not pass vacuously;
2. **imports** `tools/check-rows.py` rather than copying it, so the row checks (id == filename, status, repo-relative
   declared files that are not driver bookkeeping, runnable acceptances, evidence for a done row, `docs/PLAN.json`
   agreement) exist once. A missing `check-rows.py` is a **named failure**, not a silent half-gate. The import runs
   with `sys.dont_write_bytecode` set, because the first version dropped a `tools/__pycache__/check-rows.cpython-311.pyc`
   into the tree it was grading — a gate that writes leaves an untracked file on every run;
3. `--selftest` plants one defect per document check in a temp root (11 cases, including the delegation and the
   missing-module case) and then runs the row half's own 15 — 26 assertions.

Both acceptance commands, run after the last edit:

```
$ python tools/check-docs.py --root .
check-docs: 210 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-docs-gate-is-vendored-into-the-repo
check-docs: 6 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok                                                                        EXIT=0

$ python tools/check-docs.py --selftest
PASS good-tree-passes         accepted
PASS no-markdown-at-all       no *.md anywhere
PASS not-utf8                 not UTF-8
PASS conflict-marker-head     merge-conflict marker 7x<
PASS conflict-marker-tail     merge-conflict marker 7x>
PASS empty-doc                empty document
PASS state-note-undated       CONTINUE-HERE.md: no YYYY-MM-DD date
PASS state-note-md-undated    STATE.md: no YYYY-MM-DD date
PASS git-dir-is-skipped       accepted
PASS row-half-is-reached      a row needs it non-empty
PASS rows-module-missing      is missing
-- row half, by its own selftest (tools/check-rows.py) --
PASS all 15 checks
PASS all 11 document-half checks, and the row half exit 0                              EXIT=0
```

`docs/PLAN.json` is git-ignored and absent in a fresh worktree, which is why the index check reports *skipped*: that is
`check-rows.py`'s documented behaviour, not a hole, and `stale-plan-index` / `plan-acceptance-drift` cover it in a temp
root where the file exists.

Tracked, not merely present:

```
$ git ls-files tools/ | grep check-docs
tools/check-docs.py
```

## 3. The gate goes red on this tree — three real defects planted, then removed

A gate is only worth its acceptance if it has been seen to fail on the repository it grades, so each half was broken in
place (the tree returned to exit 0 afterwards, `git status` clean apart from this row's own files):

```
### M1: a conflicted document planted in this tree
$ printf '# x\n%s HEAD\nmine\n' "$MARK" > docs/ZZ-mutation-test.md      # MARK = 7x<
$ python tools/check-docs.py --root .
check-docs: FAIL docs\ZZ-mutation-test.md: merge-conflict marker 7x<                      EXIT=1

### M2: a row declaring a path outside the root
$ python tools/check-docs.py --root .
check-docs: FAIL docs/rows/the-docs-gate-is-vendored-into-the-repo.json: files entry '../outside.md' leaves the root
                                                                                          EXIT=1

### M3: an undated state note
$ python tools/check-docs.py --root .
check-docs: FAIL CONTINUE-HERE.md: no YYYY-MM-DD date                                     EXIT=1

### after removing the three defects
$ python tools/check-docs.py --root .
EXIT=0
```

M1 through M3 were run against the 51-line predecessor first only for `--root .` (it had no selftest); all three of its
checks and the row half were re-run against the merged file above.

## 4. The selftest is itself an instrument — two mutations of the tool, both caught

A selftest that cannot fail is the defect it was written to prevent, so the tool was broken twice, in place, and
`--selftest` asked whether it noticed (committed state restored with `git checkout --` after each):

```
### M4: delete the conflict-marker loop from the tool
FAIL conflict-marker-head     the planted defect 'merge-conflict marker 7x<' was accepted
FAIL conflict-marker-tail     the planted defect 'merge-conflict marker 7x>' was accepted
FAILED 2 of 11 document-half checks, row half exit 0                                      EXIT=1

### M5: drop the vacuous-pass guard (return 0 where it raises)
FAIL no-markdown-at-all       the planted defect 'no *.md anywhere' was accepted
FAILED 1 of 11 document-half checks, row half exit 0                                      EXIT=1

### restored (git checkout -- tools/check-docs.py)
$ python tools/check-docs.py --selftest ; echo $?
PASS all 11 document-half checks, and the row half exit 0                                  EXIT=0
$ python tools/check-docs.py --root .                                                      EXIT=0
```

Both mutations name the check they broke and the case that caught it, which is the property that makes the 26 passing
assertions mean something.

## 5. What this does and does not claim

- **Claims**: both acceptance commands exit 0 on this branch; the file is tracked; each document check has been seen to
  catch a planted defect in a temp root **and** on this tree (three planted defects, plus the gate catching this
  document's own literal marker); the row half is reached by the gate every acceptance names, through one
  implementation imported rather than copied; and a broken check or a missing module turns `--selftest` red by name.
- **Not claimed**: that `tools/check-rows.py` should stay a second file. This row declares `tools/check-docs.py` only,
  and rewriting a path it never declared would be outside its declaration. What it can do, and did, is make the
  orphaned name reachable and give the gate one implementation of each check. If the loop wants one *file*, folding
  the 200 lines into `check-docs.py` and deleting `tools/check-rows.py` is a separate row with that path declared.
- **Not claimed**: that the gate validates evidence prose. It validates that a *done* row has an evidence **file**;
  what the file says is read by a person, as this document is.
- The document half is a port of `C:/Users/kevin/harness-lab/tools/check-docs.py` (built there 2026-12-04), with the
  vacuous-pass guard added here because a `--root` holding no markdown was otherwise a silent `ok`. The two files are
  two checkouts of one idea, not two dialects: harness-lab's copy is named by `tasks/docs-gate-harness-lab.json`, and
  this one by every row here.
