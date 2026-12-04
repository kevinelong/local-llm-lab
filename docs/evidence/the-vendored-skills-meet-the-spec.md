# Evidence - the-vendored-skills-meet-the-spec

Row: `docs/rows/the-vendored-skills-meet-the-spec.json`
Date: 2026-12-04
Acceptance: `python tools/check-skills-spec.py` in `C:/Users/kevin/harness-lab` must exit 0, having exited 1
naming `anthropic-skills/skills/claude-api` (description 1068 > 1024) and `anthropic-skills/template`
(name `template-skill` != directory `template`).

## 1. The violations were real, reproduced before any change

```
$ cd C:/Users/kevin/harness-lab && python tools/check-skills-spec.py
checked 61 SKILL.md files in C:\Users\kevin\.omp\vendor, C:\Users\kevin\.omp\skills
errors=2 warnings=3
  anthropic-skills\skills\claude-api\SKILL.md: description 1068 > 1024
  anthropic-skills\template\SKILL.md: name 'template-skill' != directory 'template'
  anthropic-skills\skills\claude-api\SKILL.md: body 605 lines (spec recommends under 500)
  superpowers\skills\subagent-driven-development\SKILL.md: body 568 lines (spec recommends under 500)
  superpowers\skills\writing-skills\SKILL.md: body 681 lines (spec recommends under 500)
EXIT=1
```

## 2. A pin to a fixed upstream was not available - measured, not assumed

The vendored pack is a clone of `https://github.com/anthropics/skills`, pinned at `683bc88`. Fetching and
measuring `origin/main` instead of trusting its release notes:

```
$ git -C ~/.omp/vendor/anthropic-skills log --oneline -1 origin/main
c82f95b Update claude-api skill: harness audit, vision, and SDK examples (#2335)
$ git -C ~/.omp/vendor/anthropic-skills rev-list --left-right --count HEAD...origin/main
0       8                      # 8 commits past the pin, before the patch
$ # the two files at origin/main, run through the same gate
checked 2 SKILL.md files in .tmp-up
errors=2 warnings=1
  skills\claude-api\SKILL.md: description 1068 > 1024
  template\SKILL.md: name 'template-skill' != directory 'template'
  skills\claude-api\SKILL.md: body 640 lines (spec recommends under 500)
EXIT=1
```

Upstream still breaks both rules eight commits later, so pulling cannot turn the gate green. That leaves the
row's two other options: a patched local copy of the vendored tree, or an accepted-findings list in the
checker. The patch was chosen because an allowlist would have to be updated by hand every time upstream
changes the text (the description already differs between the pin and `origin/main`), and because a gate that
accepts a violation cannot tell a session that a skill it is told it has is loadable.

## 3. What changed, and where

Two files in the vendored pack, committed there so the patch has a record and is not a dirty tree:

```
$ git -C ~/.omp/vendor/anthropic-skills log --oneline -1
867f478 spec: the two frontmatter violations a skills-spec gate finds, fixed in the vendored copy
$ git -C ~/.omp/vendor/anthropic-skills show --stat --oneline 867f478
867f478 spec: the two frontmatter violations a skills-spec gate finds, fixed in the vendored copy
 skills/claude-api/SKILL.md | 4 ++--
 template/SKILL.md          | 2 +-
 2 files changed, 3 insertions(+), 3 deletions(-)
$ git -C ~/.omp/vendor/anthropic-skills status --short
                                   # clean: the patch is committed, not left uncommitted
```

* `skills/claude-api/SKILL.md` - the description block scalar is 1,017 characters (was 1,068; limit 1,024).
  Only filler was cut: `in any form`, the aside `don't skip because it "looks like a one-liner"` (kept as
  `never skip it as a one-liner`), and the redundant `if no provider named` in the grep parenthetical. Every
  trigger token (`Claude`, `Anthropic`, `Fable`, `Opus`, `Sonnet`, `Haiku`, `anthropic`, `@anthropic-ai`,
  `claude-*`, `us.anthropic.*`, `[1m]`) and every SKIP token is unchanged, so skill triggering reads the
  same list it did before.
* `template/SKILL.md` - `name: template-skill` -> `name: template`, which is what the spec's
  "name == directory" rule requires of the scaffold file.

