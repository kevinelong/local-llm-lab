# A teacher-forced KLD comparison exists (the-kld-harness-exists-and-selftests, 2026-12-04)

## Why it exists

Measured 2026-12-04 (`KV-Q8-VS-F16-2026-12-04.md`, same repo): at temperature 0 with the seed pinned, **f16 produced two
different 25-fact lists against itself** on this box, 16 CPU threads. So the recorded `12/12` vs `7/11` numeric reading
between f16 and q8_0 KV cannot be attributed to the cache: a single-run A/B on sampled text is dominated by the engine's own
nondeterminism. The same note ends with "Do not claim the KV type is quality-neutral until a KLD run exists: identical text,
`-t 1`, log-probs from both cache types compared per token." This row is that harness; the capture itself needs an engine
run and is not part of this turn.

## What was built

`instruments/kld_compare.py` - reads two JSONL files of per-token log-probabilities (natural log of the full next-token
distribution, one record per decoded position, optional `tokens` list), and reports:

- mean / median / max KLD(P||Q) in nats per token, P = `--a` (reference), Q = `--b` (candidate);
- how many positions give Q zero mass where P does not (an infinite KLD, counted, not hidden);
- top-1 agreement, in count and share, with the worst positions listed.

Refusals, each by name, because each one otherwise yields a confident wrong number: `token count mismatch`,
`vocabulary width mismatch`, `token id mismatch at position P`, `logp above zero at position P`, and `logp row is not
normalised at position P` (tolerance 1e-6). A refused input exits 2; a selftest failure exits 1.

## Proof 1 - the acceptance command: `python instruments/kld_compare.py --selftest`

```
$ python instruments/kld_compare.py --selftest
ok    known KLD: per-token ['0.025267', '0.037510', '0.000000'], mean 0.020925849988398 (closed form, tolerance 1e-12)
ok    refusal named: token count mismatch -> token count mismatch: 2 vs 3
ok    refusal named: vocabulary width mismatch -> vocabulary width mismatch: 2 vs 3 (position 0)
ok    refusal named: token id mismatch -> token id mismatch at position 1: 4 vs 5 (vocabulary entry 1)
ok    refusal named: logp above zero -> logp above zero at position 0 in --a
ok    refusal named: unnormalised row -> logp row is not normalised at position 0 in --b: sum of probabilities = 2.000000000
selftest: ok (known KLD, exact zero, top-1 counting, five named refusals)
exit=0
```

The number is checked against closed form, not against the script's own arithmetic: the selftest builds three positions
whose per-token KLD is `0.5*ln(0.5/0.4) + 0.3*ln(0.3/0.4)`, `0.8*ln(0.8/0.7) + 0.1*ln(0.1/0.2)`, and `0` (an identical
position), requires agreement to 1e-12, and separately requires the mean to match. Two more assertions guard the
instrument: a reversal of the top two tokens is counted (`agreement 0.5, 1 disagreement`) rather than absorbed, and a file
compared with itself reads **exactly** 0 rather than approximately 0.

## Proof 2 - the same thing through the CLI, on a 5-position file, plus the refusal by name

```
$ python instruments/kld_compare.py --a scratch-kld/ref.jsonl --b scratch-kld/cand.jsonl --worst 2
positions            5
mean KLD (nats/tok)  0.028128
median KLD           0.031239
max KLD              0.037253
top-1 agreement      5/5 = 1.0000
  worst position 4: KLD 0.037253, top-1 3 -> 3
  worst position 0: KLD 0.034497, top-1 2 -> 2
exit=0

$ python instruments/kld_compare.py --a scratch-kld/ref.jsonl --b scratch-kld/short.jsonl
refused: token count mismatch: 5 vs 3
exit=2
```

The candidate rows there are the reference rows flattened by a power (`q = p**0.7`, renormalised) - a stand-in for what a
lossy KV cache does to next-token confidence. It is a synthetic demo of the report shape, not a measurement of any engine.

## Proof 3 - the docs gate

The row's acceptance named `python tools/check-docs.py --root .`. **This repository has no `tools/check-docs.py`**: the gate
was built in `harness-lab` (`harness-lab/tools/check-docs.py`, 2026-12-04) and `tools/` here holds
`daily-news-scan.cmd`, `evidence-size.py`, `start-lab-session.cmd`, `verify-scan.ps1`. Copying it in would have been a path
this row never declared, so the row's acceptance was corrected to the command that can run, and run:

```
$ python C:/Users/kevin/harness-lab/tools/check-docs.py --root .
check-docs: 203 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-kld-harness-exists-and-selftests
check-docs: ok
exit=0
```

## Not done, and why

- **No f16-vs-q8_0 logit capture.** This turn adds the instrument and its proof; producing the two JSONL files needs the
  server up with `-t 1`, a fixed prompt and both KV types, which is a run (`kind: none` on this row). The harness is
  ready for it, and the file format is documented in the module docstring so a capture script has one shape to emit.
- **No truncation mode.** The reader requires the full distribution, because a top-k file cannot support an exact KLD and
  renormalising a truncated vector changes the number while looking like one. A capture that only stores top-k should be
  recorded as such, not quietly renormalised.

## What is now fragile

`NORM_TOL = 1e-6` is a float32-shaped tolerance: a capture that writes log-probs rounded to four decimals will be refused
as "not normalised". That is deliberate - it is the check that catches two unnormalised logit files being compared - but a
future capture path that rounds must either store enough digits or the tolerance must be justified in its own note.
