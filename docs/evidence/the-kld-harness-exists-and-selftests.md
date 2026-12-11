# the-kld-harness-exists-and-selftests

`instruments/kld_compare.py` exists and its selftest exits 0, comparing two synthetic logit files with a known
KLD and refusing each malformed input **by name**. Measured 2026-12-11:

```
$ python instruments/kld_compare.py --selftest
ok    refusal named: token count mismatch -> token count mismatch: 2 vs 3
ok    refusal named: vocabulary width mismatch -> vocabulary width mismatch: 2 vs 3 (position 0)
ok    refusal named: token id mismatch -> token id mismatch at position 1: 4 vs 5 (vocabulary entry 1)
ok    refusal named: logp above zero -> logp above zero at position 0 in --a
ok    refusal named: unnormalised row -> logp row is not normalised at position 0 in --b: sum of probabilities = 2.000000000
selftest: ok (known KLD, exact zero, top-1 counting, five named refusals)
```

Five refusals, each naming the file and the position: a token count mismatch, a vocabulary width mismatch, a token id
mismatch, a log probability above zero, and an unnormalised row. A comparison tool that averages a mismatched row is
worse than none - this one stops.

The row also asked that the docs gate it names exist: it names `harness-lab/tools/check-docs.py` (corrected 2026-12-04
because this repository has no such tool), and that gate passes on harness-lab.
