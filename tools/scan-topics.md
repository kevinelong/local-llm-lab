# Nightly scan topic watchlist (from Kevin's YouTube bookmarks, 2026-12-15)

Sweep these topics and channels **every run** in addition to the platform rules in
`tools/daily-news-scan.cmd` and the standing rule in `AGENTS.md`. Breadth is preferred; tag items
with their source class as usual, label [YT] items second-hand with channel/upload date, and keep
the same shortlist rule (name the local test that would settle a [YT]/[RD]/[HN] item).

## Source priority (2026-12-19, from the 12-03..12-19 scans)

Check in this order every run, and spend the time-box on the earliest tier that still has room:

1. **Primary, first-party (highest yield, always first):** GitHub refs/tags/compare and
   created-in-window issue/PR search (`gh api`), the Strata release feed, and Hugging Face API
   (model revisions, new repos, safetensors/GGUF metadata). Most items that turned into tests
   appeared here first and are the most accurate (e.g. tag-only `b13465`, `#35042`, HF
   `SmolSwarm` / `pi-adapted`).
2. **Priority YouTube channels, swept directly** (newest uploads per channel, not only generic
   queries): Sam Witteveen, Luke's Dev Lab, RepoChad, Tensor Garage, No place like localhost,
   Bruno Vega, Red Stapler, Unbiased Bob, Locally, Execute Automation, plus Kai/Fahd Mirza
   when they cover a local model. Best for runnable recipes, configs, quant comparisons and
   newly surfaced third-party work. Rank by whether the video names a build/config and gives a
   measured table, **not** by views.
