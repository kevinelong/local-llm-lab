# ncmoe 32 vs 40, through the repeat protocol (2026-12-11)

Question: the flags row found `-ncmoe 32` faster than `-ncmoe 40` in a single grid cell (42.48 vs 26.00 tok/s) and then
a 1.14x median in an interleaved triple - a difference the same row called too small to trust from single cells. This
is the same question asked with `instruments/repeats_bench.py`, the numeric arm of the repeat protocol.

## Design (declared before the run)

- Baseline **A** = `-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16` (the habit).
- Candidate **B** = the same with `-ncmoe 32`.
- One discarded **warm-up**, then a **3-run control** of A (the void check), then **7 interleaved pairs** A,B,A,B...
- Per invocation: `llama-bench -p 0 -n 128 -r 3 -o jsonl`, tg128 parsed.
- Void rule: control spread > 5 % voids everything - no averaging a machine that disagrees with itself.
- Resolve rule: sign test p < 0.05 **and** 95 % CI excludes 0 **and** |effect| >= the declared 10 % practical
  threshold. Anything else is NOT RESOLVED.

The protocol's `-t 1` in `repeats.py` exists to make *model outputs* repeatable; a throughput probe must vary threads
and offload, so this arm keeps `-t 16` and enforces stability through the control instead. That substitution is the
one deliberate difference from the text-output protocol, and it is why the control is 3 runs, not 2.

## Attempt 1 - VOID, and what it taught

Two control runs of the *same* flags disagreed by **8.3 %** (18.23 vs 19.75 tok/s) and the tool voided before
comparing anything. The cause was the first invocation after idle paying clock ramp-up (Balanced power plan, GPU 23 W
idle). The fix is not a looser tolerance: it is a **discarded warm-up**, then a 3-run control so the spread is measured
rather than inferred from two samples. Attempt 1 is preserved as
`results/repeats-bench-ncmoe-32-vs-40-2026-12-11-attempt1-void.jsonl`.

## Attempt 2 - the run

Control (A, 3 runs): **19.41, 19.19, 19.22** tok/s - spread 1.2 %, so the machine was stable enough to ask.

| pair | A `-ncmoe 40` | B `-ncmoe 32` | difference |
|---|---|---|---|
| 1 | 19.26 | 21.44 | +2.18 |
| 2 | 18.54 | 21.61 | +3.07 |
| 3 | 16.49 | 20.58 | +4.09 |
| 4 | 17.41 | 21.99 | +4.58 |
| 5 | 18.05 | 19.49 | +1.44 |
| 6 | 17.89 | 22.31 | +4.42 |
| 7 | 19.34 | 22.36 | +3.02 |
| **mean** | **18.14** | **21.40** | **+3.26** |

**Verdict: RESOLVED.** Sign test **p = 0.0156** (B won **7/7**), paired 95 % CI **+2.17 .. +4.35** tok/s, effect
**+18.0 %** against a declared 10 % threshold. The pair-level SE is 0.45 tok/s.

## What it changes

1. **`-ncmoe 32` is the better default for this pack on this card** - about **+18 % decode**, not the 1.14x the
   noise-limited triple suggested, and not the 1.63x a single cell once showed. The honest number is the paired one.
2. **The earlier "±20 % per cell" is a warm-up artefact more than a machine property.** With a discarded warm-up the
   control repeats to 1.2 %, so a *paired* design can now separate differences well under 20 % - the limit is the
   control, not the card.
3. **A VOID is a result**: attempt 1 documents that the naive first-invocation control fails, which is why the tool
   now discards a warm-up and uses three control runs. That change is in the tool, not in a footnote.

## Context, so the numbers carry their machine

Windows power plan **Balanced**; GPU at **23.67 W** idle, 41 C; **2,615 MiB** of VRAM held by other processes
(Edge WebView2, DWM) during the run; free physical 32.09 GiB, commit available 24.83 GiB. The *difference* is robust
against that background (7/7 pairs), but the absolute tok/s are of this machine in this state, not a clean-room card.
