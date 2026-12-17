# Watch Later repoll — 2026-12-17

Repolled YouTube **Watch later** through Chrome's omp relay (authenticated session) at
2026-12-17 morning. The playlist had **387** videos, **76** of them new since the
2026-12-15 snapshot (all at positions 1-76; **0 removed**). Raw list with channels:
`C:\Users\kevin\tmp\yt-watchlater-2026-12-17.json`.

The prior `omp-watch-later-harvest` task still exits 1 (`COOKIES-EXPIRED.txt`): its
agent-owned Chrome profile is signed out and the exported cookie jar is refused. The
live relay session is what produced this poll. The nightly topic watchlist
`tools/scan-topics.md` was updated with the new clusters and channels.

## New clusters

### 1. Exotic inference, offload and memory
- **40B LLM running on FPGA** (`p2pGW39fhes`)
- **AirLLM**: 400B+ AI models on a 4 GB laptop (`tqpar1iyxiU`)
- **carillon**: 35B MoE sharding across CPU PCs (`JbkblANfMq0`)
- **A 10-year-old server chip runs AI with no GPU** (`qE0bMn0jb_g`)
- **China cheap SSDs beat RAM for AI memory** (`0lM22kkiAjo`)
- **Gauss8D**: Qwen 4 at 86 tok/s, 1M context, 12 GB VRAM (`DNAdspC2UjE`)
- **716 tok/s and 512K context on 16 GB** (`C2PYtBYzGMY`)
- Qwen 4 up to 3.6x faster on 12 GB GPU (`eQC0khh8kuc`)
- 1-bit DeepSeek V4.1 Flash 1214 vs 35B (`y8DgkuNMEUY`)
- Qwen4-35B-A3B at **MXFP8** (`yoYpsGeeE3g`)
- Qwen4 35B **ISTA DASLab GSQ RCO** 16 GB setup (`PC_UQadwuCU`)
- Python-side bottleneck (`XhpyeAQfdWM`), 10 local hardware tricks (`MgBMiVGnyJY`)
- RTX 3090 vs two Tesla P100s (`PHag85lkgP8`), 16 GB Mac Mini local AI (`aK1Mi2gYZYc`)

### 2. New model releases, finetunes, comparisons
- **NVIDIA Nemotron 3.5 Decision** (`fAKIghb2pXg`)
- **NVIDIA's own Qwen 4 35B** (`T04foWtVWus`)
- **DeepSeek V4.1 Flash 1214**: quant roundup (`zJ1hzQ2DZSA`), update "could have been V5"
  (`dPSlWVCLxoA`), 224 GB+ (`dPSlWVCLxoA`), cost per task (`Km4WS_cRXQo`), vs Qwen4-35B
  (`uN3W1ZqXeq8`)
- **Qwen 4 Air** expectations (`KdHxXw0Pul0`)
- **Heretic** uncensored Qwen 4 tested (`JAAE5aQoKbU`), 4 uncensored Qwen 4 models on $500
  mini PC (`fx0kv-ZCYV8`)
- Swift finetune problem (`537FNxjeK88`), Qwen 4 35B high-reasoning not recommended
  (`dJ37h7vf4KA`)
- **Loyal** 6 GB 27B (`jinbKXLpN7o`), **GLM-5.2 + DSpark**, **Ember 1.1** (`QJSDVYucbAw`)
- **Dust 9B** for 3D models (`aW0_UO_hD0E`)
- Open models 12 points behind (`AQyyi-Pcirc`), Meta/China give-away economics (`O9KcOnYGgWw`)

### 3. Agent harnesses and ecosystems
- **Harness Adapters** — train your model to your harness (`4nnFw0TPDKM`)
- **PaperClip + Hermes** (`--kze8gWexA`), **Hermes + Obsidian** (`89nrp2JE8M0`)
- **Hermes Agent vs DeepSeek Harness + Qwen 4** on old CPU/P100s (`OUiAx7jtJzY`)
- **Director** agent (`hkMvZsa8s8g`), **Hydra Flash** — Perplexity model + agent pattern
  (`vhDvDi0n1JM`)
- **Perplexity Agent API controls its own browser** (`oBfQmXr0z84`)
- **Claude Opus 5.5 Agent OS** (`8ViLUVV1Ei8`), **OpenAI Skydive** clone/reverse
  engineering (`VzGLdBPPlxo`, `vBJmz4OZMM4`), browser automation (`42RGDIcHfAs`)
- **LLM Swarm Orchestration** (`49z6LWc3BXc`), 11 GPUs in 7 countries one DeepSeek reply
  (`b8pEfLIVF98`)

### 4. Local creative tools
- **Forma** — 1.7 MB headless Blender alternative for AI agents (`pMyao96BbbQ`)
- **HyperFrames** — Qwen 4 edits and animates video (`bgQdLRLVkQc`)
- **ACE-Music V1 Flash** — free local AI song generator (`m36qt80zAz0`)
- Local vector art/logo generator (`jouz0DDs13Q`), voice control of a PC (`YmMFmDIf3FA`)

### 5. Security, DRM and provenance
- **HDCP DRM key leak found by an AI agent** (`pkHCnRQXFaY`)
- Local AI not offline anymore (`oYFYQzpo7nE`), malware in uncensored packs (existing),
  provenance check before running a free Hugging Face model (`qLiP-z45xMs`)

## Channels recurring in the 76 new bookmarks

Cloud Codes (5), Unbiased Bob (4), Julian Goldie SEO (4), RepoChad (4), Sam Witteveen (4),
Junk GPU Lab (3), Kai (2), Make It Intuitive (2), Dubibubi (2), plus Junk GPU Lab,
Weights & Wonders, Cian Mag, No place like localhost, KernelBrief, Luke's Dev Lab,
Bruno Vega, SimplyExplain, Fahd Mirza, Simplified Weights, Agent Mode Hq, AI Signal Lab,
Turing Post TV, Marvijo AI Software, Locally, AI Receipts, Design Flaw, Two Minute Papers.
