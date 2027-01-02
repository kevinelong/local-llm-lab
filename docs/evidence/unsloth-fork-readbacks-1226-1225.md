# Evidence: unsloth-fork-readbacks-1226-1225

Date: 2027-01-02. Task: `unsloth-fork-readbacks-1226-1225`.
Source: `NEWS-2027-01-02b.md` section 15 shortlist item 3.

Readback/edit only: **no fork build was run in this row** - nothing was built,
downloaded, loaded or inferred; the fork build and two short runs are recorded
below as gated on sanction. Both PRs were re-read live on GitHub at claim time
(2027-01-02T16:0xZ UTC, `gh api repos/unslothai/llama.cpp/pulls/1226` and
`/pulls/1225`, plus issue and review comments), because the scan's summary is not
the source.

## Claim-time refresh (live API, 2027-01-02T16:0xZ UTC)

Repository **`unslothai/llama.cpp`** - an AGPLv3 fork of llama.cpp, fork-only:
neither PR is upstream, and a number from them cannot be claimed as a llama.cpp
upstream result.

| | **#1226** | **#1225** |
|---|---|---|
| title | `cuda : Qwen4 answers closer to the full model at the same speed, its gates keep their activations in F16 (GGML_CUDA_SRC1_F16=0 and GGML_CPU_SRC1_F16=0 turn it off)` | `ggml-cpu : faster AVX2 and AVX-512 kernels for experts in RAM, prompts with Q4_K experts are read up to 3 times as fast per core (GGML_CPU_DOT_ROWS=0 turns the new kernels off)` |
| author / created | danielhanchen, 2027-01-02T10:39:57Z | danielhanchen, 2027-01-02T10:39:54Z |
| state | **open**, `merged: false`, `draft: false`, `mergeable_state: unstable` | **open**, `merged: false`, `draft: false`, `mergeable_state: unstable` |
| head commit | `eb281433431a9cd6ada917153c3f790eb7b60563` (branch `pin-set10-qwen4gates`) | `df6cf77a2d21c9029c1edd578439f99277ae384e` (branch `pin-set10-x86rows`) |
| base branch | `pin-set10-x86rows` (a fork pin branch, not main) | `pin-set10-mmidbf16` (a fork pin branch, not main) |
| size / updated | 17 files, +1268/-153, 11 commits, updated 2027-01-02T12:26:25Z | 9 files, +1136/-23, 9 commits, updated 2027-01-02T13:07:03Z |
| review | Codex bot review at `d8a28b5`, no findings reported | Codex bot reviews at `f607874` and `df6cf77`, no findings reported |

Both are the middle/last parts of a three-PR series from the author's own fork
(`danielhanchen/llama.cpp#12`) and both bodies state the changes are licensed
AGPL-3.0-only while llama.cpp files keep MIT.

## #1226 - Qwen4 gate activations in F16 (KLD -3.2 % .. -14.9 %)

Mechanism from the PR body: Qwen4 35B mixes four streams per layer and weights
them with small gate tensors (`hc_attn_up`, `hc_ffn_up`). Where those tensors
are quantised, llama.cpp also rounded the activations going into them to 8 bits;
the model now asks for **F16** activations there, and new NVIDIA kernels fuse
the gate and the mix into one step so the cost is claimed zero.

Vendor-claimed KLD against the BF16 model (lower is better; NOT measured here):

| File and text | Before | After | Change |
|---|---:|---:|---:|
| UD-Q4_K_XL, 32,768 tokens | 0.04408 | 0.04238 | -3.9 % |
| UD-Q4_K_XL, 12,288 tokens in steps of 8 | 0.04133 | 0.03999 | -3.2 % |
| UD-Q4_K_XL, 8,192 tokens one by one | 0.04311 | 0.04032 | -6.5 % |
| UD-IQ4_XS, 32,768 tokens | 0.01525 | 0.01470 | -3.7 % |
| UD-Q6_K_XL, 32,768 tokens | 0.00708 | 0.00603 | -14.9 % |

So the predicted KLD band on our pack family is **-3 to -15 % (3-15 %)** on
quantised gates. Author's own caveats, carried with the claim: the three
UD-Q4_K_XL rows use different amounts of text (compare only within a row); the
last two rows come from another set of texts; the middle two rows are short and
their differences are smaller than the uncertainty of a single value (0.0015 to
0.0026); top-1 agreement moved 91.4 -> 91.9 % in the first row and went down in
the two short rows (92.7 -> 92.0 %, 92.5 -> 92.1 %).

Speed (their measurement): three starts in turned order, reading 2K/8K prompts
1.00x to 1.06x, writing 0.94x to 1.06x, one writing step 0.96x to 1.06x
(RTX 3090, RTX 5070 12 GB with experts in RAM, RTX 3060 12 GB, two CPU-only
Ryzen machines); no free-memory regression (RTX 3090 619 vs 533 MiB lowest).
Where it applies: NVIDIA RTX 20+ for steps up to 64 tokens, RTX 30+ for whole
prompts, CPU for steps up to 8 tokens; Vulkan only with `GGML_VK_SRC1_F16=1`
(off by default); ROCm/Apple keep the old path. **Switches:**
`GGML_CUDA_SRC1_F16=0` and `GGML_CPU_SRC1_F16=0` together bring the old rounding
back; `GGML_CUDA_HC_UP_FUSE=0` serialises the fused steps. Author-declared
"not measured": linking and running the CUDA part under Windows, more than two
chats at once, cards older than RTX 20.

## #1225 - AVX2/AVX-512 kernels for experts in RAM (Q4_K prompt up to 3x per core, bit-identical)

