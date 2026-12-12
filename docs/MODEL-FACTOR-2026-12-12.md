# What the codex speed advantage actually is (2026-12-12)

Question: codex finished 2-3x faster than omp in every round. Both call DeepSeek, so what carries the gap?

## Both are DeepSeek, at different tiers

- `omp` with the swap flags reports in its own usage event: `"provider": "deepseek", "model": "deepseek-v4-pro"`.
  `C:/Users/kevin/.omp/agent/config.yml` names that role `slow`.
- `codex` goes through the local router `http://127.0.0.1:4202/v1/responses`, and its own HTTP 402 named the model:
  **DeepSeek V4 Flash**.

So every earlier round compared **pro against flash** - two model tiers plus two agent loops - and my seat inherited the
tier from each arm's configuration without recording it. That is a confound, not a finding.

## The controlled measurement: one harness, two models, one task

`decide-the-threshold`, omp on both arms, two reps each:

| arm | model | passed | mean seconds | tokens/run | $/run |
|---|---|---|---:|---:|---:|
| omp-pro | `deepseek/deepseek-v4-pro` | **2/2** | **187.2** | 441,450 | 0.0919 |
| omp-flash | `deepseek/deepseek-flash` | **2/2** | **68.5** | 421,821 | 0.0789 |

**2.73x from the model alone, with the token count unchanged** (441k vs 422k). Codex's advantage over omp was
2.06-3.05x. The speed benefit is the model tier, not the harness loop.

## What the same measurement says about the other two differences

1. **Token inflation is the harness, not the model.** omp spends ~420-440k tokens per run at both tiers. codex spends
   0.7-4.9M per run. A tier change did not move omp's token volume at all, so codex's volume comes from its loop
   (context re-sent per turn, more turns), not from the cheaper model.
2. **The rubric failures are not the model either.** omp-flash passed `decide-the-threshold` **2/2** - the task codex
   failed 3/3. Flash can satisfy that rubric inside omp's loop; codex's 0/3 is a difference in how its run is scoped and
   prompted (it never emitted the required `Recommendation:` line, and it cited paths that do not exist), not a weaker
   model.

## The seat change this forced

`parse_usage` now records the model each arm reported, so no future round can compare two tiers and call it a harness
difference without that being visible in the row. The right next step for capability claims is a **matched-model pair**
(flash against flash, or pro against pro); until then, the only trustworthy capability statement is the within-harness
one above.

Caveat: codex's tier is read from its own error text and a router that now refuses unauthenticated callers, not from a
recorded per-row model; and n=2 on the controlled test, so the 2.73x is a direction with a wide interval, not a point
estimate.
