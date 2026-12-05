# the-cost-columns-come-from-the-transcripts - evidence

Row: `docs/rows/the-cost-columns-come-from-the-transcripts.json`.
Measured 2026-12-04 in worktree `C:/Users/kevin/local-llm-lab-work/the-cost-columns-come-from-the-transcripts`
(branch `plan/the-cost-columns-come-from-the-transcripts`), on the driver's machine, one session.

Acceptance: `python tools/task-costs.py --selftest` exits 0 on synthetic transcripts and proves the file it writes
and the refusal it names; then `python tools/check-task-set.py --metrics` prints 0 rows without a recorded cost, and
`python tools/check-docs.py --root .` exits 0.

## 1. What changed

- `tools/task-costs.py` (new): reads `<git-common-dir>/plan-sessions/<row>/*.jsonl`, sums each assistant message's
  `usage` block, prices it at a declared per-million-token constant (`PRICE`, `PRICE_SOURCE`, `PRICE_DATE`) and
  writes `docs/COSTS.json` with `tokens_in`, `tokens_out`, `cost_usd`, `minutes` per row.
- `docs/COSTS.json`: the six rows that carried `null` tokens now carry counts and cost; the row in flight is priced
  too, from its transcript span, and labelled `as_of` / `status` / `minutes_source`.

Three rules are checks in the tool, not prose:

1. a transcript with no usage block is a refusal **by name**, never a zero;
2. the declared price is re-derived against the runtime's own `usage.cost.total` for every transcript and a drift
   over 2% refuses that row;
3. `minutes` come from the ledger where the ledger measured them, else from the transcript's own timestamps, and the
   source is printed and stored (`minutes_source`).

`tokens_in` = uncached input + cache reads + cache writes (every prompt token a request carried); `tokens_out` =
`output`, which includes the runtime's `reasoningTokens`.

## 2. `python tools/task-costs.py --selftest` -> 16 PASS, exit 0

```
PASS row-a priced from tokens at the declared price
PASS row-a tokens_in / tokens_out
PASS row-a minutes from the ledger
PASS row-b counts cache reads as input tokens
PASS row-b cost includes the cache-read rate
PASS row-b minutes fall back to the transcript span
PASS a transcript with no usage block is refused by name
PASS a recorded cost that disagrees with the price is refused by name
PASS a ledger-done row with no transcript is refused by name
PASS nothing is written while a row is refused
PASS the table prints one line per priced row
PASS a clean set has no problem
PASS docs/COSTS.json is written where asked
PASS every written row carries tokens_in, tokens_out, cost_usd and minutes
PASS cost_usd is a number, never null
PASS the round trip reproduces the same numbers
task-costs: selftest ok
```

The synthetic set is two priced rows with known usage (1M input + 1M output = $0.75; 2M input + 1M cache read =
$0.303), one row whose minutes come from the ledger (3.5) and one whose ten-minute transcript span supplies them
(10.0), plus the three refusals: no usage block, a recorded cost 10x the declared price, and a ledger-done row with
no transcript directory. A refusal writes nothing - the "docs/COSTS.json was not written" exit is asserted first.

## 3. The declared price, and the defect the drift check found

First declaration was `cacheRead $0.03/M` - ten times the runtime's rate. The first real run refused all seven
transcripts, e.g.:

```
the-docs-gate-is-vendored-into-the-repo 2026-12-04T22-08-49-202Z_....jsonl: the declared price gives $0.498060
and the transcript records $0.119155 (318.0% apart) - re-read PRICE against its source before writing this row
```

Re-derived from one request of `the-kld-harness-exists-and-selftests`
(`input 346810 -> $0.0520215`, `cacheRead 21760 -> $6.528e-05`, `output 320 -> $0.000192`):
**input $0.15/M, cache read $0.003/M, output $0.60/M, cache write $0/M** for
`deepseek/deepseek-v4-flash-vision-exp`. That is the table now declared in the file, with its date and this source.

After the correction the real run reports **largest declared-vs-recorded gap $0.000000** over all seven transcripts:
the declared price reproduces the runtime's own cost to the microdollar, which is the check's purpose.

## 4. `python tools/task-costs.py` -> 7 rows, $1.008437, exit 0

