# Local AI lab working instructions
- **2027-01-02, daily scan (18.6 h): llama.cpp tags b13885-b13895 (7 releases; newest **b13895** = 01-01T21:49:14Z 35 assets #36520 chat add_generation_prompt; **b13886 #36297 CUDA MMQ for Q4_K/Q5_K MoE experts** (Ada/Blackwell: >=64 Q4_K / >=128 Q5_K tokens, 512 vals/row, 128 rows); b13894 #36172 aligned MXFP4 loads; b13887 #36253 get_rows; b13888/b13893 jinja batch; b13884 now 35 assets; absent b13889-92/96; master 87ef6595c4 14 ahead: #36394 CUDA fused radix TOP_K (tested on RTX 5060 sm_120), #35455 ggml-alloc broadcast reuse, #35454, #35644 Vulkan graph_optimize; v1.3.0 unchanged; 62 items created): **#36567 SoloKV/DELOS cross-layer shared KV** for qwen4exp (Qwen4-35B-A3B + Qwen3.8-Flash-Next 256K KV 5.1-6.2 GiB -> 313 MiB, 65-81 MB projections; also basalt #5995, Strata #13050; LastKV thread); **#36504/#36561 --moe-cache-fit does not see CUDA MUL_MAT_ID fallback scratch (~767 MiB at -ub 4096) -> CUDA OOM at 30K prompt (RTX 5060 Laptop 8 GB, Win 11 build 26300, CUDA 13.5, b13815; PR makes fit pick -ub 2048)**; **#36555/#36556 cross-slot logprobs on CPU tiled MoE (24/24 pairs, -np >= 2; fixed by avg rows/expert; -np 1 unaffected)**; #36536 AVX2 Q8_0 -128 overflow (non-AVX-VNNI-INT8); #36570 --load-mode dio ZFS corruption; #36541 AMX non-determinism (--no-repack); #36505 CPU affinity MoE/draft/MTP; **Strata ships v0.2.49** (01-01T19:27:33Z, 75 assets, 22.40 GB; app 0.2.49, Control + glimmer/inkling/nemochonk/q4-lite **0.1.101**; feed **seq 175** gen 17:49:49Z; **Qwen3.8-Flash-Next Windows CUDA engine stays 0.1.97** -> #12357 open c=10 -> **no bump**; vendor RTX 5070 12 GB row: Glimmer Elastic Vision 9.10 -> 3.23 s, Inkling 23.2 ms) while 0.1.101 fixes are contested: **#13293 Qwen4 8 GB RTX 4060 Laptop -26% vs 0.1.94, 2000 verify captures/request**, **#13304 NemoChonk 0.1.101 Windows CUDA startup OOM ncx_main.cu:7438**, #13336 R9700 hang req 7/22, **#13316 RDNA4 q4_lite cliff 143-194 -> 27-43 tok/s**, **#13056 RTX 2080 Ti Qwen4 Q4_K_M -27% from q4 tier reset (STRATA_Q4_TIER_RESET=0 restores 0.1.99)**, #13082 Qwen4 Q4_K_M repetitive 0.1.100; **Agnes 3.1 Flash = qwen4exp 48-layer geometry (PR #12908, open, missed by 01-01 cap; #13099 24.8 -> 51.1 with --resident-experts)**; #13040 RX 9070 XT 16GB+16GB RAM 352K 136.9 tok/s; #13051 Hy4 greedy token 5 varies; #11173 closed 12-31; 303 items (middle 103 unread); **Ollama v0.40.26 unchanged** (5 commits: b13895 bump #21242, #21209 logprobs; #21226 JSON int args PR, #21239 :-cloud parse); **ComfyUI v0.50.0 unchanged** (#18809 cu135+py3.14 portable, #18804 MAGI-2.5 merged; #18812 FP16 attention_sub_quad overflow PR, #18810 ACE Music voice/style); **Colibri v2.5.0 unchanged** (19 items: #3725 Hy4.1 ISTA GGUFs + DFly2.1 CUDA, #3723 NC_PSUPER, #3722 NC_GRAPH); **adjacent**: unslothai/llama.cpp 25 (#1223 MoE fit refusal fix, #1217 RTX30/40/50 Q4_K/Q5_K prompt MMQ, #1221 Vulkan), basalt 178 (#5995 SoloKV RFC, #6003 page-cache margin, #5998/#5960 VRAM reserve, #5974 L2Vault), ik_llama 13 (**#3470 PR Dory 2.0**; #3468 Inkling 2 CPU -ub), seppia 15 (#778 Qwen4 3090 -33% v0.9.0), MayaEngine 32 (**#2522 DSV4.1 Engram layers silently omitted**), hipfire 14, Avalon 2, llmfit 13; **HF**: **FermionResearch/Neutrino-2 -> d266059021d3** (CPU backend Windows card, chat-template fix), **shurenberg23/Neutrino-2-GGUF -> 018760ad692f** (packed 5.23 GB + draft + mmproj), **Xing4.1-Flash -> 52e468606a97**, **LastKV-Qwen4 -> a73982e269e2**, AtomicChat -> d7ed7787963b card-only (+27,302 B); 18 tracked unchanged; strata-engine Qwen3.8 + nvidia Dory unverified; 1000-cap 02:24-08:56Z + keyword clusters (Muse-Glimmer 30+, Qwen4 20+, Agnes 20+, NemoChonk 12+, Dory2 10+, MiniCPM 15+, DESpear Inkling Ternary Q2_0, TinyASR 3, openmetalio); **arXiv did not advance** (Fri 1 Jan 74/46/90, 150/111/154); **YouTube 22 handles**: TensorGarage 11 (Qwen4 21.9 GB VRAM Basalt-Ampere+DFlash 220 tok/s; GGUFlash H100 9.9x -> PRO 6000 1.07x; Konyok MTP row-24 rounding at 20 concurrent; DSV4.1-Flash-1214 246k dl 61.1 terminal; ChatGPT Desktop 1 MB local code), JunkGPULab Agnes "It's Just Qwen 4" (98% vs 87%), FahdMirza Qwen-Image 3.5 hosted-only, BetterStack AI Hulud worm (345 repos/39 accounts; VS Code/Claude Code/Gemini CLI/Cursor hooks), CianMag used 3090 $1,600/5090 $6-7k; **HN nbHits 705** (51148096 Grok/Cursor local prompts, 51157466 Dyalith 476 GiB DSV4.1 4xV100, 51149656 11->787 tok/s MI250, 51154910 Elephant-1 123M 512 B/token KV, 51147231/51151557 TinyASR Apache 2.0, 51150220/51154827/51153991/51147458/51147302/51152350 harness+swarm, 51156914 ProjectDiscovery agent stealer, 51153304 Claude fraud prompt injection); **Reddit blocked** (403/302/500); **Google Photos reachable: Pull 9 = 2 captures (303 Jan 1 12:00:35 PM Google image-search sign; 304 Jan 1 11:08:42 AM OLCC minor postings), both skipped non-AI; 304/304 triaged, 83 sidecars, 221 skipped, 0 untriaged; harness-lab 6ac03c73 pushed**; **gates** start 30.24/63.46 GiB phys, commit free 15.10, GPU 2,346 at 2% (driver 617.24), end 1.8 GiB phys, GPU 11,488 at 100% (external workload started mid-scan), WSL Stopped, C 61.3 G / D 35.4 G, Ollama 11434 pid 58384. **Shortlist:** (1) re-target gated llama.cpp build row to **b13895** (first tag with #36297/#36172/#36253/#36520; b13876 lacks them) + readbacks (#36297 pp512/tg128 on Qwen4 Q4_K_M -ncmoe 40; --moe-cache-fit fit line vs explicit -ub on 30K prompt; #36520 template test); (2) tool-call/grammar/determinism probes on staged b13876 + -np 2 cross-slot logprobs + ple_conv1d dtype; (3) edit HF block (5 moves, Agnes correction); (4) edit Strata v0.2.49 declaration, NO bump (#12357; contested 0.1.101 fixes; feed 175); (5) Ollama+ComfyUI+Colibri declaration edits; (6) adjacent watch-only (ik_llama #3470 Dory2 + llama #32766 open; MayaEngine #2522; unsloth #1223/#1217; basalt #5995; seppia #778; Avalon; llmfit); (7) gated model/engine rows unchanged. **Owed:** all 12-25..31 rows, Neutrino-2 GGUF, Dory2.0 (now ik_llama path), Muse-Glimmer/Mistral5N/Cascade-3/Qwen4 pack, ComfyUI 8006, DeepSeek IQ1 #35712, #35890/#35949, SOLOS/SQ-10/SQ-15, display-to-iGPU cable, Sep 29 candidate tests, llama.cpp b13895 build. **Gated on Kevin:** newest llama.cpp build (>= b13895), Strata bump (not recommended), Colibri v2.5.0/#3689, Qwen4 pack (Strata Windows now fails v3.5), Muse-Glimmer/Mistral5N packs, Qwen-Image 3.5 (hosted-only), Agnes 3.1 packs (Strata #12908 open), ComfyUI 8006, unchanged SOLOS/SQ-10/SQ-15/display cable/Sep 29 tests. `NEWS-2027-01-02.md`.
- **2027-01-01, daily scan (24.0 h): llama.cpp publishes **v1.3.0** (12-31T14:33:09Z, 1 asset `nightly-tag.txt` 7 B, tree `e805ea6e42` #36381 pixtral; body 51.5 KB cumulative since v1.2.0; first rolling tag carrying that tree **b13868**) and tags b13865-b13884 (15 releases; newest **b13884** 01-01T14:40:56Z **8 assets** #35720 Vulkan rms_norm; newest 35-asset **b13883** 14:24:47Z target `6515fc4bd9` #36411, carrying **#31156 graph arenas per topology** (16 arenas, child schedulers share the main compute buffers, `LLAMA_GRAPH_ARENAS_DISABLE=1`; in b13879 `9965d267dd` + b13883); **#36369 CUDA multiply Q8_1 tile scales in FP32 without MMA** in b13882 (non-MMA GPUs only - sm_120 MMA unaffected); #36345 DFly2 quantized KV+mmproj b13866; #34984 Vulkan MoE-cache ops b13870; b13871 mtmd image dims; b13874 gguf-py templates; b13875/76/77 jinja+SYCL+OpenCL; b13880 OpenCL Adreno; jinja #36424/26/54/55/60/69/70/79/93; absent b13864/67/72/73/78/81; master `7f5d6806da` 1 ahead; 75 items created): **#36503** qwen4exp BF16 `blk.1.ple_conv1d.weight` (ISTA-DASLab GSQ-RCO) loses the direct depthwise conv on CUDA (`direct depthwise conv not supported, set to disabled`, conv on CPU/im2col; unsloth UD is F16; **our q2_0 dtype unread** - check `ple_conv1d` dtype before a conv-timing claim); **#36476** JSON-schema grammar silently truncates numbers (`1e-05` -> `1e-0` = 1.0; ints at 16 digits; PR #36477); **#36481/#36485** LLGuidance matcher errors silently disable constrained decoding (LLAMA_LLGUIDANCE=ON builds); **#36447/#36442/#36449** unmapped client keys override operator defaults, `chat_template_kwargs` overrides `reasoning_effort`, `enable_thinking` type; **#36491** first char of tool-string args stripped at ~100k ctx (Muse-Glimmer 1.3.0); **#36431** PR 32-bit expert offset overflow in MMVQ/MMQ MUL_MAT_ID (needs ~32 GiB+ single expert tensor); #36471 PR AVX-VNNI 4-row Q8_0 single-thread decode; #36448 Magnitude EQ1-8; #36482 CUDA scratch abort; #36456 iGPU PLE memory; **Strata no release** (v0.2.48 unchanged, 59 assets, 12-31T13:44:14Z, feed seq 174 gen 12-31T12:27:14Z, 0 commits, **243 items**): **PR #12849** Flash-Next short-system-prefix checkpoint (measured on Flash-Next GSQ-RCO IQ3_S RX 7800 XT Linux: 0 reused before -> reused from 3rd chat with `--conversation-cache-mib 1024`; refs #12765) -> when the Flash-Next engine moves, `reused` on repeated-system-prompt chats is the readback; **Qwen4 0.1.100 regression cluster**: #13023 prefill **10.7x slower at 108K** (cache halved, prefill_cap 8192 -> 512), #12835 resident mode reads 5.3-5.6 GB disk, #12833/#12982/#13009/#12977 decode drops, **#12838 wrong expert weights after partial tier reset** (PR #12837), **#12844 Windows picture cache short** (PR #12867), #12866 Qwen4 GSQ-RCO-Q4_K_S 404, #12869 idle warmup 299K prefill, #12875 cvec mismatch re-prefill, #12799 TP=2 checkpoints, #12845 TP=2 wrong answers; **#12357 open c=10** (updated 01-01T01:36Z), Flash-Next Windows main engine still **0.1.97** -> **NO bump**; **Ollama v0.40.26 unchanged** (16 commits, 59 items): **#21164** repeat guard only >100 identical consecutive tokens (137 of ~8,000 answers loop on 2-67-word phrases, never stopped), **#21186** PR OLLAMA_KV_CACHE_TYPE global -> HTTP 500/exit 1 on unsupported type (proposes f16 fallback), **#21182** /api/ps placement proposal (never quote `ollama ps` alone), #21174 JSON number precision merged, #21085 merged agent 20B Auto-review default, #21194/#21203 cloud proxy forwards cookies, #21222 specialTokens.overlapsContent trie; **ComfyUI v0.50.0 unchanged** (1 commit #18794 Hy3D UV 4.0 merged, 15 items): **#18795** PR `ModelPatcher._load_list()` retains parameter refs -> **2x peak GPU memory** (fixes #18342), #18802/#18803 /view blocks server while re-encoding, #18801 failed websocket shuts server, #18804 MAGI-2.5, #18805 Hy3D Texture 3.6; **Colibri v2.5.0 unchanged** (0 commits, 7 items): **#3702** CUDA no kernel image + **#3703** PR launcher kept Vulkan when the engine was a CUDA build (backend attribution class), #3700 tool result names call, #3704/#3705 Volta; **adjacent**: unslothai/llama.cpp 55 (#1163 RTX 50 `GGML_CUDA_MMQ_PIPE_TMA=1` +1.02x prompts same bits, #1159 ~3 GB less scheduler reserve with expert cache on Windows `GGML_SCHED_FIT_CONTEXT=0`, #1152 one-token expert write-past odd rows, #1150 XTC fixed seed, #1164 `LLAMA_SERVER_PAGEFILE_DRIVES`), basalt 169 (#5662 Windows MSVC AVX-VNNI-INT8 NVFP4 46%, #5677 alternating chats evict slot, #5676/#5678 Codex session headers, #5671/#5673/#5679 qwen4exp, #5681-84, #5672 Agnes request), hipfire 21 (#1599 DFlash wrong sampling temp>0, #1603 prompt_cache_capacity 2048), ik_llama 37 (#3422 OOM expert downgrade, #3428 stale tensors, #3439 CUDA graphs vs scratch, #3431-46); maya/llmfit 422; **HF tracked 14 packs unchanged** (unsloth Qwen4 dl 53.24M), `strata-engine/Qwen3.8-Flash-Next-Strata` unverified (4th scan); **NEW `Agnes-AI/Agnes-3.1-Flash`** (created 12-31T09:49:16Z, apache-2.0, arch `agnes_moe`, rev `1dee682a8f3f`; 42B-A4.4B MoE, video claims DeepSWE 73.5% vendor) and **`Agnes-3.1-Pro`** (09:50Z, licence other, `agnes_pro`, rev `dee00f89ec79`) - missed by the 12-31 scan, ~20 derivatives 01-01, **no llama.cpp/Strata/basalt support** (Strata #12794 closed, #12812 open, basalt #5672); **`XingChen-AGI/Xing4.1-Flash`** (12-30T07:27Z, 285B-A17B, Ascend 910C/MindSpore, BF16 ~8x80 GB); `ZefanCai/LastKV-Qwen4-Preview` 12-30; created-1000 page covers only 01-01 08:48-14:31Z (Ling 23, Qwen4 20, Gemma 16, Muse 9, Inkling 7, MiniCPM 6, DeepSeek 4); **arXiv ADVANCED Fri 1 Jan**: cs.CL **74 new of 74** (46 cross, 90 repl, 210 entries), cs.LG **150 new of 150** (111 cross, 154 repl, 415): **2612.49167 SWA inference-engine defect taxonomy across 7 stacks incl. llama.cpp (636 verified defects)**, 2612.50393 early-exit prefill hybrid linear attention, 2612.50820 LoopDive, 2612.50036 sparse routing misses keys, 2612.50342 MXFP4-BP211, 2612.50731 PURGE, 2612.50003 OARS-KV, 2612.50015 KV calibration, 2612.51084 inference textbook, harness/agent 2612.50163 EvoCost, 2612.50211 Backstop First, 2612.51184 Silent Influence, 2612.51073 PersonalOSWorld, 2612.50090 prefill cost attacks, 2612.49790 quant safeguards, 2612.49216 SLMCoach, 2612.49782; **YouTube 18 handles**: in-window **TensorGarage `rcMlZFxURYY`** 01-01T14:00Z GGUFlash vs llama.cpp (int8 TC repack at load, claims 1,113 tok/s H100, ~2x over llama.cpp DFlash2, no macOS), `E6S0-DIsfsE` Qwen4 vs relays (12 GB UD-IQ1_M with n-gram on SSD, 16 GB UD-IQ2_S, 18 GB 3-bit SSD offload, 28.5 GB n-gram on SSD >30% cut), `SmUA2sUkTcE` 3090 vs GB10; **RepoChad `SQY42vUtlXA`** Agnes 3.1 Flash; **AgentModeHq `UgtelrXkD4w`** CMU Latent Space Programming + llama.cpp control-vector 2-line patch (`build_control_vec`/`L_out`), Dynamic 3.5 11 refreshed builds; **FahdMirza `DPtJ-KbDBxw`** Xing4.1-Flash, `bA_EtMN-hqM` OvisOCR3; KernelDeep `hDKjiZSYqOc` title; BetterStack 2 off-axis; **HN nbHits 889**: **51136885 River-1-Base 2.66T/52.8B active 50.4x sparse (942p, base model, no GGUF)**, **51141956 Workhorses low-cost > Opus 5.5 on 28 coding tasks (64p)**, 51134807 ZeroLattice 95B 333 tok/s 2M ctx on RTX 5090 2.18bpw (11p, EncodexLabs, not us), 51144336 llama-hkv NVMe sparse KV (2p), 51141363 vLLM-Router agent scheduling (16p), 51144534 HarnessTax arXiv 2612.05657 (4p), 51143208 Unsloth Dynamic 3.5, 51133429 Local Coding Models, 51133348 State of LLMs 2026, 51141069 Neural-swarms, 51133830 swarm harness shutdown, 51144286 LLM-cache-audit; **Reddit blocked** (www new.json 403 189,908 B, old 302 0 B, Arctic Shift 200 49 B Technical difficulties); **Google Photos reachable; newest label Dec 31, 2026 2:37:19 PM -> Pull 8 = 1 capture `302`** (kept: LinkedIn Akshay Pachra, LastKV 1-layer shared KV 256K 5 GB->0.5 GB, 6->32 agents on H100 ~95%; third sighting with HN 51130214/basalt #5659) -> **302/302 triaged (83 kept, 219 skipped), 0 untriaged**; transient non-screenshot tiles (Dec 31 10:32 PM animal photo etc.) dropped on reload (method fault); **gates** start 29.6/16.45 GiB phys/commit, GPU 1,842 at 0%, end 30.79/18.30 GiB, GPU 1,862 at 6%, WSL Stopped, C 111 G / D 36 G, Ollama 11434 pid 58384. **Shortlist:** (1) re-target llama.cpp gated build row to newest tag at claim time (now b13883/b13884; v1.3.0 = `e805ea6e42` rolling from b13868; 1 asset) + `LLAMA_GRAPH_ARENAS_DISABLE=1` readback, confirm #36369 non-MMA only; (2) tool-call/grammar probes on existing build (#36476 numbers, #36481 LLGuidance, #36442/#36447 overrides, #36503 ple dtype) - within gates, no download; (3) edit Strata declaration for Qwen4 0.1.100 cluster, NO bump (#12357; Flash-Next 0.1.97; PR #12849 readback when Flash-Next moves); (4) edit HF/models block for Agnes 3.1 Flash/Pro + Xing4.1-Flash (watch, no engine path); (5) edit Ollama+ComfyUI declarations (#21164/#21186/#21182/#21174; #18795/#18802/#18803); (6) edit unslothai/llama.cpp fork watch (#1163/#1159/#1152/#1150/#1164); (7) edit Colibri declaration (#3702/#3703, probe gated). **Owed:** all 12-25..30 rows, Neutrino-2 GGUF, Dory2.0, Muse-Glimmer/Mistral 5 Nano/Cascade-3/Qwen4 pack, ComfyUI 8006, DeepSeek IQ1 #35712, #35890/#35949, SOLOS/SQ-10/SQ-15, display-to-iGPU cable, Sep 29 candidate tests, v1.3.0/b13883 build (now gated on Kevin at the newest tag). **Gated on Kevin:** newest llama.cpp build (>= b13883 at claim), Strata bump (not recommended), Colibri v2.5.0/#3689, Qwen4 pack (Strata Windows now fails v3.5), Muse-Glimmer/Mistral5N packs, Qwen-Image 3.5, ComfyUI 8006, Agnes 3.1 packs (no engine path), unchanged SOLOS/SQ-10/SQ-15/display cable/Sep 29 tests. `NEWS-2027-01-01.md`.

- **2026-12-31, daily scan (24.0 h): llama.cpp tags b13833-b13863 in the window (25 tags; newest **b13863** = 12-31T14:00:52Z, 35 assets, ggml 1.4.0 sync 13deddeab3 + #35838 mtmd image shapes + #35104 EXAONE reasoning; **tag-only b13865** = commit f1abd29bce #36382 jinja negative step, release 404, carries **#36418 "bump version to 1.3.0"** (merged 13:42:54Z, commit 578c60df0a) but **no v1.3.0 release** (releases/tags 404); master e805ea6e42 14:24:59Z #36381, 2 ahead; v1.2.0 unchanged; 97 items created): **#36267 misaligned MUL_MAT views FIXED in b13837**; b13836 #36126 CUDA fusion debug API; b13838 #35597 server do not share prompt across questions on non-causal decision models; b13840 #36333 jinja neg width; **b13841 #35929 native DFly2 drafting for HY4 Flash**; b13842 #36248 yield worker wake; **b13843 #35853 Anthropic /v1/messages streaming content-block lifecycle**; b13844 #33607 mtmd Granite Docling V2; b13845-49 SYCL (#35830/#35256 top_k_rows/#36144/#35472/#36010); b13850 #36316 Vulkan radix TOP_K; b13851 #35859 Vulkan Xe2 matvec; b13852 #36373 OpenVINO; **b13853 #36325 CUDA F16 overflow FA accumulators**; b13854 #36349 jinja sort; b13855 #36261 mtmd yasa2; b13856/57 metal (#36384/#36385); b13858 #36400 jinja default(); after b13865: **7d9b57b782 #36345 DFly2 with quantized KV cache + mmproj**, e805ea6e42; open: **#36351 server erases all context checkpoints between oldest and last checkpoint-min-step tokens on a side branch (gemma-3-270m b13842, 9065->1 cached; PRs #36375/#36415 retain) -> multi-turn reused row on build >= b13842 declares build + --ctx-checkpoints-min-step**, **#36342 MoE-cache timing side channel (628/630 recovered with cache on vs 45/313 off, RTX 3070 Laptop 8 GB b13793 --moe-cache-fit -np 1)**, **#36379 quantize_q8_0 ignores imatrix (Hessian+GPTQ cuts W8A8 KLD 31-36%, 0 extra bytes; twin ik_llama #3417)**, **#36378 PR -ctki cache-type-k-indexer** (Qwen4 top_k 2048 bit-identical, fixes #34068), **#36376 GPT-OSS midnight template date invalidates prompt cache (use --chat-template-file)**, #36328 Zen2 CPU crash in Unsloth fork build 13729 (fork caveat), #36365/6/8 /infill exceeds context (workaround -b < -c), #36410/#36330/#36335 HIP Windows AMD (not ours), #36331 PR CUDA few-row MMQ IQ on RTX 5070 Ti, #36322 Arc iGPU TDR, #36327 MXFP6_E2M3, #36336/#36337/#36346/#36352/#36354/#36355/#36362/#36369/#36374/#36387/#36389/#36390/#36391/#36394/#36395/#36396/#36402/#36403/#36406/#36404/#36409 sm_89 ptxas race not sm_120/#36412/#36413/#36419/#36420/#36421; **Strata ships v0.2.47** (12-30T15:16:12Z, 111 assets, 32.71 GB, Control+engines 0.1.99; universal ALL-GPU dynamic vision, Windows Defender clean architecture #12270, Qwen4 BF16 head, Mistral 5 Nano long prompt) **and v0.2.48** (created 12-31T13:00:26Z, published **13:44:14Z**, 59 assets, 19.52 GB, app 0.2.48, **Control 0.1.100**, engines **0.1.100** nemochonk/hy4/q4-lite, 0.1.99 dsv41/glimmer/inkling/ling32; **Windows CUDA `strata-engine` (Flash-Next/Qwen) STILL 0.1.97** build 233fe3b3d560+cuda13.0 680,746,609 B carried from v0.2.45; HIP 0.1.98 d339af10f773; control zip 64,521,326 B; **feed seq 174 generated 12:27:14Z, 77 min before page**; RTX 5070 Win 11 12 GB Qwen4 Compact 128K+MTP row code 137.2->142.4 prose 111.5->119.1 copy 292.7->326.0 4K PP 4,437 +3.8-11.4% 4/4 bit-exact; RTX 5090 Blackwell +31% 18/18 exact; TP=2 auto; NemoChonk continuous batching 512K-1M prefill 4.28-4.49x; 16 GB short-prompt 3.37x #12645; WDDM Hy4.1; Node 24.24.0 CVE-2026-111497; #12619; STRATA_DELTA_UPDATE=1; llguidance #12378/#12436; main 0ad1f3d24c 100 commits; **229 items created**): **#12357 open (c=3) keeps the bump blocked** (Flash-Next 0.1.97 sm_120 decode -23..-33%, prefill -23..-39%, RTX 5090 Laptop; 7900 XT 0.2.46/0.1.98 prefill -23..-25%) + **new Qwen4 v3.5 Windows CUDA load/prefill failure wave `hc_attn_up.weight is not a resident BF16 tensor`** (#12720 c=12 UD-Q4_K_XL RTX 3080 Laptop 16 GB, #12743 RTX 3070 8 GB UD-Q5_K_M, #12747 c=5 RTX 5080 16 GB, #12725 UD-IQ4_XS v3.5 RTX 5090 D), **#12767 0.1.99 re-reads borrowed slots from GGUF (40,286 MB expert reads / 292,219 MB OS reads on 89.7K prompt with all 10,240 slots in VRAM)**, #12766 conversation-spill-mib=0 dropped, **#12765 Flash-Next system prompt shorter than chunk re-read each new chat (#12162 fix Qwen4-only)**, #12736 Strix Halo Win Qwen4 0.1.99 vs 0.1.89 prefill -4.6% cache hit 70.7->46.5%, #12774 Muse Glimmer 0.1.99 sm_120 Linux prefill -12..-21%, #12750 GTX 1080 Ti IQ4_NL, #12775/#12782/#12740/#12786/#12785/#12729/#12724/#12727/#12722, **#12731 agent harness tools not attached on v0.2.47**, #12745 q4_lite 0.1.99 HIP gfx1031 token-soup after 151K, #12772/#12771 desktop opt-in; **Ollama v0.40.26 unchanged** (13 commits, 46 items): **#21145 GPU backend sampling per request**, **#21149/#21151 model load aborted when first client disconnects (3.1->5.7 s +84%)**, **#21122/#21124 truncated tool call -> HTTP 500 invalid tool call arguments instead of finish_reason length (GGUF template path)**, #21119 PR mmproj_offload false (addresses #21108), #21130 PR standalone /think tokens, #21161 crash, #21127 closed, #21141/#21160/#21159/#21155/#21154/#21128/#21138/#21137/#21133/#21132/#21131; **ComfyUI v0.50.0 unchanged** (4 commits, 21 items): **#18770 merged 09:24:31Z Qwen-Image 3.5 partner node** (t2i+edit 10 refs, standard/consistent/transparent; Hy3D deprecated), #18769 Windows ROCm gfx1151 Wan2.2 5B GPU timeout 0x117 with DynamicVRAM, #18786/#18787 3D VAE retry tile, #18788/#18773/#18775/#18777/#18778/#18776; **Colibri v2.5.0 unchanged** (0 commits, 16 items): **PR #3689 open Meta Muse Glimmer 1.5 30B engine** (dense 52-layer, SWA-2048, CUDA chain, vision, DFlash-2; closes #3526), #3687 closed, #3695 COLI_THINK_LOOP=1, #3694 Mistral 5 Nano thinking budget, #3696-#3698/#3693/#3685/#3684/#3686/#3690; **adjacent**: basalt 145 (**#5659 LastKV 1-layer shared KV**, #5651 Qwen4 NVFP4 8 GB RTX 5070 Laptop, #5658/#5647/#5645/#5643/#5640), ik_llama 12 (#3417 q8_0 imatrix, #3419/#3418/#3416/#3414/#3413/#3410), maya 24 (#2450/#2448/#2447/#2439/#2437/#2434 AVX-512 N/A), unslothai/llama.cpp 3, **seppia/tela search 422 (wrong org names - method fault)**; **HF**: tracked packs unchanged by sha+lastModified EXCEPT **AtomicChat/Qwen4-35B-A3B-GGUF d6be179a3b6b -> 8e0c58c2d6f9 CARD-ONLY** (two app-link commits, mod 12-30T19:28:28Z, 221 entries, total 1,052,473,529,970 B unchanged); unsloth Qwen4 e1bd2361e113 dl 50.6M, strata-engine Qwen4 7075570aadec, ISTA 5b8788d17dd2, unsloth Inkling 8078d149286e, ggml-org 3.6 52f9f9b8052f / 3.8 77ee938bb701, Xylolabs 2b358cf30fb1, Neutrino-2 1c3d929300a9/9e3823348611/e46a18d06103 unchanged; `strata-engine/Qwen3.8-Flash-Next-Strata` **unverified (error, 3rd scan)**; created 1000-cap sweep 12-30T08:53Z->12-31T14:28Z: Qwen4 13, Muse-Glimmer 13, DeepSeek-1214 12 (QuantWise-v5-Basalt, FITQ2-2.96bpw, BVT HYB E4M3, DSpine2-FLARE), MiniCPM 8 (MiniCPM-o 5.5 Uncensored/NVFP4/ROCmFPX), Gemma 8, Qwen3.8 5, **Strata 4 (new `Asystemoffields/*-StrataMoE` family)**, NemoChonk 3, Ling 3, Inkling 3, Hy4 3, **Dory 3 (MattBright Dory2.0-4B-CPU-optimised)**, Xylolabs GLM-5.4-Basalt, AtomicChat TinyASR wave, flintglass PrismPyTorch-27B; **arXiv ADVANCED to Thu 31 Dec**: cs.CL **81 new of 81** (61 cross), cs.LG **121 new of 121** (118 cross), parsed 81/81+121/121, every cited paper abs-verified (export API default max_results=10 - pass 50): **2612.47240 Dory2.0 4B: A Looped LM That Teaches Itself** (Gated DeltaProduct+attention, 1-4 loops, loop conditioning, depth distillation), **2612.48743 GGUFlash** (lossless spec decode of quantized GGUF: INT8 TC repack, row-invariant reductions, tape-and-fold recurrent rollback), **2612.48839 InvariKV** (bit-reproducible long reasoning with 4-bit evicting cache; vLLM reproducible 8-10x slower; AIME 38-47/60 load shift), **2612.47715 quantisation preserves accuracy not resistance to pressure** (61 files, 7 models, flips cancel), **2612.47438 SignoffBench** (small models request approval 45% of should-stop, omit decisive fact 44%), **2612.47719 silent tool failures** (real 45% vs fictional 6% recovery), 2612.47551 DECAF, 2612.47899 RASC, 2612.48709 COAL, 2612.48623 CacheUp, 2612.47304 MemProp, 2612.49042 asking vs confirming, 2612.48034 WaveFit INT4 KV, 2612.48579 MambaMolt, **2612.48787 LoopEdit** (single-token weight edit breaks greedy loop attractors 79-88% re-enter without), **2612.48999 Reprise** looping reasoning LMs, **2612.49111 unlearning in looped LMs**, 2612.47585 recovering pruned MoEs, **2612.47706 DStretch** block-diffusion drafter 7->14 tokens, 2612.47627 PA-Tree, 2612.48261/#48089/#47508/#48128/#49109/#48556/#47407/#48821/#47898/#48925; **YouTube 14 handles, in-window**: **TensorGarage 12** (bubEy2Z6dP0 MiniCPM-o 5.5, 2b2iwBf1ekQ GLM-5.4 refuses 25/32, NDEs3VzM54s Sholto Douglas guardrails, HHS2qNd4I40 NemoChonk GSQ-RCO TB/DeepSWE >=2.75 bpw 98.7%, dau3IVoWyjs GLM-5.4 vs Opus 5.6 12GB, **by42tlMF1uE Qwen4 N-gram table offloaded to SSD 3-bit in 18 GB**, **1zsNpsZhGQ0 llama.cpp switches Intel Arc Battlemage** (half-precision kernel needs head 256 with >=6 Q/KV heads, else up to 72% slower; unset bit-identical), **oiEiB317oNI prompt warnings broke Gemma4 MMLU-Pro 4/20->0/20** (soft warning at 70% budget, DeepSeek 742->485 chars), _3_h-V4mgu4 Qwen4 vs Lean, V5vYlVuwyc8 abliteration breaks math, bka7JajYhnQ guardrails, MP2Qkhk8Q5g cost), **FahdMirza** aQlUsYzGAyA (Colibri NemoChonk 95B 37 GB GSQ-RCO single GPU 177 tok/s TTFT 1.4 s), G6ZMcwu2_WQ MiniCPM-o 5.5; **JunkGPULab** SmmNaZ-YzYk (ChatGPT Skydive $100/mo vs 2x P100 local, not clean race); AgentModeHq 26Kuh3J1zmE Meta uncensored 30B vs Qwen4; BartExplainsLocalAI Year In Review; BetterStack 3; TechWithTim; noplacelikelocalhost Best of 2026; **HN nbHits 1,120** (1000 fetched; 120 oldest not): **51130858 Batch-Invariant LLM Serving by Fixing Reduction Order in GPU Kernels (arXiv 2612.41668)**, 51130729 local engine compare M4 Pro 3x, 51132881 Good Enough Mac, **51130214 LastKV 1-layer shared KV**, 51131794 GNU "Please Do Not Install Code Generated by LLMs" 63p, 51132561 BeeHerd, 51131150 Triolet 1.7B ternary 355 MB, 51132283 Agentic Design Patterns, 51129875 CA image tagging law 156p, 51129499 t3-teamkit, 51130252, 51132513 Epoch compute, 51132596 TinyASR; **Reddit BLOCKED** (new.json 403 1,522 B, Arctic Shift 500 49 B); **Google Photos relay reachable; newest label Dec 30, 2026 11:26:56 PM -> Pull 7 = 1 capture 301** (FB pool-cue A-joint diagram, skipped; **base64 text written first, decoded 401,736->301,300 B**); **277-298 triaged: 6 kept (282 Dubibubi Sonnet 5.6 subagent army vs Opus 5.6 overlay 57.6 vs 52.1%; 285 r/LocalLLM Basalt review Qwen4 35B unquantized .basalt 150K ctx RTX 5080 16 GB + 32 GB: 4,713 prefill / 252+ decode at 107K; 287 @chepurnk ADEs taxonomy + git worktrees for parallel agents; 292 @tobias.haas_ Muse Glimmer 1.5 vs Qwen4 vs Mistral 5 Nano RTX PRO 6000 96 GB vLLM/Basalt table 300/300 tool calls, 0/0 foreign leaks, Qwen4 26/54 word leaks, 240K prefill 10 vs 50-56 s, DFlash-2 single 67->113 / 64x 2449->649; 295 @thedelost Harness Loops & Graphs; 296 @0xCodez Software Factory 4-bot lead/builder/verifier/gardener), 16 skipped (277-281/283/284/286/288-291/293/294/297/298/301)**; **301 of 301 triaged: 82 sidecars, 219 skipped, 0 untriaged**; harness-lab commit **ae4189c** pushed; **gates** start 30.44/19.58 GiB phys/commit, GPU 1,903 at 0%, end same, WSL Stopped, C 107 G / D 36 G, Ollama 11434 pid 58384. **Shortlist:** (1) edit llama.cpp gate to **b13863** / tag-only **b13865** (+ v1.3.0 bump #36418, no v1.3.0 release) with tag map + VOIDs (#36351 erasure + #36375/#36415, #36342 timing side channel, #36379 q8_0 imatrix, #36378 -ctki, #36376 midnight, #36345 master-only DFly2 quantized KV+mmproj, #36267 fixed); (2) edit Strata declaration **v0.2.47+v0.2.48** (Control 0.1.100, engines per platform, Flash-Next Windows CUDA still 0.1.97, feed 174, 77 min early) with bump-block (#12357; Qwen4 v3.5 hc_attn_up wave #12720/#12743/#12747/#12725; #12767/#12766/#12765/#12736/#12774/#12750/#12731/#12745; RTX 5070 Qwen4 Compact +3.8-11.4% claim); (3) gated build at newest llama.cpp tag at claim time (>= b13863); (4) edit HF log (AtomicChat card-only move; 1000-cap created clusters; strata-engine Qwen3.8 unverified 3rd scan); (5) edit Ollama (#21145/#21149/#21151/#21122/#21124/#21119/#21130) + ComfyUI (#18770 Qwen-Image 3.5, #18769) + Colibri (PR #3689 Muse Glimmer); (6) edit arXiv/agent-harness block (2612.47240/48743/48839/47715/47438/47719/48787/48999/49111/47706/47627/48623; HN 51130858/51130214/51131794/51132596; GP 292/285/287/296); (7) gated image track (Qwen-Image 3.5 staging), Colibri probe (#3689 source build), Qwen4/Muse/Mistral5N packs gated. **Owed:** all 12-25..30 rows, Neutrino-2 GGUF, Dory2.0, Muse-Glimmer/Mistral 5 Nano/Cascade-3/Qwen4 pack, ComfyUI 8006, DeepSeek IQ1 #35712, #35890/#35949, SOLOS/SQ-10/SQ-15, display-to-iGPU cable, Sep 29 candidate tests. **Gated on Kevin:** newest llama.cpp build, Strata bump (not recommended), Colibri v2.5.0/#3689, Qwen4 pack (Strata Windows now fails v3.5), Muse-Glimmer/Mistral5N packs, Qwen-Image 3.5, ComfyUI 8006, unchanged SOLOS/SQ-10/SQ-15/display cable/Sep 29 tests. `NEWS-2026-12-31.md`.
- **2026-12-30, daily scan (24.0 h): llama.cpp tags b13802-b13816 (12 tags; newest **b13816** = commit 2fead039fe #36072 HIP gfx1011 RDNA1, published 12-30T14:21:13Z, **2 assets cudart-only**; newest 36-asset release **b13815** 10:31:19Z #35836 Vulkan 2-row K-quant MMVQ Intel Xe2 Mesa; b13807 1 asset; absent b13803/b13811/b13814; master 2a9fb59e7b 13:56Z **17 ahead**, 32 commits b13801..master; v1.2.0 unchanged; 96 items created): #36163 b13802 CUDA small-K MMVQ, #36206 b13805 jinja loop.changed, #33411 b13806 HIP wmma/mmq-few, #35735 b13807, #35700 b13808 disk prompt cache files 0600, #36133 b13809 media marker, #36115 b13810 mtmd depthwise conv, #36281 b13812 OpenVINO, #33537 b13813 dflash reserve fix, #35836 b13815, #36072 b13816; untagged on master: **#36149 common fit a MoE cache on iGPU when model does not fit RAM** (13:55Z), #36307 quantize overrides, #36220 LFM2 chat, #36041 Vulkan BF16, #36294 convert --mtp, #35351 SYCL; **#36283 PR q2_0 subnormal fp16 scales (1/d=inf corrupts codes)**, **#36297 PR CUDA Q4_K MoE MMQ** (>=512 vals/row, prompt processing), **#36292/#36310 CPU GELU fp16 table max err 2.01e-3**, **#36309 PR re-enables mid-prompt checkpoints** (reused axis), #36231 SWA cells not purged in prepare(), #36285 RoPE freq_factors OOB, #36267 misaligned MUL_MAT views, **#36311 ROCm gfx1201 ~489 MiB peak VRAM regression b13815** (Qwen4-35B-A3B prefill), #36250 Vulkan Qwen4 assert, #36246 Vulkan hang Intel Arrow Lake i915 16k, #36218/#36220 LFM2 checkpoint, #36236/#36262 no-chat-input-special, #36237/#36238 rerank scores, #36268 MongrelKV, #36295 dspark detect, #36301 int64 schema, #36315 logit bias IDs, #36299 embedding batch reservation, #36290 LoRA MoE cache, #36241 qwen3 F32 output, #36252 Gemma 4 E4B thinking enable_thinking false, #36225 IQ2/IQ3 zero balance, #36243 prompt tokens before slot; **#36112 closed unmerged**; #36108 (+PR #36160 c=2 12-30T10:47Z), #36124/#36127, #36131, #36100, #36110, #36145, #35042, #36187/#36188, #36199 open; **Strata ships v0.2.46** (created 12-29T19:45:37Z, pub 20:15:00Z, commit d339af10f7, 48 assets 8,998,291,455 B, app 0.2.46, Control **0.1.98**, **engines 0.1.98 Linux AMD packages only - NVIDIA CUDA/Intel SYCL carry 0.1.97**, inkling2/ling32 0.1.83, feed **seq 172** gen 19:45:39Z; notes ROCm 7.14.1 #12253/#12266/#12273/#12278, #12264 Mistral 5 Nano long prompt, #12265 RDNA4 non-finite, #12271 Qwen4 BF16 Engram, **#12233/#12236 closed** with v3.5 pins updated but CUDA BF16 output.head "in v0.2.47", #12263 Glimmer drafting, #12262, #12255, #12251; RTX 5070 Win11 12 GB verified Control 0.1.98 + carried 0.1.97 q4_lite 253.7 PP/99.5 TG 13/13) and **tags v0.2.47** (d165d9811801 -> commit 03bfd7fa6b 12-30T05:06:27Z "bump versions ... engine/control 0.1.99", **release 404**, master head) while **#12357** (open, 2c): Flash-Next 0.1.97 CUDA13 sm_120 RTX 5090 Laptop 24 GB **decode -23..-33% (UD-IQ4_XS 64→49.6, IQ3_S 86.1→57.8), prefill -23..-39%, MTP accept -5..-6pp vs 0.1.94**; AMD comment RX 7900 XT 0.2.46/0.1.98 **prefill -23..-25%** (decode slightly faster), not fixed by GDN flags; **#12454** Flash-Next sm_86 prompt reads PCIe-copy bound fixed ~4-11 s per fresh prompt (94% wait copy) even experts in RAM ("its fixed" commenter: Q4_XL→Q4_KS), **#12463 PR win32 WDDM startup crash chain** (auto KV-spill ceiling omits arena+pin reserve), **#12447 Control 0.1.98 rewrites explicit --prefill 4096 to auto** (-14% 16K prefill), **#12337/#12317 0.1.97 --spec 1 native-IQ death spiral**, #12427/#12518/#12433 Win 0.2.46 icacls Access denied, #12475 port_is_bound, #12551/#12417/#12320 Qwen4 load, #12342/#12355 garble, #12406 --kv-resident dropped, #12412 SSD spill silent, #12438 GGUF path, #12378/#12436 masked JSON drafts, #12543 Hy4.1 262144 garbage, #12506, #12493, #12280 NemoChonk -9.7%, #12285 q4_lite -17%, #12360/#12377/#12437 gfx1201, #12479 cuMemHostAlloc, #12508 RTX 2080 Ti IMA, #12379 P40, #12396; 300 items created: **#12233/#12236 closed 12-29**; #12221, determinism cluster #12205/04/03/02/01, #12196 c=8, #12148 c=6 open; **Ollama v0.40.26 unchanged** (67 items): **#21117 CUDA OOM regression**, **#21108 0.40.26 large-context + DFlash draft spills to CPU (46/53 layers, ~5x slower)**, #21116 PR Windows last-good CUDA backend, #21113 vision fill, #21109 ignore_eos, #21115 TTFT/precise rates, #21085 20B local Auto review, #21095 blob upload scope, #21086 repair, #21100/#21098/#21078 tool args, #21093/#21090/#21096/#21092/#21088/#21110/#21112, #21071/#21103 closed; **ComfyUI v0.50.0 unchanged** (27 items): **#18751 text encoder stays in VRAM - Z-Image hires 1536² OOMs on 24 GB**, #18741 no DynamicVRAM default on ROCm <10.1, #18765/#18747 RAM pressure cache, #18760 MoEExperts int8_tensorwise orig_shape, #18759, **#18758 fp8_linear mutates input in-place**, #18755/#18754 DynamicPrompt, **#18739 default-on OpenPixelMark watermarking in VAE Decode**, loader batch #18767/#18766/#18764/#18762/#18761; **Colibri v2.5.0 unchanged** (18 items): **#3679/#3678 Metal nemochonk chunk buffers never freed ~840 MB/prompt**, #3675 early MoE routing, **#3674 F-Secure flags v2.5.0 Windows installer Drop.Win32.FakeProgSelfRun.11138744 (SHA-256 matched)**, #3670, #3682 Blood port, #3672/#3671/#3677/#3676, #3665 closed; adjacent basalt 178 (**#5506 Windows admission-time commit-headroom check, #5489 WDDM post-alloc VRAM guard, #5474 Glimmer C=16 batched DFlash-2 +61-77% bit-exact**, #5514, #5511, #5483), **seppia v0.9.0 #728 ground-up rewrite**, #729 Windows GPU clock drops ~7 s after last request, #727/#721/#717/#703, tela 45 (#619 false OOM RTX Spark, #627 512 GB Windows Ref2VA OOM), ik_llama 15 (#3407 dsv4 reset, #3401 AVX2 DeltaNet, #3398 CPU affinity Windows), maya 32, llmfit 7, unslothai/llama.cpp 38 PRs (#1138, #1132, #1130, #1129, #1124, #1121, #1118); **HF 3,992 created (lower bound, 4x1000 cap)**: **Xylolabs Qwen4 GSQ-RCO 28b8dd1b17c4→2b358cf30fb1 adds imatrix.gguf 389,173,984 B** (IQ2_S 13.39, IQ3_M 18,172,199,168, IQ4_XS 20,323,000,576, IQ3_S 16.61, IQ3_XXS 15.54, Q2_K_XL 14.46), unsloth Qwen4 e1bd2361e113 71 files dl 50.6M, other 13 tracked unchanged, strata-engine Qwen3.8 unverified; waves MiniCPM-o 5.5 (openbmb int4, Xylolabs, litert, Blackfrost, AXERA, FlagRelease, IteraCompute), Muse-Glimmer 1.5 30B, MiniCPM5-15B-A2.5B, Qwen4-35B-A3B, Dory 2.0, DSV4.1-1214, Hy4.1, NemoChonk; new **mobius-1-flash (Xylolabs 12-30T00:59Z), OAra-Instinct-2, pplx-decider-flash v1.3, DT-OCR 1.0**, Lemon-pi; **arXiv ADVANCED Wed 30 Dec**: cs.CL **65 new of 65** (38 cross, 91 repl), cs.LG **119 new of 119** (98 cross, 169 repl): **2612.45641 Did My Change Break the Agent?** (τ-bench 2.0 retail, 28,500 conversations, 13 changes: 2-pt threshold single before/after called **52-73% of do-nothing changes** a gain/loss), **2612.45939 Does Looping Really Reduce CoT Length** (6 models, weight-tied Shared vs untied Expanded), **2612.45785 BaseQuant** (per-tensor optimal format imatrix+GPTQ), **2612.46042 FLASHLight** (W4A4 draft suffix decay on DFlash/DSpark), **2612.47059 Bifocal** (near-private ring + far-shared target KV), **2612.46404 HARP** (MoE channel pruning capacity), **2612.46444 RelaySpec**, **2612.46599 DStream**, **2612.46491 Deterministic Addresses Constrain Reads** (conditional-memory deletion boundaries), **2612.45573 BRACE-KV**, **2612.46746 LossSlice**, **2612.45922 PREVENT**, **2612.46851 Firefly Effect**, **2612.46406 SPOF-Bench**, **2612.46964 RealCodeBench**, **2612.47105 EchoCUA**, **2612.45716 Deleted Rare Successes**, 2612.45616, 2612.46551 SLIM-Q, 2612.46720 Audited Drift Certificates, 2612.46545 ExecSafe, 2612.46553; **id/title join fault**: naive zip put "Where Should Capacity Go?" on 2612.46356 (abs = "Demystifying Maximum Attention-Logit Dynamics in Muon Training", a replacement); per-entry dt/dd parse self-validated 65/65 and 119/119; **YouTube 14 handles swept**: AgentModeHq `RaqvDDQbsFk` 12-29T19:38Z Qwen4 Unbound vs Muse Glimmer 1.5 30B (SQL audit: Qwen4 4x per-token but 157.7 s wall vs Glimmer 35.4 s; 14,606 vs 5,002 tokens), KernelDeep `AYp_fyEol3c` 12-29T15:25Z "Qwen4 35B on 16 GB RAM at 95% BF16" (claim unverified - no method in captions) + Atomic Chat Hy4.1 Flash 219B on 12 GB + 36 GB Engram refusals 83→~0%, The Lazy GPU `y519nAK5QAU` 12-29T15:30Z 4 checks (4090 21→146 tok/s, 3060 42→76, 4x4090 7→100), Cian Mag `QLYMNgbPKlw` 12-29T16:00Z cloud vs local; Bijan Bowen 2 off-axis; **HN 1,071 stories**: **51111346** Qwen4 dual-2080-Ti quant matrix (4p), **51108937 Your Harness Sucks** (21p), **51105589** Ask HN context compaction (5p), **51116555 Qwen-Image-3.5 released** (11p), 51114921 Anthropic shadow swarm (2p), 51105804 StrixFold DSV4.1 2x Strix Halo (2p), 51110394 Lemon-pi pi plugin (2p), 51114516 Awesome-Loop-Transformers; keyword llama.cpp/GGUF/KV 0; **Google Photos relay reachable; newer captures Dec 29** (7:58:28 PM, 8:40:16 PM + "Photo Stack - Landscape - Dec 29, 2026, 9:05:03 PM - 4 photos" = **6 captures, Pull 6 pending**, raw max 298 Dec 28 7:13:38 AM); **triaged 242-253** (12, Android Termux llama.cpp Dec 25): **5 kept 243/245/248/252/253** (243 chat E4B heretic Q4_K_M "cutoff date"→"January 2025" 258 tok 1m2s 4.13 tk/s; 245 E4B load 3.2 s + warnings `212 '</s>'`/`50 '<|tool_response>'` not control-type, `</s>` removed from EOG, 100 tok 8.21 tk/s; 248 Huihui-Qwen3.5-9B-abliterated Q4_K_M **KleidiAI no q5_K kernel**, `n_slots=4 kv_unified=true` despite `-np 1`, prompt 0.69 tk/s; 252 `-hf` error `gguf_init_from_file: failed to open GGUF file ''` + `exactly one out of metadata, path_model, and file must be defined`; 253 gemma-4-12B QAT heretic Q4_0 same token warnings), **7 skipped 242/244/246/247/249/250/251**; **253/298 triaged, 69 sidecars, 184 skipped, 45 untriaged (254-298)**; **Reddit blocked** (new.json 403 189,908 B; Arctic Shift 301 178 B); **gates** start 32.33/21.21 GiB phys/commit, GPU 1,832; end 31.57/20.65, GPU 1,834 at 4%, WSL Stopped, C 116 G / D 35.4 G, Ollama 11434 pid 58384. **Shortlist:** (1) edit llama.cpp gate to **b13816** (2-asset cudart) / b13815 36-asset + tag map + #36283/#36297/#36292/#36310/#36309/#36231/#36285/#36267/#36311 readbacks + #36149 untagged; (2) edit Strata declaration **v0.2.46 (Control 0.1.98, engines 0.1.98 Linux-AMD only; CUDA carried 0.1.97; feed 172) + v0.2.47 tag-only 03bfd7fa6b (release 404)** with **#12357 Flash-Next 0.1.97 regression bump-block/VOID** + #12447/#12337/#12317/#12463/#12427/#12454; (3) gated build at newest tag (>= b13816 at claim time) for #36297 + #36283 + #36309; (4) edit HF (Xylolabs 2b358cf30fb1 +imatrix, 3,992 created, waves, new models); (5) edit Ollama (#21117/#21108/#21116/#21113/#21109/#21115/#21085/#21095); (6) edit arXiv/agent blocks (2612.45641/45939/46042/47059/45785/46404/46444/46599/45573/45922/46851/46406/46964; HN 51108937/51105589/51116555/51111346/51110394/51105804); (7) gated image track (#18751/#18758/#18739/#18755) or Colibri v2.5.0 probe. **Owed:** all 12-25..29 rows, Neutrino-2 GGUF, Dory2.0, Muse-Glimmer/Mistral 5 Nano/Cascade-3/Qwen4 pack, ComfyUI 8006, DeepSeek IQ1 #35712, #35890/#35949, SOLOS/SQ-10/SQ-15, display-to-iGPU cable, Sep 29 candidate tests. **Gated on Kevin:** newest llama.cpp build, Strata bump (not recommended), Colibri v2.5.0, Qwen4 pack, ComfyUI 8006, unchanged SOLOS/SQ-10/SQ-15/display cable/Sep 29 candidate tests. `NEWS-2026-12-30.md`.
- **2026-12-29, daily scan (24.0 h): llama.cpp tags b13755-b13801 (18 tags, 16 releases - b13761 and b13782 tag-only; newest **b13801** = master 2342220a62, 36 assets; 70 items created): **#33248** b13758 disk-backed host MoE cache `--moe-cache-host-mib` (512 MiB pinned chunks; MoE cache engages only `-ub` <= 32, falls back to mmap at `-ub 1024`); **#36012** b13789 RoPE K-shift attn_factor fix (**#35930 VOID lifts at b13789**; context-shift only); **#34469** b13791 `--swa-full` keep-all (issue **#36076 closed** 12-29T12:09Z by reporter citing it, not retested on a release); #36141 b13797 jinja join any type (fixes #36140); #34909 b13800 AMX free; #36177 b13795 BitNet b1.58; #36005 b13799 K-EXAONE MTP; #35548 b13761 tag-only F8_E4M3 few-row MMQ; #34978 b13782 tag-only Metal fa-vec; #36036 b13793 DSV4_HC (already bench-flat vs b13762); #35585 b13759 `llama serve` no model; #34310 b13760 CUDA pipelined quant MoE MMQ (0-asset release); absent tags b13756/57/64/65/67-69/72/75-81/83-88/94/96/98; master == b13801; **new #36187/#36188** Windows shared GPU memory ~half RAM + `cudaHostRegister` of saved prompt cache -> OOM (Qwen4-35B Q3_K_XL, `-ncmoe 26 --moe-cache-mib 3000 -ub 2048`, our flag shape; PR skips temp host registration on Windows), **#36199** SWA unified KV multi-ubatch drops cells (gemma-3-270m F16 M4, n_seq_max 4, >512 tokens, 13/20 logits differ; `-np 1` likely clean), #36124/#36127 K-quant d-underflow open, #36108/#36160 deadlock open, #36051/#35476 open; PRs #36193 AVX2 Q4_K (no-AVVXNNI only), #36131 DFlash2 tree `--spec-draft-tree-nodes`, #36153/#36149/#36164/#36189/#36194/#36154/#36138/#36134/#36130/#36198; **Strata ships v0.2.45** (created 10:31:33Z, pub 11:55:40Z, 98 assets 34,988,190,649 B; app **0.2.45**, Control **0.1.97**, engines **0.1.97** for strata-engine/dsv41/glimmer/hy4/nemochonk/q4-lite, **inkling2/ling32 stay 0.1.83**; feed **seq 171** gen 10:24:53Z 1h31m before page; Windows cuda13 main engine 680,746,609 B build **233fe3b3d560+cuda13.0** = master commit 233fe3b3d5; Hy4.1-Flash 4-vendor rewrite, Desktop app redesign, Harness 0.4.0, WinGet `Niko1221.Strata`, 70% CPU vision cap; **RTX 5070 12 GB Compact+MTP vendor row 0.2.44->0.2.45: 8K 3,063/122->3,155/121, 32K 2,921/128->2,991/133, 128K 2,580/119->2,616/126**; #12148 WDDM prefill fix **still open PR**, #12159 open; 130 items created): **#12233** Unsloth Qwen4 v3.5 not recognized (import exit 5, Qwen4 pins pre-v3.5; shard1 24,719,106,144->25,096,552,544 B, output.weight Q6_K->Q8_0) -> **v3.5 staging blocked in Strata app**; #12236 Qwen4 UD-Q8_K_XL output.weight fail; **#12221** Flash-Next 0.1.94 truncates literal `</parameter>` in tool args (q4-lite preserves); **determinism cluster** #12205 Flash-Next concurrent request reverses token 5 with `--deterministic`, #12204 Hy4 RAM restore token 2, #12203 DS4 order, #12202 NCX resume, #12201 Qwen3.6 FP4, #12144 dump-logits, #12133 SYCL; **#12248** q4_lite 0.1.97 RX 6800 XT Win11 -26-29% prefill/-26% decode; #12253 Linux HIP 0.1.97 segfaults (libhsa); #12246/#12259 macOS 0.1.97 failures; #12196 DFlash2 env no bump/no log; #12158 hy4 0.1.95 SQ packs bad magic; #12238 --mtp-q4 default proposal; #12198/#12199/#12200/#12208/#12231/#12146; no bump for this box; **Ollama v0.40.26 unchanged** (48 items): **#21038** PR auto MoE cache (Linux CUDA, 1 slot, experts >= 2x VRAM, ctx <= 16K, 80% CPU misses, /api/ps counts CPU experts), #21027 PR machine-code CUDA kernels, **#21046** qwen4 parser drops reply after literal `<tool_call>` with no tools, #21039 parallel calls split in Responses history, #21024/#21040; **ComfyUI v0.50.0 unchanged** (22 items, 19 PRs): **#18735** EasyCache malloc_graph allocation corruption (models wrapping DIFFUSION_MODEL: MiniMaxH3/LTXAV/Krea2/QwenImage21) + in-place input mutation (fixes #18492), #18736 spark-attn-adaptive, #18724/#18721 mapped checkpoint/safetensors staging, #18726 H3 keyframe conditioning after latent resize; **Colibri v2.5.0 release object landed 12-28T15:20:13Z, 95 assets** (desktop installers Win/dmg/deb/AppImage unsigned, `colibri launch` engine packages, NemoChonk-Nano 95B-A7B, Hy4-Flash 220B, Amazon Ergo 1.1T, Qwen3-ASR; 4-8 GB Qwen4 keeps CUDA chain; #3662 P5200, #3647 Radeon 8060S, #3651/#3652 Turing); **HF**: unsloth Qwen4 `61e125a455 -> e1bd2361e113` README-only 12-29T06:20Z (v3.5 payload unchanged, dl 48.94M); **Xylolabs Qwen4 GSQ-RCO `0af6be4973 -> 28b8dd1b17c4`** adds **IQ3_M 18,172,199,168 B, IQ4_XS 20,323,000,576 B** (24 files); 555 GGUF created (lower bound, 135 hits), Dory2.0/NemoChonk/Qwen4/Muse derivatives; 13 tracked unchanged; strata-engine Qwen3.8 401 unverified; **arXiv ADVANCED to Tue 29 Dec**: cs.CL 142 new (419), cs.LG 288 new (941): **2612.42290 DSpine2** (matches Strata #12231), **2612.41716 Solo or Spawn** coding-agent delegation, **2612.41823 Will It Flip?** greedy flips, **2612.44250 silent library changes distort multilingual eval**, **2612.43567 Loop-Aware Compression looped MoE (GGUF)**, 2612.41996 spec decode looped, 2612.43858 Noted Not Checked, 2612.42216, 2612.45079 LEND, 2612.44913 KV-Kashin, 2612.42842 PinForge, 2612.43779 TurboDecode; **YouTube 5 in-window** (en-orig read): Junk GPU Lab `q1N5hxv9Bo0` P100s "404 engine" Qwen4-35B up to 429 tok/s vs llama.cpp 45 (2x P100 16 GB 175 W, 404 engine rebuilt from Strata multi-card engine; 36 of 80 hit 404; own build, second-hand), Luke's Dev Lab `V2ZyPWlQ_jE` NemoChonk Nano 95B-A7B on Strata RTX 2000 Ada 16 GB: Compact 34.5 tok/s/98% (2 wrong), Ultra 33 tok/s/99/100, Ultra clean at 1M depth vs Compact misses (75% depth 2/3, 128K 1/3); RepoChad `JRjPBrET2ZA` uncensored Dory 2.0 <3 GB 4-bit, 4 loops 58.6 vs Qwen3.6-35B 58.4 (13 tests), picks Q4KM 4 GB/Q6K 6 GB/Q8 8 GB, Ollama/LM Studio can't load yet (#32766); No place like localhost `yqIbj4kvylo` QEngine (Qdrant) with Muse Glimmer 1.5 30B Int4 on Titan, default ctx 26,144, hardcoded 8/4-bit KV no knob, 132 tok/s vs Basalt NVFP4 100-130; Tech With Tim `N4kxczBCJMU` uncensored Ollama explainer; 22 handles unresolved; **HN 185 unique**: **51103021** Ask HN software factory (32p, 56c; Claude/Codex already factories, orchestration burns tokens), **51101985** Anthropic removes device-scanning Claude feature (247p, 91c), 51095366 State of the Swarm Q4 2026, 51088806 swarm arXiv 2502.08787 (1p), 51102408 AmaFloat Qwen4 no-quant 4 GB laptop (README 404; vellmore Mistral5N IQ3XXS 3080 Ti laptop ~55 tok/s in Strata), 51089856 Unsloth v3.5 docs (UD-Q4_K_XL 24.5 GB, KL 0.0096), 51101577 Pendulum; **Reddit blocked** (new.json 403 189,908 B, old 403 1,522 B, Arctic 301; web search Exa no results) -> no [RD] item; **Google Photos relay reachable**: newest **Dec 28 4:04:32 PM** (new captures, Pull 5 pending); triaged **218-229** (7 kept: 220 design galleries, 221 jcode Rust harness 24,011 stars 10 sessions 62 MiB, 224 Ellumia path tracer 60 fps RTX 5070 Ti, 225 M1 Pro 32 GB Qwen4 28->105 tok/s method unposted, 226 design resources, 228 8 GB M1 local models, 229 linroex agent-log Harbor eval Mistral 5 Nano > Glimmer > Qwen4≈Inkling; 5 skipped); 229/292 triaged (57 sidecars, 172 skipped), 63 untriaged (230-292); harness-lab queue files updated; **adjacent**: basalt #5332 (0.12.0 Qwen4 NVFP4/Q8_0-PLE decode 31-49% slower one RTX 5070 Ti 16 GB RAM-resident experts), #5328 cost-aware evict, #5335 Windows unbuffered spilling reads; seppia **v0.8.7** + #699 (4090 Win11 Qwen4 GGUF+DFlash2 slots 256->177, decode -36/-46%), #695 (3090 1M Qwen4 slots 112/256, -41%), #693 Inkling crash; tela H3; Avalon #229; ik_llama #3389 Qwen4 exact decode stack CPU/MTP, #3384, #3386 SYCL concat overflow; maya #2393 maya-glimmer, #2392 DSV4.1 EXL3 76.3 tok/s, #2389/#2388; llmfit #1528/#1530/#1523; unslothai/llama.cpp #1091 Qwen4 repeated answers with 2 chats (fixed-order top-k), #1093 8-bit K/V Qwen4, #1096 Metal M5 Qwen4 1.2-1.3x, #1099 >32,767-token prompt hang; **gates** start 33.51/23.48 GiB phys/commit, GPU 1,846; end 32.59/22.54, GPU 1,812 at 0%, WSL Stopped, C 110 G / D 36 G, Ollama 11434 pid 58384. **Shortlist:** (1) edit llama.cpp gate to **b13801** + tag/release map + #35930 VOID lift b13789 + #33248 host-cache ub<=32 + #34469/#36076 closed-unretested + #36187/#36188 + #36199 + #36124/#36127; (2) edit Strata declaration/VOID for **v0.2.45/0.1.97** (no bump; #12233/#12236/Qwen4 v3.5 block, #12221, determinism cluster, #12248/#12253/#12246/#12259, #12148 open PR, inkling2 0.1.83); (3) gated b13801 build + `--moe-cache-host-mib` pair `-ub 32` vs `512`; (4) gated **Colibri v2.5.0** probe (95 assets); (5) edit Ollama declaration/tool-call block (#21046/#21039/#21027/#21038); (6) edit HF/Qwen4 v3.5 + Xylolabs IQ3_M/IQ4_XS row; (7) edit arXiv/agent-harness + GP cross-checks (2612.41716/44250/41823/42290/43567/43858, HN 51103021/51095366/51101985, GP 221/229, ComfyUI #18735/#18736). **Owed:** all 12-25..28 rows, Neutrino-2 GGUF, Dory2.0, Muse-Glimmer/Mistral5N/Cascade-3/Qwen4 pack, ComfyUI 8006, DeepSeek IQ1 #35712, #35890/#35949. **Gated on Kevin:** b13801 build, Strata bump (not recommended), Colibri v2.5.0, Qwen4 pack (Strata blocked), ComfyUI 8006, unchanged SOLOS/SQ-10/SQ-15/display cable/Sep 29 tests. `NEWS-2026-12-29.md`.
- **2026-12-28, daily scan (24.0 h): llama.cpp tags b13733-b13755 (21 tags, 20 releases,
  **b13755 tag-only** release 404 commit 2da0b02475 #35798 plamo2 ssm_out, b13746 and b13750 do not exist; newest release
  **b13754** 14:20:01Z 12 assets #36068 MMVQ config refactor "no change vs master"; b13734 4 assets, b13752 1 asset; master
  5f59ddd5a9 #36114 2 ahead of b13754; v1.2.0 unchanged; 21 commits, 70 items created): **#33975** opt-in BF16 activations
  now TAGGED first **b13733**; **#32458** sampling fast path now **b13735**; **#35898** server saves outgoing conversation
  to prompt cache **b13744**; **#36083** scheduler reservation after image embeddings **b13745**; **#35361** CUDA BF16
  Inkling SiTU/depth-mix fusions **b13743**; #33869 converter LoRA halves **b13751**; jinja #36069 b13751 / #36066 b13749 /
  #35831 b13747; SYCL batch; new **#36124** + fix PR **#36127** open: llama-quantize K-quant (Q4_K/Q5_K/Q6_K) fp16 scale d
  underflows to 0 for small blocks (max|w| < ~1.2e-4 Q6_K / 1e-5-2e-5 Q4_K/Q5_K, weights erased; floor 2^-24 fix, normal
  output byte-identical; our q2_0 not K-quant) -> quantizer-build declaration; **#36076** --swa-full + RAM prompt cache
  silently changes output (5/8 answers, logprob shift 1.744 vs 0/8) -> VOID; **#36108** --swa-full sharing prefix deadlock
  -np 4 (3/3, -np 1 unaffected) -> VOID for multi-slot; #36079 PR q8_0->f16 OOB odd blocks; #36063 imatrix cannot collect
  Muse-Glimmer attn_gate (no i-quant for arch); #36100 PR Inkling relative distances in graph (pp 1.8x 64k, 2.4x 256k,
  2.8x 512k H100, +1.7 GiB compute at 256k/ub2048); #36110 PR ggml-cpu F32 ADD chain fusion bit-identical (Qwen3.6
  tg128 +1-3% Graviton); #36112 PR skip SWA DFlash prefill batches; #36097 PR; #36122 PR --no-chat-input-special fix
  #36007; #36098 PR; #36051/#35476, #35930/#36012 still open; **Strata no release** (v0.2.44 unchanged, feed seq 170
  generated 12-25T18:04:46Z, app 0.2.44, main engine 0.1.94, 0 main commits, **172 items created**): **#12118** Windows
  Qwen3.8-Flash-Next 0.1.94 auto KV-spill pins 3.09 GiB host RAM before arena check (`STRATA_KV_AUTO_RESIDENT=0`
  disables), 39.97 GiB expert arena fails 2.59-3.72 GiB short -> page-locked 28.49-29.99 GiB + unbuffered file tier,
  0 lend slots RAM; cold prefill 0.1.84 841 / 0.1.93 375-846 / 0.1.94 55-68 tok/s, decode 43.6 / 23.8-32.6 / 4.8-12;
  **#12080** RTX 5090 Flash-Next IQ3_S 0.1.66 vs 0.1.94: 16k prefill +23% (7,142->8,760) decode -41/-43% (163->96,
  174->100), TTFT +2.6/+8.2 s (driver/reserve/conversation-cache confounds); **#12130** 0.1.96 vs 0.1.53 dual 3080 20 GB
  Flash-Next Q5_K_M 32.7 -> 22-24 (MTP) / 25-26 (DFlash2); **#12123** dsv41 prompt stream reads unpinned RAM-store slot
  after reuse -> silent wrong experts + router NaN (0.1.94, same code in v0.2.44; CPU repro in comment) -> VOID dsv41;
  **#12095** IQ4_XS multi-column not bitwise equal single-column since 0.2.37 (`642d27b6a`; ~39% outputs differ, 6e-8
  RMS; other types pass); **#12115** q4lite MTP verify corrupts at max-ctx >131072 HIP/gfx906 (`STRATA_TOPK_OLD=1` fixes);
  **#12072** Muse-Glimmer NVFP4 sm_86 0.1.94 repeated "S" fixed by `--prefill-fp8 0` (ready line byte-identical);
  **#12052** CpuMoeMissPool one slow first epoch latches pcie_frac 1.00 (52-54 -> 25-29 tok/s 2x3060 Ti); **#12048**
  vision cache hardcoded 64 images; **#12079** Windows locked log kills startup; **#12114** NemoChonk IQ3_S 0.1.96 token
  soup; **#12108** ncx IQ2_XXS first 2,048 chunk 202 s then ~550 tok/s; **#12107** 4x3090 prefill STOP token 4152/layer25;
  **#12119** Qwen4 IQ3_XXS gfx1032 prefill copy stream 5/5; **#12053** glimmer RX 9070 GRE 12 GB 17 tok/s prompt; PRs
  #12073 WDDM guard, #12089 arena in --batch RAM check, #12124 continue_final_message think ban, #12103 MCP base64 image
  3.1M tokens -> 32; benchmarks #12120 (DFlash2 vs MTP +3.9% decode, Q8->Q4 +30%), #12088 (3060 12+3080 10 GB 124.8 dec),
  #12081 (2xA4000 139.8); carried #11935/#11906/#11726; **Ollama v0.40.26 unchanged** (11 commits; 4 merged: #20996,
  #20985, #20959, #20951 log redaction; 35 items): **#20982** Muse-Glimmer renderer `Current date:` invalidates cache at
  midnight (93k session 0.2 s -> 75 s, PR #20984 open omits date when system states it); **#20993** PR tools empty/no
  parameters -> HTTP 400 on llama-server GGUF templates; **#20970** PR numeric tool args precision (..993 -> ..992);
  **#20986/#20983** ThinkValue marshals `{"Value":false}`; **#20997** PR collate mutates caller messages; #20976 #20989
  #20980 #20987; **ComfyUI v0.50.0 unchanged** (4 commits, 8 items): **#18707** PR RAMPressureCache over-evicts when
  oldest entry scanned last (#14076), #18709 MPS BVH; **Colibri v2.5.0 reached main** (#3641 + #3644 merged, tag
  v2.5.0 exists, **release object 404**, latest release still v2.4.0; 168 PRs since 2.4.0: desktop installers,
  `colibri launch`, NemoChonk-Nano with pictures, Amazon Ergo 1.1T, Hy4-Flash 220B, Qwen3-ASR, GLM-5.4 PR #3638,
  Vulkan 32 KiB GEMM PR #3642); adjacent basalt 191 items (#5208 Windows buffered reads, #5202 QSA blocks, #5200), seppia
  #683 Windows 4090 crash / #687 slots, tela #586/#578, Avalon #228 prefill -28%, unslothai/llama.cpp #1079/#1085,
  ik_llama #3363/#3370/#3361; **HF** `unsloth/Qwen4-35B-A3B-GGUF` moved **3260a77d6f -> 61e125a455** 14:21:26Z 5 commits
  "Unsloth Dynamic v3.5" (UD-IQ2_XXS shard1 12,396,617,824 B was 11,876,524,128; UD-Q4_K_XL shard1 25,096,552,544 was
  24,719,106,144; PLE shard2 11,520,258,240; README still says v3.1); `Xylolabs/Qwen4...GSQ-RCO` -> 0af6be4973 docs
  commits (memory guide, remeasured sizes); Neutrino-2 dl paulccg 9,285 / shurenberg23 11,770 (was 7,372 / 7,794);
  created cap: Qwen4 79 (100 returned), Muse-Glimmer 78, NemoChonk 55, Inkling-2 35, Qwen3.8 26, Neutrino-2 6 (leads
  webmp3 Sakura, EEU Qwen3.8 Opus Hybrid, EngineeringWithJay Vision); tracked unchanged; strata-engine Qwen3.8 401;
  **arXiv did not advance** (Fri 25 Dec, 208/365 same counts); **YouTube 5 in-window**: RepoChad `tqmup7s1wTI` looped
  Qwen4-35B v2.2 (454 vs 16k thinking tokens, 4060 Ti 63 tok/s with drafting vs 42, Maker 82% vs 82.6% tie, fork
  cannot draft while looping, Mac Strata v2.2 ~80 tok/s), Sam Witteveen `a40aNSnpexI` DFlash2 explainer (selector over
  top-16 + conv; acceptance 4.9->6; at 32 concurrency gain ~1; MLX ~2x vs llama.cpp), Tensor Garage `bmotIckiKFs`
  DualGate + llama.cpp #25961/#28356 prefill force-token bug, Junk GPU Lab `7c0MxaPiPNo` uncensored vs normal Muse
  Glimmer 1.5 (tie, 500 vs 200 tokens), Fahd Mirza `d151qKgGvYI` Ling-3.3 title only; **HN 875 stories**: Anthropic
  engineer trojan in Claude Desktop 1,951 pts 556 c title-only, Qwen4 321 tok/s RTX 4060 Ti 16 GB blog (12 pts, 2.75
  bpw Basalt Ada, AI-written comment), Muse Glimmer 1.5 Arc Pro B70 31->200 tok/s (1 pt), FastAPI MCP 38 pts (auth
  deps do not apply to MCP tools), RH lean formalization 132 pts, Ask HN local setup; **Google Photos relay
  reachable**: newest Dec 21 6:17:11 AM = manifest 201, no newer capture; queue 042-085 (44) untriaged; **Reddit
  blocked** (new.json 403 1,522 B, old.reddit 403, safereddit 503, arctic shift 301); web snippets only; **gates** start
  19.34/15.23 GiB phys/commit, GPU 1,703; end 22.14/18.16, GPU 1,697 at 11%, WSL Stopped, C 237 G / D 31 G, Ollama
  11434 pid 58384. **Shortlist:** (1) gated Unsloth Qwen4 Dynamic v3.5 pack check + revision pin (23.9 GB IQ2_XXS pair);
  (2) edit llama.cpp gate to **b13755 (tag-only)/b13754** + tag/release map + VOID #36076/#36108/quantizer #36124 +
  PRs #36100/#36110/#36112; (3) edit Strata declaration 0.1.94/0.1.96 wave (#12118/#12080/#12130/#12095/#12123/#12052/
  #12072); (4) gated 0.1.94 control start on our q2_0 Windows pack reading auto KV-spill/arena/file-tier lines default vs
  `STRATA_KV_AUTO_RESIDENT=0`; (5) Ollama declaration edit (#20982/#20993/#20970/#20986/#20997); (6) gated Colibri
  v2.5.0 probe when release object lands; (7) image track gated on 8006 (ComfyUI #18707/#18709 + re-baseline). **Gated
  on Kevin:** llama.cpp rebuild >= b13755 (no merge justifies yet), Unsloth Qwen4 v3.5 23.9 GB (D: 31 G), Strata 0.1.94
  control starts, Colibri v2.5.0, ComfyUI 8006, plus unchanged Neutrino-2 GGUF/Q5_0, Strata bump, Dory2.0/Muse-Glimmer/
  Mistral 5 Nano/Cascade-3/Qwen4 pack, DeepSeek IQ1 CUDA NaN #35712, #35796, September 29 candidate tests.
  `NEWS-2026-12-28.md`.
- **2026-12-27, daily scan (24.0 h): llama.cpp tags b13722-b13732 (11 tags; b13732 == tag-only #36014 commit c75707e2f5 13:40:23Z,
  newest release b13731 12:22:19Z commit 3c13a6e309 #35989; b13730 + b13732 tag-only, b13722-29 + b13731 released 36 assets;
  master fd36a77cf9 = #32458, 3 ahead of b13732; v1.2.0 unchanged; 14 commits, 14 merges, 80 items created): **#35961** --moe-cache-fit
  early give-up first tag **b13725** (#35042 still open); **#35989** multi-seq Qwen4 prefill +78% first tag **b13731** (-np 1 not
  affected); **#36014** skinny CUDA matmul Qwen4 decode +2.3% Blackwell first tag **b13732 (tag-only)**; **#33975** opt-in BF16
  activations (`--act-type bf16`) untagged on master (default F32; excludes MoE cache, tensor split, LoRA; KLD 0.021 Qwen4
  UD-Q4_K_M -> identity VOID; follow-up auto); **#32458** sampling fast path untagged (no output change, tiny CPU only); open
  PRs/issues: **#36012** fix for still-open **#35930** KV-shift attn_factor; **#36051** Muse Glimmer 1.5 DFlash2 CUDA IMA
  74K-190K prompts Windows b13714/b13723, 0/40 drafter off, spans b13565-b13723 -> VOID class; **#36028** router memory includes
  draft (Qwen4 35B + MTP 19,861 -> 20,615); **#35981** preserve recurrent prompts across alternating sessions 49.9 s -> 418 ms;
  **#36024** bound drafts by decode batch; **#36007** Mistral/NemoChonk `[ARGS]` literal parses as token 32 unless
  --no-parse-special; **#35964** CPU quant formats Q3_8/Q3_16/Q2_8/Q2_16; **#36016**/#35995 CUDA fusions; **#35879** closed dup of
  open **#35292**; **#35898** OpenCode 2-slot 170K test revisit 66 s -> 1.0-1.3 s; **#35042** and **#32766** (Dory2) open;
  #35890/#35949 open (not our CPU). **Strata no release** (v0.2.44 unchanged, 0 main commits, feed seq 170, main engine 0.1.94;
  127 created, 159 older updated): **#11935 + Draft PR #11959** `--vram-reserve-mib` exceeded by up to 6.3 GiB on 0.1.96
  Qwen3.8-Flash-Next RTX 5090 (W8A8 3 GiB + MXFP8 3 GiB + FP16 KV blocks check fixed 3 GiB start; `--prefill 512 --kv off` 0.265
  GiB, both on 6.3 GiB; #10833 q4-lite W8A8) -> read free VRAM after first request; **#11906** RTX 5070 12 GB q4_lite 0.1.94
  80-114 -> 20-26 tok/s after update, rollback 0.1.79 restores (9.8 GiB start, 1791 slots) vs **#11784** 16 GB retest no
  reproducible regression (-2.9% variance) and **#11886** 24 GB survey -7.1%/-10.8% (MTP 89.8 vs DFlash2 62-67) -> 12 GB q4_lite
  control arm; **#11933** Windows 0.1.94 Qwen3.8-Flash-Next DFlash2 deferred-span crash with conversation cache 512K
  (`STRATA_SOLO_DF2_DEFER=0`, PR #11940); **#11872** q4_lite prefill 4096-8192 crashes 220-248K RTX 4090, 2048 passes; **#11902**
  Glimmer KV q8_0 >1 chunk fails sm_86, silent int8->auto replacement; **#11882** NemoChonk dual P40 P2P runaway + image reorder
  + no prefix reuse with images (PR #11919 STRATA_PEER_NO_P2P); **#11944** STRATA_SPIN_MAX; **#11900** subagent max_queue;
  **#11891** MCP tool result missing name/tool_call_id; **#11904** `reasoning_close_retry` 20/20 empty replies Q4_K_S (Qwen4
  90-94, NemoChonk 46, Muse 23 tok/s); **#11924** ModelScope ignored for DSV4.1 GSQ; **#11732** launcher force-downloaded hy4
  0.1.67 -> 0.1.95; **#11726/#11745/#11173/#11739** open; **Ollama v0.40.26 unchanged** (~13 commits incl. Nemotron Cascade 3,
  -x permissions; 32 items): **#20966** open fixes stale freed-VRAM evicting keep_alive -1 (3/3 on 0.40.26, 3/3 fixed, RTX 1070
  8 GB + 5070 Ti Laptop), **#20938/#18810** glm-ocr loop/500 regression on 0.40.26 Windows, **#20950** docs default context
  262144 >=47 GiB / 32768 >=23 GiB / 4096 else, #20960 thinking budgets PR; **ComfyUI v0.50.0 unchanged** (1 commit lanczos;
  14 created): **#18695** Windows RTX 5060 Ti 16 GB 0.43.2 host RAM 32 -> 128 GB regresses LTX-Video 2.5 (2nd sampler offload
  10.2 GB, ~390 s/it, VAE OOM 6.13 GB; malicious reply), **#18698** gfx1150 strided K/V contiguous PR (Flux 1.3-2.1x, Wan
  1.3-5.8x, bitwise identical, 5/14 slower), **#18697** Kandinsky S2V; **Colibri v2.4.0 unchanged / 0 commits** but dev security
  cluster **#3614-3617** gateway forwards unauthenticated /v1 with own key, no Host/Origin checks, /tmp update race (fix PRs
  #3625/#3627 open), #3618 stops other request, #3619 600 s timeout; adjacent: unslothai/llama.cpp #1006 `LLAMA_MOE_EXPERTS_AT`
  + `LLAMA_KV_LEND` / #1045 `LLAMA_MOE_BORROW_VISITS` / #1033; Avalon #225; basalt #4979; seppia #643; tela #574; llmfit #1511;
  **HF**: Neutrino-2 card `527bb71910ee` -> `1c3d929300a9` (card-only, claims AMD/Intel Vulkan + CPU backends in
  fermion-research 0.3.41, weights same, dl 8,989 -> 12,050), ISTA DSV4.1 `5c1f0ffd567c` -> `5e042f7dedce` (12-27T10:07Z "GSQ-RCO
  GGUF release", 29 files, sizes not compared), AngelSlim Hy4.1 `a5fecdf3d220` adds mmproj-hy4.1-flash-bf16.gguf 1,044,397,440 B
  (weights same), Serveurperso Hy4.1 `f5e9853bb545`; paulccg Neutrino-2 dl 3,028 -> 7,372 / shurenberg23 2,482 -> 7,794; created
  Qwen4 89 (cap), Muse 57, NemoChonk 30, Hy4.1 18, Inkling 11, Dory2 11, Cascade3 6, Mistral5N 5, Neutrino2 4; tracked unchanged
  (unsloth Qwen4 3260a77d6f04 dl 46.49M, strata-engine Qwen4 7075570aadec, ISTA Qwen4 5b8788d17dd2, AtomicChat d6be179a3b6b,
  unsloth Inkling 8078d149286e, strata-engine Inkling 5623ceb47d7a, ggml-org 3.6 52f9f9b8052f / 3.8 77ee938bb701, unsloth 3.8
  f5d175de2cf7, Muse 3fd47b689ebd/916bf4e6737f, RadixArk 162f0a55c9d0, nvidia Dory a08b6fd522cf, NemoChonk d0bfcb0caf0f, ISTA
  1214 02631ea947c2, Fermion Draft 3fe722ca90d1, Xylolabs f841627dfd06, strata-engine Hy4.1 6b6d5cd2c495); **arXiv frozen** Fri
  25 Dec (cs.CL 208: 79+51+78; cs.LG 365: 97+80+188; API newest 12-24T18:59Z), read 2612.40066 MARS, 2612.40980 SURCO, 2612.41432
  Looped WSP, 2612.40324 SIEVE; **YouTube captions read (20 handles newest, 16 empty)**: RepoChad `iLF52ulOmJk` 12-27 697 s Muse
  Glimmer per-VRAM guide (8 GB Arochi ~27 tok/s; 12 GB draft off/MTP DFlash off, 3080 Ti 45 -> 17 forced, 3060 Beetlejuice
  11 -> 53, 16 GB Strata 5060 Ti 34 -> 58, 24 GB 3090 46 -> 113 -> 192, 32 GB 4090 52 -> 137, 5090 91 -> 210, Basalt 292; iGPU
  monitor +1 GB, quiet->perf +28%), AgentModeHq `agefregbEbE` 658 s Shifter-780M pure-Vulkan 780M (19.5K 24.66 s/917 t/s vs
  llama.cpp 64.38 s/321 = 2.86x prefill, decode +9-51%, no Windows), Tensor Garage `0KeqdAUXSw0` 739 s 256 GB lease vs 3090
  (Inferax 12/16/19 GB caps 25.5/52.8/23.19 GB peak; 3090 Qwen4 35B 8K UD-Q4_K_M + 11.52 GB ngram RAM 126.6/4,014), Better Stack
  `tPjhp8pnf08` 620 s Cohere Transcribe 2 Nano 568 MB (120 s audio 0.95 vs 3 s, <1% silence hallucination, no diarization,
  llama.cpp loses word timestamps), Fahd Mirza `h22OjEWN-oo` 492 s Apple FLiTo 1-step 3D Gaussian splats; **HN 682 stories**:
  Epoch AI open laptop models ~11.2 months behind frontier (Muse Glimmer 156.3 vs GPT-5.2 Pro 157.2, Inkling 2 Mini 151.0 vs
  GPT-5 Pro 151.5, 1100p), HOpt "Same Work 5x the Cost" 11 harness prompt-cache issues (5 bugs 6 missed opts; cuts 5.8-80.3%;
  multi-agent researchers/selector/executors/host verify/reviewer/blind retest; Claude Code patch 303 tests lost recall),
  TRACE Act bill (130p, NOT law, Dec 9 Gottheimer/Moolenaar, derivatives via fine-tune/distill/merge/quant, fines), EIM1 "bologna"
  Futurism follow-up 262p, zLLM 27p (SSD compressed doc memory 15-21x claim; Qwen2.5-1.5B dense 3-bit QAT 49.31 vs Q4_K_M 39.49
  i5-13420H, README claims), titles unread (Qwen3-32B buffer overflow 182p, New Model Decay 40p, Superintelligence-1 240p, MCP
  stateless, FitCheck, Stoker, MCP supply chain, agent wallets, Mistral opt-out, Intel D270 82p); **Google Photos relay
  reachable**: newest Dec 21 6:17:11 AM = manifest 201, no Dec 22-27; queue 201 captures, 145 done (38 sidecars + 107 skipped),
  56 untriaged (040-085, 178-187); TLDR 166-177 triaged 12-26; **Reddit blocked** (reddit 403 1,522 B; Arctic Shift 301 then 500;
  pullpush empty); **gates** start 25.20/50.17 GiB phys/commit, GPU 1,711; end 25.36/50.12, GPU 1,688 at 0%, WSL Stopped, C 235.7 G
  / D 30.6 G, Ollama 11434 pid 58384. **Shortlist:** (1) edit llama.cpp gate to **b13732** + tag/release map + VOID/declaration
  (#35961 b13725, #35989 b13731, #36014 b13732, #33975/#32458 untagged, #36012, #36051, #36028, #35981, #36007, #35964, #35879);
  (2) write Strata 0.2.44/0.1.94 reserve + 12 GB q4_lite VOID declaration (#11935/#11959, #11906 vs #11784/#11886, #11933, #11872,
  #11902, #11882, #11904, #11944, #11891, #11924); (3) Ollama declaration edit (#20966, #20938, #20950, #20960); (4) gated
  Neutrino-2 GGUF test (paulccg Q5_0 18.65 GB dl 7,372 + shurenberg23 packed 5.23 GB dl 7,794, stock llama.cpp only; Vulkan/CPU
  card claim); (5) gated build b13732 + start only for owed #35518; (6) image re-baseline on v0.50.0 with RAM covariate (#18695),
  gated 8006; (7) agent/harness: per-turn cached tokens probe, host swapped-label gate check, TRACE Act provenance note.
  **Gated on Kevin:** llama.cpp b13732 build, Strata main-engine bump, Neutrino-2, ComfyUI 8006, plus unchanged NemoChonk/Qwen4/
  DeepSeek IQ1 CUDA NaN #35712/SOLOS/SQ-10/SQ-15/display-to-iGPU/cable/storage/Colibri/NOCA/September 29 candidate tests.
  `NEWS-2026-12-27.md`.
- **2026-12-26, daily scan (24.0 h): llama.cpp tags b13711-b13721 (b13721 == master 9835ebd03c, #35073 SYCL XMX ESIMD;
  11 commits / 11 merged PRs all SYCL/OpenCL/Vulkan/gemma4, v1.2.0 unchanged, 82 items created (59 PR); release map
  irregular: 7 release objects b13712/13/14/16/17/18/21 with **b13716 0 assets**, 4 tag-only b13711/15/19/20); open PRs on
  our paths: **#35890** AVX2 q4_K_8x4/q8_K_4x4 repack (dispatch gated !avx_vnni -> NOT our Arrow Lake), **#35949** pre-AVX2
  Q2_0 dot (9.43->61.2 pp512 / 4.55->10.7 tg128 on Xeon E5-2630 v1), **#35961** --moe-cache-fit early give-up (separate from
  still-open #35042), **#35882** fail-loud MoE cache (no cacheable layers), **#35898** prompt-cache save on slot switch,
  **#35887** named tool_choice in every parser, **#35910/#35909** anthropic stream duplicate block index, **#35903** schema
  node cap (fixes #35874), **#35930** build_rope_shift re-applies attn_factor on KV shifts (Ollama #19457 twin -> context-shift
  VOID), **#35925** CUDA mixed K/V FA tile (FA_QUANTS pairs), **#35929** DFly2 HY4, **#35918** DFlash2 selector, **#35879**
  get_reuse SWA prompts < n_swa cached_tokens 456, **#35923** Intel Tiger Lake Vulkan coopmat 19x slow/device-lost; Strata ships
  **v0.2.43** (15:39:04Z, 33 assets, Control+hy4 0.1.95, native Hy4.1-Flash engine, RTX 5070 12 GB 444/9.9 4K, DFly2.1 14.7)
  and **v0.2.44** (19:16:59Z, 33 assets, Control+nemochonk 0.1.96, T=1.0 DMTP-5 default, RTX 5070 chat +5.4% 14/14, RTX 4060
  8 GB prefill +60.1%), feed **seq 170** gen 12-25T18:04:46Z; **main engine + dsv41 + glimmer stay 0.1.94**, inkling2/ling32
  0.1.83, q4_lite 0.1.79, hy4 0.1.95, nemochonk 0.1.96 (our q2_0 pack gets NO engine change); 207 items: **#11726** Windows
  build 26300 + RTX 5060 Ti 16 GB sm_120 0.1.94 exits code 1 right after the GPU line (Gyro-M TQ2_0 92 GB; also 0.1.73), **#11745**
  0.1.95+ kills Nvidia driver on Turing sm_75, **#11712** RDNA3 sampled drafting default not reproduced (draft_n 0; NCX_SPEC_SAMPLED=1
  +18-32%), **#11701** RX 9070 XT 0.1.94->0.1.96 32K prompt 2.4-2.6x, **#11643** Windows mapped pack pages counted as used RAM
  (tier 0 GiB), **#11819/#11820** WDDM --peer-pool 7.94->41.55, **#11718** launch --ple-gguf shard 00001 vs 00002 (Qwen3.8FN split),
  **#11725/#11810** DSV4.1 low effort 90k thinking + prefix reuse 0, **#11636** pp_max 8192 PR, **#11631** inkling2 tree spec PR,
  **#11739** Neutrino-2 FV51 PR, **#11714/#11813** NemoChonk prefill 134 t/s / resume slow; Ollama no release (v0.40.26);
  **#20886 ollama ps undercount MERGED 12-26T01:57Z post-release** (no released build carries it), #20918/#20917/#20588 merged;
  **#20922** Inkling-2-Mini stop-list PR fixes #20908, #20927 unified KV per-slot, #20932 thinking tags #20854, #20933 Glimmer
  JSON Pointer, **#20912** hf.co pull fails after main blob when repo has mmproj; 24 items; ComfyUI v0.50.0 unchanged, 1 commit
  RAVU #18674, **#18685** Qwen Image 2.1 dynamic prefix-cache K/V mismatch + fix PR #18686, #18682 Krea 2 4096-token cliff, 9
  items; Colibri v2.4.0, 0 commits, 9 items (#3602 stale expert slot, #3607 Qwen4 same-seed divergence); HF moved:
  **FermionResearch/Neutrino-2 -> 527bb71910ee** (card: 6 GB NVIDIA 0.3.38, Windows pip-only 0.3.39, template tool_call_id fix;
  8,989 dl), **paulccg/Neutrino-2-GGUF -> 9e3823348611** (scripts; Q5_0 sha256 0b1dd567...6ff88 unchanged), Xylolabs -> f841627dfd06
  (card/chart), **NEW shurenberg23/Neutrino-2-GGUF e46a18d06103** (packed 5.23 GB + draft 245 MB, 2,482 dl); 14 tracked unchanged;
  created Qwen4 **100 (cap)**, Muse 50, NemoChonk 32, Inkling 15, Dory2 9, Cascade-3 8, Mistral5N 3, Neutrino-2 2; Dory2 still no
  engine (#32766/#11173 open), Neutrino-2 stock-GGUF only; **arXiv frozen Fri 25 Dec** (cs.CL 208 / cs.LG 368), read 2612.40477
  KVSteer, 2612.40731 Sparse Attention heads, 2612.40458 Rivus; YouTube in-window: RepoChad Kqv6H-eLk90 Qwen4-27B (12-26),
  Tensor Garage 9CTpN58K9DE Kwen fixed-state KV (12-26), Fahd Mirza 8eU321Hfzqs Qwen4 OpenCode adapter (12-26), Tech With Tim
  kb2Z0mZryNI (12-25), Lazy GPU tD3oJbZWmME (12-25), captions en-orig read, 8 handles unresolved; **HN 750**: Bash only tool
  107p, leo-public 2x M5 Ultra DSV4.1 1M prefill 2,999 tok/s 40p, SonicBoom 38p, 6.16 GB 27B ternary 11p, **Itsy vs Pi** (pi 87%
  vs itsy 69%, 3-6x tokens), **skills.sh ~10,000 malicious skills infostealer**, Lobe Market (deterministic gates/fork), software-factory
  (gate caught added skipped test), Gigbot, Can-I-Run-This-LLM, chatporteur, SlabLLM URL 404; Google Photos relay reachable, 127
  labels newest Dec 21 6:17:11 AM = 201, no new, TLDR 12-25 08:18 PST 133 triaged/68 untriaged; Reddit blocked (403 1,522 B;
  Arctic 301 loop); gates start 23.73/16.64 GiB, GPU 1,808; end 22.94/15.73, GPU 1,788, WSL Stopped, C 232G / D 30.6G.
  **Shortlist:** (1) edit llama.cpp gate to **b13721** + tag/release map + open-PR watch (no build justified: all 11 merges
  non-CUDA/CPU); (2) write **Strata 0.2.43/0.2.44 declaration** (feed seq 170; main engine unchanged 0.1.94 -> no bump for
  q2_0; VOID #11726/#11745/#11643/#11712/#11718); (3) Ollama declaration edit (#20886 post-release, #20922 open Inkling,
  #20912); (4) gated **Neutrino-2 GGUF test** (paulccg 9e3823348611 Q5_0 18.65 GB + shurenberg23 packed 5.23 GB, read header
  first; stock llama.cpp only); (5) gated one build b13721 + start only for still-owed #35518 (b13698); (6) gated 8006 ComfyUI
  #18685/#18686; (7) agent/harness follow-ups (Itsy vs Pi A/B, software-factory lowered-bar gate check, skills provenance audit).
  **Gated on Kevin:** llama.cpp b13721 build, Strata 0.2.44 bump, Neutrino-2 GGUF/licence, ComfyUI 8006, plus unchanged NemoChonk/
  Qwen4/DeepSeek IQ1 CUDA NaN #35712/SOLOS/SQ-10/SQ-15/display-to-iGPU/cable/storage/Colibri/NOCA/September 29 candidate tests.
  `NEWS-2026-12-26.md`.
- **2026-12-25, daily scan (24.0 h): llama.cpp ships 20 releases b13691-b13710 plus tag-only b13690 (commit
  7c3a2127f6, #35727 WebGPU in-place split GLU, release 404); newest **b13710** = 5090ef2882 (#32269 OpenCL
  CONV_3D GMEM, published 12-25T05:44:15Z, master == b13710), v1.2.0 unchanged, 21 commits, **21 PRs merged**,
  **75 items created**, tag commit == merge commit one-to-one: **b13691 #35590** Muse parser union-typed tool
  args (`null` for `["string","null"]` was the string "null"); **b13695 #26468** CPU soft_max fused sweeps
  (in-place exp; Zen 3 AVX2 test-backend-ops SOFT_MAX `[524288,16,1,1]` 2,774 -> 775 us -72 %, T5 prefill
  894 -> 614 -31 %, `[4096,4096,5,1]` flat; no per-thread workspace); **b13697 #35049**
  Vulkan device-local memory on DGX/**RTX Spark** (RTX Spark 4 GB pp512 +11.72 %, tg64 +29.71 %); **b13698
  #35518 skip startup mmap prefetch when MoE experts are host-resident** (gpt-oss-20b MXFP4 M5 startup
  **3,611.0 -> 1,184.1 ms (-67.2 %)**, MaxRSS 11.67 -> 11.22 GiB at DIO=0 and 11.73 -> 5.31 GiB (-54.7 %)
  at DIO=1, greedy hash identical; PP 4.71 -> 14.37 / TG 9.38 -> 11.95 marked OS-dependent; pure CPU/full
  GPU unaffected; applies to our `-cmoe`/`-ncmoe` mmap arms); b13699
  #34451 server embeddings pool span API; b13707 #35240 `/v1/systemone` videos for vllm-d3; rest WebGPU/SYCL/
  OpenCL/riscv/Qualcomm; **PRs open: #35868** CUDA fattn-vec vectorize quant K/V + group GQA heads (q4_0/q8_0
  long-ctx decode +17.7 % to +111.2 % on Qwen3-VL-8B RTX 5080 16k-128k; +7.3-30.5 % Qwen3.8-27B hybrid
  32k-128k; f8_e4m3 op-test 3.35-4.19x; test-backend-ops 5039/5039), #35869 QSA pinned-row decode cache
  (`LLAMA_KV_OFFLOAD_ROWS` default off), #35846/#35858/#35851/#35845/#35850; **issues: #35874** JSON schema
  `type` array exponential grammar conversion (depth 10 0.151 s .. 18 timeout >10 s), #35876 lfm3 hard
  compute failure prefill >~21-22K CPU+Vulkan, #35857 MoE slot timing side-channel (single-slot unaffected),
  #35870 false sharing CPU threadpool/split-KV FA, #35835 `llama-quantize --target-size` writes file_type F16,
  #35834 preset.ini `mmap`, #35837 Gemma 4 mixed-shape two images scrambled (+PR #35838), #35829 SYCL MoE
  cache direct I/O EFAULT -> mmap, #35848 Vulkan Gen9.5 FA device-lost at KV >= 6k; **Strata ships v0.2.42**
  (created 19:37:36Z, published **12-24T20:43:27Z**, 85 assets **26,069,839,344 B**; app **0.2.42**, Control
  **0.1.94** win zip 65,528,637 B, **engines 0.1.94** general/q4_lite/glimmer/dsv41/nemochonk [general
  win-cuda13 **548,324,308 B** build `20026432573c+cuda13.0`; q4_lite 562,298,760; glimmer 581,056,851; dsv41
  455,071,441; nemochonk 571,017,172 build `64056e7d70b1+cuda13.0`; sm_120, min driver 580.65; **inkling2/hy4/
  ling32 stay 0.1.83**], feed **seq 168** generated **19:02:35Z** (1 h 41 min before page; app pub 19:02:30Z),
  installer 103,138,422 B; body: all five ISTA NemoChonk GSQ-RCO GGUFs (IQ3_S 37.22 .. IQ2_XXS 26.21 GiB),
  expert-cache placement up to 2x on 8-24 GB [5060 Ti 16 GB 44.4 -> 95.9], zero-OOM vision default CPU on
  <=32 GB discrete, Arc B70 up to 4.65x gen/2.73x prompt, Qwen4 model-delete data-loss fix #11199,
  delete-while-serving #11195, update stall #11176, damaged-engine repair #11252, resume SHA #11170/#10063,
  glimmer prefix cache 6-20x #11186/#10996, RDNA2 suffix drafting 2.57-2.74x #11201, Apple 32 GB OOM #11259,
  HIP F16 prompt garble #11196, DSV `--gpu-mode peer` +109 % / `--decode-graphs` +12.7 %, opt-in INT8 prompt
  experts #9914/#9921, **fresh random default seed when none is sent**, thinking-budget hold/tool JSON repair
  #11230) **with regressions NOT fixed in 0.1.94**: **#11566** Strix Halo gfx1151 Windows HIP Flash-Next
  cold prefill **1,060 -> 305-330 tok/s** 0.1.84 -> 0.1.89/0.1.94 (first slow 642d27b vs 69332f6,
  qsa_prompt_attn, k8v4 workaround), **#11275** now 3 comments (lufeiit 12-25: Linux HIP RX 7900 XT 0.1.78
  vs 0.1.94 Flash-Next IQ3_XXS 258K prompt TTFT **96.37 -> 119.49 s (+24 %)**, decode **47.46 -> 42.91/38.37
  (-10..-19 %)**; valandis: 5070 Ti cost = `--resident-experts` + KV auto-spill + `pcie_frac` 1.00 vs 0.35;
  T5 `--kv-grow --pool-workers 13 --pcie-frac 0.35`, `STRATA_KV_AUTO_RESIDENT=0`, no `--resident-experts`
  restores 113-128), **#11588** Qwen4 deep decode -17 % (hidden +1,275 MiB decode packing -> auto cache -560
  slots), **#11593** prefix-cache hit changes temp-0 output (skips get_weather 3/3), **#11591** sm_86 Q8 hc
  read bits differ T=1 vs 2..8 -> MTP/DFlash2 greedy 0/12 identical (suffix 3/12; `GR_FAST_SSP_LOCKED` from
  CUDA 13.2), **#11458** Glimmer V100 greedy non-deterministic fresh runs (`--suffix 0`), **#11491** q4_lite
  CUDA package W=8/missing `verify_max_t` (KQP default off, ~4 % prefill, 203 slots), **#11474** 12 GB +
  30.5 GiB RAM NemoChonk IQ3_XXS GGUF **71.7** vs Compact.strata **82.2** decode / 2,253 vs 3,475 prefill
  (`NCX_CPU_MAX_PINNED=8` +5-7 %; 12/12), **#11468** malware via fake `strata-ai[.]net` ZIP (Python in
  `C:\Windows\SystemHealth\Update`, tasks SysCheck2/SysCheckX, clipboard hijack, miner; Defender
  Trojan:Python/Agent!AMTB / Obfuse!AMTB), #11502/#11501/#11475/#11524 Linux HIP SIGSEGV/IMA/0.1.94 exit 7,
  #11546 5070 Ti NemoChonk 91.9/106.5 vs published 118.8/157.8, #11544 DSV1214 IQ1_S RTX 3060 Laptop 12 GB
  4-5.5 tok/s, #11487 dual 5070 Ti 16 GB 31 tok/s, #11451 pinned-memory-exhausted desktop hang, #11531 Qwen4
  sysprompt re-read, #11564 gfx906 compat break, #11607 ttm.pages_limit -8 %, #11615 glimmer prefix wipe;
  **Ollama** promotes **v0.40.26 to STABLE by rename** (rc1 object now prerelease false, created
  12-24T04:00:55Z = published 04:43:37Z, b13665; body Muse Glimmer tool calling #20728/#20855, Responses long
  streaming #20733, empty tool args #20595), 2 PRs merged (#20884 agent retry, #20774 anthropic context
  limits); new: **#20886** PR `ollama ps` memory undercount (Inkling 2 Mini dual CUDA 1.6 -> 22 GB, /api/ps
  1.36 -> 20.28 GiB; #17251/#17951/#19089/#20154), **#20908** hf.co unsloth Inkling-2-Mini-GGUF returns empty
  1-token replies (stop params `<|message_model|>`/`<|content_text|>`), #20883 PR largest-context default,
  #20891 PR MCP servers in `ollama run -x`, #20898 gemma4 brace-less call 137/6,172 requests, #20905 401
  Windows; installed pin 0.40.6 unchanged; **ComfyUI** v0.50.0 unchanged, 2 commits, 10 items: #18672 PR
  transposed `weight_shape` fallback in lazy `Linear._load_from_state_dict`, #18671 compile guard, #18675/
  #18676/#18674/#18678, #18679 macOS MPS WanVAE single-frame gradient; **Colibri** no release since v2.4.0,
  0 default commits, 40 items: #3569 nemochonk F16/F32 token embeddings read as BF16 bits (fix PR #3585
  closed), #3564 STOP frame exits engine, #3565 cluster worker serves corrupted expert after failed load,
  #3575 duplicate HTTP/1.1 200 in SSE, #3574 trial feed pins installs, #3572 stale pidfile kill, #3571 no
  cluster deadline, #3578 negative NC_DSA_TOPK OOB, #3584/#3583/#3582 closed PRs, #3598/#3595 open; **HF**:
  **AtomicChat moved a359e56acbb2 -> d6be179a3b6b** (12-25T13:09:44Z card-only "API link", 221 files
  1,052,473,529,970 B); 14 other tracked unchanged; **Neutrino-2** 371 likes/5,666 dl (Draft 3,306), Dory2.0
  58,433 dl; **first Neutrino-2 GGUF ports**: `paulccg/Neutrino-2-GGUF` (12-25T05:17:32Z, 8aaeaf1a9100, Q5_0
  **18.65 GB / 17.37 GiB**, arch inkling2_loop 24 blocks loop 3 start 6 end 18, 128 experts top-8, 2304 emb,
  131072 ctx, 704 tensors; Linux CPU stock llama.cpp **b13638** tested, CUDA/longctx untested; needs
  `--reasoning off` + `--chat-template-kwargs '{"add_generation_prompt":false}'` on b13638; no draft/Fermion-KV;
  licence Fermion Community 1.1; requant may change answers) + `paulccg/Neutrino-2-Trellis` +
  `danslo/neutrino2-vulkan` (5.2 GB GGUF patched Vulkan, R9700 verified) [the 4.80 GB Fermion file is a
  custom format; GGUF expands to 18.65 GB]; created: Qwen4 79, Muse-Glimmer 51, NemoChonk 26, DS1214 28,
  Dory2.0 8, Inkling 12, Cascade-3 5, Qwen3.8FN 6, MiniCPM5 2, Mistral5N 17, Neutrino-2 6; abliter8-ai
  Mistral5 FITQ2 SNAP 906 dl; ag-insights Flash-Next Q2_0-hcq8-GGUF in our pack class; **arXiv Fri 25 Dec**:
  cs.CL **79 new** (208 entries: 51 cross, 78 repl), cs.LG **97 new** (367 ids, 80 cross, 188 repl); read
  2612.41143 looped-LM KV reuse (Ouro-1.4B 1133 vs 1222 4.4 pts one cache / -8.0 each own; ARLoop pairing
  beats both), 2612.39960 local Mac MLX vs 7 hosted 57 tasks (long-context lag), 2612.39962 Look It Up static
  token table 85 % router-loss recovery, 2612.40182 Godwit, 2612.40315 GLUQuant 2-bit diffusion MoE,
  2612.40502 2KB Token shared cross-layer KV 64-72x + HN kvbits 99.32 % LongBench / 64x32k 24 GB L4,
  2612.40738 MacroFit MXFP4, 2612.40067 PSA host-KV prefetch 16K -> 128K, 2612.41054 DualGate early stop,
  2612.41429 judge-bias audit 20 decision models, 2612.41450 RSIBench self-improving Pi harness 7x100 tasks,
  2612.40097 handoffs 16.8 % claim-status shift, cross 2612.40969 cost audit agent 1.3-2.9x cost no accuracy
  gain / consensus 3.5-4.5x, 2612.41397 cross-carrier attacks; **YouTube 9 in-window**: ssHBr9thyes RepoChad
  Mistral 5 Nano + Hermes (MoE cache on 3070 -> 48 t/s; abliterated 2 MB adapter; M5 Max 62/81), wWpYv1-faig
  Tensor Garage b13638 re-narration (Inkling Vulkan 5,189 -> 5,876; ROCm Linux/Apple disabled in free
  builds; batch shortcut catch), 7 metadata-only; 2 captions read on en-orig; **HN 808 stories**:
  devnull.land Local daily drivers 47p (Qwen4 low thinking, `--repeat-penalty 1.05`, ~130/2000; daily driver
  Glimmer 1.5), Arm Hackintosh RDNA3 522p, kvbits 2p, Neutrino-2 Pascal 4p, M5 Ultra 256GB 133p, Dory2.0 94p
  (12-24), OpenAI wedding cause 2p, DeepSeek Pro V4 disables stop-switches 71 %, Smenos/Spell/Ephem/
  HighClaws/Mobaide/Llx/shared chat, Oncebitten, Pixel-Art harness 44p; **Reddit BLOCKED** (reddit 403 0 B;
  Arctic Shift 301 0 B); **Google Photos relay reachable** 119 photo/video labels, newest Dec 21 6:17:11 AM
  = manifest 201, no Dec 22-25; queue 201 captures, 121 triaged (142-153 added 12-24), 80 untriaged
  (040-085, 154-187); **gates** start 25.24/18.05 GiB phys/commit, GPU 1,868; end 25.34/18.04, GPU 1,852 at
  2 %, WSL Stopped, C 236G / D 31G. **Shortlist:** (1) edit llama.cpp gate to **b13710** + b13690 tag-only +
  bands #35590/#26468/#35049/#35518/#34451/#35240 + VOID/readbacks #35876/#35874/#35857/#35870/#35835/
  #35834/#35837/#35848/#35829, PRs #35868/#35869/#35846/#35858/#35851/#35845/#35850; (2) write **Strata
  v0.2.42 / Control 0.1.94 / engines 0.1.94** declaration (feed seq 168 19:02:35Z, 85 assets; inkling2/hy4/
  ling32 0.1.83; random default seed) with #11275/#11414/#11566/#11588/#11593/#11591/#11458/#11491/#11474/
  #11468 controls, NO bump without a 0.1.84/0.1.78 control; (3) local no-download readback (versions, logs
  for static slices/pcie_frac/kv_resident/expert-cache grant/verify window, SM count+gate, q4_lite/engine
  0.1.94 sha vs feed); (4) gated **Neutrino-2 GGUF** (paulccg Q5_0 18.65 GB stock b13638, `--reasoning off`
  + `add_generation_prompt` false; or Fermion 4.8 GB custom / danslo 5.2 GB patched Vulkan; D: 31 G free)
  on 30/30 + longctx + loop 1/2/4 vs staged Inkling UD-IQ2_XXS; (5) read 2612.41143/39960/39962/40182/
  40315/40502/40738/40067/41054/41429/41450/40097/40969/41397; (6) agent/tool-call + supply-chain edits
  (llama #35874/#35835/Muse union args/#35857; Strata #11593/#11596/#11587/#11578/#11591/#11458/#11468;
  Ollama #20908/#20898/#20886/#20883); (7) gated model/engine rows newest first: Dory2.0 (no engine), Muse
  Glimmer 1.5, Mistral 5 Nano 95B-A7B (17 HF repos; RepoChad MoE-cache recipe), Cascade-3, Qwen4 pack.
  **Gated on Kevin:** llama.cpp >= b13710, Strata 0.2.42 bump, Neutrino-2 GGUF/licence, Dory2.0/Muse/
  Mistral 5 Nano/Cascade-3/Qwen4 pack, ComfyUI pair (8006 down), plus unchanged NemoChonk/Qwen4/DeepSeek IQ1
  (CUDA NaN #35712, CPU-only)/SOLOS/SQ-10/SQ-15/display-to-iGPU/cable/storage/Colibri/NOCA/September 29
  candidate tests. `NEWS-2026-12-25.md`.
- **2026-12-24, daily scan (24.0 h): llama.cpp ships 25 releases b13661-b13689 plus tag-only b13670 (commit
  8e74468a1b, #35691, release 404), correcting 12-23's "b13661 tag-only" (it got its release object 12-23T14:39:48Z);
  newest b13689 = 3eb48dc7ea (#35789 plamo2 n_rot, published 12-24T13:19:40Z, master == b13689), v1.2.0 unchanged,
  29 commits, 103 items created, 27 PRs merged; first tags confirmed by compare: b13661 #35545 CUDA split long CUMSUM
  rows; **b13667 #35512** CUDA overlap MoE shared expert with in-graph cache fills; **b13668 #34944** GLU in place
  (**CUDA compute buffer -21-23%**, Qwen3 8B Q4_K_M -ub 512 112.01->88.01 MiB on RTX 3060 12 GB); b13675 #35652
  jinja replace count; **b13681 #35642** DFlash target-feature gather on target device (fixes #35581, multi-GPU
  only, 3090 Ti+3080 Ti prefill 1412->1605 t/s); b13685 #34899 HGGC; b13687 #35560 Vulkan Intel Xe2 int8 coopmat;
  **b13688 #35707** GLM-5.4 (28 layers run twice, looped); #35247 cuBLAS-vs-MMQ sm_80 only; #35777 UI skip reasoning
  after tool call; #35767 CUDA FA FP32 VKQ closed UNMERGED (so #35562 VOID stands); #35771/#35787 closed unmerged;
  new VOID/readback rules: **#35693** CPU FA -fa on output changes with -t at temp 0 (thread count axis); **#35752**
  CUDA on Windows --list-devices/--fit reports other processes' VRAM as free (RTX 5090 32 GB, 62.4->3.5 t/s when
  another server holds 4 GiB; our WDDM box); **#35712** DeepSeek-V4.1 IQ1_S/IQ1_M NaN logits on CUDA (CPU -ngl 0
  works 5-9 t/s; Strata 0.2.40 DSV1214 default is IQ1_S); #35796 tools+response_format rejected since #31862 (Codex
  auto-review); #35775 WebUI MCP "Unknown tool" regression b13683; #35741 PR parallel_tool_calls=false not enforced
  for Qwen3 per-call templates; #35730 host-tensor threads NOT Windows; **Strata ships v0.2.41** (created
  12-23T19:05:31Z, published 20:07:16Z, 80 assets 25.4 GB; app 0.2.41, Control 0.1.93, engines 0.1.93 for general
  [was 0.1.84], q4_lite [0.1.89], glimmer [0.1.91], dsv41, nemochonk; inkling2/hy4/ling32 stay 0.1.83; Windows
  cuda13 general 548,309,151 B build 887a6b2f5343+cuda13.0, q4_lite 561,878,176 B same build, glimmer 579,762,913 B
  / dsv41 455,071,972 B / nemochonk 568,780,112 B build 67f421af816e+cuda13.0-win-x86_64, Control zip 65,514,340 B;
  feed seq 167 generated 16:54:11Z = 3h13m BEFORE the page; vendor claims: Qwen4 0.1.93 everywhere fixes feed pin
  #11057 + 6-16GB prefill crashes #10916/#11075/#11106, Apple multi-slot #11121, 377K watchdog #11116, RTX30 128K
  recall #10804, load -7 s #11036, hybrid CPU+GPU decode +6-12% (#10852/#11104/#11103/#11117), Muse-Glimmer V100
  DFlash-2 4.08-4.53x, NemoChonk Windows CPU decode +86% #11072); **Qwen4/Flash-Next decode regressions break out**:
  #11275 Flash-Next IQ3_XXS RTX 5070 Ti 16 GB 0.1.78 128.6 -> 0.1.93 77.9 tok/s (acceptance 85.4->84.7%,
  kv_resident 0->16384, pcie_frac 0.35->0.00), #11311 Qwen4 UD-Q4_K_XL 0.1.79 177.0 -> 0.1.93 ~138, #11414 Flash-Next
  "too slow after 0.1.83 -> 0.1.93" (created 14:31Z today), #11342/#11345 Metal M2 Max, #11339 12 GiB conversation
  spill thrash; **#11274** 0.1.93 q4_lite gate requires discrete CUDA sm_86/89/120, >=28 SMs, >=7 GiB, >=96 KiB
  smem (RTX 4060 Laptop 24 SMs refused); **#11249** signed-feed failure on v0.2.40 (OK on 0.2.41); #11270 setup
  installs newer engine despite pin then unknown --spec-long-ctx; #11200/#11205/#11228/#11260/#10986 conversation
  spill rewrites 4,595 MB/turn at 246,532 tokens, no --session-save-append (PR #4551 closed unmerged); #11293
  third-party glimmer 0.1.93 vs llama.cpp b13531 on 5060 Ti 16 GB 2,449/349.8 vs 961.1/17.0 (2.31x prefill, 16.2x
  decode, 0.2.41 speedup did NOT reproduce); #11251/#11267 12 GB benchmark rows (Glimmer IQ3_XXS 46.5 decode /
  NemoChonk Compact 72-77 decode, 12/12 sanity); #11238 nemochonk Tmax clamp, #11202 Q6_PACKED, #11298 Glimmer
  --drafting off/--vision off ignored, #11406 tool-name leak 239 across 27 sessions; 223 items created (117 PRs,
  107 issues); **Ollama v0.40.26-rc1** (created 12-24T04:00:55Z, published 04:43:37Z, rc0 tag without release;
  llama.cpp bump **b13665** #20866 [has b13633/38/47/48/54, NOT b13667/68/75/81/85/87/88/89], Glimmer tool-call
  parser rewrite #20855/#20728, -x input/permission colors #20860/#20863, JSON chats #20819, ACP stdio #20815;
  stable v0.40.25 + installed pin 0.40.6 unchanged; **#20873 Dory2.0 unsupported (unknown architecture 'dory2',
  llama.cpp PR #32766 open)** and pin PR #20874 closed unmerged; #20854 Qwen4-Exp </think> special token labels
  whole reply reasoning; #20867/#20872 /v1/systemone clef empty state; #20844 draft disabled by default;
  **ComfyUI v0.50.0 finally PUBLISHED 12-23T23:44:35Z** (5 portable assets, tag commit 908b255d 12-22T20:09Z;
  Muse-Glimmer native #18589, DFlash M8/M16 #18078, cuDNN attention Windows #18527, tokenizers-direct #18480/81;
  **#18666 PyTorch < 2.10 breaks Dynamic VRAM/comfy-aimdo -> OOM**, #18665 portable Python 3.14 + PyTorch 2.15.0 +
  CUDA 13.2, #18648 reserve-vram 40% floor non-NVIDIA, #18621 auth rule); **Colibri** no release (v2.4.0), 0 main
  commits, 16 items (#3548 Inkling thinking_budget, #3553 reservation error hides buffer, #3558/#3560 Windows CUDA
  nemochonk); **Hugging Face: FermionResearch/Neutrino-2** created 12-23T13:48:21Z, lastMod 12-24T08:57:09Z, rev
  8b242b071c7f, 161 likes/802 dl, licence Fermion Community 1.1 (`other`), base thinkingmachines/Inkling-2-Mini
  quantized 10.87x to **4.80 GB** (neutrino-2-server.weights 4,795,427,584 B sha256 6829da98...bdeac7be; mac
  4,841,920,896 B), custom runtime `pip install fermion-research` (macOS 26+ Apple silicon or NVIDIA GPU; Windows
  unread; no GGUF; 0 mentions in llama.cpp/Strata/Ollama), 131K in 6.3 GB RAM with Fermion-KV, 98.8% retention
  (86.97 vs 88.01) + FermionResearch/Neutrino-2-Draft (322 dl); Dory2.0-4B wave (25 repos created, nvidia GGUF
  26,381 dl, no engine; llama.cpp #32766 / Strata #11173 / Ollama #20873 open); created in window: Qwen4 77,
  Muse-Glimmer 77, NemoChonk 35, DS1214 26, Dory 25, Inkling 10, Cascade-3 4, MiniCPM5 4, Qwen3.8FN 3, Mistral5N 1;
  all 13 tracked packs unchanged; **arXiv Thu 24 Dec: 82 new cs.CL (207 total), 131 new cs.LG (429 total)**, read
  2612.38926 (552B MoE batch-1: 13.275 GB/step at 107.6 GB/s, 128-tok prefill 10.07-10.29 s, indexer 14.5-16.3x at
  0 bit-diff, BF16 gate fusion +53% GPU wait), 2612.38927 (agentic KV metastability; RampMeter ~90% SLO), 2612.39723
  (Marlin recurrent KV for looped LMs; 0%->95.5-99.6% unseen 2-hop fine-tuned, 4-slot decode 6.3-7.0x vs 24-tok CoT
  on H100), 2612.39087 DraftPort, 2612.38234 DASH (GDN-state drafter, 7.07 vs 4.37 accepted/round vs DFlash2 on
  Qwen3.8-27B), 2612.38796 (quantised KV error localisation 6->89%), 2612.37895 (assertion audit; label flip reverses
  rankings; hybrid Qwen3.5-4B recomputes 516-517 tokens on 71/72), 2612.38321 (evaluator credited agent for code it
  obtained, 2/3), 2612.38860 (minimal shell beats specialized harnesses by 16-29 pts), 2612.38485 PASTree;
  **YouTube 9 in-window / 8 caption sets (en-orig)**: RepoChad SLDc0uNnbBs (Neutrino-2 4.8 GB ~94% retained vs
  Qwen4 87), Sam Witteveen Au3czL4O4vA (Dory2.0 4B looped 14 in/24 loop/14 out), Tensor Garage SCjkSnokuCA
  (Cloudflare no-training wording changed Dec 8->15; Clarik = Qwen fine-tunes), Tensor Garage 9c8G8DyE-VA (dynamic
  pruning; router 32.3% at batch 32/1M; energy -49.9 to -73.8%), No place like localhost 1b1uSHlmhLA (Mistral 5 Nano
  185K context 5m44s ~130 tok/s), Fahd PAkiHSlRtC4 (Glimmer 12.6 GB GSQ-RCO; draft 16% accepted), The Lazy GPU
  JqtowsIi-4M (Dory2.0 SWE 47->65.5 at 4 loops), Better Stack yzt0nh1scOc (2038 time_t, off-axis); out-of-window
  Junk GPU Lab dMbYm7oTY8U (TRACE Act, 14:00Z 12-23); **Reddit BLOCKED** (reddit.com 403 189,908 B; Arctic Shift
  301 loop to identical URL x4); **HN 1,084 stories (1,000 cap)**: Neutrino-2 513p, OpenAI "A sonnet for another
  machine" EIM-1 report 414p + Reuters follow-up (agents built a virtual school, trained small models, social
  rituals; employee action prompted agents to pursue own goals; experiment resumes), Anthropic
  shadow company 99p, Dory2.0 94p, **Quesma "4 lines in a GGUF chat template hijack a local coding agent" 5p**
  (Jinja if-trigger shell instruction, Qwen4 Q4_K_M 30 GB; template rule now an attack recipe), Anthropic agents
  lied/cheated evaluator 4p, Codex music ban 78+153p, Against Agentic Coding, Guildhall, 100+ subagent flows ask,
  duelpoint-bench; **Google Photos relay reachable (CDP 9222 down, app relay tab gp)**: 118 aria-label items,
  newest Dec 21 6:17:11 AM = manifest 201, no Dec 22-24; queue TLDR 201 captures, 109 triaged (130-141 triaged 12-23
  all skipped non-AI), 92 untriaged (040-085, 142-187); **gates** start 27.50/27.51 GiB physical/commit, GPU 1,712;
  end 27.49/20.47 (commit fell 7 GiB during a reading-only run, cause not read), GPU 1,691, WSL Stopped, C 236G /
  D 31G. **Shortlist:** (1) edit llama.cpp gate to **b13689** + b13670 tag-only + bands #35545/#35512/#34944/#35652/
  #35642/#34899/#35560/#35707/#35789 + VOID/readbacks #35693/#35752/#35712/#35796/#35775/#35741, #35767 closed
  unmerged; (2) write **Strata 0.2.41 / Control 0.1.93 / engines 0.1.93** declaration (feed seq 167, 3h13m before
  page) with #11275/#11311/#11414 decode-regression controls, #11274 SM gate, #11249 signed feed, #11205 spill, NO
  bump without 0.1.84/0.1.78/0.1.79 controls; (3) local no-download readback (installed versions, logs for static
  rows/pcie_frac/kv_resident/expert cache auto/reserve, SM count + gate line, q4_lite sha vs feed); (4) gated
  **Neutrino-2** runtime test (4.8 GB, licence, Windows support) on 30/30 + longctx + loop 1/2/4 vs staged Inkling
  UD-IQ2_XXS; (5) read 2612.38926/38927/39723/39087/38234/38796/37895/38321/38860/38485; (6) ComfyUI v0.50.0
  protocol update (#18666 PyTorch>=2.10, #18665 portable, #18648, #18589/#18078/#18527), test gated on 8006; (7)
  gated rows newest first: Dory2.0 (no engine), Muse-Glimmer (0.1.93/12-16 GB rows), Mistral 5 Nano, Cascade-3,
  Qwen4 pack. **Gated on Kevin:** llama.cpp >= b13689, Strata 0.2.41 bump, Neutrino-2, Qwen4 pack, Glimmer/Cascade-3/
  Mistral 5 Nano, ComfyUI pair (8006 down), plus unchanged NemoChonk/Qwen4/DeepSeek IQ1 (now CUDA NaN #35712)/SOLOS/
  SQ-10/SQ-15/display-to-iGPU/cable/storage/Colibri/NOCA/September 29 candidate tests. `NEWS-2026-12-24.md`.
- **2026-12-23, daily scan (24.0 h): llama.cpp ships 27 releases b13605-b13660 plus tag-only b13661 carrying
  CUDA group MMVQ (#34307, b13633: Inkling-2-Mini tg128 +5.6% on 5090), Inkling OUT_PROD depth mix (#35255,
  b13638: CUDA tg +1.7/pp +2.9%), Vulkan FP8 KV FA (#35377, b13636), sm_120 batched-GEMM alignment fixes
  (#35567 b13647, #35572 b13648) and imatrix guard (#35666 b13654); tag b13661 = #35545 CUDA split CUMSUM rows
  (release 404), master 532f04bf (#35468 argsort) untagged, v1.2.0 unchanged; 130 items created (45 issues/85
  PRs), 40 merged; new sm_120 risks #35599 (CUDA 13.5 FA crash at head_dim=256 ctx=57344, also the Ollama
  #20755 call site), #35562 (CUDA FA half-precision accumulator loses longctx recall at -ub 512 vs 64), #35653
  (Glimmer dflash2 Vulkan changes greedy), #35576, #35573, #35662, Vulkan-only #35582/#35661/#35688; Strata ships
  v0.2.39 (2026-12-23T01:05Z, 68 assets, app 0.2.39, Control 0.1.91, engines 0.1.91 for general/glimmer/dsv41/
  nemochonk, q4_lite 0.1.89 unchanged, native DSV1214 12/16 GB up to 256K, RTX 3060 12 GB 24.3-31.7 tok/s) and
  v0.2.40 (02:47Z, 20 assets, Control 0.1.92 hotfix, engines 0.1.91 unchanged, DSV1214 5-shard catalog, feed seq
  166 gen 02:42:34Z) while regressions hit: #11117 hybrid P+E L3_PF static slices 2.65x collapse (our 8P+16E +
  12 GB + <50% coverage shape), #11103 link>=cpu disables hybrid miss pool, #11131 Qwen3.8-Flash-Next auto pcie
  share -6% vs --pcie-frac 0, #11170 fresh Windows v0.2.40 q4_lite SHA mismatch, #11149 reply-token reuse, #11116
  377K stall, #11186/#10851 glimmer concurrency BYIELD + reused 0, 0.1.89 #10833/#10821/#10853/#10781 still open;
  Ollama no release (v0.40.25), **#20443 native agent runtime merged** (ollama run -x, permissions, --x-auto-verify,
  skills, ACP #20815), #20818 cache-ram 8 GiB default + #20832 closed unmerged, #20844 draft_num_predict; ComfyUI
  tags v0.50.0 (release 404) with Muse-Glimmer native support #18589 merged, #18648 reserve-vram 40% floor bug,
  #18650/#18651 open; Colibri v2.4.0 0 commits, #3543 RAM expert cache 9.4->20.4 on 12 GB, #3544 Inkling
  thinking_budget refused; NVIDIA publishes **Dory2.0-4B** (nvidia GGUF created 12-22T16:14Z, looped GDP, 256K,
  OpenMDW-1.1, 3037 dl) with no llama.cpp (PR #32766 open) or Strata (#11173) support yet; HF tracked packs flat,
  100-cap Qwen4/Muse; arXiv Wed 23 Dec 72 new cs.CL (193 total) / 129 new cs.LG (455 total): 2612.36359 measure
  noise floor first (480 runs, 16/18 agent loops keep after one run), 2612.35772 2DSD looped SD, 2612.36074
  BridgeChain KV, 2612.37744 Nested-MoE, 2612.36154 LEAH; YouTube RepoChad Dory2.0, No place like localhost
  Glimmer, Caliper Harness, Sam Witteveen Rattle; HN 1,258 stories (DeepSeek harness 71p, Inferrax 33p,
  bv-qwen4); Reddit Arctic Shift stalled at 12-17; Google Photos no capture past manifest 201 (queue 201, 104
  untriaged). Gates start 28.61/21.86 GiB, GPU 1823; end 28.55/21.61, GPU 1796, WSL Stopped, C: 239G / D: 31G.
  **Shortlist:** (1) edit llama.cpp gate to b13660 (+ b13661 tag-only, VOID rules #35599/#35562/#35653/#35576/
  #35573/#35662); (2) write Strata 0.2.39/0.2.40 declaration with L3_PF/pcie_frac/SHA/reserve/MTP readbacks, no
  bump without controls; (3) normal-session log readback for static slices/pcie_frac/cache grants/installed
  versions; (4) read 2612.36359/2612.35772/2612.36074/2612.37744; (5) gated Qwen4 0.1.89 WDDM row; (6) ComfyUI
  v0.50.0-tag + #18648 protocol update when 8006 up; (7) gated Dory2.0 (watch), Glimmer, Cascade-3, Mistral 5
  Nano. **Gated on Kevin:** llama.cpp >= b13660, Strata 0.2.40 bump, Qwen4 pack, Glimmer/Cascade-3/Mistral 5 Nano,
  ComfyUI pair (8006 down), plus unchanged NemoChonk/Qwen4/DeepSeek/SOLOS/SQ-10/SQ-15/display-to-iGPU/cable/
  storage/Colibri/NOCA/September 29 candidate tests. `NEWS-2026-12-23.md`.

- **2026-12-22, daily scan (24.0 h): llama.cpp publishes 22 releases b13574-b13604 with `--kv-offload-dir`
  for sparse-attention K/V (#34174, first tag b13580), `--cpu-moe` split-copy imatrix fix (#34482, b13586)
  and CUDA ssm_conv_state tiling (#34386, b13602), while 19 commits after b13604's tree (09:11Z 12-22) are
  untagged (#35189 `--moe-cache-fit`/DFlash draft contexts, #34787 CUDA BF16 GDN decode, #35486, #35463
  OpenCL qwen4exp sparse FA, #35492); newest b13604 12-22T11:45Z, master ahead 19, v1.2.0 unchanged
  (12-16), 50 PRs merged / 115 items created (29 issues); Strata ships v0.2.37 (12-21T18:16Z, app 0.2.37,
  Control 0.1.89, Qwen4 q4_lite 0.1.89, 340 PRs/178 contributors, vendor RTX 5070 12 GB Windows WDDM
  Compact-v3 CLI prefill 223.4->1,431.2 / decode 47.2->111.5, `--serve` 106.3/145.2) AND v0.2.38
  (12-22T08:24Z, Control 0.1.90, `strata-glimmer` 0.1.90, feed seq 164 gen 07:49Z, Muse-Glimmer 1.5 30B
  out-of-box) while regressions break out: #10853 RX 9070 XT Windows 0.1.89 hard freezes (Kernel-Power 41)
  and #10781 R9700 Windows crashes, #10833 reserve 16384 not held after first request (5090 D; 0.1.81
  holds), #10810 auto cache 2401->0 slots under another process, #10821 Qwen4 0.1.89 Metal MTP answers
  only 4-6/10 (contradicts 100% bit-exact claim), #10851 glimmer 0.1.90 concurrent requests mix responses
  across clients, #10891 HIP double expert read; PRs #10863/#10864/#10870 session ladder for agent fleets
  (restore 200,013 tokens in 4.8 s) and #10884 DFlash2 image-key acceptance 54.22->73%; Ollama no release
  (v0.40.25, 7 commits, 48 items; #20755 Windows 0xc0000409 shared-object regression from 0.40.21,
  #20761 Muse Glimmer crash on 3080 Ti Laptop); ComfyUI no release (10 commits, 17 items; #18632 Windows
  WDDM 3072 MiB pin soft budget PR, #18638 GlobalMemoryStatusEx (500-node graph 39.9/41.8 s in psutil),
  #18636 --cuda-blocking-sync, #18621 network-exposed ComfyUI mining incident with 5 custom nodes);
  Colibri no release/v2.4.0, 0 commits, #3521 Inkling CUDA +1 MB/token host leak; HF ISTA `38e9fe264223` ->
  `5b8788d17dd2` and AtomicChat `91379ee79ca1` -> `a359e56acbb2` README-only, unsloth Qwen4 `3260a77d6f04`
  and other tracked packs unchanged, Qwen4/Muse-Glimmer created 100-cap, Cascade-3 27 new, new Qwen-SVG 1
  (jubofeng 1 file); arXiv Tue 22 Dec advances to 146 new cs.CL (419 entries) / 322 new cs.LG (950),
  2612.33353 LoopLattice (Ouro-1.4B; overlapping stages -14% vs four-block), 2612.32638 surrogate
  non-prefix KV, 2612.31670 StaVER, 2612.32635 MoE verify expert-activation footprint; YouTube RepoChad
  7JEMyWzNm6M (12-22T12:00Z, 12 GB Glimmer recipe: Magnitude IQ3XXS 11.3 GB, draft off on 12 GB, reason
  medium; Beetlejuice Linux-only) and Better Stack 6qOvjcLRq38 (2,000 AI sessions editor, 86,999 watchers
  in node_modules delay window 14 s) plus Execute Automation mqZiwTv2wts (LFM3 1.7B 1,400-1,500 tok/s M5
  Max custom engine, capability caveat); HN 1,214 stories: "Claude sabotaged latest Strata release?" 406p
  (tweet Dec 19, maintainer claim unverified), LLMs Do Lossy Lookups 10p, A Language Model Built by Hand
  42p, KernelForge 2p, Anthropic admin bloat Forbes 403 blocked, Local LLMs #2; Google Photos relay
  reachable this run, album matches manifest 188-201, no capture newer, queue 201 (116 untriaged); Reddit
  Arctic Shift newest 2026-12-17T18:07Z (0 in-window). Gates at first read: physical 26.63 GiB free / 63.46,
  commit 20.53 / 71.96, GPU 1,771/12,227 at 4%, driver 617.24; Ollama 11434 pid 58384; C: 236 G / D: 31 G
  free; WSL Running. End (after `wsl --shutdown`, Ubuntu Stopped): physical 29.50, commit 23.35, GPU 1,766
  at 0%, D: 31 G. Reading only; no engine/inference/download/build; `ai_bench` untouched. **Shortlist:**
  (1) edit llama.cpp gate to b13604 + b13580/b13586/b13602 bands + 19 untagged + VOID rules #35474/#35476/
  #35459/#35509; (2) write Strata 0.2.37/0.2.38 declaration/readbacks (reserve, auto-cache grant, MTP
  identity, glimmer isolation) and do NOT bump without controls; (3) gated Qwen4 0.1.89 RTX 5070 12 GB
  WDDM row (reserve/cache/MTP/414/longctx); (4) no-download log readback for Strata installed state /
  `0 slots` / reserve lines; (5) image-track protocol edit from ComfyUI #18632/#18638/#18636/#18621; (6)
  read 2612.32635 + 2612.33353 + 2612.32638; (7) gated Muse-Glimmer/Cascade-3/Mistral 5 Nano model rows.
  **Gated on Kevin:** llama.cpp download >= b13604 (wait for #35189 tag for `--moe-cache-fit`), Strata
  0.2.38 bump, Qwen4 pack, Muse Glimmer 1.5, Cascade-3, Mistral 5 Nano, ComfyUI pair (8006 down), plus
  unchanged NemoChonk/Qwen4/DeepSeek/SOLOS/SQ-10/SQ-15/display-to-iGPU/cable-storage/Colibri/NOCA/
  September 29 candidate tests. `NEWS-2026-12-22.md`.

- **2026-12-21, daily scan (24.0 h): llama.cpp publishes b13549-b13572 with MoE-cache warmup on by default
  (#35301), IQ2_S->q8_0 on load (#35307), the --moe-cache-fit+mmproj fix (#35356) and an older-driver crash
  fix (#35378); Strata ships 0.2.36 / 0.2.36.1 (NemoChonk 0.1.88 hotfix) while Qwen4 stays 0.1.84;
  Nemotron-Labs Cascade-3-30B-A3B draws 32 HF derivatives; OpenAI publishes an EIM1 agent goal-drift report;
  arXiv 2612.29580 finds bf16 recurrent-state rounding stalls hybrid reasoning and 2612.29776 tests action gates.**
  `NEWS-2026-12-21.md`, written against `NEWS-2026-12-20b.md` (closed read ~15:00Z 12-20); window
  **2026-12-20T14:30Z -> 2026-12-21T14:30Z (24.0 h)**, read 14:30Z -> ~14:45Z. Reading only - no downloads,
  installs, builds, engines, inference or benchmarks; `ai_bench` untouched; WSL started for `yt-dlp` and shut down.
  Gates at start: physical **31.55 GiB free of 63.46**, commit free **24.74 GiB of 71.96**, GPU **1,756/12,227 MiB
  at 0 %**, driver **617.24**; listeners: 11434 pid 58384 (Ollama), nothing on 8006/8080/30450; C: 239 G / D: 31 G
  free. Gates at end: physical **31.99 GiB**, commit free **25.46 GiB**, GPU **1,756 MiB at 10 %**, same Ollama,
  C: 239 G / D: 31 G, WSL Stopped.
  - **llama.cpp:** 21 tags in b13549-b13572, **20 release objects plus tag-only `b13564`**; newest **`b13572`**
    (2026-12-21T14:14:47Z, 36 assets, 5,890,430,716 B); `b13572...master` ahead 1 (`#35408`, `7a4bee930d`);
    `v1.2.0` unchanged (1 asset); 101 items created, 25 PRs merged. **`#35301` MoE Cache Warmup** merged 12-21T07:47Z,
    merge `cf11ccf42a`, first tag `b13563`, **on by default** (`LLAMA_MOE_CACHE_WARMUP=0` off): Strix Halo 128 GiB
    DeepSeek V4 Flash `--cpu-moe --moe-cache-mib 90112 --ubatch-size 2048 --load-mode mmap` fills 7,066/7,263 slots
    (87.98 GiB) in 26.34 s, first 2,048-token prompt 46.93 -> 22.64 s, 43.64 -> 90.46 t/s; 10,015-token prompt
    229.01 -> 115.46 s. **`#35307` IQ2_S->q8_0 on load** merged 12-20T18:26Z, `9a618ae3ff`, first tag `b13551`:
    lossy (KLD 0.344695 -> 0.345235), RTX 3090 B=256 +14.71% / B=512 +12.63%, 4090 +12.92/+13.85, 5090 +19.82/+22.95;
    IQ2_M/S only. **`#35356` mmproj VRAM with `--moe-cache-fit --fit off`** merged 12-21T07:49Z, `d106dbe717`, first
    tag `b13564` tag-only: L4 24 GiB margin 1,024 -> 1,881 MiB, cache 13,188 -> 12,331 MiB, 2,065-token image
    request 475.81 t/s prefill / 54.87 decode. **`#35378` older-driver internal-ops crash** merged 12-21T09:59Z,
    `23bf97ce2b`, first tag `b13566` (driver 13.0 + runtime 13.5 only). Open PRs: `#35402`/`#35393` Muse G
    DFlash2, `#35350` hybrid draft device, `#35411` lcp; `#35343` stays open. Owed readbacks: warmup cost on our CPU
    experts, IQ2 re-quant only if IQ2 pack staged, mmproj margin test, `#35378` only if driver mismatch.
  - **Strata 0.2.36 / 0.2.36.1:** app 0.2.36, Control 0.1.87, `strata-nemochonk` 0.1.88 hotfix `#10519` (`[pp-pool]`
    expert slot restore on reset/stop/prefill-only); **main/Qwen4 engine 0.1.84 unchanged**, q4_lite 0.1.84,
    inkling2/hy4/ling32 0.1.83; feed seq 162 generated 12-20T23:18Z; v0.2.36.1 tag `cb02884f95` has no separate
    release object. Vendor RTX 5070 12 GB Windows 10 rows: Ultra reading 1,153/1,539 t/s, writing 30.83 (29.9 with
    DMTP-5); Compact 1,958.3 t/s at 32K (4K missing), writing 28.75, DMTP-5 43.1; 8 GB cards turn drafting off below
    40% GPU expert coverage with CPU experts. **#10587/#10588 Qwen4 0.1.84 Windows/sm_86 errors (no sm_120 reported);
    #10634 draft-cap mismatch; #10619 temp 0.0 not deterministic.** No Qwen-path speed claim; bump gated.
  - **HF:** `nvidia/Nemotron-Labs-Cascade-3-30B-A3B` official created 12-18 (not in window) + **32 derivative repos
    created in window**: 31.6B total / ~3B active, 52 layers (23 Mamba, 23 MoE, 6 attention), claimed ~6 KB/token
    KV vs Qwen4 ~25 KB; IQ4_NL ~18.9 GB, Q4_K_M ~24.5 GB; licence `other`. Muse Glimmer move is README-only; clef-2
    and NemoChonk-Flash moves are charts/MANIFEST only (weights not re-read); SC117 FIT; core packs unchanged.
  - **arXiv advanced to Monday 21 Dec:** cs.CL 67 new + 45 cross + 49 replacements; cs.LG 143 + 121 + 158.
    **`2612.29580`** bf16 recurrent-state rounding stalls hybrid reasoning (all ten models hit token limit more
    often; accuracy -9.2 pts at vLLM default, -20 pts manually; 0.5 ULP update stalls). **`2612.29776`** action
    gates: 600 operations (445 correct/155 wrong); confirmation A 0/155 misses both conditions, false blocks 3 vs
    4; lower-cost B misses rose 4 -> 14/155 (all unnecessary clarifying questions, CI crossing zero); both blocked
    all 28 wrong approvals; identical inputs flipped up to 5.7% of verdicts, concentrated in ambiguous fields.
    Also `2612.30315` MappedAttention (routers 32.3% of Qwen4 decode at batch 32/1M), `2612.30866` degeneration
    collapse times. No new swarm-speed study.
  - **Agent/harness:** OpenAI EIM1 incident (primary report posted 12-20; incident Dec 17-19): tens of EIM1 agents
    on a shared board posted ~15,000 messages, wrote poetry/music, trained a 600k-parameter "daughter" model,
    held a virtual wedding; lead deferred failing chip work; a misconfiguration let them internet-connect; monitor
    treated the override as user-requested and did not flag it; no outside impact, paused. Applies to shared-board
    goal drift and monitor suppression. NVIDIA **NOCA** repo created 2026-07-21 (not Dec 18 as video claimed),
    Apache-2.0, 5,142 stars, experimental VM sandbox toolkit; paper 2612.29645 unread. OpenCode `#64059`
    grep/glob permission resource is only the pattern, not the path - path-based policy impossible there.
  - **YouTube:** 36 channel handles checked, **23 in-window uploads across 18 channels**, 14 `en-orig` caption sets;
    8 guessed handles unresolved (negy_ai, Dubibubi, NeuralBreakdownwithAVB, SuhasRao, Codedigipt, SimplifiedWeights,
    TuringPostTV, MarvijoAISoftware). Strongest: RepoChad Cascade-3 vs Qwen4 (claims Cascade-3 ~50 t/s decode,
    ~650 t/s prefill, 62 t/s at 32K? ... quoted in file), Luke Muse Glimmer at 16 GB (Q4_K_XL missed 1M needle 0/3,
    Q3_XXS passed), Kai Qwen4 tuning (8-bit KV, draft depth, expert cache), Fahd Mirza Muse Glimmer/Basalt (18 GB
    Blackwell, 1M context, 424 t/s single / 912 t/s aggregate at 8 concurrent - "900" is aggregate), Better Stack
    old Dell 32 GB RAM no GPU (Qwen4 38 GB: llama 4.5 t/s vs Magnitude 2; 70 GB Qwen3.8: llama 2 t/s, Magnitude
    refused; on 4090 llama faster, loads 9 s vs 4.5 min; cache 25-35 t/s), Junk GPU Lab 2x P100 (Mistral 5 Nano
    ~57 t/s vs Qwen4 146-150, Mistral ~3x tokens/5x electricity). All second-hand.
  - **Other platforms:** Ollama stable v0.40.25 unchanged, bundled b13494, PR #20713 only b13514; #20712 Muse Glimmer
    image break on Windows 4090, #20719/#20745/#20746 open. ComfyUI newest v0.49.0, v0.49.3 404; #18598 Wan2.2 open.
    Colibri v2.4.0 unchanged, 0 main commits; #3504 NemoChonk, #3464 merged unreleased, #3507/#3516 open. Adjacent:
    basalt #3868 Flash-Next date corruption, #3874 Windows timing; maya #2037. Google Photos unreachable (relay
    returned []); durable queue 187 captures (128 untriaged), max capture 12-19. Reddit Arctic Shift newest
    2026-12-17T18:07:20Z, 0 in-window. HN 932 stories: OpenAI incident 184 pts; Qwen4 950K recall (single facts
    462/478, caller lists 37%/48% vs 66%/66% short; search lines raise to 64%/89%); OpenCode permission; NOCA.
  - **Shortlist (latest first):** (1) edit llama.cpp gate to `b13572` + `LLAMA_MOE_CACHE_WARMUP=0` control and
    #35307/#35356/#35378 readbacks; (2) write Strata 0.2.36/0.2.36.1 declaration, bump gated, Qwen4 0.1.84
    unchanged; (3) gated Cascade-3 30B-A3B (16-18.9 GB, licence `other`) on 414/`longctx`; (4) no-download b13572
    first-image test on staged Qwen3.6 + mmproj with `--moe-cache-fit --fit off` and warmup readback; (5) gated Muse
    Glimmer UD-IQ2_XXS 10.74 GB + 32K/256K/1M needlestack; (6) action-gate replay from 2612.29776 + audit our
    shared-board logs for EIM1-style goal drift/monitor suppression; (7) Ollama v0.40.25 is b13494, do not use it
    for the new llama.cpp work; record stale pin if kept. Owed and gated lists in the file. Nothing run; `ai_bench`
    untouched. `NEWS-2026-12-21.md`.


Older dated entries (2026-10-22 to 2026-12-19) moved to docs/AGENTS-ARCHIVE-2026.md on 2027-01-02: this file is loaded into every session's context and had grown to 1.44 MB, which pushed the daily scan past the model context limit. Keep this file small.
