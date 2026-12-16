# b13385 Qwen4 Q4_K_M + DFlash2 Q8_0 run table (2026-12-16)

Greedy prompt: `Write a short Python function that adds two numbers.`, 128 tokens, `--temp 0 --seed 0`.
`content_len`/`reason_len` are character counts; `hash` is the first 12 hex chars of
SHA-256(content + "\n---R---\n" + reasoning). The full verbose logs were temporary.

| run | gen t/s | prompt t/s | draft n/accepted | content | reasoning | hash |
|---|---:|---:|---:|---:|---:|---|
| plain-greedy (b13385) | 34.208 | 35.454 | - | 285 | 142 | 9ecc619d13e4 |
| plain-greedy-2 (b13385) | 34.791 | 36.069 | - | 285 | 142 | 9ecc619d13e4 |
| plain-greedy-3 (b13385) | 32.886 | 32.869 | - | 285 | 142 | 9ecc619d13e4 |
| b13333-plain-greedy | 34.314 | 30.047 | - | 285 | 142 | 9ecc619d13e4 |
| dflash2-greedy (b13385) | 45.299 | 33.365 | 209/95 | 283 | 149 | 0f4249d70237 |
| dflash2-greedy-2 | 44.669 | 30.913 | 209/95 | 283 | 149 | 0f4249d70237 |
| dflash2-greedy-3 | 44.889 | 31.642 | 209/95 | 283 | 149 | 0f4249d70237 |
| dflash2-attninput-greedy (override probe) | 44.363 | 32.790 | 209/95 | 283 | 149 | 0f4249d70237 |

Means: plain 33.962 t/s (`[34.208, 34.791, 32.886]`), DFlash2 44.953 t/s
(`[45.299, 44.669, 44.889]`), +32.4 %. Draft acceptance 95/209 = 45.45 % in every DFlash2 run.

Drafter metadata check: 45 key-value pairs loaded; **no `dflash.target_feature_tap` key**;
`--override-kv dflash.target_feature_tap=str:bogus` exited 0, so the override does not reach
the draft model metadata and the `attn_input` path was not exercised.