```
task-costs: sessions C:\Users\kevin\local-llm-lab\.git\plan-sessions
task-costs: ledger   C:\Users\kevin\local-llm-lab\logs\plan-state.db
task-costs: price    input $0.1500/M, output $0.6000/M, cacheRead $0.0030/M, cacheWrite $0.0000/M  (2026-12-04)
  the-cost-columns-come-from-the-transcripts   42 req  in   16724898  out     28491  $0.123252    5.15 min (transcript span)
  the-docs-gate-is-vendored-into-the-repo      36 req  in   14425092  out     30535  $0.119155   20.09 min (ledger)
  the-harvest-runs-on-a-schedule               76 req  in   32033090  out     58674  $0.194065    6.20 min (ledger)
  the-kld-harness-exists-and-selftests         31 req  in   12020796  out     22568  $0.103934    2.26 min (ledger)
  the-repeats-protocol-is-a-script             35 req  in   14187309  out     50742  $0.130685   13.57 min (ledger)
  the-task-set-is-per-repo-tasks-with-acceptance 87 req in  35362075  out     43789  $0.189395   10.51 min (ledger)
  the-vendored-skills-meet-the-spec            54 req  in   21657208  out     45820  $0.147951    4.69 min (ledger)
task-costs: wrote docs\COSTS.json - 7 row(s), $1.008437 total, largest declared-vs-recorded gap $0.000000
```

The ledger path is a declared fallback: this checkout is a worktree, the ledger is git-ignored and lives in the main
tree, and the tool says which path it used rather than reading nothing quietly.

Caveat, stated: the row in flight is priced from its transcript **up to the moment of the write** (`as_of`
2026-12-04, 42 requests). Its `cost_usd` is a snapshot of a session that keeps appending; re-running the tool
refreshes it.

## 5. `python tools/check-task-set.py --metrics` -> "0 done row(s) have no recorded cost", exit 0

Run against the driver's ledger (`--ledger C:/Users/kevin/local-llm-lab/logs/plan-state.db`), because a worktree has
no `logs/`:

```
tasks: 6 done; first-run 0, assisted 6; 0 done row(s) have no recorded cost
row                                                        kind      minutes    tok_in   tok_out      usd
the-harvest-runs-on-a-schedule                             assisted     6.20  32033090     58674   0.1941
the-kld-harness-exists-and-selftests                       assisted     2.26  12020796     22568   0.1039
the-repeats-protocol-is-a-script                           assisted    13.57  14187309     50742   0.1307
the-task-set-is-per-repo-tasks-with-acceptance             assisted    10.51  35362075     43789   0.1894
the-docs-gate-is-vendored-into-the-repo                    assisted    20.09  14425092     30535   0.1192
the-vendored-skills-meet-the-spec                          assisted     4.69  21657208     45820   0.1480
the-cost-columns-come-from-the-transcripts                 pending         -  16724898     28491   0.1233
```

The bare command in this worktree finds no ledger and therefore prints `tasks: 0 done; ... 0 done row(s) have no
recorded cost` and exits 1 - a vacuous zero, which is why the run above is the one quoted. On the trunk, where
`logs/plan-state.db` exists, the bare command is the run above.

## 6. `python tools/check-docs.py --root .` -> exit 0

See section 7 for the verbatim run after the last edit.

## 7. Verification after the last edit

```
$ python tools/task-costs.py --selftest            -> 16 PASS, exit 0
$ python tools/task-costs.py                        -> wrote docs/COSTS.json, 7 rows, gap $0.000000, exit 0
$ python tools/check-task-set.py --metrics --ledger <driver ledger> -> 0 done row(s) have no recorded cost, exit 0
$ python tools/check-docs.py --root .               -> exit 0
```

Also noted, because it is unexpected and not mine: the worktree's files were present at 16:04 and the directory was
found empty at 16:05 (its `.git` file and registration gone; `git worktree list` showed only the main tree, and the
branch `plan/the-cost-columns-come-from-the-transcripts` did not exist). It was re-attached with
`git worktree add -b plan/the-cost-columns-come-from-the-transcripts <path> main` before any edit; the main tree was
not touched.