Mechanism from the PR body: two changes for x86-computed layers/experts, claimed
**bit-identical** ("Every result has the same bits as before"; "The same words
as before in every run with one chat").

1. One token per step had every weight row arranging the same activations
   again. New kernels arrange them once and run over many rows for **IQ4_XS,
   Q4_K, Q5_K, IQ3_S, IQ3_XXS, IQ2_XS, IQ2_XXS** on **AVX2, AVX-VNNI and
   AVX-512**, with the weights staying as stored in the file (no second copy in
   RAM). **The experts the processor computes beside an NVIDIA card
   (`LLAMA_MOE_CPU_MISS=1`) use them as well.**
2. Prompts with Q4_K experts: the grouped-token prompt kernel that was present
   but off by default is now **on, from 4 tokens per expert**.

Per-core speed, one token, billion weights/s before -> after (Core Ultra 7
270K Plus large core / same small core / Ryzen 9 7945HX / Ryzen 5 3600):
Q4_K not rearranged 59.8->73.2 / 30.2->34.1 / 56->67 / 34.6->40.5;
Q4_K rearranged 256 tokens **65->153 / not measured / 65->205 (3.15x) / 38->67**;
IQ4_XS 44.0->67.7 / 21.2->27.6 / 37->54 / 23.2->33.9; IQ3_S 13.9->25.2 /
8.3->12.5 / 14->32 / 6.5->10.7; Q5_K and IQ2_XS/IQ2_XXS also listed. MSVC
(processor library of the NVIDIA Windows packages), one core Zen 5 server,
Q4_K rearranged 256 tokens: **1.44x AVX2, 3.15x AVX-512**; clang 22.1.8 AVX2:
1.97x. Headline claim: **up to 3x per-core prompt** on Q4_K experts. Whole
model gains are smaller (Xeon 6975P-C AVX-512 UD-Q4_K_S prompt +11.9 % /
+10.0 % at 8 / 16 threads; EPYC 9R14 +10.3 % / +5.7 %); on the three home
computers and an RTX 3090 with experts beside a card or without one, "no gain"
(0.99-1.06x reading/writing; Core Ultra noisy 0.93-1.07). **Switches:**
`GGML_CPU_DOT_ROWS=0` turns the new kernels off, and
`GGML_CPU_REPACK_MMID_Q4K_EXACT=0` reverses the repack change. Author-declared
"not measured": pre-12th-gen Intel, 12th-14th-gen Intel themselves, clang
AVX-512 on Windows, whole-model speed on Windows.

## Instrument a sanctioned run would use (recorded, not run)

- **#1226 KLD pair.** `instruments/kld_compare.py` (selftest `ok`, five named
  refusals, run 2027-01-02) is the comparison tool; the staged
  `D:/models/Qwen4-35B-A3B-Q4_K_M/` pack (ggml-org Qwen4-35B-A3B Q4_K_M, 3
  shards, 30.63 GiB; shard 1 `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c`)
  is already on disk. The VCS-style instrument is a teacher-forced KLD over the
  same tokens (`llama-perplexity --kl-divergence-base`, or the lab's JSONL
  `logp` pair) on the fork build: default vs
  `GGML_CUDA_SRC1_F16=0 GGML_CPU_SRC1_F16=0`, with a BF16-gold or stock-b131...
  reference on the same tokens. Our pack is Q4_K_M (quantised gates, the path
  in question), not the author's UD-Q4_K_XL; a difference claim names the pack
  sha and both switch values.
- **#1225 CPU-expert arm.** The existing `llama-bench -ngl 99 -ncmoe 40 -fa on
  -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3` arm on the same staged pack (and a
  `-cpu-moe` arm, or `LLAMA_MOE_CPU_MISS=1` beside the RTX 5070, for the
  CPU-computed experts case): default vs `GGML_CPU_DOT_ROWS=0`, with a greedy
  output/logit identity check for the bit-identical claim. Staged build dir
  `C:/Users/kevin/ai_bench/staged-llamacpp-b13876/bin` exists (stock build, does
  not carry either kernel).

## Gated on sanction

The fork build and two short runs (~20 min total) are **gated on sanction** and
were not run here. The follow-up row is
`docs/rows/unsloth-fork-1226-1225-build-and-two-runs.json` (status pending,
origin worker): build the fork at `eb281433431a9cd6ada917153c3f790eb7b60563`
(#1226, base `pin-set10-x86rows`) and `df6cf77a2d21c9029c1edd578439f99277ae384e`
(#1225, base `pin-set10-mmidbf16`) - two bases, so either two builds or one
merge branch - then the two short runs with the switch values above. Resource
gates stay as usual (>= 9 GiB free physical, >= 8 GiB commit headroom, one
inference workload at a time, WSL stopped); every number names the fork commit
and the switches.

## What changed

- `DECLARATION-TEMPLATE.md` section 6 gains two fields,
  `unsloth_fork_qwen4_gate_f16` and `unsloth_fork_cpu_dot_rows`; section 11
  gains their copy-paste lines; section 12 gains the fork boundary row; the
  provenance paragraph gains the 2027-01-02 entry.
- `tools/gate-unsloth-fork-1226-1225.py` was already in the tree from the queue
  commit and was not modified.

## Check run after the last edit

```
$ python tools/gate-unsloth-fork-1226-1225.py
gate: OK - unslothai/llama.cpp #1226/#1225 readback recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 372 markdown file(s) under C:\Users\kevin\local-llm-lab-work\unsloth-fork-readbacks-1226-1225
check-docs: 76 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) the gate exited 1:
`gate: FAIL - docs/evidence/unsloth-fork-readbacks-1226-1225.md is missing`
and `check-docs` exited 0 (371 markdown, 75 rows). So the gate has been seen to
fail and pass; the check reads documents only, and no model was loaded and no
weight was downloaded for this task.
