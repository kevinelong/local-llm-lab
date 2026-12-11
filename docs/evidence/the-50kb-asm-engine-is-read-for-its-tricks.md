# the-50kb-asm-engine-is-read-for-its-tricks

Row: `the-50kb-asm-engine-is-read-for-its-tricks` (origin market, 2026-12-10 Watch Later sweep). Reading only: one shallow
clone into `C:\Users\kevin\tmp\llm.asm`, `git rev-parse`, and reading files. Nothing was built, flashed, or run.

- Repository: **https://github.com/alesha-pro/llm.asm** (`alesha-pro/llm.asm`, MIT, 7,015 stars at the reading)
- Commit read: **`9f40f010825c416250515f2ec0c982c2965045e0` (short `9f40f01`)**, 2026-12-10 20:46:27 +0300,
  *"build: macOS os-run acceleration, ld.lld lookup and grub-mkstandalone fallback (#209)"*
- Video: *Someone Wrote an OS That Only Runs an LLM - in 50KB!!! (llm.asm)* - `OPjbqDwxKBU`
  (https://www.youtube.com/watch?v=OPjbqDwxKBU). The video's own numbers (Qwen3-0.6B, a 50 KB OS, "about a 10 % speed up")
  describe the **small** demo; the repository's flagship at this commit is a different thing - see T3.

## Three techniques, and whether each transfers to this box

### T1. Hand-assembled SM86 SASS for quantised GEMV - **does not apply** as code

`README.md:37` - *"26,641 custom 128-bit Ampere SASS instruction slots with 0 scheduler violations across DP4A quantized
GEMV, HMMA/IMMA Tensor Core prefill, Gated DeltaNet recurrence, split-K attention, and MoE kernels"*. The kernels are in
`00-engine/kernels/sm86/`; the integer-dot path is documented and used at
`00-engine/kernels/sm86/dense/q4k/kernels_q4k_dp4a_sm86.asm:2` (*"Low-Power High-Bandwidth INT8 dp4a
(IDP.4A.S8.S8)"*) with the Q4_K GEMV shapes at `:17-18` (*1-warp/row* and *4-warp/row* two-stage ping-pong).

**Why it does not apply:** the bytes are **SM86** (Ampere). This box's card is an **RTX 5070, compute capability 12.0
(sm_120)** - the 12-05 pack run's own log prints `compute capability 12.0`; SASS is not portable across major
architectures, so these kernels cannot run here at all, and re-assembling them for sm_120 is a compiler project, not a
trick. **What is transferable is the question, not the code:** does our engine's quantised GEMV use the same integer-dot
instruction on sm_120? That is a source question and no llama.cpp checkout is on this machine (checked: only binaries under
`ai_bench/*/runtime/` and `ai_bench/llamacpp/`), so it is recorded here as unopened, not answered.

### T2. A model split into a streamed side table - **does not apply** to our substrate

`README.md:38` and `:74` - the flagship streams **Qwen4-35B-A3B** as `UD-IQ4_XS` plus an **11 GiB PLE N-gram table** read
through `EFI_BLOCK_IO_PROTOCOL`, with MTP `blk.40` and 4-stream Hyper-Connections, a **65,536-token FP16 KV cache** inside
**22,398 / 24,576 MiB** on one RTX 3090.

**Why it does not apply:** there is no block-I/O or UEFI path in anything we run (Windows, llama.cpp, CUDA backend), and an
11 GiB side table cannot sit beside a 35B pack on a **12 GB** card - our measured pack is 21.78 GiB of IQ2_XXS spread
across VRAM and CPU experts. The *idea* worth keeping is that the table is a **data layout** choice (a per-token lookup
that is cheaper than the layers it replaces), which belongs to our offload rows as a question, not as a technique to port.

### T3. The comparison method, and where "10 %" comes from - **applies** as a method only

`00-engine/kernels/sm86/qwen35-moe/README.md:15` - *"On one RTX 3090 the 35B model averaged 5,609.52 tok/s at pp512 and
224.55 tok/s at tg64, compared with 5,111 and 154 tok/s for the pinned CUDA build."* That is **+9.75 % at pp512** and
**+45.8 % at tg64**: the video's "about 10 %" is the prefill half of this table, not a decode claim, and not the 50 KB demo.

**What applies:** the *shape* of the measurement - two numbers, prefill and decode, against a **pinned** engine on the same
card - which is the method this lab already uses (`llama-bench`, b12994 for the 12 GB pack row). **What does not apply:**
the numbers themselves, because the substrate is different (sm_86 and 24 GB against our sm_120 and 12 GB) and the model is a
different quantisation of the same family (`UD-IQ4_XS` there, `UD-IQ2_XXS` here).

## What is worth keeping from the reading

1. **One question for an existing row:** whether the sm_120 GEMV path in our build uses dp4a or the tensor-core path, and at
   which quantisation the choice flips - a source question, answerable when a llama.cpp checkout exists here.
2. **One measurement shape to copy:** prefill and decode reported together against a pinned baseline, which T3 does and a
   single "tok/s" number does not.
3. **Nothing to install:** the engine is a bare-metal UEFI image for Ampere; it cannot boot this workstation's GPU, so the
   row ends here rather than becoming a benchmark.
