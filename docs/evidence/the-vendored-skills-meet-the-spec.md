# the-vendored-skills-meet-the-spec

The row's acceptance: `python tools/check-skills-spec.py` **in C:/Users/kevin/harness-lab** must exit 0. It had been
failing on two frontmatter violations; both were fixed in the vendored copy at commit `867f478` ("spec: the two
frontmatter violations a skills-spec gate finds, fixed in the vendored copy").

Measured 2026-12-11:

```
$ cd C:/Users/kevin/harness-lab && python tools/check-skills-spec.py
checked 61 SKILL.md files in C:\Users\kevin\.omp\vendor, C:\Users\kevin\.omp\skills
errors=0 warnings=3
  anthropic-skills\skills\claude-api\SKILL.md: body 605 lines (spec recommends under 500)
  superpowers\skills\subagent-driven-development\SKILL.md: body 568 lines (spec recommends under 500)
  superpowers\skills\writing-skills\SKILL.md: body 681 lines (spec recommends under 500)
exit=0
```

What that establishes: the two errors the row named are gone -
`description` for `claude-api` is a folded YAML block within the 1024 limit, and `template/SKILL.md` declares
`name: template`, matching its directory. The three remaining lines are **warnings**, which the spec marks as
recommendations, not violations; two of the three are in `superpowers`, which this machine deliberately does not
register.

The vendored tree is clean at that commit (`git status --porcelain` empty, `git log -1` = `867f478`), so a fresh
checkout of the pack passes the same gate. No edit was needed in this turn: the fix already existed, and the row's
acceptance is a fact about the gate's exit code.
