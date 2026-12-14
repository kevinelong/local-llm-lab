# the-loop-file-shape-is-measured-not-assumed

Row: `the-loop-file-shape-is-measured-not-assumed` (origin market, 2026-12-10 Watch Later sweep).
Measured **2026-12-11**, one inference workload at a time, gates checked before loading.

## What the row said when it was blocked, and what unblocked it

Blocked 2026-12-10 for three measured reasons: the "looped Qwen 4 35B A3B" on Hugging Face is the **stock
`ggml-org` GGUF plus a llama.cpp patch** (so looping is an engine feature, not a pack), there was **no CUDA
toolkit** on this box (`nvcc` absent on Windows and in WSL), and the verified 21.78 GiB pack was no longer on
disk. On 2026-12-11:

- **CUDA Toolkit 13.5.1** installed (`winget Nvidia.CUDA`), `nvcc` 13.5.79, **CMake 4.4.4**, and the VS 2022
  BuildTools toolset (MSVC 14.44) that was already present.
- **llama.cpp `59b716523f1ba73be12a9f0f51eb4c072b7fa523`** fetched (the commit `llama-qwen4-loop.patch`
  names), the patch **applies cleanly** (3 files: `src/llama-model.cpp`, `src/llama-model.h`,
  `src/models/qwen4exp.cpp`), and the tree builds with `-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=120`.
- **Pack**: `ggml-org/Qwen4-35B-A3B-GGUF` revision **`a13293c9`**, **Q4_K_M**, 3 shards, **30.63 GiB**,
  to `D:\models\Qwen4-35B-A3B-Q4_K_M`. All three sha256 match the published hashes
  (`3541f3a4…`, `5adee87d…`, `70d8ede7…`) and `check-packs.ps1` reports **PASS 3/3** (tensor-end ==
  file-size, `padding=0`; shards 2-3 warn `no-chat-template`, correct for non-first shards).

The patch's shape, read from the diff rather than guessed: `QWEN4_LOOP_PASSES` is `1|2|3`; the loop **replays
layers 20-23** (4 of 40) with **independent cache addresses**, refuses an MTP layer (`n_layer_nextn != 0`)
and refuses PLE input on those four layers. That is why the unsloth IQ2_XXS pack (which carries `blk.40`)
is the wrong pack for this row and the stock ggml-org one is the right one.

## The measurement

Command per arm (identical placement, only the env var changes):

```
set QWEN4_LOOP_PASSES=<1|2|3>
llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf ^
  -ngl 99 -ncmoe 40 -p 512,0 -n 0,128 -r 3 -fa on
```

Engine: built from `59b7165` + the loop patch, CUDA 13.5.79, `sm_120` (RTX 5070, 12,199 MiB).
Placement: `-ngl 99 -ncmoe 40` - experts on the CPU, which is what a 30.63 GiB pack needs on a 12 GB card.
Gates at the run: **free physical 33.1 GiB** (floor 9), **commit headroom 31.6 GiB** (floor 8).

| passes | tg128, forward order | tg128, reverse order | pp512, forward | pp512, reverse |
|---|---|---|---|---|
| 1 | 34.12 ± 3.29 | **35.10 ± 0.23** | 381.33 ± 34.21 | 344.44 ± 76.44 |
| 2 | 31.50 ± 2.47 | **31.67 ± 1.49** | 611.26 ± 60.31 | 506.12 ± 36.51 |
| 3 | 29.70 ± 2.65 | **27.35 ± 2.80** | 556.44 ± 59.56 | 542.97 ± 27.91 |

The two orders were run because the first arm alone pays the 30.6 GiB read from D:; the reverse order makes
the loop-free arm last and warm, and it is still the fastest decode — so the decode shape is not a cache
artefact.

## Findings

