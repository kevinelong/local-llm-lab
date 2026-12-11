# the-cost-columns-come-from-the-transcripts

Measured 2026-12-04: `check-task-set.py --metrics` printed minutes from the ledger but "rows have no recorded cost",
because tokens never reached the ledger - every worker session already writes
`<repo>/.git/plan-sessions/<row>/<timestamp>.jsonl` with usage per request, and nothing read it. This row prices that
gap from the transcripts, with the price declared and dated.

## The tool proves itself first

```
$ python tools/task-costs.py --selftest
PASS a transcript with no usage block is refused by name
PASS a recorded cost that disagrees with the price is refused by name
PASS docs/COSTS.json is written where asked
PASS every written row carries tokens_in, tokens_out, cost_usd and minutes
PASS cost_usd is a number, never null
PASS the round trip reproduces the same numbers
task-costs: selftest ok
```

Two of those are the refusals the acceptance names: a transcript with no usage block, and a recorded cost that
disagrees with the declared price, each refused **by name** rather than averaged or silently priced at zero.

## The real run

```
$ python tools/task-costs.py
task-costs: sessions C:\Users\kevin\local-llm-lab\.git\plan-sessions
task-costs: ledger   C:\Users\kevin\local-llm-lab\logs/plan-state.db
task-costs: price    input $0.1500/M, output $0.6000/M, cacheRead $0.0030/M, cacheWrite $0.0000/M  (2026-12-04)
  a-35b-moe-on-this-card-is-measured        126 req  in   54492878  out     64801  $0.263146   45.14 min (ledger)
  the-instrument-does-not-cut-its-own-answers  426 req  in  182893990  out    296018  $0.828977   14.63 min (ledger)
  ...
task-costs: wrote docs\COSTS.json - 12 row(s), $2.672734 total, largest declared-vs-recorded gap $0.000000
```

The price is a declared constant with its date and its unit, not a guess read back from a provider page at run time.

## The acceptance's own metric

```
$ python tools/check-task-set.py --metrics
tasks: 12 done; first-run 2, assisted 10; 0 done row(s) have no recorded cost
exit 0
```

Zero, down from six listed by name in the 2026-12-04 measurement - every done row that has a transcript now carries
`tokens_in`, `tokens_out`, `cost_usd` and `minutes`, and the minutes say whether they came from the ledger or the
transcript span. The largest row is the instrument work at **426 requests, 182.9 M input, 296 k output, $0.83** - the
cost column is what shows that a row's *time* and a row's *tokens* are not the same story (14.63 minutes against the
largest spend).
