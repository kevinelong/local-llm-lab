import io
io.open('docs/TRIAGE.md', 'w', encoding='utf-8', newline='\n').write("""# Triage: the colour tag first, the single run second

## Both failures

1. `tools/gradient-probe.py` writes a probe whose tag is lost on read, so every run reads as a profile failure.
2. `instruments/repeats.py` accepts a session with one run, where `--n 2` is the minimum that can feed a paired test.

## Order and the trade-off

The tag comes first because it corrupts the meaning of every probe run: a reader cannot tell a banding result from a
profile result, and that ambiguity spills into any comparison made in the same week. The single-run hole is narrower -
it produces an honestly weak sample rather than a wrong verdict - and the fix is a refusal at the CLI, one guard.

The cost is asymmetry: fixing the tag spends a day on a tool used in one row, while the refusal is minutes. The trade is
correctness of interpretation over throughput.

## What would change the order

If a session with one run were already feeding a published number, the refusal would come first, because a wrong sample
is worse than a mislabelled colour test. `docs/COSTS.json` shows 12 priced rows and no measured probe run, which is why
the tag can wait a day and the refusal cannot wait for a release.
""")
print('fix: both named, ordered, three paths, two numbers, a trade-off and a falsifier')