1. **The loop costs 13-22 % decode here, not the claimed 39 %.** Warm-side ratios: 3 passes / 1 pass =
   **0.779**; 2 / 1 = 0.902. Forward: 0.871 and 0.923. The video's 90 -> 55 tok/s is a 0.61 ratio, which this
   substrate does not show. The honest statement: **the direction is right (more passes, less throughput),
   the magnitude in the claim is not reproduced on a 12 GB card with experts on the CPU.**
2. **Prefill gets *faster* with more passes (pp512: 344 -> 506 -> 543, warm), and that is not cache.** The
   reverse-order run makes arm 1 last and warm and it is still the slowest; the ordering holds in both
   directions. Hypothesis, not yet a finding: the four replayed layers reuse the same expert tensors, so a
   second and third pass over them keeps those tensors' traffic local instead of cycling a broader working
   set through the CPU. It is the one number here worth a follow-up; it is recorded as an open question.
3. **Absolute throughput is placement-bound, and that is why the claim's numbers cannot be compared to
   ours.** With `-ncmoe 40` the dense/attention path is on a 12 GB card and the experts are on the CPU; the
   video implies a 24 GB-class GPU with far more on-device work. Our 34-35 tok/s at one pass is faster than
   this lab's gpt-oss hybrid entry (**20.07**), and slower than Bonsai 27B (**64.80**), but neither is
   like-for-like: different model, different pack, different placement. The comparison table above is the
   deliverable, not a league position.

## What is now on disk, and the one cost of this row

`D:` holds the 30.63 GiB pack plus 11 MB residual: **4.7 GB free on a 954 GB drive (100 % used)**. The
download was made inside the rule (the space was checked first: 36 GB free for 30.6 GB), but the drive is
now full enough that the next model decision has to start with an eviction, not a download. The build tree
(`C:\Users\kevin\tmp\llama-loop`, ~5 GB) and its CUDA toolchain are on `C:`, by design.

## Repeat

The commands above are the whole method. The evidence file and the row's note record the commit, the pack
revision, the three sha256s and the flags, so the four numbers can be re-taken from scratch rather than
trusted.

## 2026-12-14: the 12-11 numbers were a broken partial expert copy - NaN, fixed, re-measured

The 12-11 runs above were taken before the loop's output was checked for NaN. On 2026-12-14, with the fixed
build (`56041b26d4` on `qwen4-loop`, private repo `kevinelong/llama-loop`; CUDA 13.5, arch 1200, same Q4_K_M
pack and hashes):

- **The 12-11 "prefill gets faster with more passes" finding was the bug, not a property of the loop.**
  `llama_context::sched_copy_experts` copies only the selected experts of a host MoE weight into one shared
  device copy and caches the selection; looped layers alias the source layer's weight tensors, so a second
  pass reused the copy with a different expert set. First NaN at `ffn_moe_gate-40`; `--device none` and
  `--no-op-offload` were finite. Fix: qwen4exp loop models return false from `sched_copy_experts` like
  `LLM_ARCH_INKLING2_LOOP`. The anomaly disappeared: pp512 **419.36 -> 305.51 -> 306.12** t/s (n=2
  independent runs per arm, `-r 3` each), tg128 **41.95 -> 40.55 -> 36.91** t/s under the same flags.
- **Quality: finite now, worse with depth.** `llama-perplexity -c 512 -b 512 -ub 512` on the 56,188 B corpus:
  passes 1 = **3.2827 +/- 0.09165**, 2 = **3.4791 +/- 0.09972**, 3 = **3.8832 +/- 0.11541** (pre-fix passes
  2/3 were `-nan` on all 30 chunks). Three real prompts (sky explanation, bug-report triage, Python merge),
  greedy, one run each: all 9 answers complete/coherent and objective checks pass in all arms, but no
  quality gain over baseline.
- Write-up and artifacts: `results/llama-loop-qwen4-2026-12-14.md` ("NaN fix" and "Real-prompt quality
  comparison" sections), `results/llama-loop-qwen4-fixed-bench-20261214.jsonl`,
  `results/llama-loop-qwen4-fix-perp-p{1,2,3}.out`, `results/llama-loop-qwen4-qual2-*.out`.