Re-applying after any `git pull`: `git pull --rebase` in the pack (its history now carries one local
commit), then re-run the gate below.

## 4. The gate now lives in this repository, and it can fail

Before this row the check existed only in `harness-lab`, so no row here could run it. `tools/check-skills-spec.py`
is this repository's copy, purpose-built like `tools/check-docs.py`: same spec rules, `--root`/`--json`, and
`--selftest` because a gate nobody has seen fail is not a gate.

```
$ cd C:/Users/kevin/local-llm-lab-work/the-vendored-skills-meet-the-spec
$ python tools/check-skills-spec.py --selftest
selftest: 9 cases, 9 passed
EXIT=0
$ python tools/check-skills-spec.py
checked 61 SKILL.md files in C:\Users\kevin\.omp\vendor, C:\Users\kevin\.omp\skills
errors=0 warnings=3
  anthropic-skills\skills\claude-api\SKILL.md: body 605 lines (spec recommends under 500)
  superpowers\skills\subagent-driven-development\SKILL.md: body 568 lines (spec recommends under 500)
  superpowers\skills\writing-skills\SKILL.md: body 681 lines (spec recommends under 500)
EXIT=0
```

The nine self-test cases each hold one defect and are asserted by name, not by a total: a clean tree passes
(including a 1,017-character block-scalar description, the shape the claude-api fix has); name != directory;
an uppercase name; a **1,025-character block-scalar description** (the exact trap - a naive line split reads
a block scalar as the two characters `|-` and passes it); a missing description; a 501-character
`compatibility`; a 520-line body that must warn and still pass; a tree with no `SKILL.md`; a root that does
not exist.

Negative control, so the "green" above is a fix and not a blind gate - the two files exactly as they were
at the pin, checked by this repository's copy:

```
$ git -C ~/.omp/vendor/anthropic-skills show 683bc88:skills/claude-api/SKILL.md > .tmp-neg/skills/claude-api/SKILL.md
$ git -C ~/.omp/vendor/anthropic-skills show 683bc88:template/SKILL.md         > .tmp-neg/template/SKILL.md
$ python tools/check-skills-spec.py --root .tmp-neg
checked 2 SKILL.md files in .tmp-neg
errors=2 warnings=1
  skills\claude-api\SKILL.md: description 1068 > 1024
  template\SKILL.md: name 'template-skill' != directory 'template'
  skills\claude-api\SKILL.md: body 605 lines (spec recommends under 500)
EXIT=1
```

## 5. The acceptance, run in harness-lab after the last edit

```
$ cd C:/Users/kevin/harness-lab && python tools/check-skills-spec.py
checked 61 SKILL.md files in C:\Users\kevin\.omp\vendor, C:\Users\kevin\.omp\skills
errors=0 warnings=3
  anthropic-skills\skills\claude-api\SKILL.md: body 605 lines (spec recommends under 500)
  superpowers\skills\subagent-driven-development\SKILL.md: body 568 lines (spec recommends under 500)
  superpowers\skills\writing-skills\SKILL.md: body 681 lines (spec recommends under 500)
EXIT=0
```

`harness-lab`'s checker was not edited - it is not this branch's file, and it did not need to be: it reads
the vendored trees, which is where the violation was. The remaining three warnings are the spec's 500-line
*recommendation* on three third-party bodies (`claude-api` 605, `superpowers`' `subagent-driven-development`
568 and `writing-skills` 681). They were already warnings before this row, they never affected the exit code,
and trimming someone else's instruction text to fit a recommendation is not a fix - it is an unmeasured edit
to content sessions read.

## 6. What is now fragile

* The vendored clone carries one local commit (`867f478`) and is therefore ahead of upstream rather than
  behind it. `git pull` must be `git pull --rebase`; a plain pull will report divergence instead of fast
  forwarding, and a re-clone silently drops the patch. The gate is what notices: `errors=0` is the check, not
  the presence of the commit.
* The claude-api description now has 7 characters of headroom (1,017 of 1,024). Upstream already writes it
  differently from our pin, so the next pull will very likely exceed the limit again - by design the gate goes
  red and this evidence file is the record of how the trim was done.
