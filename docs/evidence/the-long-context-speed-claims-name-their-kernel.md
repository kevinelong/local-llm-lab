# the-long-context-speed-claims-name-their-kernel

Row: `the-long-context-speed-claims-name-their-kernel` (origin market, 2026-12-10 Watch Later sweep). Reading only: no
clones, no GPU run, no inference. Sources are named by id and link, and every number on the *claimed* side is marked
UNVERIFIED because none of it was measured here.

## The claim, as the video and its comments make it

*Qwen 4 Just Got Up to 80 % Faster at Long Context on Your NVIDIA GPU (Free llama.cpp Update)* - `fzb3DEpmzL4`
(https://www.youtube.com/watch?v=fzb3DEpmzL4). The video title carries the 80 %; the transcript did not arrive (HTTP 429 on
the caption fetch), so the *mechanism* is taken from the comments and from the same day's news rather than from narration.

The comments are where the usable numbers are:

| number | source | what it implies |
|---|---|---|
| 87 tok/s at **128k** context, q8 KV, 1800 tok/s prefill, RTX 3060 12 GB, Q4_K_XL | comment, fzb3DEpmzL4 | a **q8_0 K/V cache** at long context on a 12 GB card - the exact shape of PR #33682 |
| 170 tok/s, 24 GB 7900 XTX, "context set very high" | comment, fzb3DEpmzL4 | AMD, so not the CUDA path under test |
| 249 tok/s on a 5070 Ti 16 GB "with basalt" | comment, fzb3DEpmzL4 | **a different engine** (basalt); must not be quoted as llama.cpp |
| "with sparse attention which is a massive sacrifice and totally voids the purpose of using a long context" | comment, fzb3DEpmzL4 | the trade-off the video does not price |
| 700 tok/s single stream at **262,144** context | *Qwen 4 35B at 700 Tokens a Second* - `Y_LugvAKQ-Y` (https://www.youtube.com/watch?v=Y_LugvAKQ-Y) | a second, larger claim from the same batch (UNVERIFIED) |

## The kernel and the build the 80 % refers to

Two llama.cpp PRs from the same window decide whether any of this is available on a given build:

| PR | merge commit | merged | the change | first build |
|---|---|---|---|---|
| **#33682** *CUDA: sparse flash attention decode for a q8_0 K/V cache* | `9b2d8001a` | **2026-12-07T17:48:37Z** | the sparse MMA kernel now also takes the **q8_0** K/V cache; index lists are computed before the f16 conversion and only the listed rows go through the `kv_rows` converter (our news proved this PR is the tree of **build b13077**, published 2026-12-08T15:26:17Z) | **b13077** |
| **#33007** *qwen4exp: attend to the QSA selection through K/V row lists* | `d521ac52` | **2026-12-10T09:02:47Z** | QSA attends through K/V **row lists**; the PR's own numbers are decode 107.7 -> 114.9 at 128k and prompt kernels 1330 -> 855 ms | the first build after 12-10 09:02 (the PR's numbers were taken **before** the merge - our own `NEWS-2026-12-10.md` §4 was written at 08:17, 45 minutes earlier) |

The 80 % belongs to the first: it is the **sparse attention** path for a **q8_0 K/V cache**, which is why the comment's
87 tok/s number is stated at q8 KV. It is Qwen-4/QSA-specific by construction - the sparse index lists come from the
selection the `qwen4exp` layers hand the kernel - so it is not a general "long context got 80 % faster".

**What it costs, from our own 2026-12-10 news:** the same pair of PRs made a **q8_0 K/V cache cost +64 MiB of CUDA compute
buffer** (first in **b13083**, after the allocator change #34030; 924.33 -> 988.33 MiB at `-ub 2048`), and there is an open
report of **OOM on Qwen4-35B-A3B** from it (#34308). Recorded here because a claim of "80 % faster" that omits the memory
cost is exactly the kind of number this row exists to attach to its substrate.

Still open at this reading: **#34075** (*CUDA: sparse flash attention decode for a q4_0 K/V cache*) - so the q4_0 half is
not in any build.

## Our build, and whether it carries it

| build on this machine | commit | where | carries #33682 (b13077)? | carries #33007 (12-10 09:02)? |
|---|---|---|---|---|
| **build b12994** | `c3e91d61a` | the 2026-12-05 pack run (`docs/evidence/a-35b-moe-on-this-card-is-measured.md:73,214`) | **no** - it predates 2026-12-08 | **no** |
| build 10883 | `91f6a6cf3` | `ai_bench/llamacpp` (the default binaries on PATH) | **no** | **no** |
| the installed-engine note (AGENTS.md) | 0.1.66 / measured b12611 | - | **no** | **no** |

**Verdict: our build does not carry it, by five builds and two merges.** To reproduce the claim here, the harness needs
**b13077 or newer** for the q8_0 sparse path (and anything after 12-10 09:02 for the row-lists follow-up), with the +64 MiB
compute-buffer cost and the open OOM report #34308 in front of it. A measurement without those two facts would be a number
about a different engine.

**What would make this row's claim true on this box:** a run of `llama-bench -fa 1 -p 0 -n 128 -ctk q8_0 -ctv q8_0` on a
build >= b13077, at a context length >= 128k, against the same run with a f16 K/V cache - the difference is the claim; the
compute-buffer delta is the price. That is a GPU row, not this reading row, and it is deliberately not started here: the
box has 12 GB and the 12 GB pack row is still open.

## Where the 249 tok/s comment does not belong

One commenter reports 249 tok/s on a 5070 Ti 16 GB - **with basalt**, a different engine. It is quoted in the sweep only as
an engine-comparison candidate, never as llama.cpp's number, because mixing the two is how an "80 %" becomes a "4x" in a
retelling.
