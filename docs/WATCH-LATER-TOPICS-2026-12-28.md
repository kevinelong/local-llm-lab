# Watch Later repoll — 2026-12-28

Checked the YouTube **Watch later** playlist through the agent-owned Playwright profile
(`harvest.py --lister browser`). The harvest that ran this morning (08:42) brought the manifest
from 88 to 130 videos; a further check at 11:45 found **12 newer items at the top** (the list
only showed 12 new of the first 12, 15 new of the first 20), and the harvest run at 12:00 added
10 more (manifest now 140, of which **52 have `first_seen` 2026-12-28**).

Some captions returned YouTube HTTP 429 on `en` during the 12:00 run; the title list is complete
and the comment threads for the fetched items are in
`%LOCALAPPDATA%\omp\watch-later\comments\`.

## New clusters

### 1. Memory, retrieval and kernel tricks for local inference
- **MemKernel** — "End of AI Amnesia?" / "Is This The End of Vector Databases?" (`8qClkBFcBko`, `nEkQ_v6_K88`)
- **KVBits** — local AI memory shrank **72×** (`zit8x36r6b4`)
- **StrideKV** — China open-sourced "26× faster AI" (`7cynCQwFs5E`)
- **NeuralSplice** — free tool claims **83× faster local AI** (`7hJqZXwoZgk`)
- **Magnitude & llama.cpp** — SSD can run giant AI without a $5,000 GPU (`yZVJL5sxkXk`, `jgvzDYoqF7k`)
- **Rust is coming for CUDA** — won on 5 NVIDIA GPUs (`iM49aimK1WY`); **Rust overclocked the GPU** (`NY4uJ-LUEUc`)
- **2× faster Rust engine for Qwen 4 than Strata** — 8 GB (`zaBd_Zopb8g`)
- **DFlash2** explained (`a40aNSnpexI`); GPU waiting on Python (`XhpyeAQfdWM`)

### 2. DeepSeek V4.1 Flash 1214 and large uncensored models
- **DeepSeek 1214 (1-bit 552B) on a 12 GB GPU** (`3zj5cWK4DFg`), **on 16 GB** (`Ozf1kiFERnA`),
  **vs Qwen 4 35B** (`xwtpHj9vyZE`), **best quant roundup** (`zJ1hzQ2DZSA`)
- **"DeepSeek Just Built What Everyone Thought Was IMPOSSIBLE"** (`IabsVnxerKA`)
- **Uncensored** (`gyMBs77MX2I`); **Muse Glimmer 30B 1.5 benchmarked** (`sn8c6FFbUPQ`)
- **The New AI Ban: save local models** (`Vs4A4FxJdvQ`)

### 3. New models and comparisons
- **Edge0 145B** — 29 GB, one GPU, "beats Opus 4.6" (`qO9BC97ouU4`, captions 429)
- **Mistral NemoChonk Nano** tested (16 GB setup) (`V2ZyPWlQ_jE`, captions 429);
  **NemoChonk numbers: Mistral 5 Nano vs Qwen3.8-Flash-Next** (`wlKT3nOPnZk`);
  **Mistral 5 Nano 95B on RTX 3060 12 GB** (`jkQSrK5CcQo`); **is it better than Qwen** (`tLhUSE2WWaw`)
- **Looped Qwen4 35B** — end of overthinking? (`tqmup7s1wTI`, captions 429)
- **Meta's new local AI** (`Y9cI3VOUL1w`), **China's top open-source AI** (`NwZCqqmibPU`),
  **"Qwen is Over?"**
- **Gemma 4 faster: LiteRT vs Ollama on AMD** (`2Po10gf90C0`); **Gemini Helium vs Claude 5.6** (`axv-8CyJf3A`)
- **Nemotron 3.5 Decision** (`fAKIghb2pXg`); **Kindi 1.1 Night Raven** for agents (`yNrcSg11ZR4`)
- **Loyal 6 GB** (`rUrh4kLPegA`); **"literally the WORST model"** (`3Qb5PdJAfUs`)
- **llmfit** — find best local LLMs for your GPU (`kxrOTTvmJBw`); **Qwen 4 on 12 GB 3060** (`iheltggaIlU`);
  **Qwen 4 tuned its own llama.cpp settings 9.8 -> 46.6 tok/s** (`zW2438SKPKY`)

### 4. Agents, harnesses, swarm architecture
- **/swarm is amazing (kinda)** (`XR8DKGE-fMM`)
- **I Left 36 AI Agents Alone for 8 Hours to Build an OS** (`xo6QGfAyvmU`)
- **Github now lets agents prove their work (Artifacts)** (`jBY5zEU2osg`)
- **Qwen4 MoE: benchmarking token-efficient finetunes in harness** (`w0CfrrvD7-A`)
- **Pi Roam** (`4f5IDVTUNkg`, `P7wXBnGnplQ`)
- **Claude Projects setup** (`iLyIkPecgXs`), **Claude Code + Qwen4 local setup** (`_WzUqLoM_MQ`),
  **the AI that can learn anything** (`adL6_uu-MMY`), **JEPA explained** (`w_PL-EA0qnw`)
- **Blood — a new programming language built for AI** (`9_YSbXYJOJ4`)
- **"Nvidia just killed Claude Code and Codex"** (`kG6bSrnGEDo`)
- **China turned Qwen 4 into a free AI that controls your PC** (`yOnjjgZg3TI`)

### 5. Hardware and creative tools
- **Intel Arc Pro B60 24 GB vs 48 GB** (`rAv0UWG7Yv0`)
- **RTX 3060 vs Seedance AI video** (`bGTv9fySBck`)
- **Claude just killed YouTube** (`dGx9PFvDHTw`); **AI daily planner for free** (`7vUZUAMPcKo`)
- **17 GitHub repos** for 2027 (`YGg5bBlA5bE`); **Anthropic AI read 600B letters of DNA** (`1CME9eQlJtU`)
- **Why Meta and China give away what OpenAI sells** (`O9KcOnYGgWw`)

## What this says for the lab
- Two clusters touch the local-LLM track directly and are already covered or tested: DeepSeek 1214
  (uncensored archive row queued 2026-12-28) and memory/kernel tricks (Magnitude/Strata/DFlash2
  rows from 12-19..12-28).
- New watchlist candidates worth scanning: **MemKernel, KVBits, StrideKV, NeuralSplice, Edge0 145B,
  Looped Qwen4 35B, Pi Roam, Blood language, llmfit, Rust-vs-CUDA kernels**.
- The swarm/agent cluster (`/swarm`, 36 agents, GitHub Artifacts) is harness-lab material, not
  a local-LLM benchmark.
