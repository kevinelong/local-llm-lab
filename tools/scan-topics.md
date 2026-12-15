# Nightly scan topic watchlist (from Kevin's YouTube bookmarks, 2026-12-15)

Sweep these topics and channels **every run** in addition to the platform rules in
`tools/daily-news-scan.cmd` and the standing rule in `AGENTS.md`. Breadth is preferred; tag items
with their source class as usual, label [YT] items second-hand with channel/upload date, and keep
the same shortlist rule (name the local test that would settle a [YT]/[RD]/[HN] item).

## Topics

1. **Qwen 4 / 35B-A3B variants and packs** - 35B-A3B releases and revisions, 41 GB-lighter or
   pruned mods, finetunes (including `Swift`), uncensored and abliterated builds, reasoning-level
   benchmarks, pack quantisation and converter differences (`Q4KM` vs others), load failures.
2. **Qwen 4 Air / Qwen 4 Flash Next leaks and releases** - leaked or announced smaller/faster
   Qwen 4 variants; `Qwen-SVG` and any all-modality (image, video, sound as code) Qwen model.
3. **Context length and GPU economics** - 500K-1M context runs, 719K on dual Tesla P100s, long
   context on sub-$500 GPUs, 16 GB VRAM + 16 GB RAM, 6/8/12 GB VRAM or CPU-only runs, tokens/s
   and prefill economics, memory/offload tricks.
4. **Other local models and engines** - DeepSeek V4.1 Flash 1214, MiniCPM5-15B-A2.5B, Inkling
   2 Mini, HARU-122B/HARU-4B, voice/TTS models; Strata on 6-8 GB VRAM, llama.cpp, Ollama, LM
   Studio, vLLM, ExLlama, kobold, engine comparisons and flags.
5. **Agents / coding / MCP / harnesses** - Qwen 4 + Hermes 1.0, self-tuning llama.cpp agents,
   A0 Lite / Pi token savings, coding-harness evaluations, MCP alternatives, local coding agents
   (Claude Code replacements), RL-trained agent tooling.
6. **Image / video / audio / game dev** - Qwen-SVG, ComfyUI, Ideogram 4.6, Qwen-Image 2.1,
   HappyWan/Seedance, HARU/TTS/voice cloning, local game-dev evals (graded tickets).
7. **Security / uncensored-local-AI risk / odd builds** - malware hidden in uncensored local AI
   packs, local AI security, 27 KB AI OS, computer inside a model, safety/ablation/refusal
   changes, suspicious pack provenance.
8. **Hardware / DIY** - cheap GPUs for local AI (6 GPUs under $500, P100s, used Tesla/Quadro),
   RAM/VRAM builds, cooling/power, Mini-PCs and laptops running local models.

## Channels to check every run

RepoChad, Sam Witteveen, Kai, Unbiased Bob, Luke's Dev Lab, Better Stack, Cian Mag,
Bruno Vega and Kai, Cloud Codes, Tech With Tim, Bijan Bowen, Junk GPU Lab, Weights & Wonders,
SimplyExplain, Local Explained, The Lazy GPU, KernelDeep, No place like localhost, negy.ai.

## Discovery queries to rotate

- Qwen 4 35B A3B uncensored / abliterated / Swift finetune / 41 GB lighter / 47% faster
- Qwen 4 Air / Qwen 4 Flash next / Qwen-SVG
- Qwen 4 719K context / 500k context GPU / 266 tok/s 16GB VRAM / 6GB 8GB 12GB VRAM
- Strata 6GB 8GB VRAM / DeepSeek V4.1 Flash 1214 local / MiniCPM5-15B-A2.5B
- Qwen 4 Hermes 1.0 / A0 Lite tokens / Qwen 4 self-tuning llama.cpp
- HARU-122B / HARU-4B / Qwen 4 game dev tickets / Ideogram 4.6 / Qwen-Image 2.1
- uncensored local AI malware / 27 KB AI OS / computer inside AI model / local AI security
