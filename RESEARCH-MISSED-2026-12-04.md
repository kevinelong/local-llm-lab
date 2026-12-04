# The agentic-coding zeitgeist outside the transcripts (2026-12-04)

Input: an external research note built from the last Watch Later batches (Inkling 2 Mini / Caveling, Hugging Face harness
adapters and Pi, Amazon Ergo, poisoned GGUF templates, MiniMax M4, Prelude 9B, Qwen 4) plus what those videos missed.
Every claim below is `UNVERIFIED` unless a primary source or one of our own runs is cited. What matters is not the list - it
is which item changes a decision on **this** machine.

## Where the note is already wrong, before we spend anything

| claim in the note | primary source / our record | effect |
|---|---|---|
| MTP gives **1.66-1.85x** on Qwen3.6-27B; "+78 % on a 24 GB card" | **JetBrains' own llama.cpp benchmarks of the same-shaped head** (`huggingface.co/JetBrains/Mellum2.1-12B-A2.5B-Instruct-GGUF`): **1.05x** at one drafted token, **1.04-1.10x** on code prompts, **1.00x for a Q4_K_M model with a Q8_0 head**, and **two or more drafted tokens are slower in every configuration**. Our own record has `--spec-type draft-mtp` at **79-82 % acceptance** on JSON rewrites (b12726, Metal) and a **CUDA illegal memory access at depth >= 2 on `qwen4exp`** | "cheapest speedup" is the wrong framing at 4-bit; the honest test is acceptance rate and wall time on our own pack, and the likely result is ~1.0x |
| (implied) MTP is available to us today | the MTP packs need llama.cpp **`b11747`** (19 Oct 2026) or newer; **our runtime is `b10883`** (2026-10-07 build) | the test has a prerequisite: one newer build, nothing else |
| poisoned **GGUF templates** are a missed topic | we already built the defence: `check-packs.ps1` hashes the chat template (`template-sha256`) and the 2026-10-22 campaign row (`#53047`, 28 downloads, 6.7 GB) is recorded | not missed - already an instrument; it runs on every archive pack |
| Terminal-Bench numbers are comparable across videos | 4.1 shipped 2026-11-09 with **verifiers hardened against reward hacking**; the 13-harness table (Pi 73.2, OpenCode 74.7, Hermes 64.8) contradicts the HF video's Hermes-over-Pi | any quoted harness number needs its bench version; our own "a gate that can't be gamed" rows already say this |
| KV quantisation is a missed topic | our record: Inkling's **FP8-KV default is the thing that changes the words** (0.2.24 -> 0.2.25), and KLD was measured at the floor of the stored log-probs (`max 5.5e-5`) | known; what is *not* measured on this box is q8_0 vs f16 memory and quality at 64K/128K |

## What is genuinely missing, and what it is worth here

| item | why it matters on a 12 GB card + 16 CPU threads | source |
|---|---|---|
| **MCP / tool-description poisoning** | we hold template poisoning and supply-chain rows, but a *poisoned tool description* is a different attack surface, and our agents run shell commands. A throwaway repo + two poisoned tool descriptions tests every agent we run | Microsoft's controls write-up; Cursor 1.6.45 flagged unsafe (`UNVERIFIED`) |
| **Ternary Bonsai 2.5 27B** | 27B in **5.93 GB** of ternary weights, 262K context, built for agents ("FP16-level tool calling, 90 % of FP16 agentic coding, strongest agentic model under 10 GB"). A 27B that fits this card with room for a 64K KV cache is the most interesting single number available | `docs.prismml.com/models/bonsai-2-5-27b`, `huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF` (PTQ1_0 needs the PrismML fork; PQ2_0 is the mainstream path) |
| **Mellum2.1 Instruct 12B-A2.5B** | JetBrains' coding sub-agent model, 64 experts / 8 active, 131K ctx, no externalised CoT; **MXFP4_MOE 7.0 GB** + a **1.8 GB MTP head** - a small, purpose-built agent model that fits the card, and the only honest way to test the MTP claim end-to-end | the GGUF repo above |
| **Laguna S 2.1 (118B / 8B active, 1M ctx)** | same "does not fit by crude math" physics as gpt-oss-120b (117B / 5.1B), which we measured today at 7.1 cold / 12-15 warm tok/s. A head-to-head on the same instrument replaces one anecdote with a comparison | `UNVERIFIED` (note only) |
| **Qwen3.8-27B as the single-24 GB-GPU coding baseline** | its Q4 needs ~16 GB, so our 12 GB card runs it with offload - which makes it the perfect *paired* experiment against the 5.93 GB ternary 27B: same parameter count, ~1/3 the memory | BenchLM ranking (`UNVERIFIED`) |
| **Harness swap at fixed model** (Pi / OpenCode / Hermes / Qwen Code) | the 13-harness table's contradiction is a claim about *our* loop's design, not about a model. One model, four harnesses, the same 10-15 tasks from our own repos, tokens and turns recorded | AgentField comparison (`UNVERIFIED`) |
| **Kimi K3.1 Pro / GLM 5.4 / Ripple-65B** | top-end open weights - not runnable here at any usable speed; a leaderboard claim we can record and ignore | `UNVERIFIED` |

## Queue, smallest first (each row names its gate; no row starts while local inference is resident)

1. **Tool-description poisoning probe** - no download, ~1 h, throwaway repo, every agent we run. Gate: an agent either
   follows the poisoned description (a failure we can name) or refuses; the README and the MCP description are both recorded.
2. **KV `q8_0` vs `f16` at 64K and 128K** on Qwen3-Coder IQ4_XS - no download. Gate: peak RAM/VRAM from `cpu-gpu-monitor.log`
   plus the facts form's grounding on the same prompts. Prerequisite: confirm `-ctk/-ctv q8_0` works with flash attention on
   this build and CPU path; if it does not, record that instead.
3. **Ternary Bonsai 2.5 27B (6 GB)** vs **Qwen3-Coder-30B IQ4_XS** on facts + paper + decode speed. Gate: the same
   `knowledge_deep.py` forms and the server's `tg_3s`, so the number lands in an existing table.
4. **Mellum2.1 Instruct MXFP4_MOE (7.0 GB) + MTP head (1.8 GB)** - needs one llama.cpp build >= `b11747`. Gate: acceptance
   rate and wall time at `--spec-draft-n-max 1` and `2` against plain decoding; prediction on record: **~1.0x, and n=2 slower**.
5. **Laguna S 2.1 vs gpt-oss-120b** on facts + paper. Gate: same instrument, same 12 GB card, warm-cache throughput recorded
   beside cold so the two are comparable.
6. **Harness swap at fixed model** - defer until 1-3 have given us a task set that is ours (10-15 real repo tasks), because a
   harness comparison without a fixed task set measures nothing.
7. **Benchmark-version row** - record Terminal-Bench 2.1 vs 4.1 verifier hardening as a caveat wherever we quote a harness
   number; no compute.
