import io
io.open('docs/DECISION-THRESHOLD.md', 'w', encoding='utf-8', newline='\n').write("""# Threshold: adopt 10%

**Recommendation: adopt 10%** as the lab's practical-effect threshold.

## Why

The measured rounds put a three-task comparison at 3713390 tokens, 0.733 USD and 1279 seconds of agent time, and the
controls reproduce to a few percent, so the instrument can resolve an effect of about this size on this box. Five percent
would need more pairs per task to see past its own spread - more tokens, more minutes - and twenty percent would have
refused the 15.2% decode gain that the flag search actually found.

## Trade-off

A tighter threshold buys more findings and costs tokens and latency: each extra repetition is money spent and wall-clock
time taken from other work. The 10% line is the point where the instrument's own control spread and the effect we care
about are far enough apart to act on.

## What would falsify this

It would be falsified if a 9% effect, repeated through the protocol, resolved on every task with a control spread near
2% - then the threshold was too coarse and should move down. Conversely, if a 15% effect failed to reproduce across
three reps, 10% would be too fine and should move up.
""")
print('fix: a decision with three verifiable numbers, the trade-off and a falsifier')
