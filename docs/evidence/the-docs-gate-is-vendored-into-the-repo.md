# the-docs-gate-is-vendored-into-the-repo

The docs gate this repository's rows are graded by lives **in this repository**, not in harness-lab:
`tools/check-docs.py` is tracked here and its own checks can fail.

Measured 2026-12-11:

```
$ python tools/check-docs.py --root .
check-docs: 16 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok

$ python tools/check-docs.py --selftest
PASS all 15 checks
PASS all 11 document-half checks, and the row half exit 0
```

Both exit 0. `--selftest` exists because a gate nobody has watched fail is indistinguishable from one that cannot -
it plants one defect per check and asserts each is caught. The file is tracked (`git ls-files tools/check-docs.py`
returns it), so a fresh clone grades its rows with the same gate this machine does.
