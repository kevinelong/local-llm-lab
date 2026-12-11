# the-repeats-protocol-is-a-script

Row: `the-repeats-protocol-is-a-script`. The row's acceptance is `python instruments/repeats.py --selftest` exiting 0
plus `python tools/check-docs.py --root .` exiting 0; both were run on 2026-12-11 and both exit 0.

## What the script enforces (not what it documents)

1. **`threads=1` is a refusal, by name.** `check_settings` raises with the value in the message
   (`settings refused: threads=16. The protocol runs at threads=1 ...`) - the selftest asserts the message contains
   `threads=16`, so a refusal that loses the number fails the selftest.
2. **One flushed JSONL row per request**, carrying the whole settings block, `seed_sent`, the model the server reports
   serving, the answer, the grading, arm and repetition. The selftest asserts 3 rows per prompt (A twice, B once) and
   that every row has those fields and `threads=1`.
3. **A self-flip check that voids instead of averaging.** Arm A runs twice; any disagreement means the verdict is
   `VOID` with the count in the message. The selftest plants exactly one self-flip and asserts `VOID`.
4. **The paired statistics**: `b`/`c` discordant counts, two-sided exact McNemar (checked against the known
   `2*(1/32)=0.0625` for 0/5 and `1.0` for 4/4), paired SE from the discordant counts and unpaired SE from the two
   proportions, then a three-way verdict - `RESOLVED` only when `p < 0.05` **and** the 95 % CI excludes 0,
   `NOT RESOLVED` otherwise, `VOID` when the instrument disagrees with itself.

## Selftest output (2026-12-11)

```
resolved case: b=2 c=10 p=0.0386 -> RESOLVED
flat case: b=6 c=4 p=0.7539 -> NOT RESOLVED
flip case: self_flips=1 -> VOID
SELFTEST OK: refusal by name, resolved/flat/void cases, JSONL rows, exact McNemar
```

## The real path, run once against a server

`llama-server` built from the same patched tree (`59b7165`), `-t 1`, `MiniCPM5-2B-Q8_0`, three prompts, settings
`threads=1,ctx=2048,ngl=99,kv=f16`:

```
counts: {"n": 3, "b": 0, "c": 0, "self_flips": 0}
verdict: NOT RESOLVED (McNemar p=1.0000)
```

That is the correct answer for a plumbing run whose two arms are **the same server and the same settings**: `b=c=0`,
nothing to resolve, and - the part worth having - **no self-flip at temperature 0 on this substrate** (the 2026-12-04
f16 flip on 16 CPU threads is exactly what this check exists to catch). Rows: `results/repeats-2026-12-11.jsonl`
(9 lines: A0, A1, B for each of 3 prompts).

## What it unblocks

- The flags row's ±10-20 % run-to-run spread on one cell (`docs/TUNE-qwen4-35b-a3b-q4km-2026-12-11.md`) is now
  measurable as a paired comparison instead of a single-cell guess.
- Two real defects were found and fixed while wiring the real path, and both are in the file's history: the runner
  passed the prompt *record* where the wire wanted its text (HTTP 400), and the selftest's `set("p0",)` was
  `{'p','0'}` rather than `{'p0'}`, so the flip case silently never fired. A protocol whose own selftest cannot fail
  is the thing this row exists to replace; both were caught by running it.