3. **Google Photos phone screenshots** (Collections -> Screenshots & recordings; durable queue
   `C:\Users\kevin\harness-lab\photos-posts\`): what Kevin screenshotted from posts/videos, often
   before it reaches Reddit/HN. Tag [GP]; triage through its sidecar (`NNN.md`), never leave a
   capture untranscribed.
4. **Reddit via Arctic Shift:** earliest user symptoms, leaks and agent quirks; use as leads,
   never as facts (100-post cap, scores unusable).
5. **arXiv:** architecture/method ideas (e.g. SinkLoop, Prefix-Cache Thrashing); often
   low-actionability, so late.
6. **Hacker News:** lowest signal for local-LLM; only for architecture/cache/agent posts.

### Tier 0 - breaking-news endpoints (2026-12-28; things change fast, check these FIRST every run)

These are machine-readable, first-party or near-real-time, and each was tested from this box on
2026-12-28. Poll them before any tier above; the llama.cpp tag list is the one that has moved
fastest (b13755 at the 06:30 scan -> b13759 at 16:03Z the same day).

1. **llama.cpp GitHub releases + commits (minute-level, authoritative).**
   - `gh api 'repos/ggml-org/llama.cpp/releases?per_page=15'` - **use the list, not
     `releases/latest`**: every build tag `bNNNNN` is a prerelease, so `releases/latest` returns
     the old non-prerelease `v1.2.0` (2026-12-16) and misses them. Read `tag_name`, `published_at`,
     `prerelease`, asset count; note both the newest tag and the newest tag **with assets**
     (b13760 had 0 assets at 20:46Z, b13759 had 36).
   - `curl -s https://github.com/ggml-org/llama.cpp/releases.atom` (HTTP 200 verified; Atom feed, newest first)
   - `https://github.com/ggml-org/llama.cpp/commits/master.atom`
   - `gh api "search/issues?q=repo:ggml-org/llama.cpp+created:>YYYY-MM-DD"` (HTTP 200) for new issues/PRs.
   **Every scan states the newest llama.cpp tag + published_at it saw.** If the newest tag is
   newer than the tag a pending/shortlisted row names, re-target the row to the new tag (latest
   wins) and say so in the shortlist.
2. **Hugging Face new models (first-party, real-time).**
   - `curl -s "https://huggingface.co/api/models?sort=createdAt&direction=-1&limit=50"` (HTTP 200
     verified) - newest repos; filter for GGUF/quant/convert uploads and `ggml-org`/`unsloth`/
     `bartowski`/`mradermacher` style publishers; also `...?author=ggml-org` for conversions.
   - HF blog RSS: `https://huggingface.co/blog/feed.xml`.
3. **YouTube channel upload feeds (immediate upload notice, before Watch Later).**
   - `https://www.youtube.com/feeds/videos.xml?channel_id=<UC...>` per priority channel (the
     channel id is on the channel page source). The feed lists the newest ~15 uploads with
     timestamps; check it before sweeping the channel page.
4. **Reddit r/LocalLLaMA new (real-time; Arctic Shift is delayed).**
   - `https://www.reddit.com/r/LocalLLaMA/new.json?limit=25` needs a browser-like UA; plain
     curl from this box returned **403** (2026-12-28). Try `old.reddit.com/r/LocalLLaMA/new/.json`
     with a UA, or keep Arctic Shift as the fallback; record which worked under Method faults.
5. **Strata release feed (existing)** - `https://strataforge.dev/releases` / feed endpoint
   already used; check it every run.

### 2-hourly poll (2026-12-28)

The Windows scheduled task **`omp-release-poll`** runs `tools/release-poll.ps1` every 2 hours
(:05) - read-only, no inference. It polls the llama.cpp releases list + master commit and the HF
newest-models list, appends one line per run to `logs/release-poll.log`, keeps
`logs/release-poll-state.json`, and **on any change overwrites `logs/release-poll-new.md`** with
the deltas (new tag / new stageable tag / master move / new HF models). Read
`logs/release-poll-new.md` at the start of a scan (and before re-targeting a pending row) instead
of waiting for the 6:30 scan; a daily scan must clear or date-stamp what it consumed.

Rule: at every claim (not only at scan time) the worker re-checks item 1 for a newer tag/build
or item 2 for a newer model/revision than the row names; if a newer one exists it re-targets the
row to the latest and records the decision (latest wins, backlog stays under owed).

Captions: prefer `en-orig` first; `en` has repeatedly returned HTTP 429 (20+ occurrences).

### Google Photos screenshots (phone screenshots, checked every run - Kevin 2026-12-20)

Kevin screenshots AI/LLM posts, demos and videos on his phone; Google Photos' automatic album
**Collections -> Screenshots & recordings** holds them. The durable triage queue is in
`C:\Users\kevin\harness-lab\photos-posts\` (`raw/NNN.jpg` + `raw/manifest.json` capture labels,
`NNN.md` sidecars, `TLDR.md`, `SKIPPED.md`). 201 captures pulled (2026-10-04 -> 12-21), **all
201 triaged as of 2026-12-28** (`042`-`085` cleared 2026-12-28). A capture is triaged when it has
a sidecar `NNN.md` or a row in `SKIPPED.md`.

Every scan must check this source AND clear any untriaged backlog (Kevin 2026-12-28):
- Read `photos-posts/TLDR.md` and `README.md` for what triage already captured.
- Pull or skim screenshots newer than the last manifest label from Google Photos
  (`photos.google.com`, Collections -> Screenshots & recordings) through the signed-in Chrome
  browser relay.
- **Triage at least 12 untriaged `raw/NNN.jpg` captures every run** (open the image, read it;
  keep with a `NNN.md` sidecar + a `TLDR.md` table row, or record it in `SKIPPED.md` with
  number, capture time, what it is and category). If fewer than 12 remain, finish them all.
  Update the counts in `TLDR.md` and `README.md`. **Reporting "N remain untriaged" without
  triaging them is not a pass** - the run is incomplete until the count is 0 or the album/queue
  is unreadable.
- Tag each kept item **[GP]** with its capture timestamp and what the screenshot actually
  claims (transcribe the text; no guessing).
- The `[GP]` row in the yield ledger must state: album reachable? newer capture or none,
  `triaged this run: X (kept Y, skipped Z)`, `untriaged remaining: N`.
- If Google Photos cannot be reached or is not signed in, say so explicitly under Method faults
  - a silent skip is a missing source.

### Yield ledger (required at the end of every NEWS file)

Add a short table, one row per source that produced an item worth checking:

| source | item | first seen | tested/queued? |
|---|---|---|---|

This is how channels and feeds get promoted or demoted every few weeks: a source that keeps
producing rows/tests moves up; one that only repeats GitHub moves down.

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

## Update 2026-12-17 — repoll from 76 new Watch Later bookmarks

The 2026-12-17 repoll returned **387** Watch Later videos, **76** of them new since the
2026-12-15 snapshot (all at positions 1-76, ordered newest first). New clusters to sweep:

9. **Exotic inference / offload / memory tricks** - 40B LLM on FPGA; AirLLM running 400B+
   on a 4 GB laptop; `carillon` 35B MoE sharding across CPU PCs; a 10-year-old server chip
   running AI with no GPU; cheap SSDs beating RAM for AI memory; `Gauss8D` Qwen 4 at
   86 tok/s / 1M context on 12 GB VRAM; 716 tok/s and 512K context on 16 GB; 3.6x faster
   Qwen 4 on 12 GB; 1-bit DeepSeek V4.1 Flash 1214; MXFP8 Qwen4-35B-A3B; Qwen4 35B
   `ISTA DASLab GSQ RCO`; GPU overclocking via Rust; Python/host-side bottlenecks.
10. **New releases, finetunes and comparisons** - NVIDIA Nemotron 3.5 Decision; NVIDIA's
    own Qwen 4 35B; DeepSeek V4.1 Flash 1214 quants/updates/1-bit/vs Qwen4-35B; Qwen 4 Air;
    Heretic uncensored Qwen 4; Swift finetune problems; `Loyal` 6GB 27B; GLM-5.2 + DSpark;
    Ember 1.1; Dust 9B for 3D models; small-model speed/quality tests; DeepSeek API cost
    per task; open models gap to frontier.
11. **Agent harness patterns and ecosystems** - Harness Adapters (train a model to your
    harness); PaperClip + Hermes; Hermes + Obsidian; Hermes Agent vs DeepSeek Harness +
    Qwen 4 on CPU/P100s; Director; Hydra Flash (Perplexity model + agent pattern); an
    agent API that controls its own browser; Claude Opus 5.5 Agent OS; Skydive clone /
    reverse engineering; LLM swarm orchestration; 11 GPUs in 7 countries writing one reply.
12. **Local creative tools** - Forma (1.7 MB headless Blender alternative for AI agents);
    Qwen 4 editing/animating video with HyperFrames; ACE-Music V1 Flash local song
    generator; Dust 9B 3D; local vector art/logo generators; voice control of a PC.
13. **Security, DRM and provenance** - HDCP DRM key leak found by an AI agent; malware in
    uncensored model packs; HF model provenance before running; uncensored model risks.
14. **Agent harness architecture** - coding-agent harnesses and adapters, skill packs, hooks,
    permission/approval models, headless and JSON modes, planner/reviewer/implementer loops,
    tool-use and context policies, evaluation harnesses, MCP alternatives, agent benchmarks
    (Vals, ProgramBench, SWE-bench variants) and cost-per-task.
15. **Multi-agent / swarm architecture (priority)** - swarm speed and quality studies (Vals
    Swarm Speed, Vibe Code Bench), parallel candidates vs best-of-n selection (OpenCollab),
    delegation vs one worker (Samway, Geng & Neubig), coordination and handoff failures
    (SWE-Team-Bench, AsynCodeBench), role separation (planner/scout/reviewer/implementer),
    orchestration frameworks (OpenAI Symphony, LangGraph, Microsoft Agent Framework, OpenAI
    Agents SDK, GitHub Agentic Workflows, DeepSeek Harness subagents, Claude Code teams),
    token/cost per verified outcome and when a second agent earns its keep.

## Channels to check every run

RepoChad, Sam Witteveen, Kai, Unbiased Bob, Luke's Dev Lab, Better Stack, Cian Mag,
Bruno Vega and Kai, Cloud Codes, Tech With Tim, Bijan Bowen, Junk GPU Lab, Weights & Wonders,
SimplyExplain, Local Explained, The Lazy GPU, KernelDeep, No place like localhost, negy.ai,
Make It Intuitive, Dubibubi, Bart Explains Local AI, Deep Learning Done Dirt Cheap,
Neural Breakdown with AVB, RandoTechNerd, Suhas Rao, Codedigipt, Simplified Weights,
Agent Mode Hq, Fahd Mirza, AI Signal Lab, Turing Post TV, Plausible, Marvijo AI Software.

## Discovery queries to rotate

- Qwen 4 35B A3B uncensored / abliterated / Swift finetune / 41 GB lighter / 47% faster
- Qwen 4 Air / Qwen 4 Flash next / Qwen-SVG
- Qwen 4 719K context / 500k context GPU / 266 tok/s 16GB VRAM / 6GB 8GB 12GB VRAM
- Strata 6GB 8GB VRAM / DeepSeek V4.1 Flash 1214 local / MiniCPM5-15B-A2.5B
- Qwen 4 Hermes 1.0 / A0 Lite tokens / Qwen 4 self-tuning llama.cpp
- HARU-122B / HARU-4B / Qwen 4 game dev tickets / Ideogram 4.6 / Qwen-Image 2.1
- uncensored local AI malware / 27 KB AI OS / computer inside AI model / local AI security
- exotic inference: FPGA 40B / AirLLM 400B 4GB / carillon MoE CPU sharding / Gauss8D 86 tok/s 12GB 1M
- Qwen4 MXFP8 / ISTA DASLab GSQ RCO / 1-bit DeepSeek 1214 / 716 tok/s 512K 16GB / 3.6x faster 12GB
- NVIDIA Nemotron 3.5 Decision / NVIDIA Qwen 4 35B / DeepSeek V4.1 Flash 1214 update vs 35B
- Harness Adapters / PaperClip + Hermes / Hydra Flash / Director / Skydive clone / Agent API browser
- Forma headless Blender / HyperFrames Qwen 4 video / ACE-Music V1 Flash / Dust 9B 3D
- HDCP DRM key leak AI agent / uncensored model malware / free HF model provenance
- MemKernel / KVBits / StrideKV / NeuralSplice / 72x memory shrink / 26x faster AI
- Edge0 145B / Looped Qwen4 35B / Pi Roam / Blood programming language for AI / llmfit
- Rust CUDA kernel / Rust faster than Strata / 2x faster Rust engine Qwen 4 / Magnitude SSD giant AI
