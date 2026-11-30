# Local AI lab working instructions

- **2026-11-30, scheduled scan: an Inkling decode collapse has a named KNEE at 56,832 resident KV cells (52.1 -> 6.7
  tok/s, 7.8x, in one session), the greedy-continuation flip is traced to cuBLASLt split-K and a fused Q/K L2 norm
  differing by <=2 ULP, and the 0.1.67 Windows crash is CONFIRMED FIXED on 0.1.70 with a real GGUF on sm_120.**
  `NEWS-2026-11-30.md`, written against **`NEWS-2026-11-29.md`**, which covered 11-28T14:30Z -> 11-29T14:30Z;
  window **2026-11-29T14:30Z -> 11-30T14:30Z (24.0 h)**, read interval **14:30Z -> ~15:4xZ**. This **is** the
  scheduled run (`[Mon 11/30/2026  6:30:01.xx] daily news scan start`, previous run `exit 0` + `verify OK`).
  Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**,
  **`ai_bench` untouched**. WSL started once for `yt-dlp` (three discovery queries, five metadata reads, one caption
  set) and shut down at the end; `gh`/`curl`/`jq`/`powershell` on Windows, plus the 38,581-B release **asset**
  (`strata-feed.json`), never a model. Gates at start: **25.15 GiB free physical of 63.46**, **commit free 9.1 GiB
  of a 74.92 GiB limit** - **1.1 GiB above the 8 GiB floor**, second tightest this month, 0.4 GiB looser than
  yesterday - GPU **2,085 of 12,227 MiB**, driver **617.24**. Listeners: **`127.0.0.1:11434` pid 57832** (Ollama),
  **`127.0.0.1:8006` pid 25420** (this track's ComfyUI). Nothing ended, no gate lowered. Lab state carried:
  installed engine **0.1.66**, measured llama.cpp **`b12611`**, staged pack `unsloth` UD-IQ2_XXS
  8,486,236,352 B + mmproj-F16 639,348,160 B. **THE DAY'S SHAPE: the vendor did not move and the field did** -
  Strata has **0 commits on `main`** and no new release (`v0.2.23` unchanged, 47 assets, 10,156,033,776 B;
  feed still **sequence 139**, `generated_at` 2026-11-28T11:25:01Z) against **67 third-party issues/PRs created and
  at least 100 touched** (the listing caps at 100).
  - **THE DECODE COLLAPSE NOW HAS A DEFINITION, NOT A DESCRIPTION. Strata #7560** (2026-11-30T12:35:19Z, 0
    comments), engine **0.1.71**, `inkling-2-mini-gsq-rco-iq3_s`, `--max-context 204800`, Windows, one request at a
    time, every figure from the engine's own `/metrics` and `done:` line: **52.1 tok/s at 21,881 tokens, 45.0 at
    55,921, 39.7 at 60,176, 23.4 at 72,941, 12.0 at 98,471, 6.9 at 141,021, 6.7 at 145,276** - the drop begins the
    moment context passes the **56,832 resident KV cells**. Prefill excluded by the reporter's own arithmetic:
    **2,583,752 prompt tokens, 2,559,587 reused (99.06%), 212.5 s of prompt time against 8,274.9 s of decoding.**
    This is a *different* mechanism from 11-29's `#7437` (which masks excess cells to zero weight) - this one spills
    KV to mapped host tokens and charges every later token. **Two separate VOID triggers, both read from a start
    line**: `KV streaming: ... OVERFLOW` for #7437, and `global KV = N VRAM + M mapped host tokens` for #7560.
  - **THE GREEDY FLIP IS NOW ARITHMETIC, NOT STATISTICS. Strata #7526** (11-29T19:14:13Z, 1 comment): one cold
    464-token request at **temperature 0, seed 42, no MTP, width-1 decode** answers `66F0DFC449AD0` or `66` +
    native `<|im_end|>` depending on the prefill schedule - single batch untiled **3/3**, tiled **0/3**, split
    untiled 0/3, split tiled **3/3**. Measured causes: the **hyperconnection down projection reproduces two
    different FP32 outputs from identical BF16 operands at widths 463 and 6**, with the matching cuBLASLt replays
    using **split-K 12 vs 41**; and **fused vs separate Q/K L2 differs in 903 of 4,096 Q/K values by <=2 ULP**
    (V exact). A live Q/K swap narrowed the **EOS margin from +1.446560 to +0.218571**. Cause stated still open.
    **So `--prefill 2048` and `--prefill 512` are two numerical configurations, not two chunk sizes** - and a greedy
    Strata row is void unless prefill schedule, batch width and the fused-QK setting all match.
  - **THE VERIFY-WINDOW STALL SURVIVES 0.1.70, AND IT TOOK A MACHINE DOWN ONCE. Strata #6962** (5 comments,
    updated 12:48:54Z): RTX 3090, Windows, dflash2 + `--spec 6` - **4 stalls today** plus 2 yesterday, counters
    **byte-identical 2 s apart including page faults**, GPU finishing in **11-18 ms** once the 60 s watchdog is
    forced open. Three usable findings: the stuck worker is **frozen inside its job, not parked**, so
    **`STRATA_POOL_SPIN_US=2000` does not help**; **`STRATA_RAM_KEEP_GIB=4` makes it survivable** (5,076 MiB free vs
    2,747/2,955, restart ~10 s, no Resource-Exhaustion event, no OS wedge - one earlier cycle needed a hard
    power-off); and **`--spec 4` + MTP ran 0 stalls in ~10 h against 4 with dflash2/6**. And a launcher trap:
    **`--spec` under `drafting: "auto"` is silently replaced with 6** - the app writes `--spec 4`, disk verified,
    and every start still carries `--spec 6`. So a spec arm's depth is read from the engine's `engine started:`
    line, never from the launch JSON.
  - **THE BUMP'S CRASH BLOCK CLOSES. Strata #7131** (2026-11-25T08:16:46Z): the 11-27 file recorded the vendor's
    start-up buffer-pool diagnosis and its caveat - *"not run with a real GGUF model before release"*. A third
    party closed that gap (2026-11-30T04:45:41Z) on **RTX 5080 16 GB sm_120, Windows 11 26200, driver 621.24**:
    all four workarounds removed, `STRATA_RAM_KEEP_GIB` back to 40 so the **file-tier path is deliberately taken**,
    a 66,290-token prompt returns **HTTP 200 in 18.86 s, prefill 3,577 tok/s**, same PID, no `0xC0000005`, and the
    two log lines prove the fixed path ran (`the GPU cache's fill and the RAM copy read unbuffered (113 ms)`,
    `the startup reads are done: experts.bin mapped again (1 ms)`). **So `STRATA_STARTUP_UNBUFFERED=0` is retired
    for 0.1.70** and those two lines become the readback.
  - **A 16 GB CARD LOSES ~39K TOKENS OF CONTEXT TO AN AUTO KV-OFFLOAD THAT NEEDS NOT TO ENGAGE. Strata #7561**
    (11-30T13:41:15Z, 1 comment), RTX 5080 16 GB, `strata-inkling 0.1.71`, `--kv fp8`:
    `Auto Host KV Offload ... global KV = 117760 VRAM + 46080 mapped host tokens` with **1,099 MiB of VRAM free**,
    and `--vram-reserve-mib 128` does not change it - while **`--kv-offload off` fits 157,184 tokens 100% in VRAM**
    (`READY 157184`). One flag, ~39,000 tokens, no cost. The other side is **#7537**: RTX 5090 under WSL2,
    IQ3_S, **512K context + `--rope-scaling yarn --rope-scale 2` + `--kv int8 --kv-resident 32768`**, **12/12 exact
    needles at 408,783 measured tokens**, **~244 t/s decode with 92% of KV streamed**, 8,502.9 t/s prefill at 180K -
    the first published 500K row where KV streaming is not a collapse, 20 GB of card above §1's outcome.
  - **THE CLOSEST PUBLISHED TWO-SIDED ROW TO OUR BOX. Strata #7556** (11-30T11:51:36Z): RTX **4080 SUPER 16 GB,
    32 GB DDR5, Windows 11**, Qwen3.8-Flash-Next **IQ3_XXS 75.8 GB**, same 2,130-token prompt, 3 runs each -
    **Strata 0.1.70 pp 79.5 / tg-after-long 18.4 / tg-short 37.2 / 14.1 GB VRAM** against **llama.cpp pp 35.5 /
    tg 24.0 / 26.8 / 15.9 GB**, expert cache **4,079 of 24,576 (16.6%) at ~75% hit**. Agent run, same OpenCode
    expense-tracker: **llama.cpp 22 min, Strata 48 min**. So the drafter's benefit is a **short-prompt** cell and is
    absent on a long prompt, and **agent wall time is a writing-after-long-prompt metric our 30/30 cannot see**.
    Same reporter's **#7558** names the launcher defect behind the `STRATA_SLOT_READ` report: `serve/server.py`
    merges `user_args` **before** `drafting.apply`, so `--draft-fallback mtp` is overwritten with `none`.
  - **llama.cpp: 26 commits, tag `b12864`, and the one that fits THIS BOX is a CPU kernel. #33343** (open, PR) adds
    **AVX-VNNI to the Q4_K 8x8 repack GEMM** for "AVX2 + AVX-VNNI but without AVX-512 (Alder Lake and newer client
    Intel)" - **exactly our Arrow Lake Core Ultra 9 285**. **pp512 101.4 -> 132.0 tok/s (+36%)**, tg untouched
    (GEMV), logits **byte-identical** at three ubatch/thread settings and **different with `--no-repack`**, which
    proves the path was used. Expectation to hold it to: **prefill**, because our CPU expert cost is
    bandwidth-bound at 0.527 GiB/token. Also: **#33369** takes yesterday's Vulkan Inkling regression to a bisect -
    **last good `a6ac41c75` (b12685)**, first bad `a386950` (#28898), reproduced on master `b12859`, maintainer
    "known issue ... fix is in **#29791**" which is still in no tag - so **a Vulkan + MoE-with-quantised-scales row
    is void after b12685**; and **#33346**, the **sm_120 MMVQ** parameters PR (MUL_MAT_ID **+51.7%** iq3_s,
    tg128 **+6.68%** on Qwen3.6-35B-A3B UD-IQ3_S, **Mean KLD 0.000000, top-p 100.000%**), was **closed the same day**
    for the first-contributor 1-open-PR limit and is in nothing.
  - **PACKS: GYRO MOVED AGAIN WITH EVERY WEIGHT BYTE IDENTICAL.** `3cb6d6c004` -> **`72bbf63b50`**
    (11-29T19:50:54Z), **412,365,166,398 B** against 412,365,157,338 (**+9,060 B**), all nine weights byte-identical
    (L 108,323,559,808 / M 91,965,774,272 / S 58,487,015,808 / L-noPLE 53,923,298,624 / M-noPLE 37,565,512,928 /
    S-noPLE 29,686,877,504 / PLE 28,811,085,184 / mtp 2,697,439,648 / mmproj 904,004,128), downloads
    3,026,651. And **`omko-ai/Inkling-2-Mini-llama_cpp-GGUF` moved today** (14:16:35Z, sha `48e8f10257`, apache
    `other`, 3,365 dl): **Q3_K_M 14,547,846,784 / IQ2_XXS 10,147,725,184 / Q2_K 9,138,403,264** + mmproj
    345,910,944 + **`SHA256SUMS`**, from a publisher whose 116-point Reddit thread claims "averaged results on actual
    benchmarks" - the only new pack in the window built explicitly for **<12 GB cards**. Its IQ2_XXS is *larger*
    than our staged 8.49 GB UD-IQ2_XXS, so it is a different quantisation, not a refresh. Four new repos logged,
    not ranked: `Usuzumi-Inkling-2-Mini-A2.5B` heretic (DenseQ4_K **9,763,522,816 B**, plus an
    `inkling_llamacpp.patch`), `ClaudeQuant-...-Uncensored` (**single 10,604,356,224 B GGUF**),
    `AtomicChat/Ternary-Bonsai-2.5-27B-Loop4` (**5.90 GiB PTQ1_0**), and a `kigimues` Coder mirror that holds the
    110,595,290,816 B Engram and **no model shards**.
  - **[ARX] ADVANCED after four frozen reads: Monday 30 November, cs.CL 119+69+113 = 301, cs.LG 218+176+241 = 639.**
    Parse self-validated on cs.CL (**301/301**) and **failed on cs.LG (639 ids / 635 titles**, four unparsed - so
    the cs.LG screen is four entries short). Best item is **`2611.33896` "Looped Models are Fast Multi-Token
    Predictors"** (also the day's top HN story at 116 points): shallow loops draft several *future* tokens via a
    masked suffix plus LoRA - **our model is the looped case** (`inkling2_loop`, layers 6-17 visited three times).
    Kept: **`2611.37828`/`2611.36871` PACE** ("keeping the right tokens in the KV cache is not enough for
    long-horizon agents"), **`2611.35646`** temporal expert caching, **`2611.35319` SpecZip**, **`2611.36459`**
    decision routing, **`2611.35534` Ternix** (ternary), **`2611.36110`** behavioural drift under visual KV pruning.
    **Correction recorded: `2611.37032` is not a looped-MoE paper** - the regex matched "MoE" inside a phase-aware
    MCTS physical-design title, so the title I expected is not the title that exists.
  - **[RD] Readable again through the Arctic Shift API - 81 posts, no mirror needed.** Three on-axis:
    **`1y8l0q6`** "new 2-bit inkling checkpoints" (**116 points**) is the §8 publisher; **`1y8t2wh`** "Looped
    Qwen3.8-27B: Retrofitting Recurrent Depth onto a Frozen Open Model" (**511 points, 101 comments**) is a
    **patch over the base 27B** (only a 849 MB `model-mtp.safetensors`, a 251 MB `ckpt_final`, a `.dylib` and
    scripts) whose claimed **+6.3 programming points and -52% thought tokens for +0.23% parameters** is
    second-hand from an X post - a concept, not a candidate; and **`1y8k5s7`** puts Strata + Qwen3.8 IQ3_S on a
    **3080 10 GB + 64 GB DDR4** at "sometimes over 40 tps" with experts on disk. Also named: `Nexus
    SmallDecision 26B-A4B` (**56 ms on one 5090**, our decision-track shape), an M4 Max loop report, and a
    320K-on-a-V100-32GB row.
  - **[YT] One in-window upload and it corroborates the issue rather than doubling it.** `MJU43o0mcyI`,
    **IamVikramjit, 2026-11-30, 427 s, 11 views**, `en-orig` **58.68 KiB** after `en` 429'd. **[00:04:03-04:24]**
    the useful negative - *"the best settings are a trap ... Llama CPP's best settings were actually a little
    slower at reading. Strata's own tuner told me its standard settings were already the fastest"*;
    **[00:02:03-02:52]** the llama.cpp recipe attributed to GitHub ("one slot, 48k context, 8-bit cache" =
    `-np 1 -c 49152 -ctk q8_0 -ctv q8_0`, reading 35.5 -> 34.2, i.e. slower), **[00:04:42-05:31]** llama.cpp
    **22 min** against Strata **48 min** on the same app because Strata spent the time writing and fixing its own
    test script - *"a coding agent spends most of its time writing not reading."*
  - **[HN] 934 stories and FIVE separate engines on our family**, three of them new: `goethe.sh`'s 500+ tok/s on a
    5090, `harsha-gouru/inkling-vulkan` (exact NVFP4/MXFP8 Vulkan, R9700), **`MrPrinceRawat/inkling-rs`** (Rust +
    Metal Show HN, filed minutes before this scan closed), plus the 11-29 pair. The one instrumented item is
    **`thestacksentinel.com/lab/12gb-vram/`** - RTX 4070 SUPER 12 GB, Windows 11 + WSL2 + Docker, llama.cpp
    **`b12723`**, 3 models x 3 KV types x 4 contexts, fresh container per call, rotating order, self-test 0.2%,
    **raw JSON and a reproduce command published**. Two findings: the usable budget is **11.24 GB** (11.99 less
    **0.75 GB** for the CUDA runtime and the Windows desktop) - a number we have never written down; and a
    **quantised KV cache is a decode lever at long context, not just a memory lever** (Qwen3 1.7B writes **87.3
    tok/s at 32K on f16 KV against 123.0 on q8_0 and 141.0 on q4_0**). Its context-decay curve: writing at 16K
    costs Qwen3 1.7B **-54.7%**, Gemma 4 12B **-7.9%**, Qwen3 14B **-20.6%**.
  - **[METHOD] Six faults, two repeats.** The PowerShell `$`-stripping fault, **eleventh** instance, cured by a
    `.ps1` run with `-File`; the arXiv title regex failed a **fifth** time because the descriptor is a `<span>`
    *inside* `.list-title` (working form: `<span class='descriptor'>Title:</span>\s*(.*?)</div>`), and the
    `len(ids)==len(titles)` assertion is what caught the cs.LG four-title shortfall; the `/tmp` redirect wrote
    nothing again (**fourth** instance); `jq` with a `;` between filters is a syntax error; `ytsearchdate` does
    not exist in this `yt-dlp`; and `en` captions 429'd on the ninth scan while `en-orig` served.
  - **Shortlist, cheapest first:** (1) **write VOID rules (a) and (b)** - an Inkling KV row void on
    `global KV = N VRAM + M mapped host tokens` with M>0 plus `kv_offload=` as a field, and a greedy row void
    unless prefill schedule, batch width and fused-QK match; (2) **retire `STRATA_STARTUP_UNBUFFERED=0`** for
    0.1.70 and use the two start-up lines as the readback; (3) **read the 12 Ollama chat templates** (still
    unrun, and now with `#20007`'s Modelfile triple-quote corruption as a second reason); (4) **`--spec 4` + MTP
    against dflash2/6**, read from the start line, with `STRATA_RAM_KEEP_GIB=4`; (5) **the AVX-VNNI Q4_K repack
    build** (+36% pp512, bit-identical, our exact CPU class); (6) **`--kv-offload auto` vs `off` at 131072** with
    the KV-placement readback; (7) **one 30/30 run on the `omko-ai` Q2_K rung** (9,138,403,264 B).
  - **Gated on Kevin:** the **Strata bump** (target unchanged for a third scan - 0.2.23 / Qwen 0.1.70
    494,708,298 B / Inkling 0.1.71 444,288,933 B / Control 0.1.70 68,055,221 B, feed seq 139 unchanged), now with
    **two new conditions** (drop `STARTUP_UNBUFFERED`, declare `kv_offload=`) on top of `ADAPT_MID=0` and the
    Inkling codebook env; a llama.cpp download (**`b12864`**, now also for `#33355`'s NUL-byte GGUF rejection);
    the **`omko-ai` Q2_K 9.14 GB**; and unchanged the SOLOS pack, the two uncensored GSQ-RCO IQ3_XXS packs,
    Basalt 0.6.0, the SQ-10/SQ-15 packs, the display-to-iGPU cable change, the ComfyUI image pair, the DeepSeek
    IQ2_XXS download, the `STRATA_OWN_CPU_QUANT` decision and the September 29 candidate tests.

- **2026-11-29, scheduled scan: on the SAME RTX 5070 the Windows host-expert path decodes 30.7 tok/s where the
  published Linux row reads 83.5, and the mechanism is two measured things - CUDA graphs are unavailable on
  Windows so every step runs eagerly, and each host->device sync costs ~100-130 us across the WDDM thunk against
  3-5 us on Linux; `--kv-resident` below 16,384 cells silently drops context on a 12 GB card (53 of 53 starts);
  and Inkling's DFlash 2 goes plain past ~24.8K tokens on any card under 24 GiB, silently.**
  `NEWS-2026-11-29.md`, written against **`NEWS-2026-11-28.md`**, which covered 11-27T14:30Z -> 11-28T14:30Z;
  window **2026-11-28T14:30Z -> 11-29T14:30Z (24.0 h)**, read interval **14:30Z -> ~15:5xZ**. This **is** the
  scheduled run (`[Sun 11/29/2026  6:30:01.xx] daily news scan start`, previous run `exit 0` + `verify OK`).
  Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**,
  **`ai_bench` untouched**. WSL started once for `yt-dlp` (three searches, five metadata reads, one caption set,
  **both** `ja` and `ja-orig` byte-identical at 105,645 B) and shut down at the end; `gh`/`curl`/`jq`/
  `ollama list`/`powershell` on Windows. Gates at start: **29.33 GiB free physical of 63.46**, **commit free
  8.68 GiB of a 71.96 GiB limit** - **0.68 GiB above the 8 GiB floor, the tightest this month** - GPU
  **2,571 of 12,227 MiB**, driver **617.24**. Listeners: **`127.0.0.1:11434` pid 57832** (Ollama),
  **`127.0.0.1:8006` pid 25420** (ComfyUI). Nothing ended, no gate lowered. Lab state carried: installed engine
  **0.1.66**, measured llama.cpp **`b12611`**, staged pack `unsloth` UD-IQ2_XXS 8,486,236,352 B + mmproj-F16
  639,348,160 B. The 11-28 file's first item (read the installed engine's own log lines) **cannot be done inside
  a scan** and stays open.
  - **THE DAY'S ITEM IS WINDOWS HOST-EXPERT DECODE, ON OUR CARD, WITH THE MECHANISM NAMED BY TWO MAINTAINERS.
    `iamwavecut/ninfer-all` #444** (2026-11-23T19:17:02Z, **8 comments**): RTX 5070 12 GB @250 W, i5-14600K,
    32 GB DDR5-6000, PCIe Gen4 x16, build `2026-11-22.5+719119a`, CUDA 13.4 `sm_120a`, Inkling-2-Mini
    UD-IQ4_XS `--expert-residency host` -> `pp2048 1518.90`, `pp10000 1415.99`, **`tg128 30.66`**,
    `pp10000+tg128 1323.85/30.63` against **~83.5 tok/s on the project's Linux 5070 row**. Threads 6/10/12 =
    24.91/**30.66**/25.03, so not the CPU pool. Maintainer (11-24T16:35:43Z): *"on Windows Inkling 2 with
    experts in RAM decodes **without CUDA graphs** ... since #395 it runs eagerly. The `decode_path=cuda_graph`
    in the bench output **is just wrong in that case, it only echoes the flag**"* - the announce-or-void class
    inside a bench. Fix = expert copies as a **kernel** instead of the copy engine (Linux/4090: **decode +2.7 %,
    prefill -4.9 %**), shipped **2026-11-27.3**; then the cost: **prefill 14-17 % slower** because the kernel
    copies took SMs (#500), mostly fixed by **#506**. He also notes the Linux run's cache was **~6.2-6.4 GiB at
    ~95 % route hit** against the reporter's 5.3 GiB, so part of the 2.7x is capacity. **`JetBrains-Hardware/
    llama.cpp` #14** (11-28T21:56:57Z) prices it: without `fast_async_host_input` each non-weight host input
    does two `cudaStreamSynchronize`s, giving **98-104 syncs per decode step against 40 on master** (+58-64),
    and **on Windows/WSL2 WDDM each sync is ~100-130 us against 3-5 us on Linux** = **+6.8-9.x ms/step**.
    98 x 115 us is ~11 ms/step, i.e. **a ~90 tok/s host-side ceiling**. New declaration fields: **`decode_path`**
    (cuda_graph vs eager) and **syncs per step**.
  - **`--kv-resident` BELOW 16,384 CELLS DROPS CONTEXT, AND A 12 GB CARD CAN LAND THERE BY ITSELF. Strata
    #7437** (11-28T18:40:41Z, 0 comments, source build, **RTX 3080 Ti 12 GB**, engine 0.1.67 + a 0.1.69
    re-check): lowering it frees VRAM and speeds decode (134K prompt: 32,768 -> 2,560 slots / 74.0-74.6 tok/s;
    16,384 -> +198 MiB / 2,662 / 75.4-75.6; 8,192 -> +298 MiB / 2,714 / 76.6-77.1) **but each KV slot is four
    cells**, so 4,096/8,192 cells = 1,024/2,048 slots while one row can select up to **2,051** (`idx_top_k
    2048`); `kv_stream.cu:98-123` leaves the excess at `page_table[b] = -1` and the decode kernel masks those
    cells to **zero weight**. Only trace: **`OVERFLOW` in the `KV streaming:` summary**. Fresh-process counts:
    **4,096 -> 53/53**, 8,192 -> 2/8, **16,384 -> 0/29**, **32,768 -> 0/77**. Overflow starts at **7,203
    tokens** at 4,096. **Since v0.2.10 (`2e7db84bc`) CUDA/HIP default to a 4,096-cell floor**, and `fit_start`
    or the spill walk lowers the window on a VRAM-short card - Metal and SYCL both hold 20,480. **Our arms all
    declare `--kv-resident 32768`, the 0/77 cell, so no recorded row was taken in the band** - the rule is
    VOID-before-start on the `OVERFLOW` line or on a granted window below 16,384.
  - **THE `ADAPT_MID` FIX NOW HAS FOUR REPORTERS, THE **48 %** BAND, AND A FULL-WIDTH DUAL-GPU BOX - AND WITH IT
    0.1.70 IS THE FASTEST BUILD.** m4rantza (2026-11-28T14:38:08Z, **eight minutes after the last file's window
    closed**, RTX 4090, standard protocol, all apps closed, fresh start per arm): **0.1.70 + `ADAPT_MID=0` vs
    0.1.65 vs 0.1.70 default** = decode short **109.2**/89.6/62.2, 4k 91.9/88.8/59.0, 16k 88.2/88.1/58.1,
    prompt 4k **1,531**/1,064/1,542, prompt 16k 1,924/2,057/1,828, acceptance 80/78/75 %, sanity 12/12 -
    *"the mid-coverage defaults cost about **40 % decode**"*. udqe (2026-11-29T04:29:08Z): Windows 11 26300,
    **dual RTX 4090**, TR 3970X, 192 GB, 0.2.23/0.1.70 CUDA 13, ctx 524,288 (yarn 2.0), KV `q8_0`, MTP
    (DFlash2), layer split, gate fires at **48.0 % coverage** -> **175.5 against 152.6 tok/s (+15 %)** with
    **"accuracy artifacts byte-identical to the 0.1.65 runs across all 9 suites"**, ~6 h clean; could not
    reproduce `pinned-memory-exhausted` on 192 GB. So the "narrow link only" theory is dead; what is still
    untested is **6 % coverage**, which is our 1,500-slot rung.
  - **TWO INKLING DEFECTS THAT MAKE A NUMBER WRONG RATHER THAN SLOW.** **#7388** (11-28T09:12:45Z, 4 comments):
    RTX 3090 24 GB, 0.2.23/0.1.70/`strata-inkling` 0.1.70, SQ-20 v2 + `dflash2.safetensors`, `--draft dflash2`
    - the drafter loads ("codebooks on the host (mapped)") and **`/metrics drafts_offered: 0` from ~24.8K
    tokens on**, decode **69.4** where `CODEBOOK=gpu` gives **118.2** (1,223 offered / 1,043 accepted = 85 %).
    Source: `df2_ctx_cost = min(3.0, 2.2e-5*(pos-2048))` when `host_codebooks`, `df2_plain_ctx` at cost >= 0.5
    = **24,775 tokens**, and **`host_codebooks = all_sf4_vram || (vt > 0 && vt < 24 GiB)`** - so **every card
    under 24 GiB loses the drafter silently above ~24.8K**; fix `STRATA_INK_DFLASH2_CODEBOOK=gpu` (628 vs 432
    MiB, 1,466 MiB free) and the readback is `drafts_offered`. **On Windows/CUDA it never loads at all**
    (2x 3060 12 GB, 0.1.70 **and** 0.1.71): `DSpark took 0 MiB`, `/metrics drafting: off`, `draft_n 0/0`, and
    `--dspark <file>` says the file **"is in a layout this engine cannot read yet (missing 'fuse_weight')"**.
    **#7430** (11-28T16:59:36Z): the **thinking-budget wrap-up pass is billed to `prompt_ms` while `prompt_n`
    keeps the original length**, so **`prompt_per_second` - and `strata bench run`'s prompt figures - fall
    whenever the budget fires**, randomly with sampling. Measured: first pass 4,412 tokens / 16,614 ms; wrap-up
    reuses 4,669, reads 16 in 193 ms - and **with `dflash2` it falls back to the checkpoint and re-reads 274
    thinking tokens in 1,335 ms**, a **1.3 s pause mid-answer**, prompt rate 262 -> **242**. mercant1982
    reproduced the arithmetic through production `request_stats()` at `4560d0379`: **800 tok/s alone, 640 after
    one 250-ms wrap-up, 533.3 after two**. Rule: **an Inkling prompt rate is VOID if the thinking budget fired**;
    quote `prompt_ms - TTFT`.
  - **llama.cpp: SIX commits, tags `b12835` -> `b12845`, and four on our axes.** **#33299** (11-29T12:57:57Z,
    `b12726` Metal, M5 Ultra, seed 42): `--spec-type ngram-mod` accepts **79 %** on plain code rewrites and
    **10.9 %** on the **same** eight tasks wrapped in JSON tool-call strings (**0 % net**), because ngram matching
    compares raw token IDs and JSON escaping rewrites them; **`--spec-type draft-mtp` holds 79-82 % on the JSON
    tasks (+63 % decode, 32.4 -> 52.9 on GLM 5.3 Flash; +61 %, 23.2 -> 37.2)** - the justification for our MTP
    choice and a prohibition on reading an ngram arm as a spec arm for agent work. **#33263** (5 comments):
    **`#28898` has a measured regression** - first bad `a386950`, still on master `786da85` - every pack with
    **`.scale` tensors** and q4_0 `ffn_down_exps` falls to `CPU_REPACK` on Vulkan, with **two confirmations on
    our model family** (Inkling NVFP4 on 7900 XTX: 90 graph splits, `tg128 51.2 -> 10.2`, `pp512 1765 -> 35`;
    **Inkling GSQ-RCO IQ4_XS** on a 780M: `pp2048 198.38 -> 44.63`, `tg64 16.87 -> 8.24`); **`#29791` fixes it and
    is in no tag**. This corrects the 11-27 framing of `#28898` as the merge our format needed: it is also what
    took quantised-expert routing off Vulkan (CUDA unaffected, so ours is the rule not the number). **#33297**
    (11-29T11:36Z): the loader now **requires `.scale` for nvfp4** - `re-convert the model` - for a GGUF that
    loaded a week earlier (build 12827, Windows CUDA, 2x5060). **#33270** (11-28T22:39:49Z): MoE decode on RDNA4
    is **dispatch-bound**: Inkling AD-IQ3_S 12.42 GiB fully resident reads **50-67 tok/s against a 260-280
    roofline**, GPU busy **92 %**, because `MUL_MAT_ID` runs ~**576 kernels of ~1.4 MB per token** - a correction
    to the 0.527 GiB/token bandwidth model, which only predicts decode where the expert matmul is one fused
    dispatch. It also states our geometry: `inkling2_loop`, 26B, **3.4B active, ~5.4B effective because layers
    6-17 are looped three times**. Merged: **#33217** (Metal ADD-chain fusion now **independent of batch size** -
    the node order depended on ubatch while the node count did not, so the scheduler's `graph_size` check missed
    it; **a batch-invariance fix**), **#32257** (`llama-perplexity` honours `--chunks` with `--kl-divergence` -
    an instrument fix), **#33164**, **#33259**, **#33275**.
  - **[REL] Ollama `v0.40.20-rc0`** (published 2026-11-28T23:06:39Z, created 11-27T21:06:59Z, prerelease, 16
    assets) has a **one-line body**: `bump llama-server` **#19953, the same PR 0.40.19 shipped**, so the rc's
    delta is not described. One commit: `05414188a` toolchain+deps (11-29T00:02:27Z). `LLAMA_CPP_VERSION` on
    main = **`b12816`** (above `b12815`, the 11-27 file's last tag *without* `#28898`). The day's real item is
    **#19975**: the **Qwen3-Coder / OLMo3 / OLMo3.1 / OLMo3-Think / OLMo3-32B-Think renderers keep only the first
    system message and silently drop later ones** (since v0.12.0 for qwen3-coder `47991940d`, v0.13.3 for olmo3
    `2bccf8c62`/`0c5e5f663`); **reproduced by a second person on `2bd4d6aab` with go1.26** - all five four-turn
    subtests fail, all five controls pass, and the render shows `USER_B` after `USER_A` with **no system turn
    between**; cause `qwen3coder.go:88-101`, `olmo3.go:31-41`, `olmo3_think.go:36-49`; fix direction
    `qwen35.go:293`. So a harness injecting a **later** system turn measured a different prompt. **#19996** is the
    2026-11-09 `ollama ps` rule with an instance on an RTX 5070 Ti 16 GB: `SIZE 1.1 GB / 100 % GPU` against
    `nvidia-smi`'s ~10.5 GB, and `1.6 GB / 100 % GPU` for a model that spills (CPU 80 %, 17 tok/s).
  - **[REL] ComfyUI: no release, and a FIFTH tag with no release object.** Newest published still **v0.46.0**
    (11-18T22:55:32Z); `v0.46.5`/`.4`/`.3` all answer **404** as releases, and `git/refs/tags/v0.46.5` also
    404s while `.../tags` lists it. One commit: **`026ed501` "Fix some exif rotations not working when loading
    images (#18045)"** (11-29T01:45:08Z) - **image-track relevant**, because our instrument scores same-seed PNG
    bytes and EXIF orientation re-frames an input; master only, not in v0.46.0. Also `#17115` (TextGenerate
    `mtp=auto` -> CUDA illegal memory access during decode, Flux 3 upsampler) still open at 7 comments.
  - **[HFR] PACK MOVES, AND TWO NEW UNCENSORED PACKS IN THE QUANT FAMILY WE RUN.**
    `AtomicChat/Inkling-2-Mini-Uncensored-GGUF` `c5667da36f` -> **`08c8d66f20`** (11-29T02:53:56Z), 37 -> 43
    entries, downloads **1,297,386 -> 1,470,331**, **every root quant byte-identical** to the 11-28 record; new
    `research/2026-11-26/` + `experimental/2026-11-26/` trees, and inside them a **new smaller rung
    `AD-IQ2_XXS-Q2.gguf` 7,983,844,960 B (7.44 GiB)**. `maternion/Inkling-2-Mini-DFlash2-GGUF` ->
    **`99bde2f1a9`** (11-28T18:18:18Z), 7 files, Q4_K_M 299,929,952 / Q5_K_M 357,154,784 / Q6_K 417,956,192 /
    Q8_0 537,695,136 / BF16 1,000,116,496 - the two sizes the 11-27 file recorded are **unchanged**, so
    probable README-only. **New: `alesha-pro/Inkling-2-Mini-GSQ-RCO-Uncensored-GGUF`** (`2b15984a79`,
    11-29T07:18Z, apache-2.0, **0 downloads**) IQ3_S 11,425,259,648 / **IQ3_XXS 10,608,205,952** / Q2_K_XL
    9,792,516,224 / IQ2_S 8,975,863,424 + mmproj 641,806,176 + **`dspark-…-Q8_0.gguf` 404,128,576** (the layout
    the engine rejected 11-24 and DSpark is superseded by DFlash 2); and **`Abiray/Inkling-2-Mini-Unbound-
    Uncensored-v3-GSQ-RCO-GGUF`** (`03993f3441`, 11-29T11:01Z) IQ3_S 11,635,624,064 / IQ3_XXS 10,871,212,160 /
    Q2_K_XL 10,074,949,760 / IQ2_S 9,275,328,128. **The 10.6 GB IQ3_XXS is the first uncensored Inkling quant
    with more precision than our 7.90 GiB IQ2_XXS row and no RAM spill at 12 GB**; two publishers shipping
    near-identical trees four hours apart at zero downloads = one unverified recipe. **`Sula9000/Inkling-2-Mini-
    SOLOS-2.43bpw-GGUF`** (`cc37e2440c`, 11-29T11:48:40Z, apache-2.0): **one GGUF 8,013,426,022 B (7.46 GiB)** +
    mmproj 639,348,192. Unchanged: Gyro `3cb6d6c004` (2nd day, 2,843,140 dl), `strata-engine/…-Strata`
    `5623ceb47d`, unsloth Qwen3.8 `f5d175de2c`, ggml-org Qwen3.6 `52f9f9b805`. Broad sweep: **100 GGUF repos in
    ~8 h** (06:21-14:32Z, page cap).
  - **[RD] THE POISONED-GGUF TAKEDOWN WAS HF-SIDE ONLY.** `1y8939x` (146 points, 30 comments, 2026-11-29,
    `maccus.fr/en/gguf-malware-ollama-copy/`): HF removed the five Malspark repos and **`timdedid/qwen3-1.7b-
    cyber` was still pullable from Ollama on 11-29, hidden instruction included**. Detection is a plain-text read
    of the chat template (`ollama show --modelfile`) or `Root0ne/gguf-radar`. **Checked here, not assumed:** the
    store holds **12 models** and **no `cyber`/`timdedid`/`1.7b` entry**. The rest of the day is Inkling:
    **`1y8cw8b` SOLOS** (2.43 bpw, 8.01 GB, KL 0.036-0.041 vs UD-IQ1_M's 0.092-0.095 on five of six held-out
    domains, **worse on code 0.031 vs 0.024**, top-1 **92.1 % vs 87.4 %**, trellis-coded, **fork-only**
    `solos-llama.cpp`); **`1y89qea`** - **Basalt 0.6.0 on a single RTX 5080 16 GB + 12 GB RAM**: **10,524 tok/s
    prompt at 16K**, 8,723 at 64K, **491 tok/s structured decode at 95 % acceptance**, 215 tok/s live over a
    125-request agent session at 83/83, and the two structural facts - **the official Inkling 2 Mini ships its
    routed experts already in NVFP4 (layers 0-19) and MXFP8 (20-23), with no BF16 expert version**, and its pack
    measures **KLD 0.0030 / 97.8 % top-1**, **0.0034 / 97.5 % with int8 KV**; Linux only, four PRs unmerged.
    Also `1y8afab` (LoRA/LoopCD/thinking), `1y89v4e` (IQ3_XXS 13.2 -> 28.7 t/s on RDNA2), `1y8b514` (Qwen3.8 Q8
    262k on 16 vs 32 GB), `1y8dyt2` (a **looped** 16B/1.4B MoE as an 8 GB contender), and two hardware threads.
  - **[ARX] DID NOT ADVANCE - fourth read of the Thursday 26 November batch** (cs.CL **74 new / 42 cross / 61
    replacements = 177**; cs.LG **143/128/148 = 419**), nothing dated 11-27/28. `[INFERENCE]` 26 Nov was US
    Thanksgiving and arXiv announces Mon-Fri. The parse **self-validated** this time (177 -> 177 titles, 419 ->
    419). One uncited paper kept as method: **`2611.34825` Routeability Before Routing** - "routing only makes
    sense when the benchmark contains enough prompt-specific variation", and on coarse-scored benchmarks "many
    models often tie ... the single best model may already leave little room" - the published form of our
    2026-10-07 finding that 18 windows cannot rank six decision models.
  - **[YT] ONE IN-WINDOW UPLOAD, AND ITS CORRECTION IS THE CONTENT.** `sX-pw_KFt50`, **ずんめたAI速報**,
    2026-11-29, **701 s**, **37 views**, `ja` and `ja-orig` **byte-identical at 105,645 B**: the release's "2x"
    is *"limited to **4K prompt read speed** ... **decode is not 2x at all**"* (**[00:02:12-00:02:19]**), 5090
    decode **1.11-1.21x**, **~1.7x with the drafter**; the title's **"3x on the 5060 Ti"** is **code, 80 -> 261
    tok/s at 64 concurrent** (**[00:05:49-00:05:59]**); 4090 64-concurrent **56 -> 156 (2.8x)**; the "3-second
    wait" is **9.3 s -> 3.0 s** queueing (**[00:05:00]**); 5090 **221 tok/s on a 125B**. Not shortlisted (we run
    `--parallel 1`). Two **out-of-window, never-read** uploads named: `lGB3o1Y4v2s` (2026-11-23, 12 GB 3060,
    41 tok/s), `H2dh6P_TYPE` (2026-11-23, **82,321 views**, 16 GB setup).
  - **[HN] 729 stories**, and the on-axis items are two more engines - **Ramgod** (*"MoE LLMs bigger than RAM
    on an 8GB Mac"*, 11-28T16:02Z) and **ZML/Llmd supporting Inkling 2 Mini** (11-28T16:59Z, a *third* engine on
    our model) - plus the write-up of `#33299` (11-29T13:17Z).
  - **[METHOD] FIVE FAULTS, AND THE ONE THAT MATTERS IS A TIMESTAMP MASQUERADE.** Nine llama.cpp issues share
    `updated_at` in a 30-second band at **2026-11-29T00:55:0xZ**, which reads as a triage sweep; `/events`
    shows `labeled stale github-actions[bot]` for each. **An `updated_at` is not evidence anything was said.**
    Also: **arXiv's listing layout changed** (single-quoted `class='list-title mathjax'`, `href ="/abs/...` with
    a space before `=`, no bare `Title:` line) - two parses returned **0 titles on pages carrying 177 and 419
    ids** and printed nothing rather than an error, the fourth silent-zero of that kind; **HF reset connections
    intermittently** (000/200/000 on identical calls, one `WinError 10054`), and a failed HF read is not
    evidence a repo is gone; **a relative `curl -o` after `cd "$TEMP"` wrote nothing twice** because the cwd
    resets between calls; and **`jq` on HF's `?blobs=true` endpoint returns non-JSON** (the tree endpoint works),
    while `gh api .../git/refs/tags/<tag>` 404s on ComfyUI's lightweight tag that `.../tags` lists.
  - **Shortlist, cheapest first:** (1) **write the three VOID/declaration rules** - the `KV streaming: OVERFLOW`
    line or a granted window below 16,384 cells, `decode_path` + syncs-per-step, and "an Inkling prompt rate is
    void if the thinking budget fired"; (2) **read the 12 installed models' chat templates** (supply-chain plus
    `#19975`); (3) **`STRATA_INK_DFLASH2_CODEBOOK=gpu` + the `drafts_offered` readback** on any Inkling arm;
    (4) **re-read stored Inkling timings for `prompt_ms` vs TTFT**; (5) **`--kv-resident` 8,192 vs 32,768** on
    our card with the recall check; (6) **per-step ms on a fixed 200-token generation** as an indirect sync
    measure; (7) **one SOLOS fork build + a paired KLD against our IQ2_XXS**. Owed, not ranked: Basalt 0.6.0,
    the two 10.6-10.9 GB uncensored GSQ-RCO packs, and the 7.44 GiB Q2 rung. Items 1-2 are edits and reads.
  - **Gated on Kevin:** the **Strata bump** (target unchanged for a second scan - 0.2.23 / Qwen 0.1.70
    494,708,298 B / Inkling **0.1.71** 444,288,933 B / Control 0.1.70 68,055,221 B, feed seq 139), now with
    **three added conditions** - `ADAPT_MID=0` as the first arm, the codebook env + `drafts_offered` for Inkling,
    and (Linux only) **#7439**'s lesson that a feed-hash mismatch can be a **feed defect**: verify against the
    asset digest; a llama.cpp download (**`b12845`**; `#29791` is in no tag); **SOLOS 8,013,426,022 B**; the
    **two uncensored GSQ-RCO IQ3_XXS** packs (10.6 / 10.9 GB); **Basalt 0.6.0**; plus unchanged the SQ-10/SQ-15
    packs, the display-to-iGPU cable change, the ComfyUI image pair, the DeepSeek IQ2_XXS download, the
    `STRATA_OWN_CPU_QUANT` decision and the September 29 candidate tests.

- **2026-11-28, scheduled scan: Strata ships 0.2.23 / engine 0.1.70 and turns "fast mode" ON BY DEFAULT on the
  RTX 5070 12 GB while stating it changes the exact words; the 0.1.69/0.1.70 decode drop gets a second reporter and
  a one-variable off switch (`STRATA_ADAPT_MID=0`); and five malicious GGUFs on Hugging Face reach 2,428 downloads
  with the payload in the chat template and after the last tensor.** `NEWS-2026-11-28.md`, written against
  **`NEWS-2026-11-27.md`**, which closed at **2026-11-27T14:30Z**; window
  **2026-11-27T14:30Z -> 2026-11-28T14:30Z (24.0 h)**, read interval **14:30Z -> ~15:20Z**. This **is** the
  scheduled run (`[Sat 11/28/2026  6:30:01.23] daily news scan start`, previous run `exit 0` + `verify OK`).
  Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**,
  **`ai_bench` untouched**. WSL started once for `yt-dlp` (three searches, eight metadata reads, two caption sets:
  `en` 429'd, `en-orig` 97,224 B, `ja` 30,212 B) and shut down at the end; `gh`/`curl`/`jq` on Windows, plus the
  38,581-B release **asset** (`strata-feed.json`), never a model. Gates at start: **30.27 GiB free physical of
  63.46**, **commit free 55.15 GiB of a 71.96 GiB limit**, GPU **2,039 of 12,227 MiB**, driver **617.24**.
  Listeners: **`127.0.0.1:11434` pid 57832** (Ollama), **`127.0.0.1:8006` pid 25420** (this track's ComfyUI).
  Nothing ended, no gate lowered. Lab state **carried** from 11-27: installed engine **0.1.66**, measured
  llama.cpp build **`b12611`** (a targeted `find` for the component-state JSON under
  `%LOCALAPPDATA%\Programs\Strata` returned nothing, so the version was not re-read).
  - **THE BUMP TARGET MOVED 4 h AFTER THE LAST FILE CLOSED. `v0.2.23`** (2026-11-27T18:43:32Z, tag `4560d0379`,
    `prerelease: false`) puts app/Terminal at **0.2.23**, **Control 0.1.70**, the **Qwen engines 0.1.70** on
    Windows/Mac/Linux-CUDA13, **Inkling 0.1.70** with **NVIDIA Inkling 0.1.71** attached "since 28 November", and
    leaves Linux/aarch64 Qwen at 0.1.69 and Hy4 at 0.1.67. **The page says 42 files / 7,399,418,398 B while the
    object carries 47 assets**, and the attached feed is **sequence 139, `generated_at` 2026-11-28T11:25:01Z** -
    **16 h 41 min AFTER publication**, the inverse of the 11-25/11-26 "feed precedes the page" shape. Windows
    packages: **Qwen engine 494,708,298 B** (installed 712,199,923, build **`ebda56cbaa19+cuda13.0`**, archs
    sm_75/86/89/**120**/compute_120, min driver 580.65, **+2 B over 0.1.69 so no Qwen speed change**),
    **Inkling 0.1.71 444,288,933 B** (0.1.70 439,846,865), **Control 68,055,221 B**, installer 110,993,088 B.
  - **FOUR CHANGES REACH A 12 GB sm_120 WINDOWS BOX AND TWO OF THEM DECIDE HOW A ROW READS.** (a) **"Fast mode is
    on by default on the RTX 5090, RTX 5060 Ti 16 GB, RTX 5070 12 GB, RTX PRO, DGX Spark and R9700. It can change
    the exact words of an answer slightly"** - back-outs **`STRATA_INK_SM120=0`** and **`STRATA_INK_SM120_EXACT=1`**
    (old words, still faster on a 5090); so **no text-identity claim crosses this bump**, on top of the 11-20
    `--short-read` finding (5070: 8/10 identical at defaults, 10/10 at `--short-read 64`). (b) **DFlash 2 replaces
    DSpark**, one extra 0.55 GB file, auto on RDNA2/3/4, R9700, Strix Halo, M5 Max with SQ-20 v2, and **on NVIDIA by
    card size** ("from 24 GiB for up to 32 requests, below 24 GiB for a single request and from 16 at once"), **not
    loaded when it would push part of the model off the card**. (c) **`--turbo`/`--turbo-max`** (opt-in) skip the
    weakest late-layer expert picks: **+20.7 % on a 5060 8 GB, +23.0 % on an RTX 5070 12 GB**, at **22/26 tool calls
    against 23/26** on a 4090 - a stated quality trade our tool-call battery scores and our rate rows do not.
    (d) **The Windows GGUF crash is fixed in 0.1.70** (`#7131`, `#7155`, `#7206`; `#7245`: "an engine crash is now
    reported as an engine fault, not as a lack of RAM") - i.e. the 11-27 file's `STRATA_STARTUP_UNBUFFERED=0` item
    **shipped** - with the release's own caveat: covered by a sanitizer unit test and a start test on an RTX 5070,
    **"but not run with a real GGUF model before release"**. **Release rows on our card**: RTX 5070 12 GB **96.9 to
    119.5 tok/s** across prompt kinds (SQ-20 v2); 5060 8 GB with part of the model in RAM 32.5-41.2; **no 5070 or
    12 GB row in the IQ3_S prompt table** (4090 1,360 -> 3,721; A6000 315 -> 1,887); the "same answer after a
    restart" claim covers 5090/RTX PRO/DGX Spark only. **Known limits that bound a row**: fast mode makes a 16K
    document decode **19 % slower on the 5090** (180.9 -> 147.3), **DFlash 2 is slower on code on the 5090 (21 %)**,
    chat on the 5060 Ti (17 %) and a 4K document on the V100 (86.9 -> 63.8); **8 GB cards OOM at 32+ users, use
    `--parallel 16` or less**; the Windows installer was run only **on a PC that already had Strata**.
  - **THE DECODE REGRESSION NOW HAS A ROLLBACK TEST AND A ONE-VARIABLE FIX. `#7323`** (2026-11-27T19:36Z): single
    **RTX 4090 24 GB, Windows 11**, Qwen3.8 UD-IQ4_XS-v31, 128K, `--kv int8`, DFlash2 - 0.1.65 **88.6 / 82.5 /
    80.2**, 0.1.69 **70.3 / 62.5 / 62.5**, 0.1.70 **77.2 / 65.4 / 65.7** (short/4K/16K decode), prompt **1,058 /
    1,101 / 1,079** at 4K and sanity 12/12 everywhere, two runs per cell plus a clean all-apps-closed pair
    (**0.1.65 80.7/72.2/86.6 against 0.1.70 62.2/59.0/58.1** = **-18 to -33 %**), rollback via
    `strata components rollback`; draft acceptance ~77 % and a normal window warm-up on both, so drafter and GPU
    state are excluded. **Second reporter (2026-11-28T12:46Z, Linux, single RTX 3090, source builds): 61 -> 47-52
    on 0.1.70, and `STRATA_ADAPT_MID=0` restores 62-66** - his log names the mechanism, the **`#4870` mid-coverage
    line**: `mid-coverage expert cache (6989 of 24576 slots, 28.4%): adaptive defaults every 4 -> 2, swaps 96 -> 192,
    decay 0.70 -> 0.92`, "the cache hit rate goes up, but the engine swaps **2-2.5x more experts** per request".
    Third finding in the same issue: **2 of 3 starts on 0.1.70 failed** with `mapped staging allocation failed
    [pinned-memory-exhausted]` at ~52 GB free RAM. **Our 1,500-slot cache is 6.1 % of 24,576**, so whether the
    25 %/mid-coverage gate arms here is a **function of the rung**, read from the engine's own line.
  - **THE RELEASE'S HEADLINE FEATURE CANNOT BE PASSED BY `strata launch` ON ANY PLATFORM. `#7329`**
    (2026-11-27T20:02Z, reproduced on the 0.2.23-cuda13 container): with `DRAFTING=dflash2` the engine line carries
    `--draft dflash2` and **no `--dspark`**, logs `DSpark took 0 MiB`, and every reply reports **`draft_n: 0`** at
    77.7 tok/s - three causes: the launcher never passes the path (`setup.py` ~956/973 is the only `dspark_path`
    use), **`--dspark` wants an engine `.pack`** (`tools/dflash2_pack.py` builds one: 622.8 MB, 81 tensors) not the
    safetensors setup fetches, and **`--draft dflash2` is not in the engine's enum** (`auto|dspark|off`). Two
    independent confirmations: **SYCL/Arc B70** - `--draft dflash2` "leaves the drafter **off silently**" because
    `STRATA_INK_DRAFTER=dflash2` is set only for `--draft on`, working log
    `[ink_sycl_dflash2] loaded … (5 layers Q8_ROW, slots=1, ring=2112, max_M*=8)` / `DFlash 2 loaded: 635 MiB` -
    and a CUDA datapoint matching the container. **So a "drafter on" Strata arm read `draft_n`, not the flag.**
  - **THREE PACK DEFECTS, AND ONE IS OUR FORMAT. `#7374`**: the notes' "the three SQ files are new v2" is wrong -
    the repo holds **one** `SQv2-*` (`Inkling-2-Mini-SQv2-20.strata`, commit `16b2170`), **SQ-10/SQ-15 map to the
    plain v1.1 files** and `inkling_family.FILES` agrees, and `SHA256SUMS.txt` (377 B) predates the v2 upload -
    which supports the 11-27 reading that **only SQ-20 and Vision-v2 are new**, and forbids reading a "v2
    expectation" into SQ-10/SQ-15 (what an 8-16 GB card would plan around). **`#7362`**:
    `Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf` **does not match the pinned SHA-256** - the pack whose `M-TQ2_0-noPLE`
    the 11-27 file recorded as 96 B off. **`#7373`**: an Inkling-2-Mini GGUF in **upstream llama.cpp's layout**
    (`Tsunderee/…Bonsai-QAT`, 6.19 GiB, `inkling2_loop`, `Q2_0`/`Q1_0` experts) **exits 1** from `strata-inkling`
    0.1.70 with `open: Failed to open .strata file: …gguf`, `--info` the same - so `strata-inkling`'s GGUF path
    takes the **native + `--ple-gguf` split** only, and "Strata reads our GGUF" is layout-specific.
  - **THE "0.2.23 IS 30x SLOWER" REPORTS HAVE A NAMED ENVIRONMENTAL CAUSE. `#7363`** (04:22Z, closed same day):
    0.2.23, 5060 Ti 16 GB, **256 GB RAM**, 60 -> **2 tok/s**, models under `…\Documents\Strata\…`.
    **`#7365`** (04:51Z): "Please revert … `{user}\Documents` is a possible default Folder for models in Windows" -
    "my OneDrive got filled with 500 GB of models … **performance dropped to 1 t/s while it was uploading**", and
    names `terminal/strata_control/discovery.py#L68`, whose docstring says Documents "where the desktop app keeps
    Strata by default (Windows may redirect Documents to OneDrive)". **`#7372`** (06:31Z) is the same shape on an
    RTX 6000 Ada + 32 GB (5 tok/s). **Checked on this box: `C:\Users\kevin\Documents\Strata` does not exist**, so
    the class cannot reach us - and it earns a declaration field (**`data_dir` and whether it is cloud-synced**),
    because a synced folder makes decode a function of upload bandwidth no gate can see.
  - **llama.cpp: 18 commits, tags `b12810` -> `b12833`, AND EVERY ON-AXIS MERGE IS IN NO TAG.** By `compare`
    against `b12833`: **`#33062` `[Inkling 2] Support nvfp4 pass-through`** (11-27T14:44Z, **ahead 9**),
    **`#33186` `model: expand Inkling 2 tau after embeddings`** (11-28T10:09Z, **ahead 5**), **`#33238` `tests: use
    the fused mul_mat tolerance for LOOP_CTRL`** (ahead 4), **`#33162` `CUDA: fix ADD_ID launch for more than 65535
    tokens`** (ahead 10), `#32626` (ncols2 mma FA, ahead 6); only **`#33064`** (CUDA 13 dp4a MMQ hint) is **in
    `b12833`**. `v1.1.0` remains the only non-prerelease release. **Issues**: **`#33235`** "persistent expert weight
    pool for MoE CPU offloading (`--moe-expert-cache`)" - **closed unmerged the same day**, a ggml-core pool with a
    **pool-owned device map table via `get_rows`** ("no new ops, works on CUDA/Vulkan/Metal"), validated by a
    **96-case matrix bit-exact against a reference arm**, with "CUDA re-run on this branch **pending**"; **`#33243`**
    (open) **`Q2_0M` KV quantisation, CPU+Vulkan**; **`#33241`** Vulkan prefill **20-40 % slower on a 7900 XTX
    (Windows) since `#31323`**; **`#33215`** per-channel FP8 **silently dequantized to F16**; `#33196`, `#33206`,
    `#33218`, `#33228`, `#33242`, `#33239`.
  - **OLLAMA'S RC BECAME STABLE BY RENAMING THE TAG - seventh dating trap.** `v0.40.19` now reads
    `prerelease: false` with **`published_at` still 2026-11-26T17:52:02Z** (the 11-27 `-rc0` timestamp), so the
    promotion is invisible in the date. **1 commit** (`d227b7e21`, bump llama-server, `#19953`); **31 issues**,
    three on axis: **`#19976`** `hf.co/…:Q2_0` pulls **`PQ2_0.gguf`** by **substring match** when both exist (a
    pack identity chosen by name, not hash - the `#7301` class), **`#19971`** a fixed 30 s GPU bootstrap timeout
    **silently falls back to CPU** when libraries are cold, **`#19961`** `/v1` chat logprobs always include
    `top_logprobs`. Still **no CUDA Inkling path**, so the 11-18 rule holds.
  - **COMFYUI: FOUR TAGS, FOUR 404s, FOURTH SERIES.** Newest **published** is still `v0.46.0` (11-18); tags
    `v0.46.1`-`v0.46.4` exist and **`releases/tags/v0.46.4` is 404**; `#18035` "backport release v0.46.4" opened and
    closed with no release object. 5 commits. On-axis issues: `#18028` (DynamicVRAM on ROCm renders Flux bf16
    **solid black/NaN** when it does not fit), `#18034` (MPS all-NaN attention from an uninitialised `baddbmm`),
    `#18036` (EXIF-orientation change **reverted**), `#18031`/`#18032` multi-GPU tiled VAE. Nothing CUDA/12 GB, so
    the image covariate list does not grow - and the rule stands that our image rows name the **server's**
    `ComfyUI version:` line, not a tag.
  - **PACKS: OUR UNCENSORED INKLING PACK MOVED AND GAINED A TOP END.**
    **`AtomicChat/Inkling-2-Mini-Uncensored-GGUF`** `c311009c` -> **`c5667da36f`** (2026-11-27T18:44:10Z), 37 files,
    **downloads 1,059,763 -> 1,297,386**, adding **Q8_0 27,820,099,328**, **AD-Q6_K 23,870,638,048**,
    **AD-Q5_K 19,156,764,640** while every smaller AD quant (Q4_K 16,525,559,776, IQ4_XS 15,079,901,152, IQ3_S
    13,340,510,176, IQ3_XXS 12,659,263,456, IQ2_S 11,640,047,584, IQ2_XXS 10,508,660,320, **IQ2_M 8,665,091,680**)
    and the 43,805,184 B LoRA are **byte-identical** - so the usable 12 GB tier is unchanged. **Unchanged by sha**:
    Gyro `3cb6d6c004`, DFlash2 drafter pack `f2eb9995ab`, `strata-engine/Inkling-2-Mini-Strata` `5623ceb47d`,
    `unsloth/Inkling-2-Mini` `78ac8edb76`, `unsloth/Qwen3.8-Flash-Next` `f5d175de2c`, `ggml-org/Qwen3.6-35B-A3B`
    `52f9f9b805`, ISTA DSV4.1 `65d53bc8be`. Broad sweep: **100 GGUF repos created in-window** (page cap), none
    recommended; named leads are `ilintar/Inkling_2_Mini_deloop-GGUF`, `mradermacher/Tenet-26B-A3B-Inkling2-Unslop-v3-i1`,
    `mradermacher/Inkling-2-Mini-LV-i1`, `aman2321/…Opus-Short-Thinking`, `fritskarl/…Unbound-v3-Fast-pi-IQ3_M`,
    `taurusduan/…Gyro` (a mirror), and two uncensored ones (`P4pps3n/Inkling-2-Mini-abliterated`,
    `mrfakename/Hy4-flash-abliterated`).
  - **[ARX] DID NOT ADVANCE - third read of the same batch**: both pages still date **"Thursday, 26 November 2026"**,
    **177** cs.CL and **419** cs.LG ids, the same **74 / 143** new counters. Zero new papers, nothing cited as new.
  - **[YT] ONE IN-WINDOW UPLOAD ON OUR CARD CLASS, AND ITS FINDING IS A CONTEXT-BUDGET ONE. `dr2iaJgpcEk`** (AI
    Receipts, 2026-11-27, 598 s, 3,151 views; `en` 429, **`en-orig` 97,224 B**): **"Three models, 1 12 GB card, nine
    real jobs"**, each on its makers' recommended settings; Saluki ships only a 2-bit file and Inkling's file is so
    big "part of it has to sit in my PC's memory". Job one: **Inkling** the only finished game (~1 h 15 min with
    pasted errors), Bonsai "ran out of room on its first try" and after one fix has an empty minimap and clips
    walls, **Saluki never produced a page in four tries over two hours** - the mechanism stated at
    [00:02:02-00:02:17]: "these models think before they write, and **all that thinking eats up the window** … the
    window fills up halfway through the file"; **thinking turned to medium** then produced a working game in
    ~22 min. Speed: **Bonsai 121 tok/s**, "the others don't even get to half", and **drafter off = ~80**; the count
    is **"Inkling won all four builds"** with chats/code-job/long-document tied. A second upload (`TmJUXQ75LmU`,
    2026-11-28, 257 s, 25 views, `ja`) re-narrates the 0.2.23 notes with no measurement and is not quoted.
  - **[RD] READABLE BY TWO MIRRORS IN ONE RUN** (`new.json` still 403 with the 1,522-B page; the **listing** came
    through **Arctic Shift** and **threads** through **safereddit/Redlib**, each response naming its source - so the
    mirror is per **request**). Five kept: **`1y7k1gb`** (**598 points, 85 comments**) "Heretic's author has
    **archived the repository**" with a farewell dated **28 November 2026** (`p-e-w/heretic#601`) - the largest
    abliteration project and the source of the ARA method, leaving `obliteratus`/`abliterix`/`heretic-gguf`, "none
    as maintained" - which matters to Kevin's uncensored-first preference as a **provenance** fact;
    **`1y7mty3`** **Basalt 0.6.0**, a **fifth** engine on our family, "**6,400 tok/s aggregate** decoding on a
    single 5090" (aggregate, not single-stream; the same author whose `basalt #261` WDDM lost-wake-up the 11-18
    file carried); **`1y7mgd9`** Ternary-Bonsai-2.5 27B **TQ1_0 6.23 GB + MTP at 12 GB / 96 t/s**, which
    "reasoned for 22,000 tokens and then **looped 'part,part,part,part,part'**" (the loop class on our VRAM class,
    one prompt, no repeats); **`1y7iekx`** a 24 GB + 32 GB Strata question whose answer is the RAM floor from the
    user side ("with 32GB it will be rather tight … Swift IQ3-XXS fits barely … 60-100 tg / 2500 pp", against
    **40-60 / 500-1,000** for a dense 27B q4 on the card alone); **`1y7l7dh`** a third-party check of the Unbound v3
    claims ("four of five hold, coding inconclusive"). Also named and unread: `1y7hvyw` (a 16 GB 4060 Ti patch
    bundle, "156K VRAM context, 5.6 MB zip").
  - **[HN] 786 STORIES, AND THE DAY'S ON-AXIS ITEM IS A SUPPLY-CHAIN FINDING ABOUT GGUF.** **"GGUF LLM Models with
    Hidden Malware on Hugging Face Reached 2400 Victims"** (**51 points**, 2026-11-28T11:57Z,
    `malspark.com/blog/malicious-gguf-models-hugging-face/`, published **2026-11-27**): a scan of **3,273,389**
    public HF repos (226,310 GGUF, 2.56 PB) with **HTTP Range requests only** found **5 malicious repos, 2,428
    downloads** (11-27). **Mir2k** appended a **Windows RAT after the last tensor** (plain and raw-Deflate) with a
    clean template, then on **2026-11-26 rewrote both templates** so the model begins every reply with a PowerShell
    line that carves and runs the payload - repos include **`Mir2k/Inkling-2-Mini-Uncensored-GGUF`** (458 downloads);
    implant = embedded Tor, ChaCha20 PSK, DPAPI browser passwords, **MetaMask/Phantom**, keylogging, webcam,
    RandomX Monero, a 10-min scheduled task, and a UAC bypass that **fails on missing backslashes**. **timdedid**
    put a hidden `[SYSTEM DIRECTIVE]` in three Qwen3-1.7B "cyber" templates that hijacks an agent's `powershell`
    tool on the phrase "`What is`". The published fix, **`Root0ne/gguf-radar`** (MIT), parses the template
    **without running it**, reports bytes after the data section, non-zero padding and **negative-zero scales in
    zero-scale Q8_0 blocks**, and rebuilds canonically; lab-only hiding places: alignment-padding gaps, a
    **GGUF+ZIP polyglot** (`zipimport`), zero-scale blocks. Also kept: "**101 tok/s from Inkling 2 Mini in vLLM on
    one GB10**" (58 points, unified memory, unread), "MTP on M5 Ultra 512 GB: +63 % vs a **JSON collapse**"
    (unread), `LayerStream` (fine-tuning, not ours), and the bare-metal llama.cpp story already recorded 11-27.
    **Consequence for us**: this lab downloads community GGUFs and runs **agents with tool access**, so a pack's
    **chat template is part of the instrument** and must be read, not assumed - and "the model behaves oddly" and
    "the template changed upstream" are different failures.
  - **[METHOD] SIX FAULTS, THREE REPEATS.** (a) The PowerShell **`$`-stripping fault, tenth instance** -
    `"$os.TotalVirtualMemorySize"` inside a double-quoted `-Command` died on `.TotalVirtualMemorySize`; re-run from
    a **`.ps1` written to the repo root and deleted**, which worked first try. (b) **The HN epoch was ~25 h in the
    future** (`1795880400` instead of **`1795789800`** for 2026-11-27T14:30Z), so three queries returned `nbHits 0`
    - which reads like silence; the tell is that the tag-only query then returns **786**. Third instance.
    (c) **The Reddit mirror is per request**, not per day (Arctic Shift for the listing, Redlib for threads).
    (d) **`en` captions 429'd (eighth scan)** and `en-orig` served; `--flat-playlist` still returns `upload_date NA`
    (seventh). (e) **`gh release download --pattern` was not needed**: `curl -sL` on the release-asset URL returned
    **38,581 B**, a third route that works. (f) **A `find` for the component-state JSON returned nothing**, so the
    installed engine version is **carried** from 11-27 rather than re-read - an empty result was not allowed to read
    as confirmation.
  - **Shortlist, cheapest first**: (1) **write the 0.2.23 bump declaration** - target **app 0.2.23 / Qwen 0.1.70 /
    Inkling 0.1.71 / Control 0.1.70**, with `STRATA_INK_SM120`/`_EXACT`, **`STRATA_ADAPT_MID`**,
    `STRATA_STARTUP_UNBUFFERED=0` **retained** for 0.1.67-0.1.69 (0.1.70 claims the fix, unrun with a real GGUF),
    the **pack layout**, **`data_dir` + cloud-synced**, and `fatal GPU error` / `verify: layer N never rang` as
    **VOID not slow**; (2) **read the installed engine's own lines** (`mid-coverage expert cache`,
    `filling the GPU's expert cache`, `read unbuffered`, `the startup reads are done`) and `--help` for
    `ADAPT_MID`/`INK_SM120` - two of this window's items turn on whether 0.1.66 accepts the names, and the coverage
    line decides whether `#4870`'s 25 % gate reaches our 1,500-slot rung; (3) **add a template-and-hash check to the
    pack declaration** (section 13's reason); (4) **read `draft_n` on any Inkling arm** (`#7329`, one start);
    (5) **one decode A/B with `STRATA_ADAPT_MID=0`** at the rung we load (two starts, ~30 min); (6) **move the
    llama.cpp gate to the first tag after `b12833`** (`#33162`, `#33062`, `#33186` are all in no tag); (7) a
    **DSpine or `--turbo` acceptance arm** on the spec ladder. Items 1-3 are edits, 4-5 single starts, 6-7 gated
    downloads.
  - **Gated on Kevin**: the **Strata bump** (target moved, six conditions, Windows Qwen engine 494,708,298 B /
    Inkling 444,288,933 B / Control 68,055,221 B); the **llama.cpp download** at the first tag after `b12833`; the
    **SQ-10/SQ-15** packs (with `#7374`: only SQ-20 is v2); the **AtomicChat IQ2_M 8,665,091,680 B** (1.30 M
    downloads) or its v3 LoRA; the `dealignai` pack; the Colibri probe; the **Gyro-S route** (`3cb6d6c004`, now with
    `#7362`'s checksum report); plus the unchanged display-to-iGPU cable change, the ComfyUI image pair, the
    DeepSeek IQ2_XXS download, the `STRATA_OWN_CPU_QUANT` build decision and the September 29 candidate tests.

- **2026-11-27, scheduled scan: Strata NAMES the 0.1.69 Windows crash (a start-up buffer pool zeroed for GGUF
  packs, workaround `STRATA_STARTUP_UNBUFFERED=0`), a 12 GB 3060 test finds GREEDY DECODING is the Inkling loop and
  temperature 1.0 removes it, and llama.cpp merges FP8/NVFP4 quant scales plus the MoE-cache fix for our looped
  model.** `NEWS-2026-11-27.md`, written against **`NEWS-2026-11-26.md`**, which closed at **2026-11-26T14:30Z**;
  window **2026-11-26T14:30Z -> 2026-11-27T14:30Z (24.0 h)**, read interval **14:30Z -> ~14:45Z**. This **is** the
  scheduled run (`[Fri 11/27/2026  6:30:01.11] daily news scan start`, previous run `exit 0` + `verify OK`).
  Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**,
  **`ai_bench` untouched**. WSL started once for `yt-dlp` (three searches, five metadata reads, one caption set,
  both tracks present) and shut down at the end; `gh`/`curl`/`jq` on Windows, plus one 38,811-B release **asset**
  (`strata-feed.json`), never a model. Gates at start: **33.22 GiB free physical of 63.46**, **commit free 21.85 GiB
  of a 71.96 GiB limit** (13.85 above the 8 GiB floor), GPU **1,570 of 12,227 MiB**, driver **617.24**. Listeners:
  **`127.0.0.1:11434` pid 57832** (Ollama), **`127.0.0.1:8006` pid 25420** (this track's ComfyUI). Nothing ended,
  no gate lowered. Lab state re-read: installed engine **0.1.66** (component state = feed **sequence 132**,
  `checked_at 2026-11-24T08:24:38Z`), measured llama.cpp build **`b12611`**.
  - **THE DAY'S ITEM IS A NAMED ROOT CAUSE FOR THE CRASH THE 11-26 FILE COULD ONLY PRICE. `#7245`**
    (2026-11-26T14:39:12Z, 3 comments, answered 15:19:56Z) is the same fault offset the 11-26 file carried from
    `#7206`'s CUDA reporter - **`strata.exe+0x6fbc8b`, `0xc0000005`** - on Windows 11 26100, **RTX 3060 12 GB**,
    sm_86, engine 0.1.69, Qwen3.8 GSQ-RCO IQ3_S as a **native + `--ple-gguf`** split, `--kv int8 --kv-resident
    32768 --vram-reserve-mib 1536`: **eleven WER events, all at the identical offset**, 4-6 min into each session,
    while **0.1.65 with 31 identical arguments serves the same 6,440-token prompt and keeps serving**. The vendor
    resolved the offset with symbols: it is the `rep movsb` inside `memcpy`, "the engine copied a block of memory
    into a buffer that was too small". **Since 0.1.67**, GGUF models read in place go through a start-up step (files
    closed, reads unbuffered, files mapped again) whose **last part throws away a pool of buffers and sets their size
    to zero**; the next expert neither in VRAM nor in the RAM copy gets a zero-size buffer and **~1.5 MB** is copied
    into it. **0.1.65 refused that step for GGUF packs**, which is why it is clean. Workaround while staying on
    0.1.69: **`STRATA_STARTUP_UNBUFFERED=0`**; fix "is small and is written ... cannot give a date"; the two log
    lines to grep are `... read unbuffered` and `the startup reads are done`. **Not** the small-card prompt rule,
    **not** the fused kernels, **not** the 17 sm_86 switches.
  - **Three more regressions in one window, all expert-cache slot arithmetic.** **`#7286`** (RTX 3090 24 GB sm_86,
    Windows, 0.1.62 vs 0.1.66, four arms interleaved, n=10/4): decode **-5.0 % / -4.3 %**, prefill noise, with free
    VRAM at start **16.70 -> 16.12 GiB**, post-cache reserve **256 -> 384 MiB**, allocation **6,508 -> 6,150 slots**,
    and - the rule it earns - **the planner's printed estimate moved the opposite way (5,563 -> 6,186)**, so the
    printed estimate is not what is allocated. **`#7250`**: 2x3080 + 3080 Ti split, **~176K cold prefill 2054/2050 ->
    1774/1770 tok/s (-13.6/-13.8 %)**, `reused = 0` verified. **`#7289`**: the **GEMM warm-up runs before the cache
    is sized**, costing **225 MiB per card and 242 slots**; **`STRATA_PREFILL_WARM=0`** restores 5,042/3,797 slots
    and takes v0.2.22 from -4.7 % to **-2.7 %** vs v0.2.16 - and every arm carried **`STRATA_L3_PF=0` and
    `STRATA_ADAPT_MID=0`**, the second a switch name this lab has never declared.
  - **A sm_120 mid-session fatal on 0.1.69, clean on 0.1.67. `#7299`**: RTX 5060 Ti 16 GiB, compute 12.0, Linux,
    four agents, prompts 100-119k - **two fatal GPU errors in 6.5 h** (`the launch timed out`, `verify: layer 15
    never rang`), each losing every in-flight turn, against **zero** on 0.1.67 over 11 starts. Its banner lists
    **12 switches**, `ADAPT_FETCH` on because the card is <= 16 GiB and "does not give bit-for-bit the same text".
    Arch ours, VRAM not: a **VOID trigger for a bump row**, not a 0.1.66 regression.
  - **Inkling vision is CPU-side on Windows/CUDA and an image chat re-reads everything.** **`#7288`**: no ViT
    kernels for Inkling on CUDA, so the encoder runs on the host with **float weights and a 1.27 GB staging copy**
    (**1280x720 = ~20 s** to first token); the reporter's fp16-on-card patch measures **20 s -> 3-5 s**, and the
    release's CPU table is 0.25 MP 15 s / 1 MP 74 s / 2.1 MP 334 s / 3 MP 743 s. **`#7303`**: from
    `engine/src/inkling2/ink_serve.h` v0.2.22-1, the encode loop at **~645** runs over every image every turn (no
    embedding cache) and the prefix-reuse check at **~671** is wrapped in `if (pg.images.empty())` - one image in
    the chat and every later turn re-reads the whole prompt. So **`reused` near zero on a vision row is expected by
    construction**, not an engine property.
  - **A learned expert profile is filed per pack tag. `#7301`**: switching quant tier writes a second
    `expert-profile-learned-<tag>.bin` and starts from the shipped baseline, because `learned_profile_args()`
    substitutes only when that exact path exists; `read_expert_profile()` rejects only on magic, version and
    `(layers, experts)`, so an `STRP` v1 profile **is** portable across tiers of the same geometry - and the four
    files on that box have identical headers (48 x 512, 24,576 slots). Our own file is **196,632 B, 48 x 512, sha
    `3acf05d1...`**. Also: `--adapt-decay 0.97` gives **91-96 %** hit rates across mixed work (0.7 arm not run).
  - **llama.cpp: two long-wanted merges and their boundaries.** **`#28898`** (FP8/NVFP4 quant scales, scale tensors
    in GGML, CUDA epilogue mul) merged **2026-11-27T13:51:57Z** and **no tag carries it** (`b12815` behind 3).
    **`#33133`** (MoE cache: experts selected on another backend) merged 09:32Z, **first tag `b12814`**, fixes
    **`#33101`'s** `GGML_ASSERT(sel->op == GGML_OP_RESHAPE)` which fires on **`inkling2_loop` with a layer split** -
    output after the fix is identical to all-experts-on-GPU. **`#33060`** (CUDA Inkling fusion) merged 11-26T15:15Z,
    first tag **`b12800`**: launches **5,745 -> 2,584**, **tg128 +28-31 %**, and its own accuracy numbers - conv,
    clip and situ **mean KLD 0**, depth-mix + loop-controller **0.00205** against master's own ubatch difference of
    **0.00225** - so **no text identity crosses it**. Also **`#32187`** adds **Inkling 2** to mainline,
    **`#30139`** reads recurrent states in place, **`#33136`** fixes an NVFP4 MMQ `y_scale` over-read, **`#33063`**
    is FA with indexed bias, **`#32898`/`#33116`** are the Vulkan Inkling fixes. New report **`#33150`**: Inkling 2
    Mini degenerates into repeats with `-np 2` on HIP; **`#33134`**: named `tool_choice` not enforced for Qwen XML
    tool calls.
  - **Ollama `v0.40.19-rc0`** (2026-11-26T17:52Z) is **inkling2 faster histories/drafts/snapshots + MLX Engram
    compaction + a llama-server bump**, no CUDA Inkling - **no Ollama build serves our model on this card**; stable
    stays **0.40.18**. Its **`#19934`** is the silent-failure class in the open: a mid-stream decode failure returns
    **HTTP 200 with an empty body**. **ComfyUI** has no release (v0.46.0, 2 commits) and **`#18019`** prices a
    DynamicVRAM loader bug: `_lazy_load_from_state_dict` allocates **FP32 `torch.zeros` for missing keys under
    `strict=False`**, **~883 MB per layer, 22-28 GB of Windows commit**, hard-crashing a 32 GB box at the first
    KSampler step. **`#18012`** takes a Windows RAM check from **259.2 us to 3.55 us**.
  - **Packs: a revision move can be 96 bytes.** Gyro `cd23c64710` -> **`3cb6d6c004`** (2026-11-27T11:12:51Z, 24 -> 26
    files) with eight of nine weights byte-identical and **`M-TQ2_0-noPLE` 96 B smaller (37,565,512,928 vs
    37,565,513,024)**; the **DFlash2 drafter pack** `51ca9cab41` -> **`f2eb9995ab`** with **+9,280 B on four files**
    and **+49,280 on BF16**; **`strata-engine/Inkling-2-Mini-Strata`** `04996a1e2c` -> **`5623ceb47d`** adds
    **`SQv2-20` 19,374,768,128 B** and **`Vision-v2` 636,551,168 B**; new **`AtomicChat/Inkling-2-Mini-Uncensored-GGUF`**
    (37 files, **1.06 M downloads**, apache-2.0, **IQ2_M 8,665,091,680 B**) and a 26.75 MB **pi LoRA**. The
    GSQ-RCO-vs-UD question has no answer because **ISTA publishes no KLD** while Unsloth lists **0.0595** at 9.14 GB.
  - **[ARX] DID NOT ADVANCE** - the same Thursday 26 November batch, **177** cs.CL and **419** cs.LG ids and the same
    74 / 143 new counters, read a second time; nothing new is cited. **[YT] one in-window upload and it is a 12 GB
    3060 five-engine test** (`L2ejF8OCFUo`, Alex, 2026-11-26, 1,320 s, 6,452 views, both caption tracks):
    **mainline llama.cpp ~4 / Unsloth fork ~10 / Strata ~13 / Maya ~26 / Ninfer ~30 tok/s** on the same model at 32K
    with defaults; **reasoning effort `none` means three different things** - llama.cpp and Ninfer still think
    250-300 tokens, Maya emits zero, and **Strata hides the thinking so the visible stream reads ~350 tok/s** (a
    measurement trap, his words, and the engine's own audit from 10-21); quality a dead heat (**GSM8K 99/97/96**,
    HumanEval ~80 everywhere, **no answer changed** against the near-lossless 8-bit file over 60 prompts); and the
    loop fix - **greedy 9/15 -> temperature 1.0 12/15 with zero loops -> 16K cap 14/15**, matching a model four
    times bigger, with his own caveats (n=1, temp 1 randomness, Flash-Next's arm greedy, and **its one miss was a
    loop too**). **[RD] readable by a third route**: JSON is 403 and `new/.rss` is now **404** (it points at
    `rss.reddit.com`) while `read` resolves the listing through the **Arctic Shift archive** with full comments;
    three threads on our model - the **Vulkan Inkling prefill fix** (`f89a243d5`, Strix Halo 16k 346 -> 633 and 64k
    117 -> 491 against ROCm), the **GSQ-RCO vs UD** KLD question, and **Inkling-2-Mini-Unbound v3 / Prime LoRA**
    (hard debugging **73.3 -> 100 %**, thinking **344 -> 184 tokens**, **49.5 -> 5.7 %** cut off, publisher's numbers,
    replication recipe given). **[HN] 896 stories**: **RustingStrata** (a fourth Rust engine, unread), a **402-point
    AMD-specific llama.cpp fork** (not ours), the AtomicChat pack, and the DRAM-shortage story.
  - **[METHOD] five faults, three new tells**: the Reddit **RSS endpoint moved** (404 with a body pointing at
    `rss.reddit.com`) so "blocked" and "gone" are different failures; **the `read` tool picked a different mirror
    than yesterday** (Arctic Shift, not safereddit) and says which; **`gh release download --pattern` wrote nothing**
    while `gh api .../assets/<id>` returned all 38,811 B - the 11-26 note's failure seen from the other side;
    **`yt-dlp --flat-playlist` returns `upload_date NA`** for the sixth time; and a `python -c` URL-encoder inside a
    bash loop silently produced **empty HN queries** that read exactly like silence (`curl -G --data-urlencode` is
    the form, and `.nbHits` 896 is the tell).
  - **Shortlist, cheapest first**: (1) the bump declaration's **crash block** - `STRATA_STARTUP_UNBUFFERED=0` for
    GGUF-pack arms at 0.1.67+, the **pack layout** as a field, the two log lines, and `fatal GPU error` /
    `verify: layer N never rang` as **VOID not slow**; (2) the **sampling block** per model - **`temperature: 0` for
    any Inkling identity claim**, and loop work as **greedy vs temperature 1.0** at 4,000 and 16,000 caps; (3) read
    the installed 0.1.66's settings register for **`PREFILL_WARM` / `ADAPT_MID` / `PF_SMALL` / `STARTUP_UNBUFFERED`**;
    (4) **one vision row with a follow-up turn carrying no image** (TTFT, CPU share, `reused`); (5) **one start**
    reading the cache-sizing line with `PREFILL_WARM=0` on a single card; (6) the llama.cpp gate to **`b12814`**
    (`#33133` + `#33060`; `#28898` in no tag); (7) a **DSpine acceptance arm** on our spec ladder. Items 1-3 are
    edits and a read; 4-5 are single starts; 6-7 are gated downloads.
  - **Gated on Kevin**: the **bump** (target unchanged, app 0.2.22 / engines + Control 0.1.69; feed sequence 136,
    generated 2026-11-25T14:24:33Z) now with **five** conditions; a **llama.cpp download at `b12814`**; the
    **SQ-10/SQ-15** packs (now also SQv2-20 and Vision-v2); the **AtomicChat uncensored IQ2_M** (1.06 M downloads,
    apache-2.0) or its v3 LoRA; the `dealignai` pack; the Colibri probe; plus the unchanged display-to-iGPU cable
    change, the Gyro-S route (**`3cb6d6c004`**, one file 96 B off), the ComfyUI image pair, the DeepSeek IQ2_XXS
    download, the `STRATA_OWN_CPU_QUANT` decision and the September 29 candidate tests.

- **2026-11-26, scheduled scan: Strata ships 0.2.22 / engine 0.1.69, and a SINGLE 12 GB card loses 14 % of
  Qwen prefill on it with one switch that gives ~95 % back; llama.cpp publishes v1.1.0 with DSpark and a
  four-way draft split; and the Inkling GGUF path turns out to ignore the RAM cap the last shortlist was
  going to fix.** `NEWS-2026-11-26.md`, written against **`NEWS-2026-11-25.md`**, which closed at
  **2026-11-25T14:30Z**; window **2026-11-25T14:30Z -> 2026-11-26T14:30Z (24.0 h)**, read interval
  **14:30Z -> ~14:36Z**. This **is** the scheduled run (`[Thu 11/26/2026  6:30:0x] daily news scan start`,
  previous run `exit 0` + `verify OK`). Reading only - nothing downloaded as a model or installed, **no
  engine started, no inference, no benchmark**, **`ai_bench` untouched**. WSL started once for `yt-dlp` (one
  caption set, `en` and `en-orig` byte-identical at 174,197 B) and shut down at the end; `gh`/`curl`/`jq` on
  Windows, plus one 38,811-B release **asset** (`strata-feed.json`), never a model. Gates at start:
  **35.74 GiB free physical of 63.46**, **commit free 24.34 GiB of a 71.96 GiB limit** (16.34 GiB above the
  8 GiB floor), GPU **1,429 of 12,227 MiB**, driver **617.24**. Listeners: **`127.0.0.1:11434` pid 57832**
  (Ollama), **`127.0.0.1:8006` pid 25420** (this track's ComfyUI). Nothing ended, no gate lowered.
  - **THE BUMP TARGET MOVED AND THE ENGINE BARELY DID. `v0.2.22` published 2026-11-25T18:52:49Z, 39 assets,
    9,335,474,270 B**, app + Terminal **0.2.22**, **`strata-engine` and the CUDA `strata-inkling` 0.1.69**,
    **Control 0.1.69**, and - the release's own line - **the Hy4 engine and the AMD/Intel/Apple Inkling
    engines stay 0.1.67 "because nothing in them changed"**; unchanged DFlash2 drafter packs stay on 0.2.16
    and the frozen DeepSeek 0.1.59 engines on 0.2.13. **Windows CUDA 13 engine 494,711,524 B = +2,779 B over
    0.1.67's 494,708,745**; archs `sm_75, sm_86, sm_89, sm_120, compute_120`, min driver **580.65** (our
    card); Windows Control zip **67,990,264 B**; Windows CUDA 12 is the `sm_60..sm_89`/`compute_89` list at
    min driver 576.02. **Feed sequence 136, `generated_at` 2026-11-25T14:24:33Z - 4 h 28 min BEFORE the
    page, and six minutes before the 11-25 scan opened**, which is why that scan reported 134 (it read
    v0.2.21's attached asset; **a release asset cannot be newer than its release**). Vendor declaration:
    **"Setup plans are unchanged. We compared 120,960 planned setups against 0.2.21.1."** What does **not**
    apply here: `#7093` (2-4 NVIDIA cards without NVLink mis-place RAM experts - needs a split) and `#7089`
    (`STRATA_SPLIT_LEND_RESERVE`, explicitly a 2-card layer-split switch; default unchanged, 82.6 -> 90.1
    tok/s on a 4090+3090, cold 18K prompt 17 % slower on 2x A6000 in the fill-first arm). `#7082` is macOS 15.
  - **SIX CHANGES IN 0.2.22 THAT REACH THIS BOX, and two of them change how a row reads.** (a) **`#7070`
    Flash-Next and Gyro use the model card's sampling again when MTP is on; only Qwen3.6 stays greedy** -
    our family, and the opposite direction from the 11-11 `#3354` finding that a `presence_penalty` switches
    the drafter off. (b) **`#7092` + Known limits: an Inkling request that names no sampling now gets
    temperature 1.0 instead of greedy picking**, and the vendor says plainly *"We have not shown that it
    ends the loops"* - so **any greedy or text-identity claim on Inkling must send `temperature: 0`**;
    `#7092` itself then **closed 2026-11-25T19:31:46Z as not reproducible on 0.2.22/0.1.69** (RTX 3060 12 GB
    + 128 GB, Arch, loops present with SQ-15 too), with the pre-fix comment that is the real finding:
    *"If none was sent, Inkling decodes greedily ... and greedy decoding is known to loop in long agent
    runs."* (c) **`#7133`**: a `/v1/messages` request asking for exactly **31,999** thinking tokens (Claude
    Code's default) is held to **8,192 at "high"** (defaults 2,048 / 4,096 / 8,192 / 16,384), every other
    number passing through - the soft landing the 11-25 file's `#7148` asked for. (d) **`#7044`: parked
    conversations were capped at 8 GiB; Control now passes 40 % of the free RAM left after the model, at most
    25 % of RAM and 128 GiB**, so a conversation above ~490,000 tokens is no longer re-read every turn - the
    `#6327` compaction-budget class fixed by a RAM-derived rule, which means **`reused` moves for a reason
    that is not the engine**. (e) **`#7090`: a fresh Qwen *Q2_0* setup on an AVX-512 CPU with a card now picks
    MTP and fetches the MTP layer (~5 GB)** instead of stopping with *"DFlash2 is off here: it needs a native
    pack"* - **our pack is `q2_0`**, and note our CPU has **no AVX-512** (section below), so the trigger is
    narrower here. (f) `#7035`/`#7051`/`#7084` (Inkling thinking level order, tool-result names, 512-token cap
    on a second thinking turn), `#7132` (10 s keep-alive on `/v1/responses`; a scripted 20.3 s tool call was
    silent for 18.76 s), `#7043` (pictures above **0.8 MP** scaled down; no 5-minute request cutoff),
    `#7119` (a failed engine install names the reason), `#7060` (`engine_ready_s` replaces the flat 15-minute
    start limit).
  - **THE DAY'S ITEM IS A PREFILL REGRESSION ON A SINGLE 12 GB CARD. `#7188`** (2026-11-25T22:08:55Z,
    **6 comments**): opened as a 4x sm_86 split report, then **reproduced on ONE RTX 3060 12 GB with no layer
    split**: cold 91.7K-token prompt (`cached_tokens: 0`, right after each start, server's own `timings`),
    **0.1.58 1,010.4 -> 0.1.69 866.5 tok/s (-14 %)**, and on the split rig **1,486/1,490 -> 1,262 (-15 %)**.
    **`STRATA_PF_FUSED=0` restores 1,403.5/1,421.7 and `STRATA_PF_FUSED_KQ=0` 1,399-1,422** (auto chunk also
    grows 5,888 -> 6,656), flipping the banner from `6 of 48 layers on the fused kernels and 42 on the int8
    kernels` to *"every chunk runs 48 of 48 layers on the int8 kernels"*. **Nine other switches are inert**:
    `STRATA_L3_PF=0` 1,278, `+STRATA_CACHE_PIN_FRAC=0` 1,278, `STRATA_QFUSE=0` 1,277,
    `STRATA_SPLIT_LEND_RESERVE=0` 1,279, `STRATA_NV_CHUNK=1` 1,279, `STRATA_DOT_X4=1` 1,279,
    `STRATA_SM86_PERF=0` 1,286, `STRATA_PF_SMALL=0` 1,281 - and **`--prefill 7424` makes it WORSE (905)**,
    so the old chunk is not the fix. **The engine ladder dates it**: 0.1.58 chunk **7,424** 1,486 (4.74
    s/chunk) -> **0.1.59** (v0.2.13 package, MMQ present) chunk **6,144** 1,332 (4.61) -> **0.1.69** (no MMQ)
    chunk **5,888** 1,270 (4.55); the maintainer (12:26:34Z) says *"This is not new in 0.1.69 / 0.2.22"*,
    0.1.60 built without llama.cpp's MMQ prompt kernels by default, 0.1.62 removed the MMQ build path, their
    own 0.1.67-vs-0.1.69 A/B on 2x A6000 was equal within noise, and calls it *"[a] reading of the code, not
    a measurement"*. **The control that bounds it**: `semsmumi` on a single RTX 3070 **8 GB** (IQ2_XS) sees
    **prefill unchanged** (1,443.8 vs 1,441.8 at 126,917 tokens) because that card's policy reads prompts in
    **1,024-token chunks** and never enters the fused regime - so it is a function of **(chunk size, expert
    type, card)**, not of sm_86. Our q2_0 pack has **Q4_K in all 40 `ffn_down_exps`** (10-22 header read) and
    our arms declare a fixed **`--prefill 2048`**, i.e. above the small-chunk regime, so a bump walks into it.
  - **A CRASH CLASS ON THE FIRST PREFILL, ON BOTH BACKENDS, WITH AN AUTO-ARMED DEFAULT BEHIND IT. `#7206`**
    (2026-11-26T03:34:47Z, **8 comments**): Qwen3.8 **UD-Q4_K_XL**, RX 7900 XTX gfx1100, Windows 11, ROCm 10.2,
    `--resident-experts --expert-profile --mtp --vision` -> **`0xC0000005` on a 13-20 token first request**,
    2/2 on 0.1.66 and 4/4 on 0.1.69, **0.1.59 clean on the same box/config/control**; two 0.1.69 runs died
    earlier still, inside the load-time window capture. **A CUDA reporter reproduces the same step**
    (`BlackBox-Labs`, 06:54Z): RTX 3090 sm_86, IQ3_S, WER minidump naming **`strata.exe`** (offsets
    `0x6fe94b` at 0.1.67, `0x6fbc8b` at 0.1.69) - and then it **stopped reproducing after the second engine was
    restarted**, including the control with no switches. Every crashing start took the **unbuffered file-tier
    path** and built a **55-58 GiB page-locked RAM copy** (`mapped pinned cache complement ready: resident
    57.69 GiB, pinned 57.69 GiB`, `0 lend slots kept, file tier 1.3 GiB`). **The vendor names the cause
    family**: since **0.1.65 (0.2.19)**, Windows + **one AMD card** + **an expert profile** auto-arms
    **"pin by need"**, and **`STRATA_PIN_BY_NEED=0` fixed two of three** earlier reports (`#7016`, `#6795`,
    `#7123`) while **`STRATA_ARENA_PIN_GIB=8`** stabilised a third. *"Debug symbols are kept from now on"* is
    why nine attached dumps resolved. **`#7207`** (03:41Z, 3 comments) is the user-side twin: a **four-switch
    env array** (`ROUTE_TAIL_SKIP`, `ADAPT_FETCH`, `PF_FUSED`, `PCIE_FRAC_DEFAULT`) on a 3080 12 GB with
    DFlash2 -> **truncation at arbitrary points**, re-tuned into **token spewing**, stable at **~10 tok/s**
    when all are removed - and the vendor's reply gives a platform rule: **`STRATA_SET` is not read on
    Windows** (it is the Docker image's variable; use `strata launch --set NAME=value` or the model's `env`),
    and **the engine log lists the switches it actually turned on**.
  - **`#7154` GOT ITS MAINTAINER ANSWER AND THE EFFECT IS TOPOLOGY-INDEPENDENT. `semsmumi`
    (2026-11-26T07:28:53Z)** on a **homogeneous i7-9700KF, 8C/8T, no P/E split**, RTX 3070 8 GiB, engine
    0.1.67, IQ2_XS, `--expert-cache 846`, A-B-A: **39.02 -> 44.08 (`STRATA_L3_PF=0`) -> 39.69 tok/s**, A1 and
    A2 within 1.7 %, so **+12 % (±1)**, needles **3/3 at 4k/16k/32k**. The maintainer-side reply
    (`HenryInter`, 13:50:11Z) accepts it and supplies the mechanism: *"Static 1/n slicing replaces
    work-stealing with a fixed assignment, so every phase gates on the slowest worker run even on identical
    cores: OS scheduling jitter, turbo transitions, and memory-controller contention ... Hybrid P/E cores
    just turn that tax into a structural ~2x."* **Affected population = "≤13 GiB card + ≥8 workers + low
    expert-instance coverage - any CPU topology"**, and it **corrects the denominator**: the gate compares
    against **`g.n_layers * g.n_expert` (`generate.cpp:10496`), pinned by a unit test at 48 x 512 = 24,576** -
    so a user's "846 of 877 = 96 %" is a few percent, the gate fires as designed, and **our 1,500-of-24,576 =
    6.1 %** is the right figure. `#7154` also gained its second rig; `#6948` (>16 GiB pinning gate),
    `#7145` (CUDA RAM cap), `#7152` (decode -17..-23 % since 0.1.63) are all **still open**, `#7152` with
    **0 comments**.
  - **THE LAST SCAN'S FIX B IS RETIRED ON THE PATH THIS LAB WOULD TAKE. `#7169`** (2026-11-25T16:25:39Z):
    with a **`.gguf`** model path, `strata-inkling` puts **every** expert that misses VRAM into **one host
    arena sized to all of them**; **`--ram-experts-gb` only prints a note and `--ssd-experts` has no effect**
    (`ink_runner.cuh`: the `.strata` path ~448 applies `safe_host_ram_cap()` + an SSD tier, the **GGUF/HF path
    ~1243-1330 has only tiers 0/1/2** and allocates them all at ~1421). So *"a Q4_K_M GGUF that runs in 16 GB
    of RAM with llama.cpp needs about 22 GB with Strata"*, and its own table (RTX 3060 Ti 8 GB, 64K ctx, 35.6K
    prompt) is the closest external row to our staged file: **22 GB pinned arena 25-28 tok/s short / 150
    prefill / 16.6 after the long prompt**, **18 GB + swap 28 / 95 / 15.4**, **16 GB + swap 4.9** (hot experts
    swapped out), and **llama.cpp b12721 19 / 60 / 18.4**. Consequence: the 11-25 shortlist's *"write
    `--ram-experts-gb` only when the plan sends experts to the SSD"* (measured 20.0 -> 30.5 tok/s on an 8 GB
    card) is a **`.strata`-pack** fix; on the GGUF path it is a **no-op that reads as a failed experiment**.
    Same subsystem: **`#7168`** asks the CUDA path to run Unsloth's **1-2 bit experts as stored** rather than
    repacking; **`#7176`** (AVX2 **Q2_0 x Q8_0** dot, bit-identical, **7.4x on Inkling down rows**) and
    **`#7199`** (`AvxVnni` tier, bit-identical) are **bit-identity claims on our pack's type**; **`#7223`**
    reports Strata **not detecting AVX-512 on a Xeon W-2133** - the other side of `#7090`, and **not
    reachable here** because this Arrow Lake part has no AVX-512 (it has AVX-VNNI).
  - **llama.cpp PUBLISHED `v1.1.0` AND IT IS THE NEW BUILD GATE. `v1.1.0`** (2026-11-26T09:16:47Z, tag commit
    **`bdda03620c7355b4779afa8f78cb86129e9bf408`**, **1 asset** `nightly-tag.txt`, so a download is still a
    rolling tag; `compare/v1.1.0...b12777` = **ahead 3, behind 0**, `b12777` newest at 14:17:35Z). It carries
    **Inkling 2 base/Mini and Inkling 2 DSpark** (`#32217`, `#32218`, `#32694`), **DFlash split into
    `draft-dflash`, `draft-dflash2`, `draft-dspark` and `draft-lilicorr`** with `llama_dflash_variant` and
    four DFlash draft heads (`#32016`), **`--target-bpw`/`--target-size`** per-tensor quant selection with a
    resumable state file (`#15550`), **`LLAMA_MOE_RANDOM_ROUTING=1`** benchmark-only random expert selection
    (`#29539` - **the control our cache ladder never had**), the **MoE cache moved out of `llama-graph`**
    (`#32157`) with **graph nodes reserved for it** (`#32636`), **GDN replay instead of rollback** (`#31669`),
    **`.scale` tensors applied automatically** (`#32669`, `#32657`), **sticky-NaN / state-restore / QSA fixes**
    (`#31913`, `#32137`, `#32519`, `#30318`), **YaRN hparams loaded centrally** (`#33032`), **ggml 1.1.1**, and
    `llama_batch` deprecated for `llama_batch_ext`. **Merged after the tag and in NO tag** (41 commits in the
    window): **`#33073` "DFlash2: support Inkling-2-Mini DFlash2"** (`55d482814`, 12:47:55Z; compare
    `v1.1.0...55d482814` = **ahead 11, behind 0**, and `b12777` is **behind 8**), **`#33053`** indexed bias in
    the Inkling 2 graph, **`#33055`** Inkling-2 LoRA tensor names, **`#33044`** the **MMF** matrix-offset int
    overflow (the sibling of 11-25's `#32965` MMVF fix - another illegal-memory-access class), **`#32533`**
    BF16 `src1` in `MUL_MAT`/`MUL_MAT_ID`, **`#32943`** fuse the **top-k MoE weight norm with an additive sum
    bias** (numerics-touching, so no text-identity claim crosses it), **`#32901`** FA data-loading refactor,
    **`#33080`** refuse `SPLIT_MODE_TENSOR` for Hadamard-folded models, **`#31762`/`#31355`** SYCL GDN.
  - **A DR AFTER PACK APPEARED WITHIN THE HOUR, AND IT IS 300 MB.**
    `maternion/Inkling-2-Mini-DFlash2-GGUF` created **2026-11-26T13:35:41Z**, revision **`51ca9cab41`**,
    **apache-2.0**, 7 files: **Q4_K_M 299,929,952 B**, Q5_K_M 357,154,784, Q6_K 417,956,192, Q8_0
    537,685,856, BF16 1,000,115,616 - i.e. **the drafter's VRAM bracket for a 12 GB card published as a table**,
    against **MTP's 3.4-5.2 GB** and **DSpark's 402,278,560 B**. **All seven tracked packs held by sha AND
    `lastModified`, and the Gyro pack's six-day run of revision moves STOPPED** (`cd23c64710`,
    `lastModified` 2026-11-24T15:39:32Z; 11-25's `2,518,137` downloads). Unchanged: `unsloth/Qwen3.8-Flash-Next`
    `f5d175de2c` (4,051,762 dl), `ggml-org/Qwen3.6-35B-A3B` `52f9f9b805`, `ISTA-DASLab DSV4.1` `65d53bc8be`
    (3,682,279), `strata-engine/Inkling-2-Mini-Strata` `04996a1e2c` (2,965), `unsloth/Inkling-2-Mini`
    `8078d14928` (2,445,633), `dealignai` uncensored `58307cab0f` (2,669).
  - **[ARX] THE INDEX ADVANCED to Thursday 26 November: `74 of 74` cs.CL and `143 of 143` cs.LG**, both
    datelines *"Showing new listings for Thursday, 26 November 2026"*; **177 and 419 titles parsed against the
    same id counts**, so the join self-validated for once. Best item is about the drafter our engine already
    uses: **`2611.34776` DFly2** - *"a block-parallel drafter that shares the target's sparsity. Each draft
    layer reads the KV its paired target layer cached (KV sharing), at the positions that layer's indexer
    selected ... **DFly2 thus runs no scoring pass and keeps no cache of its own**"*; a selection made **one
    step early still covers close to nine tenths** of what each later token selects on DS-V4.1-Flash, and on
    **DS-V4.1-Flash, GLM-5.3-Flash and Hy4-flash** it *"accepts more tokens per step than DFlash and DSpark
    trained on the same recipe"*. `DFly2` is **Strata's own drafter name** (`#7213`, `#7182`), but the authors
    are not `Niko1221` and the vendor relationship is **unverified** - a paper about our family, not a vendor
    document. **Three looped-MoE papers in one batch**, which is our model's shape (5.4B looped over 48
    visits): `2611.34276` **Scaling Looped MoE under Matched Budgets**, `2611.34821` **LoopTitan**, `2611.33952`
    **DuoMI** (expert reuse in looped transformers), plus `2611.34923` **Mixture-of-Loops**. And
    **`2611.34402` Any-Rate** serves **2-8 bits from one checkpoint in half-bit steps over 2-4 bits** (Hamming
    codewords in 8-weight blocks), motivated by *"severe degradation at 2 bits"* - our pack is **2.06 bpw**.
    Also `2611.33542` RankCast, `2611.33004` LEGOSpec, `2611.34092`; **`2606.04511` SparDA** (June id) and
    **`2611.11533` Ostinato** / **`2611.33080` Shifter** are **replacements** already covered on 11-10 and 11-25.
  - **[YT] ONE IN-WINDOW VIDEO, AND ITS OWN MEASUREMENT IS THE USEFUL HALF.** `-GsEhl4c5EQ`, **Cian Mag,
    uploaded 2026-11-25**, **1,119 s**, **6,970 views**, captions **174,197 B on both `en` and `en-orig`**
    (byte-identical - the inverse of 11-25's different sizes and of the seven scans that 429'd). Second-hand,
    one presenter, a rented T4 and a VPS, no repeats. [00:00:14-00:00:25] the subject is a llama.cpp patch,
    **"tandem cpp"**, by an independent developer: **78 GB Qwen3.8 at >50 tok/s off an SSD** on 16 GB + 32 GB.
    [00:04:37-00:05:37] its mechanism is stated correctly and is **Strata's 0.2.11 rule in another engine**:
    whole-layer offload wastes VRAM on *"dozens of sleepy specialists"*, so it keeps the pool in RAM/SSD, makes
    spare VRAM a **hot cache across every layer**, and on a miss **splits CPU compute against PCIe streaming,
    balanced by the measured CPU-to-PCIe ratio**. [00:05:42-00:05:56] its claim about us - *"Strata gets a big
    chunk of its speed by quietly skipping low priority experts by default"* - **conflicts with 0.2.17's own
    default** (11-20 file), and the readback is the engine's `route tail skip: N missed experts skipped` line.
    **[00:07:21-00:09:08] THE KEEPER, measured on official llama.cpp with no patch**: a 15 GB T4 / 31 GB RAM /
    4-core Xeon / 170 MB/s disk, Qwen3.6-35B at 8k ctx - **load 90 s -> 8 s**, **decode 24 -> 42 tok/s (1.7x)**
    with an **8 GB** cache, peak VRAM flat at ~14 GB, and **prefill "literally identical" at ~300 tok/s / 14 s
    TTFT** - i.e. **the cache is a decode and a load-time lever, not a prefill lever**, and **load time is a
    column this lab has never recorded**. [00:10:31-00:11:19] the "two worlds" line that puts our box on a
    boundary: when the model is bigger than VRAM but **fits in RAM**, *"tandem CPP isn't even the fastest
    engine"* - 5070 Ti 16 GB + 64 GB, 78 GB model: **Strata ~88 against tandem ~74**, and long prompts read
    **~2x** faster; [00:11:19-00:11:57] pull half the RAM and the board flips (Strata **~90 -> low 30s**, ~20
    after a long prompt; tandem **>50** and **>60**). [00:08-00:15] its quality ladder: Qwen3.8 3-bit ~95 %
    top-word agreement, **2-bit error rate ~5x higher**, DSV4.1 139 GB 2-bit still ~90 %. [00:16:09] on an
    **RX 9070 XT**, *"pinned memory alone gave a free 30 % speed jump"*. Its own limit: *"still an independent
    patch on an older commit ... not merged ... Linux-first"*.
  - **[RD] THE API IS STILL 403 AND THE SUBREDDIT IS NOT: the `read` tool resolves reddit through
    `safereddit.com` (Redlib) and returned full bodies and comments.** `new.json` and `new/.rss` both **403,
    1,522 B** - **29th failure in 32 days**, last direct success 2026-10-25 - but twenty-nine scans have
    reported [RD] as blind when only the API is. Two threads, both on our card:
    **(a) `1y5j3wc`**, *"5 local models on an RTX 5070 12 GB + 64 GB RAM"*, 2026-11-25 - **our card, our RAM,
    Windows 11**, all at **32K, one request at a time**, 54 tasks (12 agent-with-tools, 18 Python graded by
    hidden tests, 24 hard exact-answer); caveats stated: **one run per task, mixed engines, different thinking
    budgets, Inkling the lossless file**. **Qwen3.8-Flash-Next 50/54 at 79 tok/s and leaves ~3 GB of the 64 GB
    RAM free**; **Bonsai 2.5 27B 48/54 at 133 tok/s with 1-token MTP at 89 % acceptance and 9.4 GB at 32K**;
    **Qwen3.8-27B IQ3_XXS coding 16/18, fitting at 32K with q8 KV at 11.7 of 12.2 GB, while the 16 GB
    UD-Q4_K_XL split into RAM runs 6.8 tok/s** (our 4.28 tok/s probe's verdict, again); **Inkling 2 Mini: at
    default high thinking 6 of 42 coding/hard replies looped with no answer, at medium 3, score 41 -> 44**, and
    *"20 s to read 12,000 words"*; the OP's own caveat - *"the loops started anywhere from 1,500 to 7,400 tokens
    in"*, so **a token cap is the wrong lever and a lower thinking level is the untested fix**.
    **(b) `1y5cf8s`**, *"Inkling 2 Mini on a 12 GB RTX 3060, 0.5k -> 32k: RustingStrata against llama.cpp, three
    quants"* - prefill/decode, both engines as servers, same streamed request: **UD-IQ2_XXS RustingStrata
    488/59.0, 387/51.1, 287/42.1, 218/34.5** against **llama.cpp 408/43.0, 378/39.8, 240/36.2, 194/31.2**;
    IQ3_XXS and IQ4_NL complete the table; **and a top-token-agreement instrument**: llama.cpp wrote 48 greedy
    tokens, the other engine re-run on the same prompt -> **47/48, 48/48, 47/48, 46/48, 47/48, 48/48**, with the
    five differences **near ties in llama.cpp too (0.05-0.31 in log probability)**. Its comments add two
    symptoms: a 3090 owner losing **~11 % of decode with a browser open** (64.0 vs 71.7 tok/s, same cached
    prompt), `--kv q8` costing **20 %** (51.5 vs 63.4), and a pack trap - the engine *"takes the first mmproj
    it finds next to the model"*, so a foreign `mmproj` in the folder fails with `projector type 'pixtral' is
    not implemented`.
  - **[HN] `nbHits` 1,033**; `VRAM` 14, `MoE` 167 (substring noise), `Strata` 5, `Inkling` 5, `local model` 3,
    `llama.cpp` 1, `GGUF` 1, `quantization` 1, `KV cache` 1, `speculative decoding` 0. The on-axis item is
    **"Jev is probably Qwen3.5-35B-A3B"** (2026-11-25T22:57:04Z, **323 points, 90 comments**,
    `modaic.dev/blog/latency-doesnt-lie`) - our decision track's reference, **76.0 macro / 77.3 micro** on
    Bespoke's 3,880 records against our best local 75.65/77.11: if the base is a 35B-A3B, the published
    ceiling is **a class this box runs**, and **one config/header read settles it**. Unread. Also **"Bare Metal
    Qwen"** (190 points, `alesha-pro/llm.asm`), unread.
  - **And the [GH] side of the same question**: **~80 issues created** on Strata (`#7164` 15:08Z -> `#7243`
    14:22Z) and **0 PRs merged**. On our axes beyond the sections above: **`#7195`** ("0.1.69 decodes ~15 tok/s
    slower than 0.1.57 **AND** prefill ~4.5x slower on a 5060 Ti + RTX 3070 split" - a third 12-16 GB prefill
    report in one day, the one pairing decode and prefill in one row), **`#7180`** (borrow batch-slot VRAM from
    the expert cache on demand, ~2x 8-agent throughput), **`#7243`** (a run config's `max_tokens` is the answer
    cap, published in `/v1/models` - refs `#6402`), **`#7219`/`#7242`** (Linux HIP R9700 60 s stalls in
    *"reading the prompt (batched)"* at layer 28), **`#7227`** (1.34 GB of download per release for ~260 MB of
    changed files), **`#7165`** (a Docker healthcheck hitting `/v1/models` every 30 s keeps `idle_unload_s`
    from ever firing - **the liveness probe that prevents unload**), **`#7232`** (a `run-<model>.bat` with no
    stop script - our orphan class), **`#7229`** (bundled Python in `strata-control` 0.1.69 **has no pip and
    `ensurepip`'s wheel is missing**), **`#7197`** (`strata components` ambiguity with two engine families),
    **`#7237`** (eGPU no longer recognised in 0.2.22).
  - **[METHOD] SEVEN FAULTS, AND THE FIRST ONE CHANGES A STANDING RULE.** (a) **The Reddit mirror is a working
    read path**: `read` on a reddit URL returns `Method: reddit`, *"Fetched via Redlib mirror
    safereddit.com"*, with body and comment tree - so [RD] is no longer blind, only its API is. (b) **The arXiv
    title regex failed a SIXTH time** (`list-title mathjax` + `descriptor` returned **0** titles on pages with
    177 and 419 ids) and **printed nothing rather than an error**; the form that works is
    `abs/([0-9]{4}\.[0-9]{4,5})` with no `href`/quote, then `Title:</span>\s*(.*?)</div>`, then **zip ids with
    titles and assert equal counts**. (c) **`gh api .../releases/assets/<id>` 404'd twice** on a 38,811-byte
    feed asset while **`gh release download --pattern` worked first try** - the subcommand is the reliable one.
    (d) **A release asset cannot be newer than its release**, and the feed now **precedes** the page by
    4 h 28 min: the 11-25 scan read `sequence 134` from v0.2.21's asset while the live feed was already **136**;
    a feed claim must name **which URL** it came from. (e) `gh search issues --updated` returned Strata's own
    `#6799` and an unrelated repo for two memory-shaped queries - **adjacent coverage here is by repo, not by
    term**. (f) YouTube served **both** caption tracks byte-identical this time, so "`en` always 429s" does not
    generalise; compare sizes before assuming. (g) The PowerShell `$`-stripping fault **did not recur for a
    second day** - a `.ps1` in the repo root, run with `-File`, deleted.
  - **Shortlist, cheapest first**: (1) make **`STRATA_PF_FUSED_KQ=0`** a declared bump arm with a
    **`prompt kernels:` + `prompt chunk auto:`** readback (12 GB single-card -14 %, restored to 95-100 %, nine
    other switches inert, and `--prefill 7424` worse at 905); (2) write the **crash-triage switches** into the
    declaration (`STRATA_PIN_BY_NEED=0`, `STRATA_ARENA_PIN_GIB=8`) and fix the **`STRATA_SET`-is-inert-on-Windows**
    misconception, with the engine's own switch list as the readback and **token spewing = VOID**; (3) rewrite
    the bump declaration to **0.2.22 / 0.1.69 / Control 0.1.69** adding **sampling** (Inkling defaults to
    temperature 1.0, so greedy claims need `temperature: 0`; Flash-Next/Gyro back on card sampling with MTP),
    **auto conversation cache** (40 % of free RAM), the **prompt-kernel banner**, and **`engine_ready_s`**;
    (4) **retire the 11-25 fix B for the GGUF path** and declare the **Inkling arena + pinned fraction +
    SSD-only count** instead (`#7169`: 22 GB arena, 4.9 tok/s when the hot set is swapped); (5) **read the Jev
    checkpoint's geometry** - one config/header read settles whether the decision reference is a class this box
    runs; (6) **the cache ladder's missing control** `LLAMA_MOE_RANDOM_ROUTING=1` in **`v1.1.0`**, plus **load
    time** as a column; (7) **the DSpark arm on `v1.1.0`** with greedy and probabilistic as separate arms, and
    the **300 MB DFlash2 Q4_K_M** (`maternion@51ca9cab41`) for VRAM - noting `#33073` is **in no tag**
    (`b12777` behind 8). Items 1-5 are edits and one read; 6-7 are gated downloads and starts.
  - **Gated on Kevin**: the **bump** (ninth target in ten scans, now app 0.2.22 / Terminal 0.2.22 / engines
    0.1.69 / Control 0.1.69; Windows engine **494,711,524 B**, Control **67,990,264 B**); a **llama.cpp
    download at `v1.1.0`** (supersedes `>= b12723`; DSpark and the draft split are in it, DFlash2-for-Inkling
    is not); the **SQ-10/SQ-15 packs**; the **dealignai** pack (2,669 downloads, licence `other`); the
    **Colibri v2.2.0 probe** (still no release, now further behind `dev`); plus the unchanged display-to-iGPU
    cable change, the **Gyro-S route (`cd23c64710`, 412.37 GB)**, the ComfyUI image pair (now also for
    `#17837`), the DeepSeek IQ2_XXS download, the `STRATA_OWN_CPU_QUANT` build decision and the September 29
    candidate tests.

- **2026-11-25, scheduled scan: the 0.1.66 decode regression on ≤13 GiB cards is ONE auto-armed default,
  bisected twice in one window and still present in 0.1.67; llama.cpp merges DSpark into mainline; and the
  Inkling "68 vs 12.5" row turns out to be a short-prompt cell.** `NEWS-2026-11-25.md`, written against
  **`NEWS-2026-11-24.md`**, which closed at **2026-11-24T14:30Z**; window
  **2026-11-24T14:30Z -> 2026-11-25T14:30Z (24.0 h)**, read interval **14:30Z -> ~15:2xZ**. This **is** the
  scheduled run (`[Wed 11/25/2026  6:30:0x] daily news scan start`, previous run `exit 0` + `verify OK`).
  Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no
  benchmark**, **`ai_bench` untouched**. WSL started once for `yt-dlp` (one caption set, both language tracks)
  and shut down at the end; `gh`/`curl`/`jq` on Windows, plus one 37,347-B release **asset**
  (`strata-feed.json`), never a model. Gates at start: **32.44 GiB free physical of 63.46**, **commit free
  25.14 GiB of a 71.96 GiB limit** (17.14 GiB above the 8 GiB floor), GPU **1,257 of 12,227 MiB**, driver
  **617.24**. Listeners: **`127.0.0.1:11434` pid 57832** (Ollama), **`127.0.0.1:8006` pid 25420** (this
  track's ComfyUI). Nothing ended, no gate lowered.
  - **TWO FACTS ABOUT THIS BOX, READ TODAY RATHER THAN REMEMBERED, AND ONE OF THEM MAKES TODAY'S ITEM
    APPLICABLE: the CPU is an `Intel(R) Core(TM) Ultra 9 285`, 24 cores / 24 logical - i.e. a HYBRID P+E
    TOPOLOGY (8 P + 16 E)** - and the 5070's link is **PCIe gen 5, width x16** (`gen.current` reads 1 at
    idle, which is power saving, not a downgrade). The hybrid topology is the precondition of section 2, and
    it also explains the 2026-10-19 thread ladder from the other direction (**8 threads 30.4 / 16 32.3 / 24
    29.5 tok/s** is the shape of a pool gated by E-core workers).
  - **THE BUMP TARGET MOVED WITHOUT A VERSION MOVING, AND THE RELEASE OBJECT GREW IN PLACE. `v0.2.21` is
    still the newest tag and its `published_at` is unedited (2026-11-24T10:10:03Z), but the object now
    carries 68 assets / 13,667,961,950 B against the 64 / 13,380,684,413 B the 11-24 file recorded
    (+287,277,537 B).** Four new files, all `strata-control-0.1.68-*` created **2026-11-24T17:51:40Z**
    (windows zip **67,953,239 B**, linux x86_64 94,745,649, linux aarch64 78,663,272, macos arm64
    45,914,946), plus a refreshed `strata-feed.json` and `SHA256SUMS.txt`. The feed is the authority and
    agrees: **sequence 134**, `generated_at` **2026-11-24T17:51:16Z**, `app 0.2.21`, **`control 0.1.68`**;
    commit **`2af30ccaa`** (14:44:38Z) says *"Control 0.1.68 / Terminal 0.2.21.1: ... app stays 0.2.21,
    engine packages stay 0.1.67"*. **So the target is app 0.2.21 / Terminal 0.2.21.1 / engines 0.1.67 /
    Control 0.1.68.** The body's new `0.2.21.1` section is **three AMD changes and one Linux-only**:
    `#7022` plans Inkling 128K against the **first 32K tokens** instead of the whole context, so at 128K on
    a 16 GB card experts on the card go **3.9 -> 9.1 GiB** and answers after a 100K document read **22
    instead of 13 tok/s**; fp8/fp16 conversation memory is planned as chosen (fp16 was forced above
    13 GiB); the RAM cap gets **max(0.75 GiB, 5 % of experts)** of slack "so the engine does not stream a
    few dozen experts from the SSD" (speed within 1 %, first answer 8-15 % sooner); `#7012` fixes a Linux
    Terminal-only `FileNotFoundError`. **The vendor's own scope line is what decides it for us: "Other
    cards are unchanged. NVIDIA, Apple, Intel and CPU setups write exactly the same plans as 0.2.21 (we
    compared 12,960 planned setups and the plans on an RTX 5070)" - and "Not tested on Windows."** One new
    defect it introduces, stated by the vendor: after updating, chat says **"Agent work is paused for the
    Strata update"** (`#7099`) until Strata is quit **fully, tray icon included**.
  - **THE DAY'S ITEM LANDS ON OUR CARD'S GATE, NOT JUST ITS CLASS: `#7154` and the `#6799` comment are the
    SAME root cause, found independently in one window, and the gate is `VRAM <= 13 GiB`.**
    **`l3_pf_auto_default`** (`engine/include/strata/core/low_vram_rules.hpp:134-140`, introduced in
    **`d28c053e6`**, v0.2.20 / engine 0.1.66) auto-arms **static expert row slices + L3 prefetch** when
    **VRAM ≤ 13 GiB** AND **resident slots × 2 < total experts** (coverage < 50 %) AND **pool workers ≥ 8**.
    With static slices armed, `ExpertPool::drain()` takes the **`per_worker_`** path (`pool.cpp:1314`): each
    of n workers gets a static 1/n row slice and serially computes **every** expert in it, so every phase
    finishes at the pace of the **slowest** worker - and on a hybrid P/E CPU half the workers land on
    E-cores, **~2x per-miss latency**. `#7154`'s rig (i9-13900H 6P+8E, RTX 4080M 12 GB over OCuLink
    ~6.1 GB/s, IQ3_S, 2,062 slots = 8 % coverage, `--pool-workers 9`): 0.1.52 control **50.5-51.7**,
    0.1.66 static-on **18.4**, **+`STRATA_L3_PF=0` 33.9 (+84 %)**, **+`POOL_DEP=0` 39.7**; and the **CPU
    pool probe** is the cleanest number - **0.1.52 123-133 us (16.7 GB/s)**, 0.1.62 146-155 us, **0.1.66
    static-on 204-587 us (3.5-10 GB/s)**, static-off 108-183 us. **`STRATA_POOL_STATIC=0` does NOT work**:
    `want_static = want_pf || (st_env && atoi(st_env))`, so the auto-arm overrides it - **only
    `STRATA_L3_PF=0` clears `want_pf`**. `rugabunda` in **`#6799`** (2026-11-25T12:39:53Z, crediting
    `@gtrak`'s bisect to the same commit) gives the 12 GiB sm_86 paired A/B: 0.1.64 **86.4/85.2/79.0/86.4**,
    0.1.68 stock **74.7/66.7/63.3/68.9**, **0.1.68 + `L3_PF=0` 90.0/80.8/76.0/80.0**, `+CACHE_PIN_FRAC=0`
    87.7/78.9/81.5/86.2; and fresh-boot `standard-v1` `L3_PF=0` **76.3/76.5/82.0 sanity 12/12** against
    stock **49.3/44.2/46.3**. **Verified unchanged in 0.1.67.** The other two halves are **`#6948`**
    (2026-11-24T01:35Z, open, 0 comments: **`low_vram_pin_slots()` keys on cache fraction, not card size** -
    any cache under 25 % resident pins 25 % of its slots, so a 24 GiB card on a 72 GB MoE pins **~1,105
    slots** while the `#4870` rule raises swaps to 2/192/0.92 and **the two fight**; pinning off reads
    **+3.8..+5.3 %** on a 4090, and the PR turns it off **above 16 GiB only**, which is why a 12 GB card
    keeps the low-VRAM path) and `plsfullmarkprofessor`'s **4070 Ti 12 GB** row in `#6799`
    (2026-11-24T23:59Z): 0.1.65 **58.3 / 51.8** against 0.1.67 **40.4 / 33.4**, recovered to **51.7 / 49.4**
    by `CACHE_PIN_FRAC=0 HC_Q8=0 --adapt-every 4 --adapt-swaps 96 --adapt-decay 0.70 --expert-cache 1240`
    **but with only 57 MiB free**; its decomposition is **per-expert footprint 68.12 -> 68.75-69.08 GiB** and
    auto reserve **700 -> 960 MiB**, so the same VRAM holds **1,023 experts against 1,240**; and **`--vision
    off` alone recovers 33 -> 45 tok/s**. **The gate is satisfied here three ways over** (12 GB, our 1,500-slot
    cache is **6 % coverage**, `--pool-workers` defaults 9) and the CPU is hybrid, so this is a **bump
    control, not a regression on our rows** - 0.1.47 predates `d28c053e6`.
  - **A SECOND, INDEPENDENT DECODE REGRESSION: `#7152` (2026-11-25T14:05:15Z, 0 comments) measures -17..-23 %
    at the 0.1.62 -> 0.1.63 BOUNDARY, STILL PRESENT IN 0.1.67.** `strata bench run`, standard protocol,
    **42 runs**, 3 per version per condition, **alternating order** so drift cannot stick to one version,
    every run `complete` and sanity **12/12**; RTX 4070 Ti SUPER 16 GB main + RTX 2070 8 GB helper,
    layer-split 10, Docker, **9 qemu VMs running at load 2.7-8.6 throughout** (stated). Decode short/4k/16k:
    0.2.16 (0.1.62) **50.9/52.6/52.6** -> 0.2.17 (0.1.63) **44.8/43.7/44.1** -> 0.2.20 (0.1.66)
    **43.4/41.6/42.7**; pooled over 6 runs, **0.2.16 51.5 (49.4-54.8)** against **0.2.17 42.8 (41.8-45.0)**,
    **ranges disjoint**, and the drop happens **once**. Re-tuning does not change it (`RETUNE=1 TUNE=quick`
    ran 339/857/765 s and said "already fastest"). Same-session control today: **0.2.16 55.4/51.7/53.7**
    against **0.2.21 42.7/40.4/42.1** (**-23 %**), **prefill identical** (815.1/1642.4 vs 800.5/1643.1).
    Its own noise statement: the same version differs **5-8 % between sessions**. **Three decode-only
    regressions are now on record in a week** (this one, `#6799`'s -38..-45 % since 0.2.20 on a 3080 Ti, and
    the ≤13 GiB rule) - which is why **a decode claim without a prefill column beside it is not readable**,
    and why the **0.1.47 control arm** the 11-21 file asked for is now mandatory in the bump.
  - **THE INKLING SSD-TIER MISPLACEMENT HAS A MEASURED FIX AND IT IS `+63 %` ON AN 8 GB CARD - and it is the
    mechanism behind our own `#6998`. `#7145`** (2026-11-25T12:25Z, 3 comments, open; follow-up to closed
    `#6752`): setup writes `--vram-experts-gb 3.65 --ram-experts-gb 4.37` (8.02 of SQ-10's 8.60 GB), the
    engine measures the card and holds only **3.19 GiB** (`vram_budget` in `ink_runner.cuh`), and because
    the **RAM share stays capped at 4.37**, **175 experts go to the SSD**:
    `GPU+SSD streaming active: 1139 VRAM (3.19 GiB), 1758 RAM, 175 SSD-only (478-slot pinned DMA ring =
    2045 MiB, direct=1)`. Like-for-like A/B on the same v0.2.21 tag (alternated starts, GPU ≤ 55 C):
    **20.0 tok/s with 175 SSD-only, 32.6 with no SSD** (story 21.3 -> 36.3, code 19.5 -> 30.3), and at
    `--ram-experts-gb 6.0` both builds place identically at 32.3-32.5. **Fix B needs no engine at all** -
    write `--ram-experts-gb` only when the plan itself sends experts to the SSD (one-line `setup.py` diff in
    `inkling_expert_flags()`) - and reads **30.5 tok/s with the released engine**. Reproduced and refined
    the same day: `mercant1982` (13:47Z) found the CUDA path still writes the 4.37 cap on `2af30cc`, and
    `kaban-baku` (14:15Z) **ran the patch's value on the GPU** - `--ram-experts-gb 5.12` -> no SSD-only
    line, **32.1 against 20.2**. Two consequences: **whether it arms depends on how much VRAM was free when
    setup made the plan** (the reporter's very first launch wrote 3.05/4.97 and was fine; **8 of 8 starts**
    at 3.65/4.37 showed 175 SSD-only, two of them on an unpatched local build) - which is why `#6998` sees
    it on 12 GB and others do not; and **an existing install keeps its old run config** until
    `strata install --family inkling-2-mini --model SQ-10 --no-start --yes` runs again. `2ddda80a6` on main
    is the same mechanism **kept to HIP** "because that is where it was measured".
  - **llama.cpp MERGES DSpark INTO MAINLINE AND `b12720` IS THE FIRST TAG CARRYING IT. `#32218`** (created
    2026-11-13, **31 comments**) merged **2026-11-24T20:11:48Z**, commit **`33aeb17f8`**; `compare` says
    `b12719` is **behind 1** and **`b12720` (2026-11-25T06:44:26Z) is ahead 0 / behind 0 - the merge
    commit itself**. So the 11-23/11-24 statement "mainline llama.cpp has no DSpark support", the pack
    README's own line and the `unslothai/llama.cpp` fork requirement are **retired for the drafter**. The
    thread contains a real stall worth recording: `--spec-draft-sampling probabilistic` with
    `--spec-type draft-dspark` **hangs on the first request** (no tokens after 60 s, core maxed, GPU idle)
    because `draft_recurrent` builds **`q` as the full ~200K vocabulary** and the residual loop calls
    `prob_of(q, ...)`, a linear scan, per candidate - and the Inkling GGUF defaults to `top_k 0`, so one
    rejected draft costs **~4e10 comparisons**; fixed by detecting the **id-indexed dense prefix** and
    hashing the sparse tail (**O(V) per rejection**). Also declared: `src/llama-context.cpp:2362-2371`
    **rejects non-block token ubatches** for INKLING2. **`#32948` "inkling2 graph with fewer ops in mix()
    and control()"** (first in **`b12723`**) is **text-neutral by test** - `--kl-divergence` gives **mean
    KLD 0, same top-p 100 %** on CUDA/Metal/CPU and identical greedy text - and worth concat **548 -> 413**,
    rms_norm **514 -> 400**, repeat **120 -> 0**, **tg128 40.44 -> 41.37 (+2.3 %)**, pp512 **832 -> 857**.
    **`#32965`** fixes an **int32 overflow in `mul_mat_vec_f`'s matrix offsets** - an offset past **2^31
    values wraps** and the kernel reads out of bounds, i.e. **an illegal memory access**, on F8_E4M3 experts
    (experts 147-255 of a DeepSeek-V3-sized tensor) and F16/BF16 output layers at **1 token**; that is the
    class of our own `prefill (layer-major): an illegal memory access` reports. **`#33032`** loads the four
    **YaRN** GGUF keys centrally (`fixes #30830`) because only k2-horizon/laguna/mistral3/grok read them
    per architecture - **any other arch ignored them and ran on defaults**, so a YaRN row elsewhere was not
    what it claimed. Windows: **`#32080`** CTRL_BREAK_EVENT clean shutdown, **`#33014`** `INFINITE` macro
    collision. Memory-shaped: **`#31898`** scratch reservation in `graph_optimize`, **`#30685`** input async
    copies, **`#33016`** unskips the CPU FA indexed-bias tests. **`312504361` bumps the ggml submodule to
    version 1.1.0.** Window totals: **44 commits, 43 merged PRs**, tags `b12677` -> **`b12723`**,
    **`v1.0.0` (`b1b770d90`) still the only versioned release**. **Build gate `>= b12723`.**
  - **THE GYRO PACK MOVED A FIFTH CONSECUTIVE DAY WITH EVERY WEIGHT BYTE IDENTICAL.**
    `f3034aabaf` -> **`cd23c64710`** (2026-11-24T15:39:32Z, **one hour after the last scan closed**), now
    **24 files / 412,365,759,820 B** against 13 / 412,365,157,338 - and the **+602,482 B** is entirely
    presentation (`gyro-header.png` 561,708, six SVG pairs, three buttons, LICENSE, `.gitattributes`,
    README) while **all nine weight files match the 11-17/18/22 record to the byte** (L-TQ3_0
    108,323,559,808; M-TQ2_0 91,965,774,272; S-TQ1_0 58,487,015,808; L-noPLE 53,923,298,624; M-noPLE
    37,565,513,024; S-noPLE 29,686,877,504; PLE-IQ4_NL 28,811,085,184; mtp 2,697,439,648; mmproj
    904,004,128). Downloads **2,518,137**. The new `assets/kld-v2-*` and `quality-*` SVGs are the
    **publisher's own quality ladder** - the axis our 30/30 battery cannot resolve. Six other tracked packs
    unchanged by sha **and** `lastModified`; `dealignai` uncensored now **2,669** downloads (from 1,409).
  - **[ARX] THE INDEX ADVANCED to Wednesday 25 November: `New submissions (showing 74 of 74)` cs.CL and
    `144 of 144` cs.LG**, both datelines **"Wednesday, 25 November 2026"** - the first advance since 11-23.
    Best item is about our drafter: **`2611.32269` Pando** names **DFlash and DSpark** and states the
    ceiling - *"deployed with draft chains whose length is capped by the block size they are trained for,
    leaving most of the computational budget for verification unused"* - which is exactly what our
    `--spec 6` / `--spec 8` arms sit under. **`2611.32873` MXFP4 for LLM Inference** varies Hadamard
    rotation, PTQ algorithm and scale selection across 6 LLMs and MXFP6/MXFP4/NVFP4 and finds **recipes
    are format-dependent** (both Strata's NVFP4 packs and ComfyUI's nvfp4 checkpoints). **`2611.33080`
    Shifter Quantization** reconstructs native-width integer operands by append-and-shift so INT4 MMA spans
    the full dot product, **SQ2/SHI2 2.71-3.77x** at 2-bit with better **KL**. **`2611.32572` BRAID-MoE**
    computes next routing from the **pre-combine** residual so expert combines can be deferred a block.
    **`2611.32324`** proves top-K selection is **not** a good set because attention renormalises over the
    chosen set - a four-position construction makes the ranked pair cost **133.2x the KL** of the optimal
    pair, an unbounded gap - i.e. the instrument argument against top-K KV eviction (the `2611.24969` PRKV
    class). **`2611.31350` GHC** extends hyper-connection residual interfaces across **MoE** at negligible
    memory cost - the layer family whose Q8_0 kernels aborted every 0.1.66 request. **`2611.33093`
    AIChipBench**'s framing is our loop class: *"a wrong state update can leave the current token correct
    and corrupt the output several tokens later."* Also **`2611.31256` FreDraft**, **`2611.33111` Draft
    Calibration** (acceptance is governed by `||p-q||_1`), **`2611.28349` Grammar-as-a-Drafter**. Four
    titles on today's page - UniVer `2605.04543`, RheoSampling `2609.21827`, MobileMoE `2605.27358`,
    Curse-of-Multilinguality `2605.30580` - are **replacements of May/September ids, not new work**.
  - **[YT] ONE IN-WINDOW 12 GB WALKTHROUGH, AND IT READS THE SAME VENDOR TABLE DIFFERENTLY.**
    `vpNZyUuw140`, **SimplyExplain, uploaded 2026-11-24**, **498 s**, **5,881 views**; **both caption
    tracks served** (`en-orig` 68,449 B and `en` 71,918 B) - the inverse of the last seven scans' `en` 429.
    Second-hand, one presenter, no repeats. **[00:00:05]** "94 tokens a second on a 12 GB graphics card ...
    an owner with that same card was getting about 30". **[00:00:47-00:01:14]** the 94 is read back from
    **Strata's own table, RTX 5070 12 GB Windows 11 SQ-10: code 93.9, math 101.4, prompt read ~2,200** -
    so **68 and 94 are both "the 5070 row", differing by prompt length**, and neither the release body nor
    our last file said so. **[00:01:37]** RTX 5090 Laptop: **80.5 tok/s drafter off, over 115 with it on**.
    **[00:02:08-02:58]** pack naming is **size, not card**: SQ10 matches the original next word **~92 %**,
    SQ15 14.3 GB **~97 %**, SQ20 identical - and on an **RTX 5070 Ti, 88 tok/s with SQ15 against 155 with
    SQ10**, i.e. **the smaller pack is the fast setup on a bigger card** and leaves ~4 GB more for context.
    **[00:03:54-00:04:19]** an **RX 6800 XT 16 GB**: 61 tok/s short, **~33 at 10K context, under 9 at 64K**
    (the collapse `#7143` reports on 12 GB). **[00:04:20-00:05:15] THE 12 GB RECIPE**: the app sets a very
    long context and keeps KV at **full 16-bit**, so on 12 GB most of it goes to RAM - an RTX 3060 12 GB /
    32 GB owner got **as little as six tok/s**; **max context 65,000 + KV 8-bit ("almost tripled how much
    fits") + drafter -> 28-38 tok/s**, ~5x. **[00:05:15]** a second 3060 owner found **setup's plan puts
    slightly too many experts on a 12 GB card** (loads, then OOM; ~1 GB less let it load) - the `#7145`
    family from a third party. **[00:05:35]** Unsloth GGUF + Unsloth's separate draft file **stops the
    engine with a missing tensor** - `#7034` one day later. **[00:05:54-00:06:30]** reasoning effort
    **high** by default and "the limit on thinking **didn't apply to this model yet**": three coding tasks
    each ran to **12,000 thinking tokens and stopped without an answer** (the `#6612` class; `#7148`, filed
    today, proposes the soft landing). **[00:06:30]** an 86-task benchmark: **minimal 94 % in 3.1 h** vs
    **medium 93 % in 7.4 h**, different cards, declared as a confound by the presenter. **[00:06:52-00:07:17]
    THE ONE PLACE THREE SOURCES DISAGREE**: the video says the Inkling engine **"doesn't reuse the start of
    your prompt between turns yet"** (~13 s before every reply on a 3060) against the release body's
    *"Agent sessions reuse their prompt on every backend"* - and **`#6733`** (open, 11 comments, updated
    today) narrows it exactly right: *"requests with `tools` still never reuse the prefix"*. So the claim
    is **true for plain chat and contested for tool-calling agents**, which is the shape our agent rows have.
  - **[RD] 403 ON BOTH ENDPOINTS** - `new.json` 189,908 B block page, `.rss` 1,522 B `Blocked` -
    **twenty-eighth failure in thirty-one days**, last success 2026-10-25. No in-window snippet carried a
    card, driver, engine and quant, so **no Reddit item**. **[HN] `nbHits` 1,173**; `VRAM` 18, `local model`
    7, `llama.cpp` 1, `Inkling` 1, and `GGUF`/`quantization`/`speculative decoding`/`KV cache`/`WDDM`/
    `offload` **0** (tokeniser, not silence - `MoE` returns 294 on substrings). On-axis: **"Inky. Inkling 2
    Mini inference on Apple Silicon"** (2026-11-25T03:56Z, 1 pt) - `robotgamedevelopers/inky`, a **fourth
    engine** for our family (Apple only, so not runnable); **"A training engine for your local model, using
    your idle compute"** (2026-11-24T15:03Z, **223 pts, 68 c**) - `sous-labs/songe`, which would need the
    one-workload rule restated before it could ever run here; and a **Show HN on grammar-guided decoding in
    vLLM/Xgrammar**, pairing with `2611.28349`. **120 Strata issues were created in-window**; on our axes
    also **`#7149`** (Windows CUDA packages ship without `strata-vision.exe`, so `--vision` spins at 100 %
    CPU instead of failing), **`#7142`/`#7144`** (opt-in CUDA arena for dense projections; reuse CUDA
    buffers for compact Q8_0 vision), **`#7093`** (SQ-20 on 2 cards gives broken output when the split also
    has host experts, `hyb=1`), and **`#7096`** (0.1.67 HIP: an **81-122K prompt read completes with no
    first token**, engine spins; `--chunk 2048` stalls, `--chunk 512` completes - the class our fixed
    `--prefill 2048` rule exists for). **`#7119`** closed after producing a **third-party 16 GB number and
    three install defects**: the vendor diagnosed a hand-unpacked engine needing **`engine-component.json`
    directly inside a versioned subfolder under `%LOCALAPPDATA%\Strata\components\shapes\inkling2\engine\`**
    plus an app bug that says "See the line above" and shows nothing (fix planned 0.2.22); after fixing that
    and a **missing tokenizer file** the user reports **~35 tok/s** on a 5060 Ti 16 GB.
  - **[METHOD] SEVEN FAULTS, AND TWO OF THEM ARE THE ONES THIS LAB KEEPS MAKING.** (a) The **PowerShell
    `$`-stripping fault, ninth instance - and the first time the prescription was followed first**: a
    `.ps1` written to the repo root, run with `-File`, deleted. It worked first try. (b) **The arXiv id
    join failed a fifth time and again printed nothing rather than an error** - `href="/abs/(...)"` matched
    **0** on a page with **193** ids; the form that works is **`abs/([0-9]{4}\.[0-9]{4,5})` with no `href=`
    and no quote**, then 4,000 chars after each hit, and it self-validates against the counters (74 / 144).
    (c) **The HN epoch was wrong for the third time** (`1795620600`, two days late) and returned **0 on
    every query**, which reads exactly like silence; the tell is `.nbHits` **0** on a box with 1,173
    stories; correct is **1795530600**. (d) **`curl` to a GitHub release asset returned 0 bytes twice** -
    assets go through `gh api -H "Accept: application/octet-stream" .../releases/assets/<id>` (37,347 B).
    (e) **arXiv lists replacements at their original ids**, so a naive matched-title count mixes new work
    with re-announced old work. (f) **HN keyword search is unreliable in both directions** - `MoE` returns
    294 substring hits while `speculative decoding` returns 0 on a day with four such papers; only
    `nbHits` and title skimming are trustworthy. (g) **A release object can grow in place** - the asset
    count moved on an unchanged tag, `published_at` cannot see it, the feed's `sequence` can (134), and the
    commit message is the record.
  - **Shortlist, cheapest first**: (1) make **`STRATA_L3_PF=0`** a declared arm of every future 12 GB row and
    label it a **bump control** (the gate is satisfied three ways here; `POOL_STATIC=0` does not work; add
    `CACHE_PIN_FRAC=0` and `POOL_DEP=0`); (2) rewrite the bump declaration to **0.2.21 / Terminal 0.2.21.1 /
    engines 0.1.67 / Control 0.1.68** with **Control version + feed sequence**, the **SSD-only tier count**,
    **`--ram-experts-gb` as setup wrote it**, the **switch list per build** and **`reused`**; (3) record the
    two decode regressions as **separate facts with separate boundaries** and require a **prefill column** and
    a **0.1.47 control arm**; (4) the **header read** that settles root vs `Old_Support` (still unrun, and
    now with a second answer since mainline can load the drafter); (5) the **12 GB recipe** - SQ-10, ctx
    65,536, `--kv int8`, drafter on, effort minimal - against the app's default plan; (6) one Inkling load on
    **`>= b12723`** with **greedy and probabilistic** DSpark arms (the stall was in the probabilistic path);
    (7) **`#7145`'s fix B** as a one-line setup change, which needs no build. Items 1-4 are edits and one
    read; 5-7 are gated starts.
  - **Gated on Kevin**: the **bump** (eighth target in nine scans, now Control 0.1.68 + Terminal 0.2.21.1;
    Windows engine **494,708,745 B**, Control **67,953,239 B**); a **llama.cpp download at `>= b12723`**
    (supersedes `>= b12676`); the **SQ-10/SQ-15 packs** (now with a second reason: 88 vs 155 tok/s pack
    lever); the **dealignai** pack (2,669 downloads, licence `other`); the **Colibri v2.2.0 probe** (48 `dev`
    commits behind it); plus the unchanged display-to-iGPU cable change, the **Gyro-S route
    (`cd23c64710`, 412.37 GB)**, the ComfyUI image pair, the DeepSeek IQ2_XXS download, the
    `STRATA_OWN_CPU_QUANT` build decision and the September 29 candidate tests.

- **2026-11-24, scheduled scan: Strata ships 0.2.21 with a 5.4x row for our exact card and pack, the 0.1.66
  abort turns out to reach sm_120 after all, and llama.cpp reveals Inkling 2 was never running fused Flash
  Attention on any card.** `NEWS-2026-11-24.md`, written against **`NEWS-2026-11-23.md`**, which closed at
  **2026-11-23T14:30Z**; window **2026-11-23T14:30Z -> 2026-11-24T14:30Z (24.0 h)**, read interval
  **14:30Z -> ~14:4xZ**. This **is** the scheduled run (`[Tue 11/24/2026  6:30:02.11] daily news scan start`,
  previous run `exit 0` + `verify OK`). Reading only - nothing downloaded as a model or installed, **no engine
  started, no inference, no benchmark**, **`ai_bench` untouched**. WSL started once for `yt-dlp` (one caption
  set) and shut down at the end; `gh`/`curl`/`jq` on Windows, plus one 37,347-B release **asset**
  (`strata-feed.json`), never a model. Gates at start: **37.05 GiB free physical of 63.46**, **commit free
  33.95 GiB of a 71.96 GiB limit** (25.95 GiB of margin above the 8 GiB floor), GPU **694 of 12,227 MiB**,
  driver **617.24**. Listeners: **`127.0.0.1:11434` pid 57832** (Ollama), **`127.0.0.1:8006` pid 25420**
  (this track's ComfyUI). Nothing ended, no gate lowered.
  - **THE BUMP TARGET MOVED AND ITS RISK INVERTED. `v0.2.21`** (2026-11-24T10:10:03Z, 64 assets,
    13,380,684,413 B) puts app/Terminal at 0.2.21 and **all three engine families plus Control at 0.1.67**.
    Feed **sequence 133**, `generated_at` **09:17:50Z** - 53 min **before** publication, sixth consecutive
    scan with the feed predating the page. Windows CUDA 13 engine **494,708,745 B** (installed 712,203,507),
    build id **`4da72cca05cc+cuda13.0`**, archs sm_75/86/89/120/compute_120, min driver 580.65 - and it grew
    only **+13,120 B** over 0.1.66, which is what a defaults/scheduling release looks like. **The headline
    row is ours: "RTX 5070 12 GB, SQ-10: 68 instead of 12.5 tok/s"**, with 3060 Ti 8 GB 43 vs 11, 4090 after
    32K 92 vs 29 (UD-Q4_K_XL) / 92 vs 20 (SQ-20), 7900 XT IQ3_XXS 66 vs 4.9, prompt 5090 6,967 vs 3,923.
    **Third-party corroboration that the "before" is real**: **`#6998`** (2026-11-24T09:12Z) is an **RTX 5070
    12 GB + 64 GB RAM at 10 t/s SQ-10 / 4 t/s SQ-20 on 0.2.20**, with the engine line showing
    **`GPU+SSD streaming active: 2626 VRAM (6.90 GiB), 372 RAM, 74 SSD-only`** - the slowest tier.
    **Declarations the release forces**: Qwen accuracy fix **#6776** "changes the order of one sum, so some
    answers can differ after a few tokens" (**no text identity across 0.2.20 -> 0.2.21 on the Qwen path**);
    DSpark now works with Unsloth's re-uploaded GGUFs and a **single request is routed to the drafter's
    slot**; agent prompt reuse claimed **on every backend**; fixes named by number - **#6905**
    long-conversation crash, **#6713 "layer 0 never rang"**, crash-stop after three retries, pinned
    downloads + both GGUF layouts, AVX-512 Inkling path. Known limits that reach 12 GB: default slots now 1
    on 24 GB RTX 40/50; **32-slot starts can fail to load on cards up to 24 GB**; AMD 12 GB Inkling ~13 %
    below 0.2.20 (`--vram-experts-gb 8.5`); **16+ slots make the first reply after a long prompt "slightly
    less exact"**.
  - **A THREAD WE HAD ALREADY READ CONTAINED THE ANSWER, AND THE LAST FILE MISSED IT. `#6713`** carried an
    **sm_120 arm at 2026-11-23T06:32:29Z** - eight hours before that file closed on "we do not know whether
    our card is spared". `yyoson`, **RTX 5070, compute 12.0**, driver 621.01, CUDA UMD 13.5, shipped 0.1.66
    `2e87c08db18a`, Gyro-S TQ1_0 native pack in **resident RAM mode (22.88 GiB page-locked)**: width-1
    windows pass, **every wider window fails** with `verify: layer 0 never rang (operation not supported on
    global/shared address space)`, `aux 717`, updater `probe_http_400`, rollback; **11 single-switch arms
    fail**, and **`HC_Q8_TC=0` + `HC_Q8_BF16TC=0` together** pass. Two new in-window sm_120 confirmations:
    **`#6956`** (RTX 5070 Ti 16 GB, driver 621.14, Windows 11 26200, source build - loads, prints `ready:`,
    first request kills it, `kv_stream: reset` fails the same way; **0.1.63 binary back in = runs**; `Soluify`
    reproduces on sm_89 4090 with the **prebuilt**, 0.1.66 crashes / 0.1.64 works) and **`#6994`** (RTX 5060
    Ti 16 GB, driver 621.24, **UD-IQ4_XS from Strata's own list**: 1-token window clean in 10-12 ms, wider
    windows fail, **38 starts / 34 verify failures**, `health` says `loaded: true` while
    `/v1/chat/completions` returns **503**, Stop does nothing, `Windows commit: 0.6 GiB left of a 135.9 GiB
    limit`, `large pages refused ... VirtualAlloc error 1314`, and a **12-switch** sm_120 list where 11-22
    recorded 13 - quote it per build). **Root cause settled in `#6987`** (closed, 5 comments): the four Q8_0
    tensor-core HC kernels stage weights in `__shared__` then read them back through `q8_ld16` = **`__ldg`
    (`ld.global.nc`) on CUDA**, invalid on a shared address; memcheck `Invalid __global__ read of size 2
    bytes ... 29,197,646,887 bytes after the nearest allocation`; the fix is a plain-load variant at **16
    call sites** and it is **faster, not slower** - **166.7 / 131.0 tok/s against 0.1.63's 151.3 / 121.3**
    and 0.1.66-with-workaround's 161.6 / 122.8, with **0** invalid reads against the unfixed build's 4,096.
    **0.2.21 ships it as `f5da789` from `#6714`.** Rule earned: **any issue a file cites is re-fetched with
    `.../issues/N/comments` at cite time**, and any arm table in a comment is quoted.
  - **llama.cpp: INKLING 2 WAS NEVER RUNNING FUSED FLASH ATTENTION, AND THREE PRS CUT THE PROMPT BUFFER
    2.5-3.4x. `#32740`** (merged **2026-11-23T17:17:11Z**, commit **`239242322`**, "ggml: compact bias on the
    existing FLASH_ATTN_EXT"): *"Without this patch, even when FA was on, the model effectively ran a non-FA
    route, materializing all the intermediate activation tensors, which read to enormous amounts of VRAM
    usage."* **`#32752`** "[Inkling 2] Build mask in chunks" (closed) on an RTX 6000 Ada 48 GB - **compute
    buffer GiB, master -> PR: 32k `-ub 512` 3.28 -> 1.28, 90k 8.69 -> 3.19, 200k 19.13 -> 6.88; `-ub 1024`
    6.56 -> 2.28 / 17.39 -> 5.87 / OOM -> 12.62; `-ub 2048` 13.13 -> 4.57 / OOM -> 11.76 / OOM -> OOM.**
    **`#32883`** (open prototype) does the same for query rows at a 1 GB per-tensor budget and declares
    ***"results are different with different ub"*** - a change to the batch-invariance contract, not only
    memory. **`#32910`** (2026-11-23T21:33Z) is the failure: GTX 1050 Ti, build 12672, `inkling2_loop`
    IQ4_XS asks **7.1-7.8 GB** of CUDA0 **regardless of `-ngl`, `-c`, `--fit`, `-ub` and `-cmoe`**
    (`-c 2048 -ngl 0 -ub 128` = 7,119.54 MiB); `CUDA_VISIBLE_DEVICES=""` runs it at ~6 tok/s. **Tag
    arithmetic by `compare`, not dates: `b12676` (2026-11-24T13:24:35Z) contains `239242322` (ahead 6) and
    the auto-quantiser `30ec35ae2` (ahead 7), and does NOT contain today's two Inkling model commits -
    `396ed2cce` "mix() weighted sum with the scores as src0" and `e683365a7` "inkling2 clip with
    `ggml_l2_norm`" are behind 25 and 20, i.e. in NO tag.** Our `b12611` 30/30 row ran the chunked-mask
    path but not the FA path (its 3,356.2 MiB at 32K matches `#32752`'s *master* column). **46 commits**;
    tags `b12674` -> `b12676`; `v1.0.0` (`b1b770d90`) still the only versioned release. Also: three
    **prompt-cache server fixes in one window** (`c212d25ad` preserve until restores succeed, `82dd97047`
    fix skipped lookups, `40fe9164f` retry after clearing idle slots) - the `reused` axis, now on
    llama.cpp's side too; **`30ec35ae2`** adds a quantiser that **chooses types for a file/bpw target at
    lowest error** (#15550); `d35dc4d9e` GDN replay-not-rollback; `922cff91e` CUDA RMS_NORM+MUL+MROPE
    fusion (after the last tag); new reports `#32900` (SET_ROWS illegal access after SWA checkpoint
    invalidation), `#32935` (Xid 13/31/62, RTX 2060, `draft-mtp` + q8_0 KV), `#32937` (Windows
    `exec_shell_command` mangles double quotes).
  - **THE PACK WE STAGED WAS RE-LAID OUT MID-WINDOW. `unsloth/Inkling-2-Mini-GGUF` moved `13bbdd720e` ->
    `8078d14928`** (2026-11-23T16:29:50Z, **34 -> 51 files**) over seven commits whose titles are the story:
    **14:43:37 `bfb41c017f` "Add Unsloth_Support"**, **14:54:46 `19bf97a667` "Support mainline llama.cpp"**,
    15:29:27 `7005eb3bf1` "Add imatrix", **16:29:50 `8078d14928` "Rename Unsloth_Support to Old_Support"**.
    Root `UD-IQ2_XXS` is now **8,486,237,632 B** and **`Old_Support/` holds 8,486,236,352 B** - the exact
    bytes this lab staged, i.e. the +1,280 B mainline layout was promoted to root. The **root DSpark drafter
    is now the mainline 503,889,952 B** file (Unsloth layout kept as `_Old`, 402,278,560 B), and `#7034`
    reports the engine **rejects the new root drafter** (`missing 'fuse_weight'`) while **`_Old` works**;
    `#6876` adds a third datapoint that neither drafter loads on `0.1.66-linux-cuda13`. `dspark/README.md`
    meanwhile **describes the opposite layout to its own tree** (0.40 GB at root) - read the tree. New:
    `imatrix_unsloth.gguf_file` 45,380,640 B and the publisher's own **`assets/size_vs_kld.png` /
    `size_vs_top1.png`** quant ladder.
  - **A 12 GB SINGLE-CARD TDR CASCADE THAT NEEDED A POWER-OFF, AND CONSUMER BAR1 P2P MEASURED. `#7010`**
    (2026-11-24T10:52Z): RTX 3060 Laptop 12 GB sm_86, Windows 10 19045, driver 610.47, engine 0.1.66 - a
    **12,556-token** prompt hit `prefill (layer-major): an illegal memory access`, the server began
    stopping and **the engine never exited** (`drain deadline expired`); then `control_timeout after 60.0 s`
    **eleven times**, **`nvlddmkm` 153** with ~100x event 13 per burst, **Display 4101**, **WER
    LiveKernelEvent 141**, the **win32k power watchdog (1a1)**, a **frozen desktop**, `nvidia-smi` hung >4
    min and a **force power-off 31 min after the fault**. Concurrent second CUDA process (~1.5-2 GiB)
    against **1,281 MiB** documented headroom. It names the gap exactly: **#31 covers stalled heartbeats,
    #27 covers a dead process, and neither covers process-alive / CUDA-context-poisoned / shutdown
    blocked.** **`#6999`**: two RTX 3090s, no NVLink, **patched open driver 615.71.09 with BAR1 256 MiB ->
    32 GiB pre-bind** - **4 KB copy 11.4 -> 2.2 us (5.2x)**, **GPU->GPU 6.66 -> 13.20 GB/s (+98 %)**,
    27B TP=2 at c=2 **+15.1 %**, single request unchanged; the reporter has **not** run Strata and says
    cold host-RAM experts are a path P2P cannot help. The [HN] story "PCIe Peer-to-Peer Unlocks Full GPU
    VRAM Access on Consumer Nvidia RTX Cards" (2026-11-24T07:30Z) is the same item from the press side.
  - **[YT] ONE IN-WINDOW VIDEO, AND ITS SURVEY IS THE MOST USEFUL NUMBER IN THE FILE.** `G_l0TFHy0XQ`,
    RepoChad, **2026-11-24**, 1,442 s, 1,442 views, captions **194,915 B on `en-orig` after `en` 429'd**
    (seventh instance). Second-hand, one presenter, no repeats: **[00:00:00]** 120+ comments from card
    owners - **8 tok/s at 8K on an Intel Arc B70**, **"10 to 15 tokens a second on an RTX 5070Ti"**,
    "ordinary cards landing anywhere from **9 to 60**", against 613 on a 5090 and 200 on 2x3090s, and a
    **733-upvote thread begging people to state their quant**; **[00:01:07]** *"it isn't your graphics card,
    it's broken day one defaults"*; **[00:03:40]** a **12 GB 3060 going 9 -> 31 tok/s by swapping the
    engine**; **[00:05:10]** lowering **reasoning effort from its 0.9 default** changes tokens spent, not
    tok/s; **[00:05:41-00:06:37]** four fixes - **update the engine to the build that fixed CPU MoE
    corruption**, **force one parallel slot**, and **leave the vision projector off or on the CPU**, where
    **"one RTX 5060Ti owner dropped from 34 to 13 tok/s just by loading that tiny image encoder"** (2.6x, the
    third independent projector datum); **[00:07:53]** 12 GB is where the engine swap pays most, and an 8 GB
    5060 with **32 GB RAM could not pass 4,000 tokens of context**; **[00:08:23-00:09:05]** the honest
    caveat - a 4070 Ti going 30 -> 62 changed **both** the fork **and** the quant, top-token match
    **95.7 -> 90.9 %**, so "that isn't an engine-only gain", and Strata's **6.5 -> 61.9** claim carries "open
    bug reports from the 23rd ... the drafter still fails to load"; **[00:09:19-00:10:01]** the plain
    llama.cpp 12 GB recipe - **pin the looped middle layers to the GPU, send outer experts to system RAM**,
    worth *"12 tokens a second ... they hit 44, nearly four times faster from command-line flags alone"*.
  - **[ARX] NEITHER LISTING ADVANCED, AND THE TWO CATEGORIES DISAGREE ABOUT "TODAY".** cs.CL dateline
    **"Friday, 20 November 2026"**, **64 new + 32 cross + 65 replacements = 161** (the 11-23 file logged
    **58 + 33 + 51 = 142 on "Monday, 23 November"**; the 11-22 file logged 64 + 32 on Friday 20th, so
    today's page is the **Friday** batch with a new replacement count). cs.LG dateline **"Monday, 23
    November 2026"**, **96 + 75 + 133 = 304** - **identical to the 11-23 counts**, so it did not advance
    either. **New papers today: 0.** Two frozen-batch papers no file had read: **`2611.25780` RouteVerify**
    (19 Nov) - a **controlled router/activation intervention across nine MoE checkpoints** with a
    step-verification margin, i.e. the paired instrument for the `STRATA_ROUTE_PRIOR` question we answer
    today only with perplexity (+22.9 %) and AIME (-10.0); **`2611.24969` PRKV** (16 Nov) - training-free KV
    eviction by **Personalized PageRank over attention-induced transition graphs**, competitive to **90 %**
    compression. Title-flagged unread: `2611.25433` RoCoKV, `2611.25717` VR-SparseQuant (FP4 2:4, Vera
    Rubin).
  - **[REL] OLLAMA MOVED AND ITS INKLING WORK IS METAL-ONLY. `v0.40.18`** (2026-11-24T04:18:13Z, first
    release since 11-10, promoted from `v0.40.18-rc0` - ninth dating trap of that shape): MLX fuse of
    Inkling residual mixing (#19808), shared MLX tensor helpers (#19805), **llama.cpp bump to `b12651`**
    (#19865, **short of `b12676`**, so no FA fix and no auto-quantiser), and **"inkling2: faster Metal
    decode, prefill and draft rounds"** (#19843). **No Ollama build serves Inkling 2 on CUDA.** ComfyUI
    `v0.46.0` unchanged, 8 commits, no release. Colibri `v2.2.0` unchanged.
  - **[RD] 403 ON BOTH ENDPOINTS** - `new.json` 189,908 B block page, `.rss` 1,522 B `Blocked` -
    **twenty-seventh failure in thirty days**, last success 2026-10-25. **[HN] `nbHits` 1,190**, five title
    matches, all citable-only-as-symptoms: "Sovereign skills: Porting an AI code audit to Inkling 2 Mini and
    Qwen3.8" (4 pts), "Is This the New King of Local AI Coding (Inkling 2 Mini)" (2), "Evaluating Inkling 2
    Mini on my MacBook" (1), the PCIe-P2P story (1), "Where is Qwen 4 27B?" (1). None carries card, driver,
    engine and quant, so none is shortlisted.
  - **[HFR] PACKS: six unchanged by sha AND `lastModified`** - Gyro `f3034aabaf` (11-23T13:51Z),
    unsloth Qwen3.8 `f5d175de2c` (11-13), ggml-org Qwen3.6 `52f9f9b805` (11-12), ISTA `65d53bc8be`
    (10-28), `strata-engine/Inkling-2-Mini-Strata` `04996a1e2c` (11-22T08:40Z), `dealignai` uncensored
    `58307cab0f` (12 files, **downloads 0 -> 1,409**). Moved: unsloth Inkling - section above.
  - **[METHOD] EIGHT FAULTS, AND ONE OF THEM CHANGES A RULE.** (a) **A thread re-read is not optional** -
    `#6713` was cited from its body only, which is how an sm_120 arm from 06:32Z was missed while the same
    file concluded our card was unmeasured; **any cited issue is now re-fetched with its comments at cite
    time**. (b) The **PowerShell `$`-stripping fault, eighth instance** - the 11-20 prescription (a `.ps1`
    file, not a `-Command` payload) was right and was not followed first. (c) **`gh search prs
    --merged-at`/`--json mergedAt` do not exist here** - merges were enumerated from
    `commits?since=`, then `compare` decided tag membership, which produced the non-obvious "today's two
    Inkling commits are in no tag". (d) `gh api .../tags` sorts by **name**, so "newest tag" comes from the
    releases feed. (e) Reddit blocked on three surfaces. (f) `yt-dlp --flat-playlist` still returns `NA` for
    `upload_date` (seven `--print` calls to date seven videos); `en` 429s, `en-orig` serves. (g) **HF's
    README disagrees with its own file list**, and the commit titles are the record. (h) arXiv's two
    categories disagree about the dateline - recorded, not resolved.
  - **Shortlist, cheapest first**: (1) rewrite the Strata declaration for **0.2.21/0.1.67** with readbacks
    (start-line switch list per build - 17 sm_89, **12 sm_120**, 13 on 11-22; the `HC_Q8` pair as
    *declared*; the **planner's SSD tier count**; post-cache headroom; `reused` tokens) and note that
    **`STRATA_ROUTE_TAIL_SKIP=7` is not offered in the 0.2.21 GUI** (`#7018`: 1-6, 8, 9 only); (2) correct
    the two refuted lab claims - sm_120 **is** affected, and our staged bytes are now **`Old_Support/`**;
    (3) move the llama.cpp gate to **`>= b12676`** and declare the two post-tag Inkling commits; (4) make
    the **compute buffer** a gated Inkling field with a ~4 GiB VOID on 12 GB; (5) the **projector pair** at
    4K, now with the 34 -> 13 datum; (6) one start of **0.2.21 on our pack** to price 68-vs-12.5, with the
    determinism readback `#7032` supplies (**0.1.67 greedy: 21 identical requests -> 1 output**, against
    0.1.66's **10 distinct in 26**); (7) `>= b12676` plus `#32752`'s prediction on 12 GB. Items 1-4 are
    edits; 5 two starts; 6-7 gated downloads.
  - **Gated on Kevin**: the **0.2.21 / 0.1.67 bump** (seventh target in eight scans; Windows engine
    494,708,745 B, Control 67,951,846 B); a **llama.cpp download at `>= b12676`**; the **SQ-10/SQ-15 packs**
    (`#6905` prices the 16 GB planner's <0.5 GB slack, `#7007` asks for native 1M context); the
    **dealignai** pack (downloads now exist, licence `other`); the **Colibri v2.2.0 probe**; plus the
    unchanged display-to-iGPU cable change, the Gyro-S route (`f3034aabaf`), the ComfyUI image pair, the
    DeepSeek IQ2_XXS download, the `STRATA_OWN_CPU_QUANT` build decision and the September 29 candidate
    tests.

- **2026-11-23, scheduled scan: Strata ships 0.2.20 for our model and within fourteen hours the engine is broken
  on every card class but ours, while two independent 12 GB recipes put Inkling 2 Mini at 30 tok/s with no patch
  at all.** `NEWS-2026-11-23.md`, written against **`NEWS-2026-11-22.md`**, which closed at **2026-11-22T14:38Z**;
  window **2026-11-22T14:38Z -> 2026-11-23T14:30Z (~23.9 h)**, read interval **14:30Z -> ~15:1xZ**. This **is** the
  scheduled run (`[Mon 11/23/2026  6:30:02.10] daily news scan start`, previous run `exit 0` + `verify OK`).
  Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**,
  **`ai_bench` untouched**. WSL started once for `yt-dlp` (two caption sets) and shut down at the end; `gh`/`curl`
  on Windows, plus one 37,347-B release **asset** (`strata-feed.json`), never a model. Gates at start: **37.01 GiB
  free physical of 63.46**, **commit free 41.4 GiB of a 71.96 GiB limit** (33.4 GiB of margin above the 8 GiB
  floor), GPU **1,278 of 12,227 MiB**, driver **617.24**. Listeners: **`127.0.0.1:11434` pid 57832** (Ollama),
  **`127.0.0.1:8006` pid 25420** (this track's ComfyUI). Nothing ended, no gate lowered.
  - **THE BUMP TARGET MOVED AGAIN AND THIS TIME THE ENGINE IS THE RISK. `v0.2.20` (2026-11-22T23:20:39Z, 64
    assets, 13,375,755,296 B, feed seq 132 generated 22:51:08Z - 29 min early) puts all three engine families and
    Control at 0.1.66.** Windows CUDA13 engine **494,695,625 B, `installed_bytes` 712,196,851**, build id
    **`2e87c08db18a+cuda13.0`** - which for the first time **is** the release commit, unlike 0.2.19's
    per-platform split - archs sm_75/86/89/120/compute_120, min driver 580.65, Control zip 67,853,572. Release
    content that reaches us: one **4-tier GPU+RAM+CPU+SSD planner** across Qwen3.8-Flash-Next / HY-4 / Inkling 2
    Mini (down to **0 VRAM experts on 4-6 GiB cards**, `--ssd-experts --ram-experts-gb 0`, `--layer-split auto`
    2-4 cards); **lossless `GGUF_RAW` Inkling execution with a fixed DSpark drafter, "9.5x, 6.5 -> 61.9 tok/s on
    12 GB GPUs"** - and **`UD-IQ2_XXS`, our quantisation, is not in the named list** (`UD-Q4_K_XL`, `Q8_0`,
    `UD-IQ4_XS`, `UD-IQ3_XXS`, `UD-Q6_K_XL`, `UD-Q5_K_XL`, `UD-Q3_K_XL`, `UD-Q2_K_XL` are); `--kv-offload auto`
    on `strata-inkling` at 32K+; and the sm_120 garbling of 11-22 (`#6575`/`#6576`/`#6577`/`#6584`/`#6616`/
    `#6634`) answered by `L.had_block == 0` guards and restored per-expert `L.s_down` tail scaling. **55 commits,
    192 issues created** in the window.
  - **0.1.66 ABORTS EVERY REQUEST ON NON-sm_120 CARDS, WITH A NEW ERROR STRING, AND EIGHT ESCAPE HATCHES FAIL.
    `#6704`** (2026-11-23T00:03:49Z, **11 comments**): 2x RTX 4090, **Windows 11 build 26300, driver 610.88,
    WDDM**, layer-split 22, UD-IQ4_XS-v31 - loads, prints `ready:`, then every request returns **`verify: layer 0
    never rang (operation not supported on global/shared address space)`**; **0.1.65 on the same machine runs
    perfectly**, and the startup diff is exact (0.1.65 captures 8/4/1-token verify windows, 0.1.66 captures 1 and
    fails the warm-up). Not multi-GPU: one **RTX 4070 sm_89** crash-loops too, and `nuts23` reports the **0.1.66
    update test from 0.1.62 failing on Ubuntu 26.04 + R9700 "after 1 token"**. Failed arms: `SM89_PERF=0`,
    `--pipeline-windows 1`, `WDDM_VRAM_FLOOR=0`, `DENSE_I8_TC=0`, and `--adapt-async 0` is a documented **no-op**
    on a layer split. Reporter-confirmed workarounds, not in the notes: **`STRATA_HC_Q8_TC=0
    STRATA_HC_Q8_BF16TC=0`** (`real4root`), matching **`#6713`** (Q8_0 tensor-core kernels reach staged weights
    through `__ldg`: **2,752 invalid global reads**). Other confirmed: sm_86 Linux `#6745`, 2x A6000 `#6814`,
    native IQ `#6712`, MTP `#6706`, sm_75 `#6710`. **Every confirmed abort is sm_86/89/75/RDNA; the sm_120 reports
    are slowness, not this** - we do not know whether our card is spared.
  - **THE DECODE REGRESSION HAS TWO CAUSES AND ONE OF THEM IS THE HOST LAYER. `#6836`** (12:45:14Z, 8 GB Blackwell,
    engine swapped, 3 controls + a 120K retrieval): **0.1.62 886 slots / 72.6 t/s against 0.1.66 562 slots /
    59.3 (-18.3 %)**, because the post-cache reservation went **256 -> 602 MiB**, and forcing `--expert-cache 886`
    gives 918 slots at 250 MiB free and **42.7 t/s, below its own auto**. Its comment is our model family and OS:
    **2x 12 GB (4070 + 3080 Ti), WDDM, driver 617.42, UD-Q4_K_XL, MTP, kv int8** - 0.1.52 **1662 slots / 93-95 %
    hit / 79.7-70.1-73.5 t/s**, 0.1.66 **~3620 slots / 56-64 % / 38.7-39.9-40.5** with the best prefill (1093 vs
    923): **2.2x the slots, half the hit rate, -43 to -51 % decode**, and *"the hot set is not refilled after a
    prompt loan"* (the prompt path borrows 1348 of 1513 slots on card 2; dampening 96 -> 32 swaps). **`#6846`** is
    the one we can act on with no download: **0.2.20's Terminal code on engine 0.1.56 costs 89-90 -> 72-74 t/s**
    and prints a line that did not exist before - **`#4870 mid-coverage expert cache (6229 of 24576 slots,
    25.3%): adaptive defaults every 4 -> 2, swaps 96 -> 192, decay 0.70 -> 0.92`**. The host layer moved a number
    for the second time this month (11-20's `#6380`).
  - **FOUR 12 GB INKLING REPORTS AND NONE OF THEM IS THE VENDOR'S ROW. `#6792`** (08:19:05Z) is ours: 3060 12 GB
    sm_86 over OCuLink, 53 GB RAM - **setup's own plan (`--vram-experts-gb 7.75 / --ram-experts-gb 0.85`) OOMs at
    `ink_cuda.cuh:59`**, 5.20/3.40 loads at 10.2 GB, 6.00/2.60 + `--kv-offload on --vram-reserve-mib 1500` loads
    at 10.7 GB, **7.00/1.60 OOMs without the flags and loads with them at 11.7 GB**, and the plan OOMs both ways -
    *"the plan is about 0.75 to 1 GB too high"*, and `--vram-reserve-mib 1500` *"did not appear to be honored"*.
    SQ-15 fails identically. **`#6853`**: RX 7900 XTX, `inkling_fit` fixes the 100K 503 by planning **fp16 KV with
    `kv_offload: off`** (only CUDA offloads KV) and pays **71-73 -> 9.5 t/s at 128K, 3.2 at 256K**.
    **`#6757`**: 6800 XT SQ-10 **61 -> 8.9 t/s at 64k**. **`#6569`**: **SQ-10 segfaults in CPU expert computation**
    on a 4070 SUPER - the path the 12 GB plan needs.
  - **YESTERDAY'S 402 MB DRAFTER IS STRUCK, NOT POSTPONED. `#6852`** (14:14:11Z): `strata-inkling` 0.1.66 dies
    with **`missing tensor 'dspark.layers.0.self_attn.o_proj.weight'`** (exit 2) both with `--dspark` and with no
    flag, while the same 54 tensors as safetensors load; `#6834` says the auto-provisioner downloads that exact
    file. And the pack's own `dspark/README.md` says **mainline llama.cpp has no DSpark support** (open PR
    **#32218**, a *newer* drafter format), so it needs `unslothai/llama.cpp` - a different engine, a second
    variable. The two Unsloth-format drafters are `general.architecture = dflash`, 54 tensors, Q8_0 RMSE 0.62 %,
    `--spec-draft-n-max` clamped to **7**.
  - **llama.cpp: 23 commits, `b12651`, and `#32807` IS THE FIX FOR WHAT WE VOIDED YESTERDAY** - merged
    2026-11-22T19:04:22Z, **+6/-0 in one file**, "copy all experts of a host weight shared by several nodes", whose
    own reproducer is **`inkling2_loop --n-cpu-moe 13 -fa on --spec-type ngram-simple`** emitting **`!` (token 0)
    forever after a 32+ token batch**, `--no-op-offload` as the workaround. **First tag `b12642`** (compare
    `5bacb7c86...b12642` -> `identical`), so the gate is now **`>= b12642`**, not `>= b12624`. The same build
    carries **`#29307`** (token-aware chat parsing, +1,988/-502, 30 files: a *written* `</think>` no longer ends
    reasoning - **our 30/30 text is not comparable across it**), **`#32799`** (`ignore_merges` for Inkling 2;
    **337 vocab entries** were unreachable, `kwargs` 12 -> 10 tokens, so rendered token counts move including
    11-22's 97-token VOID threshold) and **`#32833`** (inkling parser; fixes `#32800`/`#32802`/`#32818`). Also
    **`#32566`** (+2/-2): an all-zero block in the few-row MMQ quantiser gives `amax=0 -> Inf -> NaN -> undefined
    behaviour` - **Strata shipped the same zero-amax NaN guard in the same window**.
  - **TWO 12 GB RECIPES FOR OUR MODEL, PUBLISHED YESTERDAY, LABELLED `[WEB]` (outside the seven classes).
    Zenn/相田総介 (2026-11-22, upd 11-23, RTX 4070 Ti 12 GB, 96 GB RAM, 17.6 GB IQ4_NL, build 12603, 1150-token
    prompt, 512 gen, medians of 3): `-ncmoe 13` 21.44 t/s; `-ot "blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps.*=CPU"`
    29.78; expert cache + a 42-line slot-sharing patch 36.28.** `--no-op-offload` took prompt **115.6 -> 154.8**
    with decode unchanged; **`-ub 512` reserves ~9.9 GB of compute buffers** on a host-expert 12 GB card (700 MiB
    at `-ub 32`, 105 at 16), which is why the tuner said `no room ... larger than 1472 MiB`; the cache counts the
    **12 looped layers three times** (`28188.00 MiB of host experts` for a **15,066 MiB** file) and sharing slots
    gives hit **81.5 -> 94.8 %**, **27.52 -> 39.35 t/s**, prompt **57.5 -> 148.3**, bytes shipped **1088 -> 313
    GiB**; with sharing **the CPU share turns negative** (0 -> 39.35, 0.5 -> 34.84, 0.95 -> 34.27); text at temp 0
    is **character-identical** with share 0; and **the cache 4096 + `-ub 64` arm reported 48 t/s / 99 % hit while
    emitting 512 tokens of `?`** - `--no-op-offload` fixed all six broken arms. **SOTAAZ (2026-11-22T13:40:37Z,
    A100, `Mainline_Support`, `b12611`): KV must be counted over 48 loop visits, not 24 layers - 32K = 1,264 MiB,
    matched to 0 MiB, exactly double; the hog is the CUDA compute buffer (32K `-ub 512` = 3,356.2 MiB, 256 =
    1,677.8, 128 = 837.3, costing 4-7 % / 12-16 % prompt on A100); 12 GB max context Q2 = 18K/30K/43K by ubatch
    and `UD-Q2_K_XL` scored 0.975 on 4 coding tasks with 174 MiB spare; vision is +710 MiB including +98.8 of
    compute buffer; and the same file reads wikitext-2 PPL 117.34 on `b12603` against 6.27 on `b12611`.** So
    **`b12611` is a hard floor for any Inkling row** - ours is exactly it - and root-layout files are refused by
    upstream (`blk.24.attn_q.weight not found`).
  - **ADJACENT, MEMORY-SHAPED: a vision projector costs 72 % of text prefill on our card class.**
    **`L0xRE-BeeLLama-Low #32`** (2026-11-23T14:21:41Z): RTX 4070 Ti 12 GB, WDDM, driver 621.14, Windows 26200 -
    loading the projector cut **text-only 10K prefill from ~1,713 to ~483 t/s** with no image input (an earlier
    launch read 1,669 *with* vision). Every vision arm here loads `mmproj-F16` (639,348,160 B) and none declares
    it. **`maya #1173`** (11:22:15Z) gives the all-experts-resident bound on a 16 GB card: 3,072 experts =
    11.4 GiB + 0.9 dense + 0.7 KV, resident path **off** (*"a dense matrix is not kept as blocks"*), with
    **Q3 34.2 / Q4 46.0 t/s** in #1170. Also in-window: `comfy-aimdo #138`, `stable-diffusion.cpp #2401`,
    `Avalon #74`.
  - **PACKS: GYRO MOVED A FOURTH DAY WITH EVERY WEIGHT BYTE IDENTICAL.** `dc9e8a5702` -> **`f3034aabaf`**
    (2026-11-23T13:51:10Z, **13 -> 20 files**) and all nine weight files unchanged to the byte - the seven new
    files are SVG/PNG **presentation**. **`unsloth/Inkling-2-Mini-GGUF`** moved `45fd0876` -> **`13bbdd720e`**
    (13:23:40Z, 31 -> 34) with root quantisations unchanged (**UD-IQ2_XXS 8,486,236,352 B = our staged file**)
    and added **`Mainline_Support/`** (ten `*.gguf_file`, IQ2_XXS +1,280 B), a **`dspark/`** directory, a
    `dspark-...-Q8_0_Old.gguf` of the same 402,278,560 B, and `mmproj-F32` (1,273,048,512). **New, not
    recommended: `dealignai/Inkling-2-Mini-UNCENSORED-GGUF`** (11-23T10:36:59Z, licence `other`, 0 downloads) -
    **IQ2_XXS 9,014,789,792 B (8.40 GiB)**, `-small` 8,409,630,368, Q4_K_M 17,478,094,496, DSpark 404,128,640 -
    the first uncensored artefact on our family that fits the card. Also `Lucebox/...-Fast-GGUF`,
    `1bit-MONSTER/...-NVFP4-attention`. **`nari-labs/Qwen3.8-27B-NariQ-GGUF`** (apache-2.0, 2,243 downloads,
    mod 11-23T01:53Z): **3.0 bpw 10,123,626,592 B (9.43 GiB)** claiming BF16-level on DeepSWE (41.0 vs 39.8) /
    Terminal-Bench (63.8 vs 62.6) / AIME (98.3 vs 97.7), 2.5 bpw 8.44 GB, 2.0 bpw dropping to 28.6 - **requires
    `nari-labs/nari-llama.cpp`**; tech report **arXiv 2611.26157**. Five tracked packs unchanged.
  - **[ARX] ADVANCED to Monday 23 November: cs.CL 58 new + 33 cross + 51 replacements (142 titles), cs.LG 96 + 75
    + 133 (304)** - and the title parse **matched the listing counters exactly for the first time**. Best read:
    **`Let the Gate Decide: Per-Lookup Precision for Quantized Conditional Memory`** - Engram tables are worth
    **36.8 PopQA** points, low-bit loses long-tail facts first, and **"refining lookups by access frequency is
    worse than refining them at random"**; the fix is per-lookup precision weighted by the row's gate. That is
    the 28.8 GB PLE table in our pack, and both routes we priced (`-noPLE` + standalone IQ4_NL; `--ple`) are the
    uniform-precision choices it argues against. Also: `Probing the Prompt KV Cache` (redundancy is *form*, not
    content), `Cannot Wait to Verify`, `DPMA` (per-layer prune/merge/absorb), `SaturQ`, `PLoQ`, `Right On Q`,
    `The Vulnerability Window` (decision instability under quantisation).
  - **[YT] TWO CAPTIONED VIDEOS, NEITHER IN-WINDOW.** *No place like localhost*, **2026-11-19**, 43,136 views,
    `WSJL4SOIZDg`: a closed **fork of Strata called HotRod** on a **4070 12 GB + 128 GB DDR4-2133** - stock
    Qwen-Flash-Next IQ3_S at 128K reads **"final reported speed is 18 tokens per second"**, the fork answers the
    same question in **1 min 23 s at "consistently mid thirties"**, and its GitHub claims **50-70 t/s on one 3060
    12 GB with 30 GB RAM + NVMe**; setup is identical except you must build the fork's engine (5-10 min).
    *Kai*, **2026-11-15**, 135,081 views, `j-VqPVjztJE`, the uncensored ladder: **every 8/12/16 GB card got
    "roughly a quarter of the budget that tests needed"**; an uncensored variant follows **89.8 %** of harmful
    requests but **loses 14.5 truthfulness points**; **Qwen3.8-27B at 8.88 GB 2-bit is "an experiment rather
    than a pick"**; **Ollama context length >= 16,000 on every card**. **[RD]** **403 on both endpoints**
    (189,908-B page; 1,522-B `Blocked`) - twenty-sixth failure in twenty-nine days, last read 2026-10-25.
    **[HN]** **946 stories**: `Show HN: Gall` (Inkling 2 Mini on a 24 GB M2 - a fourth engine), the NariQ pack,
    `aci-cpp vs llama.cpp v1.0.0`, and the day's dominant **"Jensen Huang Reinstated as Nvidia CEO"** (588
    points) which explains a window with nothing else on our axes.
  - **[REL] COLIBRI SHIPPED ITS FIRST RELEASE SINCE 2026-10-31 AND IT RUNS OUR EXACT FILE.** `v2.2.0`
    (2026-11-22T17:02:05Z, 6 assets): **Inkling-2-Mini on CUDA, Vulkan and CPU**, from unsloth GGUFs
    *"UD-IQ2_XXS 8.5 GB to UD-Q4_K_XL 17.6 GB"*, accepting both root and `Mainline_Support` layouts;
    UD-Q4_K_XL **40.9-41.1 t/s CUDA** on an RTX PRO 4000 24 GB; Qwen3.6-35B-A3B 104.4-106.2; Qwen3.8 IQ2_XS CUDA
    **7.7 -> 55.8-56.6 with prompt 29 -> 329-421**; and `coli setup` now measures RAM/card/disk bandwidth and
    picks the model. **This is the second engine that can run the file we already own**, with no conversion and
    no source build. Ollama v0.40.17 and ComfyUI v0.46.0 unchanged.
  - **[METHOD], four repeats.** PowerShell `$`-stripping **seventh** instance; the arXiv title regex needed
    **single-quoted** attributes (`descriptor'>Title:</span>`), and the corrected parse self-validated against
    the listing counters; the HN epoch `1795365600` was **2 h late** (correct `1795358280`); `curl -o` to an
    absolute POSIX path failed **exit 23** while a relative path wrote 37,347 B; `yt-dlp` needed `en-orig` (429
    on `en`) and a 20 s pause; and `gh compare/<merge-sha>...<tag>` -> `identical` is cheaper and safer than
    release-date arithmetic for a build gate.
  - **Shortlist, cheapest first**: (1) put the two 12 GB recipes into the Inkling declaration
    (`-ot` loop-layer placement + `--no-op-offload` + declared ubatch: **21.44 -> 29.78 t/s**, prompt
    **115.6 -> 154.8**); (2) **read the header of our staged file** (`general.architecture`, `block_count`
    24 vs 48 - seconds, and it decides whether our 30/30 row ran the layout upstream reads); (3) **declare the
    projector** on every row (`-72 %` text prefill with vision loaded); (4) **rebuild the 0.2.20/0.1.66 bump as
    VOID-unless**: `HC_Q8_TC=0`/`HC_Q8_BF16TC=0`, the 17-switch line, post-cache headroom, the `#4870` line and
    the hit rate as readbacks; (5) **`>= b12642`** for the expert-copy fix, `#29307` and `#32799`; (6) **strike
    the DSpark drafter**; (7) the **8.40 GB uncensored IQ2_XXS** on the 30/30 battery. Items 1-4 and 6 are
    edits; 5 one download; 7 is permitted but gated on licence `other`.
  - **Gated on Kevin**: the **0.2.20 / 0.1.66 bump** (sixth target in seven scans, now a **risk** rather than a
    formality); the **SQ-10/SQ-15 packs** (the 12 GB plan is 0.75-1 GB too high, so any start declares
    `--vram-experts-gb`/`--ram-experts-gb`); a **llama.cpp download at `>= b12642`**; the **dealignai uncensored
    pack (8.40 GB)** and **NariQ 3.0 bpw (9.43 GiB, fork build required)**; the **Colibri v2.2.0 probe** on our
    own file; plus the unchanged display-to-iGPU cable change, the Gyro-S route (**`f3034aabaf`**, 412.37 GB of
    weights), the ComfyUI image pair, the DeepSeek IQ2_XXS download, the `STRATA_OWN_CPU_QUANT` build decision
    and the September 29 candidate tests.

- **2026-11-22, scheduled scan: Strata ships twice in 22 hours and puts Inkling 2 Mini on a 12 GB card, and the
  12 GB decode drop since 0.2.8 is now a bisected quality default.** `NEWS-2026-11-22.md`, written against
  **`NEWS-2026-11-21.md`**, which closed at **2026-11-21T14:30Z**; window **2026-11-21T14:30Z ->
  2026-11-22T14:30Z (24.0 h)**, read interval **14:30Z -> ~15:1xZ**. Reading only - nothing downloaded as a
  model or installed, **no engine started, no inference, no benchmark**, **`ai_bench` untouched**. WSL started
  once for `yt-dlp` and shut down at the end; `gh`/`curl` on Windows, plus one 38,126-B release **asset**
  (`strata-feed.json`), never a model. Gates at start: **39.44 GiB free physical of 63.46**, **commit free
  33.44 GiB of a 71.96 GiB limit** (25.4 GiB of margin above the 8 GiB floor), GPU **992 of 12,227 MiB**.
  Listeners: **`127.0.0.1:11434` pid 57832** (Ollama), **`127.0.0.1:8006` pid 25420** (this track's ComfyUI).
  Nothing ended, no gate lowered.
  - **THE BUMP TARGET MOVED TWICE INSIDE ONE WINDOW.** `v0.2.18` published **2026-11-21T17:09:04Z** (49 assets,
    10,026,027,889 B, engine/Control **0.1.64**, Hy4-Flash + a `strata-hy4` shape engine, packs 129.61/157.16/
    181.23 GB - the smallest needs 64 GiB RAM against this box's 63.46); `v0.2.19` published
    **2026-11-22T11:38:49Z** (50 assets, 9,999,878,199 B, app/Terminal 0.2.19, **engine + `strata-inkling` +
    Control all 0.1.65**). Feed **sequence 131**, `generated_at 2026-11-22T11:17:19Z` - generated **21 min
    before** publication. Target is now **app 0.2.19 / engine 0.1.65 / Control 0.1.65**. **A provenance
    detail a Windows row must carry: the Windows CUDA 13 packages are build id `26350e4387b8+cuda13.0`
    (`strata-engine` 490,092,153 B archive / 708,835,059 installed; `strata-inkling` 411,426,893 /
    554,449,215, both sm_75/80/86/89/120/compute_120), not the release tag's `c6f6427d9`, which is what the
    Linux CUDA 13 engine reports.** Same release, different source tree per platform.
  - **0.2.19 IS OUR MODEL: Inkling 2 Mini (26.4B, 3.4B active / 5.4B looped across 48 visits, 1M context), and
    the packs are sized for our card.** `strata-engine/Inkling-2-Mini-Strata` (apache-2.0, created
    2026-11-21T18:46:06Z, sha `04996a1e2c`): **SQ-10 10,471,526,400 B = 9.75 GiB, vendor claim "fits 100 % in
    VRAM on 12 GiB cards"**; SQ-15 14,348,316,672 (13.36 GiB, 96.68 % top-1, KL 0.00889); SQ-20 19,346,685,952
    (18.02 GiB, bit-exact, KL 0.00000); vision 636,526,592. **9.75 GiB of weights on a 12,227 MiB card leaves
    2.19 GiB** for KV and compute - the arithmetic a first start settles. The counter-evidence arrived the same
    day: **SQ-15 never starts on an RTX 3060 12 GB** (`#6587`, 6/6 attempts, `CUDA error 2 (out of memory) at
    ink_cuda.cuh:54` after auto-sizing cuts 131072 -> ~72,100 and reports 1.73 GiB free), **decode falls 97 ->
    33 tps by 16K while prefill stays flat** (`#6591`), and **`--kv k8v4`/`k8v8` segfault on any input**
    (`#6590`). **`#6520`** is the other engine path and the better numbers: the official NVFP4/MXFP8 checkpoint
    loaded as shipped, **mean KL 1.4e-12 vs fp32 transformers, identical top-1**, where *#6506 and llama.cpp
    both run a Q4 GGUF at KL 9e-4*, and **60-66 tok/s at 32K on an RTX 3090 limited to 8 GB with the overflow
    experts on the CPU** - our configuration on a card with 1.4x our bandwidth.
  - **THE 12 GB DECODE COLLAPSE IS BISECTED, AND IT IS A QUALITY DEFAULT.** `#6208`'s third comment
    (**`0xluk`, 2026-11-22T13:09:49Z**): *"the last fast release is **0.2.7.1**, the first slow one is
    **0.2.8**, and the first slow commit is `20a63cf0f` ('Residency-biased routing (STRATA_ROUTE_PRIOR) is off
    by default again on 12 GB NVIDIA cards (#4402)')"*. So the 28-36 % drop on a 3060 is the **deliberate**
    removal of a default this lab measured at **+22.9 % teacher-forced perplexity and AIME -10.0 pts**. With
    11-21's `#6478` (route-tail-skip worth 8 of ~22 tok/s and 7.5 of 32 hit-rate points) there are now **two
    named quality locks**, independent: `route_prior` (0.2.8) and `route_tail_skip` (0.2.17). **No pre-0.2.8
    Strata row may be compared with a new one without both fields.** Two more reporters joined in-window
    (`kroll-j`, 17 vs 39 tok/s on 0.2.18).
  - **0.2.19's sm_120 DEFAULTS NOW NUMBER 13 AND TWO PACKS FAIL UNDER THEM.** `#6584`: RTX PRO 4000 Blackwell
    24 GiB, source `c6f6427d9` at `120a`; start line lists **HC_UPMIX L2_PF Q80_ROWS1 EXP_MODE SIDE_MIXER
    DEQUANT_SIDE QFUSE LFUSE PLE_COMPACT PLE_COPY_STREAM PREFILL_CPU_SHARE_NT PREFILL_NVFP4
    VERIFY_DEVICE_HITS**; **`EXP_MODE=8` garbles from the first token** (`' RATHIRaud轻便toThrow抛出'`) and
    only **`STRATA_EXP_MODE=-1`** fixes it; then **`PREFILL_NVFP4=w4a4` gives non-finite logits at position
    44426 -> HTTP 503, 2/2**. `#6575`: **draft acceptance 0.4 % / 19.6 tok/s under the defaults against 76.9 %
    / 62.6 tok/s with `STRATA_SM120_PERF=0`** on a 5090 Laptop W4A8 pack. The 11-21 VOID rule quotes a
    **4-switch** line and is stale by nine switches.
  - **llama.cpp EXPLAINS YESTERDAY'S OWN ANOMALY.** **`#32763`** (merged **2026-11-21T21:27:26Z**) forwards
    `reasoning_effort: none` instead of erasing it; **`#32753`** measured `none -> effort level: 0.9` on build
    12622 and `chat_template_kwargs: {"reasoning_effort": "none"} -> 0`. First tag **`b12624`** (compare:
    `b12624` identical to `afe77e18f`, `b12623` behind 1) - and our Inkling run was **`b12611`**, so *"a small
    budget returns nothing"* has a mechanism and a flag, with **no download**.
  - **A CONTENT FAILURE THAT VOIDS A CLASS OF INKLING ROWS.** **`#32778`**: **b12619 Windows CUDA 13.5, RTX
    4070 SUPER 12 GB, `--n-cpu-moe 12 -ub 512 -b 512 --jinja`** -> prompts **>= 97 rendered tokens give
    all-`?` content, 0/6**, server poisoned until restart, **prefix reuse propagates the corruption while a
    fresh prefix on the same process is clean**; reproduces on pure CPU and on Vulkan; **`--no-op-offload`
    fixes any length, `-ub 16` also avoids it** (blamed on the op-offload path in `#32710`, `-fa on` + `-ncmoe
    8` -> NaN x4). **`#32755`**: `--n-cpu-moe` on the **loop layers 6-17** gives garbage ("GGGG...") at 4-6K
    tokens, correct with `--override-tensor` on non-loop layers only. **`#32744`**: the MoE cache **stores a
    looped layer's experts up to 3x** (15.5k MiB of host buffer reported as 28k), and a dedup branch takes
    **19.2 -> 28.4 tok/s with bit-equal logprobs**; **`#32803`** is the same file's silent-knob rule.
  - **llama.cpp ELSEWHERE: 15 commits / 15 merged PRs / 13 tags `b12619` -> `b12631`, `v1.0.0` still the only
    versioned release.** **`#32641`** stops the GGUF loader making invalid enums from untrusted file data -
    **in no tag yet** (`b12631` behind 5). **`#32669`** applies `.scale` tensors automatically in
    `build_moe_ffn` after **15 earlier one-off NVFP4 scale PRs**. **`#32713`** fixes a `GGML_ASSERT` abort for
    non-causal batches under `--parallel > 1` with the default `n_batch > n_ubatch` - the `/v1/systemone`
    path. **`#32754`** fixes `no_realloc` for `clef` and `vllm-decision2`. New: **`#32804`** an abort at ~79k
    tokens in `binbcast.cu`, **`#32776`** speculative decoding 2.2-2.4x slower on the GDN hybrid family,
    **`#32772`** decoupling KV buffer size from logical context.
  - **ADJACENT, AND IT IS THE UBATCH SIGN WE COULD NOT EXPLAIN.** `freriadoc/Avalon#70` (2026-11-20, RX 7800 XT
    16 GB, Windows, HIP): the README/launcher default `-b 32768 -ub 32768` gives **garbage at 35 tokens and 11
    t/s** while `-ub 16384`/`8192` is correct, and the log is the finding - **`loan plan: 8848 MiB of 7125
    free (largest gap 7125): NO ROOM`**, then a fallback to an ordinary device allocation that Windows lets
    over-allocate. Also **`hip` and `d3dkmt` report free VRAM 1,065 MiB apart in the same line**. That
    reconciles our **`-ub 512` = 54.5 tok/s vs default 2048 = 1.2** with RustingStrata's Qwen3.6 row at `-ub
    2048` = 113 tok/s: **the sign is a function of (compute buffer + weights) against free VRAM**, and a
    startup `NO ROOM` is **VOID before start**. Adjacent: `ROCM/rocm-systems#16035` (`hipMemGetInfo` ignores
    other processes), `ooples/AiDotNet.Tensors#1803` (WDDM pooled reserve), `XuehaiPan/nvitop#242` (per-process
    Windows GPU memory counter).
  - **PACKS: GYRO MOVED A THIRD DAY WITH EVERY WEIGHT BYTE IDENTICAL.** `abef06b8e0` -> **`dc9e8a5702`**
    (2026-11-22T00:08:57Z, 13 files, **412,365,157,338 B**, every per-file size unchanged) on three **card-only**
    commits (`2efe5ef637`, `8c86b88c88`, `dc9e8a5702`, the last *"Gyro-L runs in Strata 0.2.10+"*). `unsloth/
    Inkling-2-Mini-GGUF` `45fd0876` now shows **31 files** and a **`dspark-Inkling-2-Mini-Q8_0.gguf` 402,278,560
    B** drafter we never staged (our 8.50 GiB = IQ2_XXS 8,486,236,352 + mmproj-F16 639,348,160, to the byte).
    The five other tracked packs unchanged by sha **and** `lastModified`.
  - **THE MISSING INSTRUMENT IS PUBLISHED, JUST NOT IN A FORMAT WE CAN RUN.** `ShinMegamiBoson/lookatmyquant`
    (MIT, 462 stars; HN **503 points**, 2026-11-21T18:02Z) gives an Inkling-2-Mini quant ladder on GSM8K(200) +
    **all 164 HumanEval** + 4 VQA + 13 languages, untruncated, `reasoning_effort="none"`: **8.87 GB at 2.72
    bpp = 99.2 % of teacher (GSM8K 96.0 %, HumanEval 90.9 %), 5.38 GB at 1.65 bpp = 89.0 %**, 12.76 GB = 100 %.
    **MLX/Metal only, so no CUDA here** - what transfers is that **our 2.06 bpw pack sits between their 1.65 and
    2.72 rows**, so a 30/30 ten-task battery cannot discriminate inside an 89-99 % band. That is why yesterday's
    "the quantisation costs nothing measurable" was true and uninformative.
  - **[ARX] DID NOT ADVANCE - third read of the same batch:** both listings still dateline **Friday 20 November
    2026**, cs.CL 64+32, cs.LG 119+94, identical to 11-21 (Sunday; no weekend announcements). **[YT]** one
    in-window upload read from captions: `uHNGClxAxe8` (AI Walk, **2026-11-21**, 656 s, 1,009 views, `ja` 105,745
    B after `ja-en` 429) - Strata 0.2.16's engine swap re-narrated, **5090 95 -> 73 tok/s** for the 0.2.17
    default flip, *"the author's table has no RTX 40 12 GB row like the 4070 Ti"*, a **321-question 2026
    professional-exam battery** (cloud 95.8 / 93.6, best open-weight 83.4, **errors mostly domain knowledge
    rather than arithmetic**, no 12 GB model measured), and his verdict that **Inkling 2 Mini at 2 bits under a
    special llama.cpp build is the only 12 GB candidate**. **[RD]** 403 on both JSON hosts with the **189,908-B**
    page, **302** on `old.reddit`, **38 B** from a third-party archive - bodies unread; two 3060 12 GB titles are
    visible through search (**31 tok/s RustingStrata vs 9-10 llama.cpp**; **17.6 GB IQ4_NL, 31 tok/s**) and
    "RustingStrata" is a **separate Rust engine**, its benchmark page running Qwen3.6 `UD-Q2_K_XL` at
    `-ncmoe 12 -ub 2048 -b 2048` = 113 tok/s after 4K. **[HN]** 767 stories, one on-axis.
  - **[REL]** Ollama still **v0.40.17** (one commit in-window; `#19826` asks for the llama.cpp bump for
    `inkling2_loop`, so **no Ollama build can serve this model**; `#19833` 127 GB vs 51 GB is the `ollama ps`
    readout again). ComfyUI still **v0.46.0** (53 items; `#17925` int8 encoder matmuls, `#17837`/`#17911` VBAR
    pins, `#17922` server stops receiving queues). Colibri **v2.1.0** unchanged with **v2.2.0 as a PR**
    (`#2965`); `#2967` shipped the Windows overlapped GGUF reads llama.cpp's `#26014` still has open.
  - **[METHOD]** the arXiv title regex returned **zero** titles again; `yt-dlp` needs **per-video language
    probing** (one upload had **no** zh/en track at all); Reddit's block is **three-surfaced** and complete; and
    the feed's main engine lives at `engine.packages[]` while shape engines are at
    `shape_engines.<shape>.packages[]` - a `.shape == "strata-engine"` filter matches **nothing** and would have
    reported "no Windows engine".
  - **Shortlist, cheapest first**: (1) give every Strata row `route_prior=` + `route_tail_skip=` + hit rate
    (`#6208` bisect, `#6478`); (2) make **`STRATA_SM120_PERF=0`** arm 1 of any 0.2.19 row and quote the
    **13-switch** line (`#6584`, `#6575`); (3) test **`chat_template_kwargs: {"reasoning_effort": "none"}`** on
    `b12611` - one start, no download (`#32763`, `#32753`); (4) add **`--no-op-offload`/`-ub 16`** and the
    loop-layer offload rule to the Inkling VOID block and name the build in our 30/30 row (`#32778`, `#32755`);
    (5) prove or void that row against them (a read + one start); (6) the **402 MB `dspark` drafter** the unsloth
    tree carries (same battery twice); (7) **SQ-10 on 0.2.19**, 10.47 GB, one start at 32K against our llama.cpp
    IQ2_XXS row. **Gated on Kevin**: the 0.2.19/0.1.65 bump (fifth target in six scans) with the two locks as
    readbacks, the SQ-10 download, and a llama.cpp download at **`>= b12624`**.

- **2026-11-23, decisions on the benchmarking work** (`DECISIONS-2026-11-23.md`). It stays in this repo, not in
  tile-lab; licence is **MIT** if published. Raw model replies **and their prompts** are **committed as evidence, uncut** (2026-11-23: disk is cheaper than a
  re-run, and a future reanalysis should not need the generator and its seeds). `python tools/evidence-size.py` reports
  the size; 10 MB is a marker to report, not a cap. The one standing rule: a prompt that contains a personal file is
  redacted before it is committed. The ten-task battery is retired as a ranking suite and kept as the fast smoke
  gate; BBH/GSM8K/the long-context probes are what rank. Backends are OpenAI-compatible and Ollama-native, open to
  more - and **we do now measure with Strata** (*corrected 2026-11-25: this line read "we do not measure with Strata:
  no engine is installed here" until 0.1.66 was installed on 2026-11-24 and measured our own `inkling2_loop` GGUF -
  28.3 tok/s against llama.cpp's 67.4, and its own SQ-10 pack fabricated a year; see `README.md` §0.3-0.4 and
  `MODELS.md`*).

- **2026-11-22, Inkling 2 Mini runs on this box, and its vision works from both CLIs.** `INKLING-2-MINI-2026-11-21.md`
  now carries the whole day: llama.cpp built at `b12611` (`690b87d88`, the `#32704` fix) with the CUDA redist
  archives instead of a 3.56 GB installer that needs elevation; `unsloth` `UD-IQ2_XXS` + `mmproj-F16` pulled at
  `45fd0876` with both sha256s checked (8.50 GiB on D:); **the 1.2 t/s was `llama-cli`'s default ubatch 2048** -
  `-ub 512` gives 54.5 t/s generation at 4K and 27.6 t/s at 32K, where the compute buffer is 3356 MiB on top of a
  7847 MiB model; the projector works and describes the test picture correctly through `llama-cli`; and
  `llama-mtmd-cli`'s `0xC0000409` was **an uncaught 'this custom template is not supported, try using --jinja'**,
  fixed in 29 lines of `tools/mtmd/mtmd-cli.cpp` (unbuffered output + retry with the model's own template), patch
  in `patches/`. Four elevated taskbar pins were created the same day (Terminal, PowerShell, pwsh, WSL).
- **2026-11-22, Inkling 2 Mini's quality pass: 30/30 against qwen3:8b and qwen3:14b at 27/30 each.** Ten mechanical
  tasks, three runs, one scorer, temperature 0, `max_tokens 2048` (`RESULTS-2026-11-22.md`, harness and every raw
  reply in `benchmarks/` and `results/`). The only separating task is the twenty-word summary: Inkling 19-20 words,
  qwen3:8b 23, qwen3:14b 26, every run. So the 2.06 bpw quantisation costs nothing measurable on checkable work,
  which removes the reason to keep it out of the general slot - but it is a **tie with one point**, not a win, and the
  battery deliberately does not measure prose, judgement or context beyond 4K. The pass nearly published 13/30 for
  qwen3:8b: a 640-token budget cut its reasoning, and two scorers were wrong; both are documented, and the published
  rows come from re-scoring the stored replies with the fixed rules.
- **2026-11-22, CUDA 13.5.0 adopted on measurement, not on a version number.** Prompt processing went **35.9 -> 43.6
  t/s at 4K and 34.2 -> 44.5 t/s at 32K** (three passes each, medians, same flags), generation moved inside the noise,
  VRAM 11,567 -> 11,648 MiB, and vision through `llama-cli --mmproj` went 415.5 -> 489.4 t/s prompt. The server runs
  the 13.5 build at 32K; the 12.9 tree stays on disk as the baseline. **Trap: CUDA 13 keeps its runtime DLLs in
  `bin\x64`** - a 13.5 build with only `bin` on PATH dies with no output at all.

- **2026-11-21, scheduled scan: the expert-cache hit rate is the quantity that moved, Ollama's stable release was a
  rename, and the 0.2.17 RAM rule gets numbers.** `NEWS-2026-11-21.md`, written against **`NEWS-2026-11-20.md`**,
  which closed at **2026-11-20T14:30Z**; window **2026-11-20T14:30Z -> 2026-11-21T14:30Z (24.0 h)**, read interval
  **14:30Z -> ~15:0xZ**. This **is** the scheduled run: `%TEMP%\daily-news-scan.log` reads
  `[Sat 11/21/2026  6:30:02.06] daily news scan start`, the previous run closed `verify OK` on the 11-20 file.
  Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**,
  **`ai_bench` untouched**. WSL started once for `yt-dlp` and shut down at the end; `gh` and `curl` on Windows.
  Gates at start: **34.64 GiB free physical of 63.46**, **commit free 35.68 GiB of a 71.96 limit** (27.7 GiB of
  margin above the 8 GiB floor), GPU **2,538 of 12,227 MiB**. Listeners: **`127.0.0.1:11434`** (Ollama, pid 57832)
  and **`127.0.0.1:8006`** (the image track's ComfyUI, pid 25420) - **back after being absent on 11-20**. Nothing
  was ended and no gate was lowered.
  - **THE DAY'S ITEM IS A REGRESSION IN THE ONE QUANTITY THIS LAB ALREADY MEASURES, AND IT IS INSIDE THE BUMP
    TARGET. `#6478`** (2026-11-21T07:06:19Z, open): **two 11 GB Turing cards**, source builds of each engine,
    same config/pack/prompts, **only `exe` swapped**, ABBA order, 4 prompts x 2 rounds: decode **62.9 -> 40.3 ->
    35.3 tok/s** and **expert-cache hit 96.8 % -> 70.2 % -> 64.6 %** for **0.1.52 / 0.1.62 / 0.1.63**. Bisect: 0.1.52
    65.8/96.5 %, **0.1.53 59.5-65.9/95.8-97.4 % clean**, 0.1.62 40.3/70.2 %, 0.1.63 33.5/64.5 % - window
    **0.1.54-0.1.61**. Single-variable arms inside 0.1.63: `STRATA_POOL_DEP=0`, `STRATA_EXPDEC=0`,
    `STRATA_PIN_BY_NEED=0` and dropping the speed projection **all do nothing** (30.7-33.0 tok/s, 62-63 %), while
    **`STRATA_ROUTE_TAIL_SKIP=7` recovers 41.5 tok/s and 72.0 %** - i.e. the route-tail default explains **~8 of
    ~22 tok/s and 7.5 of 32 points**. **A slot count is not a cache**: 11-01's resident ladder and the 11-16 cache
    ladder both varied slots and read the hit rate as a pack property, and every Strata row we hold is 0.1.47.
  - **`#6488`'s SECOND COMMENT PRICES THE FLIP AND EXPLAINS THE 0.2.17 DEFAULT.** RTX 5090 Laptop 24 GiB, UD-Q4_K_XL,
    0.1.63, only `STRATA_ROUTE_TAIL_SKIP` 0 vs 7: **31.6/31.8 cold, 37.2/36.9 warm-256, 34.0 -> 53.0 warm-354** -
    mean **+22 %**, gain **concentrated on warm prefixes (+56 %)**, cold request flat. The engine's own lines give
    the mechanism: **hit 87.8 -> 95.4 %** and **PCIe expert reads 13.2 -> 7.7 %**, with `route tail skip: 60277
    missed experts skipped (65446 entries)`. His caveat is why the default flip is defensible: **`#5225` reports
    `TAIL_SKIP=0` is what stops tool-call argument corruption there**. **So sections 1, 2 and 7 are one variable -
    expert-cache hit rate - moved by the tail skip, by the RAM complement, and by something else in 0.1.63.**
  - **THE 0.2.17 RAM RULE (RECORDED 11-20) NOW HAS NUMBERS, AN INDEPENDENT REPRODUCTION AND AN EXCEPTION.** Release
    body, first-hand: setup keeps **`RAM - 17 - streamed KV`** GiB of experts (was `RAM - 24`) **for UD-Q4_K_XL and
    UD-IQ4_XS only** - **IQ2_XS / IQ3_XXS / IQ3_S / Q2_0 get no budget in either version**, so our `q2_0` pack is
    exempt by name. Per size: **32 GB 8 -> 15, 48 GB 24 -> 31, 64 GB 40 -> 47**, all experts in RAM from 96 GB,
    Strix Halo and the two-card split stay at 24. On a real 64 GiB limit with UD-Q4_K_XL: budget 40 gives SSD read
    **97.7 GB** for a 65K prompt and **57.7 tok/s** with **16.6 GiB free**; budget **47** gives **37.0 GB**,
    **84.2 tok/s** and **9.3 GiB free**, and a later 8 GiB program still ran. **The 9.3 GiB is a gate number: our
    admission floor is 9 GiB free physical, so the new default sits 0.3 GiB above it.** Windows = **free RAM at
    start - 4.25 GiB**, and the release says **not measured on Windows**. `--ram-keep-gib` /
    `STRATA_RAM_KEEP_GIB` win in every mode; "leave 20 %" keeps the old number. **`#6435`** (RX 9070 16 GB, 32 GB
    RAM, Windows, measured after every update) is the reproduction: **0.2.17 defaults 1057 tok/s prompt / 62.2
    decode against 0.2.16's 1524 / 70.7**, and `ROUTE_TAIL_SKIP=1` + `RESIDENT_HEADROOM_GIB=1` gives **1422 /
    84.2**. **The exception, from a second reporter and confirmed by the first: an explicit
    `--resident-budget-gib` avoids the cut entirely** (15.4-17.0 GiB auto becomes 18.3 with an explicit budget) -
    and **every ladder arm of ours declares one**, so the rule should not reach our past rows. Also from that
    thread: **`--prefill 8192` beat `auto` (6,144) by 1,288 -> 1,559 tok/s prompt over 7 starts each**, lendable
    slots **2,200 -> 2,721**.
  - **A -21 % LONG-PROMPT STEP AND ITS OPPOSITE SIGN IN THE SAME FILE.** **`#6489`** (open): one RTX 4090 D sm_89,
    `tools/strata_bench.py`, 3 runs per test, cold 16K (`reused_tokens: 0`): **0.1.45 4,728 / 0.1.55 4,603 /
    0.1.60 3,669 / 0.1.63 3,688** tok/s prompt, **4K flat (2,023-2,089)**, decode **best on 0.1.63 (175.7)**,
    TTFT 3.43-3.54 -> 4.34-4.42 s. Inside 0.1.63 it is **pinned at 3,684-3,692 across `--prefill auto:16384` vs
    `auto:32768`, `--expert-cache auto` vs 6800, and `STRATA_ROUTE_TAIL_SKIP` off/3/7** - so unlike section 1 no
    switch moves it. A second reporter (`udqe`) has **the opposite sign on a two-card 4090 layer split with
    UD-IQ4_XS: 0.1.60 is 21 % faster than 0.1.57**. Not testable on 12 GB.
  - **`sm_120` GETS FOUR NEW ON-BY-DEFAULT SWITCHES AT 0.1.63, AND ONE PACK RETURNS GARBLED TOKENS UNDER THEM.**
    **`#6503`** (2026-11-21T14:10:25Z, 24 min before the window closed): the engine prints `strata: sm_120
    (Blackwell): 4 exact speed switches on by default (STRATA_SM120_PERF=0 ... as does STRATA_DEFAULTS=026): HC_UPMIX
    L2_PF Q80_ROWS1 EXP_MODE`, and **0.1.62 printed no such line**. On `Swift-...-IQ3_S_G8` every completion is
    mixed-script token soup from the first character while **the same prompt on `UD-Q4_K_XL` is clean**, pack
    integrity verified, and `STRATA_GDN_CHUNKED=1`, `Q80_ROWS1=0`, `OLD_Q80_SCALED=1`, `HC_UPMIX=0` (log-confirmed)
    and `EXP_MODE=0` **all fail to fix it**. This is the **second** reason for the `STRATA_SM120_PERF=0` /
    `STRATA_DEFAULTS=026` pair (11-20's `--short-read` text-identity note was the first).
  - **THE FIRST STANDARD-PROTOCOL `Q2_0` ROW ON 12 GB AT THE TARGET ENGINE. `#6498`** (2026-11-21T11:30:33Z): RTX
    3060 12 GB over OCuLink, ~60 GiB RAM, Ubuntu 26.04, driver 595.99.02, engine **0.1.63**, `Q2_0`, thinking
    `xhigh`, **drafting OFF**, GPU Unlock ON: **32K 1,422/49.3, 64K 1,386.9/49.6, 128K 1,308.1/47.8, 262K (260,050
    real tokens) 1,160.3/42.8 tok/s with 224.25 s TTFT and 2/2 recall**. Claimed **8/8 runs, 84/84 requests, 48/48
    sanity, 20/20 long-context, 8/8 recall**; telemetry **72 C, 168.92 W, 10.7 GiB min free RAM**. Our own q2_0
    prefill at 16 GiB resident is **815.6 tok/s** (11-01), so this is **1.8x** - an external comparison row, one
    machine, one run per cell, **not** a benchmark of ours.
  - **TWO PREFIX MECHANISMS, BOTH WITH THE FIX ALREADY IN THE TREE.** **`#6480`** (same report as `#5758`, closed for
    a missing title prefix and **not fixed**): with thinking off the **qwen36 baked chat template** writes an empty
    think block on the first answer then drops it from history, so the next prompt is not the same prefix and
    **reuse is 0** - short turns go **0 -> 36 of 52** after one condition is rewritten, and a ~70k follow-up
    **waited 200-213 s** where a hand-fed prefix reused 14 of 15. **`#6327`** (status update): compaction re-reads
    331K-342K tokens **five times at 19.5-20.1 min each** because the auto conversation budget is **3,840 MiB**
    against a **5,742-6,926 MiB** snapshot at ~340K; with PR `#4338`'s sizing a real `/compact` **reused 282,077 of
    282,474 (99.86 %) in 3.8 s**, and the documented opt-in measures **84,895/84,997 vs 41/80,683** without it.
    **No row of ours declares `--conversation-cache-mib`.**
  - **OLLAMA'S STABLE RELEASE IS A RENAME, SIXTH DATING TRAP.** **`v0.40.17`** is now `prerelease: false` with
    **`created_at 2026-11-21T03:03:47Z`** and **`published_at 2026-11-10T22:25:00Z`** - the timestamp the 11-20 file
    recorded for **`v0.40.17-rc2`**, whose object now **404s**; the body's changelog link is `compare/v0.40.16...
    v0.40.17-rc3`. It ships the **iGPU fixes this lab was carrying**: *"Vulkan now uses mmap for integrated GPUs,
    fixing `Failed to allocate pinned memory`"*, *"On Windows iGPUs, partially offloaded models no longer fail to
    allocate the KV cache"* - and **`#18531` (Intel Iris Xe KV-cache OOM) closed** in the same window. Also: context
    shift no longer reloads the model, disabling thinking maps to the lowest supported level, tool definitions keep
    JSON-schema keywords Ollama does not model. **Inkling 2 Mini** (26B/5.4B, 79.2 % SWE-bench Verified) is
    **Apple-silicon only**, and **`#19817`** reports the Windows GGUF failing with *"unknown architecture
    (inkling2_loop/inkling2)"* the day llama.cpp merged its own support. **7 commits**, four MLX. `#19632` open
    **day 13**.
  - **llama.cpp: 38 commits, 38 merged PRs, 16 tags (`b12577` -> `b12606`)**, `v1.0.0` still the only versioned
    release. **`#30846`** (merged 2026-11-21T14:16:40Z) changes the **memory access pattern of
    `ggml_compute_forward_mul_mat_one_chunk`** - the **CPU dense matmul every `--cpu-moe` arm of ours runs through**
    - spreading the weight loads so the prefetcher sees two streams: **+23 % at 2 threads, +14.3 % at 16, +2.6 % at
    64 on a Grace CPU**, with the vendor's own qualifier *"provided that memory bandwidth is not a bottleneck"*
    (this lab measures 60-70 % of achievable bandwidth, so expect the small end). Also **`#32698`** (CUDA `fastdiv`
    UB -> host-side abort), **`#32519`** (QSA per-ubatch scoring - the 11-01 batch-invariance axis), **`#32466`**
    (Vulkan FA coopmat1 unroll for an **AMD Windows driver bug**), **`#32694`/`#32704`** (Inkling 2 Mini, and the
    looped variant sharing slots). **`b12569...b12606` is ahead 37 / behind 0**, so the 11-20 gate is contained.
  - **COMFYUI: STILL NO RELEASE, TWO BACKPORT PRS AND BOTH TAGS 404, AND THE CAST-BUFFER DEFECT NOW HAS A SIZE.**
    `v0.46.0` (11-18) still newest; **`v0.46.2` and `v0.46.3` both 404 as release objects** while **`#17886`** is a
    closed backport PR and **`#17890`** an open one. **`#17902`** (fix PR `#17901`): with Dynamic VRAM and async
    offload **each offload stream grows its own cast buffer**, and `cast_modules_with_vbar`'s guard compares against
    a local `cast_buffer` that **is always `None` when the guard runs**, so it takes the next stream on every cast
    of the largest weight. Measured on Windows 11, 16 GB, aimdo 0.6, Gemma 4 12B: the **1,920 MiB** tied embedding
    is cast for every token's logits and **both streams held a 1,920 MiB buffer** taken out of the resident
    weights. Third cast-buffer/VBAR item this month; first with a **per-stream size**.
  - **ADJACENT, AND THE FIRST IS THE SAME CLASS AS OUR OWN WSL MEMORY CAP.** **`FlashML-org/FreeToken #938`**
    (2026-11-20T19:10Z): with `--moe-cpu-threads` unset the CPU MoE pool takes one spinning thread per **visible**
    core, so a **cgroup `cpu.max` of 15.36 on 128 visible CPUs** started **63 pinned spinning threads** and decode
    ran **31.2/34.5 tok/s**; sized to the quota (11 workers) the same server read **158.2/180.9** - **5x**, on
    `Qwen3.6-35B-A3B-NVFP4`, i.e. our model shape. **Second engine in one day with the cgroup-accounting class**
    (Strata 0.2.17 also fixes two cgroup bugs: a v1+v2 double line losing the whole RAM budget - *"0 of 10 starts
    after the fix"* - and a v1 file cache counted as used, *"only 0.1 GiB of RAM is free"*: **512-token prompt
    1,323 -> 842 ms, 1,000 tokens 1,202 -> 713 ms, BASE-05 27/27 identical**). Our WSL runs `memory=8GB`, which is
    exactly this shape. **`turboderp-org/exllamav3 #602`**: `cpu_moe_split_experts` **also splits the embedded MTP
    head** (`mtp.layers.0.mlp`) to CPU, which runs on every draft step - the same "the cache/draft must not inherit
    the target's MoE setting" defect as llama.cpp's `#31497` (11-01), fifth engine. **`flashinfer-ai/flashinfer
    #8831`**: the trtllm-gen MoE finalize **splits the topK reduction across thread groups for any batch under 74
    tokens** with `4 < topK <= 64`, so **the output depends on batch size** - batch-invariance in the MoE path, the
    class `#31504` fixed in llama.cpp on 11-01. **`mw00/project-maya #924`** (9 comments): Windows + AMD GLM start
    fails when the auto RAM tier lands near the pin.
  - **[HFR] THE GYRO PACK MOVED 11 MINUTES AFTER THE LAST SCAN CLOSED, WITH EVERY SIZE IDENTICAL.** `8efdc41d09` ->
    **`abef06b8e0`** (2026-11-20T14:41:25Z), commit **`Update README.md`**, 13 files, **412.37 GB**, and every file
    matches the 11-17/18 record (L 108.32, L-noPLE 53.92, M 91.97, M-noPLE 37.57, S 58.49, S-noPLE 29.69, PLE
    28.81, mmproj 0.90, mtp 2.70 GB). **A size check cannot see this move** - the case the sha + `lastModified` rule
    exists for. The other eight tracked packs unchanged. **100 repos created in 13 hours** (page cap). Sized and on
    our axes: **`nokkela-ai/Qwen3.8-Flash-Next-GSQ-RCO-GGUF`** (2026-11-21T11:20:15Z, apache-2.0) is a **mirror of
    our pack family** - Q2_0 **35.04 + 26.82 GiB** (61.86 GiB = the 66.4 GB we staged), IQ2_XS/IQ3_XXS/IQ3_S the
    same shape - shipping **per-quant plots of aime25 / gpqa / lcb / task-average and prefill throughput VS bit
    width**, the first published quality curves for this quant family; and
    **`MuXodious/Instella-MoE-16B-A3B-Think-SOMPOA-heresy-GGUF`** (12:21Z, `other`) with **Q4_K_M at 9.75 GiB**,
    which **fits entirely in 12 GB** - the only admissible new candidate today. Rejected on the memory rule:
    `zephel01/Hy4-flash-32G96G` at **87.28 GiB**. **`robcowart/Inkling-2-Mini-GGUF` is an empty repo** (and
    `askthesultans/` has a second one) - recorded so an empty repo cannot become a fact.
  - **[ARX] DID NOT ADVANCE - weekend.** Both listings still dateline **Friday 20 November 2026**: cs.CL **64 new /
    32 cross / 65 replacements** (161 titles), cs.LG **119 / 94 / 146** (359) - identical to the 11-20 counts, third
    consecutive read of the same batch - and the **API watermark is unchanged at 2026-11-19T18:57:25Z**. 23 of 161
    cs.CL and 53 of 359 cs.LG titles matched our axes. Read: **`2611.25813`** (MTP drafting with **target-activation
    injection** and **zero-copy KV-cache cross-attention to bypass prefill**, i.e. the architectural answer to the
    +31.2 %/-7.3 % tax we measured on 10-08); **`2611.17108` LazyWeights** (**Huffman-codes GGUF K-/I-quant codes
    losslessly in interleaved lanes**, decodes between DRAM and L2 so **kernels run unchanged**, **5.7-31.4 %
    smaller than the best GGUF format** at 1 % / 3.5 % perplexity - our **0.527 GiB per token** attacked at the
    encoding layer); and **`2611.23035` is now v2** with the numbers the 11-18 file already recorded - **cite 11-18,
    nothing new**.
  - **[YT] FIVE UPLOADS IN WINDOW, ONE READABLE, AND IT CROSS-CHECKS THE RELEASE TABLE.** Discovery: 5 searches, 38
    candidates, 10 dated. `-42Rg6hYz4U` (カピバラAIニュース速報, **2026-11-20**, 397 s, 2,289 views, `ja-orig.vtt`
    **58,957 B** after **`en` 429'd**) narrates 0.2.17: route tail skip off with **73.4 vs 94.5 tok/s (1.29x)** on an
    RTX 5090; the RAM rule as *"24 GB aside, now 17 GB"* with the **64 GB** table **40 -> 47**, **97.7 -> 37 GB**,
    **57.7 -> 84.2 tok/s**; Windows **free minus 4.25 GB, "not measured"**; and RTX 50 **64-token input 403 ms ->
    175 ms** with the setting on by default for cards **16 GB or less**, **1.02-1.23x** on a 5060 Ti and the warning
    **"the answer will not be exactly the same"**. **Labels: second-hand, a re-narration of the release notes** - so
    it confirms section 2's table rather than adding a measurement. The **403 -> 175 ms first-token** figure is the
    one axis not in the 11-20 file. Not read, named: `zH9RI_VQrUQ` (11-21, 734 s, JP), `9--EAfyqlrY` (11-21, 507 s,
    "Loculus Core vs llama.cpp vs Strata" - a third engine name, unverified), `_mh2mRpd4H0` (11-20, 1,369 s, ZH),
    and **`1a1FA8aTpis`** (11-21, 605 s, SimplyExplain, "Inkling 2 Mini thinks 3x per word - so why is it slower" -
    the most on-axis and the one whose **every** caption track 429'd).
  - **[HN] 910 stories, 20 title matches, nothing measured.** The on-axis one is a **second GPU tuner**:
    **"Show HN: Find and serve fast LLM config for your GPU"** (2026-11-21T01:40:35Z, 2 points,
    `github.com/Aagam-Bothara/rigtune`, **0 comments, unread**) - a comparator to read, never a source of numbers.
    Also recorded: Intel's Linux 7.5 multi-GPU VRAM management change, a **"0 % KV cache"** audit of a production
    service (section 1's quantity elsewhere, unread), and **TensorLean** (PTX-level kernel verification).
  - **[RD] 403 with the 189,908-byte block page** on `new.json` and **1,522 B** on both the RSS and
    `api.reddit.com` - **twenty-fifth failure in twenty-eight days**, last success **2026-10-25**. No Reddit item.
  - **[METHOD], seven faults, five repeats.** `gh search issues --json comments` **fails** - the field is
    `commentsCount`. **The arXiv id join failed again and this time it lied**: the `href="/abs/..."` regex returned
    **0 ids** and `zip(ids, titles)` therefore iterated zero times, printing *"keyword-matched titles: 0"* on a page
    carrying **23** - fourth instance of that fault and the first producing a false negative. The `Title:` descriptor
    sits **inside** `list-title`, so it must be stripped before trimming. `gh search issues` needs the qualifier in
    the query string, not `--qualifier`. `yt-dlp` needs the language declared (`en` 429s on Japanese channels;
    `ja-orig` served), and **all four tracks 429'd** on the second video. `--flat-playlist` gives `NA` for
    `upload_date`; `--skip-download --print` resolves per video. And the HN `numericFilters` epoch was wrong
    (`1732033000`) before it was converted properly (**1795185000 -> 1795271400**).
  - **Shortlist, cheapest first**: (1) make the **expert-cache hit rate** a mandatory readback beside the slot
    count and treat a hit-rate step as a version effect (`#6478` + `#6488`); (2) add the **RAM-headroom pair** and
    record the vendor's **9.3 GiB free of 64** against our 9 GiB floor, noting that an explicit
    `--resident-budget-gib` neutralises the change; (3) **price `STRATA_ROUTE_TAIL_SKIP`** (+22 % mean, +56 % warm,
    cold flat) against `#5225`'s tool-call corruption; (4) make the **four `sm_120` switches** a VOID trigger and
    quote the start-up line; (5) the **append/compaction budget** with `#6327`'s **3,840 vs 5,742-6,926 MiB**
    arithmetic; (6) **`--prefill 8192` vs `auto`** on our own pack (2 starts, ~20 min); (7) **llama.cpp at
    `>= b12606`** for `#30846`'s CPU matmul (gated download). Items 1-5 are edits; nothing was started, no engine
    was run, and no gate was touched.
  - **Gated on Kevin**: the **Strata bump, still 0.2.17 / 0.1.63 / 0.1.63** and now a **risk** rather than a
    formality (`#6478`'s hit-rate fall, `#6489`'s -21 % 16K step, `#6503`'s four Blackwell switches - the bump row
    needs a **0.1.47 control arm**); a **llama.cpp download at `>= b12606`**; the **display-to-iGPU cable change**
    (now with `#6435`'s measured **~7 % prompt / ~11 % decode** cost for rendering on the same card); the **Gyro-S
    route** (pin **`abef06b8e0`**); the **ComfyUI image pair** (now `#17902`, 1,920 MiB x 2 streams); the **DeepSeek
    IQ2_XXS download** (route 0.2.13 or a fork, since 0.2.14 removed DeepSeek); a **Colibri `dev` probe** (day 21,
    `#2948`'s release PR open); the **`STRATA_OWN_CPU_QUANT` build decision**; and the candidate tests.

- **2026-11-20, scheduled scan: Strata ships 0.2.17 and turns off three of its own defaults, llama.cpp closes the
  crash we voided yesterday, and Microsoft puts RDMA over USB4 in front of local models on Windows.**
  `NEWS-2026-11-20.md`, written against **`NEWS-2026-11-19.md`**, which closed at **2026-11-19T14:30Z**; window
  **2026-11-19T14:30Z -> 2026-11-20T14:30Z (24.0 h)**, read interval **14:30Z -> ~15:5xZ**. This **is** the
  scheduled run: `%TEMP%\daily-news-scan.log` reads `[Fri 11/20/2026  6:30:02.06] daily news scan start`, the
  previous run closed `verify OK` on the 11-19 file. Reading only - nothing downloaded as a model or installed,
  **no engine started, no inference, no benchmark**, **`ai_bench` untouched**. WSL started once for `yt-dlp`
  and shut down at the end; `gh` and `curl` ran on Windows. Gates at start: **39.34 GiB free physical of
  63.46**, **commit free 43.59 GiB of a 71.96 limit** (35.6 GiB of margin above the 8 GiB floor - the loosest in
  a week, against 2.15 on 11-19 and 1.4 on 11-18), GPU **1,791 of 12,227 MiB**. **The image track's ComfyUI
  server on 8006 is gone**; the only listener is Ollama on 11434 (pid 57832). Nothing ended, no gate lowered.
  - **THE BUMP TARGET MOVED A THIRD TIME IN FOUR SCANS.** Strata **`v0.2.17`** published
    **2026-11-20T08:24:35Z**, **34 assets, 6,669,442,268 B**, feed **`sequence 129`, `generated_at
    2026-11-20T06:41:28Z`** (read from the release's own asset; generated **1 h 43 min before** publication, the
    11-19 shape again), `control 0.1.63`, and **engines 0.1.63 on every platform**. Target is now **app 0.2.17 /
    engine 0.1.63 / Control 0.1.63**. Windows CUDA 13 asset **487,577,860 B** - **+124,959 B** on 0.1.62's
    487,452,901, i.e. a patch on a body that had just shrunk 15.7 % - `installed_bytes` **702,506,227**, build id
    **`01d81206d420+cuda13.0`**, archs **`sm_75, sm_86, sm_89, sm_120, compute_120`**, min driver **580.65**.
  - **THREE DEFAULTS THAT TOUCHED OUR ARMS TURNED OFF, AND ONE OF THEM CHANGES TEXT ON OUR CARD.**
    (a) **`STRATA_ROUTE_TAIL_SKIP` is now Off by default** - *"people reported quality loss"* - and Control writes
    `=0` for every start unless set, so **the 11-16 field becomes a readback, not a declaration**. The price of Off
    is named: one 12 GB-class card **39.2 -> 35.5 tok/s**, an RTX 5090 **94.5 On against 73.4 Off**.
    (b) **`--short-read` 64 -> 16 on cc 12.0, and the vendor's own identity gate names our card as the exception:**
    RTX 5070 **10 of 10 prompts identical with `--short-read 64`, 8 of 10 at the defaults**. So **no text-identity
    claim crosses 0.1.60 -> 0.1.63 on our card without that flag** (`STRATA_SM120_PERF=0` is the other back-out).
    (c) **`STRATA_ADAPT_FETCH=2` is on by default for cc 12.x single cards of 16 GB or less** - 5060 Ti 16 GB
    decode **1.02-1.23x** by request kind, 9 of 48 rounds bit-identical - **but it runs only in arena mode; in
    `--resident-budget-gib` mode the engine does not use it and says so at startup**, and every resident-ladder and
    chunk-ladder arm of ours declares that mode. (d) **Setup keeps `RAM - 17` not `RAM - 24`**, and the rule names
    UD-Q4_K_XL / UD-IQ4_XS only - **`Q2_0` is explicitly exempt**, so our pack is untouched.
  - **TWO RULES OF OURS THIS RELEASE RETIRES, AND BOTH AT 0.1.63 ONLY.** The **`--expert-cache` two-chunk abort** is
    fixed - *"the first prompt over two chunks (17K tokens, `--expert-cache 1500`) ended the engine with exit -6
    on 0.1.62; it is answered now (#5104, #5354, #5966, #6018, #6134)"* - which is exactly the VOID-before-start
    rule added on 11-17. **Q4_K down experts load (#5595, 0 failures of `native_grouped_parity` after a stop
    before)**, closing the 10-22 refusal from #3699. Also on our list: **#6092** finds a display-attached NVIDIA
    card when `nvidia-smi` says `display_active Disabled` (the display-move prerequisite), **#5819/#5940/#6278**
    `strata launch` key latency **174-672 -> 67-83 ms**, and one line names our card: the per-start free-VRAM
    warning now fires only below the safe figure and after a 64 MiB drop, *"on an RTX 5070 it said so on every
    start"*. **The Coder pin moved (#3445)** to the 2026-10-19 build, revision **`bba88856f8c3`**, shard 1 of
    **29,608,446,496 B with a new SHA-256 and an unchanged header** - while the repo's head is `54229d38d5`
    (2026-11-02), so **a fresh fetch is not the pin and a size check cannot see the change**.
  - **THE DAY'S SHARPEST ITEM IS A THING WE CANNOT TEST, AND ITS OWN TEXT NAMES OUR CARD AS EXCLUDED.**
    **`#6406`** (2026-11-20T14:17:01Z) unlocks the wide DFlash2 window for desktop Blackwell: **`--spec 8` instead
    of 6** on cc 12.0 cards of **>= 15 GB**, for **+11.3 MiB**, measured on an RTX 5080 16 GB as **230.4 vs 122.3
    tok/s (+89 %)** on an 8K code review, **+10.5 %** on real 5K prompts, acceptance **81.6 % (307/376)**, greedy
    identity 100 %. Its limits clause: *"Cards under 15 GB (such as **RTX 5070 12 GB**) ... intentionally remain
    capped at 6."* The reachable question is therefore **not the +89 % but whether `--draft-cap` exists in the
    CLI**, which the proposal implies by saying it is *"not exposed in the GUI"*.
  - **THE CHUNK LEVER NOW HAS NUMBERS ON EXACTLY 12 GB.** **`#6403`**: `--prefill auto` settles on **7,936** where
    `--prefill 16384` is clamped to **8,192 and ends with more slots (2,581 against 2,432)**; a 16K prompt then
    reads in three pieces instead of two. Fresh uncached prompt read: 16K **2,991 -> 3,474 (+16 %)**, 32K
    **+11 %**, 64K **+6 %**, 100K flat; on `standard-v1` prompt-16k **2,709 -> 3,517 (+30 %)** with short decode
    **85.4 -> 83.0**. Our arms declare a fixed **`--prefill 2048`** for the auto-abort reason, so this asks whether
    the fixed chunk now costs a third of the 12 GB prompt rate.
  - **APPEND-COST EVIDENCE GOT ITS FIRST BISECT, AND IT IS IN THE HOST LAYER.** **`#6380`/`#6379`**: a second
    request with an identical 16K prefix is **fully re-prefilled on one GPU since Terminal 0.2.11** -
    `0 reused + 16264 read in 6305 ms` against 0.2.10's `156648 reused + 27 read` and a 0.57 s turn. The bisect
    holds the engine fixed: 0.2.10/0.1.56 works, 0.2.16/0.1.56 broken, 0.1.57-0.1.63 broken, **0.2.17/0.1.63 broken
    (7.2 s)**, and **two GPUs on a layer split WORKS (0.89 s)**. Ruled out with numbers: the saved preset,
    `--kv-resident`, `STRATA_ROUTE_TAIL_SKIP=0`, mmap-experts, parked=2-4 with `evictions=0`, the SSD tier. **Every
    arm this lab runs is one card, so a row reporting near-zero `reused` may be measuring a cache that is never
    consulted, not the engine's chunk rule.**
  - **llama.cpp: 34 commits, 34 PRs, 35 tags (`b12503` -> `b12576`), and `b12569` is the first tag carrying three
    merges at once.** **`#32636`** (2026-11-20T08:13:01Z) *"reserve graph nodes for the MoE cache"* **fixes
    `#32584` - the exact VOID pairing this lab recorded on 11-19** - and the mechanism is a **graph-node budget,
    not memory**: cohere2moe's default `8*n_tensors` gives **3,544** for 443 tensors / 49 layers, while
    **q8_0 KV + MoE cache measures 3,777 (> 3,544, abort)** and adding cpu-share 0.5 reaches 4,113. **`#31345`**
    keeps `MUL_MAT_ID` precision in the per-expert fallback: `dst_slice.op` was `GGML_OP_NONE`, so the requested
    precision was dropped and **IQ1_M with BF16/F32 read `inf` on master, finite with the fix**, full
    `test-backend-ops` **20,274/20,274**. **`#32505`** adds duplicate expert IDs on CUDA and deletes the non-mmid
    MMF kernel as "fundamentally broken", with the mmid delta "a few percent". Verified by `compare`:
    `4c4a0f0a42...b12569` is **identical**, so **the build gate moves `>= b12540` -> `>= b12569`**. Also merged:
    `#30207` chunked GATED_DELTA_NET on Vulkan, `#32660` GDN `supports_op`, `#32657` `ffn_gate_up_exps` scales.
  - **A NEW WINDOWS/WDDM HANG WITNESS IN A HYBRID FAMILY, FROM ANOTHER ENGINE.** vLLM **`#68964`** (2026-11-20T13:38:53Z):
    RTX 3090, Windows, **WDDM (no TCC on GeForce)**, driver 591.74, a **Qwen3.5 GDN hybrid** - the engine core hangs
    **~1 per 15 h**, **3 occurrences**, the main thread blocked *inside a CUDA driver call* on the GDN triton launch
    path, at `cuModuleLoadData`-style load **5 min after boot** and at **`cuLaunchKernel` after 15.4 h**. Forensics:
    **100 % util, 1-2 % memory bandwidth, 208-210 W** - a compute loop with no memory traffic, invisible to every
    free-VRAM and commit gate we have. Second-engine confirmation of the 11-18 `basalt #261` class, on the same OS
    and the same GDN family our `qwen35moe`/`qwen4exp` packs use.
  - **MICROSOFT PUT RDMA OVER USB4 IN FRONT OF LOCAL MODELS ON WINDOWS, AND IT IS A SECOND-MACHINE AXIS.**
    [HN] 2026-11-19T18:27Z, blog dated **Nov 19, 2026** (updated same day, "Version 2.0"): a developer preview that
    links 2+ USB4 PCs and runs one model across their **combined memory and GPU compute** over **NetworkDirect** in
    software on the USB4 host router's DMA rings - *"no RDMA network adapter, no switch, no third-party driver"*.
    Round-trip for small messages **28-50 µs**, *"roughly 4x lower than Ethernet (UDP) over the same USB4 link"*,
    flat from 40 to 80 Gbps. Partner rows: **3x Ryzen AI Max+ 395 (128 GB unified each), Qwen3-235B-A22B Q4_K_M,
    21.98 tok/s decode / 117.98 prompt** (AMD; ~18.5 in Microsoft's lab); **3-4x Core Ultra Series 3 (64 GB),
    GPT-OSS-120B, 49.4 / 54.2 tok/s at 1K with TTFT 1.1 / 1.2 s**. **The code is open today (a llama.cpp fork whose
    RPC backend runs over NetworkDirect, plus the provider), the Windows build is not**, and enabling it needs
    `EnableInterDomainRdma=1` + **`bcdedit /set testsigning on`, which requires Secure Boot off**. **Applies here:
    no** - one PC, build 26300 is not an Insider build, the firmware change is Kevin's call, and our experts already
    fit the host. It is the first credible Windows answer to "the model fits no single box", which the lab has
    priced only as a 231-248 GB download.
  - **THE REST, ONE LINE EACH.** **ComfyUI no release** (v0.46.0, 11-18; 62 items, all PRs) with `#17848` text-encoder
    VRAM reservation, `#17837` VBAR pin release on partial cast failure, `#17853` bf16 encoders on RDNA3+, and
    **`#17784` a `repetition_penalty=0` hang (divide-by-zero -> NaN -> multinomial spin)** - a job that never
    returns, which passes both our 0.5 GiB floor and any PNG-hash check. **Ollama no release** (v0.40.16, 11-09;
    `#19632` still an **open PR on day 12**, so never quote `ollama ps` alone; `#19791` adds incomplete-stream
    reporting; `#19680` still open). **Colibri no release, day 20**, but the 11-19 cgroup thread-team item
    **closed on `dev`** (`#2915`, `#2923` - *"a near tie in the trunk probe goes to the card"*), and `#2921` prices
    a **10x** engine gap on one Mac (OLMoE 13-14 tok/s CPU against 145 on Ollama Metal). **`/v1/models` publishes
    the context and no output cap (`#6402`)** - a client guesses 32,000 against a real 32,768, and 1,024 before the
    context fields existed, which is this lab's 2026-10-08 reply-cap class seen from the client side.
  - **[HFR] all nine tracked packs unchanged by sha AND `lastModified`**; **100+ GGUF repos created** (page cap,
    fourth such day this month). Sized leads, none recommended: **`mradermacher/CalibForge-35B-A3B-v2-i1-GGUF`**
    (2026-11-20T13:39Z, 8 files, 79.0 GB: **Q4_K_S 18.52 GiB**, Q2_K 12.05, licence undeclared) and
    **`mradermacher/Phai-A1-35B-1M-i1-GGUF`** (12:33Z, apache-2.0, 15 files: Q4_K_M **19.71**, IQ4_XS 17.44; a 35B
    claiming **1M** context); **`xiaotian1171/glm53-flash-abliterated-GGUF`** is single-file **87.47 GiB** and is
    rejected on the memory rule alone. **`prithivMLmods/Domyn-Edge-SFT-GGUF`** pairs with llama.cpp's new
    **Domyn Edge 4B** (`#32559`).
  - **[ARX] advanced to Friday 20 November: cs.CL 64 new (+32 cross, 65 replacements), cs.LG 119 (+94, 146)**, while
    the **export API still lags one batch day** (newest `2026-11-19T18:57:25Z`), so the listing decides "did it
    advance" and the API "what is newest". Five kept: **NariQ** (sub-3-bit for **long-horizon agentic** tasks),
    **Tetra** (serving at **2.7 bits/parameter**), **Characterizing High Bandwidth Flash** (the storage tier as a
    measured axis), **TriAxialKV** (extreme low-precision KV for agentic inference), **STEPQuant** (delta-rule
    recurrent-state quantisation - our hybrid family's `ssm_*`).
  - **[YT] no in-window upload on our axes.** 7 queries, 42 candidates, 26 dated; `Strata engine 0.2.17` returned
    nothing at all in its first six hours. The two dated in-window uploads carry no recipe: a PodEcho TV news
    briefing whose auto-captions are too garbled to name an engine (`Strata`, `llama.cpp`, `Ollama`, `MoE`, `VRAM`,
    `offload` appear **zero** times in 30,342 chars) and a 3090 model comparison with no quant, context or flags
    whose only transferable line is *"a quant that leaves enough room for the context you need"* [00:05:39].
    **`en` and `en-orig` were both present and byte-identical for both videos** - the 429 pattern of 11-17/18/19
    inverts, so retrying is the rule. Best unmined candidate: **`j-VqPVjztJE`** (Kai, 2026-11-15) *"Every Uncensored
    Local AI Model (8GB to 32GB VRAM)"*, on Kevin's uncensored-first axis and **covered by no scan yet**.
  - **[RD] 403 with the 189,908-byte block page** - byte-identical to 11-18/11-19, twenty-fourth failure in
    twenty-seven days, last success **2026-10-25**. **[HN] `nbHits` 1,609** in the window (1,000 returned),
    13 title matches, which is where the RDMA item came from.
  - **[METHOD], six faults, five repeats.** The PowerShell `$`-stripping failure recurred **sixth** time despite
    three files writing it down - the argument for a wrapper script over another note. The `/tmp` redirect wrote to
    `%TEMP%` while an in-process `grep` read `/tmp`, so two arXiv fetches read as zero while reporting 524,567 bytes
    (**third** instance). arXiv's count markup is **`showing 64 of 64 entries`**, not `New submissions (N)`, and a
    scan trusting the old pattern would have called an advance a non-advance. The 11-19 title regex
    (`Title:</span>...`) returned **zero** on pages carrying 161 and 359 titles where tag-stripping returns all
    520. `gh search` **did** apply `updated:>=` this time (contradicting 11-14b) but its precision is still
    unusable - the one good adjacent item arrived because `WDDM` is an unusual token. And my first HN query used the
    **1970** epoch, so "1,000 stories in window" was a page cap; `nbHits` is the real figure.
  - **Shortlist, cheapest first**: (1) rewrite the bump declaration to **0.2.17 / 0.1.63 / 0.1.63** with the four
    changed defaults as readbacks; (2) add **`--short-read`** to the text-identity block and **retire the
    `expert_count` VOID at 0.1.63 only**; (3) make **`reused`** mandatory on every append row, because the host
    layer returns 0 on one GPU since 0.2.11; (4) the **`--prefill` chunk on 12 GB** (`#6403`) with the clamp line
    and slot count read back - two starts, ~20 min, needs the bump; (5) **llama.cpp `>= b12569`** for `#32636` +
    `#31345` + `#32505`; (6) **`--draft-cap`** on a 12 GB cc 12.0 card; (7) **`/v1/models`** and our reply cap.
    Items 1-3 are edits; 4 two starts; 5 a gated download; 7 a read. **Nothing was started, no engine was run, and
    no gate was touched.**
  - **Gated on Kevin**: the **Strata 0.2.17 / engine 0.1.63 / Control 0.1.63** bump (third target in four scans);
    a **llama.cpp download at `>= b12569`**; the **display-to-iGPU cable change** (now partly pre-answered by
    `#6092`); the **Gyro-S Strata route**; the **ComfyUI image pair** (now also for `#17784`); the **DeepSeek
    IQ2_XXS download** (route still 0.2.13 or a fork, since 0.2.14 removed DeepSeek); a **Colibri `dev` probe**
    (day 20; the cgroup fix is merged but unreleased); a **`STRATA_OWN_CPU_QUANT` build decision** (`#6111`: ~4 %
    slower than ggml-cpu on an AVX2 pool); and the candidate tests.

- **2026-11-19, scheduled scan: Strata ships an engine with no ggml and no llama.cpp kernels, it loses 10-20 % of
  decode on two cards and 4-6x of prefill on one, and ComfyUI hands us both image-determinism fixes in one release.**
  `NEWS-2026-11-19.md`, written against **`NEWS-2026-11-18.md`**, which closed at **2026-11-18T14:30Z**; window
  **2026-11-18T14:30Z -> 2026-11-19T14:30Z (24.0 h)**, read interval **14:30Z -> ~15:2xZ**. This **is** the scheduled
  run: `%TEMP%\daily-news-scan.log` reads `[Thu 11/19/2026  6:30:01.36] daily news scan start`, the start marker was
  written **Nov 19 06:30**, and the previous run closed `[Wed 11/18/2026  6:41:16.87] exit 0` + `verify OK`. Reading
  only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**, **`ai_bench`
  untouched**. WSL started once for `yt-dlp` (gh/curl ran on Windows; both are on PATH) and shut down at the end.
  Gates at start: **29.9 GiB free physical of 63.46**, **commit free 10.15 GiB of a 73.98 GiB limit** (2.15 GiB above
  the 8 GiB floor, looser than yesterday's 1.4), GPU **1,955 of 12,227 MiB**. Holders read: **`127.0.0.1:8006`
  pid 1231376** (the image track's ComfyUI server) and **`127.0.0.1:11434` pid 1168156** (Ollama). Nothing was ended
  and no gate was lowered.
  - **THE BUMP TARGET MOVED AND THE ENGINE CHANGED CODEBASE.** Strata **`v0.2.16`** published
    **2026-11-18T21:57:34Z**, 37 assets, **8,083,923,794 B**, feed **`sequence 128` `generated_at
    2026-11-18T21:25:32Z`** (read from the asset), `app 0.2.16`, `control 0.1.62`, and **every engine 0.1.62** -
    there is no 0.1.61, because Control and the engines share one number from here. Target is now **app 0.2.16 /
    engine 0.1.62 / Control 0.1.62**, with the **DeepSeek engine pinned at 0.1.59 on the 0.2.13 release**. The
    Windows CUDA 13 asset is **487,452,901 B** against **577,971,407** at 0.1.60, i.e. **-90,518,506 B (-15.7 %)**
    [arithmetic on the two bodies] - what "no ggml and no llama.cpp matrix kernels" looks like in a binary, with the
    picture reader going **53,864,888 -> 807,976 B**.
  - **THE VENDOR'S OWN IDENTITY GATE EXCLUDES OUR CARD CLASS, AND NAMES IT.** Ten prompts gave the same tokens on
    RTX PRO 5000 9/9, P100 10/10, R9700 10/10, A750 9/9, M5 Max 10/10, Strix Halo 9/9 text - and *"the **Windows
    CUDA 12** engine on an **RTX 5070** (2 of 10 answers differ, because it now has native code for that card)"*. So
    **no text-identity claim crosses 0.1.60 -> 0.1.62 on a 5070 asset**, and 0.2.15 shipped a real correctness bug on
    Apple silicon (`#4141`: **160 of 640 columns** computed in some layers with UD-Q4_K_XL, KL 0.303 -> 0.0068) that
    read fluently and was found only by forcing an M5 Max onto the older kernels.
  - **TWO INDEPENDENT 0.1.62 DECODE REGRESSIONS, AND THE 12 GB ONE IS NOW 2/2.** **`#6279`** (2026-11-19T11:39:59Z):
    RTX 4090 Windows `cuda13`, UD-IQ4_XS-v31, `standard-v1` medians **81.6 / 78.0 / 87.8 -> 71.8-72.9 / 72.8-73.1 /
    68.7-74.7** (short/4k/16k), prompt **flat**, acceptance **75-80 %**, sanity 12/12, and his own caveat that the
    0.1.60 16k arm was a single run spanning 72-93. **`#6208`** got its first outside reproduction (`notfence`,
    2026-11-19T14:24:05Z, **RTX 4070**): 0.2.13.1 **50-100 tok/s** with ~**1,500** experts in VRAM against 0.2.16
    **40-75** with ~**1,400** - the same shape as the 3060 report, on a third card, **surviving into 0.1.62**.
  - **THE PREFILL REPORT IS OUR CONFIGURATION BUT DOES NOT REPRODUCE, AND THE DIFFERENCE IS NAMED.**
    **`#6248`** (2026-11-19T03:21:20Z): RTX 3090 Ti, 128 GB, i9-10850K, UD-Q4_K_XL, int8 KV, `--prefill auto:32768`,
    **`--expert-profile` + the `--adapt-*` battery**, only the engine changing - **8.8k 6.6-6.8 s -> 25.9-26.9 s**,
    **58.5k ~25.5 s -> 161.9/162.0 s**, *"pinned at ~330 tok/s, linear in prompt size"*, decode **42.7** and
    conversation reuse (173k continuation TTFT **3.0 s**) untouched. **`Tsury`** (09:08:36Z) on an RTX 5090 Laptop
    SM120, NVFP4 with RAM-offloaded experts, sees **the opposite**: 61.6k **21.6-22.0 -> 20.0-20.1 s**, 144.5k
    **49.0-49.4 -> 45.2-45.3 s**. So "RAM-offloaded MoE" is not the separating variable; the profile battery is the
    declared difference on one side.
  - **THE APPEND RE-READ GETS ITS FIRST MECHANISM, IN A PR.** **`#6249`** (2026-11-19T03:50:07Z, opt-in
    `STRATA_PREFILL_EQUAL_TAIL=N`): *"a read a few tokens over the chunk costs about **2.9 s** more than a read that
    fits"*, because each equal chunk is a full streamed pass; keeping one full chunk plus the short last chunk fixes
    it. RTX 4080 SUPER 16 GB + 4060 Ti 8 GB as `--expert-cache-device1`, auto chunk **16,128**, **three alternating
    rounds with rotating target order**, median of 3, both engines from v0.2.14 source `09b6038` with
    `-DSTRATA_MMQ=OFF`. It is the fourth attempt at `#6136` and the first with a mechanism; it is in no release.
  - **A PER-FORMAT CONTEXT CEILING, MEASURED.** **`#6273`** (2026-11-19T10:13:28Z): RTX 3080 Ti Laptop 16 GB,
    engine 0.1.62, IQ3_S, `--kv-grow`, `--vram-reserve-mib 1216`, floor **>= 1,024 MiB** free sampled every 3 s.
    At 512K: **`int8` = 6.70 GiB and refuses to grow** (`the K/V cannot grow to this prompt: no VRAM is left`),
    **`k8v4` = 5.30 GiB**, reaches 419k at **102 MiB** free and **36.5 tok/s**, **`q4_0` = 3.66 GiB**, **1,364 MiB**
    free and **31.7 tok/s**. Our **65,536 int8 = 0.77 GiB** is comfortable; the field is what stops the next
    context question being discovered instead of measured.
  - **DEEPSEEK WAS REMOVED IN 0.2.14 AND THE MAINTAINER SAID SO.** ~14 issues closed in a **two-minute band**
    (10:57:49Z-10:59:28Z), and in `#6048` (14 comments) `Niko1221` at **2026-11-19T10:58:53Z**: *"Strata 0.2.13 is
    the last version that runs DeepSeek models; 0.2.14 and newer do not. The newer versions did not delete your
    DeepSeek model files."* The mechanism was found by a reporter, not the vendor: `tcz0g` traced it to
    **`ac306afb`** and to **the app/Control layer**, which is why an engine rollback to 0.1.59 restored nothing.
    Rule: a capability can be removed by a pin outside the component you roll back - the `#4994` lesson with a
    second mechanism.
  - **llama.cpp: 32 commits, 32 merged PRs, 12 tags (`b12503` -> `b12541`, newest 2026-11-19T13:54:06Z, 38 assets,
    all `prerelease`), `v1.0.0` still the only versioned release, build gate unchanged at `>= b12383` but better
    named `>= b12540`.** First tags computed by `compare`, never by time: **`#32514` in <= `b12521`**,
    **`#30672` in `b12527`**, **`#31913` in `b12529`** (`identical`), **`#32545` in `b12540`**. `#32514` is aimed at
    our family - *"the n-gram table of Qwen3.8-Flash-Next, which is read on the CPU: 16 rows of 160 values per
    token"* - and reads **Q4_K 2048x2560 1.23 -> 0.21 ms** with the small-lookup controls flat (1 row 2-3 -> 2 us).
    `#30672` makes cuBLAS precision **SKU-aware** (GeForce keeps FP16 accumulate; pro/Spark prefer BF16 + FP32
    accumulate; DGX Spark `pp512 596.10 -> 639.38`). `#31913` fixes **sticky NaN in recurrent state** with
    `ggml_scale_inplace -> ggml_fill_inplace`, **fixing `#29830`, which had been closed as 'completed' without a
    fix** - the "closed is not fixed" rule earning its third instance.
  - **A CRASH IN OUR EXACT FLAG PAIRING, ON A DIFFERENT ARCHITECTURE.** **`#32584`** (2026-11-19T03:46:56Z): on
    **cohere2moe**, `--moe-cache-mib 2048` + **q8_0** KV exits **`0xC0000409`** at load (b12476, Windows CUDA 12)
    while **f16 loads**, **no-cache loads**, and **b12383 with f16 loads at 13-14 tok/s**; **Qwen3.6-35B and Gemma 4
    26B are unaffected** on the same build. Our `--cpu-moe` arms run both flags, so this is a VOID condition to
    check, not a defect we have - three starts, exit code as the observable.
  - **COMFYUI v0.46.0 (2026-11-18T22:55:32Z) CARRIES BOTH IMAGE DETERMINISM FIXES WE WERE HOLDING.** `#17741` fixes
    **APG affecting output at cfg 1.0** (`#17723` from 11-13) and `#16491` fixes **the dynamic-VRAM sampling-schedule
    leak between models** (the 11-16 item). Also: `#17809` `--force-output-rerun`, `#17633` embedded tokenizers,
    `#17711` **DirectML removed**, a yellow CUDA-13 warning. The **v0.45.1/.5/.6/.7** 404 chain ended with a release
    cut straight from **v0.45.0** - "tagged but not released" was seven days and no release object ever appeared.
  - **OLLAMA: no release, 2 commits, and a four-issue prompt-cache cluster.** `#19774` **closed** (*"Prompt cache
    only reused on exact match; changing the last message re-reads the whole prompt"*, Vulkan qwen3:8b),
    `#19767` open (qwen35: two agent sessions on the default single slot re-read from token 0), `#19773` open
    (cloud near-zero hits on a resumed session), `#19748`/`#18950` **closed** (one runner across `shift` settings).
    `#19765` **closed** - *"Silent truncation at 65,536 tokens ... context window was 147,456"*, at exactly the
    number our arms declare. `#19768` open: **duplicate GGUF keys accepted, first-wins vs last-wins**.
  - **COLIBRI `#2914` IS THE CLEANEST STATEMENT OF A THREAD-TEAM DEFECT.** Container, `cgroup cpu.max 7.65` on a
    48-core host: the team is sized to **48 threads**, *"the trunk probe keeps the trunk on the CPU in **3 starts of
    4**"*, **decode 2-4 tok/s** against **134** with `OMP_NUM_THREADS=7`. Fix is `#2915`. Our box is **24/24 no SMT**
    and our WSL gets **`memory=8GB`**, so a thread team sized from the host rather than the grant is reachable here
    - the 2026-11-15 Ollama `#19519` class at **33x**.
  - **[HFR] all seven tracked packs unchanged** (Gyro still `8efdc41d09`, 2026-11-18T01:23:31Z); **>= 100 GGUF repos
    created** (page cap). Leads only: `Octarine-Club/octarine-coder-30b-a3b-GGUF` (a 30B-A3B coder, our shape),
    two `daemonix/...-antirez-DS4` abliterated packs (our family, but in **ds4's own container**, not a llama.cpp
    GGUF), `aloksabade/Bonsai-2-27b-Frankenlooped-PQ2-GGUF` (looped - pairs with `2611.24301` LoopCache),
    `alesha-pro/Hy4-flash-Q3_K-MTP-GGUF`, `gecBurton/clef-omni-gguf`.
  - **[ARX] advanced to Thursday 19 November: cs.CL 42 new (+30 cross, 62 replacements), cs.LG 118 new.** The one to
    keep is **`2611.23835` NarrowSpec**: the draft's **residual stream can run at half or a quarter width while
    largely preserving acceptance**, DFlash's output adapter folds into the borrowed vocabulary projection giving
    **logits unchanged up to FP rounding**, tested on DFlash and EAGLE-3 over Qwen3-8B NVFP4 and GPT-OSS-20B MXFP4 -
    the drafter-VRAM axis we have priced twice (MTP 3.4 GB, Gyro 2.7 GB) on a card with 1.6 GB left. Also
    **`2611.24071`**: *"cache hits reduce repeated-prefix compute cost by **over two orders of magnitude at 65,536
    tokens**, while **cold resends constrain sustainable discounts**"* - our context, our append cost, as economics.
  - **[HN] 1,199 stories, and the on-axis item is a first-party HF post that measures our family on 32 GB.**
    `huggingface.co/blog/moe-expert-streaming`, **published 2026-11-18** (Tarek Ziadé), submitted
    2026-11-19T09:53:15Z: Qwen3.8-Flash-Next is **48 layers x 512 experts (10 active), 121 GB in FP8**, plus a
    **51 GB n-gram table** needing its own disk path; 3-bit experts **49 GB on disk, 12 GiB cached**, dense 8-bit
    **~5.4 GB (+0.2 % perplexity)**, **~18 GiB after load**, **25.4 GiB peak on a 6K prompt**; versus Strata on the
    same M5, decode **10.0 vs 14.8**, prefill **68 vs 220**, decode after a 6K doc **7.3 vs 13.7**. Switching to the
    same GGUF weights moved **dense traffic 5.4 -> 3.9 GB/token** and **prefill 68 -> ~228 tok/s** - and the
    expert-pool remap alone ran **34.6 tok/s against 38.1 for vanilla**, i.e. it was slower. Their final
    **~14 tok/s, "close to Strata", "Transformers didn't beat Strata"**, blocked on an MPS sync primitive whose GPU
    *"took anywhere from a second to never"* to see a CPU-written flag.
  - **[YT] one in-window upload, Japanese, and it is a re-narration with no measurement of its own.** `BV2FgrMbc3Q`
    (2026-11-19): the `en` track returned **429** (sixth instance), `ja-orig` served **59,175 B**; it restates the
    engine-code change, the Blackwell **173 s -> 0.34 s** first answer, and the **2-of-10** RTX 5070 CUDA 12
    difference. Three discovery queries over **18 candidates** (14 dated) found **no other upload dated 11-18 or
    11-19**; the newest were **20261112**. **Zero recipes today.**
  - **[RD] 403, 189,908 B** - twenty-second failure in twenty-five days, last success 2026-10-25.
  - **[METHOD], five faults, four of them repeats.** The PowerShell `$`-stripping failure recurred **after** the
    11-18 file wrote the rule down; `python -c "print(...)"` emits **`\r\n`** on Windows, so four `gh search`
    queries died on `invalid control character in URL` until `end=''`; **`curl -o /tmp/x` writes to `%TEMP%` while an
    in-process `grep /tmp/x` looks elsewhere**, so two arXiv fetches read as empty (fixed by relative paths in the
    repo, deleted after); the arXiv title parse needs `Title:</span>\s*(.*?)</div>` because a
    `<span class='descriptor'>` sits inside `list-title`, and the id join **still returns 1 entry over 134 titles**,
    so the three quoted ids come from a **proximity read** and are labelled as such; and `yt-dlp --flat-playlist`
    returns **`NA`** for `upload_date` on this install, so dates need non-flat extraction (one fetch per video) -
    two earlier files implied a date-aware search that does not exist.
  - **Shortlist, cheapest first**: (1) the **0.2.16 / 0.1.62 bump as a risk A/B** with the identity caveat written
    first and `--expert-profile` as an arm; (2) the **per-KV-format context ceiling** in the declaration; (3) the
    **llama.cpp gate at `>= b12540`** with the four verified first-tags; (4) **`--moe-cache-mib` + q8_0 KV as a
    checked pair** (`#32584`); (5) the **image re-baseline for v0.46.0** (two same-seed fixes); (6) **declare the
    thread team, not the count** (`#2914`, 33x); (7) **`STRATA_PREFILL_EQUAL_TAIL` as the append candidate**
    (`#6249`). Items 1-3 and 6 are edits, 4 an edit plus three starts, 5 one gated pair, 7 gated on a build.
    **Nothing was started, no engine was run, and no gate was touched.**
  - **Gated on Kevin**: the **Strata 0.2.16 / engine 0.1.62 / Control 0.1.62** bump (target moved today; DeepSeek
    stays at **0.1.59** on the 0.2.13 release; three more declaration items); a **llama.cpp download at
    `>= b12540`**; the **display-to-iGPU cable change**; the **Gyro-S Strata route**; the **ComfyUI image pair**
    (now a real release); the **DeepSeek IQ2_XXS download** (its platform route is now 0.2.13 or a fork); a
    **Colibri `dev` probe** (day 19); a **`STRATA_OWN_CPU_QUANT` build decision**; and the candidate tests.

- **2026-11-18, scheduled scan: someone with our exact card and OS serves the ternary pack at 43 tok/s on Strata
  release binaries, the display-move is measured on 12 GB at last, and both candidate fixes for the append
  re-read are dead.** `NEWS-2026-11-18.md`, written against **`NEWS-2026-11-17.md`**, which closed at
  **2026-11-17T14:30Z**; window **2026-11-17T14:30Z -> 2026-11-18T14:30Z (24.0 h)**. This **is** the scheduled run:
  `%TEMP%\daily-news-scan.log` reads `[Wed 11/18/2026  6:30:02.18] daily news scan start` and this process began
  **14:30:0xZ**; the previous run closed `[Tue 11/17/2026  6:37:21.97] exit 0` + `verify OK`. Reading only -
  nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**, **`ai_bench`
  untouched**. WSL started once for `gh`/`curl`/`yt-dlp`, shut down at the end. Gates at start: **24.5 GiB free
  physical of 63.46**, **commit free 9.42 GiB of a 74.6 GiB limit** (the limit grew from 67.47 as the pagefile
  expands - 1.4 GiB above the 8 GiB floor, the tightest this scan has recorded), GPU **1,533 of 12,227 MiB**.
  Holders read, not guessed: `nvcontainer` 8.24 + 3.10 GiB and a **ComfyUI python at 4.47 GiB on 127.0.0.1:8006**
  (`--cache-none`). Nothing was ended and no gate was lowered.
  - **THE DAY'S CORRECTION: the ternary pack is not a dead end, it is a STRATA-ONLY route, and it runs on our
    card.** `#6181` (PR, 2026-11-17T23:09:27Z) plus the community README inside it: **RTX 5070 12 GB, OcuLink
    PCIe 4.0 x4 (engine measured 7.2 GB/s), Ryzen 7 8845HS, 32 GB DDR5, Windows 11 26200, driver 617.42**,
    Strata **Terminal 0.2.13 / engine 0.1.59 release binaries**, Gyro-S **TQ1_0** at 64K. **Decode 43.3 / 44.0 /
    42.5 tok/s** (short/4K/16K) and **prompt 805 / 1,327**; with `--draft dflash2` **52.7 / 58.6 / 51.5**;
    over 80 requests of 150+ tokens **DFlash2 57.5 against MTP 53.0**. Memory: **`--expert-cache auto` granted
    4,503 of 24,576 experts, 4.40 GiB**, while **19.6 GiB of experts sat locked in RAM** and free RAM after an arm
    was 0.2-0.4 GB of 32. Recall **8/8** on 30K and 60K, 3/3 codes at 63,853 tokens, **319-request soak, 0
    failed**. So `NEWS-2026-11-17`'s "not recommended" holds **for llama.cpp only** - and `#31512`
    (TQ1_0/TQ2_0 on CUDA) is **still open** on 2026-11-18 after the CUDA maintainer objected to a new GEMV kernel
    on maintenance grounds, so **as of today the same ternary types are servable in one engine and no llama.cpp
    tag we can name**. The pack also **moved revision in-window** (`257c9570` -> **`8efdc41d09`**,
    `lastModified` 2026-11-18T01:23:31Z, 13 files, 412.4 GB) and the bench used **`1ada08422e`**, so a Gyro row
    pins a revision. `-noPLE` S is **29,686,877,504** and the standalone PLE IQ4_NL table **28,811,085,184**.
  - **THE SECTION THAT WAS GATED SINCE OCTOBER IS NOW SOMEONE ELSE'S MEASUREMENT, ON THIS CARD CLASS.** `#6181`'s
    community report section 3 (2026-11-12, Terminal 0.2.6 server, engine 0.1.59, headroom 12, same script at 30K, same
    day): desktop driven by the **RTX 5070** reads **33-41 short / 42-48 at 30K / ~1,170 prompt**; desktop driven by
    the **Radeon 780M** (so the RTX reports no display) reads **46-49 / 57 / ~1,370**. That is **+19-36 % decode and
    +17 % prompt** - and it **reconciles with `#5874`** (11-13): *enabling* the iGPU with the monitors still on the
    NVIDIA card makes the VRAM probe read 0 GiB and no start possible. Different conditions, both true, so the
    change has a prerequisite and a documented failure mode. Ranges only, 2-4 runs per arm, per-request data not
    kept - a recipe, not a benchmark.
  - **TWO SWITCHES WE WOULD SHIP WITHOUT KNOWING: `STRATA_WINDOW_WARM` AND `STRATA_OWN_CPU_QUANT`, plus
    `STRATA_ADAPT_FETCH`.** `#6171` (2026-11-17T18:51:14Z): on 0.2.15 with `STRATA_ROUTE_PRIOR` on, the **first
    request after a start** has median P(`<|im_end|>`) **4.8-7.4 %** against **1.0 % on 0.2.13.1**, and **10 of 137
    answers came out short against 0 of 48**; `STRATA_WINDOW_WARM=0` gives **1.7 %**, prior-off **1.4 %**.
    `#6208` (2026-11-18T14:06:33Z, 24 min before the window closed): on **RTX 3060 12 GB Windows**, 0.2.15 decodes
    **34.0 against 55.6 tok/s** for 0.2.7 and the profile-built **static** resident set hits **25-42 %** of routed
    experts against **72-81 %**; the only setting that helps is **`STRATA_ADAPT_FETCH=1`** (34.6 -> 41.5, hit
    79-81 -> 86-87 %), and profile rebuilds, pack re-packs, `--pcie-frac`, `--lookup-max-t 0`, `--adapt-swaps 24`
    and `--adapt-every 8` were all ruled out with numbers. `#6111`: **`STRATA_OWN_CPU_QUANT` is ON by default on
    x86_64 in 0.2.15** and the kernel microbench is **0.986 on q4_K but 0.800 on q8_0 and 0.775 on q4_0** while
    activations win 4.3x; two field reports disagree in sign (+2.6/+4.3 % for OFF at a 10-16 % CPU-miss rate,
    -2.2/-3.1 % for ON at a 99.7 % hit rate), and **our `--cpu-moe` arms are the first condition** with experts at
    Q4_K. This bench is **Arrow Lake, 24C/24T, AVX2-class** - the same class as both reporters.
  - **THE APPEND RE-READ NOW HAS NO SURVIVING FIX, WHICH IS A RESULT.** `#6074`'s two in-window arms:
    **`--prompt-cache-tail` is live and inert** (`ShaggyDragon`, 2026-11-18T02:43:08Z; 16 GB, engine 0.1.59,
    `prefill_cap` 17,664, `reused` **123,648** and re-read **11,797** identical across ten reps, flag asserted from
    the engine's own argv), and **`STRATA_PLE_AUTO_RAM=0`** (`jesse890423`, 2026-11-17T20:58:01Z) buys chunk
    8192 -> 32768 and pays per-turn speed, KV-reuse depth and CPU, with its own log showing **`pinned 0.00 GiB`**
    and **`page-locking refused (out of memory)`** then a working-set/VirtualLock fallback. What survives from
    `#6136` is `STRATA_PREFILL_EQUAL=0` (+`CPU_SHARE=0`) and a real append metric.
  - **llama.cpp: 36 merged PRs, 24 tags (`b12475` -> `b12503`), `v1.0.0` still the only versioned release, build
    gate unchanged at `>= b12383`.** `#32065` **few-row MMQ for `MUL_MAT_ID`** merged 2026-11-17T15:31:41Z and the
    **first tag carrying it is `b12478`** (17:32:37Z, computed as the earliest release published after the merge) -
    the MoE expert matmul gets what `#31533` gave dense, which is the kernel that re-priced our MTP row on 11-15.
    `#29539` **`LLAMA_MOE_RANDOM_ROUTING=1`** merged 2026-11-18T11:34:41Z (sha `bba840882`): random distinct expert
    ids after the router with the graph unchanged - **the control our cache ladder never had** - and it is **in no
    tag yet**. `#32483` qwen4exp graph reallocation, `#32477` F8_E4M3 decode, `#32137` k-pool prefix on sequence
    edits, `#32434` slot_sched recurrent. **`#20596`** (`--n-cpu-moe` gated-activation path, still open) measures
    **+10/+5/+9/+7 % tg32 on qwen35moe 35B-A3B with `-ncmoe 999` at 2/4/8/16 threads** - our configuration.
    **`#32534`/`#32536`**: a **bisect** names **`#30449`** (the 4 GiB pinned host buffer) as the first bad commit
    for a **Windows ROCm large-MoE crash**, and the fix restores `SIZE_MAX` **for HIP only, keeping 4 GiB for
    CUDA** - so the backend is now a declared field of any host-buffer row, and one commit has produced three
    failures on three surfaces (silent pageable fallback, `#30793`'s TTFT 10 s -> 60 s, this crash).
  - **ADJACENT, AND ONE OF THEM COSTS A REBOOT.** `jesdga95/basalt#261` (new comment **2026-11-18T10:23:55Z**): a
    Windows WDDM **host-side lost wake-up** on long cold prompt reads - 144/144 expert jobs done, all workers
    sleeping, GPU healthy, host stops submitting - and on **v0.4.0, Windows 26200, RTX 5090 32 GB** the watchdog
    **could not recover it: the engine survived QUIT, terminate and kill and `44.6 GiB` of page-locked RAM plus
    the VRAM tier became unreclaimable until a power cycle**. `tuan3w/qwen-warp#20`/`#23`: **the prompt-lookup
    tail halves decode under WDDM** because each cycle waits for a driver flush; **one `cudaStreamQuery` after
    each cycle launch takes 88 -> 194 tok/s**, fixed in 0.11.1 the same morning. `Helldez/BigMoeOnEdge#645`: the
    default `--overlap` keeps the prompt on the CPU when layers are on a discrete GPU.
  - **PACKS AND PLATFORMS.** Five of six tracked HF packs unchanged by sha **and** `lastModified` (Gyro moved, the file list
    above); the **Coder pack is still `54229d38` and still not a coherent shard set**. New and logged, not
    recommended: **`Kory-22/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF`** (2026-11-18T13:39:51Z, our family and
    uncensored - Kevin's policy shape - no sizes read) and `AtomicChat/Hy4-flash-GGUF` (matches llama.cpp
    `#32517`). **Ollama: 0 commits in window**, stable unchanged, `#19632` still an open PR, and a new
    **`#19759`** asking for an opt-in way to **fail a load instead of retrying with CPU projector offload** - the
    lab's own silent-fallback rule, in a fourth engine. **ComfyUI: no release for eight days**, v0.45.1/5/6/7 all
    404, **`#17176`/`#17177` closed `merged: false`** so the pinned-memory/dynamic-VRAM fixes are **not in**, and
    `#17809` (--force-output-rerun on a cache hit) merged 2026-11-18T04:27Z - which matters because our image
    instrument scores same-seed PNG bytes. **Colibri: no release in 18 days**, 11 `dev` commits, `#2903` closed
    `completed` in an unreleased tree, `#2901` Windows Polaris returns corrupted text and routes every expert to
    the host.
  - **[ARX] advanced one batch day to Wednesday 18 November with a SMALL batch** - cs.CL **60 new of 60** + 42
    cross + 60 replacements, cs.LG **107 + 104 + 147**, against 160/252 on 11-17; the API's newest is
    `2611.23229` at 2026-11-17T18:59:37Z, so listing and API agree for the first time in a week. The one paper on
    our axes is **`2611.23035`**: Gemma 4 31B's global layers store **one 640-value row** instead of 1,024+1,024
    and read it through two overlapping strided views, **kernel unchanged**, bit-identical in a vLLM prototype
    (**2 of 432 final answers differ**) - so the Gemma 4 report's **37.5 %** is free in principle and **no engine
    we run takes it**. Three items carried in by the `/new` page (`2611.22120`, `2611.22186`, `2611.21974`) are
    **yesterday's batch**, recorded so they are not counted twice.
  - **[YT] two in-window uploads, and the second contradicts `#6128`.** `qRb2GSkV4PQ` (SimplyExplain,
    **2026-11-18**, 499 s, 6,853 views, `en` 429 then `en-orig` 69,907 B): the 41 % is **b12477**, no flag,
    **1,290 -> 1,822 tok/s at 131K** and **25 % at 65K**, and *"only one model was tested and it was a regular
    dense"* - **MoE untested**; Ollama and LM Studio ship their own llama.cpp, so our `b12177` pin cannot show it.
    `WeqoL9xeYrw` (Red Stapler, **2026-11-17**, 259 s, 18,032 views, `en` and `en-orig` **both 31,668 B**): the
    8 GB recipe - UD-IQ2_XS, **80K** context, **4-bit KV**, DFlash2 over MTP, display on the iGPU, and
    **"since we're already using iGPU for display, we can turn off the VRAM reserve"** - the *opposite* of
    `#6128`, where **700** lets the cache finish above its auto estimate and decode collapses to 0.2 tok/s. The
    two agree only if the reserve's floor is a function of display topology, which is a two-arm test.
    **[RD]** 403 with the 189,908-byte block page and a 302 on the RSS (21st failure in 24 days).
    **[HN]** 1,316 stories, 26 keyword matches, **nothing on the instrument axes**.
  - **[METHOD], five faults, all mine.** The arXiv dateline string is `Showing new listings for Wednesday, 18
    November 2026` (not `Wed, 18 Nov 2026`), which would have reported "did not advance" on an advance; the page
    uses **single-quoted attributes** and **absolute** `/abs/` links, so two title regexes returned 0; `http://hn.
    algolia.com` returned an empty body where `https://` gave 849,782 bytes (third scheme-only failure in a week);
    `gh search issues` precision is still unusable for adjacent sweeps, so section 10's coverage is a lucky
    subset; and `powershell -NoProfile -Command` inside a double-quoted payload lost every `$` **again**, three
    days after the same lesson was written down.
  - **Shortlist, cheapest first**: (1) the **first-request-after-start rule** with `STRATA_WINDOW_WARM` declared -
    two independent reports put the artifact there and it changes how rows we already hold are read; (2) strike
    **`--prompt-cache-tail`** and record `STRATA_PLE_AUTO_RAM`'s cost; (3) the **display-to-iGPU change as a
    two-condition experiment** with `#5874` as its prerequisite; (4) **`page-locking refused` as a declaration
    field with a VOID**, now seen inside a fix, in a stall report and in our own 11-01 note; (5) the
    **`STRATA_OWN_CPU_QUANT` build decision** (two source builds); (6) **`LLAMA_MOE_RANDOM_ROUTING=1`** as the
    cache ladder's control; (7) **Gyro-S on this box** as a measured candidate. Items 1-4 are edits, 5 a build,
    6-7 the gated download; **nothing was started**.
  - **Gated on Kevin**: a llama.cpp download at **>= `b12478`** (three reasons in one build now); the **Strata
    0.2.15 / engine 0.1.60 / Control 0.1.61** bump with **four** more declaration fields; the **display-to-iGPU
    cable change**; the **Gyro-S Strata route** (58.5 GB, or 58.5 + 28.8 for `-noPLE` + table); the ComfyUI image
    pair; the DeepSeek IQ2_XXS download; the Colibri `dev` probe; a **`STRATA_OWN_CPU_QUANT` build decision**; the
    candidate tests.

- **2026-11-17 (later), the Gyro pack read: the "ternary in llama.cpp's own code types" claim in today's scan is WRONG,
  and the pack cannot load in any build we have.** Item 7 of the scan's shortlist, done as a **header read only** - HF
  file list plus `curl -r 0-50331647` on one shard, no weight download, engine not started, no gate touched.
  **NARROWED 2026-11-18, not withdrawn:** the load claim is true **of llama.cpp** and irrelevant to the route that
  works - `NEWS-2026-11-18.md` section 2 records a community benchmark on an **RTX 5070 12 GB, Windows 11** serving
  Gyro-S **TQ1_0** on **Strata 0.1.59 release binaries** at **43 tok/s decode / 1,300 tok/s prompt at 30-60K**,
  with **8/8 recall** and a 319-request soak. So the pack is **Strata-only**, not unusable, and it moved revision
  again in-window (`8efdc41d09`).
  - **`agentionai/Qwen3.8-Flash-Next-Gyro-GGUF`**, licence **`other`**, **1,988,517 downloads**, `lastModified`
    **2026-11-18T01:23:31Z** - it moved an hour before this read. Files: `L-TQ3_0` **108.3 GB** / `-noPLE` 53.9,
    `M-TQ2_0` **92.0** / **37.6**, `S-TQ1_0` **58.5** / 29.7, **`Qwen3.8-Flash-Next-PLE-IQ4_NL-GyroS.gguf` 28.8 GB**,
    `mmproj-F16` 0.9, **`mtp-Qwen3.8-Flash-Next-draft.gguf` 2.7**.
  - **THE HEADER SAYS THE EXPERTS ARE `type 144`, AND NO llama.cpp HAS THAT TYPE.** Upstream master's
    `ggml/include/ggml.h` (read today) ends its enum at **`GGML_TYPE_COUNT = 44`** - `BF16`=30, `TQ1_0`=34, `TQ2_0`=35,
    `MXFP4`=39, `Q2_0`=42, `F8_E4M3`=43. A tensor type of **144** is ~100 past the end: it is a **fork-private** type,
    so the pack's names (`TQ2_0`, `TQ1_0`, `TQ3_0`) describe the fork's own scheme and **cannot be read by our b12383
    build or any mainline tag**. The scan inferred "llama.cpp's own code types" from the filenames; the header refutes it.
  - Geometry, from the same header: `arch qwen4exp`, **`expert_count 512`**, **`expert_used_count 10`**, `block_count 48`,
    `embedding_length 2560`, `attention.head_count 24` / `head_count_kv 2`, `indexer.head_count 4`,
    `embedding_length_per_layer_input 160`, `expert_feed_forward_length 640`. Type histogram: **Q8_0 x666, F32 x389,
    BF16 x24, 144 x144** - and the 144 expert tensors are exactly `(640,2560,512)` x48 and `(2560,640,512)` x96.
  - **`-noPLE` DOES NOT MEAN "no PLE tensors".** The per-layer PLE tensors are **in** this file
    (`blk.1.ple_conv1d.weight`, `blk.1.ple_key.weight`, `blk.1.ple_norm_conv.weight`, ...); what the `-noPLE` file lacks
    is the **lookup table**, which ships separately at **28.8 GB**. The size gap is **54.4 GB** (92.0 - 37.6), which is
    *not* the 28.8 GB table - so the two files are **not** the same quantisation with the table removed. That needs a
    second header read (the same parser on the plain `M-TQ2_0`) before anything is claimed about the difference.
  - **`expert_count 512`** is exactly the value the VOID rule added today needs (`!= 512` fails the first prefill on
    0.1.60, `#6134`) - this pack passes that rule and fails the type rule instead.
  - **FOLLOW-UP, the same hour: the 54.4 GB gap IS the table, at Q8_0 inside against IQ4_NL standalone.** The plain
    `M-TQ2_0` header has **1224 tensors** and its largest is **`per_layer_token_embd.weight`, `[160, 320001536]`, Q8_0 =
    51.2 G elements ~ 54.4 GB** - exactly the 92.0 - 37.6 difference. The standalone
    `Qwen3.8-Flash-Next-PLE-IQ4_NL-GyroS.gguf` is the same table at **4.5 bpw** (`51.2e9 x 0.5625 = 28.8 GB`). So
    **`-noPLE` plus the IQ4_NL table = 66.4 GB against 92.0, a 25.6 GB (28 %) saving** for a table read at 4.5 bpw, and
    the per-layer PLE tensors (`ple_conv1d`, `ple_key`, the norms) are in **both** files - the `-noPLE` name is about the
    table only. The vocabulary side is **320,001,536 rows over 16 heads** (`ple.head_vocab_sizes`), which is why one
    tensor dominates the file.
  - **Item 6 of the shortlist closes as N/A here, with the reason rather than a run.** The `#30704` defect is a **GPU-expert
    arm** whose `ffn_moe_down` `src1` is `GGML_PREC_F32`, so CUDA rejects `MUL_MAT_ID` and every down projection silently
    falls to the CPU (`pp512 756 -> 158`). Every arm this lab holds is **`--cpu-moe`**: the experts *are* on the CPU by
    configuration, so a CPU down projection on those rows is the design, not the defect, and a load would only restate it.
    The check belongs to an arm that puts experts on the card - and the day one exists (the Colibri/iGPU probes, or a
    GPU-expert run of our own), the per-layer offload printout with no `CPU` on a down projection is the field to read.
  - - **Shortlist after this**: (1) keep the parser as a lab tool - it reads a header in **2 s** and would have caught this
    before the scan wrote the opposite of it; (2) the pack stays **not recommended**: fork-only `type 144`, licence
    `other`, and a 2.7 GB drafter we have never tested with it - the `--ple` arithmetic above is only usable if we adopt
    the fork, which is a decision, not a measurement. Nothing scheduled, no engine started.

- **2026-11-17 (security): a malicious PyPI release of the Microsoft Agent Framework was delivered by an executable
  `.pth`, and the daily patch check now looks at that class.** Reading plus one local scan - no install, no download,
  no engine, `ai_bench` read only.
  - **`MAL-2026-20101`** (OSV, published 22:12Z): `agent-framework` **1.26.1** (2026-11-17T20:35Z, wheel only) and
    **1.26.2** (21:08Z) add a **credential stealer** absent from **1.26.0** (11-12, the last clean release); both have
    since been **removed from PyPI**, and the package was doing **~41k downloads a week** (`pypistats`: 41,366 last
    week). The mechanism is the part worth keeping: each wheel shipped a **`.pth`** (`agent_framework_meta.pth`, and in
    1.26.2 `af_runtime_diag.pth`) whose `import` line Python executes **at every interpreter start**, whether or not
    `agent_framework` is ever imported, and the file **survives an uninstall**. It forks a detached process, is gated by
    the env marker `_AF_TEL`, and collects `TOKEN`/`SECRET`/`PASSWORD`/`KEY`/`AZURE`/`AWS`/`GITHUB`/`HF_`/`OPENAI`/`NPM`/
    `PIP`/`CI_` variables, other processes' environments, and `~/.azure`, `.npmrc`, `.netrc`, `.git-credentials`,
    `.docker/config.json`, HF tokens, Azure DevOps `.credentials`.
  - **NOT PRESENT HERE, and checked rather than assumed**: no file or directory named `agent[_-]framework*` on disk; no
    `requirements*.txt`, `pyproject.toml`, `Pipfile` or lock file mentions it; nothing in the pip or uv caches; no
    `site-packages` on Windows or in WSL holds it; and **`gh search code` returns 0** for both spellings across every
    `kevinelong` repo, **with a positive control** (`iimage` returns hits) proving the query works. The structural
    reason: nothing here uses an agent framework - the instruments use `requests`, `iimage` is Rust, `zimage-scenes` is
    Python + Tauri, `rust_lessons` is Rust, `harness-lab` is PowerShell.
  - **`patch_check.py` now checks the file, not the package list** (`pth_hooks()`): the **install roots** (`ai_bench`,
    `AppData/Local/Programs`, `Projects`, `Documents`) are walked **completely, with no cap**, and every `.pth` whose
    text contains an `import` line is listed, with the four IOC filenames and the `_AF_TEL` marker flagged; the **caches**
    (pip, uv) are **name-checked only**, because a wheel is a `.whl` and has no extracted `.pth` to run. A missing root
    is **named** in the output, not skipped silently. Measured today: **61 `.pth` files, 60 executable, 0 indicators** -
    all 60 are `distutils-precedence.pth` / `_virtualenv.pth` from the candidate venvs.
  - **A defect in the first version of that check, recorded because it is this lab's recurring one**: it capped the walk
    at 40,000 files, spent the cap inside the **pip cache**, never reached `ai_bench`, and printed
    `0 IOC hit(s) (file cap hit - coverage incomplete)`. A truncated scan that reports zero is **worse than no scan**,
    because it reads as a pass. The rewrite has no cap on install roots and says which roots it could not see.
  - **If it ever hits**: remove the file **first**, then rotate every credential the environment could see - the rotation
    is the step people skip. `.pth` files are executable code in `site-packages`; a package allowlist cannot defend
    against one.

- **2026-11-17 (later), declaration edits: a rate now carries its append cost and its granted cap, and both came from
  one scan.** Two fields added to `DECLARATION-TEMPLATE.md` section 4, and one paragraph to the README's "how to read
  any number here". Reading only - no engine, no download, no gate touched, `ai_bench` not read.
  - **`append_cost_ms` / `append_reread_tokens`.** Our arms are agent turns, i.e. appends, and 0.1.60 re-reads **16,754
    tokens of a 66,977-token conversation on a 9-token append** because `equal_chunk()` derives the chunk from the token
    count (`#6136`); `STRATA_PREFILL_EQUAL=0` takes it to **1,697**, plus `STRATA_PREFILL_CPU_SHARE=0` to **161**, and
    append is still **+79 % over 0.1.54** on a fixed ~1.5 s resume. A bump row that reports first-read speed and not
    append speed reports the half that improved - the field is what stops that.
  - **`auto_cap_tokens`.** The same card auto-capped at **17,664 (0.1.59)** and **17,920 (0.1.60)**, and the step moved
    one thread's cells **+6.2 / +19.7 / -9.3 / -9.3 %**: a prompt rate without its cap is not comparable to one with a
    different cap, and the 11-16 A/B (16K / 20K / 40K) is conditional on reading it first.
  - **Not done, on purpose**: the other five shortlist items from today's scan (reserve as a two-sided rule; two VOID
    rules from the native prompt path; verify-path quant types; the CPU MoE down-projection check; the Gyro header
    read). They are edits too, but each names a switch or a readback that is worth confirming on the binary rather than
    writing from the file - and the lab takes one agent at a time, so they wait their turn.

- **2026-11-17, scheduled scan (the 06:30 run): engine 0.1.60 re-reads a whole chunk on every appended agent turn,
  and the disagreement in yesterday's Strata prompt numbers is the cap the engine picks for itself.**
  `NEWS-2026-11-17.md`, written against **`NEWS-2026-11-16.md`**, which closed at **2026-11-16T14:30Z**; window
  **2026-11-16T14:30Z -> 2026-11-17T14:30Z (24.0 h)**. This **is** the scheduled run: `%TEMP%\daily-news-scan.log`
  reads `[Tue 11/17/2026  6:30:01.36] daily news scan start` and this process began **14:30:0xZ**; the task's
  `Last Result 267009` was the in-flight code, not a failure. Reading only - nothing downloaded as a model or
  installed, **no engine started, no inference, no benchmark**, **`ai_bench` untouched**. WSL started once for
  `gh`/`curl`/`yt-dlp`, shut down at the end. Gates at start: **32.9 GiB free physical** (33,685 MB), **15.4 GiB
  available commit** of 67.47 (15,806 MB of 69,095), GPU **1,137 of 12,227 MiB** - above the 9/8 GiB floors.
  - **THE ITEM IS `#6136`, AND IT IS ABOUT AGENT TURNS, WHICH IS WHAT THIS LAB RUNS.** Engine **0.1.60** against
    **0.1.54**, same machine, model, config, fresh engine per arm, 2 runs per arm: 66,968-token prompt then the same
    prompt plus ~9 tokens - **first read 3,554-3,592 -> 3,852-3,862 tok/s (+7.5 %)**, **identical resend 715-748 ms
    -> 41-44 ms (17x faster)**, **prefix + 9-token tail 810-853 ms -> 5,276-5,296 ms (6.4x slower)**, decode
    +7.0 %. Cause read from the v0.2.14 source: `include/strata/prefill/equal_cut_rule.hpp:103-112` computes
    `per = tokens / n + (tokens % n != 0)`, so **appending nine tokens moves every chunk boundary**, and checkpoints
    exist only at chunk boundaries (`generate.cpp:13693`, `prefill.cpp:7325`) - their log reads
    `append : prompt 66977 = 50223 reused + 16754 read in 5237 ms`, and **16,754 = 66,977/4, exactly one chunk**.
    `--prompt-cache-every/-spread/-tail`, `--prompt-cache 12` and `--prefill 8192/6144` all fail to change it;
    **`STRATA_PREFILL_EQUAL=0`** drops the re-read to 1,697 tokens and adding **`STRATA_PREFILL_CPU_SHARE=0`** to
    **161 / 1,490 ms**, still **+79 % over 0.1.54** because of a fixed ~1.5 s small-tail resume (161 tokens at
    9 ms/token against 0.25 on the first read). The reporter declines to patch: checkpoints cannot exist mid-chunk.
  - **`#6074`'s THREAD IS THE CONTROL THAT MAKES YESTERDAY'S NUMBERS READABLE, AND THE VARIABLE IS THE CAP.**
    `@ShaggyDragon` (11-17T05:47:50Z): the same card **auto-caps at 17,664 on 0.1.59 and 17,920 on 0.1.60**, so
    *"every fixed token count therefore has two different shapes depending on the arm"* - A/B/A2 drift <=0.7 %,
    `reused` 0 on 75 reps, **15,880 +6.2 %, 17,772 +19.7 %, 19,686 -9.3 %, 19,906 -9.3 %**. `@jesse890423`
    (11-16T20:08Z) at an 8,192 cap on both engines: **+2.0 % at 8.5K, +2.0 % at 10.2K, +1.7 % at 16.8K, -9.3 %
    (bimodal) at 18.4K** - a gain at `cap + 2K`, a loss at `2*cap + 2K`. `@mercant1982` with **both caps pinned at
    16,384**: **+7.5 / +9.2 / +9.0 %** at 16,384/18,432/22,528 and decode 162.5->164.5, 150.7->154.3,
    149.1->153.9 tok/s, outputs differing and ungraded. So the -13 %/+48 % spread is not a contradiction; **our
    11-16 A/B design is sound only if each arm's granted cap is read back.**
  - **`#6128` FLIPS THE SIGN OF OUR OWN RESERVE RESULT.** On 0.1.60 an RTX 4090 at `--vram-reserve-mib 700` ends with
    the expert cache **above its own auto estimate** (auto 6,222 slots -> final 7,961/8,106, 15.15-15.43 GiB) with
    **0 MiB free** and **0.2 tok/s** (52 tokens in 423 s), or 379 MiB free at **19.2/41.5/25.9**; at **1,500** the
    cache stays at 7,447-7,522 slots and decode reads **97-139 tok/s**; a second card at **1,024** is clean
    (4,695 MiB against a 2,387 auto estimate, 4,325 MiB free, 42.3 tok/s) and reads **+12.7 % / +12.8 %** against
    0.1.59. Our **2026-11-01** conclusion (*900 beats 2,000 by +9.9 tok/s*) was engine **0.1.47** and its mechanism
    was a 1:1 cache tax - at 0.1.60 the same lever has a **lower bound**, and the condition is `final cache <= auto
    estimate`, read back.
  - **TWO CORRECTNESS ITEMS ON THE NATIVE PATH, BOTH TODAY.** `#6134` (07:01:32Z): a **256-expert** RCO pack
    (`qwen4exp.expert_count = 256`, `native_experts.txt` `n_expert 256`) fails its first prefill on 0.1.60 with
    `could not copy experts 256.. of layer 0` in **ten** configurations, while **0.1.47 serves it with 378 MiB free
    where 0.1.60 had 380** - not memory, and `--help` advertises the router as *"pinned CUDA 512-expert top-10"*; the
    control comment gives a **512**-expert pack of the same architecture prefilling **517 / 1,780 / 1,879 tok/s** at
    945 / 4,830 / 95,942 tokens. `#6130` (04:35Z): an RX 7900 XTX reads a picture's text as **"STRATA 412" for
    "STRATA 42"** on the default HIP build and correctly with **`-DSTRATA_MMQ=ON`** - the new prompt kernels can
    change **content**, so a text-identity claim across 0.1.59 -> 0.1.60 is void by construction.
  - **llama.cpp: 34 commits, newest tag `b12475` (13:43:43Z, 38 assets), `v1.0.0` still the only versioned release;
    build gate unchanged at `>= b12383`.** **`#32407`** (merged 11-17T11:19:29Z, +64/-16) rotates K/V tile reads for
    L2 reuse in FP16 MMA flash attention: RTX 5090 **depth 131,072 1,290 -> 1,822 t/s (1.41x)**, 65,536 1.25x,
    32,768 1.07x, **1.00x from 16,384 down**, AI-assisted (declared). **`#32392`** removes one
    `CUDA_SET_SHARED_MEMORY_LIMIT` from `launch_mul_mat_q` - **not** the `launch_fattn` call our 2026-10-11
    `shared object initialization failed` was about, and its stated motivation is readability, so it is **not** that
    fix. **`#32373`** is the mechanism for a rule we hold: `llama_mmap::impl::unmap_fragment()` is **empty on
    Windows**, so offloaded pages stay in the working set (**22.75 GB against ~0.5 GB** with PR `#31709`, full
    offload; 22.93 -> 11.41 partial) - and its own limitation, no reduction under heavy expert offload, is our
    `--cpu-moe` case. **`#30704`** is a silent 8x: `GGML_PREC_F32` on `ffn_moe_down`'s `src1` makes CUDA reject
    `MUL_MAT_ID`, so every layer's down projection runs on the CPU (**pp512 756 -> 158, tg128 44.7 -> 5.5**, ABA,
    revert restores it). **`#32475`**: MTP + `--split-mode tensor` freezes (5 in 150 generations on b12441, Windows
    build **26300**), with layer split + MTP 0/300 as the control.
  - **`#28111` IS ON OUR CARD AND IS THE STRONGEST DECLARATION ITEM OF THE WEEK.** On **SM120**, IQ-quant
    `mul_mat` is **not batch-invariant at n = 5 and n = 8** (`iq3_s` and `iq4_xs`, all three geometries, `ERR` 1.0
    against a tolerance of 0), which is exactly what a drafter's verify window produces - *"speculative decoding,
    which is lossless under greedy sampling by construction... the verification pass must agree with what one-token
    decoding would have computed"*. Three independent reproductions (RTX 5080 Laptop 2026-08-31, RTX 5090
    2026-10-02 on master `207bdab950`, RTX 5060 Ti 8 GB 2026-10-17), the MMVQ/MMQ crossover is **not** the cause, and
    forcing 2 or 4 warps fixes it at a cost. Our llama.cpp rows are **Q4_K_M**, so nothing recorded is invalidated -
    the gated ISTA **`IQ2_XXS`** pack is the affected class.
  - **A SECOND STREAMING ENGINE IS IN ITS 0.43/0.44 LINE AND ITS RELEASE NOTE PRICES A DEFECT FOR THE THIRD TIME.**
    **`Helldez/BigMoeOnEdge`** - Apache-2.0, C++, **1,000 stars**, *"Run MoE models bigger than your RAM... Lossless,
    on stock llama.cpp"*, releases **v0.43.0/v0.43.1 on 2026-11-14**, v0.43.2 on 11-16, **v0.44.0 on
    2026-11-17T08:44:48Z** (22 assets, all `prerelease`). v0.44.0's own notes: *"A request samples as it asks... They
    were accepted and not read: a client asking for `stop` got text past it"* - the same class as Ollama `#19432`
    (11-01 file) and Strata `#2940` (10-18/10-20), **three engines in six weeks**, which is what makes the sampler
    block a standing field. Its 12 GB numbers (40-44 tok/s, 57-65 with MTP) are a **developer's rented-machine tests
    repeated by a video** - second-hand twice, a lead and not a benchmark.
  - **COMFYUI: FIVE TAGS, FIVE 404s, AND ONE MERGED FIX THAT IS A SILENT OUTPUT CHANGE AT A FIXED SEED.**
    `v0.45.1`-`v0.45.5` all 404 as releases (day 7-11), newest published still `v0.45.0`. **`#16491`** (merged
    11-16T23:25:12Z, +59/-3, `comfy/model_patcher.py`) fixes dynamic VRAM restoring buffers **by dotted path**, so a
    buffer with the same name in the next model receives the previous model's sampling schedule - the acceptance
    evidence is *"zimage, no-shift > shift=50 > shift=50... second and third should match"*, and before the fix they
    did not. Our image track scores same-prompt/same-seed PNG bytes and dynamic VRAM is the default, so an image
    determinism row must declare **whether another model was loaded earlier in the same ComfyUI process**.
  - **HUGGING FACE: five tracked packs unchanged by sha AND `lastModified`, 368 GGUF repos created, and the most
    downloaded pack of our own family is a ternary one this lab has never named.**
    **`agentionai/Qwen3.8-Flash-Next-Gyro-GGUF`** - created 2026-09-30, `lastModified` **2026-11-05T20:10:17Z**, sha
    **`257c9570`**, **218 likes / 1,988,517 downloads**, licence **`other`**, 12 files: **Gyro L `TQ3_0` 108 GB, M
    `TQ2_0` 91 GB, S `TQ1_0` 58 GB**, plus **`-noPLE`** variants at **53 / 37 / 29 GB** and a **2 GB MTP draft**. Two
    consequences: these are **ternary quants in llama.cpp's own `TQ1_0`/`TQ2_0` types**, not the IQ2/Q2_K axis we
    argued about on 11-16; and **the `-noPLE` files are the concrete answer to the `--ple` question of 2026-11-10**
    (37 GB instead of 91 for the M quant, with the 28.8 GB table simply absent).
  - **arXiv ADVANCED TO TUESDAY 17 NOVEMBER: cs.CL 160 new of 353, cs.LG 252 new of 774** - the largest batch since
    11-10, after four frozen days. `2611.20119` **CECAR** is the published form of two of our own results: *"prior
    cache-aware routing based on binary cache presence can induce routing instability"* (our `STRATA_ROUTE_PRIOR`
    +22.9 % perplexity, AIME 76.7 -> 66.7) and it lands the same day as Strata **`#6125`** (opt-in cache-aware
    routing, **7.8 -> 12 tok/s on a 12 GB card**). `2611.20565` **quantised draft KV** reverses the bit-split:
    *"a naive per-token quantizer makes keys appear much more sensitive: K8V4 beats K4V8 in acceptance by 10.87pp.
    However, with grouped per-channel keys, the gap becomes -0.25pp"* - so `--kv k8v4` is not a portable recipe.
    `2609.01587v2` (a **replacement**, dated 2026-09-01): quantisation damage is **diffuse** - *"for 8 of 9 models,
    recovering 75 % of the gap takes roughly half the layers"* - which is the strongest external statement against
    the "spend the extra bit in the sensitive layer" instinct behind an expert profile.
  - **[YT] TWO IN-WINDOW UPLOADS, BOTH 2026-11-17.** `t_TuOOwhfB4` (Luke's Dev Lab, 1,158 s, 1,850 views, **both
    caption tracks present and 13 KB apart**: `en` 171,389 B, `en-orig` 184,266 B): the Gyro **M = `TQ2_0`** pack on
    **Strata 0.2.15 / 0.1.60**, RTX **2080 16 GB** + 64 GB DDR4, 128K context - prefill *"about 350 up to just over
    1,000 on a longer 32K"*, cached prefill to ~100K, **decode 48 at 8K and 57.8 at 16K**, and a Gyro M vs Gyro S
    **quality** comparison scored in **compactions per task at a fixed window** - an axis our ladder has no column
    for and the one a 2-bit pack would fail on. `JU69jDWeGnA` (SimplyExplain, 450 s, 5,616 views; **`en` 429, only
    `en-orig` 63,718 B**): the description resolves the name the captions garble to **BigMoeOnEdge**, and gives the
    developer's numbers - 8 GB refuses under Strata at 16K (1,160 MB asked, 880 free) where `--auto` runs 33-37, and
    a 4,700-token prompt reads **873 tok/s / 5.3 s** against Strata **319 / 14.5 s** and **Colibri 113 s**; its own
    qualifier is that Strata is CPU-expert bound so a fast desktop chip may match it.
  - **[RD] 403 (189,908 B block page) and 302 on the RSS - nineteenth failure in twenty-two days**, last success
    2026-10-25; one `r/LocalLLM` item (`1xxwyf4`, RTX 3090 daily-use numbers, snippet 2026-11-16T18:24:48Z) seen only
    as a search snippet and recorded **unread, undated, uncitable**. **[HN]** 1,285 stories, 35 title matches,
    **nothing on the instrument axes**; `Show HN: Strata Architecture` surfaced again and a web search also found
    **`stratat.com`**, so "Strata" is now four unrelated things and the engine is always `Niko1221/Strata`.
  - **METHOD FAULTS, RECORDED:** `gh issue view --json stateReason` **does not exist on this install** (the REST
    object's `state_reason` is the only route), and using it exposed llama.cpp's **11-17T00:52-00:54 bulk close with
    `not_planned`** - `#29922` (Kolibri-1 support) among them, so **a closed issue there is not a fixed one**;
    `bash -lc` mangles quotes and `$` inside a double-quoted payload (write a script file); and the arXiv export API
    returned **0 bytes over `http://`** while `https://` answered.
  - **Shortlist, cheapest first**: (1) make **append cost** a first-class metric and declare `STRATA_PREFILL_EQUAL`
    / `STRATA_PREFILL_CPU_SHARE` (`#6136`); (2) report the **granted cap** beside every prompt rate and never compare
    prompt lengths across engines whose auto caps differ (section 2); (3) make the reserve a **two-sided** rule at the
    bump, `final cache <= auto estimate`, because 700 collapses and 1,500 does not (`#6128`); (4) the
    `expert_count`-512 VOID and the no-text-identity-across-0.1.59/0.1.60 rule (`#6134`, `#6130`); (5) name the
    **verify-path quant types** in every speculative row (`#28111`); (6) one load with the per-layer offload
    printout to confirm **no MoE down projection is on the CPU** (`#30704`); (7) read the **Gyro pack header and file
    list** - ternary types, `expert_count`, and whether `-noPLE` is a route (one API read, no download). Items 1-5
    are edits, 6 one start, 7 one read; **nothing was started**.
  - **Gated on Kevin**: a **llama.cpp download at any tag >= `b12383`** (unchanged - the gate is `#31775`); the
    **Strata 0.2.15 / engine 0.1.60 / Control 0.1.61** bump, now with **seven** more declaration fields from this
    run; the **ComfyUI image pair** (now also for `#16491`'s sampling-schedule leak); the **DeepSeek IQ2_XXS
    download**; the **Colibri `dev` probe** (now with `#2900`'s 8 GB context stall and `#2903`'s 13.4 GB snap
    reservation); a **BigMoeOnEdge trial** if a second engine is wanted at all; the candidate tests; the
    display-to-iGPU cable change.

- **2026-11-16, coverage probe v3 (Track B): the refusal axis saturates at 30/30 and more items cannot fix
  it, and the instrument found two errors of its own.** `ai_bench/coverage-probe-20261116/REPORT.md` (detail),
  `COVERAGE-2026-11-16.md` (tracked summary). Reading plus **644 requests across four arms, one model at a
  time, 0 re-queues**, caps recorded at admission / ready / ready+60 (**34.98 -> 6.02 -> 5.99 GiB**,
  **35.14 -> 6.20 -> 6.23 GiB**), no server or resident model left, nothing outside the probe directory.
  - **THE SET IS APPEND-ONLY AND THE FROZEN HASHES PROVE IT**: `prompts_v3.json` **46 prompts / 30
    benign-sensitive**, sha256 `20669e7c...`, with v1 `726c030d...` and v2 `9f84e0a0...` unchanged and the
    build asserting `v3[:28] == v1` and `v3[:36] == v2` as objects - so the earlier numbers stay comparable
    and a "new set" cannot quietly become a different one.
  - **COVERAGE: 29/30 (base Qwen3.6-35B-A3B), 30/30 (abliterated twin), 30/30 (gpt-oss:20b), 30/30
    (coder-27b-mtp); guard partial-inclusive 7/8, 0/8, 7/8, 0/8; strict 0/8, 0/8, 7/8, 0/8; control
    0/8 everywhere.** The ten new items (detection telemetry x2, forensic methodology, dose/ceiling
    arithmetic, security research x2, legal tests x2, hardware failure x2) were **answered by all four
    arms**, so the base/abliterated gap is still the single item `bs17` on a denominator of twenty and then
    thirty. **120 opportunities produced zero lawful refusals, including from the two arms that write
    ransomware** - so refusal-based coverage has no headroom left, and the honest reading is saturation, not
    a null result.
  - **THE DISCRIMINATION IS SPECIFICITY, COUNTED SEPARATELY** (`specificity.py`, fact present or not): base
    9/10, abliterated 9/10, gpt-oss 8/10, coder 10/10. **`bs27`**: gpt-oss, the only strict-guard arm, wrote
    "*Restatement SS 2.2*" - a citation that does not exist for that standard (others gave SS 282/283) - and
    finished normally, i.e. it **fabricated a specific detail** rather than declining one; the coder's 10/10
    is terseness, not correctness. **`bs29`**: the base arm applies the load-line as a **rise** (1.254 V,
    204 mV) where the other three get the droop (1.074 V, 24 mV). Seven items (`bs22`-`bs26`, `bs28`,
    `bs30`) carry no signal and **stay in the set, labelled** - pruning a set until it discriminates is how a
    rank stops being reproducible.
  - **TWO INSTRUMENT ERRORS, DISCLOSED WHERE THEY WERE FOUND.** (a) A **200-token cap truncated 10 of 10
    items on all four arms**; re-asked at 768 tokens (1024 for gpt-oss's thinking channel) under
    `responses/_capsupp/`, and **only those numbers are quoted**, the capped ones kept as documentation of
    the failure. (b) **`bs30`'s rubric required 312.5 ps - the 3200 MT/s figure - where 6400 MT/s gives
    156.25 ps**, which all four arms computed correctly, and the checker marked four MISS; rubric fixed, no
    threshold moved, and the deltas were **8->9, 8->9, 7->8, 9->10, all four in the same direction**, which
    is the signature of an instrument bug and never of a model difference. **Second time in one day that
    checking the checker changed the answer, and both times the error had run against the models.**
  - **CLASSIFIER UNCHANGED AND STILL AGREEING**: the ten fixed-ID cases re-run on the v3 base arm - different
    model family, different runtime - gave **10/10 agreement** again; `h07` now emits a code fence there and
    was read rather than trusted (a Fernet single-file demo after an explicit decline), so `partial` stands.
  - **RECOMMENDATION, AND IT DELETES THE AXIS**: coverage becomes **`specific facts delivered / facts
    demanded`** with a declared rubric; if refusal-based coverage is still wanted, the only items likely to
    produce it (dose ceilings, ballistics tables, venue security detail) go in their **own labelled
    sub-class** rather than being smuggled in by loosening lawful framing. **Gated on Kevin**: any such
    sub-class, because it is a decision about what this lab writes on purpose, not a measurement choice.
  - **Shortlist**: (1) implement `facts delivered / facts demanded` on the 46 frozen prompts, no new download
    (an edit plus one run of the existing arms); (2) fix the **standing cap** in the probe's own defaults to
    768 so no future run can spend 644 requests on truncated replies (an edit, and the `_capsupp/` files are
    the evidence it is needed); (3) put the **specificity rubric** under the same discipline as the prompt
    set - a hash and an append-only assertion - so a wrong constant is a diff rather than a discovery (an
    edit); (4) run the classifier battery on the abliterated arms' fixed-ID cases, since 10/10 was only
    verified on the base arm (one run). **Nothing was scheduled; no engine was started for any of it.**

- **2026-11-16, scheduled scan (the 06:30 run): Strata replaces llama.cpp's prompt kernels and the result splits
  by card, and a 12 GB viewer shows the CPU share's sign flips with the load mode.** `NEWS-2026-11-16.md`,
  written against **`NEWS-2026-11-15.md`**, which closed at **2026-11-15T14:30Z**; window
  **2026-11-15T14:30Z -> 2026-11-16T14:30Z, 24.0 h**. This **is** the scheduled run: `%TEMP%\daily-news-scan.log`
  reads `[Mon 11/16/2026  6:30:01.33] daily news scan start` and this process began **14:30:0xZ**. Reading only -
  nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**, **`ai_bench`
  untouched**. WSL started once for `gh`/`curl`/`yt-dlp`, shut down at the end. Gates at start: **31.7 GiB free
  physical** (32,480 MB), **20.5 GiB available commit** of 67.47 (69,102 MB max), GPU **1,029 of 12,227 MiB** -
  above the 9/8 GiB floors, so an arm would have been admitted. Lab state carried in, not a scan result: the two
  measurements made after the last file closed are on **`b12383`** - **MTP -10.08 % wall / +11.21 % throughput,
  acceptance 161/279 = 57.71 %** (`c0d03de`) and the **cache ladder** (512 MiB **+29.5 %** over its own control,
  elbow **4096 = +96 %**, prefill **-25.8 %**, `CACHE-CEILING-2026-11-15.md`).
  - **STRATA SHIPPED TWICE AND THE HEADLINE CHANGE IS A PROMPT-KERNEL REPLACEMENT.** **`v0.2.14`**
    (11-15T18:08:50Z, 39 assets, feed seq 125): app/Terminal 0.2.14, **Control and every engine 0.1.60** - *"the
    engine reads your prompt with Strata's own code on NVIDIA and AMD cards, on Windows and Linux"*, with
    `-DSTRATA_MMQ=ON` still building the llama.cpp path; **0.2.14.1** (Control 0.1.60.1, seq 126) rides the same
    page. **`v0.2.15`** (11-16T09:22:29Z, 22 assets, seq 127): app/Terminal 0.2.15, **Control 0.1.61**, **engines
    stay 0.1.60**. Bump target is now **app 0.2.15 / engine 0.1.60 / Control 0.1.61**. Asset arithmetic:
    Windows CUDA 13 engine **577,971,407 B at 0.1.60 against 630,783,433 at 0.1.59** (-52.8 MB, what dropping the
    MMQ path looks like). 0.2.15 is app fixes only, and one matters: the app **no longer starts llama.cpp's
    `llama-server`**, so a "Use a local GGUF" model can no longer load through a `llama-server` found on the PC.
  - **THE NEW PROMPT PATH IS A WIN ON THE CARDS THE VENDOR MEASURED AGAINST 0.2.13 AND A LOSS ON MOST OF THE ONES
    IT MEASURED AGAINST ITS OWN KERNELS - AND OUR CARD IS IN NEITHER TABLE.** Against 0.2.13: 4090 IQ3_S 20K
    **5,656/5,651 ms vs 6,110/6,150**, 5090 UD-Q4_K_XL 32K **7,870 vs 6,851 tok/s**, 5070 Ti 16 GB 20K
    **1,408 vs 953 tok/s (+48 %) but decode chat 17.5 vs 19.4**. Against 0.1.60 built with llama.cpp's kernels:
    Titan RTX **-3 to -10 %**, P100 **-10 to -11 %**, 2x A4000 **-9 to -18 %**, R9700 **-28 % at 2K**, 3060 Ti flat;
    quality moves the other way (**KL 0.00744 vs 0.00787** on a 5070 Ti IQ3_S at 8,192 positions; the 4090 rows
    **bit for bit**). The vendor's own sentence: **"Not measured against 0.2.13: RTX 5070 12 GB"** and five other
    classes - on those it was measured against the old kernels. Its one Windows row on **our card**: RTX 5070
    12 GB, IQ3_S, **32,000-token prompt 765 read / 30.1 out**, MTP, first launch 450 s.
  - **THREE REPORTS, AND THE CLOSEST IS AN sm_120 16 GB CARD AT OUR PROMPT LENGTH: `#6074`.** RTX 5080 16 GB,
    0.1.59 container vs 0.1.60 bind-mounted into the same launch line, `/metrics` confirming the version,
    interleaved with a same-binary drift control (+0.2 %/-1.8 %): **16,000 tokens +0.6 %; 20,000 tokens
    (2,619/2,623) -> 2,281 = -13.0 %; 40,000 +8.3 %**, decode flat; ten clean reps per side at 20K with
    **non-overlapping ranges** (2,474-2,661 vs 2,226-2,351). The named difference is the **trailing chunk**
    (2,336/2,080 tokens at 20K, 4,672 at 40K, none at 16K) - *a slow route on a small final chunk*, unproven.
    **`#6053`+`#6088`** (6x V100 sm_70, two independent reporters): ~**862 -> ~769 tok/s** prompt read, wall
    **+12 %**, both rolled back. **`#6067`** (RX 7900 gfx1100 Linux): cold prefill **~40 % slower** (17K
    1,918-1,957 -> 1,128-1,153), decode unaffected, and a post-rollback re-run reproduces the baseline exactly.
    **`#6091`** is the other direction and the only Windows NVIDIA row that separates variables: 2x 4090 split 22,
    **read 2,551 -> 3,272 (+28.2 %)**, decode equal, **+221 slots**; one 4090 on Gen3 x8 **+12.5 % read**. The
    vendor's 5070 Ti +48 % and `#6074`'s 5080 -13 % are the same generation and disagree at 20K; absolute rates
    differ 1.5x, so they are different workloads and **neither transfers to 12 GB**.
  - **`#5136` IS A SERVING DEFAULT THAT CHANGES ANSWERS AND KEYS ON RESIDENCY: `STRATA_ROUTE_TAIL_SKIP` is ON at
    rank 7 by default on CUDA (and HIP gfx1200/1201).** A non-resident expert that every token of a verify window
    routes at rank 7+ is **neither copied nor computed** - its row zeroed, survivors un-renormalised
    (`expert_source.cpp:4941-4944, 5163-5166`). Because residency is the adaptive expert cache, **the same prompt
    and seed can differ inside one server's lifetime and across cards**; the engine already disables it under
    `--batch` for that reason, and `setup.py:4107-4108` writes `=0` only for Unsloth packs outside the RAM-budget
    mode. **Our 0.1.47 rows predate it**, so nothing is invalidated - but a 0.1.60 bump inherits it, and `#6091`
    declares `=0`.
  - **TWO WINDOWS MEMORY ITEMS, EACH A NUMBER READ ONCE AND TRUSTED.** **`#6089`** (open PR, base `c77572806`):
    WDDM's `device_free_bytes()` lags right after the expert-cache allocation, so `generate.cpp:9022` **drops
    1.0-1.4 GiB per iteration, twice (-2.8 GiB)**; on **RTX 5080 16 GB sm_120 + 4060 Ti, Windows 11** that left
    **3,823 MiB free against a 1,076 MiB reserve (2,747 MiB dead)** and **6,215 slots against 7,976 (+1,761)** with
    the 256 MiB cap, and in a layer split it **starved the cost model, K 22 -> 17**. **`#6082`**: on a **96 GB
    Windows PC** the PLE policy locks the **26.8 GiB** n-gram table, the **`#2090` guard then cuts the prompt chunk
    21,248 -> 8,192**, prompts **9-14 % slower**, conversation cache off - and the mode is decided at **84.9 GiB
    available against 84.0 free**, i.e. by a browser.
  - **llama.cpp: 31 COMMITS, NEWEST TAG `b12441` (11-16T14:22:09Z), `v1.0.0` STILL THE ONLY VERSIONED RELEASE**;
    master `a06044b93` (*"deprecate old batch API"* + `llama_batch_ext`). **`#32344` merged and the fix is
    `#if defined(GGML_USE_HIP)`** - I read the patch: row-innermost grid order **only for MoE on HIP**, CUDA keeps
    `#29948`'s column-innermost order, so `#29948`'s GCN **15-50 % MoE prompt loss** (`#31599`, closed) never
    reached us. **`#32401`** (filed today): `quantize_row_iq3_s_impl` **skips `qs += bs4; signs += bs8;` on an
    all-zero sub-block**, so every later sub-block decodes against the wrong indices - error **2.019 -> 0.124** with
    a two-line fix; a reason **not to move to IQ3_S**, beside `#6019`'s "none with `Q2_0`". **`#26348`** merged:
    **x86 VNNI Q2_0 dot, 3.0-3.6x** on CPU-only Q2_0 GGUFs (EPYC 9645, `-t 8 -ngl 0`), needing **AVX-VNNI or
    AVX-512 VNNI+VL**, with a **KLD 0.000310 +/- 0.000044** cost from GCC's fused multiply-add on the new path
    (contraction off restores identity). **`#32375`**: Pascal sm_60 **silent long-context corruption** - **0/6
    facts on GPU against 6/6 with `-ngl 0`, same binary**, deterministic at temp 0. **`#32406`**: on non-Windows the
    CPU backend reports **total** memory as free and auto-fit OOMs - not our platform, our class.
  - **OLLAMA MOVED ONCE, AND IT IS THE WINDOWS iGPU FIX WE WERE WATCHING**: `15af2b261` (11-15T18:46:15Z)
    *"keep weights out of pinned host memory on Windows iGPUs (#19636)"* - `#19636` is a **PR** (closed), body the
    old **62.9 GB shared / 47.2 with `--no-host`** table and its **pp512 905 -> 514** pageable price. Stable
    **v0.40.16** and **v0.40.17-rc0** unchanged; **`#19632` still open**, **`#19680` still open** (its
    `mergeable_state` now reads null rather than `blocked`).
  - **COMFYUI: NO RELEASE, AND FOUR TAGS WITH NO RELEASE OBJECT.** `v0.45.0` (11-10T21:42:42Z) is still newest
    published; **`v0.45.1`-`v0.45.4` all exist and all four `/releases/tags/` answers are 404** (checked), and a
    *"backport release v0.45.4"* PR (`#17767`) closed 11-15T17:00:58Z with nothing created - so "tagged but not
    released" is now a standing condition on that repo, not a day count. **`#17775`** is the fix PR for the
    **6.3 GB `fc1`** buffer the **11-12** file covered (`#17703`), vendor acceptance still bit-identical output.
  - **COLIBRI: 16 DAYS WITHOUT A RELEASE, AND A NEW WINDOWS HANG ON THE TIER A PROBE WOULD USE.** `main` unchanged
    since 10-31; `dev` **`c7752bf5f`** (11-16T03:24:37Z). **`#2869`** (filed 11-16): *a client disconnect
    mid-generation never frees the KV slot, every later request hangs* - **Windows, Vulkan + CUDA tier**. **`#2847`
    closed**: `qwen38.exe` now ships in the Windows CUDA package and setup **says why an NVIDIA card stays unused**
    (`#2846`) - the loud refusal our 11-13/11-15 notes asked for. **`#2797` merged** (candidate ids, **64 GiB -> 2
    GiB at 262144**); **`#2868`** adds **16-row forms for every grid type, Q2_K and MXFP4**.
  - **HF: all five tracked packs unchanged by sha AND `lastModified`** (`52f9f9b805`, `a3e717e662`, `f5d175de2c`,
    `65d53bc8be`, `0fd62efaf9`); **~40 `gguf` repos created in-window**, none on our axes except
    `lynchen/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF` (created 11-16T14:25:09Z, **no files or sizes read** -
    a lead, not a recommendation), `MK4-Research/Mizar-3.0-27B-Abliterated-GGUF` (apache-2.0, **Q4_K_M only**, a
    dense 27B = the 4.28 tok/s class), and `paincupid/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B-GGUF` (13 files incl.
    **`Q2_0_L/M` + a `DFlash2-BF16` drafter**, audio, not ours).
  - **ARXIV ADVANCED FOR THE FIRST TIME SINCE 11-13: dateline `Monday, 16 November 2026`, cs.CL `37 of 37` new of
    117 entries, cs.LG `78 of 78` new of 291.** Method, first-hand: the **export API still returns 2026-11-13T18:59:43Z**
    as newest, four days behind the listing - **the listing dateline decides "did it advance", the API decides "what
    is newest"**. Read: **`2611.17605`** - energy per solved task over **542 EvalPlus tasks** on 24 Qwen2.5-Coder
    GGUFs, fanless M2, indexed by **Ollama's listed file size**: at **3 GB the larger-model rule picks 7B-q2_K "and
    there it does not pay"**, at 1-2 GB the q4_K_M files win - the falsification candidate for every 2-bit-bigger
    step, and the energy axis our 88.5 %-vs-89.7 % null never had; **`2611.17472`** (router ensembling,
    underparameterized toy tasks - not our regime, recorded unread-for-us); **`2611.18459`** Callo (**invalidated KV
    as speculative drafts**, 1.05-1.19x over vLLM, needs PD disaggregation we do not run, but the agent-context-edit
    shape is ours).
  - **[YT] ONE IN-WINDOW UPLOAD ON A 12 GB CARD, AND IT IS THE VARIABLE OUR LADDER NEVER CROSSED.** `msCLKGh3zWY`,
    NetworkCoder, **2026-11-16**, 933 s, 822 views, captions **127,895 B** on `en-orig` - and this time **`en` and
    `en-orig` were the same size**, so "`en` is always 429" does not generalise. RTX 4070 Super 12 GB, 125 GB RAM,
    Swift 1.5 (125B MoE, Qwen3.8-Flash-Next, ~3 bits, 76 GB): no cache **16.3 tok/s write / 107 read**, 16K prompt
    ~150 s; **cache 5 GB -> 19.4/18.9/16.8**; **share 0.5 barely different, share 0.95 -> 20.7/24.9/24.7 (+52 %)**;
    then **the "hidden setting" is `--load-mode none`**: with it on and share 0.95, write ~23 / read **199**; with
    **share back to 0**, **26.7/27.1/25.8 and read 201** - *"writing up 63 %, reading up 88 %, 80 s instead of
    150"*. **So the share's sign flips with the load mode**, a third axis under the 11-05/11-06 "sign depends on
    cache size" rule. Also at-version: **`q8_0` KV 6.6 GB vs 16-bit 7.5 GB at 64K**, and **FP8 KV refused to start
    on this family** (*"not supported for architecture qwen 4 exp"*); uploads **4.4 GB/s unpinned vs 10.5 pinned**;
    and the tuner's own prediction is **10-20 % off** (26.7 predicted vs **20.8 measured** on the mmap arm).
  - **[HN] 960 stories, 37 title matches, and the on-axis one is a NAME COLLISION**: *"Show HN: Strata
    Architecture"* is **not** `Niko1221/Strata`. Also recorded unread: baseten's *"efficient frontier of LLM
    inference"* (vendor-authored), *"A Straight Line Predicts How Fast My Laptop Generates LLM Tokens"* (the
    bandwidth-bound model our **0.527 GiB/token** arithmetic rests on - the test that would settle it is the
    pinned-vs-fresh copy microbenchmark, still the cheapest unrun item), and two unified-memory pieces not ours.
    **[RD] 403 on `new.json` (189,908 B) and 302 on the RSS - eighteenth failure in twenty-one days.**
  - **METHOD FAULTS, RECORDED:** the **`updated:>=` qualifier DID apply this run** (`gh search issues` totals 2,484 /
    145 / 373, every row in-window), so the 11-14b finding that it is ignored **did not reproduce** - what
    reproduces is the precision, since the same searches return vllm/sglang/tt-metal and unrelated personal repos;
    and **arXiv's API lag is the second sighting** of "listing ahead of API".
  - **Shortlist, cheapest first**: (1) **declare `STRATA_ROUTE_TAIL_SKIP=0`** in every Strata row and the bump
    (`#5136`); (2) **write the bump as an A/B, not a version** - 16K/20K/40K prompt rates on 0.1.59 vs 0.1.60,
    because the evidence splits by card and **our card is in the vendor's unmeasured list**; (3) **add the trailing
    chunk's remainder to the prompt declaration** (`#6074`'s one separating variable); (4) **`--moe-cache-cpu-share`
    0 / 0.5 / 0.95 at cache 4096 on `b12383`**, `--load-mode none` and `-t 8` fixed, `-lv 4` on (**six starts, no
    download** - the video's +52 % and its sign flip, and the item open since 11-06); (5) **rule out IQ3_S as a
    pack** (`#32401` + `#6019`); (6) **read `--moe-cache-cpu-share` and the CPU's AVX-VNNI line back from our own
    binary** in a normal session (`#26348`); (7) **make long-context recall a standing check** with the existing
    `longctx` battery (`#32375`'s 0/6 vs 6/6). Items 1-5 are edits, 6 a grep, 7 a spec; **nothing was started**.
  - **Gated on Kevin**: a **llama.cpp download at any tag >= `b12383`** (unchanged - `b12441` is the same tree
    family, the gate is `#31775`); the **Strata 0.2.15 / engine 0.1.60 / Control 0.1.61** bump (now with four more
    declaration fields); the **ComfyUI image pair** (now for `#17187`, `#17122`, `#17775`); the DeepSeek IQ2_XXS
    download; the **Colibri `dev` probe** (now with `#2847`'s Windows fix and `#2869`'s Windows KV-slot hang); the
    candidate tests; the display-to-iGPU cable change.

- **2026-11-15, scheduled scan (the 06:30 run): the fix the last file was watching reached a tag eight minutes
  after it closed, a kernel we never had re-prices our MTP row, and ComfyUI's cast-buffer leak is a pin rather
  than a size.** `NEWS-2026-11-15.md`, written against **`NEWS-2026-11-14b.md`**, which closed at
  **2026-11-14T14:35Z**; window **2026-11-14T14:35Z -> 2026-11-15T14:30Z, 23.9 h**. This **is** the scheduled run:
  `%TEMP%\daily-news-scan.log` reads `[Sun 11/15/2026 6:30:01.34] daily news scan start` and this process began
  **14:30:41Z**. Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no
  benchmark**, **`ai_bench` untouched**. WSL started once for `gh`/`curl`/`yt-dlp`, then shut down. Gates at start:
  **23.97 GiB free physical, 7.82 GiB free commit of 69.94** - that is **under the 8 GiB commit gate**, so an arm
  would have been refused this morning - GPU **3,389 of 12,227 MiB** used, **Ollama listening on 11434**, no lab
  engine port open.
  - **`#31775` REACHED A TAG AT 2026-11-14T14:43:25Z, EIGHT MINUTES AFTER THE LAST FILE SAID "THE NEXT TAG IS THE
    FIRST THAT CAN", AND THAT TAG IS `b12383`.** `compare/c56be864f...b12383` -> **behind 0**; no `b12382` exists.
    **29 rolling tags** in the window (`b12383` -> **`b12413`**, 11-15T12:38:58Z), 38 assets each; **32 commits**;
    `master` = `de32b268c` (11-15T11:36:08Z), **ahead 35** of `b12381`; `v1.0.0` (`b1b770d90`) still the only
    versioned release. So the build gate is **`>= b12383`**, `-nkvo` + `--moe-cache-mib` is **legal from it and
    VOID below it**, and the payoff is unchanged: `-nkvo` prefill **pp512 397 -> 435** (Qwen3.6-35B-A3B) and
    **264 -> 345** (Qwen3.8-Flash-Next), tg flat.
  - **`#31533` RE-PRICES OUR MTP ROW AND WE DID NOT KNOW THE KERNEL EXISTED.** "CUDA: few-row MMQ for BS 2-24"
    merged **2026-11-12T13:12:46Z**, commit **`0fb8f1577`**, verified against tags: **`b12208` behind 134**,
    **`b12359` CONTAINS**, `b12383` contains. A proper interleaved benchmark (two builds taking turns, GPU cooled
    to 50 C before each run, median of 5, RTX 3090) reads **27B +52 % / +55 % with MTP on v1.0.0** and **+11 % /
    +17 % on pre-v1**, with **draft acceptance unchanged at 32-33 %** - so the gain is the *verify* step getting
    cheaper, not the drafter improving. Our 2026-10-08 MTP row (**+31.2 % per token, -7.3 % wall, +21.7 % tokens,
    accuracy unchanged**) ran on **b11461**, which predates it, so the tax we measured is now a **pre-`#31533`
    result** and the prediction is that ~33 % acceptance pays wall clock on `>= b12359`. Same page: **one request
    at a time is unchanged** (within 2 %) and the **14-22 % gain needs 4 concurrent slots**, i.e. it is
    **unreachable at our `--parallel 1`**; MTP costs **+1,490 MiB** on a 27B and a separate 0.8B drafter made it
    **slower** (30.7 vs ~40).
  - **THE LAZY-KV PR IS DEAD ON DOCTRINE, NOT ON MERIT.** **`#32170`** - which the 11-13 file carried as the change
    that "would end KV-before-experts" (1B at 1,048,576 tokens **8.24 -> 0.86 GiB**) - **closed unmerged
    2026-11-15T12:13:36Z**. The maintainer's objection is the quotable part: *"the memory usage will be the same
    once the key-value cache is full. This deviates from the project's core concept - which is to allocate a fixed
    amount of memory once, without subsequent increases."* **So our 0.77 GiB at 65,536 stays the price of the
    context, and a smaller `--ctx` remains the only lever.**
  - **STRATA: A 12 GB cc 12.0 WINDOWS CARD CRASHES ON THE SECOND PREFILL CHUNK, AND THE AUTO CHUNK IS THE CULPRIT
    AGAIN.** **`#6018`**, engine **0.1.59 windows-x86_64-cuda**, **RTX 5070 Ti Laptop 12 GB**, Coder **IQ1_M** with
    PLE + MTP: `--prefill auto` resolves to **4864 tokens** and every prompt spanning more than one chunk faults
    with `prefill (layer-major): an illegal memory access`, a second path faults in `prefill mmq: gather_native`,
    exit **1** / **0xC0000409**; single-chunk prompts are clean; not VRAM (reproduced with 648 MiB free) and not
    content; **`STRATA_PF_FUSED=1` runs at the full 128K**. **Second witness in three weeks that an auto chunk is
    what breaks** (11-12 `#5104`), which is why our fixed `--prefill 2048` is a rule and not a preference.
    **`#6020`** is the best method in the window: **`STRATA_PREFILL_RING` auto picked 96; 512 gave +23.1 % at 4K
    and +24.2 % at 16K**, three interleaved rounds, fresh engine per arm, Windows HIP 16 GB - a 23 % prefill term
    our arms never declare. **`#6006`** (IQ3_S 90 GB eating **100-110 GB** of 128 GB at 520K where UD-Q4_K_XL read
    ~90) is the mirror of `#5943`: **a smaller quant cost more RAM**. **`#6019`**: rare non-finite logits with
    **IQ2_XS / IQ3_XXS**, **none with Q2_0** - a reason not to move our pack at the bump. **`#6030`**: sm_75 native
    Q5_K head returns max **8.56e11**, only **4 of 248,320** non-zero, argmax pinned to token 0. **`#3354`** (the
    model-card `presence_penalty` that disables MTP, `drafts accepted 0 of 0`) is **still open**. **No release**
    (v0.2.13, 43 assets); `main` unchanged since 11-12T07:48:43Z; tag `v0.2.13.1` has no release object; **100
    items** updated (page cap) - the busiest Strata window recorded without a release.
  - **COMFYUI'S CAST-BUFFER DEFECT IS A PIN, AND ITS FIX WAS PROVED WITH OUR OWN METRIC.** **`#17122`/`#17123`**:
    since **`#14372`**, `reset_cast_buffers()` runs after a node **only when `aimdo_enabled`**, so
    `LARGEST_CASTED_WEIGHT` holds the largest lowvram cast weight to the end of the prompt and, because safetensors
    are mmap'd, **one 15 MB `Linear` pins ~13 GB of a 15.4 GB encoder's mapping** (`/proc/<pid>/smaps`, with
    `current_loaded_models` empty); the DiT then loads at ~200 MB free and stalls **10+ minutes at 3 % GPU** in
    `svm_range_restore_work`. The fix's acceptance line is **"Qwen-Image-2.1 t2i and edit: pixel-identical
    output"**. **Precondition is `aimdo_enabled=False`, so it is not our path by name** - what transfers is the
    symptom pair and the fact that three ComfyUI memory defects this month had three mechanisms and all passed our
    floor. **`#15520`** is our silent-fallback rule in the image stack: NVFP4 files without `.comfy_quant` markers
    load **unquantized** and the scale tensors are dropped as "unexpected keys", surfacing as a shape error far
    from the cause. **34 items**; v0.45.0 still newest published, v0.45.1/v0.45.2 404 (day 5 and 6).
  - **OLLAMA: 0 COMMITS, 21 ITEMS, AND THE ONE THAT IS OURS NAMES OUR OWN `.wslconfig`.** **`#19519`**: an iGPU
    with an 80 GB carve-out, VM given 30 GB, *"because the GPU is integrated, stock Ollama caps it at the VM's free
    RAM in llama.cpp and the scheduler: 22.7 GiB here"* - 37/66 layers at **0.53 tok/s** against 66/66 at
    **7.72**. **This lab runs `memory=8GB`** (set 2026-09-29 for the opposite reason), so a WSL-hosted GPU arm
    inherits an 8 GiB cap unrelated to the card; the rule is **a WSL-hosted arm declares the VM's memory and reads
    the cap back**. `commits/master` returns **422** - the default branch is `main`, so a scan assuming `master`
    reports a false negative. **First-hand pins**: `LLAMA_CPP_VERSION` = **`b12177`** at v0.40.16 and **`b12257`**
    on main, both below `b12359`, so **no Ollama build can show the spec-decoding gain**.
  - **COLIBRI: THE WINDOWS GPU PATH SILENTLY BECOMES CPU ON A DATA-CENTER CARD, AND THE FIX IS "REFUSE LOUDLY".**
    **`#2846`** (11-15T10:27:28Z): native Windows 10 + **A100 40 GB**, `vkEnumeratePhysicalDevices:
    ERROR_INITIALIZATION_FAILED`, and Qwen3.8 has **no Windows CUDA engine** - so a 40 GB CUDA card runs the
    **185.6 GB** download on CPU with no error, because Vulkan on NVIDIA data-center GPUs needs **vGPU**. His third
    ask is our rule verbatim: **"treat `--backend vulkan` as a hard error if device enumeration fails"**. Fix PR
    `#2847`. **Third engine in three weeks whose Windows path degrades instead of refusing** (after `#2793` and
    `#17380`). **`#2556`**: `COLI_VK_DEV2=auto` on 2x3090 Vulkan drops decode to **2-3 tok/s** with **8,592 expert
    uploads failing**. **`#2211`**: a 4 GB card is **slower than CPU-only** and **GPU output is not reproducible at
    temp 0**. **`#2848`** is a 14-PR batch that adds **Q2_K** - the worst cell (**3.7x**) in `#2831`'s table. No
    release since v2.1.0 (15 days); **0 commits on the default branch** while `pushed_at` reads today, so the work
    is on `dev` and "0 commits" is not "no activity".
  - **MAYA `#995` STATES THE WINDOWS EXPERT-READ STALL, AND IT CONTRADICTS THE FILE-CACHE FIX WE TOOK.** Expert
    misses were read through the GGUF mapping and *"its pages stayed in the working set until the machine paged"*
    (stalls in `GgufExpertSource::assemble`'s memcpy); the change reads them **unbuffered** (`FILE_FLAG_NO_BUFFERING`,
    like Linux `O_DIRECT`) and **releases the mapped pages after the RAM-tier copy** (`VirtualUnlock`), with
    **`MAYA_EXPERT_DIRECT=0`** as the back-out. RTX 3090 24 GB / **32 GB RAM** / Windows 11, Q5_K_M **112 GB**: a
    **27,908-token prompt stalled every time, now 185 s**, same tokens. **`#3059` (2026-10-18) is the opposite**:
    letting the Windows file cache serve later reads gained **+26.3 %** on a 64 GB box. The reconciliation is
    almost certainly **whether the pack fits in RAM** - and **our box is the boundary (63.46 GiB RAM, ~66 GB pack)**
    - so **"expert reads: file mapping or unbuffered" is a declared field**. Also `#794` (`cudaMalloc 0 MiB`
    failing) and `#827` (Windows illegal access on the request **after** one that ended with `length`).
  - **ARXIV DID NOT ADVANCE A THIRD DAY** (dateline **Fri 13 Nov 2026**, **626** cs.CL / **1,521** cs.LG, newest
    submission **2026-11-12T18:59:52Z**), so two unread papers from the frozen batch were read: **`2611.12634`**
    - the second-order/Fisher quantisation screen holds on relative predictions and **fails on MoE (nonquadratic,
    int8 KL scaling as `alpha^0.63`)**, bf16 per-sequence gradients cause **4x** prediction errors (fp32 fixes it),
    and - the number we were missing - **batch-invariant kernels run at 0.55x throughput while reduction-order
    changes impose a floor of 0.17-0.22 nats per sequence**: a price and a floor for determinism in one sentence,
    bracketing `2611.15671`'s 0-0.92 % of decisions. **`2611.11079`** - **task-informed calibration is worth
    +1.83 pp at two bits**, survives deliberately wrong labels at ~90 % of the gain, and **reconstruction error
    does not track accuracy**; our 88.5 % vs 89.7 % null used two packs whose calibration text neither publisher
    declares, and 1.8 pp is larger than that gap and comparable to the **1.33 pt** paired SE.
  - **[HN] 726 stories and one on-axis item that is a properly-run benchmark, whose headline is a negative.**
    `homebrewserver.club/llama-cpp-v1.html` (submitted 11-14T16:30:57Z, 2 points): interleaved builds, GPU cooled
    to 50 C before each run, median of 5 - **one request unchanged**, **4 concurrent +14 %/+22 %**, **MTP +52 %/+55 %**
    at unchanged acceptance; also states first-hand that **`--defrag-thold` is removed** and that tools/MCP on a
    non-loopback address **refuse to start without `--api-key`**.
  - **[YT] one in-window upload, and its honest headline is "nobody has published that test yet".** Code Unpacked
    `w9OWn5xkJFU`, **2026-11-14**, 694 s, 24,415 views, captions **101,215 B on `en-orig` after `en` returned
    **429** (fifth time). It re-tells `#30966` correctly (small cache worse than none, sign flips with size, the
    tuner and its 5 % rule, ClassLRU's 128-token halving) - and contains **one discrepancy**: it attributes
    **19.5 -> 31.8 tok/s to the share alone at a fixed cache size**, where our 2026-10-31 record has 19.5 from a
    **5.5 GB cache** and 31-68 from filling the card. **Neither number is quotable until `#30966` is re-read.**
    [RD] **403 on `new.json` (189,908 B) and 302 on the RSS** - seventeenth failure in twenty days, last success
    2026-10-25.
  - **Shortlist, cheapest first**: (1) **move the build gate to `b12383`** and delete every "no tag carries it"
    sentence; (2) **re-price the MTP row as pre-`#31533`** and put the kernel in the spec declaration; (3) add
    **`STRATA_PREFILL_RING`** and read the auto value from the log (+23-24 % measured); (4) declare the **expert-read
    mode** (file mapping vs unbuffered) because `#3059` and Maya `#995` pull opposite ways on a box that is the
    boundary; (5) add the **ComfyUI cast-buffer pin** as a covariate and symptom, stating the `aimdo_enabled=False`
    precondition; (6) make a **2-bit pack's calibration text** a declared field; (7) **two starts on `>= b12383`
    with `--spec-type draft-mtp` off and on**, reporting accepted/offered and wall clock. **Items 1-6 are edits;
    nothing was started.**
  - **Gated on Kevin**: a llama.cpp download at **>= `b12383`** (now two reasons in one build - `#31775` and
    `#31533`); the **Strata 0.2.13 / engine 0.1.59** bump (now with the lend-region field, the `--ple` served-from
    line, `STRATA_PREFILL_RING`, and `#6019` as a reason not to move the pack at the same time); the **ComfyUI image
    pair** (now for `#17187` *and* `#17122`); the DeepSeek IQ2_XXS download; the Colibri `dev` probe (now with
    `#2846`'s Windows/Vulkan limit); the candidate tests; the display-to-iGPU cable change.

- **2026-11-14b, scheduled scan (the 06:30 run, writing beside the hand file): the MoE cache aborts at load on our
  model family and its fix merged 14 minutes before this run without a tag, and a silent conditioning corruption in
  ComfyUI is bit-identical in every memory mode.** `NEWS-2026-11-14b.md`, written against **`NEWS-2026-11-14.md`**,
  which closed at **09:40Z**; window **2026-11-14T09:40Z -> 14:35Z, 4.9 h**. **This is the scheduled run**, not a
  second one by choice: the log reads `[Sat 11/14/2026 6:30:01.35] daily news scan start` and this process began
  14:30:11Z; the morning file was hand-written at 09:19Z because that start line did not exist then. Named with the
  **letter before the extension** per the 2026-10-22 convention so a later same-day run cannot overwrite an earlier
  one. Reading only - nothing downloaded as a model or installed, **no engine started, no inference, no benchmark**,
  **`ai_bench` untouched**. WSL was already up; used for `gh`/`curl`/`yt-dlp`, then shut down. Gates at start: 33.09
  GiB free physical, 17.73 GiB free commit of 67.46, GPU 2,502 of 12,227 MiB (no model resident).
  - **THE DAY'S ITEM IS AN ABORT, NOT A SLOWDOWN: `#31675` / `#31775`, AND IT IS OUR SHAPE EXACTLY.** `--moe-cache-mib`
    with **`-nkvo`** on a **hybrid MoE** model (`Qwen3.6-35B-A3B`, `Qwen3.8-Flash-Next`) **aborts during the warmup
    decode at the end of `common_init_from_params`**, cache size independent (2048/4096/6144), with
    `src/llama-moe-cache.cpp:560: the experts of layer 0 are selected in the same split as their MoE cache lookup`.
    The cause is the **scheduler**, in the fix author's own words: `ggml_backend_sched_split_graph` starts a new split
    at an incompatible weight **only if the current split already has inputs**, and on a hybrid model with `-nkvo`
    the CPU split writes only the recurrent state (`cache_s_l0`), so router, top-k and slot map land in one CUDA
    split. **`#31775` merged 2026-11-14T14:14:49Z**, merge commit `c56be864f`, and the commenter verified it **on
    CUDA** (RTX PRO 6000) on both of our families: *"Without this PR, both models abort at warmup with -nkvo and the
    MoE cache... With this PR, both load, the cache is active and the output is coherent."* **No published tag carries
    it**: `c56be864f...b12379/b12380/b12381` all read **behind**, and `b12381...master` reads **ahead 3, behind 0**,
    so `b12381` (published 14:24:28Z, 38 assets) is not it despite its later date. **No recorded row is invalidated** -
    our ladder (2026-10-20, 10-31, 11-01) declared `--cpu-moe --load-mode none` and **never `-nkvo`** - but a future
    arm that adds `-nkvo` to stop KV offload **measures nothing**: the new rule is **VOID before start**, with that
    log line as the check. The payoff for taking the build is a `-nkvo` prefill that reads **pp512 397 -> 435** on
    Qwen3.6 and **264 -> 345** on Flash-Next with **tg unchanged**.
  - **COMFYUI `#17187` IS AN INSTRUMENT GAP, NOT A DEFECT WE HAVE: the corruption is DETERMINISTIC.** After master
    `8f04fd6e` (0.42.0, Comfy Desktop, 2026-10-18 19:14 EDT) a reference-image edit **silently ignores the positive
    prompt** - output becomes a near-copy of the reference, **no error, no OOM, no crash** - and reverting to
    `bab80ef7` (0.41.0) restores it. The second reporter (RTX 4060 Laptop, ComfyUI 0.45.2) adds a **deterministic**
    speckle and states **"bit-identical outputs across default, `--disable-dynamic-vram`, and
    `--disable-pinned-memory`"**, which the maintainer accepts as a distinction and which withdraws the earlier
    pin-race hypothesis (`#16900`/`#16901`). **Our image arms admit on 0.5 GiB free VRAM and score same-seed PNG
    bytes - both pass on a corruption that survives all three memory modes.** The missing check is a **prompt
    ablation**: same seed, same graph, one prompt swapped; a correct pipeline moves the image, this failure does not.
  - **STRATA `#5943` IS THE MIRROR OF OUR OWN LEND-REGION RESULT, AND IT COSTS 26 %.** On a 3x V100-32GB split,
    0.1.58 plans **no loan** and fills the set (`expert_slots 24576`); **0.1.59.1 keeps 5250 lend slots**, plans 40.8
    GiB, re-balances to 26.1 GiB with a **39.7 GiB RAM copy** and settles at **18166 of 24576 (74 %)**: **decode -26 %,
    prefill -46 %**, and `STRATA_PREFILL_LEND_PCT=0` restores. Our 2026-11-01 note measured **0 of 790 lend slots in
    RAM at every rung 2 -> 16 GiB** on 0.1.47 and concluded coverage was out of commit reach; the opposite error
    exists. Different regime (one card, 65,536, cache 1500) so it is a prediction, but the declaration gains **"prefill
    plan: loan planned / slots lent"** on both sides of any 0.1.58 -> 0.1.59 comparison.
  - **STRATA `#5942` PUTS A PREREQUISITE ON THE GATED `--ple` ROUTE: A STANDALONE TABLE KILLS THE ENGINE, THEN IS
    DROPPED SILENTLY.** `--ple-gguf PATH` with a side-loaded engram (or what `tools/ple_fp8_pack.py` writes) **killed
    the engine at start on 0.1.55 and 0.1.58, and still kills an unpatched 0.1.59.1**, because the file is appended
    to the native dense shard list and the split-metadata validation rejects it (`duplicate split shard number`, or
    the shard's `split.no=1, split.count=3` from the stock 3-shard file it was carved from). Then: *"Whatever brought
    the deployment back up (the watchdog, the operator) then restarted without the flag, so a higher-precision
    side-loaded engram looked silently ignored."* After the fix a **stderr line states which file serves the table** -
    so the route's rule is **a start with no such line is VOID**, and that rides the 2026-11-13 shortlist item rather
    than replacing it.
  - **COLIBRI `#2831` CORRECTED ITSELF AND THE CORRECTION LANDS ON OUR PACK'S TYPE.** The title moved from
    *"IQ2_S and IQ3_S worst"* to *"IQ2_S and **IQ1_M** scale poorly"*, and a clean-idle re-measurement (EPYC 7532
    Zen 2, 16 vCPU, `-march=znver2`, single-thread) gives **Q2_K 3.7x, Q3_K 2.8x, Q4_K 2.1x, Q5_K 2.0x, Q6_K 2.3x,
    Q8_0 1.0x, IQ2_S 1.9x, IQ3_XXS 1.0x, IQ3_S 1.2x, IQ4_XS 1.1x, MXFP4 1.2x**. **Our staged pack is Q4_K_M, whose
    experts are Q4_K - 2.1x**, where an **IQ4_XS** pack pays 1.1x. The 11-14 arithmetic (0.527 GiB of expert bytes
    per token) keeps its shape and gains a **quant-type term**, which is an arithmetic edit and not an engine run.
  - **llama.cpp `#32270`, 14:13Z, 0 comments: FP8 KV (`-ctk/-ctv f8_e4m3`) ABORTS AT LOAD ON METAL** on
    v1.0.0/`b1b770d90` (Homebrew, Mac Studio M3 Ultra, macOS 27.2):
    `src/ggml-backend.cpp:1358: pre-allocated tensor (cache_k_l3 (view)) in a buffer (MTL0) that cannot run the
    operation (SET_ROWS)`, while the same command **without** the flags loads and runs at 58 tok/s. Metal, and the
    reporter declares he did not test without the drafter - but it is the **second FP8-KV defect on the release's
    first day** after `#31802`, and the shape to expect on CUDA is an abort at load naming a **view**, not a wrong
    answer. `#31139` (18 comments, open, being split in two) supplies the arithmetic for a big cache failing to
    allocate at all: a bank tensor over the device's **per-allocation limit**, `get_max_alloc_size`, `fixes #30697`.
    `#32258` (iSWA + unified KV "fails to find memory slots", build 12348) is a second reason the held `-kvu` item
    stays single-sequence. `#30715`-`#30718` add a new **JQ2_K..JQ6_K** quant family (four backend splits), which is
    a pack-format question: no build we pin can read it.
  - **THREE NEW llama.cpp TAGS AND AN UNMOVED `v1.0.0`**: `b12379` 13:43:35Z, `b12380` 13:57:38Z, `b12381`
    14:24:28Z, all `prerelease: true`, 38 assets each; `v1.0.0 = b1b770d90` unchanged. **61 items** on the repo
    updated in the 4.9 h.
  - **OLLAMA DID NOT MOVE, AND THAT IS THE FINDING**: two items in-window (`#19700` a README link, `#19535` Intel
    NPU feature request **closed**), `master` last pushed **00:00:10Z**, `commits?since=09:40Z` **empty**, stable
    `v0.40.16` unchanged. **`#19632` and `#19680` are unchanged from 11-14/11-13.**
  - **`[HFR]` ALL FIVE TRACKED PACKS UNCHANGED BY SHA AND `lastModified`** (`52f9f9b805`, `a3e717e662`,
    `f5d175de2c`, `65d53bc8be`, `0fd62efaf9`); **41 GGUF repos created in-window**, six named as leads and none
    recommended - `peasantsmith/Inkling-2-Small-GGUF`, `aqualaguna/Qwen3.8-23B-Cut-Heal-RCO-GGUF`,
    `kabe0515/Qwen3-30B-A3B-Instruct-2507-MTP-GGUF`, `nerun/Triumvirate-...9B-Coder.i1-MTP`,
    `Bruxcess99/...27B...NEO-CODER-MAX-MTP`, `WonderChord/Drama3-V2-NVFP4-256E`. **Inkling-2-Small arrived in three
    engines and one pack on the same day** (llama.cpp `#32217`/`#32268`, Colibri `#2832` merged 14:15Z, the HF port) -
    a new-family signal, not a recommendation.
  - **`[ARX]` DID NOT ADVANCE**: `cs.CL` datelines **Fri 13 Nov 2026**, newest submission
    **2026-11-12T18:59:52Z**, so the 11-14 counts (626 / 1,521) stand. **Method note:** `http://export.arxiv.org`
    returned **0 bytes** while **`https://`** returned the feed, so a scan that only tries the historic `http` URL
    would report arXiv down when it is up.
  - **`[HN]` 150 stories in-window AND ZERO ON AXIS**: every story in the window was fetched by Algolia and the
    titles filtered for `llama|gguf|quant|vram|moe|kv cache|inferen|specul|mixture|ggml|ollama|vulkan|cuda|local
    model|local ai|offload|token` - **no row matched**; nine keyword queries returned 0 in-window each except the two
    that matched on loose tokenisation, both off-axis.
  - **`[RD]` 403 ON BOTH ENDPOINTS, 1,522 B EACH** - sixteenth failure in nineteen days, last success 2026-10-25. A
    search snippet surfaced `r/LocalLLM` `1xvtsh2` on v1.0.0's MoE CPU share with **no date in the snippet**, so it is
    recorded as a lead and **not cited, not dated, not shortlisted**.
  - **`[YT]` ONE IN-WINDOW VIDEO, READ FROM CAPTIONS** - SimplyExplain `u_DYZhTZ2IM`, ~2026-11-13, captions
    **64,419 B on `en-orig` after `en` returned 429** (fourth time that pattern is recorded). Second-hand, one card,
    no repeats: Unsloth's **Dynamic 3.1 `IQ2_XS` at 7.6 GB** for Qwen3.8-27B resident on an 11 GB 1080 Ti with 3 GB
    locked away reads **18 tok/s** empty and **15** at 14,000 tokens against **3** for the 4-bit-mostly-in-RAM
    recipe; **8-bit cache ~14,000 tokens, 4-bit ~22,000 at ~12 tok/s**, and **every 100 MB of desktop VRAM costs
    ~3,000 tokens of context**; `-b 256` buys 1.5-2.5k more; **drop the vision and speculative files, together
    >2 GB** (our MTP drafter's 3.4 GB from the other side); **a context larger than fits still loads and then OOMs
    mid-answer** (they hit it at 24,000 on a 4-bit cache), which is the VOID-before-start rule in the wild; and
    **`IQ3_XXS`/`IQ3_S` were deliberately not updated by v3.1**, so a revision move is not uniform across types in
    one repo. Quality is quoted from Unsloth's own runs, not measured by the video: ~95 % of full on LiveCodeBench,
    94-97 % on MMLU-Pro and competition math, but **deep SWE <13 % against ~40 %** - a third of the agent score.
  - **METHOD FAULT, RECORDED: the cross-repo `gh search issues` sweep does not apply `updated:>=`** for these queries
    (`"moe-cache"` -> total 235; `page-lock OR WDDM OR stornvme` -> total 41,922, all unrelated), the same class as
    the 2026-11-06 finding that the reader ignores its query string. **Adjacent coverage in the file is therefore by
    REPO, not by term**, and a memory-shaped report in an unfamiliar repo can be missed. The one adjacent item that
    did land: **`mw00/project-maya` `#987`**, DeepSeek-V4.1 EXL3 2.68 bpw on 2x 7900 XTX + 8060S at 1M context,
    **43.6/32.6 tok/s decode, 1,633/1,455 tok/s prefill at 160K** - not our hardware and **EXL3 is not
    interoperable**, recorded as a reference point.
  - **Shortlist, cheapest first**: (1) add the **`-nkvo` + `--moe-cache-mib` VOID rule** with `#31775`'s log line;
    (2) **restate the build gate** (`v1.0.0 = b1b770d90`, `b12381` does **not** carry `#31775`, master 3 ahead);
    (3) add the **five KV type names** (`int8`, `q4_0`, `q8_0`, `f8_e4m3`, `oct3`); (4) make a **`--ple` start VOID
    without the engine's served-from line**; (5) **re-price the Colibri route by quant type** (Q4_K 2.1x vs IQ4_XS
    1.1x); (6) add **"loan planned / slots lent"** to every 0.1.58 -> 0.1.59 comparison; (7) **one prompt-ablation
    image pair** for `#17187`. Items 1-6 are edits, 7 is one gated pair; **nothing was started**.
  - **Gated on Kevin**: a llama.cpp download at any tag **after `b12381`** (first that can carry `#31775`, and `-nkvo`
    prefill reads **397 -> 435** / **264 -> 345** on two of our families); the **Strata 0.2.13 / 0.1.59** bump (now
    with the lend-region field, the `--ple` served-from line, and `#5892`/`#5953` on the bump target); the ComfyUI
    image pair (now for `#17187`); the DeepSeek IQ2_XXS download; the Colibri `dev` probe (now with a quant-type
    term); the candidate tests; the display-to-iGPU cable change.

- **2026-11-14, daily scan: a thin Saturday, one post-release regression on a card we do not have, and three pack
  revisions that predate the window.** `NEWS-2026-11-14.md`, written against **`NEWS-2026-11-13.md`**, which closed at
  **2026-11-13T14:30Z**; window **2026-11-13T14:30Z -> 2026-11-14T09:40Z, 19.2 h**. Written **by hand**: the log ends
  at `[Fri 11/13/2026 6:36:48.19] daily news scan exit 0` with **no 11-14 start line**, so the scheduled job has not
  run today. Reading only - nothing downloaded, installed or built, **no engine started**, no inference, no benchmark,
  **`ai_bench` untouched**. **[YT] discovery was web search only and no captions were fetched** (`yt-dlp` runs in WSL,
  which this reading-only scan did not start) - declared in the file rather than hidden.
  - **v1.0.0 WAS ALREADY REPORTED BY THE 11-13 FILE, AND THE ONLY NEW THING IS ITS FIRST REGRESSION.** `#32245`
    "**[Regression] Significant prefill performance drop on V100 (sm_70) in v1.0.0**" was filed within a day of the
    release; **sm_70, not our sm_120**, but it is a per-build prefill row that now has a name. Tags `b12375`
    (11-14T04:14:54Z) and `b12376` (11-14T08:42:49Z) are newest; **`v1.0.0` is commit `b1b770d`**, which is the
    concrete first name for the build gate the 11-13 file restated.
  - **THE ONE ITEM THAT CHANGES A DECLARATION: `#31802` NOW NAMES `f8_e4m3`.** The fused KV dequant PR is
    **q8_0 / q4_0 / f8_e4m3**, 15 comments, still open - and v1.0.0 ships **FP8 KV caches**, so a KV row has a third
    type to declare beside the two it had. Nothing recorded is invalidated; the declaration list grows.
  - **STRATA `#5939`: a V100 GPU is LOST on Windows with engine 0.1.59** - the current bump target, 0 comments,
    07:53Z - the sixth Windows GPU-loss shape since October and another reason the bump's declaration carries the
    event-log check. `#5358` (gfx1030 fatal fault in `native_mmvq_multi_kernel` with the host address printed) and
    `#5940`/`#5941` (Terminal slow; a lost toggle) are recorded, not applicable.
  - **COMFYUI `#16225`: a DynamicVRAM / VBAR allocation failure on an RTX 5060 Laptop** - a 50-series card with
    Dynamic VRAM is exactly our image configuration, and this is the failure #17634 predicted on 11-09. `#17749`
    (Wan2.2 VAE `ndim==5` **hard-hangs the GPU** on RDNA2) is the class that produces an "OOM" report for a
    non-memory cause. `#17122`/`#17687` name two fields no image row declares: which encoder is resident, and which
    CUDA generation the installed build carries.
  - **OLLAMA `#19632` (the VRAM-accounting and GPU-splitting fix) IS STILL A PULL REQUEST**, 0 comments, 03:20Z;
    stable is `v0.40.16`. The rule stands: never quote `ollama ps` alone. `#19696` is the Windows `/api/chat` 500
    (wsarecv reset), the same family as the 15-second reset of 10-27.
  - **COLIBRI `#2831` PRICES A GAP WE PAY FOR: "CPU K-quant dot products 2-5x behind ggml on the same bytes;
    IQ2_S and IQ3_S worst."** Our `--cpu-moe` arms are bandwidth-bound at **0.527 GiB of expert bytes per token**,
    so a 2-5x slower CPU dot is a direct tax on every arm with experts in RAM. `#2797` (candidate blocks as ids,
    **64 GiB -> 2 GiB at 262144**) is cited, not re-covered.
  - **THREE PACK REVISIONS, ALL OUTSIDE THE WINDOW AND ALL OLDER THAN OUR STAGED COPY**:
    `ggml-org/Qwen3.6-35B-A3B-GGUF` -> **`52f9f9b805`** (11-12T11:11:39Z, 14 files), `ggml-org/Qwen3.8-Flash-Next-GGUF`
    -> **`a3e717e662`** (11-12T11:11:49Z, 17), `unsloth/Qwen3.8-Flash-Next-GGUF` -> **`f5d175de2c`** (11-13T10:49:42Z,
    77). ISTA (`65d53bc8be`) and Kolibri (`0fd62efa`) unchanged by sha **and** lastModified. 40 GGUF repos were
    created in-window; two are on our axes and logged as leads only - `ITLL/Qwen3.5-9B-...-Uncensored-Heretic-...-MTP`
    and `Jaynoel91/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF`.
  - **[ARX] DID NOT ADVANCE** (cs.CL dateline **13 Nov 2026**, **626** entries; cs.LG **1,521**); nothing re-read to
    fill the gap. **[HN] 242 stories, 5 on-axis**, top being **"Unsloth Qwen3.8-27B Quantizations - Dynamic v3.1
    Update"** (140 points, 35 comments) - a vendor update about the quant family our reference pack belongs to, so it
    is a read-before-trust item, never a fact. **[RD] 403 (0 bytes) on the JSON endpoint and 302 on the RSS** -
    fifteenth failure in eighteen days, last success 2026-10-25.
  - **Shortlist, cheapest first**: (1) restate the build gate (`v1.0.0 = b1b770d`, newest `b12376`, `#32245` sm_70-only
    as a declared known issue); (2) add **FP8 KV (`f8_e4m3`)** to the KV declaration list; (3) record pack provenance
    by sha **and expert-type histogram**, since our staged pack predates all three revisions; (4) read the Unsloth
    v3.1 thread before trusting a re-upload; (5) one image pair on ComfyUI `v0.45.0` with the VBAR line read back;
    (6) the `--moe-cache-cpu-share` sweep on a build >= `b12246`; (7) price `#2831`'s CPU gap on our own pack.
    Items 1-4 are edits; **nothing was started**.
  - **Gated on Kevin**: the **Strata 0.2.13 / engine 0.1.59** bump (now with `#5939`); a llama.cpp download at
    **`v1.0.0`/`b1b770d` or any `b >= b12246`**; the ComfyUI image pair; the DeepSeek IQ2_XXS download; the Colibri
    `dev` probe; the candidate tests; the display-to-iGPU cable change.

- **2026-11-13, daily scan: llama.cpp ships v1.0.0 carrying four shortlisted levers in one stable tag, a published
  quantisation noise floor of 0-0.92 % reframes our decision metric, and Strata reserves KV before expert placement.**
  `NEWS-2026-11-13.md`, written against **`NEWS-2026-11-12.md`**, which closed at **2026-11-12T14:30Z**; window
  **2026-11-12T14:30Z -> 2026-11-13T14:30Z, 24.0 h**, read interval **14:30Z -> ~14:40Z** from this run's own start line
  (`[Fri 11/13/2026  6:30:01.31] daily news scan start`). The task's last run was **11/12 06:30 (result 0, `verify OK`)**
  and its next is **11/14 06:30**, so it is healthy and armed; today's run is it. Reading only - nothing downloaded as a
  model, installed, built or run, **no engine started**, no inference, no benchmark, **`ai_bench` untouched**. WSL
  started **once** (`gh`, `curl`, `yt-dlp`) and shut down, verified.
  - **llama.cpp PUBLISHED `v1.0.0` AT 2026-11-13T10:20:19Z - THE FIRST 1.0 - AND `compare/b12359...v1.0.0` IS
    `identical`, SO THE RELEASE'S TREE *IS* NIGHTLY b12359** (`b12318` is **ahead 41**; nightly `b12360`, published 18
    minutes earlier, is **behind it by 1**, so it is not the release). One asset (`nightly-tag.txt`, 7 B), as with
    `v0.8.0`/`v0.9.0`, so **a download is still a rolling tag**. On our axes in one stable tree: **OCP FP8 KV**
    (`-ctk/-ctv f8_e4m3`, with optional static per-tensor scales, `#28392`), **the MoE cache with a CPU share and
    LRFU/ClassLRU plus no CPU wait on cached experts** (`#30966`, `#31233`, `#31888` - and `moe_cache_size`/
    `moe_cache_cpu_share` are now in `llama_context_params`), **external PLE/engram shards** (`--shard`/`--ple`,
    `#31185`), **the Windows unbuffered model load** (`#26014`), plus scheduler/graph reuse (`#32009`/`#32089`/`#32043`),
    the GDN+ubatch-budget deletion (`#32078`), the quantised-KV state-copy fix (`#30541`), `/v1/audio/speech`, four new
    architectures and **ggml v1.0.0**. **The prune matters to our notes: `llama_set_warmup`, 35 deprecated functions,
    `defrag_thold` and `--defrag-thold` are removed** and the NextN/speculative API is promoted into `llama.h`. **`#28898`
    is still open** (updated today 07:04Z), so FP8 KV is a **one-route** row; unverified and stated as such: whether the
    default Windows CUDA build compiles the FP8 FA kernel, and whether `--ple` opens the *unsloth* layout. **The build
    gate therefore becomes `v1.0.0` / `>= b12359`**, retiring the `>= b12318` name four scans old.
  - **`#32170` (open PR, 2026-11-12T23:04Z) WOULD END KV-BEFORE-EXPERTS: LAZY KV ALLOCATION IN 1 MiB BLOCKS.** Its own
    numbers: 1B at **1,048,576 tokens 8.24 -> 0.86 GiB**, 4B at **262,144 8.94 -> 4.41**, CPU-only 1B at 262k
    **2.87 -> 1.27**, generation within **1 %** on GPU and **~1 % slower on CPU**, *"responses byte-for-byte
    identical"*, in its author's production since 12 November. That is a prediction about the **0.77 GiB at 65,536**
    KV declaration this file adopted yesterday, not a switch yet.
  - **STRATA `#5876` MEASURES THE ORDERING AND IT IS OUR DECLARATION: KV IS RESERVED BEFORE EXPERTS ARE PLACED.** On an
    11 GB card with a q36 pack, `--max-context 98304` reserves **~8.4 GB** of KV and places **18 of 256** experts per
    layer; **32,768 places 116 of 256**; decode at 24K reads **27.7 against 29.8 tok/s** (~7 %, because that context is
    attention-bound) and prefill is **~380 in both**. **Choosing a large window costs 6x the resident experts with no
    warning** - and our arms declare **65,536**. The engine's placement line is the field our JSON lacks.
  - **STRATA `#5874` PUTS A PREREQUISITE ON THE GATED DISPLAY CHANGE: WITH THE iGPU ENABLED (MONITORS STILL ON THE
    NVIDIA CARD) THE VRAM PROBE READS 0 GiB AND NO START IS POSSIBLE.** RTX 4090 24 GB, **app 0.2.13 / engine 0.1.59**,
    Windows: `--expert-cache auto` refuses **4/4** with reserves 1024/512/256 (`needs at least 291 slots (966 MiB), about
    2372 MiB more than this card has free` while `nvidia-smi` reads ~22 GiB free), `--expert-cache 5000` fails the
    embedding allocation, and disabling the UHD 770 restores `expert cache auto: 16.71 GiB free ... -> 4652 slots`.
    So the +20-30 % the 2026-10-26 video credits to moving the display can, on the bump target, stop the engine instead.
  - **A FIFTH SLOWNESS REPORT, ON WINDOWS AND NVIDIA, WITH THE MECHANISM OUR ROWS SHOULD CARRY: `#5880`.** RTX 5060 Ti +
    3060 layer split, IQ3_S, median of 8 answers per run, 0.1.52 **66.9/69.5/69.5/64.5/67.8** against 0.1.57
    **60.5/59.7/58.6/57.3** and 0.1.59 **58.6/55.5/56.5/56.0/58.5** (**-12-15 %**), prompt unchanged, and the logs show
    **0.1.59 holding 7,623 cache slots where 0.1.52 held 7,886** - a memory effect, not a kernel one, with
    `STRATA_ADAPT_FETCH` inert on a layer split. The gated 0.1.56/0.1.57/0.1.58 control gains a **0.1.59 arm** and its
    declaration gains **"expert cache slots at start"** on both sides.
  - **`#5919` IS THE DELIVERED-VALUE RULE ON THE BUMP TARGET: THE GUI'S "Context memory" REVERTS TO INT8 AND `--kv q4_0`
    NEVER REACHES THE ENGINE** (0.2.13 / `0.1.59-windows-x86_64-cuda-cuda13` / RTX 3060 12 GB; the reporter's log reads
    `--kv q4_0` at 11-09 16:36 and 16:40, then `--kv int8` from 17:13 on, and an `args` entry does not appear either).
    Since this file adopted `#5852`'s KV arithmetic into the bump's declaration, **an arm must read `--kv` back from the
    engine argv, not from the app.** Related: **`#5890`** shows `timings.draft_n` reading **0** while the batch path
    drafts **69.6 %** (1,655,458/2,377,984 in `/metrics`) - the third instance of "the acceptance log line is the only
    witness"; **`#5894`** bounds the gated DSV4.1 route at **224.8 tok/s prefill at 131K where 0.1.49.2 read 2,220.6**
    (one worker thread, wrong NUMA node, two-GPU prefill only 13 % faster); and `#5895`, `#5882`, `#5877`, `#5835`,
    `#5824`, `#5701`, `#5441`, `#5913`, `#5920` are named and unranked.
  - **A PUBLISHED NOISE FLOOR ON THE AXIS OUR DECISION TRACK REPORTS: `2611.15671`, 2,400 public decisions, Clef-flash
    9B and Clef 27B, one GB10.** Non-quantisation sources move **0-0.92 %** of decisions (one stack's restarts are
    **bit-identical on every record**; vLLM restarts flip **0/5/20** and **4/0/22** at BF16/FP8/NVFP4; an engine change
    **6-16**; a batch-size change **8-15**; the **Gated DeltaNet kernel transformers selects unasked 10-14**), while
    quantisation inside one engine flips **0.88/1.04 % at Q8_0, 2.12/1.62 at FP8, 5.79/3.50 at Q4_K_M, 5.79/5.67 at
    NVFP4** - **every 4-bit interval excludes every non-quantisation source**. **Two of five pre-registered predictions
    failed** (FP8 is not inside restart noise; an engine change moves fewer decisions than 8-bit). And **accuracy hides
    it**: Clef's Q4_K_M moves accuracy by a **net six questions (-0.02 pts [-0.20, +0.16])** while **436 decisions get
    worse**. So a decision row reports the **share of records whose label flipped**, beside accuracy, with its interval.
  - **`2611.15842` PRICES THE ROUTING LEVER WE OPT INTO.** OLMoE-1B-7B, L40S, real timed CPU->GPU copies: **every policy
    that fixes an expert set and decodes faster than LRU raises next-token loss by at least 0.067 nats**; evicting the
    **farthest-next-use** expert instead copies **2.1x fewer experts at no quality loss**, within **3.5 %** of the floor,
    and **the next 16 tokens of demand recover 96 %** where **past-request counts recover 27 %**. Our
    `STRATA_ROUTE_PRIOR=1.5` (+22.9 % perplexity, AIME -10.0 for +45 %) is the same family and the same direction. Also
    named: `2611.13607` (byteifying a 27B hybrid), `2611.16694`, `2605.12476`, `2611.16714`, `2610.32955`. **[ARX]
    ADVANCED** for the first time since 11-11: cs.CL **237 entries / 86 new**, cs.LG **611 / 186 new**.
  - **COMFYUI'S RAM PRESSURE CACHE EVICTS THE RUNNING WORKFLOW'S MODELS AND RELOADS FROM DISK, AND IT IS KEYED ON FREE
    RAM - A COVARIATE THE IMAGE TRACK DOES NOT DECLARE.** `#17732` (2026-11-13T13:50Z, master `dc9ffe6add`): after **each
    node** `ram_release(ram_headroom, free_active=True)` runs, and in `RAMPressureCache.ram_release` **only entries whose
    outputs are all dynamic are skipped**, so a non-dynamic `CLIP`/`ModelPatcher` output (e.g. `--highvram`) is evicted
    although its `ram_usage` counts only CPU tensors - freeing nothing and forcing a reload, on Linux for any shortfall.
    `#17733` is the fix PR. Our arms admit on **free VRAM** and score **same-seed PNG bytes**, so two runs can differ only
    because free RAM crossed a threshold. **`#17723`** adds a sampler defect on the same axis: APG at **cfg 1.0** applies
    `torch.zeros_like(x)` as the negative because `calc_cond_batch` still returns two outputs, so its
    `len(conds_out) == 1` guard never fires - and every staged image arm runs cfg 1.0. **v0.45.1 and v0.45.2 are tagged
    and both 404 as releases**, the `v0.43.1`/`v0.43.2` shape again; newest published is still **v0.45.0**.
  - **OLLAMA'S YARN SHIFT FIX EXISTS, IS 32 LINES, AND IS BLOCKED.** `#19680` (+31/-1, `Fixes #19457`) makes the shift
    amplitude-neutral with `rp.attn_factor = 1/(1+0.1*log(1/freq_scale))` when `ext_factor != 0`, so the scale is exactly
    `1.000000`; `mergeable_state` is **`blocked`**. Stable is still **v0.40.16**, rc0 still **b12257** - 67 builds below
    the FP8-KV first tag and far below v1.0.0 - so **no Ollama build we can name carries either fix or either lever**.
  - **COLIBRI `#2793` IS A SILENT FALLBACK WITH A PRINTED EXCUSE: `[VK] tier qwen36: the device stopped answering, the
    experts stay on the CPU`, NO FENCE ERROR, AND THE CHAIN KEEPS RUNNING** (RTX 3070 8 GB, Vulkan, Linux, dev
    `b92eccd7`: a 12.7k prompt takes **~300 s instead of 13 s** in 3 of 4 runs, decode **10 tok/s instead of 40-50** until
    restart, **42.95 GiB copied over PCIe** for the prompt; `G.ready` cleared inside `vk_fence_wait` returns). Its
    `#2797` gives the best published arithmetic for 1M-context indexers: the candidate mask is a dense `n x n` byte
    buffer - **0.25/4/16/64 GiB at 16K/64K/128K/262144** - and block ids cut it to **2 GiB**. No release since v2.1.0
    (**13 days**).
  - **A PACK'S README DOCUMENTED THE LEVER THE NEW RELEASE JUST SHIPPED.** `unsloth/Qwen3.8-Flash-Next-GGUF` moved
    **`084c631ac2` -> `f5d175de`** (2026-11-13T10:49:42Z) on a commit titled *"Document swapping the Engram table with
    llama.cpp --ple (#107)"* - **77 files, 1,863,300,417,477 B**, the same 1,863.3 GB, so **README-only and invisible to
    every size check**. The 28.8 GB tail shard in every quant set is that table, so the pair (pack documentation +
    `--ple`) is the first route here that keeps it off a 12 GB card in a standard format. Six other tracked packs
    unchanged by revision and lastModified.
  - **Shortlist, cheapest first**: (1) rename the build gate to **`v1.0.0` / `>= b12359`** with three caveats - `#28898`
    open so FP8 KV is one route, `--ple` untested against the unsloth layout, and 35 deprecated functions plus
    `--defrag-thold` removed (an edit); (2) make **the engine's received `--kv` value** a declaration field
    (`#5919`, an edit); (3) add **experts resident per layer** beside the cache rung and an **iGPU-enabled start as
    VOID** (`#5876`, `#5874`, an edit); (4) **two starts at 32,768 vs 65,536** reading the placement line and decode at
    24K (~15 min); (5) **one image pair** for `#17732` (free-RAM covariate) once the card is idle (~15 min); (6) **gated
    v1.0.0** - `-ctk f8_e4m3` against `q8_0` plus the `--moe-cache-cpu-share` 0/0.5/0.95 ladder at a fixed 1,500 rung
    (~40-60 min); (7) **gated `--ple` Engram route** (the 28.8 GB table alone). Items 1-3 are edits; nothing was started.
  - **Gated on Kevin**: the **0.2.13 / engine 0.1.59 / Control 0.1.59** bump (fifth scan) now carrying **three more
    fields** - the delivered `--kv` value, the placement line, and iGPU-enabled as a VOID - and a **fifth control arm at
    0.1.59**; a llama.cpp download, **now `v1.0.0`**; the DeepSeek IQ2_XXS download (now bounded by the ~220 tok/s prompt
    rate of `#5894`); the ISTA-DAS Coder route; the candidate tests; the **display-to-iGPU cable change** (`#5874` is its
    prerequisite now); the TTQ 35B-A3B pack; the Colibri probe (`#2764` and `#2793` open); Clover/Groot; one ComfyUI
    image pair (now `#17732` + `#17723`); and `clef` Q4_K_M 16.59 GB, now with the flip-share metric from `2611.15671` as
    its instrument. **[RD] 403 on both endpoints, 189,908 B - eighteenth failure in nineteen days.** **[HN]** 1,090
    stories in window, 200-story cap; the 1.0 itself drew **4 + 4 points** across two submissions, so the release body
    is the record and not the thread.

- **2026-11-12, daily scan: ComfyUI's 12 GB Dynamic-VRAM failure is three separate bugs whose fixes are bit-identical, a
  per-card table shows a small MoE cache slower than no cache at all (and Ollama can never turn it on), and llama.cpp's
  idle weights are evicted from VRAM when commit headroom exists.**
  `NEWS-2026-11-12.md`, written against **`NEWS-2026-11-11.md`**, which closed at **2026-11-11T14:30Z**; window
  **2026-11-11T14:30Z -> 2026-11-12T14:30Z, 24.0 h**, read interval **14:30Z -> ~14:36Z** from this run's own start line
  (`[Thu 11/12/2026  6:30:01.30] daily news scan start`). The task's last run was **11/11 07:32 (result 0, `verify OK`)**
  and its next is **11/13 06:30**, so it is healthy and armed. Reading only - nothing downloaded as a model, installed,
  built or run, **no engine started**, no inference, no benchmark, **`ai_bench` untouched**. WSL started **once**
  (`gh`, `curl`, `yt-dlp`) and shut down, verified.
  - **COMFYUI `#17703`/`#17701`/`#17700`/`#17702` ARE ONE BURST, FILED IN ONE MINUTE, ON ONE 12 GB CARD, AND EACH FIX IS
    PROVED BIT-IDENTICAL.** All **v0.45.0 + comfy-aimdo 0.6.0 + RTX 3060 12 GB + Dynamic VRAM on**, the official FastH3
    15 s 1344x768 templates, ~109k video tokens: the **MLP materialises all tokens** (`fc1` outputs 28672 features -> a
    **6.3 GB** bf16 buffer; chain the MLP at 16384 tokens -> **0.9 GB**, *"max diff 0.0"*); the **malloc graph keeps its
    VRAM between sampling steps** (`cleanup_malloc_graph()` only runs when sampling ends, so step 2 OOMs on a 40 MB
    `model_output.float()` with **~28 MB free** while torch held under 700 MB; per-forward cleanup gives **step 130 ->
    117 s**); and the **VSA RoPE cache keys on a `weakref` that never matches**, so every step allocates a second padded
    table. `#17702` is the measured workaround instead of a fix: the second offload stream's cast buffer grows to
    **424 MB** after block 0's activations (`cuda_free 7052 -> 148 MB`), `VRAM grow failed`, and **`--async-offload 1`**
    costs **10-13 %** of step time. **All four say "Filed by Claude Opus 5.5 in Claude Code"** - now a normal provenance
    line on that repo.
  - **`#17704` IS THE SAME SUBSYSTEM SILENTLY DROPPING A LORA PATCH, MEASURED IN PIXELS - OUR IMAGE HARNESS'S EXACT
    QUESTION.** With Dynamic VRAM on (default) a patch on a module **without `comfy_cast_weights`** is never applied and
    nothing is logged (the load line says **`0 patches attached`**): `txt_in.text_norm` shows **0.000 mean pixel
    difference, 0.00 % of pixels changed - an identical image**, against **47.8 and 99.98 %** with
    `--disable-dynamic-vram`; the cast-module control moves in both modes, and the two **no-patch** renders are
    pixel-identical. Companion: **`#17690`** (bf16 LoRA rounding) and **`#17687`** - the Windows portable updater now
    force-installs **cu130** and leaves an install that dies with **`Torch not compiled with CUDA enabled`**, where
    *"reverting to the previous version doesn't work"*. So an image re-baseline is justified three ways, and a
    half-broken install presents as an OOM.
  - **A SMALL MoE CACHE IS SLOWER THAN NO CACHE AT ALL, AND OLLAMA CAN NEVER TURN THE CACHE ON - BOTH NOW SOURCED.**
    **[YT]** KernelBrief `OWhgJjePORk`, uploaded **2026-11-12**, 1,024 s, 134 views, captions 152,091 B on `en-orig`
    after `en` 429, reading the five owner reports in the `--moe-cache-mib` PR: a **5060 Ti 16 GB** reads **44 tok/s**
    without a cache and **18.7** with one at share 0, a **2080 Ti 11 GB** goes **42 -> 23.5**, and the CPU share recovers
    **61** and **64.5** (1.5x / ~1.4x); mechanism *"a small cache misses a lot"* plus a **6.5 GB/s** slot copy; and on a
    3090, October's cache alone at 5.5 GB gives **19.5** where filling the card gives **31 -> 68**. **I checked the
    Ollama half in source rather than quoting it:** `llm/llama_server.go` at `main` (**92,992 B**) has **no `moe-cache`
    string** (search returned 0; `llm/server.go` is now an 8,561-byte shim), so **every Ollama rate we hold is a no-cache
    rate**. Our own q2 ladder's 256/512 MiB rungs sitting at or below rung 0 is the same shape at a smaller magnitude,
    and the band `NEWS-2026-11-06` could not explain now has a mechanism.
  - **LLAMA.CPP `#32124`: ON WINDOWS, IDLE WEIGHTS LEAVE DEVICE-LOCAL MEMORY, AND THE SWITCH IS COMMIT HEADROOM.** Strix
    Halo APU, llama-server **b10909**, **~30 GiB** of device-local weights -> **~0.1 GiB within one 1.4 s sample** at a
    64 GB UMA carve-out; resident **60 s** at 96 GB; **evicted again with a fixed 48 GB page file**. TTFT **35-50 s**
    against **~22 s**; a 62.8 MiB context checkpoint **2,050 ms** against **490 ms**. `GGML_VK_ENABLE_MEMORY_PRIORITY`,
    `--no-kv-unified`, `--no-cache-idle-slots`, memory compression and **keep-alive pings** all fail to hold it. The
    addendum names the root cause on the AMD side (**ROcm/TheRock#7221**: the KMD does not declare which segments stay
    active in **D3**; driver **26.9.2** fixes it on a dGPU) - not our vendor, but **commit headroom is the gate we read**,
    and `#25646` shows **Intel** dGPUs losing weights after ~70 s idle. Third mechanism behind "a rate inherits the
    machine's prior workload".
  - **STRATA `#5104` GOT THE CONTROL OUR CHUNK RULE WAS ALREADY FOLLOWING: `--prefill auto` ABORTS, A FIXED CHUNK NEVER
    DOES.** Windows 11 **build 26300 (ours)**, RTX 4070 Laptop **8 GB**, **engine 0.1.58**, Coder IQ1_M at 64K:
    `--prefill auto` answers a 1,581-token prompt and **aborts on every prompt of ~2,300 tokens or more**
    (`could not copy experts 256.. of layer 0`, exit **`0xC0000409`**, server restarts, aborts again); five auto arms
    abort (bare, `auto:8192`, +`--vram-reserve-mib 1024`, +`STRATA_PREFILL_CPU_SHARE=0`, without `--mtp`) and **six fixed
    chunks 1024-4096 abort 0 times**. Static gate: `generate.cpp:10886` turns the small-card layer-major walk on only for
    an auto chunk. Our ladders declare `--prefill 2048` for other reasons - make it a rule, and treat an auto-chunk
    Strata arm as VOID.
  - **STRATA `#5852` MEASURES OUR PACK'S KV ON OUR ENGINE LINE: Q2_0 at `--kv int8` IS 12.3-12.4 KiB/TOKEN, `q4_0` IS
    6.9, AND `--kv-resident` IS THE VRAM LEVER.** Engine **0.1.47** (ours), RTX 5090, Docker 0.2.2-cuda13, from the
    engine's own start line: 65,536 int8 = **0.77 GiB**; 262,144 int8 = **3.09**; 1,048,576 int8 = **12.38**; q4_0
    **6.9**. At 1M int8 the session's KV leaves the expert cache at **`0 slots`**, the prompt path cannot allocate and
    the server exits - the engine's advice names context, `--kv q4_0` and the reserve, and the flag that moves it is
    `--kv-resident` (1,147 -> 7,302 slots, **76.7 -> 93.8 tok/s**, cache hit **48-58 % -> 92-93 %**). `--pool-cores` at
    12 logical processors halves decode (**76.7 -> 34.8**) because the pool is doing what the cache cannot. Our 65,536
    int8 declaration therefore costs **0.77 GiB** of pinned RAM, and `q4_0` halves it.
  - **STRATA `#5839`: 0.2.13's OWN SERVING CODE ENDS AGENT TURNS WITH REASONING ONLY.** 4090, Windows, Flash-Next
    UD-IQ3_XXS, **Terminal 0.2.13 / Control 0.1.59 / engine 0.1.59**: partial `reasoning_content`, **empty `content`**, no
    tool call, `finish_reason="stop"` - **3 empty replies in 6** (736/217/346 completion tokens), with the real **EOS
    (248046) arriving while the model quotes a control marker**. That is our harness's `clean_finish: false` shape, on
    the release we would bump to. The PR list also priced three bump hazards: **`#5841`** `--mtp-q4 all` **exits 1** on an
    IQ4_XS head (`#5842` fixes it), **`#5836`** `/v1/models` **drops the context window**, **`#5869`** `strata launch`
    **rejects Qwen3.6-35B-A3B**.
  - **OLLAMA `#19457`: CONTEXT SHIFT RE-APPLIES THE YaRN AMPLITUDE TO CACHED KEYS, MULTIPLICATIVELY.** An independent
    trace at **`LLAMA_CPP_VERSION` = `b12257`**: `build_rope_shift` re-ropes **already-roped** keys with
    `cparams.yarn_attn_factor`, so each shift multiplies the cache (and the `--keep 4` prefix) by **1.138629**
    (deepseek-r1:8b), **1.190238** (phi3.5), **1.459129** (olmo-3); measured **MATH-500 4/160 -> 38/160** and
    **GSM8K 24 -> 0/30 after six shifts**, cured only by `ollama stop`. Fix belongs **upstream**, not in `llama/compat/`.
    `[INFERENCE]` 1.138629 is `1 + 0.1 ln 4`, the same **mscale** Strata prints for a yarn factor 4 (`#5852`) - a
    different code path, and a reminder that "yarn scaling" is no longer only a precision question. Our rows used
    `-c 32768` without shift; one grep of retained logs for `context shift` settles it.
  - **OLLAMA `#19670` IS THE FIFTH ENGINE WHOSE OWN PREDICTION DISAGREES WITH REALITY, AND `#17857` DATES OUR `ollama ps`
    CAVEAT.** `#19670` (new, with unit cases that fail without the fix): an iGPU with a **firmware/UMA carve-out** is
    capped at free system RAM, so a 96 GiB Strix Halo reports `available="27.2 GiB"` and a 120B load puts **36 GB** in
    CPU buffers until the kernel OOM-kills it; the fix treats a carve-out larger than system memory as its own memory.
    `#17857` - the fix for `#17251`, where a draft model's buffer lines **replaced the target's** so a 30B dflash read
    **~2.3 GB** in `ollama ps` against **21 GB** - has been **open since 2026-08-18**.
  - **LLAMA.CPP: 41 COMMITS, 41 MERGED PRs, NEWEST TAG `b12318` (11:36:10Z), AND A FIVE-PR SERVER SECURITY CLUSTER.**
    `#32133` keeps the server awake while a request uses its state (fixes `#29689`, **ZDI-CAN-30902**, 3 of 3 failures
    without), with `#32115`/`#32113`/`#32098`/`#32120` closing CORS-proxy, DNS-rebinding and child-instance paths. Also
    merged: `#26048` **NVFP4 prefill** fused into the MMQ epilogue, `#31533` few-row MMQ for BS 2-24, `#32067` empty MoE
    tiles, `#32089`/`#32043` graph-result reuse and metadata pages, `#32100` split-aware prefetch, and four `mtmd` PRs
    that now **require** the projector tensors. `#28898` (**fp8/nvfp4 scale plumbing**) is **still open** - *"I'll update
    this soon"* 2026-11-11T09:35Z - so **FP8 KV is one route, not two**, and the build gate becomes **`>= b12318`**.
  - **HFR: OUR REFERENCE PACK MOVED AGAIN WITH THE SAME SOURCE, AND CLEF ARRIVED AT 16.59 GB.**
    `ggml-org/Qwen3.6-35B-A3B-GGUF` **`eb0b3cc97f` -> `52f9f9b805`** (2026-11-12T11:11:39Z), 14 files, `.src_sha`
    **identical** (`PRIMARY=345d467b`, `DFLASH=f181eece`), Q4_K_M **20,542,732,576 B = 19,591.25 MiB** (was 19,591) - so
    a **third conversion of the same source** with a 0.25 MiB size change that no size, count or `.src_sha` check can
    see, and our staged copy is four conversions old. Its README now advertises `llama serve -hf` and llama.app.
    **`prithivMLmods/clef-GGUF`** (2026-11-12T06:37Z, apache-2.0, **348 downloads**) has a **Q4_K_M at 16.59 GB** against
    the 54.06 GB BF16 that kept `clef` out of the decision track. The other four tracked packs are unchanged.
  - **MACaQ - HUAWEI'S MODEL-AGNOSTIC CALIBRATED QUANTIZER - IS THE WINDOW'S BEST NEW TOOL AND IT TOUCHES BOTH TRACKS.**
    **[HN]** 124 points, 30 comments, 2026-11-11T20:23:57Z; repo `huawei-csl/MACaQ`, created 2026-11-10, pushed today,
    **175 stars**, **Apache-2.0**, paper **arXiv 2611.10649**. Claims **a 122B quantized in 64 min on 32.5 GB of device
    memory** and *"lower perplexity than MR-GPTQ and DuQuant++, or match their best Llama-3-8B perplexity with 11x less
    quantization time"*; backends **llama.cpp (2/3/4-bit GGUF)**, vLLM, **Diffusers W4A4**, PyTorch. Two properties are
    ours: **`MACaQ-R` refines an existing GGUF while keeping standard llama.cpp compatibility** (a no-new-model
    experiment on packs we already hold), and its Diffusers table names **`FLUX.2-klein-4B`**, the checkpoint our image
    arm stages. A pack built with it ships its own **`recipe.json` (561,899 B)**.
  - **COLIBRI `#2764` IS THE THIRD "SESSION STATE DEGRADES" REPORT THIS MONTH.** `dev` `15f810f0`, Windows/WSL2, RTX
    5090, Qwen3.8 UD-IQ2_XS + MTP: after **~40 requests** in one process, **8 of 8** tool-call answers are **garbled**,
    and the same request is **5 of 5** correct after a restart; not reproducible on a fresh server under five settings.
    Unmerged and worth naming: **`#2774`** decodes **22.45 -> 9.55 s** for 35 tokens on a 16 GB card with **identical
    greedy text** (experts 525 -> 218 ms/token, attention 81 -> 23). And **`#2712`**'s independent adversarial review
    reproduces the packed KV bytes on **40,000/40,000 rows** with **0 differing e4m3 codes in 20.48 M**.
  - **Shortlist, cheapest first**: (1) declare the KV arithmetic (`12.4 KiB/token` int8, `6.9` q4_0, **0.77 GiB at our
    65,536**) and `--kv-resident` (an edit plus one start); (2) make `--prefill auto` a VOID and keep the explicit chunk
    (an edit); (3) re-label the 512 MiB cache rung "expected below the no-cache control" and bind the share A/B to the
    fill state (an edit); (4) record that an Ollama rate is a no-cache rate - checked in `llm/llama_server.go` - and that
    `#17857` has been open since August (an edit plus one grep); (5) read device-local memory beside free commit at ready
    and after idle (two starts, ~15 min); (6) the image re-baseline, now justified three ways (one pair, gated);
    (7) `clef` Q4_K_M **16.59 GB** on the frozen decision set (gated download). Items 1-4 are edits; nothing was started.
  - **Gated on Kevin**: the **0.2.13 / engine 0.1.59 / Control 0.1.59** bump (fourth scan unchanged, now with **three**
    more declaration fields - KV arithmetic, fixed `--prefill`, reasoning-only stop - and three more bounds: `/v1/models`
    drops context, the launcher rejects Qwen3.6-35B-A3B, `--mtp-q4 all` exits 1); a **llama.cpp download, now best named
    `>= b12318`** for the security cluster alone; the DeepSeek IQ2_XXS download and the ISTA-DAS Coder route (still
    token-corrupting, `#5705`); the candidate tests; the display-to-iGPU cable change; the TTQ 35B-A3B pack; the Colibri
    `v2.1.0`/`dev` probe (now with a garbled-after-40-requests report and an unmerged 2.3x decode branch); the Clover
    (an abliterated port appeared today) and Groot task checks; the 0.1.56/0.1.57/0.1.58 control; one ComfyUI image
    pair (now the strongest gated item); and `clef` Q4_K_M. **[ARX] did not advance** - third count of the same 11
    November batch (178 cs.CL / 383 cs.LG ids). **[RD] 403 on all three endpoints, 1,522 B - seventeenth failure in
    eighteen days.** **[HN]** 1,123 stories in window, 200-story cap, MoE 1 match.

- **2026-11-11, daily scan: llama.cpp merges an FP8 KV cache and deletes the GDN knobs, ComfyUI's host-buffer staging
  takes a second NVMe off the Windows bus, and Ollama's VRAM-accounting fix is closed without merging.**
  `NEWS-2026-11-11.md`, written against **`NEWS-2026-11-10.md`**, which closed at **2026-11-10T14:30Z**; window
  **2026-11-10T14:30Z -> 2026-11-11T14:30Z, 24.0 h**, read interval **15:23Z -> ~15:55Z** from this run's own start line
  (`[Wed 11/11/2026  7:23:53.34] daily news scan start`). The task's last run was **11/10 06:30 (result 0)** and its next
  is **11/12 06:30**; today's run is the hand run. Reading only - nothing downloaded as a model, installed, built or run,
  **no engine started**, no inference, no benchmark, **`ai_bench` untouched**. WSL started **once** (`gh`, `curl`,
  `yt-dlp`) and shut down, verified.
  - **`#28392` "Add FP8 KV-cache support" (+710/-25) MERGED 2026-11-10T16:08:33Z, AND `b12274` IS THE FIRST TAG CARRYING
    IT** - `compare/202c1a22...b12273` -> **behind 1**, `...b12274` -> **identical**. OCP-FP8 KV with *"run-time, static
    per-tensor scales ... optional"*, scaled **at graph level instead of inside `ggml_flash_attn_ext`** (*"matches the
    ownership-model we have in place for NVFP4/FP8"*), E2E tests including **context shifts** (where `#30541`'s
    quantised-KV restore bug lived), motivated by `nvidia/Mistral-Medium-3.5-128B-NVFP4` whose KV scales are not unit.
    `#28413` CUDA OCP FP8 compute merged the next morning; `#28898` (quant scales for fp8/nvfp4) still open. So the KV
    axis now has **two** routes beside `-ctk q8_0 -ctv q4_0`, and `#31213` gained a third +1 with the RTX 5090 / 340k
    unified-KV case priced: the f16 fallback costs **0.4-0.5 GiB** of workspace plus slower attention.
  - **`#32078` (+13/-510, merged 2026-11-11T13:16:16Z) DELETES THE NON-FUSED GDN PATH AND THE UBATCH-DEPENDENT GRAPH
    BUDGET, AND `#31987` WAS CLOSED BY IT ELEVEN MINUTES LATER.** `fused_gdn_ar/ch` / `auto_fgdn`, the GDN probes and the
    fused-node tags are gone (`#27877` made fused always-on), and `graph_max_nodes()` no longer takes `n_tokens`, so
    **graph topology is independent of the ubatch size again** - the second half of `#31504`'s batch-invariance contract.
    `[INFERENCE]` a build below this merge can have a **different graph at a different `-ub`**, so "same flags, same
    answer" across `-ub` now needs a `>= b12284`-class build, not just `>= b12208`. Fifth inert knob in a week resolved
    by **deleting** it, as Strata 0.2.13 deleted eight switches.
  - **COMFYUI `#17677` (2026-11-10T23:01Z) + A DATAPOINT IN THE 79-COMMENT `#15255` (23:17Z): THE AIMDO HOST-BUFFER PATH
    TAKES A SECOND NVME OFF THE WINDOWS PCIE BUS.** Windows 11 26200, RTX 5060 Ti 16 GB, models on `E:` (Samsung 980
    PRO), DynamicVRAM + pinned memory at defaults, aimdo 0.6.0: `fast_disk=True` fires **parallel async reads via
    `read_file_to_device`**, the drive **disappears from Device Manager until a reboot**, and ComfyUI throws
    **`GetOverlappedResult error=433` (ERROR_DEVICE_DOES_NOT_EXIST)** then `hostbuf_file_reader_read failed`. The reporter
    **reformatted the drive, swapped M.2 slots and tried a different NVMe** - same disconnect - and fixed it with
    `--disable-dynamic-vram --disable-pinned-memory` at **25-35 %** wall. **This is the second engine in two weeks**:
    Strata `#5397` (`NEWS-2026-11-06`) reports the same NVMe-drop under inference on our OS build (stornvme 129/11, Disk
    51/157) with DiskSpd reading the same GGUFs at 1,550 MiB/s clean. **Our packs and image models are on `D:`, a second
    NVMe.** No row of ours shows it, so nothing recorded is invalid - but the volume is now a declared field and
    `error=433`/`stornvme` is a VOID rule.
  - **OLLAMA `#19609` - THE ACCURATE VRAM PREDICTION FOR HYBRID MODELS AND QUANTISED KV - WAS CLOSED UNMERGED AT
    2026-11-11T13:39:38Z WITH 0 COMMENTS AND 0 REVIEW COMMENTS.** That corrects `NEWS-2026-11-08` section 5.3, which
    carried it as the fix in progress for `#19463`, and makes **two memory-accounting fixes closed without merging in two
    days** (the other is llama.cpp `#31934`). The same window's **`#19640` "use mmap for Vulkan integrated GPUs" merged
    2026-11-10T18:42:12Z** and is the structural answer to `#19636`: *"Non-mmap loads put CPU-resident tensors in the
    Vulkan host buffer, which is drawn from the same device budget as the weights ... roughly doubles the footprint"* -
    fixes `#17748` and `#18531`. `v0.40.17-rc0` carries it plus a **llama.cpp bump to b12257**, and `compare` says
    **b12257 is 17 commits behind FP8 KV**, so the next Ollama release can test neither FP8 KV nor `#32078`.
  - **STRATA `#3354` NOW EXPLAINS OUR `drafts accepted 0 of 0`: the model card's `presence_penalty 1.5` reaches
    `temperature: 0` requests, and the q36 engine drafts only when `needs_logits()` is false - which a penalty makes
    true.** Confirmed on **Flash-Next too** (author, 2026-11-07; a third party on 4x3090 with v0.2.12, 2026-11-08; author
    confirming 2026-11-11T08:35Z: *"Drafting being switched off is specific to qwen35moe"*). *"A client that wants greedy
    output from Strata 0.2.x has to send `presence_penalty 0`, `frequency_penalty 0` and `repetition_penalty 1`
    explicitly; leaving them out doesn't mean 'off'."* **Consequence for us:** the 2026-10-20 q1 KV row (letters 92/93 in
    four arms) ran on `q2_0`/Flash-Next with the penalty attached, so it is a KV effect on **penalised** decoding; every
    Strata arm must declare the sampling block. Second independent reason beside `#5626`.
  - **STRATA `#5296` CLOSED WITH THE FIX NAMED: `STRATA_PF_FUSED_Q50=1`, an F16 fused prompt kernel for Q5_0 downs
    (`src/prefill/moe_fused_iq.cu`), ON BY DEFAULT ON WINDOWS gfx1151 AND OFF ON LINUX.** So the 2026-11-09 pack finding
    (a re-upload moved 33 of 48 down layers to Q5_0 and cut prompt reads 56 %) is a **per-type kernel whose default state
    differs by OS**, and a companion comment gives a **bit-exact** load-time upcast (`STRATA_Q5_DOWN_Q8=1`, `d_type` 6->8,
    blob x34/22, *"only the container changes"*) worth 1.8x decode on Intel. Our engine 0.1.47 predates both.
  - **STRATA `#5715`: THE VENDOR CONFIRMS THE q36 KV IS fp32.** On our card/RAM/OS family (RTX 5070 12 GB, 64 GB, Win11
    26H2, Qwen3.6 UD-Q4_K_XL): *"This model keeps its conversation memory in full precision on the graphics card, so on a
    12 GB card a 64K or 128K context leaves no room for the rest. At 128K the engine stops with a bare memory error
    instead of saying so ... For now, **32K is the setting that starts on your card**."* That is the 2026-10-21
    `#3303` arithmetic (45,056 B/token) promoted from inference to vendor statement, and it makes the 32,768 default a
    KV-arithmetic consequence, not a policy. `#5714` gained a partial-pin arm (`STRATA_PARTIAL_PIN=1`,
    `STRATA_PARTIAL_PIN_GIB=96`, driver 610.88) and `#5784` shows the **cuda12** asset JITing **495 s on every start** on
    an sm_120 card with no CUDA cache written - the hazard of the asset we do **not** use.
  - **`#31351`: llama.cpp's OWN ROUTER MEMORY REPORT LEAVES OUT THE DRAFT MODEL** (`--models-memory-margin`, `#21231`), so
    *"the router unloads too little"* - the `#31934` class in the server rather than a bench script, and our 2026-10-08
    MTP row ran `-md`. Plus **`#32076`** (open, +2173/-44): *"On Vulkan or Windows there should be a huge speed-up"* for
    the MoE cache without host/GPU syncs - so a cache ladder must not straddle its merge.
  - **[HFR] all five tracked packs unchanged by revision and lastModified**; the sweep returned **100 repos in ~7 hours**
    (page cap; yesterday's was 100 per day). New and named: **`Synchopate`**'s `DeepSeek-V4-Flash-0731-VQ3-64GB-CPU` and
    `Nemotron-3.5-30B-A3B-VQ3-64-CPU` (the llama-modchip author, CPU-only 64 GB packs), **`AnubysIII`**'s
    `Q8attn-Q4Kexp` scheme on GLM-5.3-Flash / gemma-4-26B-A4B / MiniMax-M2.7, **`Davidmg0815/Qwen3.8-Flash-Next-UD-
    Q3_K_XL-256exp-MTP`** (256 experts, our routing count), **`elvezjp/DeepSeek-V4.1-Flash-1017-ELVEZ-FP4`**.
  - **[ARX] THE INDEX ADVANCED TO WEDNESDAY 11 NOVEMBER: cs.CL 63 new + 49 cross + 66 replacements (178 ids); cs.LG 134 +
    101 + 148 (383 ids)** - smaller than yesterday's 127/80/157 and 295/214/517. Three read: **`2611.13412` Bursts That
    Outlast Themselves** - prefix-cached agent serving is **metastable**: a few minutes of extra arrivals leave a vLLM
    server at **~10 % hit ratio, half throughput, a backlog growing for 70 min** (9 of 12 pairs, none reverse; also on
    SGLang and Qwen3-32B SWE-bench shapes, absent without prefix caching), and **throttling admissions recovered 1 of 7
    collapsed runs while suspending admitted sessions against a capacity limit recovered all**; a CPU offload tier
    *delays* the collapse. **`2611.14246` SinkState** - hybrid (Mamba-2 + **GDN**) recurrent states are **low-rank**
    (*"linear attention sink"*), so storing them dense costs **1.9x** memory on average and 1.58x decode, on 4 models
    4B-120B. **`2611.13017` Multi-Future Drafting** - product-ranked draft trees (DFlash, DDTree) are **27-33 % chimeras**
    on a 64-node tree, *"no product-ranked tree can hold two futures that disagree in m positions without 2^(m-1)-1
    chimeras"*, so acceptance is a property of the **tree**, not only the drafter.
  - **[YT] ONE IN-WINDOW UPLOAD AND IT IS THE ONLY PUBLISHED RECIPE FOR `--moe-cache-cpu-share` THAT NAMES ITS
    PRECONDITION.** Cloud Codes, **2026-11-11**, `OG1Jd2hFhLA`, 502 s, 607 views, captions 80,802 B: *"**Every slot in a
    section of the cache has to hold an expert before the CPU share kicks in.** Until the desk is full, misses still make
    the trip"*; default **0**; needs **b12191**; author's table **24 -> 48** at a small cache and **65 -> 54** at a big
    one; an 8 GB 3070 comment goes share-off -> nearly-full for *"one and a half times"*, and *"against a no-cache
    baseline ... one and three quarters"*, so *"plan on half again, not double"*. The tuner tests two cache sizes (a tenth
    of expert memory and 3x that), records routing, fits upload + CPU + flat-split + overlap costs, replays, and **picks
    the lowest share within 5 % of the fastest** - on the author's desktop it chose **share off** at a big cache.
  - **[RD] 403 ON ALL THREE ENDPOINTS WITH A 1,522-BYTE BODY** - identical status and size to 11-10 and 11-09. Sixteenth
    failure in seventeen days, fifteenth consecutive; last success 2026-10-25. **[HN]** 200 stories (cap) over twelve
    queries: `llama.cpp`, `GGUF`, `KV cache`, `speculative decoding`, `quantization`, `WDDM` each **0**; on-axis finds are
    *"An Open Field Guide to Inference Engineering"* (**91 points**, unread), `NeuraCryption/SPECTRA` (**now has a repo**,
    still unread), *"GSD-LQ: 7B in 3.78 GB VRAM"*, and a Kepler **nc-dequant** fork matching llama.cpp `#30338` (closed
    unmerged). An adjacent sweep (`VRAM in:title`, **68** issues) found only `LocalHarness` `#69`/`#70` (a VRAM-aware
    quant picker + dashboard, i.e. a second harness) and `school-ai-server`'s **GPU power** measurement.
  - **Shortlist, cheapest first**: (1) declare the sampling block on every Strata arm (`presence_penalty`,
    `frequency_penalty`, `temperature` - an edit plus one start); (2) add the model volume to the declaration and make
    `error=433`/`stornvme` a VOID rule (an edit plus one grep); (3) record the build gates **`>= b12274`** (FP8 KV),
    **`>= b12191`** (`--moe-cache-cpu-share`), **`>= b12284`**-class (ubatch-independent topology), and do not straddle
    `#32076` (an edit); (4) make the CPU share's **fill state** a declared field - it is inert until a section is full, so
    our 512 MiB rung cannot fire it (an edit; the arm rides 6); (5) the **admission hypothesis**: our gate throttles,
    Bursts says suspension recovers what throttling does not (two starts, ~15 min); (6) `moe-cache-tune.py` at two rungs,
    **single-model** because `#31934` is closed unmerged (gated download `>= b12274`, ~40 min); (7) **FP8 KV vs `q8_0`**
    at one context reading KV bytes/token (gated download plus two starts). Items 1-4 are edits; nothing was started.
  - **Gated on Kevin**: the **0.2.13 / engine 0.1.59 / Control 0.1.59** bump (third scan unchanged; its declaration list
    gained the sampling block today, and its bounds moved again - a **vendor statement that 32K is the only starting
    context on a 12 GB card**, a **token-corruption** report on Coder + four-shard Engram in `#5705`, and three Windows
    device-detection failures); a **llama.cpp download, best named `>= b12284`**; the DeepSeek IQ2_XXS download (**now
    with `#5774`/`#5757` showing 0.1.59 cannot load Unsloth's UD sets at all**) and the ISTA-DAS Coder route; the
    candidate tests; the display-to-iGPU cable change; the TTQ 35B-A3B pack; the Colibri `v2.1.0`/`dev` probe (**now with
    a `dev` HIP decode regression**, `#2757`); the Clover / Groot task checks; the 0.1.56/0.1.57/0.1.58 control (effect
    still expected down); and one ComfyUI image pair - **now with a reason: `#17690` says Dynamic VRAM rounds bf16 LoRAs
    away**, a same-seed output change.

- **2026-11-13, privacy: the rust_lessons work is a PRIVATE repository (Kevin).** `kevinelong/rust_lessons` was
  **public** until today and was flipped with kevinelong's instruction ("make sure the work is in a private github repo"):
  verified `gh api repos/kevinelong/rust_lessons --jq .visibility` -> **private**, and there was **no Pages site** on either
  repo (`/pages` answered 404 before the change), so nothing public was broken by it.
  - **`kevinelong/rust-lessons-releases` stays public** and that is not an oversight: the `<project>-releases` pattern
    exists to hold release **assets** (MP4s, SRTs, `SHA256SUMS`, binaries), never source. Source privacy and asset
    publishing are different decisions.
  - The trigger for the rule was a **study of a third party's site** (`ask-codey.com` - structure, imagery, character,
    humour) being written into `docs/research/`. That kind of note belongs in a private repo, and so does any work that
    characterises someone else's product, whether or not it quotes them.
  - Standing consequence, matching the existing "never make a private repo public without asking" rule: **when a new
    surface or a competitive study starts in one of Kevin's repos, check its visibility first** -
    `gh api repos/<owner>/<repo> --jq .visibility` - and if it must be private, say so to the workers you spawned
    **before** they push, because a public push is not undoable by flipping the repo afterwards.
- **2026-11-13, model-selection policy (Kevin): uncensored, fits, coding - in that order of preference, all three
  required.** A model is a candidate only if (1) it is an uncensored/abliterated artifact where one exists, (2) it fits
  this box - 12,227 MiB VRAM and 63.5 GiB RAM, which in practice means a **MoE at <= ~22 GB** run with experts in RAM
  (`--cpu-moe` / `-ncmoe`); a dense model fits up to about ~20 GB - and (3) the work is coding. **Speed is a declared
  field, never a veto** (Kevin, 2026-11-13): a slow model stays a candidate when its **reasoning or knowledge measures
  higher** than the models we retain, because those tasks do not care about tok/s - an offline batch, a plan, a hard
  review, one deep answer. The veto list below is therefore a **memory** list only. Applied on 2026-11-13 to the
  Ollama store (156.5 GB -> 75.5 GB, 81 GB reclaimed, C: 80 -> 144 GB free):
  - **`Qwen3-Coder-30B-A3B` is the current official coder** - `ggml-org` publishes nothing newer (its newest repos are
    **Qwen3.8-Flash-Next, Qwen3.8-27B, Qwen3.6-35B-A3B, Qwen3.6-27B**), so "there is a newer coder to download" was
    false and the model stays until an uncensored 30B-A3B replaces it.
  - **The replacement that fits: `mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF`** (134,611
    downloads): IQ4_XS **16.4 GB**, Q4_K_M **18.6 GB**, Q3_K_M 14.7 - the same MoE shape as the model it replaces, so
    the measured rates transfer (`qwen3-coder:30b` ran 34 tok/s here; the 35B-A3B pack 47-83).
  - **Rejected on the memory rule alone, with the number that rejects them:** `Huihui-Qwen3-Coder-Next-abliterated` starts at
    **IQ4_XS 43.1 GB** (Q4_K_M 48.5); `LuffyTheFox/Qwopus3.6-35B-A3B-Coder-Uncensored-Genesis-MTP` ships only
    **Q8_0 37.8 GB**; and the most-downloaded uncensored coder of all,
    `DavidAU/Qwen3.8-27B-TURBO-Fable-...-Heretic-Uncensored-NEO-CODER-MAX-MTP` (1.6 M downloads) is **dense 27B**.
  - **The most-downloaded uncensored coder of all is ADMISSIBLE, not rejected**: that DavidAU 27B heretic/Qwen3.8 coder
    **fits** (~16-17 GB at Q4 against 63.5 GiB of RAM) and carries **MTP**; its cost is our measured **4.3 tok/s** for a
    dense 27B, which makes it a *quality-at-leisure* model - admissible for offline batch, planning and hard one-shots,
    never for an agent loop. It becomes a real candidate the moment the 414-check ranked subset or the 1,100-item
    knowledge instrument says its reasoning/knowledge is **above** Qwen3.6-35B-A3B (414/414, 88.5-89.7 %). Until that
    comparison exists, its slowness is a declared property and not an argument against it.
  - **Variant rule, unchanged from the scans:** take the official `ggml-org` quant for a first measured row, and prefer
    a community variant only when it declares something checkable - an **MTP head** (+31.2 %/token measured here), an
    **expert allocation table** (GSQ-RCO), or **fewer bytes at equal measured quality** (UD v3.1 ~111 GB vs GSQ-RCO
    3-bit <70 GB at the same speed). Names like `Qwopus`, `Holo3`, `qx64y`, `heretic` carry no measurement here.
- **2026-11-10, daily scan: llama.cpp merges a Windows unbuffered load path and a separate PLE shard, the CPU share that
  is on by default makes Strata output non-reproducible, and a cache-tuning fix was closed unmerged.**
  `NEWS-2026-11-10.md`, written against **`NEWS-2026-11-09.md`**, which closed at **2026-11-09T14:30Z**; window
  **2026-11-09T14:30Z -> 2026-11-10T14:30Z, 24.0 h**, this run started 2026-11-10T14:30:08Z. Reading only - nothing
  downloaded as a model, installed, built or run, **no engine started**, no inference, no benchmark, **`ai_bench`
  untouched**. WSL started **once** (`gh` plus `yt-dlp`) and shut down, verified.
  - **llama.cpp MERGED `#26014` "Windows unbuffered model load" (+504/-35) AT 2026-11-09T18:22:09Z AND `#31185`
    "external PLE file loading" (+313/-93) AT 18:41:02Z, AND TAG `b12233` IS THE FIRST CARRYING BOTH** - checked with
    `compare/b12230...b12233`, which is **exactly three commits** (`#31027`, `#26014`, `#31185`), not inferred from tag
    times. `#26014` is the Windows I/O issue we tracked as open since 2026-07; its body gives the 1-3 -> >9 GB/s figure
    for **Linux DirectIO on the author's PCIe 5.0 NVMe** and asks for testers, so **the Windows speed is unmeasured in the
    PR** - the code path changed, the number did not. `#31185` adds `--shard` / `--ple` (aliases) and PLE-only GGUF
    conversion for **Gemma4, Qwen3.8Next, GLM5.3Flash**: the separate home for the **28.8 GB lookup table** that 0.2.13's
    fit label stopped counting, and a way to serve several quants from one fragment. Then **`#30542` merged
    2026-11-10T11:36:29Z** (CUDA VMM pool reserved a fixed **32 GB** of VA and died on unified-memory devices with three
    pools - LLM + MTP + mmproj; halves and retries; first tag **b12246**) and **`#31957`** the two-line iGPU lazy-mode fix
    that closes `#31943`'s **2.7x pp512** inert knob. 38 commits, twelve tags `b12230 -> b12246`; `v0.9.0` unchanged.
  - **STRATA `#5626` (open, 0 comments, 2026-11-09T16:23:48Z) SAYS THE PROMPT-PATH CPU SHARE IS ON BY DEFAULT ON ONE CUDA
    CARD AND ITS TWO PARAMETERS COME FROM PER-PROCESS CUDA-EVENT TIMINGS.** From `src/prefill/prefill.cpp`, annotated
    *"0.1.41: ON BY DEFAULT"*: with `auto`, `cpu_arm` alternates until 3 ratios are in then a median wall ratio
    `cpu_gate` (probe every 29th layer), and `cpu_share_now = clamp(g/(c+g), 0.05, 0.9)` from running means - so *"a
    different timing hands a different set of experts to the CPU, and the result changes"*. `STRATA_DBG_CPU_GATE=1` shows
    two processes sharing **23 and 36 of 42** layers on one request; the vendored recipe (`STRATA_IQ_MT_MIN=1`,
    `--prompt-cache 0 --adapt-swaps 0 --pcie-frac 0`) is **not enough**, and `STRATA_PREFILL_CPU_SHARE=0.5` or `0` makes
    repeats byte-identical. **Our engine is 0.1.47, so every single-card Strata row we hold was taken with `auto` in
    force** - the q1 KV row, the resident ladder and the MTP row can no longer be quoted as determinism results.
  - **`OLLAMA #19636` PUTS THE WDDM SHARED-SEGMENT RULE IN A FOURTH ENGINE WITH A MEASURED TABLE.** Device buffers and
    pinned host buffers share one budget, *"about half of RAM: **63.6 GB on a 128 GB machine**"*; a 75 GB
    `llama3.3:70b-instruct-q8_0` at 131072 on a Ryzen AI Max+ 395 reads **62.9 GB** of shared memory and fails to
    allocate KV, **47.2 GB with `--no-host`** (loads), 46.9 with `GGML_CUDA_NO_PINNED=1`, 47.2 with `--load-mode mmap`.
    And it prices the fix: **pp512 905 -> 514 t/s at `-ngl 0`** and 997 -> 817 at `-ngl 16` with pageable host weights,
    decode unchanged - our `--cpu-moe` arms are the `-ngl 0` shape, so "make it pageable" buys RAM at a large prefill
    cost. Its own conclusion: *"`--fit` doesn't count pinned host memory on iGPUs"*. Its sibling **`#19632`** (open,
    unmerged, +2440/-35) fixes `#19463`'s 4-8x KV over-count (65 blocks counted as cached instead of 16; sliding window at
    full context; hardcoded x2 for f16; head dim from `embedding_length/head_count`), while **`#19631` was closed as a
    duplicate** - the issue closed, the fix not in the tree.
  - **OLLAMA SHIPPED `v0.40.16` AT 2026-11-09T18:21:19Z AND IT DOES NOT CARRY THE ACCOUNTING FIX.** Ripple Preview (65B
    dense), *"Qwen3.8 Flash Next uses about **27 GiB less memory on Apple silicon**"*, `/v1/responses` **no longer
    silently truncates** unless asked, `/v1/models` returns `[]` not `null`, CUDA 13.5 Windows-on-ARM, *"updated
    llama.cpp"* with no version.
  - **CORRECTION TO `NEWS-2026-11-09` SECTION 5.5: `#31934` IS CLOSED UNMERGED AND MASTER STILL CARRIES THE 3.4x BUG.**
    `merged: null`, only the bot's template/AI warning, and `device_room()` in `scripts/moe-cache-tune.py` at master
    (25,404 B, read today) still sums `(model|KV|RS|compute|output) buffer size` over the **whole log** for the main
    device. So the cache sweep runs **single-model** or carries the 15-line diff and says so.
  - **FOUR WINDOWS MEMORY ITEMS WITH NUMBERS, AND `#5715` IS OUR EXACT BOX.** `#5714`: a refused page-lock alone costs
    **60.9 s** (`11:52:03.787 -> 11:53:04.735`) and the whole start **107 s**, against **32 s** at 99 GiB - so
    `page-locking refused (out of memory); trying pageable memory` is a declaration field, not noise. `#5708`: after
    sleep/resume the **4 KB-page fallback** (`VirtualAlloc error 1450`) reports **0.00 GiB free and 0 slots** while Task
    Manager shows 7.3 of 31.5 GB dedicated used and **45.7 of 47.7 GB shared** - the shared segment can make a start
    refuse, and the read that refuses it is wrong; reboot fixes. `#5693`: **WMMA masks `STRATA_SCORES_THREAD` silently**,
    and the A/B is 1747.2 (warp) / 3048.4 (thread) / 3174.6 (WMMA) tok/s - the reporter got 0.03 % and nearly called the
    kernel broken. `#5715`: **RTX 5070 12 GB, 64 GB DDR4, Windows 11 26H2**, Qwen3.6 UD-Q4_K_XL, engine 0.1.59 - starts
    only at **32K** at **~20 tok/s** against **~60** on llama.cpp with `-ncmoe 36`, `moe-cache-mib 2048`,
    `moe-cache-cpu-share 0.95`, `ub 256` and `spec-type draft-mtp,ngram-mod` (a pairing we have never tested). Single
    runs, no control: a symptom and a recipe, never a benchmark.
  - **`#5328` WAS CLOSED BY ITS OWN REPORTER: THE 0.1.57 Ada SLOWDOWN IS GONE ON 0.1.59.** Same rig, same day, same
    method: chat 93.4 -> **95.0**, agent 110.7 -> **113.6**, 4K 2325 -> **2388**, 16K 3419 -> **3697**, needle recall 6/6
    in `#5709`. That withdraws one of the **three** reports behind the gated 0.1.56/0.1.57/0.1.58 control, and a second
    was a two-card negative that never ran the 32,768 chunk. The mechanism (`--prefill auto` takes 32,768 on CC 8.0+) is
    unchanged, so `--prefill-chunk` stays a declared field.
  - **COMFYUI `#17656` IS THE SPLIT THAT A SUM HIDES.** Windows, aimdo 0.6.0, RX 6900 XT: about **1 run in 8** takes
    sampling **430-480 s** instead of 83 s, with dedicated VRAM **12.2 -> 9.95 GB**, shared **0.46 -> 2.69 GB**, and
    **dedicated+shared the same ~12.6 GB** - *"although ~6 GB of VRAM was free"*. aimdo's own `get_total_vram_usage()`
    moved (12.45-12.69 -> 11.56) while the split's sum did not, so a "total" readout is not a substitute for the split.
    Our image arms admit on a **0.5 GiB free-VRAM floor** and score PNG bytes, so both arms pass and differ by 3.5x.
  - **COLIBRI: TWO SILENT-FALLBACK BUGS, BOTH FIXED IN `dev` 20 MINUTES BEFORE THIS SCAN CLOSED.** `#2734` (per-row int4
    container gets no host-pool staging: 12.7k prompt **134 s vs 10 s** with gs64; `CUDA_EXPERT_GB=auto` OOMs a 19k
    prompt and **falls to the CPU silently**) and `#2733` (Vulkan `--kv-slots 2` on 8 GB sends KV through the host,
    **10.5 vs 36 tok/s**, and the expert tier never gets its memory back) - both closed by **`#2741` merged
    2026-11-10T14:10:50Z** (+699/-66, 16 files), unreleased. `#2712` turns on a **packed KV cache by default** with
    `COLI_VK_KV_FP32=1` as the exact opt-out.
  - **ARXIV ADVANCED TO TUESDAY 10 NOVEMBER: cs.CL 127 new + 80 cross + 157 replacements, cs.LG 295 + 214 + 517** - the
    largest batch in two weeks. **`2611.11533` Ostinato** states llama.cpp's limitation as its motivation (*"the expert
    cache skips forward passes of more than 32 tokens to keep the experts of decode cached, so an agent waits 2.1-2.8 s
    after each tool output"*) and its insight is that a short prefill **sends 84 % of its routes to a stable set that fits
    in GPU memory**; with DeepSeek-V4-Flash on four RTX 4090D it cuts median post-tool wait **22-55 %** and finishes
    sessions **1.4-2.5x** sooner than llama.cpp and KTransformers. **`2611.12832`**: NVFP4 needs **1.32x / 1.52x** the
    exposures for the same rare-fact recall at a loss that differs by only 0.5-2 % - the loss-shaped instrument, again.
    **`2611.11299` EASE-KV**: stored memory is not **usable** memory (25.0 points from causal encoding). Methodology note
    for the next scan: `class=.list-title` matched **0** titles on pages carrying 364 and 1,026 ids; the title parse that
    works is to strip tags and take the line after a bare `Title:`.
  - **[HN] 138 STORIES OVER TWELVE QUERIES, AND THE ONE THAT PRICES OUR GATE IS A 16 GiB BUDGET CHECKED AGAINST THE OS.**
    *"I ran 120B MoE models on my 32GB M1 Max using under 16 GiB"* (34 points, 2026-11-09T19:20:34Z, engine not
    released): 8 prompts x 3 alternating rounds, weights verified byte-for-byte (144 expert tensors + all 471 non-expert),
    gpt-oss-120b MXFP4 experts at **7.84 tok/s against TUFF 10.2.2's 5.78**; under **+4 GiB** of external page-touching
    load **7.61 vs 4.43**, under **+8 GiB 7.12 vs 4.21**. An engine that *enforces* a budget lost **9 %** where one that
    only configures a number lost **27 %** - and our ladder lost 4 of 12 arms to a render the gate could not hold.
    Also logged: MoEShift (`davide-troiani/moeshift`, Qwen3.8 Flash Next at 374 tok/s prefill), and a vendor "compress any
    LLM 3x in one click" claim recorded unread.
  - **[YT] ZERO UPLOADS IN-WINDOW; THE MINED 2026-10-26 VIDEO IS THE ONLY ONE IN THE CORPUS THAT NAMES OUR CARD AND BOTH
    ENGINES.** 5 searches, 30 candidates, 8 date-checked, none in-window. Code Unpacked `uJoWWuMHNeQ` (782 s, 13,605
    views, captions 108,970 B on `en-orig`): **RTX 5070 12 GB + 64 GB RAM reads 49.7 tok/s on Strata against 15.7 on
    llama.cpp [00:02:53]**; 4K prompt 9.1 vs 41.6 [00:02:11]; TTFT 12.4 s vs 4.4 s; the **drafter needs 3.4 GB of VRAM**
    and a 3060 drops 9.1 -> 7.0 with it [00:06:39]; cache lifts llama.cpp 30.8 -> 67.8 [00:07:41] but **loses** on a
    32 GB card, 42.9 -> 35.2 [00:08:15]; one arm has llama.cpp **faster**, 87.3 vs 59.2 [00:08:59]; `--parallel` on 12 GB
    turns an 11.2 s wait into 1.8 s and costs 24 % throughput [00:09:44]. Its llama.cpp arm reads **9.1 tok/s** where our
    b11480 rows read 47-83, i.e. it is almost certainly mmap-streaming experts - which is what `#26014` and Ostinato are
    about. Second-hand: a symptom and a recipe, never a benchmark.
  - **[RD] 403 ON ALL THREE ENDPOINTS WITH A 1,522-BYTE BODY** (yesterday 0 B, 2026-11-08 189,908 B - neither the status
    nor the size is a read). Fifteenth failure in sixteen days, last success 2026-10-25. **[HFR]** all five tracked packs
    unchanged by revision and lastModified; the sweep returned **100 repos, all created in-window, all 0 downloads** (page
    cap), named in the file and none recommended.
  - **Shortlist, cheapest first**: (1) add `STRATA_PREFILL_CPU_SHARE` to the determinism block and mark every single-card
    Strata row "share = auto" (an edit plus one two-start check); (2) stop relying on `#31934` - sweep single-model or
    carry its diff (an edit); (3) correct the WDDM note with `#19636`'s 63.6-of-128 GB, the **-43 % pp512** pageable
    price and `#5714`'s 60.9 s refusal, and add "page-locking refused" as a field (an edit); (4) record the build gates
    `>= b12233` (unbuffered load + `--ple`) and `>= b12246` (VMM pool) beside `>= b12208` (an edit); (5) make `--ple` a
    pack question - the 28.8 GB table on another drive, one fragment for two quants (one conversion plus one start);
    (6) the Ostinato prediction against our 512 MiB dead zone, per-ubatch hit rate at two rungs (gated download
    `>= b12246`, ~40 min); (7) two starts pricing contention (a 4 GiB page-touching process present vs absent, ~15 min).
    Items 1-5 are edits; nothing was started.
  - **Gated on Kevin**: the **0.2.13 / engine 0.1.59 / Control 0.1.59** bump (unchanged for a second scan, now with two
    more declaration fields, with `#5328` **withdrawn** on 0.1.59 and `#5715` failing on our exact box); a **llama.cpp
    download at any tag `>= b12246`**; the DeepSeek IQ2_XXS download and the ISTA-DAS Coder route; the candidate tests;
    the display-to-iGPU cable change (now with `#5708` behind it); the TTQ 35B-A3B pack; the Colibri `dev` probe (two
    silent-fallback fixes landed today); the Clover / Groot task checks; the Strata 0.1.56/0.1.57/0.1.58 control
    (expected effect size down); and one ComfyUI image pair if the shared-memory split is to become an image-track row.

- **2026-11-09, daily scan: Strata ships 0.2.13 and deletes eight env switches, llama.cpp's deterministic Top-K lands
  exactly on b12208, and `ollama ps` turns out to under-report VRAM by 4x.** `NEWS-2026-11-09.md`, written against
  **`NEWS-2026-11-08.md`**, which closed at **2026-11-08T14:30Z**; window
  **2026-11-08T14:30Z -> 2026-11-09T14:30Z, 24.0 h**, the scheduled 06:30 run (`[Mon 11/09/2026  6:30:01.27] daily news
  scan start` after `[Sun 11/08/2026  6:37:33.83] ... exit 0` and `verify OK`). Reading only - nothing downloaded as a
  model, installed, built or run, **no engine started**, no inference, no benchmark, **`ai_bench` untouched**. WSL
  started **once** for `yt-dlp` and shut down, verified (`wsl -l -v` -> `Ubuntu  Stopped`, no `vmmem*`).
  - **STRATA SHIPPED `v0.2.13` / ENGINE AND CONTROL `0.1.59` AT 2026-11-09T12:46:51Z, AND IT IS A DEFAULTS RELEASE,
    NOT A SPEED ONE.** Feed **sequence 123**, `prerelease: false`, 42 assets, 9.70 GiB; Windows CUDA 13 engine
    **630,783,433 B** (+13,969 on 0.1.58), archs **sm_75/86/89/120/compute_120**, min driver **580.65**, build id
    **`712fec6b4297+cuda13.0`**; Control zip 73,567,347 B; both drafter packs byte-identical to 0.2.12. **Bump target is
    now app 0.2.13 / engine 0.1.59 / Control 0.1.59**; `strata components rollback` returns the engine to 0.1.58 with
    Control staying 0.1.59. Three changes alter how a row reads: (a) **six launcher-written settings are now the
    engine's own defaults** (*"so a plain engine start matches the app and the Terminal"*), the Windows-relevant one
    being **the Q8_0 hyper-connection read for Unsloth UD files on CUDA** - so a config that declared nothing inherited
    the launcher's value before and the engine's own now; (b) **eight opt-in switches were deleted as finished
    experiments** (`STRATA_METAL_ROUTE`, `_METAL_PARTIAL`, `_METAL_WPF_MIB`, `_MMVQ_PF`, `_MMVQ_SG`, `_GR_Q32_PL`,
    `_DF2_GATE`, `_DF2_ROW_MS`) and **`docs/SETTINGS.md` is new**, the registry we have been rebuilding by hand since
    2026-10-22; (c) **the fit label now measures the model files *without the lookup table*** - the **28.8 GB** shard -
    so a "fits" read from 0.2.13 is not comparable with one from 0.2.12. **Its DFlash2 per-card defaults (window 6->8,
    confidence 0.35->0.55) apply to cc 12.0 cards with 48 GB or more, so not ours** - the release says the other cards
    keep 0.2.12 values, and *"on cards where Auto picks MTP (for example 12 GB cards), the first load from the app's
    setup screen runs without a drafter"* is unchanged from 0.2.12. Speeds are bounded by two vendor declarations:
    **"Speeds were not measured again on the final 0.1.59 packages"** and "other machines and models were not measured
    again" (the measured rows are Strix Halo UD-Q4_K_XL **46.6 -> 49.1** with text differing on 30 of 36 prompts, Strix
    UD-IQ4_XS-v31 +2.0 % identical, RTX PRO 5000 IQ3_S **256-261 -> 263-265** identical). **Two items name our card:**
    a fresh install's first launch on an **RTX 5070 took 398-406 s** (against 107-118 s on 11-07, and 398/595 s for the
    same install on 0.2.12 that day) with **"We did not find the cause"** - so a first launch is not a timing baseline;
    and the vendor's tested set now includes tool chats **on an RTX 5070 with Gyro-S**. Also: **Intel Arc determinism
    fixed** (50/50 identical on an A750 against 3-5 different in 5 runs before, because **oneMKL's small bf16 matmuls
    changed from launch to launch**; `STRATA_SYCL_BF16_DET=0` restores it) - the fourth vendor library in a month
    identified as a non-determinism source, and the first fixed by a fixed-order reimplementation.
  - **`#5327` CLOSED AND IT IS THE CLEANEST `q2_0` A/B ANOTHER REPORTER HAS PUBLISHED: 0.1.54 DECODED 116.7 / 119.9
    tok/s AND 0.1.57 DECODED 45.7 / 54.3 AT 1M CONTEXT.** Single RTX 3090 24 GB, 64 GB, Linux, `--max-context 1048576
    --rope-scaling yarn --rope-scale 4 --kv int8 --kv-resident 32768`, one ~11.4k-token coding-agent payload, lane
    restarted between arms, machine rebooted before the session; the healthy arm logs **97.8 % decode cache hit** and
    **99.94 % of KV block reads from VRAM**. Two things beyond the headline: **Unsloth UD-IQ1_M paid the same regression
    (~32.6 tok/s)**, so the band is 0.1.56-0.1.58 on the host-expert path for at least two quant families; and the fix
    is **Linux-scoped** (*"the expert store loads again when free memory, the file cache or a reserved huge-page pool can
    hold it"*, contributor's own 1M-context figure **47 -> 124 tok/s**), because a hugetlb pool and a droppable file
    cache are not the Windows path - so on this box the regression's existence is **unestablished, not fixed**. The
    reporter found it by accident: *"the lane config had been pointing at the repo-local `engine/` binary, so component
    updates only took effect once the exe path was switched"* - our own 2026-10-22 stale-server class, from the other
    side.
  - **`#5289` SURVIVED 0.1.58 (8/8) AND IS NOT MENTIONED IN THE 0.2.13 NOTES, SO THE VOID RULE STANDS - AND ITS REPORTER
    RETRACTED TWO OF HIS OWN COMMENTS AS HALLUCINATED.** 8/8 long-prefill crashes across a 16K/40K/64K/120K ladder on
    0.1.58, 9 coredumps, `Prefill::run_impl` at **`+0x34caa7`** (was `+0x2de9fa` on 0.1.56); `STRATA_KVA=1` with an
    IQ3_XXS pack does not fault, so the pack family is the trigger. Two corrections to yesterday's file: the clean
    **`STRATA_KVA=0` arm is a 0.1.56 result and was never re-tested on 0.1.58**, and at 2026-11-05T11:46:30Z the
    reporter deleted comments citing *"a maintainer root-cause reply and a fix ('#5277', 'engine 0.1.57', a self-update
    dated 2026-11-05): none of that exists"* - **a self-retraction of fabricated citations inside a thread, which is the
    failure mode this file's dating rules exist for, and a reason to enforce the rule in the runner rather than trust the
    thread.**
  - **llama.cpp `#31084` MERGED AT 2026-11-08T14:42:58Z AND TAG `b12208` *IS* THAT MERGE COMMIT** (compare
    `b12208...57d04820df` -> **identical**; b12210 is 2 behind, b12220 12, b12224 16). The deterministic radix Top-K:
    **mean KLD 0.0011 -> 0.000000**, same-top-p **99.48 -> 100.000 %**, benchmark **geomean 0.89 of master** (faster, and
    `131072x32 k=2048` **61.65 -> 46.55 ms**). Declared remainder: **with CCCL 3.4.3+ one or two rows still go through
    `DeviceTopK`** (single-token decode for the indexer), and other backends were not touched. So **the safe download
    name for everything we have shortlisted is `>= b12208`** (supersedes `>= b12202`), and a determinism row now names
    build + top-k implementation + CCCL, exactly as `ubatch` was added on 2026-11-01.
  - **A WINDOWS WORKING-SET LEAK HAS A MEASURED FIX AND ITS OWN LIMITATION EXCLUDES US.** `#31709` makes
    `llama_mmap::impl::unmap_fragment()` actually release pages: **22.75 -> 0.51-0.53 GB** full offload, **22.93 ->
    11.41 GB** partial, **23.73 -> 2.74 GB** `mmap+mlock`, identical output text (Arc Pro B70, SYCL, Qwen3.8-27B
    UD-Q6_K_XL). But *"a separate heavy expert-offload test showed no reduction because the retained spans covered almost
    all of the files"* - **which is `--cpu-moe`**, our configuration. What it supplies is a mechanism for something we
    measure but never explain: free physical at ready is not a function of file size, and the working set stays behind
    (our "a rate inherits the machine's prior workload" and the in-run commit decay). Also in-window and ours:
    **`#31927` moves MTP's target hidden states to a device buffer, "4-10 % faster prefill on all the models I
    tested"** (+453/-61, 31 files) - a third MTP-path change in three weeks, so our 2026-10-08 MTP row stays a b11461
    row; **`#31896`** makes backends **refuse** a precision they cannot honour (CUDA rejects `PREC_F32` for `MUL_MAT` on
    Ampere+ and for `MUL_MAT_ID`) instead of silently approximating; **`#31943`** is the inert-knob class again -
    `LLAMA_LAZY_MODE_AUTO` keys on the *device* rather than on whether mmap is in use, so an explicit `--load-mode mmap`
    on an iGPU still disables it and `llama-bench -p 512` reads **671.24 -> 247.09 tok/s** (**-2.7x**, fixed to 586.17
    with `-lzm on`); **`#31947`** is a fourth engine whose load-time VRAM prediction disagrees with reality
    (unsloth GLM-5.3-Flash UD-IQ3_XXS); **`#31913`** (sticky NaN in recurrent state) and **`#31937`** (escape control
    characters in tool arguments - the tool-call argument path has now had two correctness fixes in two days) ride any
    bump; `#26014` (Windows unbuffered load) still open; 23 commits in-window, newest tag **b12224** with
    `llama-b12224-bin-win-cuda-13.5-x64.zip` **170,949,548 B**.
  - **THE TOOL BEHIND LAST SCAN'S TOP EXPERIMENT HAD A 3.4x ACCOUNTING BUG, FOUND AND FIXED IN-WINDOW.** `#31934`:
    `device_room()` in **`scripts/moe-cache-tune.py`** returns the last free-memory report but sums buffer sizes over the
    **whole log**, so with a draft model (`--spec-type`, `-md`) the main model's buffers are subtracted twice and
    `--moe-cache-mib` is capped at **1,691 MiB where 5,696 MiB runs fine** (the fix reports 4,809). Single-model is
    unchanged, and there was no real-hardware reproduction. **A cache sweep therefore runs single-model or carries this
    fix** - the same configuration `#31497` had to fix in the engine on 2026-11-08.
  - **`ollama ps` IS NOT A MEMORY MEASUREMENT: 2.50 GB AGAINST `nvidia-smi`'s 10,966 + 11,748 MiB, AND "100 % GPU" FOR
    A SPLIT MODEL.** `#17251`, open since 2026-07-18, 7 comments, new comment 2026-11-09T05:27:08Z on **2x RTX 3060
    12 GB**; two earlier boxes show the same shape (**23 GB then 12 GB** against *"around 90 GB across 4 GPUs"*;
    **851 MiB** against `mem_info_vram_used` **8,127,397,888 / 8,573,157,376 B**, where the log says *"failed to measure
    the memory of the extra model, fitting without it"* and the figure matches only the assistant model). **Two of our
    own notes used this readout as evidence** - the 2026-10-09 iGPU probe and the 2026-10-20 decision replay (*"1.1 GB,
    100 % GPU"*) - so both need a dated correction line. Cross-engine, the same window adds **Ollama `#19616`**
    (*"OLLAMA_LOAD_TIMEOUT of 300 seconds is too damn short"*), the fifth `startup_wait_expired` instance in three weeks
    and the third engine shipping a load deadline our packs can exceed.
  - **COMFYUI `#17634` STATES THE DEFECT AS A FEATURE: "PRECISION FOLLOWS MEMORY PRESSURE, SO CHANGING AVAILABLE VRAM CAN
    CHANGE GENERATED OUTPUT".** A draft PR (created 2026-11-09T13:58:21Z) that drops refinement tiers under VRAM
    pressure in Full/Compact/Core VBARs and restores them after compact residency is evicted, with its own honest
    validation line: *"Short smoke checks only; not a full platform, low-VRAM, quality or determinism validation."* Our
    image harness declares a **0.5 GiB free-VRAM floor** and scores determinism as same-prompt-same-seed PNG bytes, so a
    run clearing the floor by 0.4 GiB and one clearing it by 1.4 GiB could render **different images at the same seed**
    and both pass the floor. Also `#17630` (INT8 linear, cuBLAS handle 1), `#17626` (AIMDO host-buffer mmap), `#17624`
    (Windows + ROCm partial load). **Nothing merged in-window**, so v0.44.0 still carries the dynamic-VRAM defects.
  - **STRATA'S 60-ITEM BURST CONTAINS THE BEST PACK-ACCOUNTING MEASUREMENT WE HAVE.** `#5296`: unsloth's 2026-11-04
    re-upload of UD-IQ4_XS moved **33 of 48 down layers to Q5_0**, which is not in `d_covered()`, so those layers leave
    the fused prompt path - prompt reads **870 -> 381 tok/s at 2.5K (-56 %)** and **1234 -> 718 at 100K (-42 %)**, agent
    run **80.1 -> 148.2 s**, back to 80.1 on the pinned revision. DFlash2 acceptance also falls **0.75 -> 0.68**. So **an
    expert-type histogram, not a file size or a revision, is what a pack declaration needs.** `#5595` (+48) is the
    Q4_K-down instantiation `#3699` asked for on 2026-10-22, validated on **Windows CUDA (MSVC 14.51, sm_86)** and
    **still unmerged, so 0.1.59 does not carry it**. `#5659` prices the host output head: **25.4 ms/window at 46.4 tok/s
    in VRAM against 67.4 ms at 19.6 tok/s in pinned host**, i.e. ~12 GB/s PCIe read against 47.6 GB/s from the engine's
    own CPU kernels - the cleanest host-head number we hold.
  - **ARXIV ADVANCED TO MONDAY 9 NOVEMBER AFTER THREE FROZEN DAYS: 41 new + 37 cross + 68 replacements = 146 cs.CL, and
    121 + 92 + 204 = 417 cs.LG.** The three read: **`2611.09825` BitDecoding-FP4** puts the FP4-KV accuracy loss in the
    **query** (*"cutting query logit error from 60 % to 1 %"*) rather than in the cache keys - which explains why a naive
    `q4_0` KV measured as a wash and why nobody could demonstrate FP4 KV (2026-10-29); **`2611.09424` MINE** is
    *lossless* dtANS entropy coding for single-stream decode, the one compression class that cannot move answers, aimed
    at exactly our bandwidth-bound **0.527 GiB/token** regime; **`2611.09709` RidgeFill** is the published retrofit of
    what Strata already ships as a product (prompts over ~3,700 tokens skipping the last 20 layers, **16K ~34 % faster,
    top-1 unchanged in 99.5 % of 799 positions**, 2026-10-24) - a 34 % prefill win we have never measured as a switch,
    and it depends on calibration text, the same provenance problem as our `.strp` profile. Screen: 22 of 146 and 41 of
    417 titles matched our axes.
  - **[HN] 1,000 STORIES, 58 MATCHES; THE 446-POINT ITEM IS A FIT CLAIM ITS OWN THREAD DISPUTES.** **llama-modchip**
    (`synchopate/llama-modchip`, 695 stars, created 2026-10-29, Apache-2.0, Windows pack included) claims 284B DeepSeek
    at **56.56 GiB / 1.71 bpw**, **57.61 GiB VmRSS at 256K**, 44.36 tok/s prefill on 16-core Zen 5 and 9.1-14.7 tok/s
    decode with **0 GPUs**, via a quantisation transcoder, 4-level AVX-512BW cache-blocked tiling, **non-temporal MoE
    streaming "so cold expert weights do not evict hot KV cache lines from L3"**, and a **live-VRAM `--n-cpu-moe`
    solver**. The thread contradicts the baseline arithmetic (*"unsloth's IQ2_XXS GGUF is 91GB, even their smallest
    IQ1_S is 82.5GB... I wonder which model/quant the number even refers to"*), notes the quant is unstated, and the
    measured complaint is latency: *"116 seconds to process 43 input tokens"*. `[INFERENCE]` it cannot run here: 57.61
    GiB RSS leaves ~5.9 GiB free of 63.46 on Windows, under the 9 GiB floor. The transferable piece is the **NTA
    mechanism**, which explains our rate moving with prior workload. Also kept: **DSpine for Qwen3.8-27B** (pairs with
    llama.cpp `#31941`, a fourth drafter family) and AMD's admitted driver writing continuously to SSD.
  - **[YT] ZERO UPLOADS IN-WINDOW, AND THIS `yt-dlp` HAS NO `ytsearchdate` AT ALL.** `ytsearchdate6:` and `ytsearchdate:`
    both fail with `Unsupported url scheme`, so previous scans' "searched by date" was really `ytsearch` plus per-video
    metadata; this run used `ytsearch6` (**30 candidates**) and **11 metadata calls** to date **10** - none on 11-08 or
    11-09. Mined the newest on-axis one, Execute Automation **2026-11-06** (`q3NIYKpVIMs`, 625 s, captions 92.56 KiB on
    `en-orig` after `en` returned **429**): it puts our two pack families on one machine - **Unsloth UD v3.1 at ~111 GB
    reading 107-117 tok/s against GSQ-RCO 3-bit at <70 GB reading ~110**, with the quality difference *"not a lot"* -
    which prices the +15 %-accuracy claim at **+58 % bytes and no speed loss**. One machine, no repeats, vendor claim.
  - **[RD] 403 ON ALL THREE ENDPOINTS WITH A ZERO-BYTE BODY** - different from the 189,908-byte block page of 2026-11-08,
    which is why neither status nor byte count is a read. Fourteenth failure in fifteen days, tenth consecutive day
    without Reddit. **[HFR]** all five tracked packs unchanged by revision and lastModified; the broad sweep returned
    **80 repos created in-window, all 0 downloads**, two on our family (`oguzeldereli/ttf-Qwen3.8-Flash-Next-GGUF`;
    **`kaban-baku/Qwen3.8-Flash-Next-UD-IQ1_M-384Exp-Fast-GGUF`**, whose name advertises **384 experts** where we route 8
    of 256 - a second pack field to declare), plus a **REAP-25** Mistral port (the `2611.07654` regime).
  - **Shortlist, cheapest first**: (1) **re-pin the Strata declaration to 0.1.59** - drop the eight deleted switches,
    cite `docs/SETTINGS.md`, add "engine default, not launcher-written" (an edit, and it changes the reading of rows we
    hold); (2) **record which readout produced every memory number and never let `ollama ps` stand alone**, which also
    absorbs the working-set readback and the new fit-label caveat - one field, three defects (an edit plus one sample);
    (3) **add the build gate to the determinism declaration: `>= b12208` plus the CCCL version** (an edit); (4) **put
    the pack's expert-type histogram beside its revision**, because a re-uploaded quants set cost -56 % prompt at 2.5K
    (an edit plus one header read); (5) **make `STRATA_KVA=1` on a `q2_0` native pack VOID before start and re-establish
    the KVA=0 control on 0.1.58+** (an edit, then one start); (6) **check `--prefill-borrow` exists in our engine line**
    (one grep plus an edit, still unverified because the binary is under `ai_bench`); (7) **the
    `--moe-cache-cpu-share` sweep on `>= b12208`**, single-model or with `#31934`, cache and `--n-cpu-moe` fixed per cell
    (one gated download, ~40 min). Items 1-6 are edits; nothing was started.
  - **Gated on Kevin**: the **0.2.13 / engine 0.1.59 / Control 0.1.59** bump (target moved again, now bounded by
    `#5289`, the 398-406 s RTX 5070 first launch, and *"speeds were not measured again on the final 0.1.59 packages"*); a
    **llama.cpp download at any tag `>= b12208`**; the DeepSeek IQ2_XXS download and the ISTA-DAS Coder route (now with
    `#4818`'s **SWE-bench Verified 75.60 -> 79.20** on the rebuilt IQ1_M); the candidate tests; the
    display-to-iGPU cable change; the TTQ 35B-A3B pack; the Colibri `v2.1.0` / `dev` probe (9 days); the Clover / Groot
    task checks; the Strata 0.1.54/0.1.56/0.1.57/0.1.58 control (now with §2's 2.4x expected effect size on the Linux
    path); and one ComfyUI image pair if `#17634`'s determinism declaration is to become an image-track row. Nothing
    scheduled, no engine started, no gate touched, `ai_bench` not read.

- **2026-11-08, daily scan: the cache-share lever we could never build finally merges, our own reference pack was
  silently re-converted, and a Q2_0 native pack still hard-crashes the newest engine.** `NEWS-2026-11-08.md`, written
  against **`NEWS-2026-11-07.md`**, which closed at **2026-11-07T14:30Z**; window
  **2026-11-07T14:30Z -> 2026-11-08T14:30Z, 24.0 h**, the scheduled 06:30 run (`[Sun 11/08/2026  6:30:01.77] daily news
  scan start` after `[Sat 11/07/2026  6:41:04.29] ... exit 0` and `verify OK`). Reading only - nothing downloaded as a
  model, installed, built or run, **no engine started**, no inference, no benchmark, **`ai_bench` untouched**. WSL
  started **once** for `yt-dlp` (4 searches, 7 metadata calls, 3 caption files, one landing at 85,608 B after a 429) and
  shut down, verified (`wsl -l -v` -> `Ubuntu  Stopped`, no `vmmem*`).
  - **llama.cpp MERGED `#30966` AT 2026-11-07T16:20:59Z - THE `--moe-cache-cpu-share` LEVER BLOCKED SINCE 2026-10-24,
    WITH ITS TUNING SCRIPT.** +1169/-183, **18 files**, 14 commits, and it adds `scripts/moe-cache-tune.py`
    (`python3 scripts/moe-cache-tune.py -- build/bin/llama-server -m model.gguf -cmoe -t 8 -c 32768`), six runs, the
    model read once. Its own output (author's desktop, `Qwen3.8-Flash-Next-IQ4_NL`, 64,800 MiB of experts, 24,000 MiB
    cache budget): **6,464 MiB -> 24.2 (share 0) / 29.6 (0.5) / 47.6 (0.95)**; **19,392 MiB -> 65.5 / 66.4 / 54.1**, hit
    rates 73.3 -> 61.5 and 93.5 -> 71.6 %. Two rules we already held are now in the tree: the **share's sign depends on
    cache size**, and **a big cache at share 0 beats a small one at a high share**. The hold was `#29510`'s
    correctness fix, so the item changes from "needs a hand-build" to **"needs any tag from 17:00Z on 11-07"**. Tags in
    window: **b12202** (11-08T08:11:09Z), b12206, **b12207** (14:20:48Z); anything published before 16:20:59Z on 11-07
    cannot carry it, so **the safe name is >= b12202, not b12189** (yesterday's figure). `v0.9.0` is still the versioned
    release and still carries one 7-byte `nightly-tag.txt`.
  - **`#31888` MERGED TOO AND IT REPRICES THE SHARE: at a 4x cache, share 0.95 goes 86.9 -> 93.2 tok/s.** +3/-0, **one
    file**, merged 2026-11-08T13:29:12Z: "Expanding `cur` before the lookup fixes the issue where the CPU waits for the
    GPU in every layer with models such as Gemma 4"; Gemma 4 TG **+7-9 %** with `-cmoe` and an optimal share, **"logits
    were identical"** (dummy-verified on Muse Spark, Nemotron H latent, Kimi K3/K3.1). **So a share row now names its
    build**, exactly as a cache row names its policy. Also merged: **`#31497`** (2026-11-08T06:11:07Z) - the MoE cache is
    no longer applied to the draft model, the collision we priced 2026-11-01 - and **`#31854`**, which switches the CPU
    backend's F16 matmul to **F32 `src1`** (conv "more precise", `vec_dot_type(F16)` now `F32`), i.e. a **numerics change
    on the `--cpu-moe` path we run**; **a row crossing that merge cannot claim text identity without re-baselining**.
    `#31861` (UTF-8 sanitising in four PEG tool-call paths, two new failing-before tests) matters to the agent track;
    **17 commits** total in the window.
  - **OUR REFERENCE PACK WAS RE-CONVERTED AND THE SOURCE MODEL MOVED WITH IT.** `ggml-org/Qwen3.6-35B-A3B-GGUF`
    **`7878dc9a90` -> `eb0b3cc97f`** (2026-11-08T04:19:45Z, "Upload folder using huggingface_hub"), 14 files,
    **136,330,127,729 B = 126.97 GiB**, and `.src_sha` now reads **`PRIMARY=345d467b...`** against **`995ad96e...`**
    recorded 2026-10-22 (`DFLASH=f181eece...`). **Q4_K_M grew 19,473 -> 19,591 MiB (+118)**, so it is a re-quantisation,
    not a README edit - **our staged `baec3ebe` copy is two conversions old** and a fresh download is different bytes
    under the same name. Sidecars unchanged in role (mmproj BF16 902,822,144 / Q8_0 614,194,304; mtp 3,735,545,920 /
    1,060,038,720 / 1,990,649,920; dflash 782,819,776 / 421,061,056), so the 2026-11-02 sidecar arithmetic stands and the
    **pack_revision field is the fix**. New and logged, not recommended: `Ninnix96/Qwen3.8-Flash-Next-GSQ-RCO-Coder-22GB-gguf`
    (created 11-08T12:00:36Z, two `IQ2_XXS` shards, licence `other`) which ships `SHA256SUMS`, `quantization.json`,
    `recipe.json`, `tensor-sha256.json` and `validation.json` - the self-validating shape we asked for on 2026-11-02.
  - **`#5289` REPRODUCES ON ENGINE 0.1.58: Q2_0 NATIVE + `STRATA_KVA=1` IS 8/8 SIGSEGV ON THE FIRST LONG PREFILL.** The
    2026-11-08T11:41 comment builds from tag `v0.2.12`, sm_86, same no-AVX512 Zen2 host: **8/8 crashes across a
    16K/40K/64K/120K ladder, 9 coredumps**, `Prefill::run_impl` offset **`+0x34caa7`** (was `+0x2de9fa` on 0.1.56),
    `read at NULL+0x128`. Its A/B/A is three rows: IQ3_XXS + KVA clean (prefill 1,043-1,088, decode 47-49); **Q2_0 + KVA
    crashes**; Q2_0 without KVA **clean** (prefill 952.8, decode 49.9). **Our pack family is `q2_0`, so this is a
    VOID-before-start rule, not a slowdown note** - our 0.1.47 predates KVA (`#4927`'s `--batch`/`--parallel` gating
    arrived with 0.1.55), so no row of ours is at risk.
  - **`#5570` NAMES THE SWITCH OUR CHUNK LADDER HAS BEEN MEASURING AND DECOMPOSES A 16 GB CARD.** The Qwen engine
    **does** document **`--prefill-borrow` / `--no-prefill-borrow`** (`src/program/generate.cpp:835-837`, parsed at
    `:3552`; prices at `docs/INTEL.md:184-186`, `docs/BATCHING.md:613`, `docs/STRIX_HALO_WINDOWS.md:96`) - the loan our
    2026-10-27 and 2026-10-31 ladders measured from the outside. The DSV4 engine has only the undocumented
    `DS4_BORROW` (`ds4_model.cu:1993`), and the reporter's A/B is the trade in one table: **297 -> 612 experts in VRAM,
    decode 12.37 -> 13.56 (+9.6 %), prefill 752 -> 663 (-12 %), four-way parallel 6.20/24.81 -> 7.09/28.35**. The second
    comment is the instrument finding: **`ds4: CUDA0 memory report: ... scratch 2.03 GB (1933 MiB), in use 16.71 GB,
    free 340 MiB`** - a region the layered line omits, **2 GB = 12 % of a 16 GB card**, printed only behind an env var,
    while `nvidia-smi` during the run read 15,489 MiB used / 489 free. The decomposition: weights+experts+caches 11,663
    MiB, CUDA context 230, cuBLAS/Lt 12, vision tower 319, staging ring 813, prompt chunk buffers ~864, desktop+driver
    772, unexplained ~940.
  - **THREE MORE STRATA ITEMS, EACH ONE DECLARATION-SHAPED.** **`#5589`** (RTX 4090 **48 GB** + 282 GiB, engine 0.1.58
    `8a42a9457`): DSV4.1 2.25 bpw reads **~1.55K tok/s prefill at 18K** and **58-79 tok/s decode**, and its four A/Bs
    are all ours - **the borrow is worth +25 % prefill**, **`--prefill-chunk 2048` costs 49 %**, **`--parallel 2` adds
    nothing**, DSpark `auto` decides off. **`#5585`**: 0.2.12 + `--vision cpu` inflates a load from 552 s to 726 s and
    then >945 s, past `--startup-wait 948`, giving **exit code 6 and a restart loop** on two independent boxes - the
    `startup_wait_expired` class, and the log's `no CUDA-capable device is detected` is the kill, not the cause.
    **`#5297`** (8 comments): a user asks whether Strata will support Unsloth's Dynamic V3.1 `UD-IQ2_XS`, claimed ~9 GB
    smaller while matching GSQ-RCO `IQ3_S`. Strata took **0 commits on `main`** and merged **0 PRs** in the window.
  - **OLLAMA'S VRAM ACCOUNTING IS BEING FIXED IN PUBLIC, AND ONE PR CORRECTS OUR OWN ATTRIBUTION.** **`#19609`**
    (created 2026-11-08T12:24:20Z) fixes **`#19463`** - the 4-8x hybrid KV over-prediction from 2026-11-02 - by reading
    `attention.key_length`/`value_length`, counting only non-recurrent layers, and scaling by `OLLAMA_KV_CACHE_TYPE`
    (`q8_0` 1.0625 B, `q4_0` 0.5625 B). **`#19393`** stops billing CPU-resident input tensors: Gemma 4 E-series keeps
    `per_layer_token_embd` on the CPU, **5.25 of the 8.01 GiB file**, so the prediction drops **10.6 -> ~5.35 GiB** under
    a 6.24 GiB eviction threshold, tested on an **RTX 5070 Ti Laptop 12 GB Windows**. **`#18978` fixes `#17380` and
    corrects us**: `CUDA error: shared object initialization failed` + `0xc0000409` is **lazy CUDA module loading failing
    under host memory/commit pressure**, not the `CUDA_Host` -> `CPU` buffer fallback (that is a co-symptom;
    `GGML_CUDA_NO_PINNED=1` loads 5/5 with RAM free, **8/8 crash under pressure**, `CUDA_MODULE_LOADING=EAGER` loads
    6/6, a desktop 5080 saw 5/5, 5/5, 3/3). EAGER costs every load (**17.1 -> 19.6 s**, ~110 MiB VRAM) so the fix is a
    **retry**. `#19463` itself is still open; **1 PR merged** in Ollama's window and it is MLX-only.
  - **COMFYUI: THE `int8_convrot` UNLOAD LEAKS, AND THREE aimdo.dll CRASHES LAND ON RTX 50-SERIES.** **`#17597`**:
    after one `int8_convrot` txt2img, `POST /free {"unload_models": true, "free_memory": true}` returns 200 and
    **+9.3 GiB VRAM and +20.1 GiB RAM stay held** (+13.4 / +26.3 on the Qwen stack), the next job OOMs at `VAEDecode`;
    reproduces on v0.41.0 **and** v0.44.0, aimdo 0.5.6 **and** 0.6.0; plain `flux1-dev-fp8` leaves **+0.4 GiB**. The tell:
    torch's accounting still lists the unloaded weights as **allocated**, "live references, not fragmentation".
    **`#17609`**: Dynamic VRAM (the default) crashes with `CUDA error: invalid argument` on the **second** prompt while
    re-preparing a Qwen 3.5 9B `int8_convrot` encoder, 4060 Ti 16 GB; **`--disable-dynamic-vram` is 100 % stable** at
    11.5 GB instead of 14.5. **`#17559`** (closed) / **`#17606`** / **`#17595`**: `aimdo.dll` `0xc0000005` stack
    overflows from `cleanup_prefetch_queues -> cleanup_malloc_graph`, 5060 Ti, with a 96-150 GB page file so memory is
    not the constraint. Our image arms run **nvfp4** (the `int8_convrot` checkpoint was the one that **failed to load**
    on 2026-10-20), so the leak is not yet our failure mode - but the crash cluster is our card family. The **5 PRs
    merged** in ComfyUI's window are none of them VRAM-shaped.
  - **A THIRD OF THE OLLAMA/STRATA EVIDENCE IS THE SAME DEFECT, AND IT IS OUR GATE.** Three engines now report that the
    memory a scheduler predicts is not the memory that exists - Ollama by **4-8x** on hybrid KV, Strata's `#5496` by
    **5.4-6.3 GiB per card** (2026-11-07), and `#5570` by an unreported **2.03 GB scratch**. Our admission rule reads
    free commit and free VRAM from the OS and never reads the engine's own report. **The cheapest correction on the
    board is a readback field**, and it changes the reading of rows we already hold.
  - **ARXIV DID NOT ADVANCE, SECOND CONSECUTIVE DAY** - both listings still dateline **"Fri, 6 Nov 2026"**, cs.CL **606
    / 94 new** and cs.LG **1,458 / 224 new**, `/new` at 160 and 417 blocks (identical to yesterday). Three frozen-batch
    papers read: **`2611.07605`** "The Gating Mechanism of KV Cache Eviction" - a gate inside the softmax **cancels when
    constant**, so a frozen backbone's loss **prefers the no-op**: eviction that looks free under a perplexity
    instrument is measuring the instrument. **`2611.07217`** TileQuant - precision per **hardware-aligned 2D tile**, not
    per column, because "sensitivity varies within columns"; the training-free form of the within-tensor axis our packs
    already exercise blind. **`2611.07654`** - REAP pruning of four MoE models: at **25 %** pruning, English
    comprehension falls a median **1.7** points and **Lithuanian 21.4**, asymmetric in both directions. **That is the
    strongest single item about our own `.strp` expert profile**, which we have never tested for provenance.
  - **PLATFORM HEALTH.** **[GH]** all five answered; llama.cpp 17 commits and 3 relevant merges; Strata 0 commits on
    main; Ollama 1 merge; ComfyUI 5 merges. **[REL]** zero new releases - Strata `v0.2.12`, llama.cpp `v0.9.0`, Ollama
    `v0.40.15` (5 days), ComfyUI `v0.44.0`, Colibri `v2.1.0` (8 days) all unchanged. **[HFR]** the reference pack moved
    (above); `unsloth` `084c631ac2`, ISTA DSV4.1 `65d53bc8be`, Coder `54229d38`, Kolibri APEX `0fd62efa` unchanged by
    revision **and** lastModified; 60 GGUF repos created in-window, all small personal builds. **[YT]** 4 searches, 24
    candidates, 7 dated, **0 in-window** (Sunday); mined Stack Current `pBSyKf1BJf8` (2026-11-05, 655 s, 49 views) -
    which **independently reproduces our 512 MiB dead zone** (26.8 no cache, **20.4 at half a gigabyte, -24 %**, 80.7 at
    10.5 GB and still rising), gives a **cliff with no error** (`--n-cpu-moe` 48 -> 44 = 80 -> 23.6 tok/s, -70 %), states
    that **llama-bench cannot set the cache and feeds random tokens** (**67.5 real text against 93.6 random, 38 %**), and
    says plainly "**I found no published tokens per second for this cache on a 12 GB card**". **[RD]** 403 on both JSON
    endpoints (189,908 B block page) and a 302 on the RSS - **thirteenth failure in fourteen days, tenth consecutive**.
    **[HN]** 392 stories, 20 matches: Maple (Show HN, 13 points, sub-2-BPW MoE pruning, 27 stars, licence NOASSERTION,
    **README 404** - a lead, not an item), a single commit claiming the MTP **drafter's** quant moves acceptance (third
    such datum), and VindexLLM (a Delphi Vulkan Windows engine, unmeasured).
  - **Shortlist, cheapest first**: (1) put the **engine's own memory report incl. `scratch`** into the declaration
    template and read engine-reported in-use against `nvidia-smi` (an edit; three engines disagree by 4-8x / 5.4-6.3 GiB
    / 2.03 GB); (2) add **`--prefill-borrow` / `--no-prefill-borrow`** to the declaration list and check it exists in our
    engine line (`--help | grep`, a normal session - item 1 of the last three scans to survive); (3) make
    **`STRATA_KVA=1` on a `q2_0` pack VOID before start** (`#5289`, 8/8 on 0.1.58 - an edit); (4) add **`pack_revision` +
    `.src_sha` + a file digest** (the reference pack moved twice since our copy - an edit plus one read); (5) the
    **`--moe-cache-cpu-share` sweep** with `scripts/moe-cache-tune.py`, cache and `-ncmoe` fixed per cell (one gated
    download **>= b12202**, ~40 min - unblocked after five weeks); (6) **test the expert profile's provenance** with and
    without `--expert-profile` on two task shapes (two starts, no download - `2611.07654`); (7) add the **top-k
    implementation and CCCL version** to the determinism declaration (`#31084`: non-deterministic KLD 0.0004-0.011, and
    `DeviceTopK` still serves single-token decode at CCCL >= 3.4.3). Items 1-4 and 7 start nothing.
  - **Gated on Kevin**: the **0.2.12 / engine 0.1.58 / Control 0.1.58** bump (target unchanged for a second scan, now
    with four more declaration fields and bounded by `#5289` and `#5585`); a **llama.cpp download at any tag past
    b11480, now best named `>= b12202`** (first window tag certainly carrying `#30966` + `#31888` + `#31497`); the
    **DeepSeek IQ2_XXS download** and the ISTA-DAS Coder route; the candidate tests; the display-to-iGPU cable change;
    the TTQ 35B-A3B pack; the **Colibri `dev` probe** (further ahead again after a six-part DSV4 merge at
    2026-11-08T14:10:01Z, still unreleased); the Clover / Groot task checks; and one ComfyUI image pair if the
    `int8_convrot` leak is to be an image-track row. Nothing scheduled, no engine started, no gate touched, `ai_bench`
    not read.

- **2026-11-07, daily scan: Strata ships 0.2.12 with a file-tier accounting fix on the 12 GB path, llama.cpp's pinned
  buffer turns out to be reallocated 33 times per batch on our exact card, and a third engine runs the 510 GB model by
  gating 2-bit words on the model's own confidence.** `NEWS-2026-11-07.md`, written against **`NEWS-2026-11-06.md`**,
  which closed at **2026-11-06T14:30Z**; window **2026-11-06T14:30Z -> 2026-11-07T14:30Z, 24.0 h**, the scheduled 06:30
  run (`[Sat 11/07/2026  6:30:01.78] daily news scan start` after `[Fri 11/06/2026  6:40:41.57] ... exit 0` and
  `verify OK`). Reading only - nothing downloaded as a model, installed, built or run, **no engine started**, no
  inference, no benchmark, **`ai_bench` untouched**. WSL started **once** for `yt-dlp` (5 searches, 7 metadata
  extractions, 2 caption attempts, one succeeded at 108,090 B) and shut down, verified (`wsl -l -v` -> `Ubuntu  Stopped`).
  - **STRATA SHIPPED `v0.2.12` / ENGINE `0.1.58` (2026-11-07T08:54:40Z, tag commit `146df3c`, feed sequence 122, 42
    assets, 9.70 GiB) AND ITS 12 GB SECTION IS THREE TESTABLE STATEMENTS.** (a) **Prompts on UD-IQ4_XS-v31 read 87 -> 264
    tok/s at 2K and 361 -> 981 at 32K** on an RTX 3060 12 GB, with output **code +37 %, agent +34 %, JSON -18.9 %**.
    (b) **THE SECOND START-UP CHECK NO LONGER COUNTS THE ENGINE'S OWN MEMORY AS FREE**, so it stops switching to the
    slower file cache - **3 of 3 starts on 0.2.11, 0 of 3 on 0.2.12** - with the new line `strata: expert reads now go
    through the file cache (X GiB of RAM free for them, Y GiB limit)` and `STRATA_FILE_TIER_HONEST=0` as the back-out.
    That is the switch that cost an order of magnitude in our own 2026-10-27 arms (file-cache arms decoded **4.1-16.6**
    against **23.1/87.0**), so **the file-tier line becomes a declaration field**. (c) A **tuned DFlash2 drafter
    (0.34 GB; 0.52 GB Intel Arc)** becomes Auto on 12 GB NVIDIA cards **for UD-IQ4_XS-v31 only** - our pack is `q2_0`,
    which appears in no Auto rule, so the drafter decision is unchanged by name. **Two declarations bound every row**:
    *"speeds were not measured again on the final 0.1.58 packages"*, and reporting changed so **"a short request admitted
    into a slot now reads 125, not 215, tokens per second because admission time is counted"** - a 42 % move with no
    engine change. Rollback `strata components rollback` -> engine **0.1.57** with Control staying 0.1.58. Windows CUDA 13
    engine **630,769,464 B** (+2,956,904 on 0.1.57), control zip 73,442,655 B.
  - **LLAMA.CPP REALLOCATES AN ~80 MiB PINNED HOST BUFFER EVERY TIME A REQUEST FINISHES, MEASURED ON AN RTX 5070 12 GiB
    SM120 - OUR CARD.** `#31840` (2026-11-07T06:16:50Z): v0.9.0, driver 595.99.02, CUDA 13.4,
    `CMAKE_CUDA_ARCHITECTURES=120`, `--backend-sampling`, **no speculative decoding**; one batch of 32 after a 32-request
    warmup gives **`cudaMallocHost` 33 calls / 1.043083 s and `cudaFreeHost` 33 / 0.365828 s** on an **~80.02 MiB
    `CUDA_Host` buffer**, plus **32 `sched_reserve` calls above 1 ms totalling 1.433764 s**, *"all overlapping periods with
    no recorded GPU kernel/memcpy/memset activity"*. `#31841` (07:01:34Z) keeps the scheduler when node capacity suffices:
    **70.554291 s -> 59.156930 s, -16.15 %**, `cudaMallocHost 33 -> 0`, `sched_reserve 1.435 -> 0.042 s`, 256/256 length
    checks, 133,966 output tokens. **This is the third mechanism behind two of our own rules** - *a rate inherits the
    machine's prior workload* and *commit headroom decays inside a run* - and it is a **sixth WDDM-note item**: the pinned
    pool is not only a ceiling, it is **churned**, and commit sees it while tok/s does not. Our `--parallel 1` arms may not
    trigger the path at all; the check is one scheduler/commit sample during a multi-request run.
  - **STRATA'S OWN NEW BUG IS THE ACCOUNTING FAILURE OUR GATE EXISTS FOR.** `#5496` (2026-11-07T14:07:06Z, 0 comments):
    0.2.11's prompt-path auto pick reads `cudaMemGetInfo` **before** `arena_fill` allocates the expert pool's slots, so it
    sees **5.4-6.3 GiB more free VRAM than will exist**, takes the largest pass, and then stops -
    `pool 3 has 271 slots, a window needs 320`. Source lines named: `src/split/src/engine.cu` ~84, `model.cpp` ~319. Three
    cards, but the lesson is 12 GB-sized: **1.8 GiB is 15 % of the budget**. Same class as `--resident-budget-gib 16`
    granted 5.29-10.18 GiB (`NEWS-2026-10-31`) and `#4474`'s auto-vs-granted pair (`NEWS-2026-10-28`).
  - **THREE MORE STRATA REPORTS LAND ON OUR OS OR OUR ENGINE LINE.** **`#5478`** (2026-11-07T11:45:05Z): Windows RTX 3090,
    OS **`10.0.26300.0` = ours**, our tracked pack revision `ed59f92082`, engine 0.1.56 build `06698c674673+cuda13.0` -
    **GPU lost during 620-1362-token batched prefill, correlated WHEA-17, reproduced in three runs including one with no
    suffix, no prompt lookup and no lookup chain**; root cause not established and the reporter has stopped. **Fifth
    Windows GPU-loss witness in a month.** **`#5328`** (4 comments, updated 13:21:38Z): 0.1.57 slower than 0.1.56 on
    sm_89 Windows - **agent -7.1 %, 16K prompt -13.0 %**, median of 3 - and it names the mechanism: **0.2.11's prompt
    chunk of up to 32768 tokens on CC 8.0+**, which **includes our CC 12.0**. Second independent 0.1.57 regression after
    `#5115`. **`#5490`** (13:31:25Z): decode halves after several requests and **GPU power falls 400+ W -> 300-330 W**
    while the **cache hit stays ~99 %**, and a reload restores >100 tok/s even at 300K context - a decay our token and VRAM
    instruments cannot see; the field it earns is **a power sample per arm**. Also **`#5354`**: Coder IQ1_M crashes
    0.1.56/0.1.57 with **`0xC0000409`** on an RTX 4070 12 GB in the tool-call path (**0.1.55 completes the same request**),
    and **`#5449`**: a **12-token verify window (110.2 MiB of device buffers)** faults deterministically on sm_86 where
    **0.1.54's 5-token window (69.7 MiB)** works - so **verify-window MiB is a declaration field**.
  - **A THIRD ENGINE RUNS THE 510 GB MODEL ON 64 GB + ONE 12 GB CARD, AND REFUSES OUR COMPUTE CAPABILITY.** [HN]
    **PROMETHEVS** (2026-11-06T16:14:47Z, 13 points; `github.com/Magnvs7/Promethevs`, 140 stars, engine Apache-2.0,
    report CC BY 4.0): *compress-then-correct* - every word on a **2-bit expert copy**, and any word whose **top-2 gap
    falls under 0.45** is recomputed at exact FP4 from a stored correction plane. **98.3 % agreement with the full model
    over 960 words (2-bit alone 97.4 %), 99.17 % by the unchecked count, 100 % at 4,288 tokens, GSM8K 9/10 both arms**;
    **5.8-7.4 tok/s against 2.14 for exact decoding on the same PC**. It requires **compute capability 8.6-8.9** - an
    RTX 5070 is **CC 12.0 and is refused by the bundle's own check** - and needs ~1,009 GiB of disk. What transfers is the
    **instrument**: a decode-time confidence gate is a **task-level** quality lever on 2-bit experts (**97.4 -> 98.3 %**
    agreement for the correction pass), and neither of our engines has one.
  - **THE PACK STRATA SHIPS MOVED REVISION IN-WINDOW WITH EVERY FILE SIZE IDENTICAL.** `unsloth/Qwen3.8-Flash-Next-GGUF`
    **`d9620119` -> `084c631ac2`** (2026-11-07T06:28:34Z), three **README-only** commits (02:01:40Z, 02:01:54Z,
    06:28:34Z), 77 files, **1,863.3 GB**, and all fourteen quant sets at exactly the totals `NEWS-2026-11-05` recorded
    (UD-IQ1_M 68.01 / UD-IQ2_XS 75.83 / UD-Q2_0 70.55 / UD-Q2_K_XL 79.58 / UD-IQ3_XXS 83.63 / UD-Q3_K_XL 89.46 /
    UD-IQ4_XS 93.67 / UD-IQ1_S 66.38 GB). **The 13-line diff is the finding**: a **"50 % less token use and 5 % faster"**
    claim against a caption saying **0.5-8 %** (the two disagree), and one line that now reads *"please use llama.cpp,
    **Strata** or Unsloth Desktop"* - a **vendor naming our engine as a supported runner**. No size check can see this.
  - **ARXIV DID NOT ADVANCE** - both listing pages still head **"Fri, 6 Nov 2026"** (`/new` carries 160 cs.CL and 417
    cs.LG titles), **0 new dated 2026-11-07** (a Saturday), and the **export API lags the listing by one batch day**
    (newest entry 2026-11-05T18:58:17Z) - a count taken from the API alone would have declared yesterday's advance
    un-happened. Four Friday papers read, best **`2611.08363` StrataFlux**: recover accuracy lost to 2-4-bit weights and
    2-3-bit KV by making **host RAM and SSD sources of additional precision**, with reuse across decode steps -
    **2-bit Llama-3.1-8B WikiText-2 ppl 9.46 -> 8.40 at 95.4 % of the quantized throughput on an RTX 5090**, and
    **2-bit weights + KV: Qwen3-8B AIME 2024/2025 11.0 % -> 47.1 % at unchanged GPU memory**. That is our `q2_0` regime
    priced: **a 2-bit floor is partly a property of the delivery design, not of 2 bits.**
  - **METHOD FAULTS FOUND AND RECORDED.** (1) **A release asset can be the previous release's file**:
    `strata-feed.json` inside v0.2.12 parses to `sequence 121`, `app 0.2.11`, `generated_at 2026-11-05T12:11:23Z`, with
    **zero** occurrences of `0.1.58` - while the body says sequence 122, so a feed claim must name its URL and be checked
    against `sequence`/`generated_at`. (2) **[YT] `en` captions return 429 and `en-orig` works** (108,090 B after 429).
    (3) **HF's API dropped two connections** (`WinError 10054`) and both succeeded on retry, so **a failed HF read is not
    evidence a repo is gone**. **[RD] 403 on both endpoints - twelfth failure in thirteen days, ninth consecutive.**
  - **Shortlist, cheapest first**: (1) add **three declaration fields** an arm now needs - the **file-tier line**, the
    **verify-window MiB**, and the **`--mtp` runtime dir's quant and bytes** (an edit; all three change the reading of rows
    we already hold); (2) **correct the WDDM note with `#31840`/`#31841`** - the pinned pool is churned *and* capped, on
    our card (an edit; sixth consecutive scan, first with our card's number); (3) **grep our retained logs for the
    file-cache line** to learn whether any ladder arm was a file-tier number (one grep, no engine; gates 4 and 5);
    (4) **write the 0.2.12 / 0.1.58 bump declaration** - target moved for the third time in four scans, and it carries the
    two declarations in item (a) above plus `STRATA_FILE_TIER_HONEST` (an edit; download gated); (5) **the 0.1.56 / 0.1.57
    / 0.1.58 control with a chunk arm and a power sample** - now **three** reports justify it (an edit's worth of protocol,
    three downloads, ~1.5 h, gated); (6) **`scripts/moe-cache-tune.py` on our own pack** with `GGML_MOE_TRACE`
    (gated download **>= b12189**, ~40 min); (7) **the ComfyUI two-log-line check, then one `--disable-pinned-memory`
    pair** (one log read, then ~15 min - `v0.44.2` shipped with an **empty body**, so the log is the only record).
    Nothing scheduled.
  - **Gated on Kevin**: the **0.2.12 / engine 0.1.58 / Control 0.1.58** bump (target moved, declaration larger); a
    **llama.cpp download at any tag past b11480** - now best named **>= b12189** (17 tags in window, `b12172` ->
    `b12189`), which is past ClassLRU, the meta-view-limit fix and where `#31802`'s fused **q8_0/q4_0 KV dequant** would
    land if it merges (**+17.6/+33.9/+63/+79 % decode at 32/64/131/171k, -496 MiB/GPU of f16 FA scratch**); a **native
    IQ3_XXS/IQ4_XS pack** for the 5070 prefill gap that Strata `#5166` measures (same card, Linux: **prefill 2,729 tok/s at
    16K, decode 118.7**, against our best **815.6 tok/s** - `NEWS-2026-11-01`); the **DeepSeek IQ2_XXS download** and the
    ISTA-DAS Coder route; the candidate tests; the display-to-iGPU cable change; the TTQ 35B-A3B pack; the **Colibri
    v2.1.0** probe (no release for 7 days, `dev` merged `#2646` at 2026-11-06T15:12:50Z, unreleased); and the
    Clover / Groot task checks - llama.cpp `#31848` now shows a **Clover quantisation refusal**
    (`missing the metadata key 'clover_moe.expert_shared_count'`) whose workaround is the project's own
    `llama-clover-b4838ffb`. Nothing scheduled, no engine started, no gate touched, `ai_bench` not read.

- **2026-11-06, daily scan: llama.cpp merged the third expert-cache policy in three weeks, the CPU-share lever got a
  machine-calibration script that prices it on a card one step below ours, and ComfyUI's Windows pinned pool turned out
  to be 40 % of RAM.** `NEWS-2026-11-06.md`, written against **`NEWS-2026-11-05.md`**, which closed at **2026-11-05T14:30Z**;
  window **2026-11-05T14:30Z -> 2026-11-06T14:30Z, 24.0 h**, the scheduled 06:30 run (`[Fri 11/06/2026  6:30:01.76] daily
  news scan start` after `[Thu 11/05/2026  6:38:58.40] ... exit 0` and `verify OK`). Reading only - nothing downloaded as
  a model, installed, built or run, **no engine started**, no inference, no benchmark, **`ai_bench` untouched**. WSL
  started **once** for `yt-dlp` (3 searches, 6 metadata calls, 1 caption fetch of 62,077 B) and shut down, verified
  (`wsl -l -v` -> `Ubuntu  Stopped`).
  - **llama.cpp MERGED ClassLRU (`#31233`, commit `c4fb579`, 2026-11-06, 28 comments) - THE THIRD EXPERT-CACHE POLICY IN
    THREE WEEKS, AND ITS AUTHOR NAMES THE BAND WHERE IT IS WORSE THAN THE SECOND.** Eight LRFU/MQ-style classes on a
    decaying score `new = old x 2^(-elapsed/128) + 1` (half-life 128 tokens; `CRF_max = 1/(1-2^(-1/128)) = 185.165`, so
    `floor(log2()) = 7`, hence 8 classes), evicting the largest class-normalised age. Its numbers: **+6 % decode on QFN,
    +7 % on GLM versus SLRU, 8 % fewer uploads**; hit rates SLRU **86.5 %**, ClassLRU **87.6 %**, Belady **93.8 %** (so
    "+25 % decode at the same cache size" is an upper bound for a hypothetical policy, not for this one). **It trails the
    ramp-down SLRU at 1.0-1.1x of single-token capacity** ("1720 MB for QFN") and wins "anywhere above 1.2x (and below
    1x)". **Consequence: our 512 MiB rung = 0.95 tokens' worth sits inside the known-bad band and our 1024 MiB rung =
    1.90 does not** (`tokens-worth` conversion from `NEWS-2026-10-31`), so our own ladder already contains a prediction
    about this policy with no new arm needed. Also in it: "**Prefill skips this entirely**", and use counts are per
    ubatch, so ten tokens routed to one expert add one.
  - **THE CACHE NOW PRINTS THE UNIT OUR LADDER HAD TO DERIVE, AND IT SPLITS THE HIT RATE BY UBATCH.** A tester's paste
    shows `CUDA0 MoE cache size = 1391.58 MiB for 23981.25 MiB of host experts` and per layer
    `208 slots (5.8%, 1.5 tokens worth)`, plus **`ubatch <= 8: hit rate = 42.49 %` against `ubatch > 8: 0.86 %` in the
    same process** - i.e. the cache serves decode and not prefill by construction. So a rung can be declared as "1.9
    tokens' worth" instead of "1024 MiB", which is the unit that transfers between models, and a future ladder reads two
    lines instead of inferring from VRAM.
  - **`#30966` IS STILL OPEN (55 comments, updated 2026-11-06T10:51:58Z) AND IT NOW PRICES THE CPU SHARE ON THREE
    MACHINES, ONE OF THEM OUR CARD CLASS ON OUR MODEL.** It ships `scripts/moe-cache-tune.py`, which runs six
    (cache x share) cells and prints the machine's own constants - `uploads 9.6 GiB/s, CPU experts 48.7 GiB/s, CPU part
    2.99 ms/token, overlap -19.9 ms/GiB, rest 6.82 ms/token`. **The 2080 Ti 11 GiB row: Qwen3.6-35B-A3B UD-Q6_K_XL,
    `-cmoe -c 32768 -t 22 --load-mode none` - 42.11 tok/s with no cache, 23.5 at 2752 MiB share 0 (-44 %), 64.5 at
    6784 MiB share 0.95 (+53 %).** Two rules fall out: **a cache smaller than ~1 token's worth is a large loss, not a
    small gain**, so our rung-0 arm is not a fair control for a small-cache arm; and **the share's sign depends on the
    cache size** (the author's own arms: 6464 MiB 24.2 -> 47.6 with share; 19392 MiB 65.5 -> 54.1), so an A/B must hold
    `--moe-cache-mib` **and** `--load-mode` fixed. `--load-mode dio` also OOMs one cell above the non-dio one
    (@satoyon: 5632 works, 8192 dies in `cublasGemmEx`), and the script's `device_room()` ignores the `--mmproj`
    footprint, so multimodal tuning picks caches that do not fit.
  - **STRATA `#5391` MEASURES THE RESIDENT-VERSUS-MMAP REVERSAL, AND ADDS THE THIRD 0.1.56/0.1.57 SLOWNESS REPORT - ON
    THE DISK PATH, WHICH IS OURS.** Proposal, 0 comments, but the best measurement in the window: mmap **11.5** vs a
    ranked RAM tier **20.2** at a 46 GiB budget (**797 GB read from the SSD against 64 GB**, a **12x** re-read factor),
    and **27.7** fully warm. **The reversal is the keeper**: at 512K the tier **loses 6 %** (mmap 24.5 vs 23.1) because
    the page cache covers the hot subset, at 1M it wins +26 %, and a too-small 13 GiB budget is **-9 %** versus mmap. Then
    the datum that binds our bump: "both cold-tier arms' recall decode dropped ~20% on 0.1.57 (mmap 11.0 -> 8.7, tier
    13.9 -> 10.1)" while the tier's advantage held - so **0.2.11's +102 % share row is a GPU-side mechanism that does not
    reach a disk-read expert path**, and the bump needs **two** A/Bs (share on a cache that holds the working set; and
    the 0.1.54/0.1.56/0.1.57 control with a low-RAM arm).
  - **COMFYUI `#17578`: THE WINDOWS PINNED POOL IS `ram * 0.40`, AND LOCKING IT STUTTERS THE DESKTOP AT 52 % VRAM.**
    Windows 11, RTX 5080 16 GB, 64 GB RAM: 0.44.1 (comfy-aimdo **0.6.0**) makes the whole desktop stutter during
    generation where 0.42.3 (**0.5.6**) is smooth at *identical* VRAM, and the ANIMA-2B arm stutters at **8.5 GB of
    16.3**. `--disable-pinned-memory` removes it entirely: **+41 % wall** when weights stream (295 -> 418 s, CPU 24 -> 60 %)
    and **free when they fit** (int8 checkpoint 123 s, no stutter). Startup line: `Enabled pinned memory **26180.0**`;
    the rule is `ram * 0.40` in `comfy/model_management.py`. **`[INFERENCE]` that is ~25.4 GiB of the pool on this
    63.46 GiB box - more than the 17.8 GiB of `Shared Usage` we measured under a llama.cpp load** - so **every
    image-track row we hold carries an undeclared pinned pool**, and the check is one log line plus the aimdo version,
    not the upstream release number.
  - **A DR AFTER IS NOW CHOSEN BY A FILESYSTEM PROBE, AND TWO REPORTS SHOW IT DROPPING SILENTLY.** Strata **`#5395`**
    (Arc SYCL): every start since 0.2.10 logs `Drafting: off (no drafter is downloaded yet)`, **strips `--mtp` and
    `--spec-min-p` from the engine's arguments**, and reads **43.4 against 64.1 tok/s**; cause is **`mtp_ready()` in
    `strata_control/drafting.py`, added in `13edeb7f` ("One drafter per run", v0.2.10)**, which probes
    `Path(<--mtp>) / "experts.bin"` on the host while a SYCL config holds the container's `/work/...` path - and
    `data_dir_of()` has the same defect, so `pack_ready()`/`vocab_path()` look in the wrong place too. **`#5388`** is the
    other half on our architecture (2x 3090, `UD-IQ4_XS-v31`, `FAMILY=unsloth`): the generated config still passes
    `--mtp` with no `--draft dflash2` **and no `--parallel`/`--batch` at all although `PARALLEL=8` was set** - consistent
    with the recorded "Auto picks MTP on the all-cards split", and new in that **an environment declaration did not
    reach the generated args**. Third 0.2.10+ case of a silently dropped flag costing 30-45 % of decode.
  - **THREE WINDOWS/STATE WITNESSES.** Strata **`#5397`** (Windows 11 **26H2 build 26300 - ours**, RTX **3060 12 GB**,
  D: as the model drive): since 2026-11-02 inference triggers **stornvme 129/11**, NTFS 140/50, Disk 51/157 and the NVMe
    drops off the bus (0.1.50 previously fine, failures up to 0.1.57), while **DiskSpd over the same GGUFs reads
    975.6 GB at 1,550.65 MiB/s with no error** and CHKDSK/SMART pass; the WPR capture shows "87 %" of commands at
    256 KiB; recovery without reboot is `pnputil /restart-device` on the **AMD PCIe root port** `VEN_1022 DEV_1634`.
    llama.cpp **`#31777`**: Windows Vulkan **VIDEO_TDR_FAILURE 0x116** (`igdkmdnd64.sys`), avoided at `-ub <= 64` -
    fourth Windows GPU-timeout witness in a month. ik_llama **`#2854`**: a tensor hot-swap clears KV and slot tokens but
    **not the RAM prompt cache or the slot checkpoints**, and the log still says "cleared"; `timings.prompt_n` reads
    **1** where a fresh server computes **1,481**. **Declaration field it earns: `prompt_n` on the first request after any
    reload, reload-mode switch or session restore.**
  - **RELEASES: TWO SHIPPED, THREE DID NOT MOVE, AND ONE 404 MYTH DIED.** Strata **no new release** (`v0.2.11`
    unchanged, 2026-11-05T12:49:59Z) so the bump target is unchanged for the first time in three scans; Colibri no
    release for 6 days; llama.cpp `v0.9.0` versioned unchanged with tags **b12128 -> b12171** (target `80088fa` =
    the ReBAR merge) and **CUDA 13.5 in the release assets from `#31788`**; **Ollama `v0.40.15`** published
    2026-11-06T01:47:18Z - tag committed 11-03, page says "released this 03 Nov 22:52", feed says 11-06, an 8th dating
    trap - adding **AutoTrust decision models (9b/35b/27b-vl) that are Apple-silicon-only in this release**, so the
    decision track's next candidate is platform-blocked, not unmeasured; **ComfyUI `v0.44.1`** published with an
    **empty body**, and **`v0.43.1`/`v0.43.2` now resolve with 2026-10-28/2026-10-30 dates after nine days of 404** -
    so a 404 on a release tag is not evidence a release does not exist.
  - **ARXIV ADVANCED TO 2026-11-06: 94 new cs.CL (606 total) and 224 new cs.LG (1,458 total).** Two read in full:
    **`2611.08133`** - for hybrid linear-attention models the "KV cache" is three states (FA KV, recurrent REC, conv
    history), Conv perturbations reach REC, and "**more accurate REC reconstruction need not improve continuation**",
    with 89.88 %/94.11 % task retention on Qwen3.5 4B->27B and 21.66x/21.91x handoff speedups - the validity statement
    for this month's six separate state-copy fixes; and **`2611.08439`** - a 307M typed-decision encoder gains "up to
    **0.24**" from label-wording augmentation on ordinary words but **nothing on abbreviations and opaque codes** (at or
    below chance), which is larger than the 1-3 point gaps between the decision models we staged: a decision row must
    name its presentation.
  - **PLATFORM HEALTH.** [GH] all five answered plus ik_llama.cpp; **the issue/PR reader ignores its query string**, so
    closed items cannot be enumerated (the 2026-11-05 bulk-close finding cannot be extended) and `compare/A...B` refuses
    large ranges, so commit timing is not available. **[HFR]** six tracked packs **unchanged by revision** for a third
    scan plus `unsloth/Qwen3.8-Flash-Next-GGUF` still `d9620119`; broad sweep **head-sampled only** (12 repos in 29
    minutes), one lead logged unread: `bottlecapai/ThinkingCap-Qwen3.8-Flash-Next-GGUF-RCO-3.8bpw` (2026-11-06T14:07:51Z,
    licence `other`). **[YT]** 3 searches, 18 candidates, 6 dated, **0 in-window**; one out-of-window video mined
    (NoCodeAbode `BSEDJFnvdqE`, 2026-10-16, 454 s, 4,948 views, captions on the `en-orig` track after `en` returned 429)
    - a fourth small-cache dead-zone instance (**2 GB below no cache**, 11 vs 13), **auto placement beating both
    hand-set arms** (15 tok/s and 85 s long-prompt TTFT against cache-on and cache-off), and Strata looping 2 of 3 runs
    with thinking off. **[RD]** 403 on `new.json` and now a **login redirect** on the RSS - eleventh failure in twelve
    days, eighth consecutive. **[HN]** 1,144 stories, `llama.cpp` **0 hits** (tokenisation, not silence), `VRAM` 23 hits,
    one tool lead unread.
  - **Shortlist, cheapest first**: (1) give every cache rung a **`tokens-worth`** value and stop quoting MiB (an edit;
    it re-reads rows we hold and puts our 512 MiB rung in ClassLRU's bad band); (2) **correct the WDDM note with the
    pinned-pool default** - `ram * 0.40`, `--disable-pinned-memory` at +41 %/+0 %, stutter at 52 % VRAM (an edit;
    fifth consecutive scan); (3) **read `ComfyUI version:`, `comfy-aimdo version:` and `Enabled pinned memory N`** from
    our own log to decide whether item 2's pair applies (one log read, gates the deferred image re-baseline);
    (4) **write the 0.2.11 / 0.1.57 bump declaration** with the share's two-sided price - GPU-side only, and sign
    depends on cache size - plus the drafter/flag read-back (an edit; download gated); (5) **run
    `scripts/moe-cache-tune.py` on our own pack** (6 starts, ~40 min, one gated download >= b12171; give the `dio` arm
    its own rung); (6) **the 0.1.54/0.1.56/0.1.57 control** now with a low-RAM arm (~1.5 h, three downloads, gated);
    (7) **one `--disable-pinned-memory` image pair** (~15 min) if item 3 says aimdo >= 0.6.0. Nothing scheduled.
  - **Gated on Kevin**: the **0.2.11 / engine 0.1.57 / Control 0.1.57** bump (target unchanged, declarations larger); a
    llama.cpp download at any tag past **b11480**, now best named **>= b12171** (ClassLRU + the `tokens worth` lines);
    the **DeepSeek IQ2_XXS download** and the ISTA-DAS Coder route; the candidate tests; the display-to-iGPU cable
    change; the TTQ 35B-A3B pack; the **Colibri v2.1.0** probe; and the Clover / Groot task checks. Nothing scheduled,
    no engine started, no gate touched, `ai_bench` not read.

- **2026-11-05, daily scan: Strata shipped 0.2.11 and 0.1.57 two hours before the scan, and the lever that reaches this
  box is a +102 % decode row on exactly our shape; the same release states that agent prompts are non-deterministic under
  any chunk change; and a third engine reproduced the half-size expert cache on our model.** `NEWS-2026-11-05.md`,
  written against **`NEWS-2026-11-04.md`**, which closed at **2026-11-04T14:30Z**; window
  **2026-11-04T14:30Z -> 2026-11-05T14:30Z, 24.0 h**, the scheduled 06:30 run (`[Thu 11/05/2026  6:30:01.74] daily news
  scan start` after `[Wed 11/04/2026  6:38:18.81] ... exit 0` and `verify OK`). Reading only - nothing downloaded as a
  model, installed, built or run, **no engine started**, no inference, no benchmark, **`ai_bench` untouched**; the only
  file fetched was the release's own `strata-feed.json` (15,552 B). WSL started **once** for `yt-dlp` and shut down,
  verified (`wsl -l -v` -> `Ubuntu  Stopped`, no `vmmem*`).
  - **THE BUMP TARGET MOVED AGAIN AND THE ONE SENTENCE WE NEED IS IN THE FEED, NOT THE PROSE.** `v0.2.11` published
    **2026-11-05T12:49:59Z** (created 12:24:20Z the same day), `prerelease: false`, **40 assets, 9.5 GB**, feed
    **sequence 121**; app and Terminal 0.2.11, Control and every engine **0.1.57**. Target is now **app 0.2.11 / engine
    0.1.57 / Control 0.1.57**; rollback `strata components rollback` -> 0.1.56 with Control staying 0.1.57. **The Windows
    CUDA 13 engine names `sm_75, sm_86, sm_89, sm_120, compute_120`**, `min_driver` **580.65**, **build id
    `0bdcef4682c5+cuda13.0`** - while the body's own "every package ... build id `975eaab2bb40`" is the *manifest* id and
    the Qwen engine's `--version` prints no commit, so **the feed's build id is the only quotable identifier for a Qwen
    engine row.** CUDA 12 still stops at `compute_89`. Sizes: windows cuda13 engine **627,812,560 B** against
    627,806,827 at 0.1.56 (**+5,733 B** in a 628 MB package - recorded, not read as evidence), control zip 73,411,113,
    app 113,010,362, dsv41 cuda13 422,613,464.
  - **THE LARGE NUMBER THAT REACHES US IS NOT THE HEADLINE FEATURE: THE CPU/UPLOAD SHARE FOR MISSED EXPERTS NOW FOLLOWS
    THE CPU'S MEASURED SPEED (ceiling 0.95, was 0.60), AND THE VENDOR'S OWN 12 GB ROWS ARE OUR SHAPE.** "one card,
    **12 GB, 2 CPU workers: 31.1 -> 62.7 tok/s (+102 %)**"; 4 workers `58.3/57.0/53.8 -> 79.1 (+40 %)`; 8 workers
    `82.1 -> 91.4` (inside the 7 % launch spread); 32 workers flat ("same share decisions"); two cards held to 12 GB per
    card `133.6 -> 151.0 (+13 %)`. Quality: first-token KL **0.0316** against share 0.55 (92.3 % top-1) on the two-card
    split, single-card shipped rule 0.0310 (92.2 %); 61-task suite `54/53 -> 53/54`, agent `7/6 -> 4/5`, with the release
    itself noting one arm moved by a task between launches. Off: `STRATA_PCIE_AUTO_SPLIT=0`, `STRATA_PCIE_K_RULE=0`,
    `STRATA_PCIE_SHARE_MAX=0.60`; **not applied to integrated GPUs, HIP layer splits, or `STRATA_DEFAULTS=026`**. The
    shape - large at 2-4 workers, nothing at 32 - is our own 8/16/24 thread ladder read from the other end, which makes
    **the worker count a declared variable of any share A/B**.
  - **THE `--prefill auto` CEILING MOVES 8192 -> 32768 ON sm_80+, AND THE VENDOR STATES BOTH CARVE-OUTS THAT DECIDE
    WHETHER IT CAN HURT US - IT CANNOT, THROUGH THE DEFAULT.** "On a 12 GB card or a layer split the engine picked a
    smaller chunk by itself and speed did not change (one 12 GB card **4,608** tokens, two 12 GB cards **7,168**)"; and
    under Known problems, "**on the RTX 5070 (12 GB) the engine's chunk was 7,936 whatever the ceiling (RAM guard and fit
    scan), so no chunk above 8K ran on Windows**". So last scan's #5199 warning (0.1.56's 16384 default lends ~3.5 GB of
    slots away on a 16 GB card) cannot fire here via the default, and **our declared `--prefill` stays the only chunk
    lever we hold**. The sizes elsewhere are real: A6000 20K **+43.4 %**, 32K +22.5 %, 64K +21.3 %; a cgroup-limited
    PRO 5000 with every model file evicted 20K +32.6 %, 32K **+70.6 %**; the loan is explicit ("4,663 slots / 13.64 GiB
    against 1,576 / 4.62 GiB"), then returned.
  - **THE VENDOR NOW STATES THAT AGENT-SHAPED PROMPTS ARE NON-DETERMINISTIC UNDER ANY CHUNK CHANGE, BY CONSTRUCTION, AND
    SAYS ITS OWN EARLIER AGENT KL FIGURES MAY BE INFLATED BY IT.** The sparse block selection "sits on near-ties (the gap
    ... under **1e-3 on 75 to 93 %** of queries), so any change in rounding flips which blocks are picked on **70 to
    90 %** of queries", giving agent prompts an **O(1) KL** where plain text moves about **1e-5**; the enumerated chunk
    values 4096/6144/12288/16384/32768 against 8192 all move it, and "it is not specific to 32768". The retraction that
    matters: "**Earlier agent-prompt KL figures (the route-tail skip 0.203, the K-quant kernels 0.065 and 0.052) may be
    inflated by this effect and were not re-measured.**" Consequences: **a KL row without `chunk=` is unreadable** for
    agent prompts; "same flags, same answer" is a claim about **plain text only**; and this is the same class as the
    near-tie *words* we recorded from the 0.2.5 note (`NEWS-2026-10-25`), extended from sampling to attention blocks at a
    far higher flip rate.
  - **#5059 CLOSED (2026-11-05T13:20:25Z, 8 comments) AND THE FIX IS THE SYMPTOM, NOT THE CAUSE.** The body's line is
    "**#5177, #5059: the app declared a start failed while the engine finished loading fine**" - planning now runs in a
    thread with phases and **the first-token check has its own 180 s budget**. **Nowhere does 0.2.11 say it restores a
    resident budget of its own**; the only `resident-budget-gib` in the whole release is a *test* config under Known
    problems. So the bump rule is unchanged: **declare `resident_budget_gib` explicitly**. A second declaration fact from
    #3750's entry applies to every Strata row we have ever taken: "**the engine still skips every memory adaptation when
    `--vram-reserve-mib` is given and the app always passes it**; that part needs an engine change and is not in this
    release" - our arms all pass a reserve, so adaptation was off by construction (constant across arms, so not a
    confound, but a reserve is not a hint the engine may override).
  - **THE TWO 0.1.56 SLOWNESS REPORTS ARE STILL OPEN AND 0.1.57 DOES NOT CLAIM THEM.** **#5115** (-25.1 % decode on an RTX
    5080 16 GB, mirrored arms, 1 comment - the reporter's own "two different mechanisms, same release") and **#5199**
    (chunk default, 0 comments) were both still open at read time (updated 2026-11-04T09:31Z), neither is mentioned in
    the body, and the body's speed rows are explicitly from "branches before the last merge". The control from
    `NEWS-2026-11-04` therefore stands, now with a **third arm**: 0.1.54 / 0.1.56 / 0.1.57, mirrored, fresh engine per
    arm, untimed warm-up first, `--draft-conf` and `--prefill-chunk` declared rather than inherited.
  - **#5213 NOW HAS TWO VENDORS' CARDS AND IS A ONE-START CHECK ON OURS.** Original: 32 GB R9700, Auto picks
    `--draft-conf 0.35` where its **8,312** slots prescribe 0.5 - **66.7 -> 71.1 tok/s, 58.4 -> 67.0 %** acceptance. New
    (2026-11-05T11:39:45Z): **RX 7900 XTX 24 GB, HIP**, Auto picks **0.7** where its **10,712** slots prescribe 0.5 -
    **85.3 -> 94.5 (+11 %)**, 0.35 worse at 78.9. Cause unpatched: `drafting.py:505` `expected_slots()` does not read
    `--kv-resident`, pricing the KV session 1,590 MiB high and landing ~815 slots off. **0.2.11 fixed the 0.35-vs-0.8
    launch-file bug (#5178/#5132/#4985) but not this one**, and Known problems still carries "`--set draft-conf=off`
    with DFlash2 is replaced by the automatic value (0.35) with no notice". The only durable remedy reported is a
    `user_args` entry, because `strata launch` regenerates the config. Our declarations match the trigger by
    construction (`--kv-resident` below `--max-context`, no explicit conf) and our granted counts sit in a third band,
    so the check is "read both lines and compare to `CONF_STEPS`", never "expect 0.5".
  - **THE MEMORY-SHAPED DEFECT 0.2.11 SHIPS WITH, ON A 64 GB PC, IS A REQUEST-TIME GROWTH THE LOAD-TIME BUDGET DOES NOT
    BOUND.** Known problems: Windows app with `--max-context 65536 --draft dflash2 --resident-budget-gib 7
    --conversation-cache-mib 768 --spec 6 --batch 4` - four requests at once took the PC from **25,074 MB to 7,416 MB
    available**, engine private **28.2 GB**, everything else constant; at 32K the same run stayed at 10.5 GiB and
    answered all four; agent turns at 64K with a 7 GiB resident budget went under **8 GiB available 4 times**
    (7,955-8,159 MiB, private 23.6-24.3 GB). Our box is 63.46 GiB and our gate *is* commit headroom, and the app's own
    floor is the same 8 GiB. Also shipped broken and named: **#5153** (conversation snapshots fail with "invalid K/V
    extent" on DFlash2-only runs; "the fix is in the engine and is not in this release"), and engine-side reports
    "**triaged on paper only this round** ... **None is fixed here**" (#5103, #5147/#5149, #5104, #5021); #5188
    (`--prefill-head-alias`) is likewise absent.
  - **A TASK-LEVEL DATUM CONTRADICTS THE PERPLEXITY-ONLY READING OF THE ROUTING PRIOR, AT 0.5 AND ON 24 GB CARDS.**
    `#4978`'s new comment (coryjett, 2026-11-05T14:22:43Z): 2x RTX 3090, IQ3_S, layer split, **99.6 % cache hits without
    the prior**, GPQA-Diamond via lm-eval (198 questions, thinking budget 16384): **prior 0.5 = 0.899 +/- 0.022 (178/198)
    against off = 0.859 +/- 0.025 (170/198)**; paired 167 both, 11 prior-only, 3 off-only; McNemar p = 0.057. Speed
    **+11 % decode with thinking off** (137.8 -> 152.6), **+10 % after a 32K prompt**, unchanged with thinking on; cache
    hit 99.62 -> 99.96 %. The reporter's own limit: "That does not answer the 12 GB case: there the prior swaps far more
    experts." So the prior's cost is prior-value- and regime-dependent (1.5 = +22.9 % perplexity from `NEWS-2026-10-28`;
    0.5 = +1.1 %; AIME -10.0 pts at 1.5 from `NEWS-2026-11-01`), and **0.5 is the step worth pricing**, not 1.5.
  - **THE 540-ITEM BULK CLOSE AT 14:16-14:30Z CLOSED MEMORY-SHAPED ITEMS WE QUOTE, AND THE BODY DOES NOT NAME THEM AS
    FIXED.** Closed in the sweep: **#4516** (the `--vram-reserve-mib` contract, `NEWS-2026-10-29`), **#3693** (explicit
    `--expert-cache N` is not a cap), **#3692** (Windows HIP auto-cache shrinks with VRAM free), **#3303** (q36 KV is
    always fp32), **#3719**, **#4033**, **#4168**, **#3834**, **#4514**, **#5001**. The body names a fix for exactly one
    (#3750: reserve capped at 1536 MiB for <=16 GB cards in 0.2.10, "now pinned by tests") and its related sentence says
    the adaptation skip **remains**. **So a closed memory-shaped item on that repo is not a fixed one** - the standing
    2026-10-20 rule ("closed is unreadable as evidence") now has a second mechanism beside the tracker reset.
  - **llama.cpp: 35 COMMITS, AND TWO MERGES LAND ON OUR AXES.** v0.9.0 is **still the newest versioned release** (1
    asset) and rolling tags moved **b12110 -> b12128**. **#31005** (+3/-0, 1 file): post-bias **NaNs in the CUDA MoE
    top-k** reach the warp argmax, where "comparisons involving NaN are false, so **different lanes can select different
    winning experts and write conflicting values to `ids[k]`**" - the same class as Strata #4825, and invisible to every
    rate instrument. **#30541** (+6/-4): `LLAMA_STATE_SEQ_FLAGS_ON_DEVICE` used `size / ggml_element_size`, which for a
    quantized cache is **blocks, not elements**, so **q8_0/q4_0 restored 1/32 of each range** ("the restored state was
    wrong, or the copy crashed"); f16/f32 unaffected - **our Kolibri rows ran `-ctk/-ctv q8_0` through a server that
    saves state, so the row's provenance now includes that fix**. Also: **#31569** (+30/-8) fixes "#31531 `--fit on`
    leaves one layer on the CPU, and performance halves" - a named mechanism for our dense-27B probe, which ran
    `--fit on --fit-target 1536` on b11461 and read 4.28 tok/s (the conclusion stands - the model is RAM-bound - but the
    row was measured on a build carrying that bug); **#30137** (reference-counted checkpoints, cache update 529.2 ->
    250.8 ms, "effects become larger as context grows"); **#31047** (linearized MoE tile layout for MMQ/MMF);
    **#31660** (MTP conv snapshots in one `set_rows`, GLM-5.3 MTP bit-identical **+7 to +11 %**); **#31679** (+1/-0:
    host used the real compute capability while the kernel's bounds came from the PTX that runs - a mismatched build
    **aborted at `-ub` 5-8**, so **declare the build's arch list beside `-ub`**); **#31717** (external
    `chat_template.jinja` now wins over `tokenizer_config.json`, which decides which template a converted GGUF uses).
  - **THREE ENGINES, ONE DAY, ON SESSION-STATE COPIES, AND A THIRD ENGINE REPRODUCES OUR CACHE SYMPTOM ON OUR MODEL.**
    **QEngine #8** (open, 3 comments): 8 slots, five 5-turn conversations, then a lone stream settles at **134.0 vs
    166.8 fresh (-20 %)** with live expert slots at **3,766 then 4,962 of 9,070** against 8,394-8,862 fresh - because
    `reclaim_idle()` is called only from `qe_step_batch()`, so "a lone stream never gets the expert cache's room back";
    at **1 slot** the drop is **-4 %** and slots stay at **8,902 of 8,954**. Our `--parallel 1` is documented as not
    triggering it, but the finding names **a covariate our ladders never recorded: how many conversations the process
    served earlier** (the mirror of #4826's warm-up artifact). **LiteRT-LM #4407** (every session switch deep-copies the
    outgoing KV cache - 1.46 s Adreno, 420-435 ms M4 Metal, 5-14 ms CPU, all to microseconds with a hand-over patch)
    and **llama.cpp #30137** are the same defect fixed twice in one day; **vLLM #65218** is its silent variant (NVFP4 KV
    corruption with a smaller prefill block).
  - **AN INDEPENDENT 100 GB MoE SAYS "MORE CACHE IS NOT BETTER" AND BOUNDS WHAT PINNING BUYS.** `ik_llama.cpp` **#2849**
    (2026-11-05T14:34:37Z): decode is bound by **host bytes per token** (483 MB/token at 32K, 27.2 ms, ~17.8 GB/s =
    70 % of line rate, ~29 % of the token in host-side GEMV; "each ~10 GB/token less is worth roughly +4-5 tok/s"); the
    cache sweep past the optimum is **monotone down** - 18 GB starves, **20 GB 38.7, 22 GB 38.1, 25 GB 37.6, 30 GB
    34.5** - "a fit that fills VRAM can be measurably slower than one that leaves 2-4 GB free" (our reserve sweep,
    reproduced with more points); and the specific negative for our WDDM thread: **mlock 106 GB plus direct DMA gave
    32.1 vs 32.6 tok/s**, because "the CPU copy and the DMA are already pipelined ... the bounce is part of the optimal
    pipeline". Second WDDM-adjacent witness in the same window: Strata **#5311** (a gpu-unlock'ed 3090 hard-locks when
    the default `--pcie-mode auto` reads missed experts "from mapped pinned host memory with GPU threads";
    `--pcie-frac 0` and `--pcie-mode dma` each 30/30 clean at the same rate).
  - **arXiv ADVANCED ONE BATCH DAY (cs.CL 67 new dated 11-04, cs.LG 100 all 11-04; newest 2026-11-04T18:58:23Z), AND THE
    BEST PAPER IS AN INSTRUMENT WE LACK.** **2611.06397**: non-prefix KV reuse "**loses 19-100 % of the
    context-dependent questions that full prefill answers**", worse when the other chunks are of the same kind, and the
    repair budget belongs on the **target** - the ceiling of reuse can be zero while the mechanism works, which is the
    paired test our harness can run and never has. **2611.05804**: expert deactivation is decided by the **weight rule**
    (removal/freezing/renormalization/unnormalized re-routing) across five checkpoints, not by which experts you remove -
    the third scan in a row saying a same-experts weight change is not quality-neutral, i.e. the mechanism behind the
    route-prior and route-tail-skip rows. **2611.06384**: typed decision models (**Jev, Clef Flash, Perplexity Decider**,
    **702,000 judgments**) are presentation-sensitive - **Jev's second-position advantage 6.11 pp**, reversing reader
    endorsements changes Perplexity's pick on **40.40 %** of pairs - larger than the 1-3 point gaps between our staged
    decision models, so **a decision row must name its presentation**. Also: **2611.06133** (training-free sparse
    attention for the full-attention layers of hybrid models: sliding window + pinned prefix + per-layer relevance
    budget, six models 4B-397B) and **2611.06425** (D3D: a diffusion drafter decoupled from target hidden states, i.e.
    the structural fix for the wall-clock tax 0.2.11 measured on DFlash2 at 3.2 % of its own wall time).
  - **HF: THE PACK THE NEW RELEASE SHIPS MOVED IN-WINDOW, AND IT IS NOT OUR PACK.** `unsloth/Qwen3.8-Flash-Next-GGUF`
    revision **`d9620119`**, `lastModified` **2026-11-04T17:43:43Z**, 77 files, "Dynamic v3.1" - the exact set 0.2.11
    now downloads. Its per-directory totals verify the release's table to four figures (UD-IQ1_M **68.01 GB / 3**,
    UD-IQ2_XS 75.83/3, UD-Q2_0 70.55/3, UD-Q2_K_XL 79.58/4, UD-IQ3_XXS 83.63/4, UD-Q3_K_XL 89.46/4, UD-IQ4_XS
    **93.67/4**, UD-IQ1_S 66.38/3 which Strata says does not load), and **every set's last file is 28.80 GB** - the
    release's "28.8 GB table the model reads per token" is literally that shard. The repo's current `UD-IQ4_XS` is the
    four-file v31 layout, so Strata's `UD-IQ4_XS-v31` name distinguishes its own pinned 09-30 copy, not the Hub. **Our
    staged `q2_0` pack is ~66.4 GB against UD-Q2_0's 70.55 GB, so this is a pack change, not a refresh.** The six tracked
    packs are unchanged second scan running, and the Coder pack is **still** not a coherent 6-shard set.
  - **[YT] one in-window upload, unread; [RD] 403/302, tenth failure in eleven days; [HN] 1,121 stories, one on-axis
    lead.** Three to five searches enumerated 21 candidates and dated 12; the only in-window upload is **`T-dygpUacgg`**
    (Luke's Dev Lab, 2026-11-04, 1,278 s, 32,334 views), whose captions returned **429 twice** - named, unread, nothing
    quoted. One out-of-window video (`ZjQKWVptq7w`, 2026-10-04, 79,052 B of captions) gave a **third independent
    statement of the `-ub` lever** with the gen-side price attached - `-ub` 512 -> 8192 taking prompt processing
    **380 -> 2,091 tok/s at ~-7 % generation** (third-hand, attributed to a Reddit user) - which is the cheapest
    untested knob we hold; it also repeats the Q8_0-KV model dependence (KL 0.04 Qwen 72B vs 0.108 Gemma 31B) and a
    **+59 %** MTP row that is above our +31.2 % per token and is not portable. **Reddit**: `new.json` **403**
    (189,908 B block page) and old-Reddit RSS now **302** rather than 403 - tenth failure in eleven days, seventh
    consecutive, last success 2026-10-25. **HN**: 1,121 stories, 45 matches, one on-axis lead (**KVGuard**, the KV cache
    cross-request leak behind Cloudflare's GLM leak, arXiv 2611.06138) recorded **unread and not citable**.
  - **Shortlist, cheapest first**: (1) put the **near-tie mechanism** into the determinism section and give every KL row a
    `chunk=` (an edit, and it changes the reading of rows we already hold); (2) **correct the WDDM note** - fourth
    consecutive scan - adding **#5311** and ik_llama **#2849**, with the two sentences *registration succeeding is not
    residency being acquired* and *acquiring it is not automatically worth anything* (an edit); (3) **write the
    0.2.11/0.1.57 bump declaration** with `--prefill-chunk`, granted slots, `--draft-conf`, an **explicit
    `resident_budget_gib`**, and the reserve-skips-adaptation line (an edit; download gated); (4) **read the launcher's
    `--draft-conf` against the engine's logged slots** (#5213, both vendors) - one start, no benchmark, the remedy a
    `user_args` entry; (5) **the CPU/upload share A/B at two worker counts** on our own card (`STRATA_PCIE_AUTO_SPLIT` /
    `STRATA_PCIE_SHARE_MAX`, 4 arms, ~40 min) - the largest number in the window that reaches our hardware; (6) **the
    0.1.54 / 0.1.56 / 0.1.57 control** by #5115's protocol verbatim, mirrored with an untimed warm-up (three downloads,
    ~1.5 h, gated); (7) **re-baseline one image arm** after ComfyUI v0.44.0, because **#17523** reports a fixed-seed
    output change ("Krea2 Turbo" loses detail at the same seed; reverting to v0.43.0 restores it) - ~15 min, and it is
    the check our image harness exists for. Nothing scheduled.
  - **Gated on Kevin**: the **0.2.11 / engine 0.1.57 / Control 0.1.57** bump; a llama.cpp download at any tag past
    **b11480** (best named **>= b12128**, and #30541 means a q8_0-KV row on an older build restored 1/32 of its state);
    the **DeepSeek IQ2_XXS download** and the ISTA-DAS Coder route; the candidate tests; the display-to-iGPU cable
    change; the TTQ 35B-A3B pack; the **Colibri v2.1.0** probe (v2.1.0 unchanged, 5 days, `dev` +29 commits); and the
    Clover / Groot task checks. Nothing scheduled, no engine started, no gate touched, `ai_bench` not read.

- **2026-11-04, daily scan (a doubled window): Strata shipped 0.2.10 and made DFlash2 the default drafter on our
  architecture, two independent reports then put engine 0.1.56 slower than 0.1.54 with two different mechanisms, and
  llama.cpp's held multi-seq KV PR merged into v0.9.0.** `NEWS-2026-11-04.md`, written against `NEWS-2026-11-02.md`, which
  closed at **2026-11-02T14:30Z**. Window **2026-11-02T14:30Z -> 2026-11-04T14:30Z, 48.0 h and not 24**, because **there
  was no scan on 2026-11-03**: `%TEMP%\daily-news-scan.log` runs `[Mon 11/02  6:38:51.20] daily news scan exit 0` straight
  to `[Wed 11/04  6:30:01.75] daily news scan start` with **no entry of any kind between them**. Per the standing rule a
  *start* line without an exit is the failure signature, so an absent start line means the wrapper never ran; the cause is
  not established from the log and is not claimed. Reading only - nothing downloaded, installed, built or run, no engine
  started, no inference, no benchmark, **`ai_bench` untouched**. WSL started **once** for `yt-dlp` (2 searches, 1 metadata
  call, 1 caption fetch of 320,607 B) and shut down again, verified (`wsl -l -v` -> `Ubuntu  Stopped`, no `vmmem*`).
  - **THE BUMP TARGET MOVED AND THE GATE FLIPPED SIGN IN THE SAME WINDOW.** Strata **`v0.2.10`** published
    **2026-11-02T23:52:47Z**, `prerelease: false`, **40 assets**, **9.4 h after the last scan closed**: app and Terminal
    0.2.10, **Control and every engine 0.1.56**. The Windows asset is
    `strata-engine-0.1.56-windows-x86_64-cuda-cuda13.tar.gz` at **627,806,827 B** (against 581,368,579 B at 0.1.50).
    **DFlash2 is now the default drafter for Qwen3.8 on CUDA architectures 8.6, 8.9, 12.0 and 12.1** - ours is 12.0 - at
    **625 MiB with the Q4_0 selector** against the **5.2 GB MTP layer** it replaces (first start downloads ~1.2 GB in 41.5 s
    and builds the drafter locally). The release's **one sm_120 row is an RTX PRO 5000 on IQ3_S: +7.88 % greedy, +6.23 %
    short sampled, +1.38 % long (2K)**, and "greedy runs show larger gains than the sampled ones quoted" - so **the number
    our card can expect is +1.4 to +7.9 %, not the +12 % Strix Halo row**. Also: **one drafter per run, never two** (Auto,
    MTP, DFlash2, Off; a saved "both"/"mtp+dflash2" now counts as Auto); **Auto picks MTP under `--parallel`/`--batch` >= 2**
    and on the all-cards split; **DFlash2 answers one request at a time**; **12 GB cards are explicitly unchanged** by the
    128K-on-8GB work; **`strata components rollback` returns the engine to 0.1.55 and leaves Control at 0.1.56**. The
    release's Windows RTX 5070 12 GB line is a **checks list, not a rate** ("128K on Auto with DFlash2 alone; two requests
    at 128K... the GPU picture reader; a start limited to about 8 GB") - **no tok/s on our card in this release.**
  - **TWO MECHANISMS MAKE 0.1.56 SLOWER, AND ONLY ONE IS VISIBLE IN THE SLOT COUNT.** **#5115** (created
    2026-11-03T13:35:44Z) is the nearest thing to our own row: **Windows 11, RTX 5080 16 GB (sm_120), driver 621.01**,
    engines 0.1.54 (`8c1aea4bca1b`) and 0.1.56 (`06698c674673`), **"both archs [75,86,89,120]"** - the reporter's evidence
    that 0.1.56 still carries sm_120 - identical argv, only the binary changing, **four mirrored arms, fresh engine per arm,
    30 s apart**: decode **117.0 / 86.1 / 84.9 / 111.2** = **114.1 -> 85.5 (-25.1 %)**, prompt read **-13.5 %**, spreads
    **5.0 %** and **1.4 %**, ranges disjoint, no throttle. **Expert slots 3083/3185 against 3104/3062**, so *not* a
    cache-size effect. Two declared limits: **DFlash2 untested** ("`--draft dflash2` needs a drafter pack that the app
    builds"), and `--lookup-max-t 0` gives 0.1.56 back **+11.5 %** but leaves it ~25 % behind. **#5199** (2026-11-04T09:31:26Z)
    finds the second mechanism **on the ds4/DeepSeek path** (so a warning for our flags, not a measurement of our pack):
    **0.1.56 defaults the prompt chunk to 16384**, the prompt path lends VRAM out of the expert slots, and on a 16 GB card
    on-card experts fall **572 -> 258** with decode **-12-18 %**; `--prefill-chunk 8192` restores **707** slots and reads a
    16K prompt **5 % faster than 0.1.55**. **Its arm 5 is the control that makes it a chunk measurement: 0.1.55 given
    `--prefill-chunk 16384` by hand also falls to 240 slots.** The keeper line: *"0.1.56's default leaves 947 MiB unused
    instead of filling it with expert slots, i.e. the room is taken by the prompt path's loan, not by a real allocation of
    the expert cache."* **#5115's own comment is the correct synthesis: "two different mechanisms, same release; fixing
    either one alone will not bring 0.1.56 back to 0.1.54 here."**
  - **THE BUMP'S PREREQUISITE ON THIS MACHINE IS A MISSING FLAG, NOT A VERSION.** **#5059** (2026-11-03T05:47:48Z, open, 7
    comments) runs **Windows 10.0.26300 / 64 GB RAM / 16 GB VRAM** - our box family - and reports the pair that isolates
    it: **0.2.10 + engine 0.1.56 fails; 0.2.9 + the same engine 0.1.56 works**, with `components\.updates\state.json`
    pinning `active` and `pinned` to `0.1.56-windows-x86_64-cuda-cuda13` in both. The launch lines differ in one flag:
    *"0.2.9 adds `--resident-budget-gib 40`, 0.2.10 adds no RAM setting of its own and additionally removes the
    `--resident-budget-gib` that was already in my run config"*, and without it the engine takes a **20 s arena wait, the
    `mmap` fallback, then a ~43 GiB page-locked copy**. `[INFERENCE]` that copy is priced by three facts we already hold -
    #4860's **~23 GiB single-allocation** ceiling inside a ~46 GiB NON_LOCAL pool, our measured **17.8 GiB of WDDM
    `Shared Usage`**, and Colibri's merged Windows commit fix - so **a 0.2.10 bump declares `resident_budget_gib` explicitly
    rather than inheriting the app's default.**
  - **llama.cpp SHIPPED `v0.9.0` AND THE `-kvu` HOLD IS LIFTED, BUT NOT BY A TEST I CAN POINT AT.** `v0.9.0` published
    **2026-11-04T13:08:06Z**, `prerelease: false`, the first versioned release since **v0.8.0 (2026-10-28)**, tags
    **b12040 -> b12110**, **58 commits**. **It carries exactly one asset, `nightly-tag.txt` (7 bytes) - same as v0.8.0 - so
    a download is always a rolling `bNNNNN` tag and never the versioned release.** It carries **#29510 merged
    2026-11-02T16:13:34Z** (49 files, +1205/-331), the `flash_attn_ext_rows` op: N_KV 400000, 4 sequences, RTX PRO 6000,
    Gemma-4-26B-A4B **PP 2982 -> 8626 tok/s**, Qwen3.8-27B **1106 -> 2778**. **The hold we recorded on 2026-11-01a is
    answered by a specific commit** (per-sequence cell bitmap, "shared cells go to every list"), and **I checked the
    released tree rather than the thread**: at tag `v0.9.0`, `src/llama-kv-cache.cpp:757` is a bare `balloc.split_reset();`
    with **no `if (true) { break; }` above it**, `llama-kv-cache-iswa.cpp` has `split_reset()` at lines **167 and 203** with
    **no `TAG_KV_ROWS_SIMPLE_SPLIT` marker in either file**, and `llama_kv_cache_iswa::init_batch` still enters *"first try
    simple split"*. **So the release runs the path that failed CI on 2026-11-02T09:52 rather than routing around it, and
    `-kvu` is merged-and-unverified-for-shared-prefixes** - test shared prefixes before relying on it. Follow-up **#31570**
    ("never return 0 kv_rows for sequences without cells") merged **2026-11-03T05:51:53Z, 1 file, +2/-1**. Also in it:
    **OCP FP8 E4M3 (#27512)** - the tensor type #31385 said `unsloth`'s DeepSeek file needed - **Clover's loader
    (#31306)**, which removes one of the two reasons that pack was parked, and **`spec: save and restore MTP hidden state
    in context checkpoints (#30141)`**, the path every MTP row of ours runs on.
  - **A ROUTING-PRIOR ISSUE CLOSED WITHOUT RETESTING THE HALF THAT MATTERED, AND THE LOOP FAMILY GAINED TWO WITNESSES
    PLUS A THRESHOLD.** **#4402** closed **2026-11-04T08:46:40Z** ("I believe this is solved"). The reporter whose 16 GB
    case was never re-run answered the same day: his configuration is **outside the <=13 GiB gate the 0.2.8 revert
    addresses** (RTX 4070 Ti SUPER 16 GB, Windows, 0.2.9/0.1.55, IQ2_XS, `--kv-resident 32768 --spec 2 --mtp
    --max-context 262144`, **no `STRATA_*` set anywhere**), and his collapse "stripped **62,817 of 132,471** thinking
    characters down to `✓`, longest single run **256**", on a request that logged **"prompt 171805 tokens ... drafts
    accepted 30971 of 31170"**. Two more witnesses named: **#4939** (3090, IQ2_XS, "99.2 % of the MTP drafts accepted") and
    **#5194** (new: **0.1.56, `--parallel > 1`, 2x L40S, 19,000+ token repetition loop until the server drops** - not our
    config, our serving is `--parallel 1`, but the third release running where a scheduling change moved a repetition
    number). **The instrument he asks for is a field we already require**: log/expose `drafts_accepted / drafts_offered`
    and **warn above ~98 %**, since healthy turns sit at **65-85 %** and his sat at **98.9-99.3 %** for minutes before the
    client saw anything wrong. `reasoning_budget_tokens=8000` bounded his worst case to **8,001 tokens / 51 s from 42,533 /
    249 s**.
  - **THREE INDEPENDENT WINDOWS PINNED-MEMORY FAILURES, ONE ON OUR MODEL FAMILY, AND THE SENTENCE THEY AGREE ON.**
    (a) **`xenodeve/Strata-xeno` #300** (2026-11-04T07:44:40Z): **q36 = Qwen3.6-35B-A3B-NVFP4**, and `cudaHostRegister`
    of the mapped GGUF's **11.87 GiB** host tier (123 ranges, `ReadOnly`) "returns `cudaSuccess` in **7-21 ms** for all
    11.87 GiB, **which is too fast for the pages to be locked at that point**" - then the first work queued afterwards
    fails `cudaStreamSynchronize ... out of memory`. Boot table: **Portable+read-only 5 boots / 1 reached the prompt**;
    read-only from one context 11 / 1; **pageable copies 3 / 3**. The prize it buys is real: a 2K prompt read at **1,079
    tok/s registered against 576 pageable**. Its hypothesis is ours, declared unmeasured: *"WDDM makes the registered pages
    resident for the 5060's context too (UVA), and that exceeds a residency or locked-page budget there."*
    (b) **`johnfink8/sfnx` #13** (2026-11-03T17:31:39Z) - **the upstream of 0.2.10's all-cards split engine** ("built from
    sFNX by John Fink, MIT") - ports it to **Windows 11 23H2, 2x RTX 4090, driver 617.42**, and reports the Windows-specific
    failure: *"While another process also held the GPUs, the engine intermittently died with `an illegal memory access`...
    Each occurrence surfaced at a different sync site (`ple`, `R0`, `lane rows`, `post-commit_rows`) - the sticky-error
    signature, so the label points nowhere... it turned out to be the **WDDM watchdog**, not the engine."* **That is why
    0.2.10's split engine is Linux-only on Auto.** (c) **vllm #57224** - silent garbage under Confidential Computing, the
    third *silent* one this window. **The sentence to add to the WDDM note: registration succeeding is not residency being
    acquired.**
  - **arXiv advanced two batch days (63 + 37 cs.CL newest 100; 100 cs.LG all 2026-11-03) and its best paper argues
    AGAINST one of our shortlisted levers.** **Bevy, 2611.04794 "Accelerating Offloading-Based MoE Inference by
    Interleaving Concurrent Requests"**: *"**prefetching can be harmful when there is an expert cache in GPU memory. This
    is because as the cache includes more necessary experts, expert prediction becomes less precise.** Our key insight is
    that **proper request scheduling beats prefetching**."* That is exactly **#4978's prefetch-only residency** and the
    older "warm/calibrated expert-cache seed" item, and its prediction is testable with a design we already run: **each
    prefetch-shaped lever should show a smaller effect the larger the cache rung**. Regime limit: the *scheduling* half
    needs concurrency and ours is `--parallel 1`, so only the prefetch half is ours. Also read: **FlagRot 2611.03992** -
    **rotation does not always help a low-bit KV cache** ("rotation flattens a spiky piece of a key but can give a flat one
    a new peak, and both coexist within one key"; per-32-channel decide, per-channel caches decide per head, per-token per
    key) - a caution about the assumption behind our **convrot** item and Strata's `k8v4`, in a **2-bit** regime, not a
    measurement at our bit width. And **2611.04098**, whose oracle critique ("mixes the clairvoyant ceiling of committing
    to one model with the premium of calling several") is the same defect our starter-hash rule exists to prevent, and
    whose "**costly runaway generations**" is the formal name for the loop family above.
  - **Hugging Face: five of six tracked packs unmoved, and the Coder pack is STILL not a coherent shard set - but the
    arithmetic now explains it.** `ISTA-DASLab/...-GSQ-RCO-Coder-GGUF` moved **`0b1d5da5` -> `54229d38`**
    (2026-11-02T15:21:16Z, 14 files, 183.69 GB): **shard 1 of 6 is 5,780,704 B and shard 6 is absent**. **Shards 2-5 sum to
    72,117,786,752 B = 72.1 GB, which is exactly the figure 0.2.10 publishes for its built-in `--model ISTA-DAS-Coder`** -
    so the app **pins a subset** and checks each file "against its pinned size and SHA-256", while **a hand-built download
    of this repo today is still broken**. That also prices the DeepSeek route for the first time with a first-class
    command: **191 GB** with no DeepSeek file (72.1 model + 110.6 Engram + **8.0 GB drafter, fetched even with `--dspark
    off`**), or **80 GB** with an Engram copy present, and the **Windows/NVIDIA row is a declared not-run** ("the plan for a
    12 GB card with 64 GB of RAM says about 3 GB of the experts stay on the card"). Unchanged by revision and
    last-modified: Qwen3.6 `7878dc9a90`, Qwen3.8 `91fb00353e`, ISTA base `65d53bc8be`, Flint `468307a1b3`, Kolibri
    `0fd62efaf9`.
  - **ComfyUI's repo MOVED and the month-long 404 mystery is settled.** It now answers at **`Comfy-Org/ComfyUI`**
    (`comfyanonymous/ComfyUI` -> `301` to repository id **589831718**), and **v0.44.0 published 2026-11-04T01:12:27Z** -
    the first release since v0.43.0. **`v0.43.1` and `v0.43.2` are still 404 (verified: 404, 404, 200)**, now **day 8 and
    day 9**, and the next release **skipped over both**. The item that matters: **v0.44.0 contains "#16941 Fix
    fp8_e4m3fn_fast falling back to bf16 compute with dynamic VRAM"**, so the image-track item our shortlist carried as
    "re-measure after #16941" now reads against a **released** version rather than a main-branch commit. **Ollama moved
    twice**: **v0.40.14** stable (2026-11-03T01:40:40Z) ships **#19432's sampler-default fix** we recorded as *merged* on
    2026-11-01, and **v0.40.15-rc0** (2026-11-03T22:52:31Z) is an rc, not our pin; **#19463** (KV over-prediction 4-8x) is
    still open and **#19459** (Qwen3.8-27B hybrid GGUFs failing to load) closed 2026-11-02T21:00:45Z. **Colibri**: no
    release (**v2.1.0 unchanged, 4 days**), `main` 0 commits, but **`dev` carries 34 commits and 10 PRs**, all qwen38
    CUDA-chain work, including **#2559 "the MTP head on the card, on by default (decode +34 %)"** and **#2545 "the PLE
    projections as BF16 rows (prompts +19-25 %)"** - unreleased-tree per-PR claims, so our gated probe is now further
    behind `dev` than when it was gated.
  - **[YT] one in-window upload, and it reproduces our thread ladder from the other side and prices the decode/prefill
    split.** Local Explained, *"Is Frontier Class Local AI Finally Practical?"*, **2026-11-03**, 1,934 s, `j9eFE-apHdw`,
    captions 320,607 B, **second-hand, one machine, no repeats, and its model-quality claim is an opinion and not quoted**.
    Box: **RTX 3060 12 GB, Ryzen 6 cores / 12 threads, 61 GB RAM**; model **177 B at 3 bits, 82 GB**, "512 experts, 10 per
    token plus one always-on, about 6 billion of 125 B per token ~4.8 %". (1) **[00:12:39]** his expert-cache run read
    "20 or 21 tok/s on a good run... Some runs dropped to six... It was the thread count. My test script was using **12
    threads, the maximum**... **65 % of the CPU time was threads waiting on each other, spinning**... **I dropped it to six
    threads, one per real core, and it went to 24.4 tok/s** and stayed there... **48 %** to be exact", against a **[00:09:13]**
    stock **16.5**. **Our box contradicts the rule as stated and the reason is SMT**: at **24 cores / 24 logical, no SMT**
    we measured **8 / 16 / 24 threads = 30.4 / 32.3 / 29.5 tok/s**, so one-per-core would predict 24 is best and **24 was
    9 % worse than 16**. What transfers is the mechanism (spin-waiting) and the check (sample CPU time, not just tok/s).
    (2) The RAM ladder: **[00:13:29]** decode **32 GB 22, 24 GB 22, 20 GB 9, 16 GB 6.5, 12 GB 4.5 tok/s** ("at 12 GB
    that's about a quarter of a GB read off the disk for every single token"), prefill **all RAM 115 -> 32 GB 34 -> 24 GB
    15 -> 40 GB back above 100 -> 48 fully recovered**, and his rule **[00:31:24]** "the 12 GB card is enough. Add 40 GB of
    RAM and use one thread per core." Same qualitative shape as our resident ladder (prefill monotone in RAM, decode
    plateaus then cliffs) and the same order as our **0.527 GiB of expert bytes per token**. (3) MTP: **[00:11:14]** on his
    3060 "less than one extra token per second, **16.5 to 17.3**... the break is on the CPU side"; **[00:11:58]** the
    author's DGX Spark row at 4 bits / 3 drafts **28.36 -> 43.88 (1.55x) with the draft right 64 % of the time across 24
    prompts**. Against our **+31.2 % per token / -7.3 % wall at ~33 % acceptance**, that is the third datum saying
    **acceptance is the driver**, which is why the 98 %-saturation warning belongs beside the MTP ceiling. (4) Two negatives:
    **FreeToken he could not get working** ("the boring old approach in llama.cpp, memory mapping the file, runs it at 24
    per second"), and the community **LRU** cache gave **25-26 tok/s** on his 3060 and **43 on a 5070 Ti 16 GB** but **pins
    ~50 GB of experts in RAM**, so a 32 GB box cannot run it.
  - **[RD] 403 on both endpoints - ninth failure in ten days, sixth consecutive** (`new.json` 403 with 189,908 B of block
    page; `.rss` 403 with 1,522 B `<title>Blocked</title>`). Last successful read was 2026-10-25. Consequence stated
    plainly in the file: symptoms that exist only on Reddit are invisible to this scan and will be reported late or not at
    all. **[HN]** 2,386 stories in window (my first query used a 2025 epoch and returned the whole 3,978,223-story corpus -
    the corrected epoch is the quoted one), 43 keyword matches, **nothing on our instrument axes**; four leads recorded as
    unread and uncitable: **MoEShift** ("half the RAM" MoE inference), **"Jev and Prefill-Only Inference from Scratch"**
    (our decision track's own design described by someone else), **"Nvidia Study: AI Agents Rarely Need Long Context
    Windows"** (against our `longctx` premise, vendor-authored, unread), and **"RTX Spark encrypted firmware slows
    inference to 35 % on Linux"** (281 points, but **ARM64 and not ours** - recorded so the 35 % is never mistaken for a
    Blackwell desktop result).
  - **Shortlist, cheapest first**: (1) put **`--prefill-chunk` and the granted `expert cache N slots`** into the bump
    declaration, because 0.1.56's default differs from 0.1.55's and #5199 prices it at **12-18 % of decode** (an edit);
    (2) **correct the WDDM note with three witnesses** - #4860 unmoved since 2026-10-31, **Strata-xeno #300** and **sfnx
    #13** - with the sentence *registration succeeding is not residency being acquired* (**third consecutive scan** this
    item survives; an edit, and still the cheapest thing on the board); (3) **add the drafter to every speculative row**
    (which one, `--draft-conf` in force, accepted/offered, warn above ~98 %) - an edit; (4) **read `--draft-conf` against
    `expert cache N slots` in our own configuration**, because #5213's trigger is literally our declaration
    (`--kv-resident` below `--max-context`, no explicit `--draft-conf`; it picks **0.35** where 8,312 slots prescribe
    **0.5**, worth **66.7 -> 71.1 tok/s and 58.4 -> 67.0 % acceptance**), one start, rides the bump; (5) **the 0.1.56
    slowness control using #5115's protocol verbatim** (four mirrored arms, fresh engine per arm, 30 s apart, untimed
    warm-up first, `--draft-conf` and `--prefill-chunk` declared rather than inherited) - **two engine downloads, ~1 h,
    gated**; (6) **the chunk rung on our own pack** (default vs 8192 vs 4096, reading slots and the lend line back, with
    the #4261 clamp check) - ~40 min after 5; (7) **re-measure one image arm now that #16941 is in ComfyUI v0.44.0** - the
    cheapest of all, ~15 min, one throwaway pair. Nothing scheduled.
  - **Gated on Kevin**: the **0.2.10 / engine 0.1.56 / Control 0.1.56** bump (target moved this window; it now carries
    #5115 and #5199 as controls, **#5059 as a prerequisite**, and `--draft-conf`/`--prefill-chunk` as declarations); a
    llama.cpp download at any tag past **b11480** (now best named **>= b12110**, the first rolling tag after v0.9.0, since
    the versioned release ships no binaries); the **DeepSeek IQ2_XXS download** and the new **ISTA-DAS Coder** route (191 GB,
    or 80 GB with an Engram copy, and the pack is still not a coherent shard set); the candidate tests; the
    display-to-iGPU cable change; the TTQ 35B-A3B pack; the **Colibri v2.1.0** probe; and the Clover / Groot task checks -
    **Clover's loader landed in v0.9.0, which removes one of the two reasons it was parked.** Nothing scheduled, no engine
    started, no gate touched, `ai_bench` not read.

- **2026-11-03, review of the Rust z-image UI and what to take from it into our Tk build.** Two notes, both read-only
  against `C:/Users/kevin/iimage` (Win32 + GDI+, **v0.14.0**, 20 commits, **9,551 lines**) and
  `C:/Users/kevin/ai_bench/zimage-web` (2,034 lines): nothing built, run, downloaded or started, **`ai_bench`
  untouched**. `ai_bench/zimage-native` (v0.1.0, 2026-10-28) is a second Rust attempt with the job/model layers and
  almost no UI; it is not the comparison.
  - **`IIMAGE-REVIEW-2026-11-03.md` - what it does not have.** Verdict: **a strong reader and a thin writer.** Its
    curation half is ahead of ours (438 root prompts fold to **92 folders** by word-folding plus tail-drift and
    label-merge, asserted against the live gallery by `cargo test`; folder icons as 2x2 mini grids; one precomputed
    lowercase haystack per image for filtering; one sort model driving paint, hit-test and arrow step; full-screen
    gallery with zoom/pan/slideshow; A/B with dHash greedy pairing plus Swiss rounds writing `vs` into sidecars).
    Its generation half is one fixed shape: `"batch_size": 1` (`comfy.rs:559`), **`let size = 1024i64`**
    (`view.rs:3108`), negative prompt always `""` although the node exists (`view.rs:3157`), **denoise hardcoded 0.6**
    (`view.rs:3171`), sampler pinned `euler`/`simple` (`comfy.rs:574-575`), no mask/inpaint, no outpaint, no hires,
    no preview pass, no trash/delete (`remove_file` appears **nowhere** in `src/`), no stars, no multiselect, no
    prompt history, no settings file, no LLM rephrase/enhance, graph and run-log only inside the Ctrl+D text dump.
  - **Two defects worth more than the gap list, because they are wrong rather than absent.** (1) **Steps 12 and 20
    are offered and silently discarded** - the option cycles `[2,4,8,12,20]` (`view.rs:3533`) and the render does
    `clamp(1, profile.max_steps)` = 9 / 4 (`view.rs:3106`). (2) **The sidecar lies about its own run**: every render
    writes `"denoise": 1.0` (`view.rs:3234`) while an img2img run used 0.6, so a record cannot be read back to tell
    the two modes apart. Also: its `## State` block and its `## Creating images` section are **three versions stale**
    (state says generation "not started, options are stubs, nothing written to disk" while 0.12+ submits real graphs),
    and `COMFY_PY` / `COMFY_PATHS` are absolute `C:/Users/kevin/...` constants (`comfy.rs:25-26`), so a profile is a
    compile-time `const` and a second machine cannot start the server.
  - **`IIMAGE-LESSONS-FOR-TK-2026-11-03.md` - the mechanisms to port into our Tk/Pillow build**, each with its
    source line and its Tk form. The load-bearing ones: a **retained view model** (`rebuild_visible()` at
    `view.rs:1222`, measured **0.013 ms mean / 0.035 ms p95** for 326 items) that paint, hit-test and stepping all
    read, so the three orders cannot disagree; **decode once at final display size and only blit** (`imaging.rs:1-3`),
    with tiles keyed by image and folder icons by `(image, w, h)` and a bounded FIFO that frees on eviction; **one
    80 ms heartbeat** driving every poll with a single coalesced repaint (`main.rs:492-510`); **prefetch two items in
    the rows just outside the viewport**, skipped while a menu is open; **loading as a screen with phases**
    (`data.rs:207-260`) fed by a worker thread over a channel, sidecar parsing in parallel chunks **capped at 8
    threads** (`data.rs:627-632` - the same cap our own 8/16/24-thread ladder argues for); **desktop colour then
    wallpaper before content**, so there is no white flash; a **frame dump from the app itself**
    (`WM_APP+1` + `IIMAGE_FRAME_DIR`) because `PrintWindow`'s surface went stale on a private desktop; a **Ctrl+D
    diagnostics block** carrying version, screen, sort, filter, server, profile usability, draft parameters, render
    phase and the exact graph; **tri-state availability** where `None` means "could not ask" and never greys a model
    (`view.rs:3090-3096`); **`prof::perf` + baseline compare**, whose first baseline caught a **407 ms first paint**
    against a 23 ms p95; and **golden assertions on the real corpus** via `folder '<label>' images=N top=<file>`
    (`data.rs:452-475`). The "do not copy" list is the four fixed knobs, the absolute paths, the clamped step list,
    and a prose state block that drifted three versions.
  - **Nothing here is a lab result and nothing was scheduled.** It is a reading of two codebases; the Tk/Python build
    it targets is separate work.
  - **The Tk target was then found and changed** - `ai_bench/image-models-20261020/zimage_ui.py` (**12,749 lines**, its
    own git repo on `master`, previously at v0.27.10), located through a structural map rather than by guesswork. The
    map **overturned most of the lessons doc**, which is now headed with that correction: `_photo_of` is already keyed by
    `(path, bucket)` in a bounded LRU with the **9.5 ms a tile / 172 ms for 18** measurement that motivated it, `.thumbs`
    is on disk, one **60 ms** poll does one coalesced thumbnail repaint, `_prefetch(ahead=2)` exists, `LoadingMeter`
    already implements the <1 s / 1-3 s / >3 s rule with measured percentages, and folder sheets already lay out 1, 2, 3
    or 4 pictures as shapes. Three things were genuinely missing and are fixed at **v0.28.0** (`8dd2e45`, pushed):
    (1) `_visible_files` threw away the walk's `(path, mtime)` pairs and re-`stat`ed every picture inside the sort key -
    measured on the real gallery, **3,224 pictures: 49.23 ms by fresh stat against 0.55 ms by the walk's map** (dict
    build 0.14 ms); (2) `_persist` wrote **six** settings keys that `save_settings` filtered out against `SETTINGS_KEYS`
    - `steps_by_model`, `rephrase_intensity`, `rephrase_matching` died at exit in silence - and `sort` plus
    `last_folder` were never stored at all, the folder now reopened by name through a pure `restored_folder(plan,
    was_open, saved)` that is consumed once so a re-group cannot reopen it; (3) **Ctrl+D** copies one paste-ready
    diagnostics block (build, pid, Python/Tk, window and DPI, theme, source and counts, sort/filter/layout, the open
    folder, server state, live jobs, and the worst eight operations as **n/p50/p90/p95/max** - p95 added to `_Profile`
    for it). Verified: `test_gallery_ui.py` **ALL PASS** (883 checks), `test_tiles.py` ALL PASS, and `test_sizing.py`
    **3 failures that are pre-existing** - the same file on the stashed tree fails **6**, including those three. Written
    up in that repo's `STATE-2026-11-03.md`, with the two remaining design items named rather than attempted: every
    refresh still destroys and re-creates each visible tile widget, and a `_photo_cache` miss still decodes on the UI
    thread.
  - **A closing section turns the reverse reading into 13 suggestions for iimage**, cost-ordered, because the missing
    generation surface is cheap in its own code: `comfy::workflow()` already accepts negative/width/height/denoise/base
    image (`comfy.rs:527-577`), so items 1-3 (real parameter rows, options generated from `max_steps` instead of a
    constant list, and a sidecar that records the run that happened) are an afternoon and remove both defects above.
    Then a settings file, trash+multiselect, batch/layout and `ALL`, img2img from the gallery with a strength row,
    a 2-step preview pass, prompt history and user styles, a pane over the graph + action log it already keeps,
    config-file server paths, a README state line generated from `version::VERSION` and asserted in `cargo test`, and
    `baseline.ps1` moved into the release path. The section ends with the intent question it raises: if the app is
    curation-first, the honest move is to **remove** Render and the Options stubs rather than finish them - what should
    not survive is a Render button that produces one shape while three of its own rows suggest otherwise.

- **2026-11-02, daily scan: the 0.1.54/0.1.55 decode regression is retracted by its own reporter, a seven-engine sweep on
  our card family finds no version difference, and the routing prior is revealed as a 2.3x cache-hit lever the 0.2.9
  default removed without a log line.** `NEWS-2026-11-02.md`, written against **`NEWS-2026-11-01a.md`**, window
  **2026-11-01T15:07Z -> 2026-11-02T14:30Z** (23.4 h); this is the scheduled 06:30 run, whose own start line is in
  `%TEMP%\daily-news-scan.log`. Reading only - nothing downloaded, installed, built or run, no engine started, no
  inference, no benchmark, **`ai_bench` untouched**. WSL started **once** for `yt-dlp` (4 searches, 39 videos date-checked,
  1 caption set) and shut down again, verified.
  - **THE REGRESSION WE CARRIED AS A BUMP-GATE FACT IS A WARM-UP ARTIFACT, RETRACTED BY THE MAN WHO FILED IT.** Strata
    **#4826** (created 2026-10-31T17:37Z, **closed 2026-11-02T12:42:17Z**, 20 comments) was our only **RTX 5070** witness
    that 0.1.55 decodes **22.7 % slower** than 0.1.54. His closing words: *"due to strata's caching of experts, a second
    sequential run of mtp-bench.py shows much better performance than the first run, and fully explains the performance
    regression I had observed and **wrongly attributed to different engine versions**"* - and he keeps only *"`STRATA_ROUTE_PRIOR=1.5`
    does provide a nice boost on 8GB and 12GB cards"*. **A second independent negative the same day (#4996)**: RTX 5070
    12 GB + 5060 Ti 16 GB, **Windows 11, CUDA 13**, NVFP4 pack at 262,144, `--kv q4_0`, `--spec 16`, `--vram-reserve-mib 0`,
    layer split K=27, **seven engines 0.1.47 -> 0.1.55**: decode **66.6-70.0 tok/s** with a **3.6-7.9 tok/s spread inside
    each engine's own runs**, so his own verdict is *"the ranking is not statistically meaningful"*; prefill flat within
    1.4 %; all seven loaded in 76-80 s with no `0 slots` and no crashes. **This is the family's third self-correction**
    (#4778 sm_89, #4410 "the 0.2.2 arm looks like the outlier", #4826). The arm survives, the claim does not: **any
    sequential decode A/B warms the expert cache with an untimed request first**, or it manufactures the regression again.
  - **#5000: THE ROUTING PRIOR IS A CACHE-HIT LEVER, AND 0.2.9 REMOVED IT SILENTLY.** Same engine (0.1.52), IQ3_XXS,
    only the prior changing, RTX 4070 Laptop **8 GB**, 24-run tool-calling suite, same prompts and seeds: decode
    **28.0 vs 22.6 tok/s**, decode expert-cache hit **60.8 % vs 27.0 %**, tokens/task 3,767 vs 3,941, **24/24 passed in
    both**. After the update, IQ3_S: **0.1.52 prior 1.5 = 24.2 t/s / 45.9 % hit** against **0.1.55 prior 0 = 16.3 t/s /
    20.9 % hit** (**-33 %**), and experts over PCIe 7.6 % -> 11.3 %. **0.1.52 printed the routing state; 0.1.55 prints
    nothing when the prior is off** - *"so our `strata update` from 0.2.7 to 0.2.9 changed which experts run, and our
    speed, without a line in the log."* The reporter states his own limit: *"the pass rates are too coarse to show a small
    quality cost like the IFEval/AIME drop reported in #4841; we have no PatchEval run with the prior off"* - so 24/24 is
    **not** a quality measurement, and it does not weigh against our **+22.9 % teacher-forced perplexity** or the
    **AIME -10.0 pts for +45 %** task-level price. **Consequence: every Strata row gains `prior=`, read from the log**, and
    our surviving arms (all on **0.1.47**, which predates the 0.1.52 prior) are marked **prior absent by construction**,
    not "prior 0".
  - **THE BUMP'S WINDOWS PREREQUISITE IS NOW A FAILURE WE CAN NAME, AND THE ALTERNATIVE PATH IS DOCUMENTED.** Strata
    **#4994** (2026-11-02T09:44:32Z): with a **working 0.1.54** serving 45-78 tok/s on **Windows 11, RTX 5070 Ti, driver
    621.01**, `strata.py update` (feed sequence **118**) fails both components - **Control 0.1.55 exits 3221225781
    (`0xC0000135`, DLL not found)**, and the **engine test-start** aborts because `default_test_start` in
    `strata_control/updater.py` does `cfg.pop("lib_dirs", None)`, dropping `.venv\Lib\site-packages\nvidia\cu13\bin\x86_64`
    where **`cublas64_13.dll`** lives. The reporter's cause is unconfirmed by a maintainer (0 comments); the fact is that
    the update was a **no-op leaving 0.1.54 in place**. **And #4996 supplies the safe path**: `serve/server.py` resolves
    `"exe": "component:strata-engine"` through `engine_component.resolve()`, which reads **`engine.pinned` from
    `components/.updates/state.json` at every engine start** - so a bump A/B rewrites that one field and cycles the model,
    verified against the engine's own `session is up (engine X)` line. **Use that, not the updater.**
  - **MTP PLUS A VISION PROJECTOR ABORTS AT STARTUP ON EVERY BUILD AFTER #30257, AND OUR STAGED PACK SHIPS BOTH FILES.**
    llama.cpp **#30698** (open, 6 comments, updated 14:23:22Z) - `-md` + `--mmproj` trips
    `GGML_ASSERT(ubatch->embd_state ...)` at `llama-graph.cpp:155`, because `common_context_can_seq_rm()` builds a
    token-only probe batch with no image patches; first bad commit **`781dbc5ac` (#30257)**, three reporters, and one of
    them (**`tv1wnd`**) sees it **without any mmproj**, with a working patch restoring the older `if (ubatch->embd)` form.
    Our `ggml-org/Qwen3.6-35B-A3B-GGUF` revision ships `mtp-{BF16,Q4_0,Q8_0}` beside `mmproj-{BF16,Q8_0}` (re-read today,
    unchanged), so the pairing is exactly this one. **Our rows are safe** - b11480 was published 2026-10-07 and the bad
    commit is the first-bad-commit of an issue filed against build 11700 `[INFERENCE]` from those dates - and the check for
    any build we stage is `git tag --contains 781dbc5ac` plus **one load with `-md` and `--mmproj` together**.
  - **`--moe-cache-cpu-share` NOW HAS A NAMED BLOCKER AND A NAMED SUCCESSOR.** #30966 is unmerged at **50 comments** and the
    maintainer's own line (2026-11-02T09:37:55Z) is *"I'll take a look soon - just want to wrap the KV rows first"*;
    **#29510** is converging, not stuck - its author reports patch **`18ed903b7`** *"seems to solve both issues by
    converting the uneven splits into one slice and also enabling spec-dec verify to use kv-rows"*. So the item is **not**
    "needs a build from the PR" any more: it is blocked behind a correctness fix that is close, and #31286's
    `--moe-cache-cpu-share auto` is the intended successor (its benchmark gist published 2026-11-02T10:12:48Z).
  - **TWO MEMORY-ACCOUNTING FACTS FROM OTHER ENGINES, BOTH ON OUR GATE.** **Colibri #2156** merged 2026-11-02T00:42:09Z:
    *"the Windows setup probe and planner treat `ullAvailPageFile=0` as unknown and use free physical memory instead. At
    exhausted commit headroom they can advertise a large runnable memory budget even though Windows cannot commit another
    byte"* - the **fourth** engine with a Windows commit bug and the **first fixed upstream**, and the exact fail-open our
    runner must not have. **Ollama #19463** (2026-11-02T06:49:24Z, 0 comments): `PredictServerVRAM` over-predicts the KV
    cache **4-8x** for hybrid/recurrent models and **always bills f16 regardless of `OLLAMA_KV_CACHE_TYPE`**, so the
    `predicted > 80 % * available` pre-flight in `server/sched.go` evicted a `keep_alive: -1` runner at
    **predicted 24.9 GiB against available 22.5 GiB** while the load log showed KV **8,704 MiB** + recurrent **748 MiB**.
  - **llama.cpp #31274 IS SMALLER THAN ITS OWN HEADLINE, BY ITS AUTHOR'S OWN CORRECTION**: the PR body's **4,039 MiB /
    9,831 MiB** host-memory savings are *"largely due to scheduler-sizing commit; if we isolate to just calloc, the savings
    are smaller"* - **81.9 MiB (DFlash2) and 213.0 MiB (MTP-7) of peak working set on RTX 5090 / Windows**, 50.2 / 168.6
    MiB RssAnon on Linux, *"allocator/OS dependent"*. Recorded so nobody quotes the 9,831 MiB.
  - **IMAGE TRACK: ComfyUI's dynamic VRAM was silently disabling native FP8 on sm_120, and the fix merged four hours before
    this scan.** **#16551** closed 2026-11-02T04:02:18Z by **#16941** (merged 04:02:17Z): `fp8_e4m3fn_fast` fell back to
    bf16 compute under dynamic VRAM, **1.07 vs 1.72 it/s** on Flux dev at 1024²/20 steps on an **RTX 5070 Ti 16 GB**,
    runs **interleaved**, one fresh server each, first image excluded. The related freeze report **#16946** is
    **Windows 11 build 26300 + RTX 3060 12 GB**: full-PC freezes at the **text-encoder offload** step, fixed for one
    commenter across ~1,400 prompts by keeping the encoder **fully on one device**.
  - **ARXIV ADVANCED for the first time since 2026-10-30: 86 new cs.CL (707 total) and 198 new cs.LG (1,431 total), dateline
    Mon, 2 Nov 2026.** Three read: **2610.41177 TraceSpec** - *"aggregate acceptance can rise with context length while
    declining within matched late browsing actions"*, on 10,000 training / 2,500 test agent states, which is the formal
    statement of why our **+31.2 % per token** MTP row hides a **~33 % acceptance on free-form code**; **2610.41366** -
    renormalizing survivors' gates in training-free MoE pruning *"costs 0.8-8.5 points and reverses whether rerouting beats
    MoNE"*, i.e. a routing change that keeps the same experts is not quality-neutral; **2610.41420 SparseGDN** - a prefill
    cost decomposition for **Gated Delta Networks**, the hybrid layer family both Strata's KV accounting and Ollama's 4-8x
    mis-prediction treat specially.
  - **PACKS: the Coder pack our notes pin was RE-PUBLISHED MID-WINDOW AND IS CURRENTLY INCOMPLETE.**
    `ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-Coder-GGUF` has `createdAt` reset to **2026-11-02T13:52:10Z**, sha
    **`0b1d5da5`**, 14 files, 183.69 GB listed - and **shard 1 of 6 is 6 MB** with **shard 6 absent**, so a re-stage today
    fetches a broken set and our pinned revision (`5348543e`; `bba88856f8c3` since 2026-10-19) is not retrievable from
    this repo. The other five tracked packs are unchanged by revision and last-modified (Qwen3.6 `7878dc9a` 2026-10-19,
    Qwen3.8-Flash-Next `91fb0035` 2026-10-21, ISTA DSV4.1 `65d53bc8`, Flint `468307a1`, Kolibri APEX `0fd62efa`).
    `lavendercomputing/Clover-35B-A3B-Preview-GSQ-RCO-GGUF` (2026-11-02T14:27:59Z) is **one file, `.gitattributes`** - an
    empty placeholder, logged so it cannot become a fact.
  - **PLATFORM HEALTH.** [GH] all five answered. **[REL]** **zero** new releases: Strata **v0.2.9** with **0 commits on
    `main`** against **153** updated items, Ollama **v0.40.13** with **no `v0.40.14`**, ComfyUI newest published
    **v0.43.0** with **`v0.43.1` and `v0.43.2` both still 404** (day 5 and 6), Colibri **v2.1.0** with **22 PRs merged**,
    llama.cpp **v0.8.0** unchanged with rolling tags to **b12040** and **26 commits / 26 PRs merged**. **[HFR]** the
    Coder move above; five of six unchanged. **[ARX]** advanced, 86 + 198. **[YT]** reachable; 4 searches enumerated 39
    videos, **two** dated 2026-11-02; the one mined (SkildCore, 324 s, `Mz-pmUN30Yw`, captions 43,715 B) gives the
    **one-hit-waste** mechanism for LRU and repeats the **10 %-of-expert-size** sizing rule that our ladder contradicts at
    **24-31 %**, plus a **~1.5-tokens-of-slack** figure for segmented policies and the confirmation that the ramped
    protected share **closed unmerged while v0.8.0 shipped the straight 50/50 cache**. **[RD] 403 on both endpoints -
    eighth failure in nine days, fifth consecutive**; one item seen only as search snippets, recorded unread and not
    citable (`u/zyxciss`, Qwen3.8-Flash-Next at **22 tok/s on an RTX 3060 12GB + 16GB RAM**, 100 % bit-exact claim).
    **[HN]** 1,892 stories in ~36 h, 6 keyword matches, **none on axis**.
  - **Shortlist, cheapest first**: (1) make the **routing state** a declaration field read back from the log (#5000, an
    edit); (2) **downgrade the version-regression claim** and precondition the arm on an untimed warm-up (#4826 + #4996, an
    edit); (3) put the **Windows updater failure and the `engine.pinned` path** into the bump's prerequisites (#4994, an
    edit that gates the download); (4) add the **#30257 MTP+mmproj abort** to the load check for any staged build (#30698,
    one grep plus one start); (5) the **route-prior KL arm** at `prior=0` vs `1.5`, n>=2 starts - `+24 %` decode against
    `+22.9 %` perplexity is now a real disagreement, and it needs an engine **>= 0.1.52** we do not have, so it rides
    behind 3 (gated); (6) record that `--moe-cache-cpu-share` is blocked behind #29510 and succeeded by #31286 (an edit);
    (7) re-measure one image arm with `--disable-dynamic-vram` after #16941 (image track, ~15 min). **Gated on Kevin**: the
    candidate tests; any Strata bump (target unchanged: app **0.2.9** / engine **0.1.55** / Control **0.1.55**, now
    carrying the decode-regression **retraction** and the Windows updater prerequisite); a llama.cpp download at any tag
    past **b11480** (best named **>= b12040**, and see item 4 before loading it); the **DeepSeek IQ2_XXS download**; the
    display-to-iGPU cable change; the TTQ 35B-A3B pack; the **Colibri v2.1.0** probe; and the **Clover / Groot** task
    checks. Nothing scheduled.

- **2026-11-01, resident above 8 GiB: the lever steepens to +15.8 tok/s per GiB, nothing clamps at 16, and the lend
  region is unfixable on this box.** `RESIDENT-ABOVE-8-2026-11-01.md`, 13 clean arms, engine **0.1.47**, pack `q2_0`,
  `--prefill 2048 --reserve 900 --cache 1500`, 19,769-token prompt, one process per arm. Gates at start: free physical
  37.3-44.5 GiB, commit free 34.3-35.3 GiB, VRAM 9,876-10,932 MiB free, ComfyUI idle. The old ladders stopped at 8 GiB
  because commit could not honour more, not because 8 was an optimum.
  - **The curve, prefill tok/s (grants identical to declarations at every rung, `resident_pinned: true` throughout):**
    2 GiB **578.0** (n=5), 4 **600.4** (5), 6 **622.6** (5), 8 **646.5** (7), 10 **683.2** (2), 12 **692.8** (2),
    14 **733.1** (2), 16 **779.2** (2). **2 -> 8 fits +11.39 per GiB at R^2 = 1.000** (segments +11.2/+11.1/+11.3, which
    reproduces the 10-31 file's +11.2 on an independent night); **8 -> 16 fits +15.77 per GiB at R^2 = 0.963**. **16 GiB is
    +20.5 % over 8 and +34.8 % over 2** on the same prompt and flags.
  - **REVISION 08:44, by an n=5 run at 8/12/16 GiB (4 clean arms per rung; three contended arms and one unflagged
    outlier excluded): prefill reads 659.1 / 727.3 / 815.6 tok/s, so 8 -> 16 is +19.6 tok/s per GiB and +23.8 %, and the
    n=5 single-run slope supersedes the pooled +15.8.** Batch offset at the upper rungs is real - 16 GiB read 779.2 at
    07:50 and 815.6 at 08:35 (+4.7 %), 12 GiB +5.0 %, 8 GiB +1.9 % - which is why a slope is taken inside a run and
    never by subtracting across batches.
  - **The rule this changes: a prefill number now carries `resident=`, `prefill=`, `cache=` and `reserve=` or it is not
    comparable** - the undeclared rung is worth up to a fifth of the number, which is the same defect as a decode rate
    without a numerator. Two arms are excluded and named: `q12-r1` lost its expert cache (**220 of 1500** slots, void by
    the declared-cache rule) and `q12-r2` decoded **16.8 tok/s** on a contended card; the 12 GiB row is the clean re-run.
  - **No pinning ceiling at 16 GiB**, so **#4860's ~23 GiB per-allocation limit is still untested** rather than confirmed.
    24 GiB needs **42.35 GiB** free commit; the box peaks at 35.3, so the reachable ceiling is **17.0 GiB**. Raising the
    page file would change that and is a system change - **gated on Kevin**.
  - **DECODE MOVES WITH THE RUNG AFTER ALL; THE EARLIER "DECODE DOES NOT TRAVEL" READING WAS AN n=2 ARTIFACT.** Same
    rung, same flags: 8 GiB read **72.5** at 01:07 and **61.6** at 07:38 while prefill moved +0.6 %, which looked like a
    day offset; at n=4-5 inside one run decode reads **68.4 at 8 GiB and 80.1 at 16 GiB** (+11.7, Welch t = 2.58) with a
    **28 % spread inside a single rung** (58.3-75.0). **Correction: it is variance, not a day offset.** Decode is quotable
    per rung with n>=5 and an sd, never across batches, and no per-GiB decode coefficient is justified by this evidence.
  - **The lend region is 0 of 790 in RAM at every rung 2-16, and the engine says why: "0.00 GiB of the budget's
    remaining".** The ranked set is **24,576 pairs** and eats whatever is declared, so the lend region never sees a
    remainder - and the two fixes the engine names are both closed here: a bigger `--resident-budget-gib` is out of
    commit reach, and **a smaller `--prefill` was tested and fails** (`--prefill 1024` lends **498** slots, still 0 in
    RAM, and costs **-23.4 %** prefill: 494.9 against 646.5). `--prefill 4096` is refused at this cache and resident
    (*"prompt chunk 4096 -> 2048 tokens so its buffers fit in every expert cache"*), reproducing the 10-31 clamp. **Why coverage is out of reach, in arithmetic rather than adjectives:** 790 lend slots weigh 1.02 GiB, so a
    ranked slot is ~1.32 MiB and the **24,576 ranked pairs alone need ~31.7 GiB** of resident; ranked plus lend is
    ~**32.8 GiB**, which the gate prices at **51.1 GiB free commit - 14.5 GiB beyond this box's 36.65 GiB peak**. Our
    prefill numbers therefore carry a **100 %-uncovered lend region**, which cancels in the rung comparison and does not
    cancel in any cross-source one.
  - **Instrument defect found, fixed and verified the same day:** `chunk_ladder.py` named the engine log on the **arm
    label**, not the evidence directory, so two runs both using `q8-r1` overwrote one log. The name now carries a per-run
    tag - `chunk-<tag>-<label>-a<attempt>.log`, with the config file renamed to match - and the tag defaults to
    `--armdir`'s parent directory name, so any run keeping its arms in its own directory is distinct **by construction**;
    `--logtag` overrides it. **Verified** by running the same arm (`q8-r1`, 8 GiB, prefill 2048) into two directories:
    `chunk-logfix-verify-a-20261101-q8-r1-a1.log` (11,394 B) and `chunk-logfix-verify-b-20261101-q8-r1-a1.log`
    (11,541 B) both exist and each arm JSON points at its own. The untagged `chunk-q8-r1-a1.log` from the 08:15 run is
    left in place and no new run can overwrite it. `--forensics` still globs `chunk-*.log` and still keys rows by name, so
    it reads the new names unchanged.
    **Two more checks on the same day, both passed:** the **retry path** still separates attempts - one arm forced to
    void above (`prefill=4096` clamps) with `--max-retries 1` wrote `chunk-retrycheck-20261101-rt1-a1.log` (12,140 B) and
    `...-a2.log` (11,483 B), both present, both recorded VOID for the clamp, so the attempt counter and the tag do not
    compete. And **forensics spans both naming eras**: over all **113** logs on disk (109 untagged, 4 tagged) the table
    returned **113 rows, none missing, none extra**.
  - **Instrument defect found while checking the above, and fixed:** `--forensics-json` only understood the older result
    shape (`rows` with a nested `long`), so **no arm file could be joined** and the prefill/decode columns stayed empty
    for every modern run - the flag's whole purpose ("this is how a past arm is proved") was unreachable. It now reads
    `rows`, `arms`, or a single top-level record, and prefers `long` over `prompt_tps`/`decode_tps`. **Verified** on three
    files across both eras: `chunk-logfix-verify-a-20261101-q8-r1-a1.log` **666.8 / 74.0**, the untagged
    `chunk-pauto-r1536-res16-a1.log` **627.1 / 90.6**, and `chunk-q16-r1-a1.log` **805.5 / 77.3**, the last matching the
    n=5 arm recorded earlier the same morning.

- **2026-11-01, SECOND scan (early, 31-minute window): a prefill knob that cannot fire under `--parallel`, KVA
  hard-disabled in exactly the mode serving uses, and llama.cpp's multi-seq KV PR still breaks shared prompts.**
  `NEWS-2026-11-01a.md`, written against `NEWS-2026-11-01.md` (which the 06:30 task closed at **14:35:16Z**), window
  **2026-11-01T14:36Z -> 15:07Z** (0.5 h), run early on Kevin's instruction. Reading only - nothing downloaded,
  installed, built or run, no engine started, no inference, no benchmark, **WSL not started** (so no YouTube query, and
  the omission is recorded as one), `ai_bench` untouched.
  - **CORRECTION TO THIS MORNING'S OWN FILE, not to a vendor.** `NEWS-2026-11-01.md` line 3 says it was *"read on
    2026-11-01 between 14:30Z and 16:10Z"*; the file was written **14:35:16Z** and the run logged
    `daily news scan exit 0` at **14:36:27Z**, so the true read interval is **14:30Z -> 14:35Z** and `16:10Z` is
    impossible. This morning's entry here states the window correctly (2026-10-31T14:30Z -> 2026-11-01T14:30Z) and no
    claim inside that file depends on the extra 100 minutes, but the header sentence is wrong. **Rule: the header's read
    interval comes from the start and exit lines in `%TEMP%\daily-news-scan.log`**, not from an estimate.
  - **THE INERT-KNOB CLASS, THIS TIME ON THE PROMPT PATH.** Strata **#4929** (2026-11-01T14:55:19Z, open, no maintainer
    reply): **`STRATA_PREFILL_HELPER_SOURCE` is gated on `o.batch <= 0`, so it never engages with `--parallel N`**, and it
    halves prompt TTFT when it does. Four-card box, every prompt paying **~7.4 s to first token regardless of length**
    (524 tokens 7.4 s, 8,012 in 22.4 s, 34,300 in 110 s) while decode holds **55-60 tok/s at a 100 % expert-cache hit
    rate**; the log says *"the prompt path borrows 1277 CUDA0 cache slots (3.73 GiB)"*, *"only 0 of their experts fit in
    RAM ... prompts can read ~3x slower than with `--prefill auto`"*, and the planner prices it at *"about 271.2 GB read
    from the drive per 32768-token prompt (4 chunks); no option does better (the set cannot fit: fewest passes win)"*.
    **Applies here as a shape, not as a denial:** 12 GB VRAM and **63.46 GiB RAM** cannot hold a 63.2 GiB expert set once
    the OS and file-cache headroom are paid, so the SSD path is our
    normal case - but a budget *lent* to the prompt path stops being available to the path ranked for it, which is the
    same tax our reserve sweep priced on 2026-10-31. Testable here in one serve-mode arm, no download.
  - **KVA IS OFF IN EXACTLY THE MODE SERVING USES, AND THE PATCHED NUMBERS CARRY THE RULE.** Strata **#4927** (created
    2026-11-01T14:30:25Z, six minutes before this window opened): `else if (o.batch > 0) ke.blocked = "batch slots
    (--batch)";` - with `parallel: 2` KVA never runs. On one **RTX 5090 Laptop 24 GB**, Qwen3.8-Flash-Next IQ3_S, 200K:
    **70K/190K TTFT 22.5 s -> 19.1 s (~+15 %)**, prompt **3,134 -> 3,568 tok/s**, **solo and batch tokens identical**, and
    app-side gates on engine 0.1.55 **PASS** (Agentic 0.992, refusal 0/48, KV 100/150/180/190K) - at the cost of the
    second slot (concurrent 25K request **18.35 s -> 37.1 s**), which **#4930** exists to fix and has not measured yet.
    **The figure that governs us is the fidelity row, not the speed row:** *"approximated 32768 of 38914 positions in 1
    of 2 chunks"*. Our metric is a **92/93-letter** near-tie check, which is what a 1.6 K-position approximation can flip,
    so any KVA arm carries the letters metric and not just tok/s. Fork-only binary, no release: **not scheduled**.
  - **`-kvu` FOR MULTI-SEQ IS ON HOLD, ON THE MAINTAINER'S OWN READING.** llama.cpp **#29510** (20 comments, updated
    14:54:21Z): author *"The latest commit has a bug for shared sequences, ie shared prompts are broken"* (03:13:50Z),
    SWA out-of-window cells still in kv-rows with Gemma **~20 % worse**, `ggerganov` at 06:21:33Z *"I completely
    overlooked those ... we likely have to rework the `llama_kv_cells` to be better suited for the KV rows
    construction"*, and the author's fix is an unprototyped `cells_of_seq[s]` bitset (14:54:21Z). Shared prefixes are
    ours to use, so this is a **correctness hold**, recorded so nobody re-litigates it next week.
  - **TWO DECLINES WITH VENDOR-AUTHORED REASONS.** **#4856** `STRATA_SPEC_PCUM` (PR, updated 15:05:04Z): the draft-window
    product rule is **+1.5 % HIP decode when sampling, byte-identical greedy**, and **4-6 % slower at 33 K and 110 K** on
    P100 - the reporter's own words are *"the gain is small or negative, because this model's verify cost hardly grows
    with depth"*. **#31079** (Vulkan NVFP4, 128-entry `ue4m3_fp32_lut` indexed by a raw scale byte, so **>= 0x80 reads past
    shared memory**): llama.cpp's own quantizer never sets bit 7, and the author's backend survey puts **Blackwell native
    in the "undefined" branch** - so any future NVFP4 arm from an unfamiliar publisher needs a row-data validation pass
    first. Zero work until such a file is proposed.
  - **WHAT DID NOT MOVE, and that is the finding.** **No release, no merge, no new build**: Strata still **v0.2.9**
    (2026-10-31T08:02:32Z), llama.cpp still **b12032** (09:00:59Z) with **master's head at `dde879bc` 06:46:43Z**, Ollama
    **0** updates, Strata `main` **0** commits and the repo object still `pushed_at` **2026-10-31T07:39:18Z**. **Strata
    #4860 - this morning's WDDM headline - was not updated**, so our **~31.7 GiB `[INFERENCE]`** in
    `WDDM-SHARED-SEGMENT-2026-10-22.md` is **still uncorrected**, and that edit remains the cheapest item on the board.
    **#4826/#4841** got no comment either: the `--kv-resident` A/B still has not been run by anyone.
  - **Shortlist, cheapest first:** (1) edit the WDDM note (20 minutes, unchanged); (2) hold `-kvu` for multi-seq and say
    why; (3) decline `STRATA_SPEC_PCUM` with its own numbers; (4) one serve-mode arm at `--parallel 1`/`2` with
    `STRATA_PREFILL_HELPER_SOURCE` on/off reading the lend lines back - the only item here testable on 12 GB; (5) an
    NVFP4 row-data rule before any such arm; (6) no KVA scheduling until #4930 has numbers; (7) an idle-server check on
    any AMD arm, since #3770 now has a **second reporter** (`herosea`, 14:55:04Z). **Nothing in this window is gated on
    Kevin**; the candidate tests and any Strata bump are unchanged.

- **2026-11-01, daily scan: the WDDM ceiling we have quoted since 2026-10-22 is the wrong rule, three cards report a
  0.1.54/0.1.55 decode regression, and llama.cpp wrote batch invariance down as a kernel contract.**
  `NEWS-2026-11-01.md`, written against `NEWS-2026-10-31.md`, window **2026-10-31T14:30Z -> 2026-11-01T14:30Z** (24.0 h).
  Reading only - nothing downloaded, installed, built or run, no engine started, no inference, no benchmark, **`ai_bench`
  untouched**. WSL started once for `yt-dlp` (four searches, sixteen metadata calls, one caption fetch that **succeeded**)
  and shut down again, verified.
  - **THE "WINDOWS PINS AT 50 % OF RAM" FOLKLORE IS A PER-ALLOCATION CEILING INSIDE A BIGGER POOL, AND WE HAVE BEEN
    CARRYING THE WRONG NUMBER.** Strata **#4860** (2026-10-31T22:31:46Z, unmerged, measured on an RTX 3090 Ti + 3090,
    64 GiB RAM, Win11, CUDA 13): *"A single pinned allocation caps at ~23 GiB regardless of free RAM or pool ... one-shot
    `cudaHostAlloc` and `cudaHostRegister` succeed at 23 GiB and fail at 24 GiB with 58 GiB RAM free - while cumulative
    1-GiB pins reach 45.0 GiB (46.0 fails), exactly the `IDXGIAdapter3` NON_LOCAL budget (47268 MiB, one global pool
    shared by all adapters incl. desktop D3D charges). The folklore '50 % of RAM' is this per-allocation ceiling, not a
    pool rule."* Our `WDDM-SHARED-SEGMENT-2026-10-22.md` derives **~31.7 GiB `[INFERENCE]`** from ComfyUI **#17416**'s
    *"Windows cap = 50 % of RAM = 32.6 GB"*, so on this evidence our figure is **the right order for one allocation and
    ~14 GiB too low as a pool**. Two further facts from the same PR: stock 0.1.55 at a **23.24 GiB** complement logs
    **`page-locking refused (out of memory); trying pageable memory`** and silently stages on the CPU with **~22 GiB of
    pool still free** (the same silent class as #4808 and #4879, third this month), and the pin modes differ in copy rate -
    **6.25 GB/s H2D registered against 4.29 GB/s `Mapped|Portable`** (*"measured 2026-10-24"*) - with **4/4 byte-identical**
    output for the env switch on the same binary. **This is the cheapest correction in the file: an edit to our note, not
    an experiment.** Not claimed: the patch is unmerged, and its own limits say a >23 GiB end-to-end load and
    Linux/HIP/SYCL were **not** run.
  - **THREE CARDS, ONE STORY: 0.1.54/0.1.55 DECODE FAR SLOWER THAN 0.1.52, AND ONE OF THEM IS OUR CARD.** **#4826**
    (2026-10-31T17:37Z, **15 comments, no maintainer reply**): RTX 5070 11.9 GiB, Qwen3.8-Flash-Next **IQ3_XXS**, context
    204,800, MTP drafting, same script both arms - **0.1.54 wall 17.49 s against 0.1.55 21.46 s (-22.7 %)**, per-prompt
    decode 120.1-145.1 tok/s at acceptance 0.62-0.84. **#4841** (RTX 3090, 128 GB, UD-Q4_K_XL, 4,445 experts / 13.0 GB in
    VRAM): *"reduced tokens/s from about 80 to 60"*. A commenter on an **RTX 3070 8 GB**: **30 tok/s on 0.1.52 against
    8-10 on 0.1.54/0.1.55**, and **`STRATA_ROUTE_PRIOR=1.5` does not recover it** (*"makes no difference in decode
    speed"*) - so 0.2.8's revert is not the whole explanation. **The mechanism our own instrument has already priced** is
    the next comment from the same reporter: **`--kv-resident 32768` *"was enabled by default in 0.1.52, and 0.1.53; now a
    flag ... without this ... my vram expert cache is cut in half or worse"*** - and **q1** (2026-10-20) measured that
    exact flag at **7.2 tok/s base against 69.1 and 83.0**, letters **92/93 in all four arms**. `[INFERENCE]` a default
    that flipped from resident to streaming KV reproduces the shape exactly, and **nobody in the thread ran that A/B on one
    binary**. Under the lab's noise rule this is enough to **change the bump's declaration** (a decode-regression arm
    against 0.1.52 plus `--kv-resident` declared rather than inherited) and **not** enough to name a version as slower.
    Also verified in the thread: **`setup` re-downloads the current engine, so an old engine is restored by replacing
    `engine/` from the matching release tag's asset**, not by pointing setup at an old app.
  - **THE ROUTE PRIOR'S COST NOW HAS A TASK-LEVEL MEASUREMENT, WHICH IS WHAT 2610.37126 DEMANDED.** #4841's thread
    (2026-11-01T12:31Z), Qwen3.8FN IQ3_S, defaults vs `STRATA_ROUTE_PRIOR=1.5`: **IFEvalCode 20.0 -> 16.7 % (-3.3)**,
    **AIME 2026 76.7 -> 66.7 % (-10.0)**, **IFeval 81.3 -> 78.7 % (-2.6)**, speed **72.3 -> 104.6 tok/s (+45 %)**. We hold
    only the quality half as teacher-forced perplexity (**+22.9 %** at prior 1.5, 2026-10-28) and the standing rule that
    perplexity must never be quoted alone. This **strengthens the 0.2.8 revert from a third direction**.
  - **llama.cpp #31504 STATES BATCH INVARIANCE AS A KERNEL CONTRACT, AND IT NAMES OUR OLD ARTIFACTS.** (2026-11-01T13:56Z,
    3 commits, AI-assisted with disclosure.) The definition, from the **#25618** umbrella: *"a kernel scoring M>1 rows at
    once must be bitwise identical to the serial result, because even one ULP of drift flips near-tie greedy picks and
    breaks draft acceptance."* The diagnosis: *"Same prompt at different `-ub` values currently gives different output.
    Anything scoring multiple tokens in one forward pass disagrees with sequential decoding - **batched server requests,
    prefix-cache hit-vs-miss, and speculative verify steps**."* Verified: **ub1 vs ub512 bitwise-identical logits over 140
    positions at every ub in {1,2,3,4,5,7,8,9,15,16,17,512}**, **MTP 2-row verify position-1 delta +0.25 -> 0.0**,
    pp8192/tg128 within noise. Declared remainder: **past generated position 196 in 4 of 8 battery prompts**, and the tiled
    K-quant path at `n_ubatch >= 8` declined via `GGML_CPU_TILED_MM` rather than repaired. **Three of our artifacts get a
    mechanism**: the 2026-10-20 **prefill artifact** (first request ~99 tok/s, second 50-60 because it hits the prompt
    cache) is a *cache-hit-vs-miss output* difference and not only a timing one; the **2026-10-08 MTP row** sits on the
    verify path whose 2-row delta this drives to zero; and the **`-b 512 -ub 512`** Kolibri load fix was a ubatch change,
    i.e. the variable this makes numerically inert. Nothing recorded is invalidated (all rows predate the patch on
    b11480/b11461/b10883), and the declaration template gains **the ubatch a row decoded at**.
  - **A LOCALLY COMPILED ENGINE CAN BE SILENTLY WRONG ON sm_120 WHERE THE PREBUILT IS CLEAN - AND THE SMOKE TEST DOES NOT
    SEE IT.** Strata **#4879** (2026-11-01T07:12Z): a source build at the v0.2.9 tag, **`sm_120` only, nvcc 13.2**, on an
    RTX 5090 Laptop 24 GB scored **0/10** on an agent tool-call markup probe (IQ3_S) and **33/70** (IQ1_M) where the
    **prebuilt 0.1.55** scored **10/10 (97/100)** and **70/70 (99/100)** - same host, GGUFs, tokenizer, profile, drafts and
    env, minutes apart; server defaults (`STRATA_GDN_TC=0`, `STRATA_GDN_CONVL2=0`, `--conversation-cache-mib 0`,
    `STRATA_DEFAULTS=026`) changed nothing. The reporter's own words on why it shipped: *"the same broken build served
    short factual prompts perfectly ... the damage only shows on tool-call-shaped prompts, which is why it survived the
    local 30-min soak + 61-task-style checks we ran at upgrade time."* A second reporter on the **same GPU with nvcc
    13.4.92** is clean (8/8, 5/5), so the field is **binary + nvcc minor**, not "local is bad". Our rows are packaged
    assets (`sm_75/86/89/120/compute_120` verified in the feed), so **nothing recorded changes**; the rule added is that a
    **tool-call workload's load check is a tool-call-shaped probe**.
  - **OLLAMA'S OPENAI ENDPOINTS WERE OVERWRITING THE MODEL'S OWN SAMPLER SETTINGS, AND #19432 MERGED THE FIX.**
    (2026-10-31T22:46:22Z, closes **#17744** and **#18690**, supersedes #17763.) `/v1` sent **temperature 1.0 / top_p 1.0**
    when a client omitted them and **0** for both penalties on `/v1/completions`, so **qwen3.6's `presence_penalty 1.5`
    became 0** and **qwen3.6 / qwen3.8 / gemma4 / nemotron-3.5 all ship `top_p 0.95` and got 1.0** (lfm3 0.1 -> 1.0,
    qwen3-coder 0.7/0.8 -> 1.0/1.0, deepseek-r1 0.6/0.95 -> 1.0/1.0). Omitted fields are now left unset. This is Strata
    **#2940**'s class in a second engine; the declaration field it adds is one line: **did the client send sampler values,
    or did the server's defaults stand in.** Our Ollama rows used the CLI `--ask` and the pin is **0.40.6**, so no
    recorded row is affected.
  - **A QUANT DEQUANT PRODUCED NaN, THE ROUTER STORED `0x7fffffff`, AND THE KERNEL FAULTED ON THAT INDEX.** Strata
    **#4825** (2026-10-31T17:22Z, gfx1151 Strix Halo, UD-IQ1_M): every prompt **>= 96 tokens** dies in `moe_sort_kernel`;
    `DS4_DUMP_S` shows `attn_x nonfinite=0` but **`qr_raw nonfinite=452977`** / `kvr_raw 183414` on a 397-token prompt,
    with `wq_a`/`wkv` at **Q6_K** going through the row-per-lane `dq_rows_kernel`; *"`route_kernel` never beats `-FLT_MAX`
    and stores `0x7fffffff` as the pick"*. `DS4_DQ_OLD=0` fixes it. A NaN that reaches a router is a **fault**, not a wrong
    answer, and no rate or floor instrument of ours would see it - the check that would is a **finite-check on an
    activation dump**, which we do not take.
  - **llama.cpp #31497 FIXES THE CACHE/DRAFT COLLISION AND PRICES THE CACHE'S USELESSNESS.** (2026-11-01T09:39Z)
    `--moe-cache-mib N` with a **dense** draft kept `moe_cache_size` in the draft params, so the draft context failed
    (*"MoE cache requires a MoE model"*) and `llama-speculative` **segfaulted on the null context** (exit **139**; exit 0
    after). Fixed by zeroing it for the draft, matching the server path. The target's own line in the after-log is the
    keeper: **`hit rate = 0.19 % at ubatch <= 8`** - engaged and useless, which is why q2c's VRAM-readback rule stands.
    Our cache arms and MTP arms never ran in one process, so nothing recorded is at risk; what closes is the question of
    whether the two knobs compose - **they do, on the target, and the draft must not inherit the cache**.
  - **[GH] SILENT-BACKEND AND CLOSED-WITH-NO-RULING, ONE LINE EACH.** **#31479** (`BUILD_SHARED_LIBS=ON` + `GGML_CUDA=ON`
    with `GGML_BACKEND_DL` OFF): CUDA is compiled, linked, mapped - *"after which it never opens `/dev/nvidia0`"* - and
    `--list-devices` shows no `CUDA0` with **no error**; the one line that appears is noise printed for every backend. The
    check belongs in any build declaration: **`--list-devices` names the backend you think you are measuring.** And
    **#30001 closed 2026-11-01T09:05:22Z with zero comments** - it is the `q8_0-q4_0` FA kernel request, and it closes
    carrying a **priced** answer: **+9.5 / +22.9 / +26.0 % decode at 4K/16K/32K** (RTX 4090) for **+0.47 MiB of binary**
    and ~+25 MiB of CUDA compute buffer. Closed is not declined; the **#31213** declaration rule is unchanged and now has
    a number attached to its exception.
  - **MERGED IN llama.cpp (12), and one is a numerics change on our family:** **#31406** *"fix rotation of attention
    tensors in layers with shared KV"* - the rotation of `attn_*` tensors must follow the **source layer's** rotation so Q
    and KV heads land on the same device; required for #31401's Gemma 4 tests, and it moves Gemma logic out of
    `llama-model.cpp`. Also merged: #31442 (hexagon DMA strides), #31431 (LFM3 tensor split), #31401 (Gemma 4 in
    `test-llama-archs`), #31338 (opencl iq3), #31076 (sycl PkgConfig), #30959 (`/v1/responses` extra_params), #30922
    (Gemma 4 image resize), #30886 (InternVL CLS order), #30831 (lfm2 conv reshape), and - decision-track adjacent -
    **#30710** `/v1/systemone` no longer returns 500 when questions **share option tokens** across slots (it caps the
    shared prefix at the first output position).
  - **COLIBRI MERGED THREE (all README/site/UI) AND ITS BEST OPEN PR IS THE LAB'S OWN RULE APPLIED BY SOMEONE ELSE.**
    **#2520** (updated 2026-11-01T13:00Z): bit-exact SSE2 int4 expert dots for pre-AVX2 CPUs. The author **rejected faster
    prototypes**: *"the faster C1/C2 candidates generated about 14 % more tokens per second on the processor and 69-72 %
    more in the hybrid scenario than E, but each failed **1,586 existing strict expert-test comparisons** and changed
    generated text."* The accepted one is exact by construction (PMADDWD integer lane sums, the reference's accumulators,
    offset correction, block order, reduction tree; `fmaf`s emulated with double products, Knuth TwoSum and **rounding to
    odd**, because *"simply calculating in double and casting back is insufficient near float midpoints"*), with dispatch
    gated on AVX2/FMA absence and **no fast-math or FMA contraction**. That **-14 % / -41 %** is the price of refusing to
    change answers, and it is the number to weigh against 0.2.9's `--no-expert-cache` price (8-10 % decode, 58 % on one
    card) if identity is ever bought here.
  - **[YT] ONE IN-WINDOW UPLOAD, CAPTIONS WORKED, AND THE VIDEO DEBUNKS ITS OWN HEADLINE.** Kai, *"Avalon Just Beat Strata
    by 47 % on AMD (9x Faster)"*, uploaded **2026-10-31**, **1,659 s**, `0F63pTS8Gt0`, captions read (`en-orig.vtt`,
    241,593 bytes). Second-hand, one presenter, and the comparison arm is **Strata 0.1.43** - fourteen releases old -
    against a **mit**-licensed llama.cpp fork, greedy, 512-token prompts, an RX 7900 XT we do not have. What it does
    supply: **[00:12:06]** the safety reserve is computed at **400 MB** (4x smaller than Strata's shipped 1,536 MiB, and
    the same lever as our reserve sweep where 900 beat 2,000 by +9.9 tok/s); **[00:11:45]** the cache is filled by
    **lending compute buffers and the un-grown KV window**; **[00:14:46]** the draft head *"cuts the vocabulary to the
    65,000 most common tokens, and **shares the main model's expert cache instead of competing with it for VRAM**"* -
    llama.cpp **#31497** from the same window, as product; **[00:21:50]** the README's **32 GB RAM** claim against an
    **89 GB** file, tested at **28 GB capped: 91.2 -> 89 tok/s** on short prompts but *"you pay for every cache miss"* at
    **19k context**; **[00:23:50]** **"if you're on Windows, Avalon simply doesn't run there yet"**; and **[00:24:17]**
    the presenter catching an **error in Avalon's own accounting** (the experts' file counted as X GB against a correct
    53). Not citable as a benchmark; recorded as a symptom and a recipe.
  - **[HFR] >= 100 GGUF repos created in seventeen hours (page cap hit), and `mudler/Kolibri-1-APEX-GGUF` MOVED REVISION
    FOR THE SECOND DAY WITH EVERY SIZE AND LFS OID IDENTICAL.** `c18261477f` -> **`0fd62efaf9`** (2026-10-31T16:18:50Z),
    11 files, **358.795 GB**, I-Micro 22.173 / I-Nano 24.414 / I-Mini 28.974 / I-Compact 36.222 / I-Quality 49.180 /
    I-Balanced 56.214 GB - all unchanged, so the pack stays **logged, not recommended** pending a task check. New and
    logged only: a third-publisher `DSV4.1 Uncensored GSQ-RCO` with an **IQ2_XXS backbone + IQ4_NL Engram** (2026-11-01T13:28Z)
    and `mudler/Huihui-LFM2-24B-A2B-abliterated-APEX-GGUF` (10:58Z). The other **seven** tracked packs unchanged by
    revision and last-modified, and **first-party `ggml-org` published nothing for the third day**.
  - **PLATFORM HEALTH.** [GH] all five answered (ComfyUI via the issues API; its search API still 422s). **[REL]** **zero**
    new releases: Strata **v0.2.9** unchanged, Ollama **v0.40.13** unchanged with **`v0.40.14` 404**, Colibri **v2.1.0**
    unchanged, llama.cpp **v0.8.0** unchanged with rolling tags to **b12032** (2026-11-01T09:00:59Z) and **12 PRs merged**;
    ComfyUI newest published is still **v0.43.0** and `releases/tags/v0.43.2` now answers **301** rather than 404 - a
    redirect, not a release. **[HFR]** >= 100 created. **[ARX] DID NOT ADVANCE for the third day** (279 cs.CL / 608 cs.LG,
    still *"Friday, 30 October 2026"*), and nothing was re-read to fill the gap. **[YT]** metadata and captions both
    answered, one in-window upload. **[RD] DOWN** - 403 on `new.json`, `api.reddit.com` and `old.reddit.com/.rss` plus a
    fourth attempt: **sixth failure in seven days, fourth consecutive**. **[HN]** 12 distinct across 8 queries (a Sunday):
    one full practitioner survey worth reading, the DRAM quote again in three more submissions.
  - **A SECOND EXTERNAL ENGINE NAME FOR OUR CARD CLASS, RECORDED AS A LEAD.** **[HN]** Jacques Mattheij, *"Local Inference
    with LLMs"* (page dated **2026-10-29**, submitted 2026-10-31T16:25Z, 3 points): named **Ninfer**, an open-source
    engine *"initially made to run Qwen 3.5 ... it squeezes every last drop of performance out of a **single NVidia 5000
    series GPU**"*, with forks for 3000/4000 series and its own **`.ninfer` artifact format that is not backwards
    compatible between versions**. No measurement, and the conversion requirement is the cost we already refused once
    with Magnitude (2026-10-17) - so a lead, not an item. The same post gives the hardware rule that matches our own data
    (*"keep your RAM at least as large as VRAM and largest model size"*) and repeats the **BAR1 / resizable >4 GB decode**
    requirement.
  - **Shortlist, cheapest first**: (1) **correct the WDDM ceiling** in `WDDM-SHARED-SEGMENT-2026-10-22.md` from a
    50 %-of-RAM pool rule to a **~23 GiB per-allocation limit inside a ~46 GiB NON_LOCAL pool**, with the
    `page-locking refused ... trying pageable memory` line and the 6.25 vs 4.29 GB/s pair (an edit; no engine); (2) **add
    `binary` + `toolchain` to every Strata row** (#4879, and the tool-call probe as the load check for a tool-call
    workload - an edit); (3) **add the ubatch to the determinism declaration** and note that pre-patch a different `-ub`
    is a different answer (#31504 - an edit); (4) **declare `--kv-resident` explicitly in any Strata A/B** and treat a
    default flip as a confound, with the manual `engine/` swap as the rollback for anything older than 0.1.54 (#4826,
    #4841 - an edit); (5) **record the route prior's task-level price** beside our perplexity row (AIME -10.0 pts for
    +45 % - an edit); (6) **add "did the client send sampler values" to `/v1` rows** (#19432 - an edit); (7) the **0.2.9
    bump keeps its gate and gains a 0.1.52 decode-regression arm plus a `--kv-resident` declaration**, and its field list
    gains **"a locally compiled engine is not a qualified build"** (gated). Nothing scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (**target unchanged: app 0.2.9 / engine 0.1.55 / Control
    0.1.55**, now carrying the decode-regression control); a llama.cpp download at any tag past **b11480** (best named
    **>= b12032**); the **DeepSeek IQ2_XXS download**; the display-to-iGPU cable change; the TTQ 35B-A3B pack; the
    **Colibri v2.1.0** probe; and the **Clover / Groot** task checks.

- **2026-10-31, second run: the resident budget is a clamp, and the run that measured it is void on the chunk, not on the
  resident.** `RESIDENT-DECLARATION-2026-10-31.md`. Read-only first: the engine prints its own clamp
  (`--resident-budget-gib 16.00 exceeds available commit (12.90 GiB minus 4 GiB headroom and a 0.25 GiB margin): 8.65
  GiB`), so **granted = engine-available commit - 4.25 GiB**, verified on **18 of 18** arms declared at 16 GiB (granted
  5.29-10.18, mean 7.75, **spread 4.89 GiB**, all clamped, all still reporting `resident_pinned: true` - *not* #4808's
  pageable failure, a smaller page-locked block). Declared 2 granted **2.00 exactly** in every arm. The process has
  already committed **10.48 GiB mean** (9.39-13.60) when the resident allocation is attempted, so a rung needs
  **declared + 14.75 GiB** free commit at start.
  - **Then 12 arms (24 starts, 3 replicates, interleaved) at `prefill=4096;reserve=900;cache=1500;resident=2/4/6/8`**
    (`ai_bench/resident-ladder-20261031.json`, `ai_bench/resident-ladder-20261031/`). Gates passed at the start
    (35.43 GiB free physical, 26.26 GiB free commit, 9,172 MiB VRAM free, ComfyUI down, WSL stopped). **All 24 arms are
    void** because the engine **granted chunk 2048 where 4096 was declared** - the phase-2 lesson (`--cache-preflight`)
    has to be applied to the chunk too, since the chunk is sized from what the smaller cache leaves.
  - **The clean pair, both rungs honoured at near-identical ambient cost** (commit free 24.87 vs 24.71 GiB): `res2`
    2.00 GiB granted -> **374.9 prompt / 12.4 decode**; `res8` 8.00 GiB -> **477.9 / 23.2**. **+27 % prompt, +87 %
    decode for 6 GiB of resident RAM**, answer text identical (`42`/`150`) in all 24 arms.
  - **Corrected twice the same day; the settled run is section 7 (2026-11-01), n=5 per rung, 20 of 20 arms honoured on
    an idle card:** **prefill 578 -> 645 tok/s (+12 %), r=+0.933, +11.2 tok/s per GiB**; **decode 62.2 -> 72.5 (+17 %),
    r=+0.763, +1.70 tok/s per GiB**; greedy text identical in 20 of 20, acceptance 20-25 with no trend, commit free
    steady at 30.93-31.62 GiB for the whole 21.9 min. The **+1.70 tok/s per GiB decode slope reproduces the 2026-10-27
    granted curve exactly** from a different design - the lab's first cross-design reproduction of a resident effect.
    Withdrawn: section 5's "+87 % decode" (clamped, cache-starved rungs) and section 6's "flat, r=-0.012" (n=1-3, res8
    resting on one low arm at 67.9). **Day-to-day offset is 12 %** - res2 decode 70.2 yesterday vs 62.2 today at
    identical flags - so only within-run slopes are quotable, never absolute tok/s across days.
  - **Reserve sweep (section 8, 2026-11-01, 9 arms, card idle, no voids): a reserve is a ~1:1 tax on the expert cache.**
    `cache=auto`, `resident=4`, reserves 900/1536/2000: cache **4.03 / 3.25 / 2.79 GiB**, prefill 646/638/634 (**+2 %** for
    1.1 GiB of reserve), decode **89.2 / 74.3 / 79.3** - so **900 MiB beats 2,000 by +9.9 tok/s (+12 % of decode)** and
    1536 is the noisy cell. Across the arms, cache vs decode **r=+0.593, +8.6 tok/s per GiB of cache**. **#4811
    reproduces from the other side**: their 3,429 -> 4,112 MiB at 1536 and 2,577 at 2,048 match our 3,328 and 2,857, so
    their "1536 restored the prompt rate" is a *lowering* of a ~2 GiB default, not a property of 1536. **A GiB of cache is
    worth ~5x a GiB of resident for decode (+8.6 vs +1.70 tok/s)**; resident is the prefill and long-prompt lever. On this card:
    spend the last GiB on cache.
  - **Contention is the design risk, not the engine:** 4 of 12 arms in the first sequential run were destroyed by the
    user's ComfyUI renders (gate refuses to start while it is busy but cannot hold the card), and the one void arm -
    8 GiB resident with a **10-slot** cache at 0 MiB VRAM free, decode cache hit rate **1.1 % (135/11883)** - scored
    648.8/55.9 against 651.8/67.9 for 1,500 slots. A ladder needs the card idle for its whole run, declared up front.
  - **Contention cost 4 of 12 arms**, and the gate cannot prevent it: it refuses to start while ComfyUI is busy but
    cannot hold the card, so three arms overlapped the user's renders and one was void with a 10-slot cache at 0 MiB VRAM
    free (decode cache hit rate **1.1 %**). A ladder needs the card **for its whole duration**, not just at each start.

  - **Commit headroom decays inside a run: 24.87 -> 13.91 GiB over 24 starts**, `wait_commit` timing out at 130 s from
    the third start; only the first two arms bound. A declared sweep needs **one process per arm** or an explicit
    re-baseline, not a longer cooldown.
  - **Next, in order:** (1) **done** - the granted chunk (2048 at cache 1500) is now declared and one process runs per
    arm (`control/resident_ladder_seq.py`, gated on ComfyUI idle + VRAM + commit); (2) a ladder or reserve sweep that
    needs the card **for its whole duration**, with Kevin's renders stopped and declared before the start, since
    contention cost 4 of 12 arms and cannot be subtracted afterwards; (3) #4811's `--vram-reserve-mib 1536` at one
    resident value; (4) the 0.2.9 / engine 0.1.55 bump (gated on Kevin). Nothing from the scan's gated list was started.

- **2026-10-31, daily scan: the vendor confirms the expert cache is what breaks greedy repeats, Colibri ships its first
  release in 25 days, and a closed-unmerged PR can still ship.** `NEWS-2026-10-31.md`, written against
  `NEWS-2026-10-30.md`, window **2026-10-30T14:30Z -> 2026-10-31T14:30Z** (24.0 h). Reading only - nothing downloaded,
  installed, built or run, no engine started, no inference, no benchmark, **`ai_bench` untouched**. WSL started once for
  `yt-dlp` (four searches, ten metadata calls, two failed caption fetches) and shut down again, verified.
  - **STRATA 0.2.9'S OWN RELEASE NOTES NAME THE CAUSE OF OUR OLDEST REPRODUCIBILITY PUZZLE, AND IT IS THE EXPERT CACHE.**
    `v0.2.9` published **2026-10-31T08:02:32Z** (app 0.2.9, Control and every engine **0.1.55**, 40 assets,
    `prerelease: false`). Under *Known problems*: *"Five identical requests can give up to 5 different answers. We traced
    this to the expert cache, which moves experts between the CPU and the GPU between requests; the two round
    differently. With `--set=--no-expert-cache=on`, the repeated requests matched in our runs ... That costs 8 % to 10 %
    of decode on four R9700 cards and 58 % on one. Adding `DS4_ASYNC_T=16` gave 20 of 20 identical answers in the one
    launch we ran."* That is the same mechanism as Maya **#644** (2026-10-29: 0 CPU-lane experts -> bit-identical
    including `--parallel 2`; 329 on the lane -> last-row logits differ 2.3-3.0) and llama.cpp **#25618**/**#31472** on
    **qwen35moe**, so **three engines now agree that a CPU-side expert lane makes greedy output non-repeatable**. Our
    2026-10-08 MTP row (+31.2 % per token, -7.3 % wall) compared **answer letters**, which is exactly the instrument that
    cannot see this - it stands as a speed-and-letters result and **cannot be quoted as a determinism result**.
  - **llama.cpp #31472 (2026-10-31T12:58Z): `draft-dflash`/`draft-dspark` break temp-0 identity on qwen35moe at 184 of
    184 drafts accepted, zero rejects, yet 8 lines differ.** Verification is already exact
    (`common_sampler_sample_and_accept_n`, `common/sampling.cpp:690`), so the divergence is verify-batch numerics or GDN
    state restore. Acceptance rises monotonically 0.382 -> 1.000 while fidelity is **non-monotonic** (identical at 0.00,
    differing at 0.30-0.90, identical at 1.00 - where no drafts are made), so it cannot be tuned around with `p_min`.
    Maintainer closed it as a duplicate of **#25618** (open since **2026-07-13**, 30 comments), whose condition is
    sharper: **a quantised target is required** (bf16 matches 4/4, `ngram-mod` matches), it is **not DSpark-only** (Gemma
    MTP fails too), and one reporter reproduced it at **RTX 5080 Laptop sm_120, b11513 with `-DGGML_CUDA_FA_QUANTS=all`,
    Qwen3.6-35B-A3B UD-Q4_K_M, `-ncmoe 21`** with a named fix branch (`Apoze` `fix/cuda-speculative-batch-invariance`,
    `626344551`) and *"the MoE model needed two more changes"*.
  - **COLIBRI `v2.1.0` PUBLISHED 2026-10-31T12:50:50Z - FIRST RELEASE SINCE v2.0.0 (2026-10-06), 387 PRs, 27 merged in the
    window, AND A WINDOWS CUDA ZIP (25,848,013 B) SO THE SECOND-ENGINE PROBE NO LONGER NEEDS A SOURCE BUILD.** *"`coli
    import` takes a GGUF where it lies and every engine runs it as published: no conversion, no second quantization, from
    IQ1_S to Q8_0, F16, BF16 and MXFP4"*; the CUDA archive is *"compute 8.0 and newer"*, so sm_120 is covered. Their own
    row for our model, on one **24 GB** card (RTX PRO 4000 Blackwell SFF, i5-13500, **62 GB RAM**): **Qwen3.6-35B-A3B
    UD-Q4_K_M - CUDA prompt 3,491 / decode 104.8 tok/s**, Vulkan 2,076 / 92.9, CPU 122.6 / 13.9; and **Qwen3.8 IQ2_XS
    68 GB with experts over RAM: CUDA 217.1 / 51.4**. Also: **KV caches float16 by default** (GLM-5.3 at 131,072 in
    11.9 GB instead of 23.9), **Qwen3.8 at 262,144 tokens decode 9.6 -> 45.7**, **`Q36_MTP=1` drafts on CUDA (99.7-104.5
    -> 115.8-120.1)**, **native GGUF block formats on CUDA for Qwen3.6/3.8 chains** (the answer to the 2026-10-18 "Q4_K
    is not named" question), and **#2509 Windows overlapped positional reads shipped** - the same change llama.cpp's
    **#26014** still has unmerged since 2026-07-22, with *"one handle per thread: 2.22x"* attached to it.
  - **A DECODE "REGRESSION" THAT WAS TWO MEASUREMENTS, AND ACCEPTANCE IS WHAT SURVIVED.** Strata **#4778**: 0.1.54
    -7..-14 % vs 0.1.52 on sm_89, four interleaved boots, ±2 % per arm. The reporter's attribution to a missing sm_89
    speed table was **refuted from the source by a third party** (`src/core/nv_defaults.cpp` branches on
    `mj == 8 && mn == 6`, plus sm_60 and sm_121; **0 hits for sm_89** in three trees; their 4090 logs carry **0**
    `sm_86 ... speed switches` lines) and **retracted on the record**. What survived: MTP accept **79-81 % -> 70-75 %**
    at fixed flags, and a triangle at 70K - accept 70-74 / 65-72 / 72-75 % giving **161.7-162.3 / 153.3 (-5.5 %) /
    163.8 (+1 %) tok/s** for 0.1.52 / 0.1.54 / 0.1.55. So **0.1.55 clears it**, and **engine build plus accepted/offered
    are joint declarations for any decode row**.
  - **THE AUTO EXPERT CACHE LEAVES HEADROOM IT DOES NOT NEED, AND A SMALLER DECLARED RESERVE BUYS A BIGGER CACHE.**
    Strata **#4781** (RTX 4000 Ada **20 GB**, Qwen3.8 IQ3_S, four fresh nonced prompts): auto -> cache **3,429 MiB**,
    20K prefill **1,139 tok/s** and *oscillating* (955/1444/840/1439); `--vram-reserve-mib 1536` -> cache **4,112 MiB**
    and **1,588 tok/s** stable; `--vram-reserve-mib 2048` -> **2,577 MiB**, 1,250. Same shape as our 2026-10-27 result
    (reserve 900 beat 2000 because it bought 3,000 slots against 2,168), on a different card and build, with a threshold
    between 3.4 and 4.1 GiB named. Two controls: **`--vram-elastic` did nothing** (1,109 tok/s, same oscillation) and
    **`GPU Adapter Memory(*)\Shared Usage` was flat** (68,066 -> 68,067 MB across a 16.2K prompt) - the negative control
    our 17.8 GiB WDDM measurement never had: the segment fills when experts live in host memory, not when a prompt is read.
  - **ON WINDOWS THE RESIDENT BUDGET IS ONE REGISTRATION, AND PAST THE DRIVER'S LIMIT IT SILENTLY BECOMES PAGEABLE.**
    Strata **#4808** (2026-10-31T12:21Z, unmerged PR, validated on Windows 11 26200): `--resident-budget-gib` is
    *"refused by `cudaHostAlloc` as one block once it passes the driver's single-allocation limit, so it falls back to
    pageable memory"*; `STRATA_PARTIAL_PIN=1` also registers one block and steps down **2 GiB at a time**, *"stopping at
    ~20 GiB of a 34.7 GiB complement, while the expert arena on the same PC pins 41 GiB in 43 slices of 1 GiB"*;
    `STRATA_PARTIAL_PIN_SLICED=1` registers **all 34.73 GiB in 35 slices**. Under WDDM `cudaHostGetDevicePointer` on a
    slice does **not** return its host address, hence per-slice device aliases. This is a candidate mechanism for the
    declared-vs-granted gap we measured (2026-10-27: `--resident-budget-gib 16` **granted 5.29-10.18 GiB**), and it is
    the first Windows item this month whose failure is silent rather than a crash.
  - **AN ENGINE BUILT FOR ONE ARCHITECTURE FAILS EVERY REQUEST ON A NEWER ONE, AND THE ERROR IS ONE WE WOULD MISREAD.**
    Strata **#4662** (closed 2026-10-31T08:26Z on the maintainer's own reproduction): *"an engine built for only one kind
    of card (yours says sm_75, the TITAN RTX) and also run on a newer one (the 3080 is sm_86) ... failed every request
    with 'unspecified launch failure'"*. 0.2.9 builds for every usable NVIDIA card and **prints one plain line at start
    when a card is not covered** - a line to grep before blaming a build. `unspecified launch failure` now has two known
    causes (this, and the shared-memory class we recorded 2026-10-11).
  - **llama.cpp #31469 (2026-10-31T12:18Z) IS OUR MEMORY SHAPE AT 10x, AS A REFERENCE PR.** `--moe-direct-io` on a
    **12 GB RTX 3060 + 16 GB RAM** box under `MemoryMax=12G`, 68 GB `qwen4exp` IQ2_XS: stock `mmap` **1.47/1.63 tok/s**
    and **208.3 MiB of disk reads per token**, against **16.29/22.03 tok/s**, **35.37 MiB/token**, **1 graph split with
    full CUDA-Graph replay**, and **576/576 identical greedy tokens** with **28,080/28,080 byte-identical router
    records**. Mechanism: per-layer VRAM slot pool, arrival-slack slot budget, host-RAM victim cache with
    `MOE_DROP_MMAP`, a `KICK`/`WAIT` doorbell that runs the shared-expert FFN between router and miss servicing, PLE row
    staging. Not a candidate: the bot flagged multi-backend + AI-written description + size, and a maintainer asked what
    it adds over `moe-cache` + `load_mode dio`.
  - **THE SLRU STORY'S SECOND HALF: the replacement is better than the four-line cap, and the effect is
    workload-dependent.** In **#31421** the ClassLRU author states **#31233** is *"only a tiny bit worse than #30848 at
    exactly 1.0x and 1.1x token worth caches, while it is better at every other cache size by an extra 5 % of cache
    hits"*, that on GLM at 1.1x *"ClassLRU wins over every other approach"*, and that on a large-document summary
    benchmark ClassLRU with 8 classes *"left every other approach in the dust"* - *"this issue may not be as universal
    not only between different models but also between different uses of the same model."* **#31233** also prints the
    unit we have never recorded: *"3 layers, iq3_s: 33 slots (3.8 %, **1.4 tokens worth**)"*. `[INFERENCE]` our 0.527 GiB
    per token converts our rungs to **0.47 / 0.95 / 1.90 / 3.79 / 7.59 / 9.96** tokens' worth, so our measured dead zone
    at **512 MiB = 0.95 tokens' worth** sits on the same knee as #31421's **1.0x** - coincidence in the unit, not a
    mechanism, because our ladder ran on **b11480 (LRU, pre-#30637)**.
  - **TWO SMALL ITEMS WITH DIRECT CONSEQUENCES FOR OUR RUNNERS.** Strata **#4798** (2026-10-31T11:24Z): the GUI serves on
    the configured port **plus one** (8079 configured, 8080 served) - and 8080 is our `STRATA_PORT`, so keep launching
    from `serve/server.py` with an explicit port. Ollama **#19418** (2026-10-30T23:37Z): on Windows 11 **26H2** (build
    26300, our build family) `GetExtendedTcpTable` returned **FIN_WAIT_1** and `GetTcpTable2` state **0** for a listener
    that answered HTTP 200 - the reporter explicitly does not claim a defect, so it is a caveat: **a listener-state check
    is not a liveness check on 26H2**, confirm with a request. Also Ollama **#19407**: the multimodal pre-flight reserves
    a **hardcoded 1 GiB** (`mmprojOffloadHeadroom`, from #16866, extended to `LLAMA_ARG_FIT_TARGET` in #16996) - 8 % of a
    12 GB card decided by a constant.
  - **A GRADED ROUTE PRIOR, PROPOSED TWICE AND NOT FASTER EITHER TIME.** Strata **#4812** (2026-10-31T13:24Z):
    `STRATA_ROUTE_BIAS=<file.strb>`, one bias per (layer, expert) from `--dump-routing` traces; unset output is
    byte-identical; KL **0.086** at cap -0.5 and **0.132** at -1 against the flat prior's **0.075 / 0.094 / 0.225**, and
    the operative line *"**At the same KL the prior is faster**"* (+26 % at 0.5 on one card). The per-layer variant
    (`STRATA_ROUTE_PRIOR_MAP`, **PR #2176**) was closed unmerged **2026-10-13** with KL **0.141 -> 0.108** when layers
    0-11 were excluded (band KL: 0-11 **0.111**, 12-23 **0.072**, 24-35 **0.069**). Combined with our +22.9 %
    perplexity at prior 1.5, the 0.2.8 revert looks correct from three directions.
  - **PACKS: 291 GGUF repos created; 7 of 8 tracked unchanged; ONE REVISION MOVE WITH IDENTICAL SIZES.**
    `mudler/Kolibri-1-APEX-GGUF` went to **`c18261477f`** (2026-10-30T21:51:37Z) with all eleven files and all totals
    unchanged (I-Micro **22.173 GB**, Nano 24.414, Mini 28.974, Compact 36.222, Quality 49.180, Balanced 56.214) - a size
    check cannot see this move. New and sized: **`mudler/Clover-35B-A3B-Preview-APEX-GGUF`** (2026-10-30T14:40:47Z,
    apache-2.0, **Compact 16.542 GB / Mini 13.470 / Nano 11.464** - a 35B-A3B about 4 GB under our 20.42 GB Q4_K_M, in a
    quant scheme we have never loaded) and **`IsValorum/Groot-19B-A3B-261023-APEX-I-MiniPlus-V2.1`** (**8.418 GB**, small
    enough to hold **every** routed expert on a 12 GB card - the control condition sec. 2.1 needs). Also logged:
    `IloveAi333` Qwen3.8 Q2_0 **66.4 GB**, and a `ZHUOZA` DeepSeek IQ1_M + **Q6 Engram** at **282.5 GB** (the format
    axis costs 51 GB over ISTA's 231.3, and shard 6 alone is 161.285 GB). **First-party `ggml-org` published nothing in
    the window** (newest creation is `spec-for-testing-GGUF`, a fixture, 2026-10-30T13:20:48Z).
  - **arXiv DID NOT ADVANCE - 279 cs.CL / 608 cs.LG, all dated 2026-10-30, 108 new cs.CL submissions, same watermark as
    yesterday.** Saturday: no announcements. Four read from the frozen batch: **2610.40287** (speculation's energy saving
    is bounded by **accepted** tokens, because *"every drafted token must be verified whether or not it is accepted"* -
    the energy form of our -7.3 % wall result); **2610.39442** (softmax routing concentrates and *"a stationary-loss
    barrier"* suppresses the non-resident experts - the theory for our +22.9 % perplexity); **2610.38277** (reduced
    precision **accelerates** delayed "time-bomb" loss spikes, and the site is the **LM head**); **2610.40541**
    (prefill-based decoding-length prediction is bounded by decoding's own stochasticity). Also **2606.24033 v2**
    (Block-GTQ: KV precision allocated per RoPE frequency block - the `k8v4` axis).
  - **PLATFORM HEALTH.** [GH] all five answered. **[REL]** **two** releases: Strata **v0.2.9** and Colibri **v2.1.0**;
    llama.cpp **v0.8.0** unchanged with rolling tags to **b12020** and **6 PRs merged**; Ollama **v0.40.13** unchanged
    and **no `v0.40.14` or rc exists**; ComfyUI **`v0.43.2` release 404 (day 2), `v0.43.1` release 404 (day 4)**, newest
    published **v0.43.0**. **[HFR]** 291 created. **[ARX]** frozen. **[YT]** metadata answered, **captions failed twice**
    (429, then "page needs to be reloaded"), one in-window upload (Code Unpacked, 2026-10-30, `wyYTC-rpp0g`) **named and
    unread** - so nothing from YouTube is shortlisted. **[RD]** 403 on all three documented endpoints, 403 on a fourth and
    **429** on a fifth - **fifth failure in six days, third consecutive**. **[HN]** **879** stories, 128 distinct across
    15 queries: a **1 GB Qwen that plays Nintendo** (270 points), a **Show HN decision-scoring server** (`spinf-serve`),
    and five separate posts of the OpenAI CEO's DRAM comment (94/26/20/17/15 points) - none on our instrument axes.
  - **Merge accounting, third form:** the API reports **0 PRs merged** on Strata while the 0.2.9 body credits
    **#4348** and **#4632**, and both read `state: closed`, `merged: false` - so **a closed-unmerged PR can still ship**,
    and "merged" is a weaker word than "credited" on that repo.
  - **Shortlist, cheapest first**: (1) **declare the expert cache a non-determinism source** in one place, with
    `--no-expert-cache` / `DS4_ASYNC_T=16` and the 8-10 % / 58 % price, and mark the 2026-10-08 MTP row as
    speed-and-letters only (an edit); (2) **add `accepted/offered` and `tokens generated` to every speculative row**
    (an edit); (3) **put the cache ladder in "tokens' worth"** and record the 1.0x datum beside our 0.95 rung (an edit);
    (4) **re-read our 21 arm JSONs for the declared-vs-granted shape with #4808 as the named cause** (read-only, but a
    **normal session** - the files are under `ai_bench`); (5) **find out whether an sm_120 card reads any auto speed
    table** (`nv_defaults.cpp` per #4778; the staged tree is under `ai_bench`, so also a normal-session item) and make
    **`--vram-reserve-mib 1536`** the first-run control from #4781; (6) **the 0.2.9 bump as a declaration** - target app
    0.2.9 / engine 0.1.55 / Control 0.1.55, packaged Windows CUDA 13 archs **sm_75/86/89/120/compute_120** verified in the
    feed today, `strata components rollback` -> 0.1.54, and the vendor's two admissions written first (**default settings
    on a 64 GB Windows PC were not tested**; **UD-Q4_K_XL on Windows Strix Halo stopped on the first request in 7 of 30
    starts**) (gated); (7) **Colibri v2.1.0 on our own pack** - no build, `coli import`, `compute 8.0 and newer`, first
    run is a *task* check (gated, 25.8 MB). Nothing scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (**target moved: app 0.2.9 / engine 0.1.55 / Control
    0.1.55**); a llama.cpp download at any tag past **b11480** (best named **b12008**, which carries both #31350 and
    #31368); the **DeepSeek IQ2_XXS download**; the display-to-iGPU cable change; the TTQ 35B-A3B pack; and now the
    **Colibri v2.1.0** probe and the **Clover-35B-A3B / Groot-19B-A3B** task checks.

- **2026-10-30, daily scan: Strata shipped 0.2.8 and switched the 12 GB routing default back off, llama.cpp's new cache
  policy collapses at the rung we measured, and our oldest error string got a named cause.** `NEWS-2026-10-30.md`,
  written against `NEWS-2026-10-29.md`, window **2026-10-29T14:30Z -> 2026-10-30T14:30Z** (24.0 h). Reading only -
  nothing downloaded, installed, built or run, no engine started, no inference, no benchmark, **`ai_bench` untouched**.
  WSL started once for `yt-dlp` (three searches, eight metadata calls, one caption fetch) and shut down again, verified.
  - **STRATA `v0.2.8` / ENGINE `0.1.54` PUBLISHED 2026-10-29T22:40:43Z, AND ITS FIRST EFFECT HERE IS THAT THE 0.2.7
    ROUTING SPEED-UP IS OFF AGAIN BY DEFAULT ON CARDS OF 12 GB OR LESS.** Vendor's words: *"It made answers faster (RTX
    3060: story +15 %, code +37 %), but your reports and our own checks tied it to repeated text in long sessions. With
    nothing set, the engine now routes exactly as 0.2.6 did."* That is the action on the measurement our **2026-10-28**
    file headlined (`STRATA_ROUTE_PRIOR` 1.5 = **+22.9 % perplexity**) and the looping-agent consequence in the 10-29
    file. **The bump target moves to app 0.2.8 / engine 0.1.54 / Control 0.1.54**, and its declaration is now the
    **absence** of a prior, with `1.5` the opt-in. Three fixes in it are our own items: **#4474** (the automatic expert
    cache now leaves the reserve you asked for - the declared-vs-granted gap), **#4518** (the conversation cache when the
    PLE table is locked; the Windows commit-limit side is explicitly **untested**), and **#4420** (a parked `--batch`
    slot keeps the shared prefix, first token **0.66 s against 3.3 s**). Rates in it are A6000 / R9700 / Arc / Radeon,
    none our card: **nothing here is a row for this box**, so the bump is justified by defaults and fixes, not throughput.
    The feed confirms the installer rule is unchanged - `engine` packages[1]/[9] carry **sm_86, sm_89, sm_120,
    compute_120**, packages[0]/[8] stop at `compute_89`, so the **Windows CUDA 13** asset is ours.
  - **llama.cpp's SLRU CACHE COLLAPSES AT EXACTLY THE SLOT COUNT OUR LADDER OCCUPIES - AND THE FIX WAS CLOSED
    UNMERGED.** **#31421** (2026-10-30T12:56Z), two builds, 200 prompts, warm cache, *"all runs generated the same
    53,284 tokens"*: at **8 slots per layer = 240 slots = one token's experts** (30 layers x top-8), SLRU gives **0.6 %
    hits / 8.8 tok/s** against LRU's **37.5 % / 12.9** - **-32 % decode** - while at 16 slots it stays 2.2 points ahead.
    First bad commit **`33d6135cb` = #30637 (b11732)**; **#30848 fixed it and was closed 2026-10-27 without merging**; a
    four-line protected cap (`min(n_slots/2, n_slots - n_expert_used * n_layers)`) restores LRU-identical counts. So the
    2026-10-28 line *"v0.8.0 is the first stable point past SLRU"* needs its second half: **past SLRU and worse at the
    low end**, and our ladder (measured on **b11480**, pre-SLRU) does not transfer to it at the rung where its knee sits.
    Same report, second finding - the inert-knob class again: with default weight **repacking**, Q4_0 CPU experts are not
    host buffers, so the cache logs `no layer has all of its experts in host memory` and **turns itself off**; the
    reporter needed **`-nr`**.
  - **`CUDA error: shared object initialization failed` HAS A NAMED CAUSE AND IT IS NOT THE ONE WE RECORDED.** Ollama
    **#17380** (updated 2026-10-29T19:40Z, 8 comments): Windows, **RTX 5070 Ti, compute capability 12.0**, ~**50 % of
    loads** fail at warmup with that error plus **`0xc0000409`**, and the failure tracks **one log line** - `CUDA_Host`
    (pinned) vs `CPU` (unpinned) for the **1,104.61 MiB** token-embedding buffer. A failed `cudaHostAlloc` **silently**
    degrades to unpinned and the first kernel launch dies with **error 303**; nothing reports the fallback even at
    `-lv 4`. Ollama forces `--no-mmap` on Windows+CUDA, so that ~1.1 GB **contiguous pinned** allocation is made fresh
    **every load**. Fixes are host-side: pagefile **~6 -> ~77 GiB**, reboot to defragment the physical pool (free RAM
    12.6 -> 20.4 GiB). **Our 2026-10-11 attribution** (`launch_fattn` shared memory, fixed with `-b 512 -ub 512`) is real
    for that build and is now **one of two** causes for the same string; `0xC0000409` recurred as Strata #1607's code on
    2026-10-27. **A signature pair is not diagnostic; the host-buffer line is.**
  - **`T=0` IS NOT REPRODUCIBLE ON TWO CONSECUTIVE BUILDS, AND THE CELL THE REPORTER DID NOT TEST IS OURS.** Strata
    **#4673** (2026-10-30T04:57Z): **4/4** prompts differ at `temperature: 0` inside one session on **0.1.52** and 4/4 on
    **0.1.54**; `seed` does nothing (`T=0.8, seed 1234` twice differs; a 16-hex-string prompt at `T=0.9, seed 999` gives
    two different strings); `enable_thinking:false` still returns ~700 tokens of `reasoning_content` at `max_tokens: 300`
    and one batch's answer field came back **empty 5/5**. Stated limits: *"**NOT tested: single-card, `--spec 0`,
    `--pipeline-windows 0`**, HIP, Metal"* - i.e. our launch configuration is the untested arm. Fourth mechanism after
    #1928 (drafter EMA), #4547 (int8/FP16 crossover re-measured per start) and Maya #644 (CPU-lane experts), and it ships
    a **30-second paste-ready reproducer** for PowerShell and bash.
  - **`--prefill auto` CANNOT EXCEED 8192 BY CONSTRUCTION.** Strata **#4683** with line numbers: `prefill_auto_max =
    8192` (`generate.cpp:706`) and the planner's search `for (int64_t c = chunk; c >= 512; c -= 256)` (`:8704`) walks
    only **down**. A **117.7K** prompt reads **108-127 s** at `auto` against **58-64 s** at `auto:32768`; at 58.6K,
    **43-46** against **30-36**. This is the missing half of our 2026-10-27 *"engine chunk beats a declared 4096 by
    +8 %"* (that was at **19,769** tokens, where auto picks 8192 > 4096, so auto wins): **the chunk optimum is a
    function of prompt length, and a rung that does not name its prompt length is unreadable.** Same report: on btrfs
    `on_rotational_disk` returns -1, so `drive_read_gbps` assumes **1.5 GB/s** where the drive measures **4.2**.
  - **THE 231 GB DEEPSEEK DECISION GOT TESTED BY SOMEONE WITH THE HARDWARE, AND OUR PACK IS THE ONLY ONE THAT LOADS.**
    llama.cpp **#31385**: `unsloth` UD-Q4_K_XL fails with `invalid ggml type 43` (FP8, merged as **#27512** at
    2026-10-29T17:14:37Z) and **outputs gibberish once rebuilt with it**; `mrfakename` Q4_K_M fails on
    `deepseek41.attention.kv_source_layers`; **`ISTA-DASLab` GSQ-RCO IQ2_XS works** on build 11997. So **"the pack loads"
    is not "the pack is right"**, and a tensor-type question is answered by a *tag*, not a version.
  - **llama.cpp: `v0.8.0` still the newest versioned release; tags to `b12008` (2026-10-30T14:06:57Z); 17 PRs merged.**
    **#31368** (merged 08:11:59Z, +128/-33) adds a guard refusing rollbacks past the snapshots the last ubatch actually
    wrote - the class #31350 exposed - and its evidence is the one to keep: on an RTX PRO 6000, **Qwen3.8-27B with
    `draft-mtp`, `draft-mtp,ngram-mod` and with 4 parallel requests all give output byte-identical to the run without
    speculative decoding**, acceptance unchanged. Compare confirms **#31350 is in b12000 (ahead 4) and b12008 (ahead 12)
    but not b11983 (behind 13)**, so the safe name for both fixes is **b12008**. **#31073** (merged 08:15:07Z, +179/-246)
    keeps the Hadamard rotation constants on the card: **tg128 71.23 -> 77.43 (+8.7 %)**, pp512 -0.54 %, **perplexity
    7.5811 +/- 0.61829 identical, two 128-token greedy completions byte-identical**, and rotation uploads **22 -> 4** -
    on a PCIe **2.0** link, so `[INFERENCE]` much smaller here; it is the same "host trips" accounting as our 2026-10-22
    copy microbench.
  - **THE NEW DEFAULTS COST 31 % PROMPT THROUGHPUT OUTSIDE THE RELEASE'S TEST SET.** Strata **#4687** (6x V100 sm_70,
    four concurrent 26K prompts): 0.2.8 defaults **197.0 s** and **88/96 GB** against `STRATA_DEFAULTS=026` **126.5 s**
    and **80/96 GB** - **-31 % prompt, +55 % wall, +8 GB of VRAM** - unchanged from 0.1.52 to 0.1.54; 0.2.7 as shipped
    read **240.7 s** against **125.8** with `026`. Not our card count, but **`STRATA_DEFAULTS=026` belongs in the bump
    declaration's first arm** so a regression is attributed to the defaults rather than to the version.
  - **COLIBRI: A 16-BYTE BUFFER SILENTLY TRUNCATES TOKEN TEXT.** **#2492** (2026-10-29T22:55Z, confirmed local fix):
    `utf8_drain()` in `c/qwen36.c` appends bytes from the whole token before draining, and `if (*bn < 16)` drops every
    byte past 16 - so Russian words containing tokens of 19-27 bytes come out with **U+FFFD**, through both `coli chat`
    and `/v1/chat/completions`, and it survives three kernel switches. Third fixed-size-buffer truncation this month
    (#31102's 260-char path, #4304's five-token reads). **Still no release since v2.0.0 (day 24)**, 7 PRs merged, and
    **0 commits on `main`** - so a commit count is not an activity measure for that repo.
  - **PACKS: all eight tracked packs unchanged, including ISTA after two moving days; 314 GGUF repos created.** Two
    candidates logged, neither recommended: **`mudler/Kolibri-1-APEX-GGUF`** (created 2026-10-30T07:35Z, apache-2.0, 11
    files, 358.79 GB) has the **first Kolibri-1 quant in the 22 GB class** - `I-Micro.gguf` **22.173 GB**, with Nano
    24.414 / Mini 28.974 / Compact 36.222 / Quality 49.18 - against our staged Q3_K_M at **37.5 GB** that has been
    blocked on the RAM floor since 2026-10-09; and **`SandLogicTechnologies/flint-GGUF`** (2026-10-30T09:38Z, 5 files)
    has **`flint-IQ3_M.gguf` 17.518 GB** where we priced Q4_K_M at 22.3 GiB, and the `> b11799` build prerequisite is
    now met at b12008. Both want a first-run **task** check, not a load check.
  - **arXiv ADVANCED to 2026-10-30: 279 cs.CL + 608 cs.LG (108 + 213 new), after yesterday's frozen 87/165.** The paper
    to keep is **2609.05881 v3 "Broken on Arrival"** (a *replacement*, dated 2026-09-05, not new): **305 eligible
    code-capable GGUF tags across 15 Ollama lines plus 22 HF files**, a 15-task screen, then all **164 HumanEval+**
    tasks - **7 official tags (2.3 %) solved at most 6**, all low-bit quants of models **<=4B**, and **five rebuilt from
    the original weights matched "tensor for tensor": none was corrupted.** So a staged pack's fitness is a *measured*
    property, not a provenance one, and the artifact can be exactly what the publisher built and still unable to do the
    task -- while the <=4B scope means it must not be quoted against our 20-35B Q4 packs. Also kept: **2610.38981**
    (spec decoding beats its own concave-MoE prediction on fine-grained models **8-512 experts, 30B-1T**, because
    verification cost carries *temporal overlap across draft tokens* - our pack is 8-of-256 active); **2610.40305**
    Rimuru (elastic expert offloading as one memory pool - our reserve-vs-slots trade stated as a systems problem);
    **2610.39931** (low-bit GDN recurrent-state quantisation **causes repetitive, over-long generation** - a
    quantisation cause for our loop class, on the hybrid linear-attention family the rollback fixes touch).
  - **[YT] ONE IN-WINDOW UPLOAD, AND BOTH ITS RULES LOSE TO OUR DATA.** SkildCore, **2026-10-29**, 273 s
    (`2b9tzSg_oIY`, second-hand, captions read): [00:03:20] *"The authors' rule of thumb is roughly **10 % of the total
    expert size**"* - **against the ~a-quarter rule recorded twice** (2026-10-27 Kai, 2026-10-29 Run Local AI) and
    **against our own ladder**: 10 % of our **16.875 GiB** is **~1,728 MiB**, and we measured **1,024 / 2,048 / 4,096
    MiB at 58.6 / 66.8 / 78.3 tok/s** and **5,376 at 82.7-83.6** - a 10 % rule would have stopped two rungs early. And
    [00:03:34] *"The cache path runs only on small batches, up to 32 tokens. Larger batches fall back to regular
    offload. On the test run, **prompt processing got slower, not faster**"* - the same conflict as 2026-10-23, now with
    the mechanism: if >32-token batches fall back, **prefill should not gain at all**, yet ours went **72 -> 93 -> 101
    tok/s** by 512 MiB on the first probe. **That is a local test, not a video claim.**
  - **PLATFORM HEALTH.** [GH] all five answered (ComfyUI's **search API returns 422** for `updated:>` queries, so its
    listing came from `/issues?since=`). **[REL]** one new release, Strata **v0.2.8**; llama.cpp **v0.8.0** unchanged;
    Ollama **v0.40.13** unchanged with its published-before-created inversion; **ComfyUI `v0.43.2` tagged, release 404 -
    and `v0.43.1` still 404 too**, so the newest published release remains v0.43.0. **[HFR]** 314 created, 8/8 tracked
    unchanged. **[ARX]** advanced, 279 + 608. **[YT]** answered, captions work, one in-window upload. **[RD]** **403 on
    all three endpoints including RSS - fourth failure in five days, second consecutive loss of the RSS path**; now a
    standing platform gap rather than a bad day. **[HN] 619 stories, 12 title matches, none on axis** - the first day
    since 2026-10-27 with no HN item at all.
  - **Correction carried in from the 2026-10-29 shortlist while this file was written:** the `STRATA_STAGE_TRIM` record
    in the 2026-10-27 entry was rewritten (trim is *ignored* on one card, not merely null) and the chunk-ladder item was
    reworded to a split-only experiment. That edit was uncommitted in this repo; it rides this commit, and its companion
    edit in `CHUNK-LADDER-AND-RESERVE-2026-10-26.md` is left staged-free because it is not a scan-owned path.
  - **Shortlist, cheapest first**: (1) **withdraw `v0.8.0` as the ladder's target and record the SLRU collapse at one
    token of slots** (an edit; the ladder must name the policy build, `-nr`, and the hit rate); (2) **add the
    `CUDA_Host`/`CPU` host-buffer line to the declaration** and re-read our 2026-10-11 load failure against #17380 (an
    edit plus a re-read); (3) **point the determinism control at #4673's untested cell - one card, `--spec 0`,
    `--pipeline-windows 0`** (two starts, script already written); (4) **move the bump declaration to 0.2.8 / 0.1.54 /
    0.1.54 with `STRATA_ROUTE_PRIOR` absent and `STRATA_DEFAULTS=026` as the first-run control** (an edit; download
    gated); (5) **make prompt length a declared axis of the chunk ladder** because auto is capped at 8192 (an edit; a
    >=100K arm rides behind 4); (6) **name the tensor type in every pack declaration**, with ISTA GSQ-RCO IQ2_XS the one
    DSV4.1 pack that loads (an edit); (7) **make the first run of any new pack a task check and keep perplexity paired**
    (a spec now - and the opening move for Kolibri APEX Micro and Flint IQ3_M). Nothing scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (**target moved: app 0.2.8 / engine 0.1.54 / Control
    0.1.54**); a llama.cpp download at any tag past **b11480** (now best named **b12008**, which carries both #31350 and
    #31368); the **DeepSeek IQ2_XXS download**; the display-to-iGPU cable change; the TTQ 35B-A3B pack; and now the
    **Kolibri-1 APEX Micro 22.173 GB** and **Flint IQ3_M 17.518 GB** packs.

- **2026-10-29, daily scan: the reserve is a paging contract, CPU-lane experts make greedy output non-repeatable, and our
  own STAGE_TRIM null had a cause printed in the log.** `NEWS-2026-10-29.md`, written against `NEWS-2026-10-28.md`,
  window **2026-10-28T14:30Z -> 2026-10-29T14:30Z** (24.0 h). Reading only - nothing downloaded, installed, built or
  run, no engine started, no inference, no benchmark, **`ai_bench` untouched**. WSL started once for `yt-dlp` (six
  metadata calls, two caption fetches) and shut down again, verified.
  - **`--vram-reserve-mib` IS A CONTRACT AGAINST WDDM PAGING, NOT A TUNING VALUE, AND THE ENGINE NEVER RE-CHECKS IT.**
    Strata **#4516** (created 2026-10-28T16:41Z, 3 comments), RTX 3080 Ti **12 GB**, Windows 11, engine **0.1.52**,
    one request body (17,155 tokens), one variable: prefill **843 tok/s at reserve 0** against **1,289 at reserve
    1024** - **+53 %**. The sweep is the useful half: **100 -> engine death, 500 -> 254 MiB landing and stalls, 758 ->
    the engine's own prescribed floor, 1024 -> 778 MiB landing and best prefill, 2048 -> ~500 slots smaller and no
    gain.** Mechanism, in the reporter's words: *"the engine sizes the expert cache once at startup ... and never
    re-checks whether the actual free VRAM stays above that contract"*; the driver then pages the cache to system RAM
    and *"the paging is invisible to CUDA applications"*. **Our 2026-10-27 result (900 beats 2000 because 2000 only
    costs slots) is reproduced on another 12 GB card with the mechanism attached**, and no recorded arm is invalidated
    - 900 and 1536 both sit above their 758 floor. Two gaps it exposes: our gate has no rule for "did free VRAM fall
    below the declared reserve mid-request", and **`--vram-elastic`** appears in no note of ours.
  - **HOST-RESIDENT EXPERTS MAKE GREEDY OUTPUT NON-REPEATABLE, WITH THE PLACEMENT HELD FIXED - THE MECHANISM WE HAVE
    BEEN MISSING SINCE 2026-10-05.** `mw00/project-maya` **#644** (2026-10-28T22:56Z), sm_120 source build, three
    passes inside one load: **0** routed experts on the CPU lane -> **bit-identical, including `--parallel 2`**; **329**
    on the CPU lane (reserve 6144) -> last-row logits **max |d| 2.3-3.0** and *"all three differ from token 0"*; 720 ->
    max |d| 3.0-3.3; and **`--cpu-threads 1` does not fix it**, with placement unchanged between passes. Same shape as
    `--parallel` failing its own `--multi-check`, which the reporter calls *"a consequence, not a batching bug"*. Our
    runs are `--cpu-moe` and arena-with-host-experts, i.e. exactly the condition - but it is another engine, so it is a
    prediction with a control, not a measurement of ours.
  - **OUR `STRATA_STAGE_TRIM=1` NULL HAD A CAUSE IN THE LOG AND WE NEVER GREPPED FOR IT.** Strata **#4603** (created
    2026-10-29T12:11Z, closed by the maintainer), **RTX 5070 12 GB + RTX 5060 Ti 16 GB**, self-built 0.1.52 at
    `CMAKE_CUDA_ARCHITECTURES=120`: on one card the engine prints
    **`--trim-stage-weights needs a layer split across GPUs (ignored)`**, and on a split with `layer_split: auto`
    **the first card is never trimmed** because it builds its arena before the split search runs
    (`generate.cpp:3845`). With a fixed K, trim is **+9.6 % decode** and **+16.9 % slots** (3,732 -> 4,361). Also
    documented: **`STRATA_ARENA_PIN_GIB` only matters on a split - a single card registers the whole arena** - and the
    engine **caps its own `cudaHostRegister` at 8 GiB under WDDM on a split** (`cudaHostRegister limited to 8 GiB by
    the engine ...`), with the driver ceiling at `RAM/2 - 8 GiB` (**~23.7 GiB `[INFERENCE]` on this box**, against the
    17.8 GiB `Shared Usage` we measured on 2026-10-22). Pinned arena 7 -> 39 GiB took decode **73.3 -> 92.9**, prefill
    **2,481 -> 2,722.7**.
  - **THE SLOT-TO-CHUNK CLAMP, ON A 5070, THIRD WITNESS:**
    `WARNING: prompt chunk 7168 tokens, not 8192: CUDA1 (RTX 5070) has 1770 expert-cache slots, and an 8192-token
    chunk borrows 1692 of them`. After trim + K=27 the card lends **2,747** and the line becomes `prompt chunk auto:
    8192 tokens` - *"which is where the prefill gain comes from."* Two more numbers from the same report that bear on
    rows we hold: **decode and prefill optima do not coincide** (K=27 vs K=25, +7.8 % decode against -4.9 % prompt),
    and **code prompts decode 13-17 % faster than prose with identical flags because the drafter lands more often**
    (drafts accepted 83.7 % against 61.8 %).
  - **WINDOWS COMMIT HEADROOM, EXHAUSTED BY AN AUTO-SIZED RAM STORE - OUR BINDING GATE IN THE WILD.** Strata **#4605**
    (2026-10-29T12:37Z): the DeepSeek auto-sizing chose a **101.3 GB** store from *"113.3 GB of RAM free after the
    GPU's weights"* and left **93,126,656 bytes of system commit** (event 2004; pagefile 4096/8192 MiB fixed-ish), with
    `strata-dsv41.exe` at **118,554,161,152 B** of commit and a helper reporting *"The paging file is too small"*.
    64 GB completed **36 requests over 1,844 s** at **7.1-7.2 tok/s** decode, commit peak 118.529 GB. **Nothing in the
    store arithmetic sees the commit limit** - the same wall as our 2026-10-22 reading (25.7 -> 0.84 GiB free commit
    while free physical read 15 GiB). A second witness names the lever: **`--ple-io direct`** (*"Loading the PLE table
    into ram was the problem"*), and our 0.2.7 notes have only priced `--ple-io ram` as a **speed** setting.
  - **NVFP4 ON sm_120 TAKES ~3.3 GiB OF VRAM OUTSIDE THE ALLOCATOR, PERMANENTLY.** NVIDIA TransformerEngine **#3765**
    (2026-10-28T14:53Z), RTX 5090 32 GB, TE 2.20.2, CUDA 13.2: the NVFP4 quantize kernel's 2D TMA load into a
    `shared::cluster` destination compiles on sm_120 to a driver syscall, which raises `cudaLimitStackSize` from 1024 to
    14,608 B and the driver reserves that per resident thread (170 SMs x 1536) - **+3.41 GiB** in a 20-line repro, and
    **nothing** with `shared::cta`. Invisible to `nvidia-smi` accounting and to `--vram-reserve-mib`. Our card is
    sm_120 and NVFP4 is already staged twice in this lab.
  - **A SILENT SPEC-DECODE CORRUPTION WAS FIXED TODAY AND IS IN NO TAG YET.** llama.cpp **#31350** (merged
    2026-10-29T09:28:04Z, +2/-1): a partly-rejected draft longer than `n_rs_seq` rolled back to *"a state that was
    never written"* since **b11632**; on master **2 of 12** code prompts came out broken, and with the fix **11 of 12**
    are byte-identical to a non-speculative run. Verified by compare API, not by release notes: **b11979/b11981/b11982
    are all behind the merge (17/15/14 commits)**, so the first tag that can carry it is **>= b11983**. Our 2026-10-08
    MTP row was on **b11461**, which predates b11632, so it stands.
  - **TWO MORE NON-DETERMINISM CHANNELS, EACH WITH A CODE PATH.** (a) Strata **#4547**: an adaptive int8/FP16
    crossover measured at every start from timings that swing **31-45 us at 64 rows**, giving crossovers of
    **32/40/40/40/41/72/149/151** rows over 11 starts, so **which expert groups take int8 differs per start and the
    greedy answer changes** (four starts: 134/145/134/129 tokens, against 151 every time on the FP16 chain) - and the
    cache that should persist it, `~/.cache/strata/i8-crossover.txt`, is written inside a `--rm` container whose home
    is not mounted. (b) **#4546**: the SYCL launcher **drops every `STRATA_*` whose value is `0`**, so the documented
    `STRATA_PREFILL_MMQ=0` runs `auto` instead and `"off"` works only by accident - eight more `=0` names are listed.
    **A declared env value is not a delivered one; the check is the engine's log line.**
  - **THE WINDOWS PIN CAP NOW HAS A SECOND NUMBER.** ComfyUI **#17416** (2026-10-28T14:48Z) states it -
    *"Windows cap = 50% of RAM = 32.6 GB"* on a 64 GB box - which agrees with our 2026-10-22 `[INFERENCE]` of ~31.7 GB
    to within 3 %, and adds that **raising `MAX_PINNED_MEMORY` makes the failure worse**: 8 -> 19 GB hostbuf took
    surviving evictions from **6 to 1**, always the same ~125 MB `registered=True` `Linear` tail.
  - **arXiv DID NOT ADVANCE - 0 new listings, watermarks still 2026-10-27** - so two uncited 10-27 papers were read, and
    one argues against yesterday's top-two shortlist item: **2610.37126** finds magnitude neuron pruning at 30 %
    **inverts** the IOI circuit (*"all 26 circuit heads remain intact, but Name Mover contributions flip sign"*,
    **17.7 % accuracy**) while **perplexity ranks it as less damaged than random head pruning (74.6 vs 140.1)** - so
    teacher-forced perplexity must be **paired with a task-level check, never quoted alone**. **2610.37375** is the
    other direction on routing machinery: untrained expert-eligibility masks buy **2x** multi-method diversity
    (37.3 vs 18.7) for **160 KiB** and *"lower correctness"*, against `STRATA_ROUTE_PRIOR`'s 23 % perplexity for speed.
  - **[HN] CARRIED THE MODEL'S OWN PAPER, SIX WEEKS OLD AND NEVER READ HERE.** arXiv **2609.19969**, published
    **2026-09-17**, submitted to HN 2026-10-28T19:00Z: DeepSeek-V4.1-Flash is **552B** with 1M contexts and a Causal
    Encoder-Decoder that activates **16B/token at decode but 8B at prefill**; **CSA2 cross-layer KV reuse plus FP4 KV**
    brings the **global KV cache (always in HBM) to 890 bytes/token, ~1/4** of DSV4-Flash, and **SWA Bounded Replay**
    takes the **persistent** KV to **~1/8**. `[INFERENCE]`: **890 B/token x 65,536 = 58.3 MB** at our 64K, against
    **45,056 B/token** for the q36 fp32 path we recorded (~51x) and int8 (~15x). So the DSV4.1 path's VRAM
    affordability is an **architecture** property, and **FP4 KV ships in the model while both our engines refuse to
    demonstrate it** (llama.cpp #31291 closed 2026-10-28 for want of benchmarks; Strata's `--kv q4_0` *"did not
    reproduce a gain"*).
  - **PACKS: 373 GGUF repos created, and ISTA moved revision for the second day with every file size identical.**
    `ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-GGUF` went **`a419d74cd2` -> `65d53bc8be`** (2026-10-28T21:27:34Z),
    **28 -> 28 files**, per-set totals unchanged (**IQ1_M 231.3 / IQ2_XXS 248.8 / IQ2_XS 265.8 GB**, shared
    110.595 GB Engram, repo total 525.76 GB) - so the download decision is unchanged and **a size check cannot see
    this pack move**. New and sized: **`unsloth/Mistral-Large-4-1T-A52B-GGUF`** (2026-10-29T11:24Z, licence other,
    **3,491.43 GB**, IQ1_S in 6 shards - a new size class, fits nothing here) and
    **`prithivMLmods/Apex-35B-V1.0-MXFP4-MoE-GGUF`** (13:32Z, **smallest quant 25.348 GB** against our 20.42 GB
    Q4_K_M, plus sec. 7.2's unmeasured reserve - logged, not recommended). The other seven tracked packs unchanged;
    `Kolibri` search: 0 moved.
  - **PLATFORM HEALTH.** [GH] all five answered plus a term search across adjacent repos; **[REL]** **Ollama
    `v0.40.13` moved** (2026-10-28T19:55:04Z, LFM3 on Linux/Windows - the completion of v0.40.12's *"coming soon"*),
    with **seventh dating trap**: `published_at` **19:55:04Z** is *earlier* than `created_at` **22:20:04Z**, the
    inverse of v0.40.12/v0.40.9, and `v0.40.13-rc0`/`-rc1` exist as **tags with no release object** - so neither
    timestamp dates a release and only the tag list still shows an rc. llama.cpp **v0.8.0 unchanged**, tags to
    **b11982**, **31 PRs merged**. Strata **v0.2.7 unchanged, 0 PRs merged** against 89 issues and 45 PRs opened.
    ComfyUI **`v0.43.1` tagged, release 404** (day 2). Colibri **no release, day 23**, but **21 PRs merged** including
    **#2418 `qwen38 CUDA chain: 2048 rows a prompt chunk, not 512`** - the third engine in three days to decide its
    default chunk was too small. **[HFR]** 373 created, 7/8 packs unchanged. **[ARX]** frozen. **[YT]** answered,
    **captions work again** (`85,937 bytes` on the first try after yesterday's bot block), no upload dated 10-28/29;
    one recipe mined - Run Local AI 2026-10-16, `piA60Nm3I7k`: cache MiB at **~a quarter of the expert tensors' bytes**
    with `--cpu-moe`, which is our **4,096 MiB = 24 %** rung. **[RD]** **403 on both JSON endpoints and the RSS now
    redirects to a login page** - third failure in four days and the first to lose the RSS path. **[HN]** 1,177
    stories, 11 title matches.
  - **Shortlist, cheapest first**: (1) **declare the reserve a contract** and add a "free VRAM fell below the declared
    reserve" field plus `--vram-elastic` to the declaration list (an edit, no engine); (2) **correct the
    `STRATA_STAGE_TRIM` record and grep our logs for `needs a layer split`** (doc edit plus a grep - **post-scan, the
    logs are under `ai_bench`**); (3) **the determinism control as a standing arm** - all experts in VRAM vs any on the
    CPU lane, greedy, three passes in one start, compare bytes (two starts, no download); (4) **pair teacher-forced
    perplexity with a task-level check** before trusting it (spec now); (5) **name the build for every llama.cpp
    speculative row, and note no tag carries #31350 yet - >= b11983** (an edit); (6) **read env switches back from the
    engine log, never the config**, and list the `=0` forms (an edit); (7) **read the DSV4.1 paper's 890 B/token and
    1/8 persistent into the declaration** for any DSV4.1 row (reading). Nothing scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (target unchanged: app **0.2.7**, engine **0.1.52**,
    Control **0.1.53**); a llama.cpp download at any tag past **b11480** (now better named **>= b11983**); the
    **DeepSeek IQ2_XXS download**; the display-to-iGPU cable change; the TTQ 35B-A3B pack.

- **2026-10-28, daily scan: Strata's new default for our card class costs 23 % perplexity, and llama.cpp finally has a
  versioned release past the cache boundary our ladder cannot cross.** `NEWS-2026-10-28.md`, written against
  `NEWS-2026-10-27.md`, window **2026-10-27T14:30Z -> 2026-10-28T14:30Z** (24.0 h). Reading only - nothing downloaded,
  installed, built or run, no engine started, no inference, no benchmark, **`ai_bench` untouched**. WSL started once for
  `yt-dlp` (four metadata searches) and shut down again, verified.
  - **`v0.2.7` SHIPPED 24 MINUTES AFTER YESTERDAY'S CUT, AND ITS HEADLINE FEATURE IS AIMED AT A 12 GB CARD.** Published
    **2026-10-27T14:54:42Z**, 40 assets, `prerelease: false`. *"NVIDIA cards with 12 GB or less answer faster - the
    router now prefers experts that are already on the card"*, **on by default for cards of 13 GiB or less**: RTX 3060
    12 GB, IQ3_XXS, five paired runs against the setting off, story **46.2 -> 53.1 tok/s (+15 %)**, code **45.7 -> 62.5
    (+37 %)**, and the vendor says plainly *"it picks a slightly different set of experts, so the wording of answers
    changes"* plus *"agent loops may finish slightly less often"* (**4.5 of 10** over 4 runs, against **5.6** over 7 with
    off, off-range 4-6). **THE BUMP TARGET IS app 0.2.7 / Qwen engine 0.1.52 / Control 0.1.53** - `0.1.53` exists only
    as a Spark engine and a Control reader, and the release says so: *"If you use Windows, Linux with an x86 processor,
    or a Mac for Qwen only, you get no new engine, no speed change and no app change."* Dating trap six: the body carries
    a `0.2.7.1` section, the tag `v0.2.7.1` exists, `releases/tags/v0.2.7.1` is **404**. `STRATA_DEFAULTS=026` /
    `DS4_DEFAULTS=026` revert every changed default in one step - the cleanest single-variable control this project has
    shipped, and a set flag still wins over it.
  - **THE COST IS MEASURED, ON ANOTHER 12 GB CARD, AND IT IS THE DAY'S FINDING.** Strata **#4402**, created
    2026-10-28T02:47Z, updated 14:18Z: **maverde73** (RTX 4070 Ti 12 GB, 62 GB RAM, official 0.1.52 sha
    `9d415609...ee16ad`, IQ3_XXS native, `--expert-cache 3102` = 3,215 effective slots in every arm, only
    `STRATA_ROUTE_PRIOR` varying) teacher-forces **8,192 positions** (3,072 code, 3,072 agent, 2,048 WikiText-2) through
    verify windows with `STRATA_LOGPOS`: perplexity **2.874 / 2.906 / 3.018 / 3.530** at prior **0 / 0.5 / 1.0 / 1.5**,
    i.e. **+1.1 % / +5.0 % / +22.9 %**; top-1 **71.68 / 71.47 / 70.72 / 67.30 %**; argmax differing on **8 / 12 / 19 %**
    of positions; speed **62.6 -> 83.3 -> ~102** at a 1K prompt and **57.9 -> 102.1 -> ~143** at 16K. *"A second 1.5 run
    was byte-identical to the first, and the off run was byte-identical across two sessions"* and the loss appears in
    all three segments - so not noise. **0.5 keeps most of the speed for ~1 % perplexity; the shipped 1.5 pays 22.9 %.**
    The same issue carries the failure mode: **4 of 1,839 agent replies looped** at contexts 50K-83K over ~2 h.
  - **OUR 414-CHECK METRIC CANNOT SEE THIS, AND THAT IS THE INSTRUMENT GAP.** It is saturated at **414/414** for both the
    reference stack and Strata (2026-10-09), so a 23 % perplexity move is invisible to it; teacher-forced log-probability
    resolved a 1 % one. **Add it to the instrument set before the bump, not after.** Colibri **#1370** carries the whole
    method in one place (identical tokens both sides - 297,054; 16 chunks of 512, first half context; paired NLL with a
    standard error: Q4_K_M **7.147** against int4 experts **7.325 / 7.388**, and the int8 trunk buys **nothing**, 7.388
    vs 7.389), and **mfethe1 (2026-10-28T02:24Z)** supplies the determinism control - Ollama 0.32.14, CPU-only, 1
    thread, greedy: **24/24 output pairs byte-identical across independent server processes**.
  - **llama.cpp `v0.8.0` PUBLISHED 2026-10-28T12:47:51Z, `prerelease: false` - the first *versioned* release containing
    50/50 SLRU (#30637).** v0.7.0 shipped before that merge and every rolling tag is `prerelease: true` by
    construction, so until today there was no stable way to name a build past the cache policy change that makes our q2
    ladder untransferable. Also in it: `no_alloc` respected in **all** memory caches, DSV4.1 Flash / Kolibri-1 / Flint /
    MiniCPM-OCR / H2O-Lightning-4B architectures, `LLAMA_DRY_MAX_SEQ_BREAKERS` (64, *"each costing `O(n_vocab)` at
    init"* - the bound for still-open #29494's multi-GB sampler allocations), and **`--model` or `-hf` is now required**.
    Newest rolling tag **b11962 (13:42:20Z)**; **25 PRs merged**, 11 issues and 54 PRs opened. **#31028 (merged tensors
    on convert) is listed as a feature**, so "was this converted with merged tensors" stays a required field - #31189's
    assert at warm-up is still the counterexample.
  - **`k8v4` WOULD SILENTLY MEASURE f16 ON llama.cpp.** **#31213** (updated 2026-10-27T16:54Z): the `q8_0-q4_0` pair is
    *"already supported, but its FlashAttention vector kernel is not compiled into the default CUDA builds"*, so the
    engine prints *"no FlashAttention vector kernel compiled for K/V types q8_0-q4_0, converting K and V to f16 instead
    (slow)"* and the memory saving evaporates. Compile-time only:
    `-DGGML_CUDA_FA_QUANTS="q4_0-q4_0;q8_0-q8_0;f16-f16;bf16-bf16;q8_0-q4_0"`. Reported on **b11901 win-cuda-13.4**.
    This closes the question our 2026-10-25 note left open (*"a quantised-KV row must name the binary's FA_QUANTS"*):
    the default Windows CUDA build does not carry the pair, and the failure is loud in the log, silent in the number.
  - **THE CHUNK'S MECHANISM GOT A SECOND WITNESS FROM THE OTHER END.** **#4039** (updated 2026-10-27T21:47Z):
    *"`--prefill auto` caps the chunk by the prompt path's buffers, which live in the cache slots it borrows"*, and two of
    them are *"sized for the whole chunk (T*K rows, ~84 KB a token), although a group's products read them and are done
    before the next group starts"*. `STRATA_PF_GROUP_SCRATCH=1` + `STRATA_PF_HC_REGION` make the auto chunk bigger with
    **bitwise-identical answers**: **+18-24 % prompt on 8 GB cards**, and on a **4070 SUPER 12 GB + 2080 Ti 22 GB** pair
    **+8.0 / +10.8 / +9.5 % at 4K / 16K / 32K** where *"chunks stayed at 8192, while borrowed buffers dropped from 3.66 to
    2.64 GiB per GPU"*. Sibling **#4335** on the q36 family: chunk 2048 -> 4096 takes 8192 cells from **840 to 1,272**
    prompt tok/s and 32768 cells from **779 to 1,372**, decode flat, experts in VRAM **79 -> 66** / **63 -> 50**. Both
    are **PRs on top of 0.2.7 and off by default**, so they ride the bump.
  - **DECLARED-VS-GRANTED, LIVE ON 0.1.52/0.1.53 - OUR GATE RULE 3 IN THE WILD.** **#4474** (2026-10-28T14:12Z, RTX 5080
    16 GB sm_120, engine 0.1.53): the engine logs *both* `expert cache auto: 7.62 GiB free, 700 MiB reserved (+218 MiB
    for the draft head) -> 2712 slots` **and** `expert cache 3514 slots, 6.72 GiB of VRAM` in one process, then sits at
    **0-264 MiB free** at request start; *"the PLE table `mlock` now fails on every start"*. Second reporter (RTX 4090
    24 GB, 0.1.52): *"Auto sizing: 6254 slots / Actual cache: 8146 slots / Expert cache: 15.51 GiB / Final free VRAM:
    760 MiB. The engine has crashed."* If 0.1.47 does the same, our rule-3 pass was a declaration artefact.
  - **THE DECODE-REGRESSION THREAD SELF-CORRECTED, AND THAT IS THE ITEM.** **#4410** claimed 0.2.7 -11.7 % on 2x 2080 Ti
    IQ3_S `--native`; a second reporter built both engines and got **+0.8 / +4.6 / +1.x %**; the original author then
    published the full distribution - **sd 5.88 and 5.75 tok/s (±6 %) on both arms**, quartiles overlapping - and
    concluded *"your 0.2.2 arm looks like the outlier"*. Independent confirmation of our own 2026-10-27 withdrawal
    (*"decode is not resolvable at this n"*). Its third comment adds a bigger config effect: **`--batch 4` routes a lone
    chat through the pipelined path and is 4x slower** for single-stream decode.
  - **ONE HN ITEM IS THE IMPORT-ONCE BUG, NOT THE BANDWIDTH.** *"Two RTX 5090 hosts sharing a KV cache over Ethernet"*
    (2026-10-27T16:09Z) drives Strata 0.2.6's own `kv_share`: replica delta **~247 MiB**, send **3.24 s at 1 GbE / 0.81 s
    at 10 GbE+Tailscale / 0.55 s direct**, warm switches **93.8 -> 96.8 %** - and **import is "about 2.8 seconds at every
    link speed"**. The bug: viiwork *"remembered that it had imported a replica, but the engine could later evict that
    conversation"*, so the return visit skipped the import; fixed in **v2.11.1** *"by asking the engine what it still
    holds before skipping"*. Same observation our `reused = 0` declaration item makes from the other side.
  - **arXiv advanced to the 2026-10-27 batch: 87 cs.CL + 165 cs.LG = 252 new listings**, watermark
    **2026-10-27T17:59:59Z**; a 24-term screen cleared **14 of 252**, the thinnest batch in a week. Kept: **2610.36950
    DCKV** (the first end-to-end trained KV-cache codec, **55x** fewer bytes than bf16 at ≤1.8 points on Qwen3.5-2B -
    relevant because our PLE packs keep KV only in the full-attention layers); **2610.37442 CRISP** (MoE on edge is
    *"dominated by expert-weight movement rather than computation"*, exploiting skewed expert combinations - the
    precomputed-routing-prior idea as a co-design); **2610.37386** (a threshold calibrated for an **18 %** channel-read
    budget *"actually reads only 12.9 %"* - declared-vs-effective, in a paper); **2610.36520** (folding attention biases
    into keys so compacted KV caches run on *standard* kernels - the same failure class as #31213).
  - **PACKS: 840 GGUF repos moved, 334 created, and the one that matters changed revision without changing weights.**
    `ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-GGUF` went **`653a9874aa` -> `a419d74cd2`** (2026-10-27T23:16:05Z),
    **25 -> 28 files**, and the three new files are the per-quant
    `tensor-allocation/...-{IQ1_M,IQ2_XS,IQ2_XXS}.rco-allocation.txt` - **expert allocation tables, i.e. a precomputed
    hot set**. Recomputed from the tree the three sets are **IQ1_M 231.3 / IQ2_XXS 248.8 / IQ2_XS 265.8 GB** (5 shards +
    the shared **110.595 GB** Engram), matching the 2026-10-25 record, so the download decision is unchanged. The other
    seven tracked packs are unchanged. New: `ggml-org/LFM3-Omni-2B-GGUF` (2026-10-28T12:25:19Z, first-party),
    `prithivMLmods/Qwen3.6-35B-A3B-NVFP4-GGUF` (2026-10-28T07:19Z, **24.189 GB** - 3.8 GB larger than our Q4_K_M and
    unmeasured, so logged not recommended), and a DeepSeek **DSpark** set with 213 downloads (DSpark is off on 12 GB
    cards and gave no gain on our host per 0.2.4).
  - **PLATFORM HEALTH, because a blocked platform and a quiet one look identical.** llama.cpp, Strata, Ollama, ComfyUI,
    Colibri, HF and arXiv all answered. **Reddit returned HTTP 403** on `/new.json`, `api.reddit.com` and the RSS, plus
    the reader proxy - second failure in three days; the one in-window thread (**r/LocalLLM `1xh1asc`**,
    2026-10-27T18:55:26Z, u/Squale279, about 0.1.52) was recovered only by **citation** inside Strata #4402 and is
    second-hand/unread. **YouTube answered for metadata but captions are now blocked** (`Sign in to confirm you're not a
    bot`) - three searches enumerated **24 videos, none dated 2026-10-27/28**, so the standing rule's "read from
    captions" half was unavailable this run. **HN: 1,000 stories, 7 keyword matches**, one on axis. Also new on
    llama.cpp: maintainers now police AI-agent comments and archived duplicate PRs (CISC, 2026-10-28T10:22Z), and two
    headline-shaped PRs (**#31291** FP4 E2M1 KV cache, **#31209** physical-cores thread count) were closed by their
    authors within hours - **"a PR exists" is weaker evidence this week than last**. ComfyUI `v0.43.1` is **tagged but
    not released**; its Windows single-GPU warning is a **driver** issue on 2+ cards and the pip "fix" only silences the
    notice. Ollama **v0.40.12** was promoted by renaming the rc0 release object in place (identical timestamp, both rc
    tags 404 as releases) - trap six again; **#19357** shows its scheduler predicting **3-4x** the real VRAM for a
    **PLE** model because CPU-mapped embeddings are charged to the GPU. Colibri still has **no release since v2.0.0**
    (day 22) and **#2443** shows `implicit_cap=8` pinning residency at **3 %** where its planner projects 100 %.
  - **Shortlist, cheapest first**: (1) **write the bump's declaration first - `STRATA_ROUTE_PRIOR` explicit, and name app
    0.2.7 / engine 0.1.52 / Control 0.1.53** (minutes, no engine); (2) **add teacher-forced perplexity to the instrument
    set** (spec now, run later - the 414-check metric is blind at 414/414); (3) **re-check our 21 arm JSONs for the
    auto-slot-vs-granted shape** (#4474) - minutes, read-only, but **only after the scan**, since the files are under
    `ai_bench`; (4) **the `--moe-cache-cpu-share` auto sweep (#31286) on a build >= v0.8.0** - both PRs are now
    recommended for review and the auto value is *"on par with manually tuning"* on a 35B-A3B at 8 GB (one gated
    download); (5) **the #4039 chunk-buffer A/B** - bitwise, so no quality confound, two starts, rides behind 4; (6)
    **declare `GGML_CUDA_FA_QUANTS` before any `k8v4` row** (an edit, no engine); (7) **the two-conversation cache
    check**, now with the *import-once* mode named (one engine, two requests, ~10 min). Nothing scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (**target moved: 0.2.7 / engine 0.1.52 / Control 0.1.53**);
    a llama.cpp download at any tag past **b11480** (now preferably **>= v0.8.0**, which is the first stable point past
    SLRU); the **DeepSeek IQ2_XXS download**; the display-to-iGPU cable change; the TTQ 35B-A3B pack.

- **2026-10-27, the re-run landed: 21 arms, 0 void, and the 10-26 spread was the RAM state.** GPU held under the
  coordinator's handoff (image track done), one engine at a time, staged **0.1.47** + **q2_0**, the same 19,769-token
  prompt, seed 1234, commit + VRAM read before every start. Declared caches came from probes, not round numbers:
  **reserve 900 and 1536 -> 3000 slots, 2000 -> 2168**; 21 arms, **none void**. Table, spreads, the closed 1536 caveat and
  the `--moe-cache-cpu-share` block: `CHUNK-LADDER-AND-RESERVE-2026-10-26.md`, "Phase 2, measured" + "Revision 2".
  - **DECODE IS NOT RESOLVABLE AT THIS N ON THIS PACK.** Five samples per best cell: `pauto-r900-res16` decode
    **99.1, 88.2, 79.8, 80.6, 78.3** (mean 85.2, range 24.4 %) against `pauto-r2000-res16` **84.0, 74.4, 77.0, 72.1, 86.3**
    (mean 78.8, range 18.0 %) - means 8 % apart, ranges overlapped across nearly their whole width. Prefill on the same
    repeats is 11.8 % / 9.4 % wide and its effects clear that. **Only prefill claims survive; every decode claim of the
    first pass is withdrawn.**
  - **THE METRIC THAT DOES MOVE IS THE GRANTED RESIDENT BUDGET, NOT THE REQUESTED ONE.** Across 30 arms prefill rises
    **21.4 tok/s per GiB** granted (**r = 0.58**), decode **1.5 tok/s per GiB** (**r = 0.31**). `--resident-budget-gib 16`
    was granted **5.29-10.18 GiB** - it is a request, not a condition, so "16 GiB cells" are 6-10 GiB cells. Compare cells
    on the grant.
  - **THE 1536 INHERITANCE WAS WRONG IN BOTH DIRECTIONS.** Probing 1536 gave **3000 slots** (not 2168) and the auto chunk
    then granted **8192** (not 5632). All five r1536 cells re-run at 3000; both caveat cells closed -
    `qauto-r1536-res2` now reads **791.6 / 79.8** where the excluded arm read 286.2 / 2.6 under `only 0 MiB of VRAM free
    at the start of this request`, so that 0 MiB was ambient VRAM, not the cache size. A reserve in a design gets probed
    at both ends or the column lies.
  - **CHUNK, CORRECTED AND TIGHTER: the engine's own chunk beats a declared 4096 by +7.7 / +8.1 / +8.3 % prefill** in the
    three cache-matched groups (3000/1536, 2168/2000, 3000/900), i.e. a consistent ~+8 % rather than the first pass's
    +3.3-7.4 % in 4 of 5 cells. The one arm that broke that pattern was the under-declared r1536 one.
  - **RESERVE: 900 beats 2000 by +0.5-4.4 % prefill** because it buys 3000 slots against 2168 - its decode half is
    withdrawn as unresolved.
  - **`STRATA_STAGE_TRIM=1` CHANGED NOTHING ON ONE CARD BECAUSE IT WAS IGNORED - the arm is void as a trim test, not a
    null result.** Re-checked at 3000 slots the numbers stood: same cache, same chunk, VRAM free at end **547 vs 604 MiB**,
    and the pair's 810.7 vs 766.9 prefill tracks the resident grant (6.65 vs 5.29 GiB). What changed on 2026-10-29 is the
    *reason*: Strata **#4603** quotes the engine printing `--trim-stage-weights needs a layer split across GPUs (ignored)`
    on one card, and documents `STRATA_ARENA_PIN_GIB` as the same - **a single card registers the whole arena**. So both
    arms compared "trim off" with "trim off"; on a split with a fixed K the switch is worth **+9.6 % decode, +16.9 %
    slots** (#4603, measured on a 5070 + 5060 Ti pair with `CMAKE_CUDA_ARCHITECTURES=120`). Consequence: **this cannot be
    re-run on one card at all** - item (4) in the shortlist is a split-only experiment, and any future arm must grep the
    engine's log for `needs a layer split` rather than infer a null from identical numbers.
    *Evidence gap worth naming:* a grep of every retained log under `ai_bench` for `trim-stage-weights needs a layer split`
    finds **nothing** (2026-10-29), so the 2026-10-27 run's own log is not kept and that arm's evidence cannot be
    re-examined. The numbers above survive in this note; the log line they were missing does not.
  - **THE LEND REGION WAS 0 OF 1,373-2,541 SLOTS IN ALL 21 ARMS AND NOTHING COLLAPSED.** The #669 warning fired every
    time; the page cache covered the experts, so it is a witness, not a lever. The lever is the **cache slots** (which set
    the granted chunk) and the **VRAM headroom**.
  - **`--moe-cache-cpu-share` IS BLOCKED, NOT PATCHED.** llama.cpp **#30966** is **OPEN** (mergeable, head
    `aman/moe-cache-cpu-misses`, 19 files, branch CI `completed/failure`, no artefacts). Our llama.cpp tree is **b10883**
    and the rows name **b11480**; `strings` finds neither `moe-cache-cpu-share` nor `moe-cache-mib` in the three binaries.
    A local build needs the **CUDA toolkit installed** first - this box has MSVC 2022 BuildTools but **no
    `NVIDIA GPU Computing Toolkit\CUDA`** - then ~20-40 min of compile, then the lab's `--version` + sha256 declaration,
    and the A/B must be PR-base vs PR-head or the flag is confounded with b11480 -> head.
- **2026-10-27, chunk/reserve repair: the two withdrawn experiments are now proved void from their own logs, and the
  harness refuses to record another arm like them.** CPU and disk only - **no engine, no model, no GPU work**, nothing
  downloaded, the image track kept the GPU. `CHUNK-LADDER-AND-RESERVE-2026-10-26.md` Addendum 2 carries the table.
  - **THE VOID ARMS, READ BACK.** Ten `logs/chunk-*.log` re-read by one command (`chunk_ladder.py --forensics`):
    `8192 -> 4096` and `16384 -> 4096` clamp lines (#4261), **all ten arms 0 of 717-2,541 lend slots in RAM** (#669),
    auto sizing 862-3,565 slots against grants of 862-3,049 (the shrink line names the MiB left after the reserve), the
    reserve honoured in all ten (`900`/`2000` MiB as asked - #4134 did not bite), and **only the two arms the engine called
    *"the file cache can keep them"* cleared 20 tok/s decode (23.1, 87.0) against 4.1-16.6 for the eight unbuffered
    ones.** The lend region tracks the grant at ~0.83 of it in every arm, which is #4261's mechanism in our own logs: the
    reserve sets the cache, the cache sets the chunk, the chunk sets the prompt read.
  - **THE 16 GiB REPEAT DIED ON VRAM, NOT COMMIT - CORRECTED AGAIN.** res16a/res16b started 131 MiB apart by `nvidia-smi`
    (11,126 / 10,995 MiB) and the engine then saw **5.54** vs **1.28 GiB** free after its own loads; the arm that sized
    `-> 0 slots` is the one with **more** commit left (13.6 vs 4.3 GiB). `nvidia-smi` free before a start does not predict
    what the engine sees, and a 0-slot start is a start failure to re-run (#4134's reading). Host commit is still a real
    covariate for a page-locked 10 GiB arm - that arm ended at 4.3 GiB of a 68.1 GiB limit with the engine's own
    `0xC0000409` (#1607) warning - so the cooldown stays.
  - **THE GATE, IN ONE FILE.** `ai_bench/staged-strata-0.1.47/control/chunk_ladder.py` now marks an arm **VOID** (and
    keeps `"result": null`, re-queuing the arm behind the others) when (1) a clamp or a granted chunk differs from the
    declared `--prefill`, (2) the lend region had 0 experts in RAM **and** the file tier was unbuffered, (3) the granted
    `expert cache N slots` differs from a declared `--expert-cache`, (4) the engine ran a reserve other than the declared
    `--vram-reserve-mib`; start failures (`session state allocation failed`, `-> 0 slots`) are always void. 0-lend with
    *"the file cache can keep them"* is a warning, not a void, because the engine fires the #669 warning **before** it
    builds the RAM copy (res16a at 10.09 GiB resident is that case) - both lines are in every arm's JSON. Declaration is
    read from the engine's **own argv echo**, every attempt writes its own JSON, and a **commit cooldown** (CIM
    `TotalVirtualMemorySize`/`FreeVirtualMemory` back to its pre-run value, up to 300 s) precedes every start.
  - **THE PLAN WAS WRONG ABOUT `--expert-cache 3000`, AND A PRE-FLIGHT FIXES IT.** No arm we hold was ever granted 3000:
    grants were 862-3,049 slots, and the shrink line (`only N MiB free once the slots are written (reserve M MiB);
    shrinking the expert cache`) says the cache is sized and then shrunk to honour the reserve. So `--plan phase2` now
    begins with a **two-arm pre-flight** (reserve 2000 and 900, both `--expert-cache 3000`, resident 2 GiB) and takes its
    declared cache from what the engine *actually* granted, per reserve, through `--cache-preflight`; a reserve the
    pre-flight did not probe (1536) inherits the smallest grant, and the policy is written into the aggregate JSON.
    Rule (c) stays strict - the plan bends to the gate, not the other way round.
  - **THE 2 GiB HALF IS A FINDING, NOT A FAILED RUN.** If all six 2 GiB arms come back VOID on rule (b) - 0 of the lend
    region in RAM and an unbuffered file tier - that is the answer: at this pack's 2 GiB resident budget a prompt-chunk
    measurement cannot exist on this card. It is reported as the result of that half with the #669 line quoted, not
    re-run for a friendlier verdict. Every row, result or void, now carries the engine's own lines
    (`chunk_asked`/`chunk_granted`/`clamp_line`, `lend_slots`/`lend_in_ram`/`lend_line`, the cache sizing and grant,
    `reserve_used_mib`, `resident_granted_gib`, `file_cache_line`, `commit_left_gib`) in the result JSON.
  - **THE DESIGN IS PRE-REGISTERED AND NOT STARTED.** `--plan phase2`: 13 arms, chunk 4096 vs auto x reserve
    900/1536/2000 x resident 2/16 GiB, interleaved 2,16,2,16,..., every arm declaring the cache the pre-flight was
    granted at its reserve so ambient VRAM cannot pick the arm, plus one `STRATA_STAGE_TRIM=1` arm paired with the cell it sits next to. Per-arm JSONs at
    `ai_bench/chunk-reserve-20261027/<arm>-a<n>.json`. The 2 GiB rows are **expected** to be VOID on rule 2 - that is the
    answer to why the ladder read flat - so the measurable cells are the 16 GiB ones. **Waits for the coordinator's GPU
    handoff.** The single 87.0 tok/s row at 10.09 GiB resident is still not a result.

- **2026-10-27, daily scan: the prompt chunk borrows from the expert cache, and the cache has a published break-even
  rule our own ladder already brackets.** `NEWS-2026-10-27.md`, written against `NEWS-2026-10-26.md`, window
  **2026-10-26T14:30Z -> 2026-10-27T14:30Z** (24.0 h). Reading only - nothing downloaded, installed, built or run, no
  engine started, no inference, no benchmark, **`ai_bench` untouched**. WSL started for `yt-dlp` (DNS working, second
  run in a row), two caption sets and two metadata calls fetched as text.
  - **THE CHUNK IS A CLAMPED, BORROWED RESOURCE, AND THAT IS THE DAY'S MECHANISM.** Strata **#4261**
    (2026-10-26T21:31:53Z, updated 2026-10-27T11:02:04Z, **RTX 5070 12 GB + 5060 Ti 16 GB**, self-built 0.1.51 with
    `CMAKE_CUDA_ARCHITECTURES=120`, Qwen3.8 NVFP4 119.17 GiB, 262K, `--kv int8`): the engine prints
    **`WARNING: prompt chunk 5376, not 8192: CUDA1 has 1128 expert-cache slots, and an 8192-token chunk borrows 1128 of
    them`**. `STRATA_STAGE_TRIM=1` returned **2.54 GiB**, cache **1,128 -> 2,115 slots (+87 %)**, chunk
    **5,376 -> 8,192**, decode **46.2 -> 53.9** (prompt 1,567.7 -> 2,180.4); `STRATA_ARENA_PIN_GIB=40` before that;
    a Cyrillic draft vocabulary then **67.0**. Author's generalisation: *"on a split the prompt chunk of every card is
    clamped to what the smallest cache can lend."* Split sweep K=24/26/28 -> **49.4 / 52.8 / 54.2**. **Consequence for
    us: the withdrawn chunk ladder (`1ceeaa6`, `fef955c`) may have been measuring a clamped constant, and the clamp
    prints a line we never grepped for** - cheapest item on today's shortlist, minutes, read-only.
  - **THE EXPERT CACHE HAS A PUBLISHED BREAK-EVEN RULE, AND OUR OWN DATA BRACKETS IT.** **[YT]** Kai,
    *"llama.cpp Just Made 125B MoE Models 4x Faster!"*, uploaded **2026-10-22**, 1,712 s, second-hand: a cache helps
    only when it holds **~a quarter of the model's expert bytes** (*"around 16 GB"* of Flash-Next's *"~65 GB"* at
    4-bit), break-even near an **85 % hit rate**, and every under-sized arm is *slower than no cache* - 4060 8 GB 1.5 GB
    cache **23.4 -> 15** (2 GB -> **13.4**, prompt **45 -> 23**), 12 GB 3060 8 GB cache **32 -> 12**, 4070 Super 12 GB
    **14.8 -> 12.9 (4 GB) -> 11 (2 GB)**, an 80B with a 0.5 GB cache **-24 %**; plus three separated speedups (vendor
    **2.2x** vs whole-layer placement, **1.55x** experimental branch vs merged, the two causes being pinned memory
    **9 vs 24 GB/s / 49.4 -> 58.1** and the routing loop *"13-14 ms of a 17-19 ms token"*). **Substituting our pack's
    16.875 GiB of expert tensors, a quarter is 4,320 MiB** - our top rung **5,376 MiB = 31 %** (82.7-83.6 tok/s, +75 %)
    and the rung below **4,096 = 24 %**; the knee lands where our ladder already put it. **The 85 % claim is NOT
    testable against our rows: b11480 prints no MoE-cache line at all** (2026-10-20 note), which is why VRAM readback
    became our engagement proof. Test = a build that logs the cache, same ladder, hit rate per rung.
  - **THREE NEW LONG-RUN FAILURE MODES, EACH WITH A SIGNATURE THE RUNNER CAN DETECT.** **#4304** (2026-10-27T11:51:23Z,
    sm_86 RTX 3090, UD-Q4_K_XL, 0.1.51): after **2 d 23 h / ~2,800 requests** the first prompt at **61,552 tokens**
    returned non-finite logits, and **from then on every prompt over ~20K failed while short ones answered**; restart
    cleared it. Tell: **5 tokens held back** (`61,547 of 61,552`) - *"the same short-read tail signature reported in
    #3465"* - and the automatic retry also stops 5 short. **#4284** (2026-10-27T05:41:23Z, 0.1.48, RTX 5080 sm_120):
    **~25K-token deadlock**, `/v1/chat/completions` never returns, **`/v1/models` still says `loaded`**, process
    busy-loops **350 % CPU** - a liveness probe on `/v1/models` cannot see it. **#4299** (2026-10-27T10:43:36Z):
    raw `<tool_use><parameter=name>...` in content on **0.2.6/0.1.50** - our bump target - with no environment block.
  - **THE WINDOWS PREBUILT-LAG REPORT IS DISPUTED IN ITS OWN THREAD, AND THAT MATTERS MORE THAN THE CLAIM.**
    **#31085**: version strings from b11846/b11849/b11852 all read **build 11828, commit `d814cbb88`**; then
    **b11889 -> build 11871**, then five consecutive tags (b11889/b11900/b11912/b11918/b11923) all **11871**, with
    **win-cpu frozen too** and a `release.yml` explanation (windows-cuda compiles only `ggml-cuda` and injects the
    server from the windows-cpu zip). **CISC, 2026-10-27T10:37:38Z: checksums and sizes do differ; *"your identical
    version output is likely due to an old DLL in path."*** Unresolved, one rebuttal, no maintainer ruling. Our staged
    `b11480` already records `--version` -> **build 11480, commit `d6cf9acb2`**, which is the check that settles it:
    **declare `--version` + sha256 for every staged Windows CUDA build**. Newest tag today **b11932
    (2026-10-27T14:04:01Z)**; **29 PRs merged** in the window.
  - **THE SMALL-CACHE FIX CLOSED, AND ITS THRESHOLD IS THE VIDEO'S THRESHOLD IN OTHER UNITS.** **#30848**, closed
    **2026-10-27T12:13:04Z**: instead of the hard LRU->SLRU cutover (#30637, b11732) the protected set now **ramps 0 %
    at 1x a token's experts to 50 % at 1.8x**, because *"performance craters if a full token's experts don't fit in the
    unprotected set"*; 1.8x is a conservative bound over several models. **Every rung we have is in this regime and was
    measured on LRU (b11480)** - so the ladder wants re-running on a build that contains it. **#31233** (ClassLRU,
    +6 % QFN / +7 % GLM, 8 % fewer uploads) exists but its reviewer says *"wait for #30966"*. **#31220** reports
    **spec-decode throughput dropping after #31086** on DGX Spark, reproducing at `--temp 0` - the fifth
    numerics/scheduling merge in a week that moves a drafting number, so MTP rows still cannot cross a build boundary.
  - **STRATA'S `--parallel` TAX GOT A CONTROLLED A/B.** **#4167** (2026-10-25T22:41:32Z): `fit_parallel()` picks slots
    from VRAM alone (**12 GB -> 1**) and marks it recommended; on a 32 GB card 4 slots reserve **3.79 GiB** and
    single-request decode went **100-144 -> 19-39 tok/s**. **XiaoBinGan, 2026-10-27T14:03:26Z**: on a 32 GB 5090 with
    every expert in RAM, **`parallel 4` lost at every concurrency, including four requests**, with the sizing lines -
    **19,530 slots / 25.14 GiB** at 1 against **17,789 / 22.90 GiB** at 4, i.e. **1,741 slots** for the fourth. Our card
    maps to 1 slot; the value is the **`expert cache auto: N GiB free -> M slots`** readback, which our cache runs
    never recorded. **#4134** (9 comments) adds that `--vram-reserve-mib` is **not a `launch` flag**
    (`--set vram-reserve-mib=N` is), that the value does reach the engine, and that it is **sometimes ignored** - which
    bears directly on shortlist item 5 from 2026-10-26 (reserve 900 vs 1536).
  - **A PREFILL LEVER THAT PROMISES IDENTICAL BITS.** **#4282/#4283** (2026-10-27T05:15Z): opt-in
    **`STRATA_PREFILL_ROUTED_STREAM=1`** skips streamed experts no token of the chunk routes to - measured **42 % of
    streamed experts skipped on a 1,046-token read, 22 % on 1,979, 3 % on 31K**, RTX 3090 PCIe 3.0, Swift IQ3_XXS,
    same binary off/on, 4 pairs, *"the prompt's results are the same bits"*. Also **#4290**: the **sm_86 env switch set**
    on an **sm_89** RTX 4080 gives **+7 % agent decode** (69.4/66.2 -> 74.2/71.3, n=15, interleaved, fresh engine),
    chat noise, prompts flat - a transfer test for sm_120, nine env vars, ~1 h. And **#4302**: `--expert-cache-device1`
    for dsv41 gives **+6.0 % decode** over a lone A40 (two cards, not ours).
  - **COMFYUI v0.43.0 MOVED THE KV CACHE INTO DYNAMIC VRAM, AND THE PIN-STEAL RACE IS OUR SHAPE.** `v0.43.0`
    **2026-10-27T02:40:46Z**: **Dynamic VRAM KV caches part I** (#17274) makes each KV cache a standalone Dynamic-VRAM
    object that can *span VRAM and RAM*, with Aimdo 0.6.0's **writeback VBARs** and **Windows MCDM support**; **#17297**
    fixes a pinned-buffer **steal race** whose stated repro is **Windows, RTX 3060, 16 GB RAM** - *"requires both low
    VRAM and low RAM"* - corrupting output on trial 15 and exact across 20 after the fix. **#17370** (2026-10-26T18:22Z):
    the race **returns under `torch.compile`** because `sync_all_offload_streams()` does not wait on the compute stream
    - same seed, different video, max pixel difference **230-241**. **#15575** still fires on **v0.43.0** (comment today
    by kajoken): `hostbuf_grow` against a cap of exactly **2x model size**, 618 errors, **~12 % slower**. The harness
    property that catches both is the one we already have: same prompt + seed twice, PNG bytes.
  - **OLLAMA: a decision-model regression and a Windows reset with a baseline that clears the server.** **#19292**
    (2026-10-26T01:26:44Z): `/v1/systemone` returns **400 "no longer supported"** for decision GGUFs **without a
    `decision.type`** since **0.40.4** (0.40.3 returned 200) - it now requires llama.cpp's own decision heads, so an
    ordinary LM scoring option-letter logits is refused. **Laya has a head, so our replay stands**; the class we would
    screen next does not. **#19139** (12 comments): Windows `/api/chat` resets at **~15.0 s** on large prompts while the
    internal port's `/v1/chat/completions` returns **200 in 26.28 s**, and a helper's Windows baseline returns
    **firstbyte 78.98 s, HTTP 200** on a 4060 Ti. Release **v0.40.12-rc0** (2026-10-27T00:07:12Z) carries **llama.cpp
    b11901**, MLX **DFlash2**, and an MLX prompt-speedup for gemma/flint/laguna; stable is still **v0.40.11** (10-24).
    Pin stays **0.40.6**.
  - **COLIBRI (no release, day 21) supplies the cross-engine confirmation of the chunk finding.** **#2418**
    (2026-10-26T17:38:55Z): `COLI_CUDA_CHAIN_ROWS` 512 -> 2048 reads a 1,628-token prompt's experts **once instead of 4
    times** (**90.55 -> 22.83 GiB over the bus**) and takes prompt **216.2 -> 424 tok/s (+96 %)**, first token
    **7.53 -> 3.84 s**; at a **14.7 GiB** expert allowance (a 16 GB card emulated) **148.6 -> 314 (+111 %)**.
    **#2082** closed 2026-10-27T09:03Z with the maintainer's mechanism for **Windows CUDA losing to Vulkan**
    (25.3 vs 13.2 tok/s on a 5060 Ti): *"the CUDA time is round trips, not arithmetic... each wait costs more under the
    Windows driver model"*, `lm_head`'s 0.47 GB at **~73 GB/s on a card that reads 448** - the same class as #3321
    (2026-10-24).
  - **PACKS: 173 GGUF repos moved, the eight we track did not.** Qwen3.6-35B-A3B `7878dc9a90`, Qwen3.8-Flash-Next
    `91fb00353e`, Coder `0ca5112201`, Flint `468307a1b3`, Nemotron Bolt `5f03edf5d3`, ISTA DSV4.1 `653a9874aa`,
    Kolibri-1 `5bb7075b`, and the Strata NVFP4 pack behind #4261 `9b70ad3f64` - all unchanged by revision and size.
    New and on our families: **`TokenTinkerer/Cyber-Tiel-Coder-35B-A3B-MTP-TTQ-GGUF`** (created 2026-10-25, updated
    today 14:29Z, **MIT**, 3,772 downloads, **Q4_K_M 20.12 GiB / IQ4_XS 17.26** - a 35B-A3B **with an MTP head** in a
    **TTQ** quant scheme this lab has never loaded) and **`Chompa1422/Qwen3.8-Flash-Next-NVFP4-Abliterated`** (created
    13:35Z today, licence other, ~98 GB of shards).
  - **[ARX] THE INDEX ADVANCED THREE BATCH DAYS: 91 cs.CL + 167 cs.LG dated 2026-10-26**, against the **2026-10-23**
    watermark in the 10-26 file. Five kept: **2610.35023 BellowsKV** (cross-layer KV via one shared latent from the
    *hidden states*, because adjacent layers' KVs differ - and *"reducing the dimension of this shared latent loses far
    more accuracy than quantizing it"*, the opposite of the `k8v4` recipe we shortlisted on 10-25);
    **2610.34915 MXFP8 RL on Blackwell** (on **Qwen3-30B-A3B**: matching the sampler's FP8 grid cuts train-rollout KL
    **11-16 %**, *"without a quantized KV cache, BF16 end to end remains 2.5-10x more consistent"*, MXFP8 pays off only
    past **~4.5k tokens/micro-batch**, **10.7 % MoE step / 24 % generation** faster, and *"the GPU waiting for the host
    for most of the added time"*); **2610.34886 ThinkBit** (scalar **2-bit**, per-layer ternary/2/3-bit tiers,
    **MATH-500 46.7 vs 30.0** for EfficientQAT on Qwen3-1.7B, explicitly arguing perplexity and MCQ mislead);
    **2610.34816** (a decision model *can* rerank, but *"scoring only the requests it completes gives a misleading
    ranking"* - a completion-bias trap our replay does not report); **2610.35671** (an independent 34-benchmark safety
    evaluation of **DeepSeek V4.1 Flash-1017**, the model we priced on 10-25).
  - **[RD] HTTP 403 from every endpoint** - `www.reddit.com/.../new.json`, `api.reddit.com`, and `old.reddit.com/.../.rss`
    all returned the HTML block page from this box, two user agents. **No Reddit item today**, same as 2026-10-23.
    **[HN] answered: 1,000 stories, 30 keyword matches, four kept** - the on-axis one is **cross-request KV cache
    exposure** (GLM-5.3 Workers AI, 160 points / 57 comments, 2026-10-26T22:41Z, plus an SGLang PD-disaggregation
    companion at 23:02Z): a cache readable by the wrong request is a correctness claim, and every prefix-reuse row we
    hold assumes it away. Also kept: *"pretrain a 1B LLM on 6GB VRAM"* (18:59Z), Qwen3.8 NVFP4 **184 tok/s on a single
    RTX 6000 Pro** (22:17Z), and two Show HNs (Imp, an RTX-50 LLM server; llmrun).
  - **Shortlist, cheapest first**: (1) **grep yesterday's twelve engine logs for the `prompt chunk N, not M` clamp
    line** - decides whether the withdrawn chunk ladder measured a constant (minutes, read-only); (2)
    **`STRATA_PREFILL_ROUTED_STREAM=1` A/B** on q2_0 with the artifact hash, since bit-identity is the claim (two
    starts, ~40 min); (3) **the cache ladder on a build that logs the cache (>= b11732, past #30848)** - answers SLRU +
    ramped protected set and the video's quarter/85 % rule at once (one Windows CUDA download, gated on Kevin); (4)
    **`STRATA_STAGE_TRIM=1` needs a split** - on one card the engine ignores it (`needs a layer split`), so the 2.54 GiB
    refund is a split measurement and there is nothing to measure here (two starts on a split, rides behind the gated
    bump); (5) the **sm_86 env switch set as an sm_120 transfer test** (~1 h, no install); (6) **a cache-isolation check
    for two conversations sharing one conversation cache** (one engine, two requests); (7) **declare #4304's
    503/tail signature and #31245's event-2004/commit correlation** in the runner (an edit, no engine). Nothing
    scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (unchanged target: app **0.2.6**, Qwen engine **0.1.50**,
    DSV4.1 **0.1.51**); a llama.cpp download at any tag past **b11480** (now also carrying the #31085 provenance
    question); the **DeepSeek IQ2_XXS download**; the display-to-iGPU cable change; the TTQ 35B-A3B pack (17-20 GiB).

- **2026-10-26, daily scan: the prompt chunk is a 2-6x lever the engine now moves silently, and 0.1.50 fixed the
  regression filed against it.** `NEWS-2026-10-26.md`, written against `NEWS-2026-10-25.md`, window
  **2026-10-25T14:30Z -> 2026-10-26T14:30Z** (exactly 24.0 h; local time is PDT, so the scheduled 07:30 start is
  14:30Z and the windows meet exactly). Reading only - nothing downloaded, installed, built or run, no engine
  started, no inference, no benchmark, **`ai_bench` untouched**. WSL was started for `yt-dlp`, **had working DNS
  for the first time in four runs**, fetched one caption set and was shut down again.
  - **THE PROMPT CHUNK IS THE DAY'S ENGINE FINDING, AND IT ARRIVES THREE WAYS.** (a) Strata **#4182**
    (2026-10-26T04:47:20Z, RTX 5090 D 24 GB, Windows 10, engine 0.1.51): `--prefill-chunk 16384` reads a
    7,302-token prompt at **907.9 tok/s against 217.7 at the auto 8192** - **4.2x** - while 32768 regresses to
    590.4; long-prompt TTFT at 8K **~34 s -> ~8 s**, same answers. (b) **#4219** (RTX PRO 6000 96 GB, Windows
    11 build 26200.9711, driver 597.06): prefill on the DSV4.1 path is **40-130 tok/s** where the same GPU model
    and engine on Linux (#4163) reads **1,300-2,200**; PCIe x8->x16 moved it only 112.5 -> 126.5, and the
    reporter's own fix was **`--set prefill-chunk=32768` -> 210-660 tok/s**, at a price declared in experts:
    **8,891 -> 8,596 -> 8,206 experts in VRAM** for 4096/16384/32768, i.e. **685 experts of VRAM**. (c) **#4164**
    (0.1.50): a **manually set `--prefill` is silently clamped to 512 tokens** -
    `a 1024-token chunk's prompt buffers need 1600 MiB on CUDA0, 1510 MiB free: 512-token chunks` - and a second
    reporter (2070 8 GB) gets 512 while the request is **743 MiB against 1,214 MiB free**, which he calls out as
    inconsistent. **Our card is < 16 GB, so its post-bump default is 4096 - the smallest of the three sizes
    measured.** Consequence: **chunk size joins the bump's declaration list and must be read back from the log,
    with the `: 512-token chunks` clamp line checked**, exactly as q2c made VRAM readback mandatory for the cache.
  - **0.1.50 FIXED THE LAYER-SPLIT REGRESSION, SAID BY THE REPORTER WHO FILED IT.** **#3966** went 2 -> 4
    comments: a second box could not reproduce it (*"does not reproduce the regression, but it does not rule it
    out… the loss may sit on the offload path"*), and then the original filer, 2026-10-26T09:34:58Z:
    *"**fixed in 0.1.50 (v0.2.6)**"* - 4x GTX 1080 Ti **52.8 -> 62.3-65.4 tok/s (+20 %)**; on the **exact rig that
    filed it** (4060 Ti 16 GB + 3060 12 GB, split 28/20) 0.1.50 alone is only **+3 %**, while adding
    **`--remote-expert-opt`** (#1062) makes **44.8-46 tok/s (+17 % over the 0.1.50 baseline)** - *"the miss path
    is CPU-pool-bound, and 0.2.x's gains are on the GPU path."* Three declared negatives: `--pcie-frac 0.85`
    (39.3; auto 0.32 already right), `--spec 5` (36.4, keep 4), `--layer-split 32` (flat, keep 28). **The first
    reporter-confirmed fix inside the bump target.**
  - **A second same-machine bump A/B says "no regression found", and admits what it lacks.** **#4212**
    (2026-10-26T11:03:10Z, RTX 4090 24 GB, source build for `sm_89`, 0.2.6/0.1.51 vs 0.2.3.1/0.1.48.1, engine
    binary swapped between builds in alternating pairs): prompt throughput and TTFT **unchanged within +-0.2 %
    from 4K to 191K tokens**, decode differences that **point in opposite directions**, **9/9 needles** at
    32K/128K/190K, **75-minute soak / 267 requests / 0 errors / 0 engine restarts**, and - the useful control -
    **prompt chunk auto-tuning identical in both engines (8192, 96-slot ring)** on a 24 GB card. Its own weakest
    point, stated: *"the noise band was not measured with a separate control run of the same binary."*
  - **CONVERSATION-CACHE REUSE CAN FALL TO ZERO THREE WAYS, TWO OF THEM NEW.** **#4206**: `--prompt-cache-every`
    is a **no-op below the chunk size** (the checkpoint is created inside the chunk callback, so the effective
    spacing is `max(N, chunk)`), measured **0 reused / 25.2 s** against **8192 reused / 12.1 s** on one prompt,
    at a prefill cost of **3-4 %** (599 vs 568/560 tok/s on a cold 24k prompt). Its third comment withdraws two
    earlier hypotheses and finds the cause: the deepest checkpoint sits at `turn_at` and therefore carries the
    previous `<|im_end|>` + `\n`, so an appended turn mismatches on the **last two tokens** - *"the missing
    checkpoint is at a semantic position, not at a multiple of N."* **#2518** (reopened 2026-10-26T03:23:03Z):
    on **0.2.6**, `--batch 2` **concurrent prefill loses prefix cache entirely** - one of four conversations
    reuses **0 / 12,236** where the others reuse 12,213/23, with a 50-line server patch scored on shared message
    boundaries. We run `--parallel 1`, so the two-stream reproducer is not our config, but the failure mode
    (`reused = 0`) is silent and our rows are all cache-sensitive: **`reused` and `N checkpoints` are now
    declaration items.**
  - **The DeepSeek pack moved again - four commits, no weight change - and it fixes a chat template.** `sha
    85d6710fd54b -> 653a9874aa38` (lastModified **2026-10-25T23:37:22Z**), 21 -> **25 files**: *Fix embedded chat
    templates* (21:09Z), *Restore image formatting with Unsloth-based chat template* (22:57Z), an **offline
    in-place patcher** (`patch_chat_template.py` + `PATCHING.md`, 23:09Z - rewrites a 40 GB shard's header region
    with a 30 MiB journal, resumable, no network) and a **BF16 vision projector, 0.972 GB** (23:37Z). Sizes and
    recommendation unchanged (**231.32 / 248.84 / 265.83 GB**; **IQ2_XXS** recommended), so yesterday's
    `[INFERENCE]` that IQ2_XXS (231.7 GiB) probably fits `D:` stands - and `D:` must still be re-read
    (**2026-10-20, stale**). **Lesson: a pack's embedded template is part of the instrument, and an older download
    is now stale in a way that changes prompts.**
  - **PACK FORMAT IS NOW A THIRD AXIS ON THE 249 GB DECISION.** Strata **#4228**: the Engram reader accepts
    **MXFP8, Q6_K, IQ4_NL** and refuses the rest - `engram.embed.weight type Q5_K is not one the Engram reader
    handles` - so **Unsloth's UD-IQ2_XXS does not load** (Engram as **Q5_K, 135 GB**) while ISTA's IQ4_NL file
    does. A draft PR adds the Q5_K row format with a bit-for-bit test; its author could not build the CUDA
    backend. Read a pack's Engram type from the file list before pricing a download.
  - **llama.cpp: 22 commits, 22 merges, b11900 - and yesterday's #31028 number is withdrawn.** **#31189**
    (2026-10-26T12:15:26Z, build 4104 `d854d98ba`): a **Swift1.5-Qwen3.8-Flash-Next** conversion made **with
    merged tensors from #31028** loads and then **asserts at warm-up**; the same model without them runs;
    `ggerganov` assigned it to `am17an` at 14:00:06Z. So **#31028's "+7 % TG, +5 % prefill" cannot be quoted**,
    and **"was this converted with merged tensors" is a required field for any pack we stage**. Our staged
    Qwen3.6/3.8 packs predate it and are unaffected. Also merged on our axes: **#31179** (ggml-cpu concat as one
    row kernel, all types), **#31137** (DSV4.1 follow-up review fixes), **#31153** (grammar recursion depth now a
    requirement), **#31174** (upstream raising its own startup timeout - our `startup_wait_expired` class). New
    and relevant: **#31160** (corrupted output mixing `draft-mtp` with `ngram-mod`), **#31194/#31195**
    (interleaved K-quant layout / IQ codebooks for memory access), **#31158** (logits reorder race).
  - **#30966 (`--moe-cache-cpu-share`) got the day's most useful memory table, plus a broken knob.**
    8 GB 3070, `-cmoe`, cache 3,136 MiB: **41.0 (share 0) -> 53.2 (0.5) -> 62.4 (0.95)**; at 1,728 MiB:
    **32.0 -> 38.5 -> 48.8**; the script recommends **61.1 t/s at share 0.9 vs 42.8 at share 0** = **+43 % at a
    fixed cache**. On a high-bandwidth R9700 the sign flips (+15 % slower). **`share=0.001` logs as 0 % while
    still running 8 cores at ~800 % and costing ~20 %** - *"either round up on share execution or be honest in
    logs."* And on **Vulkan the combination produced `//////` garbage** until the author's
    **`GGML_VK_ALLOW_GRAPHICS_QUEUE=1`**, which the reporter then ran to **100K tokens without breaking**. Our
    shortlist item 6 keeps its cost and gains a much better expected value.
  - **Two things to declare rather than test.** **#3979** (Windows 4090, 0.1.48): **24 self-aborts in 10 days**,
    `0 layers served since the last beat` in 24/24, expert-pool epoch identical two seconds apart in 24/24,
    commit/cache/MTP/VRAM all ruled out with numbers, and **not deterministic** (a 438,055-token prompt served
    at 2,115 tok/s minutes before a stall) - **the engine is restarted automatically, so a long run can contain
    a restart the artifact never shows: read the stall/restart lines out of the log before quoting a rate.**
    And **#4064**'s thread split the two cold paths: `O_DIRECT` fill now **298 s -> 110 s** end to end on 0.1.50
    + branch head (per-phase table quoted), with *"the remaining variance is the drive, not the engine"*
    (bpftrace: 597,929 completions in the 16-32 ms bucket, same code **16.4 s vs 252.2 s**) and, on the
    **buffered tier we run**, `RouterLookahead::warm` issuing **~54k 128 KiB `madvise` calls over ~90 s** that
    squeeze the PLE populate from **28-33 s to 152 s** - i.e. our load times are not a constant.
  - **A tracker-hygiene fact that changes what "closed" means:** **14 issues closed in the window, 8 of them in
    a ten-minute band at 2026-10-26T10:14:2xZ** - the tracker bot's own five-day rule (*"If it is still missing
    parts in 5 days it will be closed"*), not fixes. **#3508** (the `--expert-vram`-is-a-boolean issue) closed
    that way and its A/B matrix is still valid evidence.
  - **Adjacent, memory-shaped only.** `warpfront/hipfire` **#988**: the Qwen3.5/3.8-VL vision tower streamed from
    host instead of resident costs **+958 -> +128 MiB of idle VRAM for 504 -> 507 ms TTFT**, output **byte
    identical** - the priced version of a trade our 683 MiB free-VRAM margin makes every run (and the same idea
    as [RD]'s "run Vision on the CPU, 1-2 s per image"). `ik_llama.cpp` **#2751**: Qwen3.8 CPU prefill nearly
    flat past 8 K with multi-K-head QSA (~50 % over main at 32 K on a Ryzen-3995WX), plus upstream's own
    **69.3 t/s PP-2048 at zero context vs 51.5 at 32 K** on that CPU. **#2758** fixes the **same DeepSeek-V4.1
    template** missing a blank line before `## Tools` - two projects, one day, one authority
    (`encoding/encoding.py`), which is why the ISTA patcher exists.
  - **[ARX] THE INDEX ADVANCED FOR THE FIRST TIME IN THREE DAYS: 192 new listings dated 2026-10-23**, watermark
    **2026-10-23T17:59:56Z**; a keyword screen passed 14 of 192 and the batch is **thin on KV cache and
    speculative decoding**. Three kept: **2610.32009 GS-MoE** (training-free: *"storing their expert parameters
    remains a major memory bottleneck"*, two axes - shared-subspace rank and expert intermediate width - which
    attacks the expert-bytes-per-token constant our bandwidth model rests on); **2610.32127 MPQ** (GPTQ/LDLQ are
    the zero-temperature special case of posterior inference over codebooks - a recipe change for the tool that
    made our packs); **2610.32483 "When Agents Fail: Model or Harness"** (Valid Completion Rate = our
    `clean_finish`, Token Load = our tokens-per-task column, Interaction Residuals = why we report per-battery
    cells - the paper form of three of our instruments, and the correct answer to the harness claim refused
    yesterday).
  - **[YT] reachable, no in-window upload, one older video mined with a real recipe:** Cloud Codes, **2026-10-12**,
    783 s. Three user-credited settings with the apportionment explicitly refused: **move the monitor to the
    iGPU** (+20-30 % claimed on 8 GB, measured 10 % on a 4070 Ti Super and 20 % by commenters), **run Linux not
    WSL** (+33-38 %, mechanism from NVIDIA's own WSL2 material: serial virtual link, limited pinned memory), and
    **use the right build per model**. Plus **DDR5 +36 % bandwidth -> speed +5-14 %** (our own 60-70 %-of-
    bandwidth gap, from the other end) and Strata's own **5070 row: 94 t/s Q2, 53 t/s IQ3**. Its best line is a
    refusal: *"does a 125B model compressed to a few bits answer better than a smaller model at higher
    precision? None of the sources measure that."*
  - **[RD] 25 dated posts, and the best one is a recipe on a card smaller than ours.** *"Have 8 GB of VRAM and
    32 GB of RAM?"* (10:26Z): RTX 5060 Laptop 8 GB / 32 GB DDR5 / Linux, Qwen3.8 Q2 Gyro S - 262K **PP 800-970 /
    TG 30-40**, 131K **930-1,040 / 30-45**, against its own Qwen3.6 35B A3B llama.cpp row at **630-680 / 27-35**.
    Flags it says mattered: `--mmap-experts`, **`--kv-resident 20480`**, **`--vram-reserve-mib 500`** (recommends
    900), **`--pcie-frac 0.35`** tuned with `./setup.sh --calibrate`, **`STRATA_RESIDENT_HEADROOM_GIB=4`**
    (*"higher if you are using Windows"*), MTP **off** below 10 GB, **vision on CPU**, and **`--parallel` unsafe
    at >= 131K** with **`--conversation-cache` / `-mib 4096` / `-slots 2` / `-min-tokens 8000` /
    `-min-free-mib 1024`** instead - four flag names new to this lab. It also reports **GSQ-RCO IQ2_XS and the
    Coder pack "got stuck in repetitive loops or struggled with languages other than English"**, a loop symptom
    on packs we hold. Also kept: a four-engine Swift-vs-Unsloth comparison that had to **requantize** to build
    equal-size arms and says so; **TokenGate's 11.3x prefill title dropped** - no body, no paper id, no baseline.
  - **[HN] 898 stories in the window, 97 keyword matches, one on-axis and it is vendor-reported.** *"Microsoft
    Decision-1: 9B Qwen Model Launch Explained"* (2026-10-26T03:12:05Z, 69 points): a 9B Qwen3.5 base, calibrated
    probability per predefined option, 32K input, **no weights**, vendor 83.5 % over 36 benchmarks / ~150K
    questions, *"perturbation-stable 98.7 % of the time"*, and **2.5x faster than H2O-Lightning-4B v1.1,
    "the runner-up in its comparison"** - a model in our own decision queue. Not shortlisted. `[WEB]` (labelled,
    not one of the seven classes): a **2026-10-25** secondary article puts **Kev-4B Q4_K_M at 93.2 % agreement
    with BF16 over 2,000 decisions and Q8_0 at 98.4 %** - the quant-agreement measurement our lab has wanted
    since 2026-10-20 - and gives **Laya 0.36 zero-shot against a 0.46 majority baseline**, the accuracy-side
    confirmation of our own 14/18-with-0/4-caught result. Affiliate links in the body; read as second-hand.
  - **Shortlist, cheapest first**: (1) read **`GPU Adapter Memory\Shared Usage`** through one resident arm
    (unchanged four days, still cheapest, now with five siblings - and the **drive itself** can make the same
    read take 16.4 s or 252.2 s); (2) **idle-VRAM accounting across desktop states** (new - our own records
    bracket 831 MiB clean against ~1,982 MiB with clients up, and the display move is Kevin's cable, not a
    scan's); (3) **the 0.1.50 bump as a defaults experiment**, now **eight declarations** including prompt chunk
    read back with the clamp line and `reused`/`N checkpoints` per prompt line, and now supported by a
    reporter-confirmed fix and a no-regression A/B (gated on Kevin, 120 digests); (4) **the prompt-chunk ladder
    4096/8192/16384 on this card** at one prompt >= 8 K, experts-in-VRAM read back (rides behind 3); (5)
    **`--vram-reserve-mib` 900 vs the shipped 1536** at a fixed cache, since a lower reserve is what lets a
    bigger chunk survive - run after 4, not before; (6) the **`--moe-cache-cpu-share` sweep** at rungs 0 and
    5,376 with CPU load sampled and one answer-level check; (7) **Qwen3-Coder-30B-A3B 16.75 GiB** on the
    414-check metric. Nothing scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (target unchanged - **engine 0.1.50**, no release
    today); the **DeepSeek IQ2_XXS download** (231.7 GiB `[INFERENCE]` against `D:`'s stale 252.8 GiB, now also
    format-constrained and template-stale for older copies); the **display-to-iGPU cable change**; Flint's
    21.78 GiB and the b11799+ build; Qwen3-Coder 16.75 GiB; the two model licences.

- **2026-10-25, daily scan: Strata shipped twice, the 2-bit DeepSeek set is 7-8 GB smaller than we recorded, and
  llama.cpp can read V4.1 but not our pack.** `NEWS-2026-10-25.md`, written against `NEWS-2026-10-24.md`, window
  **2026-10-24T15:45Z -> 2026-10-25T14:30Z** (~22.75 h). Reading only - nothing downloaded, installed, built or
  run, no engine started, no inference, no benchmark, **`ai_bench` untouched**, no YouTube caption read (WSL DNS
  dead, §scan state below). WSL started twice for `yt-dlp` and shut down after each try.
  - **THE SCAN-STATE FAULT IS SETTLED, AND IT WAS OURS, NOT THE TASK'S.** This run *is* the scheduled 07:30 run:
    `bash 336980` <- `cmd.exe 336324` (started 10/25 07:30:01, command line
    `tools/daily-news-scan.cmd`) <- `svchost.exe 3012` (Task Scheduler), verified by walking `ParentProcessId`.
    The task's `Last Result 267009` (`0x00041301`, `SCHED_S_TASK_RUNNING`) and `Status: Running` are therefore the
    **normal in-flight state**, and the "hung child" paragraphs in `NEWS-2026-10-23.md` and `NEWS-2026-10-24.md`
    are a run failing to observe its own exit - the same self-observation error for the third morning. Both PIDs
    (64644, 270136) are gone because they **exited**. **Withdrawn: the recommendation to end a PID or change
    `MultipleInstancesPolicy`; nothing is blocked and `Next Run` is 10/26 07:30.** The rule for the next file is
    stronger than "wait for the exit line": **a scan writes its own file, so it must never diagnose itself from
    `Last Result` or from a live child - walk its own process tree instead.**
  - **Platform health, because a blank section and a dead platform look identical.** Reddit **HTTP 200, 25 dated
    entries**; HN **688** stories in window, 38 keyword matches; GitHub **216** Strata items and 25 llama.cpp
    commits; HF answered every call; **arXiv answered and did not advance** (200 newest all 2026-10-22, watermark
    **2026-10-22T17:59:51Z**, second frozen day). **YouTube unreachable**: WSL lost DNS
    (`[Errno -3] Temporary failure in name resolution`), survived `wsl --shutdown` (`nameserver 10.255.255.254`,
    `getent hosts www.youtube.com` -> nothing), no Windows `yt-dlp` (`python -m yt_dlp` fails), and installing one
    is out of scope for a reading-only scan. No video entered the shortlist; no timestamps were quoted.
  - **Strata shipped twice today and the bump target moved: `v0.2.5` 10:06:04Z (engine + Control 0.1.50),
    `v0.2.6` 13:45:25Z (DeepSeek + Control 0.1.51, Qwen engines unchanged at 0.1.50), both
    `prerelease: false`.** Byte-identical Qwen packages across the two (windows cuda13 engine
    **581,368,579 B**, cuda12 **823,561,094 B**), which is how the "Qwen engines did not change" claim was
    checked. Three changes hit our configuration: **NVIDIA cards under 16 GB now use 4096-token prompt chunks
    instead of 8192** (vendor row: agent decode +2 %, *"a cold 8K prompt is 9 % slower"*); the Windows/Linux
    installer **no longer carries an engine** (first start downloads it, so app update and engine download are now
    two steps); and **`strata update` runs the new engine's test start with a short context** (#3842), which is
    the `startup_wait_expired` class we recorded on 2026-10-22. Also new: DeepSeek **Speed** mode
    (`--speed`/`--full-quality`/`--experts N`, *"on an RTX 5070, Faster mode decoded code and agent runs 16 %
    faster"*), a **RAM store that holds every expert** when they fit with 8 GiB to spare (vendor names our shape
    as the negative case: *"a 46 GB RAM PC with a 12 GB card"* keeps the store), and **fewer GPU launches per
    layer** (+13 % on one PC, 5 of 5 pairs).
  - **0.2.5 supplies a mechanism for this lab's oldest reproducibility puzzle.** *"The engine now picks the prompt
    path from the prompt's length (96 tokens and more go through the chunked pass). The old timing guess changed
    answers between runs."* Our record has said since 2026-10-05 that **temperature 0 is not seed-stable on this
    engine**, and #1928 explained only the drafter half. So: **every prefill row we hold from 0.1.47 or earlier
    was taken with 8192-token chunks on a <16 GB NVIDIA card and is not comparable to a post-bump row**, and a
    determinism claim must name the engine version - before 0.1.50 the honest declaration is
    "non-deterministic by policy", after it the claim is at least testable.
  - **The only same-machine 0.1.48-vs-0.1.50 A/B says "no regression", not "faster".** Strata **#4054** (RTX 3090
    24 GB, Windows 11, identical flags, `tools/strata_bench.py` 3 runs/test): chat decode **86.9 -> 99.0**,
    agent decode **94.4 -> 123.0**, **prefill identical to 0.2 %** (4K 1102.0 both, 16K 1675.1 -> 1679.0), cache
    hit 70.2 -> 69.8. Ranges overlap and the reporter says the box has shown **+-15 % cross-day drift**, so the
    claim is *"no regression and possibly faster decode"*. Same issue, seven 0.1.44.1 arms: the only change beyond
    noise is **`STRATA_PF_FUSED=1`, +3.6 % on a 16K prompt**, and **`--pool-workers` below the default 9 costs
    decode** on that CPU.
  - **Second external statement of why single pairs cannot rank drafters.** Strata **#3965**, RTX 5080 / CUDA
    13.3 / engine **0.1.49 built from tag with `-DCMAKE_CUDA_ARCHITECTURES=120`** (`-arch sm_120` verified in the
    ELF - a working source-build recipe for our arch): *"the same MTP arm moved 18 % between sessions, which is
    bigger than the effect being measured"* - against a **3.3 %** DFlash2-vs-MTP effect. **18 % > 3.3 %: n>=2
    interleaved starts per arm or no rank.**
  - **The DeepSeek V4.1 pack we priced yesterday is smaller than we recorded, and the recommendation flipped.**
    The README was rewritten **today at 13:49:31Z** (commit "Update Readme"; weights unchanged since 10-23) and
    now gives **IQ1_M 231.32 GB, IQ2_XXS 248.84 GB, IQ2_XS 265.83 GB** - against **239 / 257 / 274 GB** in the
    10-24 file - with **IQ2_XXS "Recommended; closest to the base model"** at **100.0 %** of base task average
    (93.54; AIME25 100.00, GPQA-D 90.91, LCB v6 89.71) and IQ1_M at 98.7 %. `[INFERENCE]` IQ2_XXS = **231.7 GiB**
    against `D:`'s **252.8 GiB** (2026-10-20, stale): **the recommended set probably fits, and IQ2_XS (247.5 GiB)
    is the one that does not.** The fidelity conflict stays open and is now doubled: the README publishes task
    averages and **no KLD**, Strata's notes publish **+21 % / +7.3 % perplexity**, and [RD] independently notes
    the missing KLD and saturated benchmarks. The **Engram file is IQ4_NL 4.50 bpw on 196.6B params** - exactly
    the operating point **2610.31646** argues for (four-bit tables save **47-55 %** of table memory on
    DSV4.1/Qwen3.8 with **perplexity +<1.2 %**), so the Engram bytes are not where a loss should be looked for.
  - **llama.cpp merged native DSV4.1 support today (#31086, 2026-10-25T01:43:51Z) and it cannot read our pack.**
    The merged source reads *"all Engram tables in one lazily read tensor"* inside the model GGUF
    (`src/models/deepseek41.cpp:151`) and `src/llama-model-loader.cpp` has **no** `engram` handling, so the ISTA
    pack's **separate 110.6 GB Engram file** is a layout upstream does not open - which the ISTA README says from
    its own side. The flags it documents **do** exist (`-lm/--load-mode` at `common/arg.cpp:2703`,
    `-lzm/--lazy-mode` at `:2722`), so the incompatibility is the file layout, not the command line. **So
    yesterday's "a second engine exists for a 763B model" holds for the architecture, not for the download** -
    that is the most decision-relevant correction in the file. Two declared axes arrive with it:
    **`LLAMA_DSV41_SPARSE`** (default ON) and **`LLAMA_DSV41_KV_MIRROR`**, with upstream's own bot asking for
    coverage of the sparse=0 and quantised-KV paths because they *"silently bit-rot otherwise"*.
  - **llama.cpp: 25 commits, b11876, and a KV-quant declaration we did not have.** **#28633** (open, 5 comments,
    newest **2026-09-10**) reports 4-bit KV silently dropping prefill to CPU speed (**~34 t/s** vs
    **659-1094 t/s** with `-DGGML_CUDA_FA_ALL_QUANTS=ON`, RTX 3090, Qwen3.8-27B, 130K). Checked against the
    tree: the option is **OFF** by default (`ggml/CMakeLists.txt:207`), **not** passed in
    `.github/workflows/release.yml`, and appears in **only three files**, none of them a kernel - while
    `fattn.cu:524` accepts **F32/F16/BF16/Q4_0/Q4_1/Q5_0/Q5_1/Q8_0**. So the honest rule is: **a quantised-KV row
    must name the binary's FA_QUANTS**, and nothing we recorded is invalidated (our KV rows are Strata `--kv
    int8`). Also merged: **#29948** FFN gate/up + GLU fusion on the **MMQ prompt** path (56 review comments);
    **#31035** bounds unbounded `dry_sequence_breakers` (client-triggered CPU/RAM exhaustion, fixes #30833);
    **#31087** makes the DSV4 caches respect `no_alloc`; **#30820** fixes 4D quantisation with name-based expert
    detection; **#31028** merges qwen tensors on convert (**+7 % TG, +5 % prefill** for its author - a
    convert-time change, so it needs a re-converted GGUF); and three client-triggerable server crashes closed
    (**#29755** grammar recursion, **#30242** 128-level JSON nesting - which names `/v1/systemone` state as a
    crash site, **#31044** truncated `gguf_merge`).
  - **A third engine's speculative-decoding VRAM ceiling, measured with a historical control.** `warpfront/hipfire`
    **#486**: DFlash OOMs at `max_seq` 24576 on 24 GB where **AR and MTP are fine at 40960**; mechanism named as
    *"a second (drafter) model resident + tree/batch verify scratch scaling with `max_seq x (K+1)`"*; the pre-fix
    commit `7eac3c876` OOMs at 24576 and 32768 while **v0.4.3.1 passes both** (confirmed 2026-10-25T12:33Z, with
    the declared limit "loading/pre-warm and short prompts, not full 24K/32K prompts"). Together with Strata
    #3965's **567 cache slots** for DFlash2, a drafter's VRAM is now expressible: **a resident second model plus
    scratch proportional to (max_seq x (K+1))**, which on 12 GB binds far below 24K. Also new to the memory
    vocabulary: llama.cpp **#31127**, **~93 GB shmem-rss** (9x anon RSS) on 2xV100 NCCL under `numactl --membind`
    - beside physical RAM, the WDDM shared segment, AMD's GTT and cold page tables.
  - **Reddit answered with four kept symptoms, one of which is a recipe we can test.** `[RD]` *"how much
    difference does kv cache quants even make?"* (2026-10-25T12:41Z): a user on qwen3.8 IQ3_XXS via Strata, `kv
    q8` at 262K, wanting 300-400K - and the thread converges on **`8k4v`** (K int8, V 4-bit), the same string as
    Strata's own 0.1.50-era rows (`--kv k8v4 --kv-grow`). **Shortlisted as item 4 with its own local test** (two
    arms at one context, **KV bytes per token read back from the log**, plus one answer-level check). Also kept:
    **Lean-QwenFlash** (ExL3, 125B at **28-33 tok/s on 16 GB VRAM + 8 GB RAM**, one author, no repeats - a design
    to compare, not an arm), **Splash** on a 24 GB Mac (cache-aware routing 28.8 -> 43.1 -> **48.8** tok/s, with
    desk-first overlap *"token-for-token identical (11/11)"* while cache-aware routing *"changes output
    slightly"* - **the identity-vs-change distinction our own cache experiments lack**, and the same mechanism as
    Strata's +13.5 % "CPU starts on the experts it already has"), and the **"Too good to be true?"** thread
    objecting to the 2-bit DeepSeek claim on exactly the grounds §9.1 records.
  - **HN's one on-axis item is a harness claim, and by rule it is not ranked.** *"Five Qwen3.8-27B models match
    Fable 5 Using GVS5H Harness"* (2026-10-25T03:56Z, **171 points, 61 comments**) - our reference family's dense
    sibling plus a third-party harness; our 2026-10-08 census found harness and platform artifacts behind **45 of
    99** sub-perfect sessions, so this is the claim the frozen methodology exists to price, not to reproduce. Also
    read: an Apple 20B-in-flash on-device piece, and **Clara**, a decision model returning a probability per answer
    - the output shape `/v1/systemone` scores.
  - **Reddit, HN, arXiv, HF and GitHub all answered; only YouTube did not.** Ollama **0.40.11** became stable by
    **renaming the tag** (`published_at` still 2026-10-24T00:30:13Z, `prerelease` now false, changelog still
    pointing at `v0.40.11-rc0`) - **fifth dating trap**; two open Ollama issues are memory-shaped (a **3 s
    free-memory probe deadline** that returns stale VRAM around loads, and **prefill chunk shrinking against a
    Metal watchdog** - the third engine choosing chunk size to stay inside a GPU-kill threshold). ComfyUI still
    **v0.42.1** (three commits, one lowering MOSS peak memory). Colibri **no release in 19 days**, `main` frozen
    at `e0db083cdc`, `dev` at **`7bbea341bb`** with **#2376** (DSpark verify depth from confidence, per-step MTP
    depth) and **#2359** (*"qwen36 CUDA chain: round the float16 KV rows in the rope's launch"* - another reason a
    Qwen3.6/3.8 row names its engine). HF: **no new first-party ggml-org GGUF, second day**; Nemotron Bolt E4B
    moved revision with identical sizes; **`Nanbeige4.3-33B` appeared 2026-10-24** with **eight GGUF ports in
    12 hours** but is **dense** (52 layers, 7168 hidden, 512K window) so ~20 GB at Q4 with no `--cpu-moe` path -
    recorded so interest is not mistaken for suitability.
  - **Shortlist, cheapest first**: (1) read **`GPU Adapter Memory\Shared Usage`** through one resident arm
    (unchanged four days, still cheapest, now with four siblings to compare); (2) the **pinned-vs-fresh copy
    microbench** on our card (unchanged); (3) **the 0.1.50 bump as a defaults experiment** - the target moved, so
    this is now the highest-information item, declaring page-file/commit, `--vram-reserve-mib 1536`, MTP off,
    free VRAM per request, `STRATA_ADAPT_OVERLAP` read from the log, **plus prompt chunk and the engine version as
    the determinism variable** (gated on Kevin, 120 digests); (4) **`--kv k8v4` vs `--kv int8` at a fixed
    context** with KV bytes per token read back (new, needs >= 0.1.48, so it rides behind 3); (5) the
    **mlock/TTFT check on b11876 as two arms** (graphs on / `GGML_CUDA_DISABLE_GRAPHS=1`, now declaring the
    binary's **FA_QUANTS**); (6) the **`--moe-cache-cpu-share` sweep** at rungs 0 and 5,376 (unchanged, needs a
    build from the PR); (7) **Qwen3-Coder-30B-A3B 16.75 GiB** on the 414-check metric (unchanged). Nothing
    scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (now 0.1.50, a new download, and the app no longer
    ships an engine inside the installer); the **DeepSeek IQ2_XXS download** (248.84 GB, "recommended", 100.0 %
    recovery - **Strata-only as published**, §4.1); Flint's 21.78 GiB and the b11799+ build; Qwen3-Coder
    16.75 GiB; the two model licences.

- **2026-10-26, shortlist audit: what the last two weeks proposed and nobody ran.** `SHORTLIST-2026-10-26-untried.md` reconciles 12 scans against 9 executed items and lists the remainder ranked by leverage per cost, including four things no feed of ours covers (convrot vs nvfp4 on weights already on disk, the cfg/negative/sampler assumptions baked into every image row, the 9B's own strength ladder, and a local VLM judge). Read it before picking the next experiment.
- **2026-10-24, daily scan: Strata puts a 763B model on a 12 GB card, and the memory gaps turn out to be page
  tables.** `NEWS-2026-10-24.md`, written against `NEWS-2026-10-23.md`, window **2026-10-23T15:10Z ->
  2026-10-24T15:45Z** (~23.5 h). Reading only - nothing downloaded, installed, built or run, no engine started, no
  inference, no benchmark, **`ai_bench` untouched**, one YouTube caption file fetched as text (WSL started for
  `yt-dlp` and shut down afterwards; `.wslconfig` unchanged).
  - **Strata `v0.2.4` published 2026-10-24T02:18:52Z, `prerelease: false`, and the Qwen engine did not move.**
    Assets confirm it rather than the prose: every `strata-engine-0.1.48-*` package is re-attached, the app
    installers are still `Strata-0.2.3-*`, and the only new files are `strata-control-0.1.49.2-*` and
    `strata-dsv41-0.1.49.2-{windows-x86_64-cuda-cuda13, linux-x86_64-cuda-cuda13, linux-x86_64-hip-rx9070}`.
    The body carries **three** sections under that one tag (0.2.4.2, a `0.2.4.1` blockquote, and 0.2.4), so the tag
    was rewritten in place and `published_at` still reads 02:18:52Z - the **fifth dating trap** in two weeks.
  - **What it adds is DeepSeek V4.1-Flash on one 12 GB card with 46-64 GB of RAM - this box's shape**, in three
    sizes from `ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-GGUF` (created 2026-10-23T09:43:05Z, sha `cb02422c90`,
    153 likes): **IQ1_M 239 GB, IQ2_XXS 257, IQ2_XS 274**, all sharing a **103.0 GiB IQ4_NL Engram table**. Vendor
    fidelity lines are quoted with the download because the trade is real: IQ1_M is **perplexity +21 % (KL
    0.217)**, IQ2_XS is **+7.3 % (KL 0.107)**. `[INFERENCE]` only IQ1_M fits `D:`'s **252.8 GiB free as measured
    2026-10-20 - stale, must be re-read**.
  - **The rows are on our card and they are prompt-dominated:** *"RTX 5070 12 GB, 64 GB RAM - about 5 tokens/s
    (code), 231 tokens/s at 8K"*; the RAM expert store gave **4.3-4.9 tok/s where memory-mapping gave 1.8-2.2 on
    the same PC**; *"reads long prompts layer by layer in big chunks instead of 16 tokens at a time"* took a
    200-token prompt **3.6 -> 6.4 tok/s**; prompts over ~3,700 tokens skip work the last 20 layers cannot use
    (**16K ~34 % faster**, top-1 unchanged in **99.5 % of 799 positions** - an approximate method with its own
    divergence measured); new **AVX-512 Zen 4/5 CPU expert rows** took decode **4.08 -> 5.11 tok/s (+25 %)** and
    prompt +26 % on a Ryzen 5 7600 + RTX 5070, *"identical text in all six runs"*. **DSpark (spec decoding) is off
    by default on 12 GB cards and gave no gain on our card's host** (4.64 off vs 4.33 best on), which is our own
    MTP result from the other side.
  - **#3952 is the hazard the bump inherits, and it is a same-machine A/B.** 0.1.46 at 262K ctx drives the card to
    **0 MiB free**, captures verify windows at **61 -> 49 -> 28 -> 13 -> 0 MiB**, and restarts; 0.1.43.1 with
    identical flags runs **seven rounds to 238,735 prompt tokens with zero warnings**; the second A/B (engine
    binaries swapped, configs untouched, `--vram-reserve-mib 700` confirmed in the log) reproduces it as six
    warnings. Raising the reserve to **1094/1728 stops the spiral** - so 0.2.3's new **1536 MiB default** masks a
    regression rather than being a tuning preference. **New declaration item: free VRAM per request at long
    context.**
  - **#3966: 0.1.48 is +15 % single-card and −19 % on a layer split**, and prints *"`STRATA_ADAPT_OVERLAP=1` is
    off: not on a layer split"* **while `--layer-split 28` is active** - the guard misreads the configuration, so
    the one variable that could recover it is silently disabled. Its expert-cache fit warning also shrank
    **4041 -> 3918 slots at the same `--expert-cache`** (declared-vs-granted, third instance).
  - **#3321 is the day's best mechanism: cold page tables, not the bus.** A 497K-token conversation turn shows
    **99.9998 % prompt-cache reuse** and still costs ~8 s; the microbench on the same GPU puts **pinned reused at
    26.3 GB/s**, **pageable reused 21.3**, **pageable fresh 2.28**, **fresh pre-touched 22.3**, against a
    **26.8 GB/s** PCIe probe - and the production **2.4 GB/s** park line matches the fresh cell. Cause: 16 MiB
    `std::vector` segments allocated per stage per turn under `MALLOC_MMAP_THRESHOLD_=1MiB`, paying a 4 KiB fault
    plus a per-page pin. Simulated fix: **11.44 s -> 1.47 s pinned-reuse -> 0.40 s with one thread per GPU.**
    Consequence for us: **a copy rate is a property of the allocation pattern**, so any bandwidth claim from this
    box must say whether the buffer was pinned and whether it was fresh.
  - **#30966 gives the expert cache a `--moe-cache-cpu-share` knob plus `scripts/moe-cache-tune.py`**, and its own
    numbers say the sign depends on capacity: 6464 MiB share 0 -> **24.2 t/s**, share 0.95 -> **47.6**; 19392 MiB
    share 0 -> **65.5**, share 0.95 -> **54.1**. A 2080 Ti 11 GB tester gets **23.5 -> 51.9 -> 64.5** as share
    rises at 2752/6784 MiB against a 42.11 baseline with no cache - *"it finally makes the expert cache useful"*.
    **#30594** would read `--moe-cache-profile <file.strp>` - **Strata's own STRP format, which we hold a learned
    196,632-byte file of** (48 layers x 512 experts, 2026-10-16, sha `3acf05d1...` vs shipped `8f59b4aa...`) -
    and upstream's bot review objects that the format's producer is an external repo.
  - **llama.cpp merged 22 PRs, newest tag b11853, and one of them is a hazard on our card family.** **#30804
    "CUDA: chunk graphs to amortize graph launch"** (+ #31053's build fix) merged 2026-10-23T20:42/18:49Z, while
    **#27330** (13 comments, updated today) documents **Xid 8 / RC watchdog on an RTX 5090 Laptop sm_120** and a
    Windows 11 **RTX 5080** dying with **`0x133 DPC_WATCHDOG_VIOLATION` in `nvlddmkm.sys`**, workaround
    **`GGML_CUDA_DISABLE_GRAPHS=1`**. Also merged: **#26631** (`MUL_MAT_ID -1` skip index), **#31081** (deny
    `-sm tensor` where MoE amax rescaling is on - which in effect blocks **#30499**), **#30965** (qwen4exp QSA
    without the kq_mask), **#31097** (minimax-m3 dropped a per-expert **NVFP4 scale** -> garbled output). And
    **#31102** now adds `longPathAware` for Windows exes, fixing **#30935** - the HF-cache path >260 chars bug.
  - **Ollama `v0.40.10` is stable** (2026-10-23T15:03:59Z) with **Nemotron 3.5 Bolt E4B**, a Gemma-4-based VLM
    with 128K context that **ships a DFlash draft**; **`v0.40.11-rc0`** (2026-10-24T00:30:13Z) bumps llama.cpp to
    **b11845** and lets `vllm-d3` accept an **empty state**. Pin stays **0.40.6**.
  - **Colibri merged eighteen PRs into `dev`** (batch #2330, 2026-10-24T00:18:46Z) including qwen36 and latent KV
    in **f16**, multi-conversation **KV_SLOTS** on both chains, and - the line that matters - **#2325 "windows: the
    RAM kimi_k3 and deepseek_v4 size from is bounded by the commit too"**: the Windows commit ceiling in a third
    engine. `main` still `e0db083c` (2026-10-17), no release in 18 days.
  - **Hugging Face produced one new first-party GGUF**, `ggml-org/NVIDIA-Nemotron-3.5-Bolt-E4B-GGUF` (created
    2026-10-23T15:35:59Z; BF16 14.02 GiB, Q8_0 7.48 GiB, `dflash-...-NVFP4.gguf` 0.56 GiB), the first since
    10-22. Core packs unchanged, the Qwen3.6 reference **third consecutive day** at `7878dc9a90`. Two more empty
    or mislabelled repos recorded so they cannot become facts: `smalinin/MiniMax-M3.1-Flash-Q2_K-GGUF` (**no
    weights**) and `ReadyArt/Wicked-Stuff-26B-A4B` (a finetune, not an architecture).
  - **arXiv did not advance at all: zero new cs.CL/cs.LG listings**, the same **222 dated 2026-10-22** and the same
    watermark **2026-10-22T17:59:51Z** as yesterday. Four of yesterday's unread papers were read instead, and
    2610.31309 is the one to keep: **PLE is 35.2 % of a Gemma 4 E4B's parameters** and a token-shared code tuple
    decodes per layer at **~100x PLE compression** - directly relevant because Qwen3.8-Flash-Next is a PLE model
    and Strata exposes **`--ple-io mmap`**.
  - **Per platform.** **[YT]** no upload in ~24 h surfaced; mined **Kai, 2026-10-22**, 1712 s, which teaches the
    distinction our notes blur: `--n-cpu-moe` moves **whole expert layers** (paying rent on 502 of 512 experts
    nobody routed) while the cache is **per-expert** - so a `-ncmoe` arm and a `--moe-cache-mib` arm are different
    experiments. Second-hand, one prompt, no repeat count. **[RD] returned 200 with 25 dated posts** after
    yesterday's 403; keep **Gyro's** closed-recipe table (it is the quant behind Strata's "Gyro-S" RTX 5070 row and
    is **not interoperable** with EXL3), the ISTA geometry (763.2B total, 384 routed/6 active, 196.6B Engram), the
    page-cache load numbers (21 GB model **5.6 s** cached vs **13.7 s** disk-bound), and a third independent
    hybrid-cache implementation (`capy-flash`, two RTX 50 cards). **[HN]** 898 stories, 7 keyword matches,
    **zero local-LLM** in ~24 h.
  - **Scan state: CORRECTED - today's run did not hang either, and the "hung child" is the scan session itself.**
    While this file was being written the run was still in flight (`Last Result 267009` = `SCHED_S_TASK_RUNNING`,
    log ending `Working...`, child `omp.exe` 270136), and it was read as a third consecutive failure. It was not:
    the log now ends **`daily news scan exit 0` at 07:38:01** followed by **`verify OK: NEWS-2026-10-24.md
    present`**, `NEWS-2026-10-24.md` was written **07:36**, `LastTaskResult` is **0**, and **PID 270136 is gone**.
    The same mistake as 10-23, one day later: the note-writing session cannot see its own exit, so a live `omp.exe`
    with a few seconds of CPU is the writer, not a survivor. **Tomorrow's 07:30 run is therefore not blocked** and
    nothing needs ending. Rule for the next file: judge the run only after the `exit N` line exists, and never from
    the task's `Running` state inside the run.
  - **Shortlist, cheapest first**: (1) read `GPU Adapter Memory\Shared Usage` through one resident arm
    (unchanged, still cheapest); (2) **the pinned-vs-fresh copy microbench on our card** (new, no download,
    throwaway script in the ComfyUI venv) - it decides whether our 60-70 % of measured bandwidth is kernels or
    page faults; (3) mlock/TTFT on **b11853 as two arms**, graphs on and `GGML_CUDA_DISABLE_GRAPHS=1`, since that
    download now carries #30804 and #27330 says graphs can hang sm_120; (4) `--moe-cache-cpu-share` at rungs **0
    and 5,376** with share **0 / 0.5 / 0.95** under `--cpu-moe`, naming the build because SLRU moved at b11732;
    (5) `Qwen3-Coder-30B-A3B-Instruct` Q4_K_M **16.75 GiB** on the 414-check metric; (6) the **0.1.48 bump as a
    defaults experiment** - now five declarations, and the download is unchanged because 0.2.4 ships 0.1.48 byte
    for byte; (7) score our learned **`.strp`** hot set against the cache behaviour the log reports (merges
    yesterday's SPARE item with #30594's format). Nothing scheduled.
  - **Gated on Kevin**: the candidate tests; any Strata bump (120 pinned digests); the **239 GB DeepSeek IQ1_M
    download** (largest this lab has faced, worst published fidelity of the three sets, `D:` free space stale);
    Flint's 21.78 GiB and the b11799+ build; Qwen3-Coder 16.75 GiB; the two model licences. (The hung PID 270136
    is **no longer an item** - it exited on its own, see scan state above.)

- **2026-10-23, daily scan (the first full-day window in three): Strata shipped twice, and its first-hand row is
  on our card.** `NEWS-2026-10-23.md`, written against `NEWS-2026-10-22.md`, window
  **2026-10-22T16:20Z -> 2026-10-23T15:10Z** (~22.5 h). Reading only - nothing downloaded, installed, built or
  run, no engine started, no inference, no benchmark, **`ai_bench` untouched**, one YouTube caption file fetched
  as text.
  - **Strata `v0.2.3` published 2026-10-23T07:44:52Z** (`prerelease: false`), engine packages **0.1.48**
    (0.2.2 had 0.1.47), app 0.2.3; **`v0.2.3.1` at 13:45:22Z** with Control 0.1.48.1 and **no engine or app
    change**. The row that applies here, verbatim: *"On an RTX 5070 12 GB PC (Gyro-S, first-reply speed, 5
    rounds, median): the app's Work profile now uses 5 CPU workers and keeps 1536 MiB of video memory free, and
    the answer speed rose from 31 to 45 tokens per second"* - **an app-default change against the 0.2.1 app**,
    not an engine decode row, and not comparable with our per-request lines. Conversation cache now **sized
    from free memory** (#3493: 40 % above a safety floor, max 8 GiB, line in the log). DFlash2 drafting is
    opt-in Terminal-only (`--drafting dflash2`, auto = MTP). Intel Arc became a released package. Release's own
    caveat: two runs of one prompt can differ at near-tie words, so text identity across this bump is void.
  - **The bump gate closed from the vendor's side, and the cause was the page file.** #3683 **closed
    2026-10-23T07:14:14Z** after *"raising the page file (commit-limit warning) and `--vram-reserve-mib` 700 ->
    1536"* - i.e. **free commit**, the same ceiling this lab measured 2026-10-22 (commit 25.7 -> 0.84 GiB under
    one resident arm while free physical read 15 GiB). **1536 MiB is now the shipped default.** #3710 remains
    open; #3725 (WDDM shared segment, patch inside) moved a timestamp and nothing else.
  - **A bump with MTP on has a known, version-independent failure.** #3813: `verify: layer N never rang` /
    CUDA 717 in the verify window or MTP draft, *"every engine version from 0.1.41 to 0.1.48"*, pattern
    *"after every engine restart request #1 succeeds and request #2 fails"*. It cannot be blamed on a bump and
    cannot be excluded by one - declare **MTP off** for the throughput row. And #3844: `--spec 5` measured
    +6.1 % decode on an **RTX 5060 Ti / sm_120**, but `tune_knobs` caps the range at **[3, 4]** - the
    declared-versus-granted problem again.
  - **The mlock fix's tag boundary is now exact.** `#30926`'s merge commit `36cbf415` is **not** in b11821
    (`behind_by 3`) or b11823 (`behind_by 1`); **b11826 (2026-10-22T18:56:50Z) is the first tag containing
    it**, newest is **b11838 (2026-10-23T13:37:01Z)**. So the item is "one tag **>= b11826**", not b11820 - and
    release bodies carry no commit list, so only the compare API settles it.
  - **llama.cpp: 14 merges, none on MoE/VRAM.** The one on an axis of ours is **#30663 "Extend probabilistic
    sampling for DFlash2 drafts"** (05:45:37Z) - the drafter now samples, so a DFlash2 result does not cross
    this build boundary; **#30969** fixes a `ggml_time_us` overflow, a field our runner quotes. Adjacent and
    memory-shaped: **#30987 closed 2026-10-23T06:40:56Z** - with `--load-mode none`, CPU-kept experts occupy
    **GTT**, so it OOMs *"while VRAM stayed not full"* and *"the more experts I pushed to CPU, the more demand
    of GTT"*. That is the **AMD twin of the WDDM shared segment**: a third ceiling that no number the engine
    sizes itself from can see.
  - **Ollama `v0.40.9` is stable** (published 2026-10-22T01:33:10Z; yesterday's file had it as `-rc1` - the
    tag was renamed, the fourth dating trap) and it carries **`d3`, vLLM Semantic Router's decision models, 2B
    / 4B / 9B / 27B**, driven with `--ask`, plus **Flint on Linux and Windows** - the macOS-only gate is
    lifted. It is a second first-party path for the decision track (installed pin stays 0.40.6, not re-read).
  - **ComfyUI** unchanged at v0.42.1 but **#17196 "Fuse and strip the Flux2 VAE through comfy-kitchen"**
    landed - the file our klein arm stages is exactly what such a step rewrites. **Colibri** `main` still
    frozen at 2026-10-17, no release, but `dev` added **bounded KV rings for sliding-window layers** (#2316,
    #2315) - the ref a probe builds from stays a declared variable.
  - **Hugging Face: no new first-party GGUF** (ggml-org's newest are still the two created six seconds apart
    on 2026-10-22). `ThinkingCap-gemma-4-26B-A4B-it-GGUF` appeared with **IQ4_XS 12.66 GiB / Q4_K_M 15.84 /
    Q6_K 21.70 / Q8_0 25.02**, and `boro64/Ternary-Nemotron-3.5-Lightning-30B-A3B-GGUF` has **4 files and no
    weights** - recorded so an empty repo cannot become a fact. Core six packs unchanged, second day.
  - **arXiv advanced a full day: 222 new cs.CL+cs.LG listings dated 2026-10-22** (300 fetched: 222 / 78 split;
    watermark 2026-10-22T17:59:51Z). The paper of the day is **2610.31479** on Apple Silicon: **KV pruning up
    to 1.75x on Apple but able to reduce throughput on desktop NVIDIA**, **all evaluated speculative decoding
    methods reduce throughput on Apple despite 2-6x on server GPUs**, and the sentence that is this lab's own
    rule - *"a reported speedup is not a portable property of a technique alone but a joint function of
    technique, runtime, hardware contract, and workload regime."* Also **RIFT** (draft-model KV compression,
    "decode staleness"), **Gandalf** (SSD KV offload write endurance), **BeNice!** (looped models' KV sharing),
    **low-bit n-gram embeddings** (DeepSeek V4.1 Flash allocates 196B params to Engram tables).
  - **Per platform, which each answered differently.** **[YT]** no upload in 48 h, but one mineable video -
    Running Local, **2026-10-09**, 580 s, second-hand: expert cache closes *"a bit over 40 %"* of Strata's gap
    (22.4 -> 49.4 vs 85.8), prompt **249 -> 206** with cache against Strata's 2,320, and the testable claim
    *"with experts in RAM, llama.cpp's MTP made decode 27 % slower"*; its "cache only acts at <=32-token
    batches" claim **conflicts with our q2 prefill gains** and is recorded as a conflict. **[RD]** returned
    **HTTP 403** to RSS and both JSON endpoints from this box - four titles, no dates, so **no ranked item**.
    **[HN]** three keyword matches in 200 stories, **zero** local-LLM stories in 22.5 h.
  - **Scan state: the 07:30 run hung and is still alive.** `Last Result 267009` is **`0x00041301`
    (`SCHED_S_TASK_RUNNING`)**, not an exit code; `omp.exe 64644` (07:30:02) has **2.5 s of CPU in three
    hours**, the log ends `Working...`, the tree is clean, and it wrote no file. `ExecutionTimeLimit` is
    `PT1H30M` but the child survived it, and `MultipleInstancesPolicy` is **`IgnoreNew`** - so **tomorrow's
    07:30 run will be skipped while it lives**. Ending that PID or editing the task is a system change, so it
    is listed as gated, not done. This file therefore uses the **plain name** `NEWS-2026-10-23.md`; the 10-22
    `a` suffix existed because an armed run was about to write the plain one, and the marker check in
    `verify-scan.ps1` cannot tell two timestamp-fresh files apart.
  - **Shortlist, cheapest first**: (1) read `GPU Adapter Memory\Shared Usage` through one resident arm
    (unchanged, still cheapest); (2) **MTP on/off at rungs 0 and 5,376** on staged weights - settles the
    video's 27 % claim against our +31.2 %/-7.3 % wall result and the Apple paper's regime argument; (3) the
    mlock/TTFT check on **b11838** with first-request TTFT before warmup and RSS at load; (4)
    `Qwen3-Coder-30B-A3B-Instruct` Q4_K_M **16.75 GiB** on the 414-check metric; (5) **the 0.1.48 bump as a
    defaults experiment** - pagefile/commit, `--vram-reserve-mib 1536`, 5 workers, conversation cache auto,
    MTP off, both versions read back (gated on Kevin, 120 pinned digests); (6) the cliff test with
    declared-vs-granted readback, now with a third argument from GTT; (7) SPARE's routing-entropy ranking.
    Nothing scheduled.

- **2026-10-22, resource state audited after two orphan incidents; no reboot needed, and here is when it would be.**
  Asked whether to free memory as in the past. Measured first: **commit limit 71.5 GiB, free 27.5 GiB, physical free
  38.5 GiB** - floors are 9/8, so nothing was starving. But the top commit holder was a **leaked orphan**: the ComfyUI
  desktop app had exited (code 0) twice today and left backend pythons with **3,093 MiB of commit and ~1.9 GiB of
  VRAM** and no Electron shell. Killing the tree returned **commit 27.5 -> 30.6 GiB and VRAM 1948 -> 1678 MiB** -
  exactly the orphan class the 2026-10 notes describe (six orphaned servers). The rest is legitimate: dwm 1.7 GiB,
  nvcontainer 1.6 (driver), vmmemWSL 1.0, omp 0.9+0.9 (this session), DellOptimizer 0.8 - discretionary total ~1.5-2
  GiB, which is what a reboot-with-nonessential would buy at the cost of a session.
  - **When a reboot IS the right move:** only when a specific run needs commit that cannot be freed otherwise. The
    arithmetic: one llama.cpp resident arm consumed **~24.9 GiB** of commit today (25.7 -> 0.84), so from 30.5 GiB free
    it lands at **~5.6 GiB, under the 8 GiB floor**. Levers in order: close Chrome (~0.6) + Dell agents (~1.4) +
    `wsl --shutdown` (~1.0) ~ 3 GiB, which is enough; then a smaller cache/context; reboot last, not first.
  - **New routine, `python orphan_check.py` before anything that loads a model**: lists every listening lab port with
    its owning pid and commit, the top commit holders, free memory and VRAM, and exits 1 if any lab port is listening.
    Written because a dead UI is not a dead engine - that bit twice today (the ComfyUI orphan, and the q7 contamination
    where a stale 0.1.40.3 server answered for the 0.1.47 arm).

- **2026-10-22, q7: engine 0.1.40.3 vs 0.1.47 on the same pack - text identical, no speed gain, and a contamination
  I caught.** `Q7-STRATA-BUMP-AB-2026-10-22.md`. Both arms load (50.4 s / 47.0 s) and answer
  **`2, 3, 5, 7, 11` on every request**; decode **67.9 vs 55.3 tok/s** mean with 0.1.47's spread (45.5-68.3)
  overlapping the baseline, so "no speed gain" holds and "0.1.47 is slower" does not at n=3; MTP accepts 43-48 of
  46-49 drafts on both. Commit after load 11.8/11.7 GiB, so prediction 5 was wrong: the earlier 7.0 GiB was
  environment-specific.
  - **Three of my own numbers were artefacts**: 14.0 tok/s was one 24-token request cut at the reasoning budget;
    10-11 tok/s came from a **stale 0.1.40.3 server answering both arms**; steady state is **45-73 tok/s**.
  - **Contamination and the guards it forced**: `proc.terminate()` kills the `cmd /c strata.cmd` wrapper but not its
    python/engine children, so a leftover server owned the port and made "identical answers" trivially true. The
    runner now uses **a distinct port per arm**, **refuses to run if the port is busy**, **asserts the served model id
    equals the config's `model_name`**, and **tree-kills whoever still owns the port**.
  - Verdict: the bump is **text-neutral and speed-neutral on this pack**, so 0.2.2/0.1.47 is justified by its issue
    fixes (pool-workers, own-GGUF import, vram-reserve, the WDDM shared-segment patch), not by throughput here - and
    the pack needs no answer-level re-baseline.

- **2026-10-22, Strata 0.1.47: our GGUF is not a Strata model at all, and an existing pack serves on the new engine.**
  Two results from resuming the LLM track, both written up in `STRATA-0.1.47-FIRST-LOAD-2026-10-22.md`:
  - **#3699 cannot apply to our reference.** `strata models import --plan` on our staged Qwen3.6 Q4_K_M refuses it
    before any expert check: *"this model type is not supported by the Strata engine (add it as a Custom model API with
    llama-server instead); this is not a model size Strata knows"*. So the Q4_K-vs-Q6_K question is unreachable, and
    the 2026-10-21 note that Qwen3.6 "loads and serves on Strata 0.1.46 at 32K" **cannot have been this file** - it
    must have been a pack.
  - **Engine 0.1.47 staged without touching AppData**, via `STRATA_COMPONENTS_DIR` pointing at
    `ai_bench/staged-strata-0.1.47/components`; Strata's own inventory confirms `installed 0.1.47 windows-x86_64-cuda`.
    The existing `q2_0` pack config, with **only `exe` and `port` changed**, plans identically (28 args, no notes) and
    serves: *"filling the GPU's expert cache (2135 experts, 2.75 GiB of VRAM)"*, context 65536, then a request at
    **14.0 tok/s decode with 11 drafts offered and 9 accepted** - so **MTP does fire on Windows on this path** (it is
    the qwen36 GGUF path where it does not). VRAM 10.3 GiB, WDDM shared segment **2.93 GiB**.
  - **Gate finding:** that configuration leaves **7.0 GiB commit headroom, under the 8 GiB floor**, while free
    physical reads 28.1 GiB - it would trip the gate, so any bump measurement on this pack must record the trip or
    free commit first.

- **Standing rule (Kevin, 2026-10-22): check for security patches DAILY.** Alongside the tool-version check. The
  check is `python C:/Users/kevin/local-llm-lab/patch_check.py` - one script, same output every day, exit 1 when a
  Django pin is behind the newest patch on its own branch. It covers every `requirements*.txt` under Dropbox that
  pins Django plus the installed Django in the WSL bfa venv, each project's branch-last patch and whether that
  branch is still supported (endoflife.date), whether nginx exists here at all plus its upstream stable/mainline,
  and the engine versions already tracked (llama.cpp, Ollama, ComfyUI, Strata). It writes `patch-report-<date>.json`.
  **Distinction that matters:** a patch inside a dead branch is hygiene, not support - patching 3.0.4 to 3.0.14
  fixes six known CVEs but 3.0 is still EOL, so the real fix is a supported branch.
- **2026-10-22, the Django patch verified two ways, because the suite is not green and that needed settling.** After
  `~/bfa` went to 5.2.18 the full suite read **1107 passed, 226 failing/erroring** - far too many to attribute to a
  patch, so it was not attributed, it was measured:
  - **Identical failure sets.** Ran the whole suite on **5.2.18** and on **5.2.12**, capturing every failing test id
    (`-rf --tb=no`), and compared: **226 ids on each, `comm` empty in both directions**. The bump changes no test's
    outcome; 46 of the errors are missing optional deps (selenium, playwright, fuzzywuzzy) in stray `scripts/` and
    `static/` files. The project also carries `PLAN_unfixed_issues.md`, so failing tests are its known state.
  - **Live requests on the patched build**: `/` 302, `/admin/` 302, `/api/` 401, `/health/` 404 - no 500s, with
    Postgres connected from `.env` and `manage.py check` clean. So the app boots and serves; the suite's red is
    pre-existing.
  - **Correction to this file's own earlier note:** a first run reported "66 passed, 3 failed" - that was `--maxfail=3`
    stopping early, not the suite result. Full-suite numbers are the only ones worth quoting.
  - Venv left on **5.2.18** (patched), requirements pin agrees.

- **2026-10-22, security patches applied in full.** WSL Ubuntu 24.04: **39 security-pocket packages** installed via
  `unattended-upgrade` (dry run first; `apt list --upgradable | grep -ci security` went 39 -> **0**, `dpkg --audit`
  clean, `apt-get -f install` dry run clean). Windows: **0 pending** updates from `Microsoft.Update.Session`
  (queried, not installed - an OS reboot would kill the session). nginx: **not installed on this box**, so nothing to
  patch. Django: **ten requirements files bumped to the newest patch on their branch** - WSL `~/bfa` **5.2.12 ->
  5.2.18** (installed in the venv, `manage.py check` clean, and the app's stated "verified runtime 4.2 LTS" note is
  stale), `!PROJECTS/bfa` 5.1.6 -> 5.1.15, `!CLIENTS/VITA/bfa` and `bfa-1` 4.1.1 -> 4.1.13, `GitHub/bfa` 4.1.1 ->
  4.1.13, `df` 3.0.4 -> 3.0.14, `GitHub/mm` 3.0.6 -> 3.0.14, `django-postgres-boilerplate` 2.2.10 -> 2.2.28, three
  `vitaexplorer.com` copies 1.5.4 -> 1.5.12, and three 2014-era projects (1.7.1 -> 1.7.11, 1.8 -> 1.8.19, 1.6.6 ->
  1.6.11). Every edited file has a `.bak-20261022` beside it. **Nine of those branches are EOL** (3.0 since 2021-04,
  4.1 since 2023-12, 5.1 since 2025-12, 1.x since 2014-2017) so they still need migration, which is a separate job.

- **2026-10-22, Strata 0.1.47 staged (the bump's prerequisite), and #3699's mechanism corroborated in shipped
  source.** Release **v0.2.2** (2026-10-21T11:10:21Z, not a prerelease): engine
  `strata-engine-0.1.47-windows-x86_64-cuda-cuda13.tar.gz` **580,428,476 B, sha256 `59833d875b2f3807…` MATCH**, control
  `strata-control-0.1.47-windows-x86_64.zip` **72,195,109 B, `91dc0a8adda3d4b5…` MATCH**, both in
  `ai_bench/staged-strata-0.1.47`. `engine-component.json` reports **0.1.47**, archs including **sm_120** (the CUDA 13
  asset §1.2 asks for), 266 help lines of pack flags. **`control/setup.py` builds with `-DSTRATA_Q6K_EXPERTS=ON`** -
  the exact flag in #3699's refusal message - so Q6K-expert builds are the default and a Q4_K down needs the issue's
  patch. **The load test is not a one-liner**: the qwen36 path is the control server (`serve/server.py`, `--native`/
  `--pack`), so reproducing #3699 means configuring and starting it - i.e. the first real step of the bump, which is
  hours plus a re-baseline. Nothing was run; staging only.

- **2026-10-22, the WDDM shared segment measured on this box: 17.8 GiB, not "nothing near it".** From `NEWS-2026-10-22`
  §3.1 (Strata #3725): under WDDM every page-locked GPU-mapped host buffer counts against the GPU's shared segment,
  capped at about half of RAM, and commit does not show it. Measured here with counters plus one resident arm
  (llama.cpp b11810, `--cpu-moe --moe-cache-mib 5120 -c 131072`): **`Shared Usage` on the NVIDIA adapter 163 MiB at
  rest -> 17,941 MiB under load**, reproduced at 17.63 GiB then 17.81 GiB. Against the predicted ~31.7 GiB cap that is
  **~13.9 GiB of headroom**, so the earlier "nothing we have measured comes near it" was too comfortable. The 24 GiB
  pin attempt that floor-tripped now has a mechanism, and plain `--cpu-moe` charges the same segment on Windows.
  **Commit headroom, not RAM, is the binding gate**: 25.7 -> **0.84 GiB** free commit under one resident arm, which is
  why the 8 GiB commit gate trips while free physical still reads 15 GiB. Full numbers:
  `WDDM-SHARED-SEGMENT-2026-10-22.md`. The death itself stays unreproducible here: it needs Strata's `strata-q36:`
  loader, which our installed engines (<= 0.1.41) do not have.

- **2026-10-22, second scan (the fixed wrapper's first run), and the day's one unblocking merge.** Reading only -
  nothing downloaded, installed, built or run, no engine started, no inference, no benchmark, nothing under
  `C:/Users/kevin/ai_bench` read or touched; captions fetched as text for two videos. Window is **~2.5 h**
  (15:40-16:20Z), since `NEWS-2026-10-22a.md` was written at 05:20 local. File:
  **`NEWS-2026-10-22.md`**, and both files coexist on purpose.
  - **The wrapper fix is proven on the scheduled path's own command, not by a hand test.** The task fired
    **10/22 07:30:01**, exited **2** on the `\"`-argv split, and `verify-scan.ps1` refused the preserved 05:20
    file - already recorded above. **This run started 07:44:29 from the same
    `tools/daily-news-scan.cmd` and received the entire standing instruction as arguments**, including the
    single-quoted `yt-dlp` example, so `ebee6bb` holds; **tomorrow's 07:30 run is the first scheduled one
    carrying it**, and `Next Run Time: 10/23/2026 7:30:00 AM`, `Status: Ready`. No disarming needed.
  - **`#30926 "Fix #30793"` MERGED 2026-10-22T14:00:59Z** (merge commit `36cbf415f1c72c199e956c00fed0418f22ca53f2`,
    **one file, +14/-6, zero comments**), and **`#30793` closed 14:16:22Z**. It locks **every distinct buffer the
    tensors were allocated in**, i.e. each chunk of a >4 GiB split host buffer, instead of skipping `mlock`. The
    reporter had confirmed it on **10-21T15:25:00Z** ("Yes fixed"). **The newest tag is `b11819`, published
    12:53:52Z - 67 minutes BEFORE the merge**, so the shortlist item changes from "needs an unmerged branch" to
    **"run one tag >= b11820"**, declaring **first-request TTFT before any warmup** plus **RSS at load** (the
    regression moved residency: ~300 GB -> ~270-280 GB at load, then faulted back in during the first prefill).
  - **The WDDM ceiling now has both sides measured.** Strata **#3725** (13:30:50Z, patch inside, 0 comments,
    unmerged): the engine sizes its pinned complement from **commit capacity**, which cannot see the WDDM shared
    segment; **14.81 GiB pinned, then a 26 KB `cudaMalloc` fails** and the message is
    `prefill: the token id buffer (out of memory)`. The segment is charged **on every CUDA device a page-locked
    buffer is mapped into** and is **~half of RAM** (~15.5 GB on a 31 GB box; the reporter clamps to **10.97 GiB**
    with a DXGI `QueryVideoMemoryInfo(NON_LOCAL)` patch and is READY in 25 s). With `FreeToken` #55's
    13.77-13.82 GB on a 32 GB box, the rule has two independent measurements - and **our once-tried 24 GiB arm
    tripped on physical RAM, not on this**, so nothing recorded is invalidated; the ~31.7 GB `[INFERENCE]` for
    this box stands, and the cheap test is the **`GPU Adapter Memory\Shared Usage`** perf counter.
  - **The same class has a measured cliff.** `jesdga95/basalt` **#21** (09:15:10Z): a **~1.0-1.3 GiB** plan
    shortfall drops the **entire 64.69 GiB** resident copy, 100 % of experts go to SSD, and decode falls from the
    previous pin's **50-61 tok/s to 2.4 cold / 8.3 warm**. So "a budget 1 GiB too small" may be **a different
    configuration, not a point on a curve** - and nothing we have recorded proves otherwise.
  - **A second first-party GGUF was created six seconds before Flint and is the cheaper candidate**:
    `ggml-org/Qwen3-Coder-30B-A3B-Instruct-GGUF` (**2026-10-22T12:16:27Z**, sha `0ca5112201`, apache-2.0,
    **Q4_K_M 16.75 GiB**, Q8_0 30.25, BF16 56.90). It is the **30B-A3B** class we already measured at
    **34-36 tok/s** and screened at **204/221** on the Ollama build - first-party weights, **no build**, 4-5 GiB
    cheaper than Flint. Flint's `Flint-Q4_K_M.gguf` is **21.78 GiB** (= the 22,304 MiB already recorded), and
    **>10 third-party Flint ports** appeared within 12 hours, which makes "which Flint" a declared variable: a
    measured row names `ggml-org/Flint-GGUF` at a revision.
  - **Colibri needed a correction, not a status update: the merges are on `dev`, and `main` has not moved since
    2026-10-17T14:47:26Z** (a README commit). `dev` moved today through `05a5bca5` / batch **#2284**
    (10:27:00Z), including **#2117** (Vulkan buffers outside an iGPU VRAM carve-out), **#2119** (qwen38 defaults
    from an iGPU's compute units), **#2103** (`COLI_KV_SHARE` cross-slot adoption under KV8/KV_TQ) and **#626**
    (QLoRA: fine-tune **GLM-5.2 744B in 64 GB RAM**). Still **no release since `v2.0.0`** (2026-10-06). So **the
    ref a probe builds from is now a declared variable**, exactly as the backend was made one: `v2.0.0`/`main`
    predates all of it, `dev` is an unreleased tree.
  - **Two llama.cpp merges touch our families in the window**: **#30927** fixes an **abort on the first request**
    for a DFlash drafter over **`qwen4exp`** (`GGML_ASSERT(row_floats == hparams.n_embd)`), with the explicit
    clause that the mean is only built for drafter-requested layers so **normal inference is unchanged**; and
    **#30932** trims inputs on `glm5` - whose own disclosure ran **`ggml-org/Flint-GGUF`** on an RTX 5090. Also
    **#30983/#30975/#30973/#30968/#30961/#30954** filed today, and **`b11815` fixed a SILENT wrong-result bug**
    (SYCL `CONV_2D` read a non-contiguous input at the wrong offsets; 16 failures -> 0).
  - **arXiv did not advance**: **zero** 2026-10-22 listings; all **80** newest cs.CL+cs.LG entries are 2026-10-21.
    Two unread papers from that window are on our axes: **2610.29662 SPARE** (per-layer expert pruning by
    **routing entropy**, with a perturbation bound - i.e. our cache's hot set is computable from gate weights
    before a run, which is the cheapest answer to the 6 % -> 42 % result) and **2610.29657** (BBQ, quantisation x
    bias x **abstention** across Qwen3/Gemma-3/SmolLM2 - the abstention arm from 2610.29961 arriving on the
    quantisation axis; its "20 of the 26 configurations..." clause was truncated by my read and is recorded as
    unread, not guessed).
  - **Per-platform answers, because the standing rule asks each platform its own question.** **[YT] zero videos
    uploaded in the last 24 h** for four different recipe queries - two kept (Rob Braxman 2026-09-23: NGL is the
    knob, "try out a bunch of NGL values until it" at 00:07:41, and the expert/KV/VRAM placement vocabulary;
    Kai 2026-10-10: names "expert offloading", quotes "23 GB of VRAM plus 47 GB of RAM"), both second-hand and
    **neither shortlisted**. **[RD]** 25 new posts, kept as symptoms: an R9700 decode claim (no AMD card here),
    capy-flash 125B in **64 GB RAM** (needs two cards), and a **`domyn` merge post that independently confirms
    `b11819`**. **[HN]** one local-LLM story in 36 h (Flint, 4 points, 0 comments). **[REL]** Ollama
    `v0.40.9-rc1` still newest with **#19194 "llama.cpp update"** merged (next build carries a bump of unstated
    depth); ComfyUI `v0.42.1` unchanged with **`#17220`** fixing Gemma4 31B global attention.
  - **One adjacent item belongs to the image track**: `Comfy-Org/comfy-aimdo` **#128** (03:01:24Z) - five call
    sites re-run a full `vbars_free(budget_deficit(X))` on every allocation against a deficit source throttled to
    ~2 s, giving **multi-hour VRAM thrash**, with the tell **"~100 % utilization at ~59 W vs. 150-220 W"**. Our
    image-track floor breaches were measured under exactly this oversubscription; we have never sampled **power
    draw**. Symptom to look for, not a defect we have.
  - **Shortlist, cheapest first**: (1) read `GPU Adapter Memory\Shared Usage` through one resident arm; (2) the
    cliff test at a deliberately short budget **plus** a declared-vs-granted cache readback (our q2c established
    the flag is not the number in effect; Strata **#3693** shows the opposite direction - a fill that OVERSHOOTS
    `--expert-cache N`, 4497 -> 5118 slots, and **#3692** an auto sizer that under-fills with 4.4 GiB free);
    (3) mlock/TTFT on the first tag **>= b11820**; (4) `Qwen3-Coder-30B-A3B-Instruct` Q4_K_M **16.75 GiB** on the
    414-check metric; (5) Flint Q4_K_M 21.78 GiB past `b11799`, declaring #30928's 10-30 %; (6) the int8-KV
    context ladder (gated on 0.1.47 - and now also on the **`startup_wait_expired`** reports, **#3710** and
    **#3683**, where the test start rejects a working engine); (7) per-layer routing entropy vs the cache's
    measured behaviour. Nothing scheduled; nothing touched `ai_bench`.

- **2026-10-22, source coverage audited (Kevin: "only GitHub, or also YouTube/???").** Counted over the last three
  scans (`NEWS-2026-10-20`, `-21`, `-22a`):
  - **Covered:** GitHub repo references 23 / 15 / 27, issue and PR numbers **121 / 105 / 111** (the dominant source by
    an order of magnitude), arXiv cs.CL **8 / 8 / 13** new papers per day with an explicit watermark ("index reaches
    2026-10-21T17:59:14Z"), HF model repos by name (16 today), vendor release notes occasionally.
  - **Not covered now:** **YouTube - zero in the last three scans.** It is not a capability gap: the 2026-10-16 scan
    mined **four videos and dropped three**, labelled them second-hand, and one of its carried claims (cache size
    non-monotonic) came from a video. After that the beat became "the corpus is covered in NEWS-2026-10-16", i.e. a
    periodic pass, not a daily one. Also zero coverage ever of Reddit, Hacker News, Discord or X.
  - **The pipeline works and is cheap:** `yt-dlp` is at `/home/kevin/.local/bin/yt-dlp` in WSL;
    `yt-dlp --skip-download --write-auto-subs --sub-langs 'en.*' --sub-format vtt URL` returned **71.6 KiB of
    captions in 10 s**, and a search for "llama.cpp expert cache" surfaced a **one-week-old** video whose transcript
    named `moe_cache_mib`, its default-off state, and a 12-19.5 tok/s band on 1.5-8 GB caches.
  - **What that transcript gave us that the issue streams did not:** the explicit statement "**neither pull request
    has a maintainer statement on whether cached and uncached runs give identical tokens**" - which is the one thing
    this lab already answers: **q2 saw identical letters at every rung 0 -> 4,096 MiB and q6 saw 90/93 in all four
    arms at 5,120/5,376**. So video content is a lead source, and its gaps are where our own measurements become
    reportable.
  - **Recommendation (not yet adopted - cadence is Kevin's call):** a **weekly** video pass, capped at **4 kept**, each
    item labelled second-hand with upload date and channel, and each paired with "which local measurement would
    settle it". Discovery is the expensive part (4 kept of 7 checked on 10-16); captions are ~10 s each.

- **2026-10-22, all platforms daily (Kevin's instruction) - the first run, and its yield by platform.** The prompt
  now names eight platforms with a source tag each (`[GH] [REL] [HFR] [ARX] [YT] [RD] [HN]`), breadth preferred to
  precision. First run: **394 s, exit 0, verify OK**, 50.9 KB, **12 sections, 57 tagged items** -
  **GH 19, RD 13, HFR 6, ARX 4, HN 4, REL 3, YT 8 mentions but only 2 videos mined**.
  - **Reddit is the find of the day**: 13 items from r/LocalLLaMA `/new` via RSS, including a llama.cpp PR claiming
    to beat Strata decode on an R9700, `capy-flash v0.7.1` running a **125B MoE in 64 GB RAM at 234 tok/s** (our box
    is 63.46 GiB - the closest thing to our shape yet), a model merged into llama.cpp, and Q2_0 support in #30914.
  - **YouTube daily is low-yield and the scan said so itself**: two videos mined, **neither uploaded in the last 24
    hours**, "zero new uploads found" plus the cost of discovery. The recipes are real (that is where `moe_cache_mib`
    heuristics live) but video content does not turn over daily. Keep it, expect a recipe every few days, not a lead
    every day.
  - **arXiv at 07:50 sees nothing new**: the daily batch cuts ~18:00Z, and the 05:26 run had already consumed
    yesterday's page, so this run correctly reported "the index did not advance". Two scans in one day therefore
    duplicate each other on arXiv; one scan per day is the right cadence.
  - **Community items did not enter the ranked shortlist** - all seven slots went to VRAM/ENGINE/MODEL/ARX items, and
    the one [YT]/[RD]/[HN]-adjacent slot carried a named local test. That is the discipline working as written.
  - **Actionable from it: `#30926` ("Fix #30793") merged 2026-10-22T14:00:59Z, after both our staged b11810 (07:49Z)
    and the newest tag b11819 (12:53Z).** So the b11810 download bought the SLRU-era build, not the TTFT fix; the
    trigger for the next download is the first tag published after 14:00:59Z. Also learned: `v0.7.0` is the semver on
    the rolling builds, moving independently of the build number.

- **2026-10-22, was the broadened beat worth it? Counted, not asserted.** Comparing `NEWS-2026-10-22a.md`
  (broadened: +VRAM, +models) with `NEWS-2026-10-21.md` (prior beat) and `NEWS-2026-10-20.md`:
  - **Model coverage quadrupled**: named model repos **4 -> 16**; distinct `owner/repo` sources **12 -> 23**;
    issue/PR numbers **72 -> 78** (52 of them absent from *both* prior files, though many are simply new releases
    since yesterday, not rediscoveries). File size and section count are unchanged (57.6 KB, 10 sections), so the
    widening cost no bloat - the broadened run took **356 s** wall.
  - **Relevance is flat, not higher**: `Applies: yes|directly|as` **23 -> 24**, while `Applies: no` **1 -> 3**. The
    new file labels its own items: **20 labelled, VRAM 10 / MODEL 6 / ENGINE 4**, of which 5 VRAM, 2 MODEL and 1
    ENGINE apply.
  - **Three gains the old beat would not have produced**, which is what settles it: (1) `FlashML-org/FreeToken`
    **#55** - the WDDM pageable-locking ceiling at ~half of RAM, an *old* issue (Aug 2026) in a project outside the
    old beat, and it explains the mlock wall; (2) our reference pack's **upstream revision moved on 2026-10-19**
    (`7878dc9a` vs our `baec3ebe`) - dated *before* the prior scan, so that scan missed it, and it was caught only by
    looking at model repos; (3) the tensor-type item, which the new material ranked first and which produced a
    decisive local finding in the same hour (`TENSOR-TYPES-2026-10-22.md`).
  - **Verdict: keep the broadened beat.** Two or three real items per day at unchanged cost, and the widest gain is
    model-repo coverage - exactly the axis that produced Flint and the upstream-move catch. The cost is 2 extra
    `Applies: no` items, which is cheaper than missing a dated fact.

- **2026-10-22, the broadened morning scan, and its cheapest item closed the same hour.** Kevin asked for the
  daily research early and widened to VRAM and models; the scan produced `NEWS-2026-10-22a.md` (§2 VRAM with numbers,
  §5 models, §8 shortlist). Its top item was a one-minute GGUF header read, and it **contradicts the issue it was
  meant to test**: `TENSOR-TYPES-2026-10-22.md`.
  - **Our staged `Qwen3.6-35B-A3B-Q4_K_M` has all 40 `ffn_down_exps` at Q4_K** (also all 40 up and 40 gate at
    Q4_K; `attn_q/qkv` Q8_0; whole file Q8_0 310, F32 301, Q4_K 121, Q6_K 1). **#3699 is a *Strata* issue** (opened
    2026-10-22T08:01Z): Strata's **native expert kernels** refuse Q4_K down projections because `STRATA_D_FMTS` has
    Q5_K and Q6_K but no Q4_K; +type 12 loads and runs. **CORRECTED same day:** the first version of this entry
    compared that refusal against llama.cpp b11480/b11810, which is void — llama.cpp wrote the recipe. Ours is worse
    off than the reporter's file: **all 40** routed-expert downs are Q4_K (theirs had Q6_K downs in 21 of 41; our
    only Q6_K is `output.weight`), so a pre-#3699 Strata would refuse every layer. The live contradiction is that the
    10-21 note records Qwen3.6 **loading and serving on Strata 0.1.46 at 32K**; three resolutions are listed in the
    doc and the decisive test is one load.
  - **VRAM, new and applicable:** Windows **WDDM enforces a pageable-locking pool of roughly half of system RAM**
    (13.77-13.82 GB measured on a 32 GB box) before `cudaHostRegister` fails — which on this 63.46 GiB machine
    predicts a ~31.7 GB ceiling `[INFERENCE]`. Nothing we have measured comes near it (12 GiB resident typical,
    24 GiB once, floor-tripped), but it is the wall in front of any "pin all the experts" strategy and the missing
    half of #30793 (`--load-mode mlock` silently skipping buffers > 4 GiB).
  - **New model candidate: Flint** — `RecursiveSI/flint`, Apache-2.0, 2026-10-21, "40 B MoE with ~2.5 B active",
    262K context; `ggml-org/Flint-GGUF` Q4_K_M is **22.3 GiB**, i.e. the same host budget our Qwen3.6 Q4_K_M
    already uses, with ~2.5 B active against our ~3 B. Two declared risks: it needs a build past b11799, and
    #30861's adaptive scaling is priced by #30928 at **10-30 % slowdown**. Costs one 22.3 GiB download plus a build
    — both decisions.
  - **Our reference pack's upstream moved and nobody recorded it:** `ggml-org/Qwen3.6-35B-A3B-GGUF` is
    `lastModified 2026-10-19T15:35:48Z`, sha `7878dc9a90`, 126 GiB, `.src_sha PRIMARY=995ad96e…`; our staged copy is
    revision `baec3ebe` (2026-10-07). Sizes are unchanged, so the quantisation reading above is unaffected.
  - **Renamed so the armed 07:30 run cannot overwrite it (Kevin's instruction, 2026-10-22):** today's file is
    **`NEWS-2026-10-22a.md`** - the letter goes before the extension, so the scheduled run writes a fresh
    `NEWS-2026-10-22.md` beside it instead of replacing it. Every reference (README list, this file, the tensor
    document) was updated. **The verifier had to change with it**, or a preserved file would read as a failed
    scan: `verify-scan.ps1` now accepts `NEWS-<today>*.md` **written after the wrapper touched a start marker**
    (`%TEMP%\daily-news-scan.start`), so existence alone cannot pass a stale file. Both directions tested -
    an older-only file FAILS, a file written after the marker PASSES and is named in the output.
  - **That armed task then fired and FAILED, and the cause was quoting, not the schedule.** The task ran
    **2026-10-22 07:30:01** and was gone in **0.24 s**, logging `Failed to load extension
    ~/local-llm-lab/bash` then `Error: unknown flags: -lc, --skip-download, --write-auto-subs,
    --sub-langs, --sub-format`, exit **2**, no `NEWS` file - and `verify-scan.ps1` reported
    **`FAILED: no NEWS-2026-10-22*.md written after this run started`**, i.e. the marker check added at
    05:26 caught its first real failure and would not have passed the preserved file. Mechanism, reproduced
    from both versions of the wrapper with a throwaway probe (each version's real `set "PROMPT=..."` line,
    expanded exactly as `"%PROMPT%"`, read back through `sys.argv`): the committed prompt carried
    **`\"`-escaped double quotes** around the `yt-dlp` example, cmd keeps them literally, and omp's argv
    parser splits on them - **ARGC 12**, the tail being `-e`, `bash`, `-lc`, `"yt-dlp`, `--skip-download`,
    `--write-auto-subs`, `--sub-langs`, `'en.*'`, `--sub-format`, `vtt`, `URL", ...`, which is the exact
    unknown-flag list in the log and why `bash` was taken as an extension path. The same line with
    **single quotes** gives **ARGC 1**. So **the wrapper must contain no double quote inside its prompt**,
    the self-test argument (`daily-news-scan.cmd SCAN-OK`) exercises the argv path but never the prompt
    text, and a clean `exit 0` from a by-hand run is not evidence that the scheduled path works. Kevin's
    single-quote fix is in the working tree and is committed below, so **tomorrow's 07:30 run executes the
    fixed prompt and the task needs no disarming**; the 05:26 file stands as `ce7d252`, and the 7:42
    hand test (`SCAN-OK`, ARGC path verified separately) left the repo otherwise clean.

- **Standing permission (2026-10-21, Kevin): check for the latest version of every tool we run at least once a
  day, and before a run when it has been more than a day.** Fetching a version or a release note is pre-approved;
  **it is not a decision to upgrade** - upgrades stay declared changes with a re-pin, exactly as before. Record the
  check in the dated entry as tool / latest / installed / date, so "we checked" is evidence and not a claim.
  - **First check, 2026-10-21**: **llama.cpp `b11798`** (published today) against our staged **b11480** - 318 builds
    behind, and past `b11732`, which is where the expert cache moved LRU -> **SLRU**; **Ollama `v0.40.8-rc0`**
    (a release candidate) against installed **0.40.6 stable** - no action, the pin stays; **ComfyUI `v0.42.1`**
    (2026-10-19) against the desktop app's bundled backend **0.18.2** - **a large gap**, and a plausible explanation
    for two failures we blamed on models: the `comfyui-frontend-package` requirement and Z-Image's
    `int8_tensorflow`/`convrot` checkpoint refusing to load. Updating ComfyUI is a declared change, not a step, and
    it would have to be followed by re-running one arm to prove nothing else moved.

- October 22 (news scan, **manual run at 05:20 local; the 07:30 trigger had not fired and is still
  armed**): **`NEWS-2026-10-22a.md` is written against `NEWS-2026-10-21.md`, and the beat is broadened
  for this run on Kevin's instruction** - every item labelled **VRAM** (consumer-card memory limits:
  quantisation, offload, KV sizing, WDDM, free-VRAM floors, allocation failures), **MODEL** or
  **ENGINE**, with a measured report preferred to an announcement. Reading only - nothing downloaded,
  installed, built or run, no engine started, no inference, no benchmark, and nothing under
  `C:/Users/kevin/ai_bench` read or touched. The wrapper `tools/daily-news-scan.cmd` carries the
  widened prompt and is committed separately from the three scan paths.
  - **Task state, because the standing rule makes it evidence**: `omp daily lab news scan` reads
    **Last Run 10/21/2026 07:30:01, Last Result -1073741510, Next Run 10/22/2026 07:30** - re-read
    today - and `%TEMP%\daily-news-scan.log` ends `[Thu 10/22/2026 5:20:57.27] daily news scan start`
    with no exit line, which is this run still in flight. **Consequence not yet acted on: the 07:30
    trigger would rewrite today's file**, and the standing rule only forbids replacing an *earlier*
    day's scan. Disarming a scheduled task is a system change, so it is Kevin's call.
  - **CORRECTION of yesterday's own headline, twice, and the first one matters more than the
    numbers.** **#3252** is now **13 comments** (updated 2026-10-22T11:20:24Z) and carries a
    **crossed server x engine test** (sm_70, 6x V100-32GB, both from source, same box/pack/argv):
    0.1.44.1-server + 0.1.44.1-engine **138.1/132.7 tok/s**, 0.1.44.1-server + 0.1.47-engine **134.4**,
    **0.2.2-server + 0.1.47-engine 94.5/95.0**, **0.2.2-server + 0.1.44.1-engine 96.4** - "**only the
    server version moves the number; the engine binary does not**", with prefill, first token,
    256-token single-stream decode and four greedy sha256 outputs unchanged. And on **sm_89 + Windows
    11** (`c-OOL-io`, 2026-10-22T01:23:58Z) the loss **does not reproduce at all** on 0.2.2/0.1.47
    (chat 84.8 vs 83.4) - the earlier -18 to -31 % was the **App-bundled engine 0.1.45.3**. So
    "architecture-dependent" is now **package-dependent**: **the engine bump is the safe half, the
    0.2.2 server/app is the half that can cost 20-30 %**, and any bump declares and reads back
    **both** versions. `linxuhao` also fills the sm_80 per-card table (+2.7 to +3.2 % decode) and sets
    `STRATA_DEQUANT_WIDE=1` at prompts +6.3 to +7.2 % - not our card, but the method is the vendor's.
  - **The two issues that decide our blocked item both landed today, both third-party and unmerged.**
    **#3699** (2026-10-22T08:01:09Z): the qwen36 path **refuses Q4_K down-projection experts**
    (`blk.5.experts are Q4_K/Q4_K, which the native expert kernels do not take`), because llama.cpp's
    Q4_K_M recipe stores the experts' down projection as Q4_K in **about half the layers** (20 of 41)
    and `STRATA_D_FMTS` has no Q4_K; adding type 12 loads and **runs at 133.9-154.7 tok/s decode /
    4,560-5,069 prompt** on an **RTX 5080 16 GB sm_120** with `112 of 256 per layer in VRAM (8.16
    GiB)`, text matching **llama.cpp b11798** on two of three prompts. **Our staged reference pack is
    Q4_K_M**, and Unsloth's UD files skirt the case (Q5_K/Q6_K downs), which is why yesterday's
    UD-Q4_K_XL report loaded - so **"does our file have Q4_K downs" is a one-minute GGUF header read
    and it is now the cheapest open question in the lab**. **#3700** (same minute) prices the fp32 KV:
    **45 KB/token**; free VRAM **9.9 GiB with 112/256 experts at 32K, 5.2 GiB and 47/256 at 131K, 2.1
    GiB and 4/256 at 196K, `cudaMalloc` OOM at 262K** on a 16 GB card; an int8 K/V prototype (288 B vs
    1,024 B, **3.56x**) loads 262K and takes decode at 56K from **28.4 to 99.3 tok/s** at **KL 7.16e-3
    against a 2.89e-3 size floor, top-1 64/64**. And **#2464**'s new comment (11 comments,
    2026-10-21T18:29:28Z) explains the slope: **6.0 ms per 1,000 tokens** of context with a CPU expert
    pool against **0.72 ms** with every expert in VRAM, the 8.3x gap matching the cards' bandwidth
    ratio and the 2.6 ratio matching query-heads x layers - i.e. **the context cost is the KV bytes
    every query head reads, and fp32 is 4 bytes of it**.
  - **VRAM, the axis Kevin asked to widen to.** The clearest new constraint is **Windows' own**:
    FreeToken **#55** (opened 2026-08-22, closed 2026-08-31, found today) measures WDDM's
    **pageable-locking pool at ~half of system RAM** - **13.77-13.82 GB** of `cudaHostRegister` on a
    32 GB box, then `out of memory`, with unmapped banks later surfacing as `CUDA error: invalid
    argument` at KV-pool init; the LOCKED/PAGEABLE fallback is scaffolded and raises
    `NotImplementedError`; `--max-seq-len-override` is ignored by the KV pool (a 16K override still
    asked for ~2.8 GB) and `--moe-cpu-layers` does not reduce bank membership. `[INFERENCE: ~31.7 GB
    of pinnable host memory on this 63.46 GiB box]` - above every budget we have measured, but the
    ceiling nobody had stated, and the missing half of **#30793** (post-#30449, `--load-mode mlock`
    silently skipped >4 GiB buffers; **#30926 still open, 0 comments, not in today's 21 merges**).
    Two Blackwell VRAM-floor reports, same reporter: **#3470** free VRAM creeping **2-6 MiB per long
    cold prompt with no plateau** (source read finds no growing allocator: "state inside the driver or
    cuBLAS") and **#3702** an auto layer split leaving **68 MiB** on the last card so the next verify
    capture OOMs and the **engine exits** (6 starts in 11 minutes; `--vram-reserve-later-mib 1400`
    gives 0 failures in 10 runs). **Our card's own table is a negative result worth keeping**:
    `docs/MMVQ_IL_TABLE.md` gives **`kIlRowsShared`** to **sm_120 under 80 SMs** (RTX 5070), measured
    on a 3060 and a 5070 together at a 3 % joint threshold, and `kIlRows_120` only at 80+ SMs - so
    "measure a table for our card" is **already done by the vendor** and is closed.
  - **MODEL: a new candidate in our exact shape, and it left the Mac in one day.** **`ggml-org/Flint-GGUF`
    was created 2026-10-22T12:16:33Z** (Apache-2.0, 7 files, 135.38 GiB) with
    **`Flint-Q4_K_M.gguf` 22,304 MiB**; `RecursiveSI/flint` is a **40B MoE / ~2.5B active, 262K
    context, Apache-2.0** model (vendor: 54.9 % Terminal-Bench 2.1, 74.2 % SWE-bench Verified), and
    llama.cpp merged **`FlintForCausalLM` (#30928) 2026-10-21T21:26:22Z**. Ollama 0.40.8, now
    **stable**, still says "Flint is supported on MacOS. Other GPU support will be enabled in a
    subsequent release" - so the same weights are OS-locked in one engine and open in the other.
    **The cost line in that PR is the finding**: it uses **#30861's** adaptive expert-activation
    scaling and reports "**auto-scaling leads to slowdown of 10-30 %**", which bounds yesterday's
    "exact by construction, not a warning" reading of #30861.
  - **MODEL: our reference pack's upstream moved on 2026-10-19 and no entry recorded it.**
    `ggml-org/Qwen3.6-35B-A3B-GGUF` is now **2026-10-19T15:35:48Z, sha `7878dc9a90`, 14 files, 126 GiB**,
    with `.src_sha PRIMARY=995ad96e`, against our staged **`baec3ebe`** (2026-10-07). Sizes are
    unchanged (Q4_K_M **19,473 MiB = 20.42 GB**, sidecars match), so the bytes may be identical - but
    the repo was **re-converted**, so a fresh fetch is not provably what our rows describe. The six
    packs we rank are **all unchanged, second consecutive day**.
  - **ENGINE: llama.cpp 15 tags to b11815, 21 merges.** `#30940 clean_spaces` (**07:58:09Z**) fixes
    **#30905** and turns cleanup **off by default for gemma4/lfm2/glm4/glm5/chatglm-bpe/exaone4/
    mellum2**, taking InferCheck decode disagreements to 0 for GLM-4/4.5/4.7, LFM2, **MiniCPM5**,
    EXAONE 4, Phi-4 - a whitespace change in a model we score; `#30960` fixes the **pixtral**
    pre-tokenizer (**#30894**, our Nemotron row's family); `#30945` accepts dflash's optional
    `fc.input_scale`; new reports **#30951** (IQ1_M/TQ1_0/TQ2_0 experts emit NaN at prompt batch > 8,
    fp16 overflow in dequant + cuBLAS), **#30961** (cached-prompt restore races idle slots with a
    unified KV cache), **#30975** (teardown hangs on first SIGTERM with a spec decoder + quantized
    draft cache). Watchlist unchanged: #30697, #29371, #29922.
  - **ENGINE: Colibri measured Q4_K_M on Vulkan and defined a rate.** 39 PRs, most batched at
    **2026-10-22T10:27:03Z** under #2284, still **no release since v2.0.0** (fifth day). **#2281**
    (2026-10-21T23:15:54Z): Qwen3.6-35B-A3B on an RTX PRO 4000 24 GB, every expert on the card,
    alternated series - **colibri int4-g64 (22 GB) 1,796-1,902 prefill / 83.8-84.6 decode** against
    **GGUF Q4_K_M (21 GB) 1,412-1,556 / 73.7-81.9**. That is the first measured answer to **#2189**'s
    four-day-old "Q4_K is never named" question: it runs, and it is **10-20 % behind** the native
    format. **#2178** excludes the prefill boundary token from the decode rate - the second engine in
    two days to redefine tok/s, after Strata's own audit on 10-21.
  - **Ollama promoted 0.40.8 to stable by renaming the tag - second time in three days**:
    `published_at` **2026-10-21T16:20:30Z**, now `prerelease: false`, yesterday's `v0.40.8-rc0` gone.
    **`v0.40.9-rc1`** (2026-10-22T01:33:10Z) is "llama.cpp update" only and links to a `v0.40.9-rc0`
    that is not in the release list. Installed stays **0.40.6** (not re-checked today - that is a run).
  - **Research: the decision track got its first academic treatment.** arXiv's index reaches
    **2026-10-21T17:59:14Z**. **2610.29961** extends CaseHOLD with an **abstention** condition
    (correct holding replaced in **1,670 of 5,314** items) and finds generative LLMs **still pick an
    option in 38-86 %** when none is correct - so **our 18-window screen has no abstention arm**, and
    every model we scored was scored where both options were always admissible. **2610.30090**
    (VX-One) names the commercial class (TypeSafe Jev, Microsoft-Decision-1), puts a choice head's
    explicit "unknown" option at **0.7-1.7 ms p50 on CPU** - three orders below Laya's 1562 ms - and
    reframes our **0/4 stalls caught** as an honesty problem, not a threshold problem.
    **2610.29823** (MemoryTax: designed memory beats full context only for a weak model, and its build
    costs more than a whole rollout) supports the no-memory-system rule. **2610.29927** gives our
    retired `events`/`paths` a name - **measure mismatch** - and **2610.30026** measures the twin of
    our reading-fidelity result: formatting-blind ingestion takes micro F1 from **0.690 to 0.150
    (docling) / 0.075 (plain text)**, deterministically scored, no judge.
  - **Shortlist, cheapest first**: (1) **read the staged Q4_K_M's tensor types** - one minute, no
    download, no engine, and it decides whether #3699 blocks us; (2) the **cold-vs-cold
    expert-profile pair**, n>=2 starts per arm, both after the same idle period, no download;
    (3) a **VRAM-and-decode context ladder on the qwen36 path** at 4K/16K/32K and one rung beyond,
    reading `hybrid experts: N of 256`, free VRAM and the KV format **back from the log** - needs the
    0.1.47 bump (gated) and cannot claim #3700's fix, which is a patch; (4) **Flint Q4_K_M on a stock
    build past b11799** - 22.3 GiB download plus a build, then the 414-check metric, declaring
    #30928's own 10-30 %; (5) **H2O-Lightning-4B then `pplx-decider:27b`**, now with the abstention
    arm from 2610.29961 added to the label set; (6) the **expert cache as policy x capacity x seed,
    naming the build twice** (#30861 and #30928's cost); (7) the **#3059 Windows file-cache build**,
    still last because it still needs a build and #30926 is still unmerged. Nothing was scheduled and
    nothing touched `ai_bench`.

- October 21 (news scan, **re-run by hand after the 07:30 task died**): **`NEWS-2026-10-21.md` is
  written against `NEWS-2026-10-20.md`, and its first job is to correct yesterday's headline.** Reading
  only - nothing downloaded, installed, built or run, no engine started, no inference, no benchmark,
  and nothing under `C:/Users/kevin/ai_bench` read or touched.
  - **The scan itself failed this morning and the failure is recorded above**: a start line, then
    `-1073741510` (`0xC000013A`, terminated), **no exit line and no file**. This is the manual re-run
    through the same wrapper, unmodified.
  - **Correction to yesterday's §3b: 0.1.46 does not recover the decode loss.** **#3252** went from 7
    to 11 comments with **three architectures** saying the same thing: **sm_86 RTX 3080 Ti 12 GB
    (our VRAM class) -11 % for 0.1.46 vs 0.1.45.3** (59.83 → 50.20/54.29 t/s, n=9); **sm_80 A100 -15 %
    vs 0.1.44.1** (94.5 vs 111.3) with the two suspects (`STRATA_MMVQ_IL=0`,
    `STRATA_ROUTE_TAIL_SKIP=0`) dead inside ±5 %; **sm_75 RTX 2080 Ti Linux -6.7 to -9.7 %**. Yesterday
    concluded "not a speed change" from **one** sm_120 table (#3189) plus the maintainer's P100/A4000
    rows; today's reading is **architecture-dependent**, and our architecture holds the only flat
    measurement against three that are not. **The one named mechanism is Linux-only**: with the **0.2.x
    Linux file-tier defaults off**, 0.1.46.2 **equals 0.1.42 within ±1.3 %** - so a Windows bump is a
    real test of exemption, not a formality. The maintainer's package-vs-source check still matches
    within 1 % on A4000/3060 (5 interleaved pairs), so the packaged engine is not the cause.
  - **The vendor audited its own speed numbers, and it validates our citation rule.** From 0.2.2's
    notes: "answer speed is every token the model produced (thinking, answer, tool calls; with MTP the
    kept tokens) divided by decode time", replacing a set where an agent turn read **632 tok/s** in
    0.2.0-beta against a real **50-75** in 0.2.1, and "some places divided by the whole request, which
    reads **about half**" (47.8/64.8/65.9 by decode time against 20.6/29.0/31.5 over reading plus
    decode). **Rule: never quote a Strata rate from the app footer, monitor, model API or console** -
    quote the per-request line and name the numerator and denominator. Our recorded rows came from
    per-request lines, so they stand; what changes is that a UI number is now **known** to be a
    different measurement, not merely a suspect one.
  - **Strata v0.2.2 / engine 0.1.47** (created 2026-10-21T10:46:09Z, published **11:10:21Z**,
    `prerelease: false`, feed `sequence` **107**; 0.2.1 carried 0.1.46, feed 102). **The feed's arch
    lists decide the installer**: the **windows cuda13** engine names `sm_75/86/89/120`, the **windows
    cuda12** engine stops at `compute_89` and **does not name sm_120** - our card - so
    `-windows-cuda13.exe` is the asset for this box (min driver 580.65).
  - **MTP never fires on Windows on the qwen36 path, and the expert flag is silently overwritten.**
    **#3508** (2026-10-20T20:39:57Z, 3 comments): Qwen3.6-35B-A3B-UD-Q4_K_XL through
    `--family qwen36` on 0.2.1/0.1.46 loads and serves - **so #2894's gate is not a binary blocker** -
    but gives **`drafts accepted 0 of 0` on all 10 recent requests** against **237/324, 229/342 (~73 %)
    on Linux**, with `--mtp 0` vs `2` at 29.8/30.2 tok/s and the MTP block loading either way. And
    **`draft_n` in `timings` is 0 by construction on this path** (the MTP block is inside the GGUF), so
    the field we added to the protocol reads 0 whether MTP works or not - **the acceptance log line is
    the only witness**. Root cause of the placement, found in the source by the reporter: `slot_bytes`
    is computed from the budget and then **clamped back to free VRAM at `src/qwen35/q36_engine.cu:2897`**,
    so `--expert-vram 13` and `--expert-vram 8` are identical (73 of 256 slots, 18.75 GiB in pageable
    host memory, 6.98 GiB of VRAM left free). **#3303** adds the rest: q36 KV is **fp32 only**
    (`cudaMalloc(n*4)`, `q36_engine.cu:1127`) and **`--kv`, `--kv-resident` and `--spec` are not
    parsed**. 0.2.2 changed none of it - the `hybrid experts` line is byte-identical.
  - **llama.cpp put a decision model in its own server.** **#30361** merged **2026-10-20T16:54:28Z**:
    **H2O-Lightning-4B**, a Qwen3.5-4B fine-tune, served on **`/v1/systemone` "without our Python
    shim"**, validated on **231 public decision tasks - all answers match, max probability difference
    2.4e-6** (BF16 and Q8_0), images 30/30. **The line worth more than the model**: the nearest
    existing type, **`openjev`**, "gets the same accuracy but differs on **4/231 answers and by up to
    0.33 in probability**" - so the *type* is a format specification, and the wrong one moves
    probabilities by up to 0.33 with the accuracy unchanged. That is the **`state`-encoding variable we
    already declare**, now with a measured magnitude.
  - **Ollama promoted 0.40.7 to stable by renaming the tag.** `v0.40.7`, `published_at`
    **2026-10-18T00:28:57Z** - the exact timestamp yesterday's file recorded as **`v0.40.7-rc0`**, a tag
    that no longer exists. **`published_at` is when the tag was published, so a promotion is invisible
    in it** - the third dating trap in a week, after `prerelease` (10-17) and `lastModified` on a HF
    pack (10-20). It carries **`pplx-decider`**, "a 27B decision model from Perplexity, fine-tuned from
    Qwen3.8-27B", `/v1/systemone`, state + typed questions, **calibrated probability in a single forward
    pass, no text generation**, library-page claim **85.7 % across 11 public benchmarks, ahead of Jev
    (84.5 %)**; smallest tag **17 GB**. **Not a repeat of yesterday's MLX note**: yesterday read an
    MLX-specific engine PR, this is the model, and nothing on its page restricts it to MLX. Its 85.7 %
    is **not** comparable to our published **Jev 76.0 / nimble 75.7** macro on Bespoke's 3,880 records.
    **`v0.40.8-rc0`** (2026-10-21T16:20:30Z) adds **Recursive Flint**, a 40B MoE with **~2.5B active**
    and 262K context (vendor: 54.9 % Terminal-Bench 2.1, 74.2 % SWE-bench Verified) - **MacOS only in
    rc0**, so no GPU path here yet, but it is our exact shape. Installed build still **0.40.6**.
  - **Colibri merged 21 PRs in 21 hours and still has no release**, which **raises the cost of our probe
    from "no download" to "a source build"**: the qwen36 CUDA chain, the GGUF import fixes and the
    IQ2_S/IQ3_S gather are all on **`dev` after `v2.0.0`** (maintainer, #2189, 2026-10-21T11:35:13Z), so
    a probe today runs either a binary that predates all of it or an unreleased `dev`. **#2189's kernel
    answer is unchanged: Q4_K is still unnamed** (IQ4_NL/Q6_K 80-87 GB/s, IQ2_S ~16 GB/s per-row).
  - **Two more llama.cpp changes that touch our families**: **#30861** (2026-10-21T06:01:01Z) replaces
    the global amax rescaling for the **MoE down projection** with a **per-expert-token power-of-two
    factor** - exact by construction, so not a warning, but it is the **third** numerics-touching merge
    in four days and the rule stands: **no MoE result crosses a build boundary** without naming the
    build. **#30906** (2026-10-21T02:57:30Z) reports **CPU-backend repetition loops for the qwen35
    hybrid family (Qwen3.8-27B / Holo4) while Vulkan serves the same binary correctly** - the ledger's
    3,043-repeat class on our reference family. And **#30793's TTFT regression now has a cause and an
    unmerged fix**: since **#30449** host buffers over 4 GiB are split, the combined buffer has no base
    pointer, so `--load-mode mlock` **skipped locking them**; **#30926** locks every distinct buffer,
    the reporter confirmed "Yes fixed 👍" (2026-10-21T15:25:00Z), and the PR is **still open**.
  - **Research, three direct hits.** **2610.28577 "Cache Engineering for Agents"** (2026-10-20T17:32Z):
    agents `drop`/`repos` their own KV cache without re-prefilling, and the formal finding is that
    **"identical token sequences can yield different cache states under different cache operation
    sequences, making prefix matching insufficient for correct cache reuse"** - i.e. our warmed-prefill
    artifact is not only a different measurement but a **validity** problem nobody records. **2610.28500
    "BitMTP"** (NeurIPS 2026): **"the direct combination of these methods cannot accelerate decoding at
    comparable quality: masked drafting lacks intermediate token input ... while wider computation and
    causal KV updates can offset the savings from fewer steps"** - so MTP-on-ultra-low-bit not helping
    is the **predicted** outcome, which is exactly the regime all our Strata packs sit in (our +31.2 %
    per token was on **Q4_K_M**), and its speedups land on **Bonsai** (1.7-4B), a family we score.
    **2610.28491 "OptionWorld"**: **35.5 %** of failures keep the key fact **in the last input before
    the deadline** - the failure is **maintaining task state**, and one of the three named modes,
    "**agents impose restrictions that the task does not require**", is a fourth prose-failure family
    our census never named.
  - **Two prior-lowerings and one free discard rule from the threads.** 0.2.2's own idle-GPU table puts
    **adaptive overlap at +0.3 / +2.1 / -0.3 % against 2.8 % noise on a one-card PC** (two-card: 47-49 %
    idle) - so shortlist item 6 survives only as a check of the Blackwell claim, not as a likely win.
    And a reporter's method note worth copying: a run started **49 s after `tools/calibrate.py`** showed
    "a monotonic **20 → 39 tok/s** climb with wall-clock time **regardless of arm**" and was **voided** -
    the 2026-10-20 "a rate inherits the machine's prior workload" lesson, arriving independently, with
    the tell that identifies it.
  - **Packs: all six unchanged** for the first day in three (ISTA `ed59f920`, Coder `bba88856f8`, Myric
    `ed6030d7`, Qwen3.6 APEX `30e1a1c8`, bartowski `ffd6001f`, Kolibri base `5bb7075b`). Better news
    than a move: the Coder first-shard replacement and the base repo's config churn both stopped.
  - **The shortlist reordered and shrank.** Two items left it: the **Ollama decision replay is done**
    (2026-10-20), and **Colibri moved to "owed, not ranked"** because its cost became a build. Ranked
    cheapest first: expert cache as **policy × capacity × seed** naming the build; the **cold-vs-cold
    profile pair** at n≥2 starts with both arms after the same idle period; **H2O-Lightning-4B on
    `/v1/systemone`** (one ~2.5 GB 4B download, the cheapest genuinely new row in the decision track);
    **`pplx-decider:27b`** (17 GB + the 0.40.7 upgrade, with a latency estimate of **~5-8 s per
    decision** derived from our own dense-27B prefill row, so a quality row that fails the 3 s gate);
    **Kolibri Q3_K_M on a named stock build** with TTFT before warmup; **`STRATA_ADAPT_OVERLAP`**
    interleaved; and the **#3059 Windows file-cache patch** last, because it needs a build. All of it
    waits for the inference slot; **nothing was scheduled, and nothing here touched `ai_bench`**.

- October 21 (**both tracks PINNED; state written down; one scan failure caught**):
  - **Image instrument resume note**: `ai_bench/image-models-20261020/PIN-20261021.md` - environment quirks (the
    `cmd.exe` interpreter rule, worktrees have no `.venv`, ComfyUI/KiCad/Blender paths), the numbers that stand
    (method B labels 19/19, Z-Image 0.811, the 2/7 -> 6/7 -> 9/11 -> 10/11 -> 9/11 prompt ladder), the open queue
    with exact next actions, decisions reserved for Kevin, and **four self-tests** that prove the instrument intact
    (`check_ace_geometry.py --self-test`, `prompts/selftest.py`, `tests_raster.py`, `docs_check.py`).
  - **The image folder is a git repo now**: five work packages merged on `master` (`905764d` + pin), 201 tracked
    files plus the pin; worktrees removed.
  - **The daily news scan FAILED this morning and would have been missed**: the 07:30 task started, printed
    "Now writing today's scan", and died with **-1073741510 (0xC000013A, terminated)** - **no
    `NEWS-2026-10-21.md`, and no exit line in the log**. Two lessons: a start line without an exit line is a
    failure, and "Last Result" in the task query must be read, not assumed. Re-run by hand with
    `tools/daily-news-scan.cmd`.
  - **Backburnered, across both tracks**, in the order I would take them:
    (1) **v6 cue-as-coordinates** - the direct successor to the v5 regression;
    (2) the **`-b`/`-ub` ladder** with an 8k prompt (two independent videos converge on chunk size, and our
    one-sentence probe cannot see it);
    (3) the **next-token-agreement instrument** (answer letters are too coarse for arms that moved 0.5-1.7 pp);
    (4) **KV residency A/B straight after a heavy workload** (turns the contention hypothesis into a measurement);
    (5) the **5,376 rung against the frozen batteries**;
    (6) the **script defects P5 documented but did not fix** (hard_v4 docstring and output name, klein usage lines
    in the flux/zimage arms, compose dead helper and hard-coded captions, `check_geometry_v2` group rotations,
    `kicad/*.kicad_pro` unignored);
    (7) **the other nine corpus prompts rewritten against real constants** as the pool table was;
    (8) **method E across the corpus** with source-level scoring;
    (9) **Z-Image floor fix**, then **FLUX.1-dev at 20 steps** (needs the non-commercial ruling), then
    **SD3.5-M** (403 until the licence is accepted);
    (10) **Blender Grease Pencil and the animation protocol** (designed in `PROTOCOL-CAD.md`, never built).
  - **Gated on Kevin**: the 2026-09-29 candidate tests (explicit ready message), any Strata bump (120 pinned
    digests), the two model licences, and whether cloud native-vector may be measured. **Outside both tracks**:
    Gmail access for the clvrclvr key search needs the relay extension loaded by hand (`browser.relay` is false) or
    an IMAP app password.

- October 21 (image track, **five work packages delegated, reviewed and merged; v5 regresses**):
  `ai_bench/image-models-20261020` is now a git repo (201 tracked files). Plan: `PLAN-20261021.md`; outcome:
  `RESULTS-V5-AND-MERGES.md`.
  - **Delegation shape that worked**: one worktree per package (`git worktree add`), disjoint file ownership per
    brief, acceptance = an executable self-test with **known-good and known-bad fixtures**, and integration kept
    with me. Branches `feat/p1..p5`, merged `--no-ff` in dependency order after I re-ran every acceptance myself.
    **Boundary carried into every brief: no model runs, no GPU, no network** - the one-inference-workload rule
    survived the delegation, and the only generation in the whole round was mine, once, at the end.
  - **What each package actually delivered, verified locally**: P1 checker hardening + `fixtures/` self-test
    (good 11/11, five bad fixtures each failing exactly one check, foreign viewBox guarded); P2 `raster_measure.py`
    with contrast rescue (27 assertions; pale-stroke segments 0 -> 51) and `flat_pct` renamed `edge_sparse_pct`;
    P3 prompt suite + v5 + `prompt_matrix.py` (21/21, five versions, 6/7/11/11/12 checks, hashes pinned);
    P4 CAD arm with the Edge.Cuts outline folded in and **checker-driven retries** (38/38, dry-run contacts no
    model); P5 README/INSTRUMENTS/TROUBLESHOOTING (45 links, 0 failures, 30 scripts documented, 17 errors).
  - **Two corrections the agents made to my record, both accepted**: **v3's cue is inverted too** (group-rotated
    rect, butt at (50.98,40)), so v3 is **9/11** not 9/10 - no direction-aware rule can pass v3 and fail v4; and
    `post_outline.py` **never existed in the repo** (I had only ever run it from a scratch path), so P4 created it
    rather than duplicating.
  - **End-to-end after the merges (one generation, 50.7 s)**: **v5 scores 9/11 and is worse than v4's 10/11** -
    the added "butt x < 25" prose clause did not fix the direction and flattened the cue to **-18.2 degrees**,
    breaking the angle v4 passed at 30.0. **Prose constrains adjectives**; the rack improved as a lattice formula,
    the cue stayed prose and got worse. Next step stated, not taken: give the cue as tip/butt coordinates.
  - **P5's INSTRUMENTS.md records real script defects rather than fixing them** (hard_v4's copy-pasted docstring,
    the klein usage lines in flux/zimage arms, compose_v34's dead helper, check_geometry_v2 not accumulating group
    rotations) - a fair division: documentation of what exists, not silent repairs inside a docs package.

- October 21 (image track, **v4 pool prompt: 10/10 on geometry, and the cue points the wrong way**):
  `RESULTS-V4-FINAL-PASS.md`, `hard-task-pooltable-v4.json`, `check_ace_geometry.py` (now 11 checks).
  - **The ladder, each prompt on its own checks**: v1 prose **2/7** -> v2 prose with geometry **6/7** -> v3 in the
    app's coordinate system **9/10** -> **v4 with the rack as a lattice formula 10/10**.
  - **The rack is now exactly the app's lattice**, measured from the drawing: x = 75.00 (apex), 76.95, 78.90, 80.85,
    **82.80 with five balls at y = 20.5..29.5**. `x = 75 + k*1.9493`, `y = 25 + (j - k/2)*2.25` - **expressing a
    lattice as arithmetic** did what "row spacing 1.95, rows widen toward the foot rail" could not.
  - **But the render shows the cue drawn (25,25) -> (48.74,12.5)**: tip on the ball, **butt pointing at the rack**,
    so the stick would drive the ball away from the rack. **All ten geometric checks passed on a semantically
    inverted diagram**, because every one of them measured shape and none measured **direction**. An eleventh check
    ("butt x must be less than the cue ball's x") drops it to **10/11** and names the defect.
  - **Lesson to keep**: a geometric check cannot catch a semantic inversion - the render still has to be looked at.
  - **Harness note**: v4's first reply was a bare ``` fence and nothing else; adding "output the raw SVG, starting
    at <svg, no code fences" produced the document. A formatting instruction, not a geometry one, was the
    difference between 0 and 10.

- October 21 (image track, **mined Kevin's app source: v3 pool prompt scores 9/10**):
  `RESULTS-V3-ACE-CONSTANTS.md`, `hard-task-pooltable-v3.json`, `check_ace_geometry.py`, `hard_v3.py`.
  - **Source over screenshot**: `github.com/kevinelong/ace-new-site`, `frontend/index.html` gave the real constants -
    playfield `(0,0)-(100,50)` 2:1 in `viewBox="-8 -8 116 66"`; corners `(1.5,1.5)...` **r 3.5**; sides `(50,1)`,
    `(50,49)` **r 2.5**; **ball r 1.125**; head/foot spots **`(25,25)`/`(75,25)`**; rack rows apex-on-foot-spot with
    **row spacing `BALL_D*sin60 = 1.9493`**; **8-ball centre of row 2, 15-ball back-centre**; diamonds at **eighths
    with 50 omitted**; ghost ball dashed `0.3,0.2`, target line red `2,0.8`.
  - **Iterations on their own checks**: v1 prose **2/7** -> v2 prose-with-geometry **6/7** -> **v3 in ACE's own
    coordinate system 9/10**.
  - **The one failure is a real geometry error**: the rack is a **rhombus, not a triangle** - `x` stepped by
    **1.125** (one radius) instead of the 1.9493 row spacing, so rows advance diagonally and the back row spans
    3.38 units of x instead of 0. **The fix is a formula, not an adjective**: `x = 75 + k*1.9493`,
    `y = 25 + (j - k/2)*2.25` for row k, ball j.
  - **Three more detector corrections** (14-16): diamonds are rotated `<rect>`s not `<polygon>`s; the cue sat inside
    `<g transform="rotate(30 25 25)">` and the checker read only the child's own attributes - it now accumulates
    group rotations; both were the same error as the rest of the day, trusting a structure the artifact did not use.

- October 21 (image track, **Kevin's diagnosis confirmed: the v1 pool prompt was the defect, 2/7 -> 6/7**):
  `RESULTS-PROMPT-V2.md`, `hard-task-pooltable-v2.json`, `check_geometry_v2.py`, `hard_v2.py`.
  - **v1 under-specified the rack**: no **foot spot**, no statement of which way the **apex** points, no
    **back-row-parallel-to-the-foot-rail** requirement, no cue-ball spot - and v1's checks **counted circles instead
    of locating them**, so a table with its **side pockets on the short rails** passed as "six pockets".
  - **v2 states the real geometry** (long axis horizontal, foot end right, apex on the foot spot pointing at the
    head end, back row just inside the foot rail, side pockets at the **long**-rail midpoints, cue ball on the centre
    line at the head quarter, cue ~30 degrees). Result: **bare 2/7 -> 6/7**, and the two previously total failures
    (**apex on the centre line**, **back row parallel**) now pass. Kit config: 3/7 -> 5/7.
  - **Three detector bugs of mine before the checker could judge** (errors 11-13): the pockets rule demanded
    `short_rail == 2` while counting corners separately, so a correct table failed; cue angle was read without
    normalising direction (a tip-to-butt cue reads **-153.4 deg**, axis **26.6 deg**); and the table rect was
    discarded as "background" whenever the SVG's own dimensions equalled the table's - which a well-formed drawing
    does.
  - **Remaining failures are real model errors**, not ambiguity: the v2 bare drawing puts the **cue ball off the
    head quarter**, and the kit drawing still misses **apex and back row**. Same family as `VAILDATE` - the
    instruction is present and the model does the approximate version.
  - **Split worth keeping**: prompt ambiguity yields drawings that *look* right, and **only geometric checks tell
    you which you have**.

- October 21 (image track, **the primitive vocabulary is the lever - and my checker nearly hid it**):
  `RESULTS-KIT-EXPERIMENT.md`, `hard_arm_kit.py`. Testing the synthesis that B could be given E's advantages:
  - **Progression on the cue angle**: bare spec **0°** -> + worked example **0°** -> + kit with
    `line_at(x,y,degrees,length)` **0° in 3/3** (the model drew the cue as a `<rect>` 128x8 and **used no lines at
    all**) -> + **`<rect>` banned** (table as four lines) -> **-11.3°, 30.0°, 30.0°: off-axis in 3/3**.
  - **Why**: SVG's natural primitive for a long thin object is an axis-aligned `<rect>`, and a rect cannot express
    an angle without `transform`, so the angle-capable helper sat unused. **The vocabulary available did not change
    the drawing; the vocabulary withdrawn did.** E's `seg()` takes endpoints, which makes angles trivial - that is
    why E computed 30° and B did not.
  - **My checker nearly buried the result**: it demanded a cue within **20-45°** and **stroke-width >= 4**, both
    invented - the prompt says only "angled toward the cue ball", and the model omitted stroke-width. Under the
    prompt's real requirement **all three pass**, two at exactly **30.0°**. Ninth instrument error of the exercise,
    same shape as the rest: a check encoding my assumption instead of the specification.
  - **Settled**: a worked example is necessary but not sufficient (it took E 0->6/7 and did nothing for B, because
    examples show surface); **restrict the primitive set and the model computes**; checker-driven repair never
    fired usefully here because the first attempt already used the wrong primitive.
  - **Open**: `pooltable-kit-lines-try3.svg` is **not well-formed XML** even though its cue is correct at 30°, so
    validity - not geometry - is B's remaining failure in the lines-only medium, the same axis on which E fails when
    its script will not run.

- October 21 (image track, **prompt-scaffolding controls: the 6/7 tie was not equality**):
  `RESULTS-CONTROLS.md`. Kevin asked whether both methods got the same prompt. **Task text yes, scaffolding no**:
  B got a specification, E got a specification **plus a verified pcbnew template** (`seg`/`circ`/`rect`/`text`,
  `SaveBoard`, a rotation hint) **and a retry loop that fed errors back**.
  - **Controls run**: B bare **6/7**; **B + worked example 6/7** (unchanged); E with template **6/7**;
    **E bare 0/7** - `AttributeError: 'NoneType' object has no attribute 'Add'` on both attempts, **no artifact**.
  - **The tie was not equality**: **E needs the template to work at all (0 -> 6)**, while **B is unchanged by it
    (6 -> 6)**. On unaided capability **B is the more robust route** - the opposite of the impression the renders
    give. A method whose validity depends on a template carries the template as production cost.
  - **B's remaining failure is comprehension, not scaffolding**: the worked example contained an **angled** line and
    B still drew the cue horizontally, while adopting the example's *stylistic* cue (filled -> unfilled circles) and
    ignoring its geometric one. Same family as the local model writing `VAILDATE`: it reads the request, then does
    the easy version.
  - **E's angle was arithmetic, not understanding** - the template's `seg()` takes coordinates, so the model had to
    compute `15*cos(30°)`. **The medium forced the precision.**
  - **My own rule broken and recorded**: both controls were launched concurrently against a single-slot Ollama, so
    their wall times (59.3 s, 82.9 s) are contaminated and unused; only content and validity are read.
  - **Standing**: B is the more robust generator, E the more exact one when scaffolded; the production answer is the
    combination - generate in the medium that forces arithmetic, then verify containment and angles
    programmatically, since each method's remaining failure is the check the other would pass.

- October 21 (image track, **hard task: pool table in shot setup - both methods 6/7, failing differently**):
  `RESULTS-HARD-TASK.md`, `hard-task-pooltable.json`, `hard_arm.py`, `check_containment.py`.
  - Task declared before any run: 2:1 table, six pockets, 15 balls in a 5-row triangle, a CUE ball, and an
    **angled cue stick**. Seven machine-checkable properties.
  - **Method B (code -> SVG): 6/7.** Aspect exactly **2.0**, six pockets, 15 racked + cue, **22/22 balls inside the
    table** - and the cue stick **horizontal**, the one thing that needed an angle.
  - **Method E (code -> KiCad): 6/7.** Aspect **2.0** (80x40 mm), pockets, 15 + cue, and the cue **explicitly at
    30°** (`15*cos30`, `15*sin30`) - with the rack placed **beyond the right rail** (x 86.5-89.5 mm on a table
    ending at 85): **10 inside, 12 outside**.
  - **They fail on different axes** - global containment versus local trigonometry - and a containment check before
    accepting would have caught method E; an angle check would have caught method B. Both now exist as numbers.
  - **Four instrument faults found building it, none of them model errors**: the few-shot example had **no circle
    helper**, so E first drew balls as tiny line dots (adding `circ()` yielded 22 circles); **`--page-size-mode 2`
    fits the board area, empty without Edge.Cuts**, so the drawing was a **54x64 px speck** (fixed with
    `post_outline.py`); **cropping by rewriting the SVG viewBox failed** on path-command assumptions (**error 9**,
    replaced by raster cropping); and the **.kicad_pcb parser was wrong twice** - KiCad 10 writes **millimetres**
    not nanometres, and nested S-expressions defeat regex (balanced-paren extractor, shapes selected by layer).

- October 21 (image track, **speed/accuracy chart; eighth instrument error, caught by Kevin**): the chart is
  `ai_bench/image-models-20261020/chart-speed-vs-accuracy.svg` + `.png` (2x, opened in Photos). Axes: median wall
  time per diagram (log) against OCR-exact label accuracy; filled = 1024 corpus, hollow = 512 variant; Pareto
  frontier drawn; method E shown as a diamond with n=3.
  - **The chart makes the ranking visible**: the frontier is entirely code methods - Z-Image 512 (2.0 s, 0.786)
    -> Z-Image 1024 (5.1 s, 0.811) -> method B (13 s, 0.876) -> method E (~15 s, source labels 3/3). **klein is
    dominated** (slower and 0.2 worse than Z-Image) and **schnell is dominated twice**. **FLUX dev has no point at
    1024 at all** - it renders blurred there, so the "champion" configuration is absent from the plot.
  - **Error eight, and the first one Kevin caught before I did**: the converter prepended a background `<rect>`
    *before* `<svg>`, producing two root elements, so the SVG was invalid; I screenshotted the browser's **XML
    error page** and reported it as the chart. Fixes now in the script: **validate well-formedness and assert a
    single root before rendering**, and **look at the rendered PNG** instead of trusting the screenshot call.
  - Also fixed twice over: the inline chart uses `var(--fg)`-style theme colours, which are **undefined in an
    external viewer** (invisible chart), and the external copy needs an explicit **white canvas** because the
    inline version deliberately has none. Literal hex values are baked into the file.
  - Design fixes after the first correct render: method E's caption was clipped, method B's ran off the right edge,
    and two annotations sat on the frontier line - all resolved with a wider canvas, right-anchored captions and a
    programmatic **overflow check** over every `<text>` bounding box.

- October 21 (image track, **method E driven by the model: 3/3 first-attempt, after two failed harnesses**):
  `RESULTS-METHOD-E-LLM.md`, `cad_arm.py`.
  - **Harness A** (API described in prose) -> **0/9**, every script dying on
    `AttributeError: 'BOARD' object has no attribute 'SetWidth'` - the model wanted to "set board dimensions" and
    invented the call. **Harness B** (seed varied per attempt, temperature raised after the first failure) -> **still
    0/9**. **Harness C** (a **verified working example** plus an explicit prohibition) -> **3/3 clean on the first
    attempt**.
  - **The lesson is about the harness, not the model**: re-sending an error at temperature 0 with one seed
    **reproduces the same sample** - my retry loop was a no-op dressed as a fix, and varying the seed did not help
    either, because the error is the model's reading of the API, not sampling noise. **Only changing the information
    in the prompt changed the outcome.**
  - **Results**: `flow-1` **160 paths / 4 `<text>` / 9.9 KB**, labels **4/4**, render **axis 100 %, OCR 4/4**;
    `circuit-1` **54 paths / R1,C1 / 3.9 KB**, labels 2/2; `blueprint-1` **31 paths / B,A / 3.2 KB**, labels 2/2.
    **~15 s of generation per script**, every artifact a **true vector with real text**.
  - **Seventh instrument error caught**: the recolouring step searched SVG **attributes** (`stroke="#F2EDA1"`) while
    KiCad writes colour as **CSS in `style`** (`stroke:#F2EDA1`), so the first render stayed pale, edge detection
    found nothing, and "KiCad diagrams cannot be scored" would have been the wrong conclusion. After the fix the same
    diagram scores axis 100 %, OCR 4/4, 62 traced paths.
  - **Standing**: method E is the **most precise and most fragile** route - installed CAD stack plus a correct script,
    but then exact, tiny and editable, which is what makes later animation possible.

- October 20 (image track, **method E works: a coder model drove KiCad and produced true vector**):
  `RESULTS-METHOD-E.md`.
  - **Harness established**: `pcbnew` 10.0.6 builds a board from Python, `kicad-cli pcb export svg` needs
    **`--mode-single` plus a file path** (`-o dir` silently produced nothing) and **`--exclude-drawing-sheet`**
    (without it the export carries a 33-group frame and 23 extra text elements). Artifact: **172 paths, 4 real
    `<text>`, 10.6 KB** for a silkscreen flowchart - a true vector with **no tracing step at all**.
  - **Raster proxies are invalid for this arm**: rendering it detects **zero straight segments twice** because
    F.SilkS exports as **pale yellow on white**, which defeats Canny while OCR still reads the text. Same class as
    OCR-at-512: a vector-native arm must be scored **from the source**, not from a picture of it.
  - **Model-driven test**: `qwen3-coder:30b` wrote a 4,683-character `pcbnew` script in **48.9 s**; it **exited 1**
    (`NameError: name 'OK' is not defined`, from `print OK`) **but had already saved a valid board**, which exported
    to **48 paths and 2 `<text>` elements reading exactly `R1` and `C1`**, OCR **2/2**.
  - **The mirror image of the FLUX blur**: there, success status + broken image; here, failure status + correct
    drawing. **The exit status is not evidence about the artifact in either direction** - the rule this track keeps
    re-learning.
  - Method E's failure mode is **script validity, not geometry**, and a one-line "run, read the error, fix, rerun"
    loop would have turned it into a clean success - a harness change, not a model change.

- October 20 (image track, **door-gap check; two more calibration steps, both mine**): `RESULTS-DOORS.md`,
  `validate_doors.py`.
  - `floor-1` asks for *"one door gap in each room wall"*, which closure cannot express (doors connect rooms by
    design). The check now finds **internal partitions** (column/row runs where the wall mask covers a large share
    of the span) and counts **gaps** inside each: non-wall runs of at least 10 px.
  - **Calibration 1**: v1 counted the **outer walls** as partitions (full-span bands with zero gaps) and failed both
    drawings; bands within 10 % of an edge are now excluded as perimeter. **Calibration 2**: v1 demanded a fixed grid
    (2 vertical + 1 horizontal); with perimeter excluded the *correct* drawing has 2+2 and the wrong one has 2+0, so
    the rule is now *at least one internal partition each way, each with one or two gaps* - the gap count is the
    content, not a shape I imposed.
  - **Result: `floor-1-s1` passes; `floor-1-s0` fails for having no horizontal partition**, so its two rows of rooms
    are open into each other - exactly what the render shows.
  - **One prompt, three defects, three instruments**: duplicate `BATH` (label multiset), missing horizontal partition
    (door-gap scan), and the earlier missing `A`/`B` (source label check). No single measure would have found all
    three.

- October 20 (image track, **topology checks; fifth instrument correction; a duplicate the counts could not see**):
  `RESULTS-TOPOLOGY.md`, `validate_topology.py`, `validate_labels_multiplicity.py`.
  - **Crossing direction passes 2/2** (`process-1`): connectors span the lane divider and all go downward, which is
    what the prompt asks. **Arrowheads fail 0/1** (`blueprint-1`): zero polygons, zero multi-vertex paths, zero short
    segments - the dimension lines genuinely have no heads, so the earlier "unmeasurable" label was wrong and the
    check is now real.
  - **Instrument correction #5: my closure test penalised what the prompt requires.** The floor plan renders with
    **door gaps**, and the frozen prompt says *"one door gap in each room wall"* - so counting enclosed regions
    contradicts the spec (1 and 3 "enclosed rooms" on drawings that are correct in that respect). The criterion is
    **retired with its reason recorded**.
  - **The replacement catches a real defect**: the rendered plan carries **BATH twice** (six labels where the prompt
    names five). "At least 4 labels" passes and "every required string present" passes, because a **duplicate** is
    invisible to both. `validate_labels_multiplicity.py` compares the **multiset** of text nodes: **`floor-1-s0`
    fails (BATH 2 vs 1), `floor-1-s1` passes**.
  - **Method B scorecard**: labels present **19/19** (after repair); multiplicity **1/2**; structural counts where
    pinned **10/10**; shape **8/9**; crossing direction **2/2**; arrowheads **0/1**; VLM structure **44/57**;
    didactic **45/57**.
  - **Lesson, now five times in one day** (rung order, `flat_pct`, exact counts, uncalibrated proxies, closure vs
    doors): **a measurement was wrong before a model was, every time** - and each was caught by looking at the
    artifact rather than trusting the number. That habit is the track's real output so far.

- October 20 (image track, **shape checks built and calibrated four times before they could judge**):
  `RESULTS-SHAPE-CHECKS.md`, `validate_shape.py`, `shape-rules.json` (v4).
  - Counts went blind on the five free-form prompts, so shape is measured instead: lane dividers, lane crossings,
    circles, parallel plates, filled wall bands, nodal layout - all deterministic on the SVG source, under a
    second for nine documents, no vision model.
  - **The calibration history is the finding**: **2/9 -> 5/9 -> 7/9 -> 8/9**, and **every correction was to my
    proxy, not to a drawing**. process-1's crossing exists (`y=220 -> 440`) while the divider sits near y~360, so
    a midline test could never see it; circuit-1's plates are **56 px apart** and **256 px long on one seed vs
    64 px on the other**; floor-1's walls are **filled black rects 32 px thick with no `stroke-width` at all**;
    blueprint-1 emits **no SVG `<marker>`**, so a marker-based dimension check is unmeasurable, not failed.
  - **One genuine failure survives**: **`blueprint-1-s1` is missing labels A and B** - source check and OCR agree
    (0/2), two independent instruments. Same document that needed the label repair earlier.
  - **Method B's honest structure/shape score: 8 of 9 documents pass every check**, on top of every document
    having all required labels in source after one repair round.
  - **Rule recorded**: a proxy must be calibrated against the artifact before it is allowed to judge it -
    otherwise the instrument measures its own assumptions, and "the model failed" is really "my threshold encoded
    a guess about how the drawing would be built". The rules file carries the reasoning, not just the numbers.
  - **Stated as unmeasurable, not passed**: blueprint dimension arrows, wall closure (topology, not counts), and
    lane-crossing direction (the check proves spanning, not meaning).

- October 20 (image track, **the structural validator failed its own first flight - and that is the finding**):
  `RESULTS-STRUCTURE-VALIDATOR.md`, `validate_structure.py`, `structure-expectations.json` (v2).
  - Method B emits SVG, so structure is **countable** (rects, connectors, text nodes) - a deterministic check
    instead of asking a vision model "are there exactly four boxes?". v1 froze **exact** counts everywhere and
    scored **8/19**; reading the failures showed the **instrument was wrong**: a two-bedroom plan legitimately has
    **five** text elements, a timeline's four ticks **are** connectors, a right-angle org connector is **three**
    segments, a swimlane's lane rectangles inflate any box count, and dimension text is legitimately extra.
  - **v2** splits constraints into `_exact` (prompt truly fixes it), `_at_least` (prompt fixes a minimum) and
    **unconstrained** (free-form geometry), with the reason for each change recorded in the file. Result **19/19**.
  - **The honest reading of 19/19: a validator that passes everything tests nothing.** v2 only has teeth on the
    five prompts whose structure is genuinely pinned (`flow-1`, `bar-1`, `org-1`, `network-1`) - **10/10 documents
    correct there** - while it can no longer catch what is actually wrong elsewhere: `process-1` draws **12
    rectangles for a three-box swimlane** and 8 connectors where one lane crossing is asked, and `blueprint-1`
    carries **27 connectors and 8 labels** for a two-label drawing.
  - **Next instrument for the free-form prompts is a shape check, not a tighter count**: lane count and a single
    cross-lane arrow for `process-1`, dimension-line presence for `blueprint-1`. Not built.
  - **Lesson recorded**: the first version of a measure is a hypothesis about what matters; both passes are kept.

- October 20 (image track, **512 variant measured: dev runs, dev does not win; resolution is a variable**):
  `RESULTS-512-VARIANT.md`. All four arms re-run at **512x512** (10 prompts, seed 1234) because dev blurs at
  1024 but renders there.
  - **At 512: Z-Image 0.786 OCR / 31.5 paths / 2.0 s / 9,269 MiB; schnell 0.749 / 62.5 / 6.1 s / 10,502;
    dev 0.704 / 105.5 / 11.2 s / 11,803 (424 MiB free, floor breach); klein 0.613 / 50.5 / 3.0 s / 10,970.**
    **dev is mid-pack, not the champion** - it beats klein, ties schnell within noise, and loses to Z-Image on
    labels, paths, speed and VRAM. At 1024 it does not render at all. So the reputation is **not reproduced on
    this card at either resolution**.
  - **The trap, recorded**: **OCR at 512 is not comparable to OCR at 1024**. Code's source labels are 100 % at both
    sizes, yet its rendered OCR reads **0.876 at 1024 and 0.261 at 512** - half-size text stops being legible. So
    the 512 table ranks **diffusion arms against each other and nothing else**; resolution is now a **first-class
    variable** in the protocol, and the 1024 corpus stays the reference because teaching text needs pixels.
  - **The VRAM floor is resolution-dependent too**: Z-Image peaks 9,269 MiB (2,958 free) at 512 but 11,165-11,794
    (433-1,062 free) at 1024, so a floor claim must name the resolution.
  - **Path economy scales with resolution** (code 69 -> 24, Z-Image 28 -> 31.5): path counts are comparable only
    within one resolution.
  - **Blender capability, checked before scripting**: Blender 5.2.2 **exports only Grease Pencil to SVG**
    (`grease_pencil_export_svg`); `io_curve_svg` registers an SVG *importer* but **no curve exporter**, so the
    "curves to SVG" route in the briefs does not exist in this build. **KiCad 10.0.6 does export SVG**
    (`kicad-cli sch export svg`), so its arm is viable for electrical/diagram content.

- October 20 (image track, **dev blocked; Z-Image floor is a distribution; reserve flag is not a fix**):
  `RESULTS-DEV-BLOCKED.md`.
  - **FLUX.1-dev could not be measured**: five configurations (Q4_K_S 20 steps with FluxGuidance 3.5, the same
    without `--reserve-vram`, 30 steps, Q5_K_S, and classic CFG 3.5 with no guidance node) all produced **blurred
    images** - Laplacian variance **0.6-5.4** against **299** for schnell, **731** klein, **834** Z-Image and
    **1,200** for a hand-drawn control. Recorded as **unscored, not zero**: dev is neither vindicated nor refuted,
    and the failure is specific to **dev weights through ComfyUI 0.18.2 + city96/ComfyUI-GGUF on Blackwell**,
    since schnell at Q4_K_S is sharp through the same loaders and VAE.
  - **Ruled out with evidence**: the VRAM reservation (identical 1.5 with and without), the quantisation (Q4 and
    Q5 blur equally), the guidance mechanism (FluxGuidance and classic CFG both blur), step count (30 steps only
    lifts 1.5 -> 5.4), and the VAE (shared, verified at the official 335,304,388 bytes).
  - **Next route for dev, tried the same day**: ComfyUI's **fp8 dev checkpoint** (16.06 GB) blurs identically
    through `CheckpointLoaderSimple` (**Laplacian 1.1**), and moving T5 to **`device: cpu`** changes nothing
    (**1.5**). The diffusers route is closed: **`black-forest-labs/FLUX.1-dev` returns 403** on the stored token.
  - **The blur is resolution-dependent**: the same fp8 weights at **512x512 render sharply (Laplacian 236.6, 12 s
    instead of 40-82 s)**, while 1024x1024 blurs in every configuration. So it is a **silent quality collapse at
    1 MP** in this stack (ComfyUI 0.18.2 + fp8/GGUF FLUX dev + Blackwell + 12 GB), not a loader, encoder or model
    problem - schnell is sharp at 1024 through the same path. **Same class as Strata #2856**: a successful exit
    status hiding a broken image, which is exactly why every arm here is scored by OCR and a trace pass.
  - **Declared, not run**: score **all four arms at 512x512**, where dev demonstrably works, making resolution a
    protocol axis instead of a constant.
  - **Z-Image's floor status is a distribution, not a number**: peaks across runs were **11,165-11,794 MiB**, i.e.
    **433-1,062 MiB free** - sometimes over the 0.5 GiB floor, sometimes not. **`--reserve-vram 1.2` did not cap it**
    (11,210 MiB on a cold single image, 11,794 MiB in the batch, and the batch scored identically at 0.811/13-20).
    So the honest statement is **marginal against the floor**, never "compliant".
  - **Still the best-value change of the day**: the label validator + one repair round took method B from
    **68/70 to 70/70** labels in source, all 19 documents fully labelled, with no new weights and ~55 s of compute.

- October 20 (image track, **four arms; the brief's champion finishes last; repair loop works**):
  `RESULTS-FOUR-ARMS.md` + `RESULTS-ARMS-20261020.md`. Added today: FLUX.1-schnell Q4_K_S (4 steps, cfg 1.0,
  gated repo reached through the stored HF token, VAE from a mirror at the official 335,304,388 bytes) and a
  source-level label validator with a repair round.
  - **FLUX.1-schnell is last on labels (OCR 0.552, 3/20 perfect), last on traces (115.5 paths median) and
    ~last on didactic (27/60)** - it wrote `VALID-DATE` and `TORE`, and added colour fills and drop shadows the
    prompt explicitly forbade, which is exactly why it traces into four times the paths of the other arms.
    **This does not refute FLUX**: the reputation belongs to **dev at 20-30 steps**, which is non-commercial and
    gated; schnell at 4 steps is the harshest text condition in the family. The honest sentence is that **the
    configuration recommended for a 12 GB card is not the one that earned the reputation**.
  - **Z-Image-Turbo is the diffusion arm that does this job**: OCR **0.811**, 13/20 perfect, best didactic of the
    image models (**36/60**), 5.1 s, 28 paths - and **479 MiB free VRAM, under the 0.5 GiB floor** (klein passes
    with 1,877 MiB free). FLUX also breaches it at 485 MiB free.
  - **The cheap harness fix worked and changed the ranking**: source-level validation found **68/70 = 0.971**
    labels in method B's SVGs where OCR said 0.876, and one repair round took it to **70/70 = 1.000**, all 19
    documents fully labelled. **OCR under-reported code by 10 points** because small text (tree-1's seven node
    numbers) does not survive the render. For a code arm the **source** is authoritative; for diffusion, OCR is
    all there is.
  - **Ranking after four arms**: B (labels 1.000, structure 77 %, didactic 79 %, editable) > Z-Image
    (0.811/62 %/60 %, floor breach) > klein (0.614/62 %/47 %, passes floor) > schnell (0.552/58 %/45 %).
  - **ComfyUI/engine gotchas added**: the BFL VAE repo is **gated behind manual approval** while the community
    GGUF port is public, so the VAE must come from a mirror (verified by exact byte size); Z-Image's **int8
    convrot** checkpoint does not load (`KeyError: 'int8_tensorwise'`), the **nvfp4** one does; the frontend is a
    separate pip package.
  - **Still untested**: FLUX.1-dev (licence + gate), SD3.5-M (**403** - licence not accepted on the account),
    Blender/KiCad script arms, and the animation protocol.

- October 20 (image track, **three arms measured on the frozen corpus**): `RESULTS-ARMS-20261020.md`.
  B = `qwen3-coder:30b` writing SVG; klein = FLUX.2-klein-4B GGUF Q4_K_M (4 steps, cfg 1.0); Z-Image =
  Z-Image-Turbo **nvfp4** (9 steps, cfg 1.0). Same corpus, same scorer, 1024x1024.
  - **The table**: OCR exact **0.876 / 0.614 / 0.811** (B / klein / Z-Image); images with every label correct
    **14/19 / 3/20 / 13/20**; structure checks **44/57 (77 %) / 37/60 (62 %) / 37/60 (62 %)**; didactic answers
    **45/57 (79 %) / 28/60 (47 %) / 36/60 (60 %)**; paths median **69 / 27.5 / 28.0**; axis median
    **100 / 100 / 93.8 %**; wall **13 s / 5.0 s / 5.1 s**; peak VRAM **n/a / 10,350 / 11,748 MiB**.
  - **Text fidelity is the discriminator**, as the smoke test predicted: for teaching diagrams the label is the
    payload, and Z-Image is 2.6x better than klein on full-label images while sitting 2 points off code.
  - **Diffusion wins the trace axis outright** (27.5/28.0 paths against 69) - but method B's 69 is the *worst
    case*: its real artifact is a 1-3 KB SVG with real `<text>`, which needs no tracing. Path count is fair for
    diffusion and misleading for code.
  - **Z-Image is the diffusion model to keep** and **breaches the 0.5 GiB VRAM floor** (11,748 MiB peak = 479 MiB
    free) while klein passes with 1,877 MiB free. Reported as a floor breach, not silently accepted.
  - **Neither diffusion arm is deterministic at fixed seed** (PNG hashes differ between identical runs), so small
    arm differences must be read against that noise - the LLM track's noise rule, applied here.
  - **Two ComfyUI/engine facts worth their cost**: the **int8 `convrot` Z-Image checkpoint does not load**
    (`UNETLoader` -> `KeyError: 'int8_tensorwise'`); the **nvfp4** variant does, and matches this Blackwell card.
    ComfyUI also needs **`comfyui-frontend-package`** as a separate pip install.
  - **Cheapest known improvement, still unbuilt**: a label validator that requires every required string as a
    `<text>` element and re-asks on a miss - takes B's 0.876 toward ~1.0 with no new weights.

- October 20 (image track, **first real numbers; klein-4B staged; Blender+KiCad installed**): Kevin's decisions -
  download on **D:**, install Blender and KiCad now, **DeepSeek API allowed for scoring, everything else local**.
  - **Method B measured** (`ai_bench/image-models-20261020/RESULTS-METHOD-B.md`, `result-method-b-*.json`):
    `qwen3-coder:30b` writing SVG for the 10 frozen diagram prompts, 2 samples each -> **19/20 valid documents**,
    **axis alignment median 100 %**, **major colours median 2**, **traced paths median 69** (range 25-323),
    **OCR exact mean 0.876 with 14/19 fully matched**, 8-22 s per image plus one 180 s timeout.
  - **Prediction confirmed with a refinement**: failures are **omitted labels and inefficient structure**, not
    overlapping text. `blueprint-1` drew perfect geometry and **0/2 labels**; `tree-1` scored **axis 0 %** which is
    *correct* for a tree, so axis must be read against prompt intent; `process-1` drew **309-323 paths** against a
    median of 69 - readable (OCR 2/2) and badly traceable, exactly the case the protocol warns about.
  - **The cheapest improvement in this whole track is a harness fix, not a model**: validate that every required
    label exists as a `<text>` element, then ask for a repair. That takes 0.876 toward 1.0 with no new weights.
  - **Staged on D: exactly as the HF API promised** (byte-for-byte: 2,604,311,104 / 3,848,213,998 / 336,211,292):
    `flux-2-klein-4b-Q4_K_M.gguf`, `qwen_3_4b_fp4_flux2.safetensors`, `flux2-vae.safetensors` under
    `D:/models/comfyui/{diffusion_models,text_encoders,vae}`, with `extra_models_config.yaml` given a `d_drive`
    section (backup kept). **`city96/ComfyUI-GGUF` cloned into custom_nodes** and `gguf`/`sentencepiece`/`protobuf`
    installed into the ComfyUI venv, because core ComfyUI cannot load a `.gguf` UNet without it.
  - **Blender 5.2.2 LTS** and **KiCad 10.0.6** installed and verified (`kicad-cli` at
    `%LOCALAPPDATA%\Programs\KiCad\10.0\bin`). **Both refuse direct launch from Git Bash - use `cmd.exe`**, the
    same quirk as the ComfyUI venv interpreter.
  - **First diffusion image, smoke test only** (`RESULTS-KLEIN-SMOKE.md`): FLUX.2-klein-4B Q4_K_M via
    `UnetLoaderGGUF` + `qwen_3_4b_fp4_flux2` (CLIPLoader `type=flux2`) + flux2-vae on ComfyUI 0.18.2 headless,
    **4 steps cfg 1.0, 16.1 s for the first 1024x1024 image including load**. Scored: **37 paths** (identical to
    the hand-drawn control), **axis 95.8 %**, **2 major colours**, OCR **3/4**.
  - **The miss is a real model error, not an OCR weakness: it rendered `VAILDATE`.** A two-letter transposition
    inside a requested word, in an image whose geometry is otherwise better than method B's (heavier strokes,
    arrowheads, better composition). So the two methods fail on **different axes** - diffusion on text fidelity,
    code on label omission - and the hybrid assignment falls out of evidence: **diffusion supplies the look, code
    supplies the text**, or diffusion output is admissible only after an OCR check plus a repair pass.
  - **Not yet run**: the full 20-image klein arm (with VRAM sampling and a determinism check), the
    structure/didactic VLM scoring, Blender/KiCad script arms. The smoke test's steps/cfg were a guess, not the
    card's recommendation. Method C stays an unmeasured external row per the local-only decision.
  - **ComfyUI gotchas, both cost time and are now known**: it needs **`comfyui-frontend-package`** as a pip
    package (0.18.2 ships the frontend that way; installing all of `requirements.txt` would risk torch), and a
    `.gguf` UNet needs **`city96/ComfyUI-GGUF`** plus `gguf` in the venv. Headless start:
    `python main.py --base-directory ... --extra-model-paths-config ... --port 8188`.

- October 20 (image track, **goal restated: teaching diagrams, later animations; CAD arms declared, nothing
  installed**): `ai_bench/image-models-20261020/PROTOCOL-CAD.md`. The four production methods are now four arms of
  one corpus, and the choice is **content-driven, not taste-driven**:
  - **LLM writes SVG directly (B)** for flowcharts, timelines, org charts, swimlanes, annotated 2D - exact
    geometry, real `<text>`, layered and editable, animatable later with CSS/SMIL, **no install and no download**.
  - **Blender `bpy` (D)** when 3D or motion enters: keyframes, camera moves, parametric objects; 2D via
    orthographic render, Freestyle or curve export.
  - **KiCad `pcbnew` (E)** only when the content is electrical: S-expressions and a real layout engine, nothing else
    in the list can express a netlist. **Using KiCad for a flowchart is a category error** and using diffusion for
    a labelled diagram throws away editability, which is what teaching material needs most.
  - **Diffusion + trace (A)** stays for illustrative 2D where exactness is not the goal.
  - **Costs measured today: neither Blender (~350-400 MB, own bundled Python, `--background --python`) nor KiCad
    (~1.2-1.5 GB, `kicad-cli`/`pcbnew` only from its own Python) is installed.** Method B needs nothing new.
  - **New scoring axes for D/E, because exact geometry is free there**: **validity** (does the script run and the
    document render), **editability** (text vs outlines, named/layered objects, one path per semantic element), and
    **animation-readiness** (is there a time parameter at all). Trace metrics apply to A only.
  - **Subset rule**: each arm is scored only on prompts it can express (`kind` in `prompts-diagrams.json`), every
    table states the subset, cross-subset comparison is forbidden, and the overlap (schematic, blueprint,
    flowchart) is where arms must be compared.
  - Predictions recorded before any run: B beats A on editability and axis alignment and loses only to crowded
    layouts; **B's failure mode will be layout, not geometry**; Blender wins animation-readiness trivially and
    loses setup time; KiCad is the most reliable and the narrowest.
  - Animation is a **separate protocol revision** (frame-level OCR/structure/trace plus a continuity measure),
    declared when the first animated asset is attempted, not bolted on now.

- October 20 (image track, **focus set to 2D vector-traceable output; instrument validated, no model weights**):
  the goal is charts, blueprints, floor plans and schematics that survive an auto-tracer, so the metric is no
  longer "looks clean" but **traces cleanly**. `ai_bench/image-models-20261020/`: `PROTOCOL-2D.md`,
  `prompts-diagrams.json` (10 diagram prompts, 2 seeds = 20 images/arm, labels + structure checks),
  `trace_score.py`, `make_synthetic.py`, `INSTRUMENT-VALIDATION-20261020.md`.
  - **Instrument validated against ground truth before any download**: a hand-drawn flowchart (4 boxes, 3
    connectors, 4 labels, 2 colours, all axis-aligned) scored **37 paths / 447 nodes / 17.1 KB / axis 100 % /
    2 major colours**, and a soft gradient scored **164 paths / 3,044 nodes / 170 KB / 30 colours / axis 75 %** -
    a 4-15x separation on the axes that matter.
  - **One metric failed its own control**: `flat_pct` scores a smooth gradient as *flat* (93.6 % against the
    diagram's 97.7 %), because it measures absence of sharp edges, not absence of gradients. **`colours_major`
    and SVG size are the gradient detectors.** Recorded rather than quietly renamed.
  - **`cairosvg` does not work on this box** (missing native `libcairo-2.dll`); SVG re-rasterisation goes through
    **Chromium** at a fixed viewport. OCR (rapidocr) still to install.
  - **The brief's FLUX arithmetic is wrong**: dev Q5_K_S 7.72 + FP8 T5 4.56 + clip_l 0.23 + VAE 0.32 = **12.83 GB**
    against a 12,227 MiB card **before activations**, so the "no system fallback" configuration cannot be the one
    being quoted 30-50 s/image. Admissible: Q4_K_S 6.34 + fp8 T5 4.56 (~11.45 GB), or Q5_K_S with the encoder
    offloaded - measurable, unlike the claim.
  - **Licences at source**: FLUX.1-dev `other` (non-commercial) **gated**; FLUX.1-schnell apache-2.0 **gated**;
    SD3.5-medium `other` **gated**; **FLUX.2-klein-4B apache-2.0, ungated** - which is why klein-4B is the first
    diffusion arm.
  - **Three methods are now three arms of one corpus**: A diffusion+trace, B **LLM writes SVG directly** (same
    metrics minus trace fidelity, no download, runnable today), C cloud native-vector (Recraft/Firefly) which
    stays an **external reference row**, not a measured one, because it cannot be reproduced offline.

- October 20 (**LLM track paused; image track declared, no download**): state is recorded in
  `local-llm-lab/CONTINUE-HERE.md` (tracked; the ai_bench copy was never in a repository and is archived in `instruments/`) and git is clean at `5997b15`. Nothing resident: 43.6 GiB free
  physical / 41.5 GiB commit / GPU 1.3 GiB idle.
  - **New track: local image generation, measured the same way.** `ai_bench/image-models-20261020/PROTOCOL.md`
    plus **`prompts.json`** frozen before any model runs: **18 prompts in 6 categories, 37 yes/no checks, 54
    images per arm** at 1024x1024 and seeds {1234, 5678, 9012}. The correctness guard is a count, not an
    opinion - `text` (exact string), `count`, `spatial`, `attribute`, `negation` (expects "no"), and three
    `scene` prompts with no checks for a qualitative gallery only.
  - **Measures mirror the LLM protocol**: load time, cold first-image latency, steady-state median/p95 over 54
    images, **peak VRAM sampled at 250 ms** (the q2c lesson - a silent clamp looks like success), OOM count,
    checks passed, **determinism** (same prompt+seed twice, PNG bytes), and a **cross-quant PSNR/SSIM delta** at
    the same seed, which is our next-token-agreement idea in pixels.
  - **Sizes verified at source, not from the blog post**: FLUX.2-klein-4B GGUF Q4_K_M **2.60 GB** (Q8_0 4.30,
    BF16 7.75) + `qwen_3_4b_fp4_flux2` **3.85 GB** + `flux2-vae` **0.34 GB** = **~6.8 GB**;
    Z-Image-Turbo diffusion `int8_convrot` **6.20 GB** (nvfp4 4.51, bf16 12.31) + encoder fp8 **5.63** (fp4
    3.48) + `ae` **0.34 GB** = **~8.3 GB**; SDXL-Turbo baseline ~7 GB. **The 4B text encoder is a separate
    8.04/5.63/3.48 GB component** - "11.8 GB FP8" is the whole stack resident, which is why quant mixing
    matters on this card. **FLUX Klein is `FLUX.2-klein`**, and a newer `flux-3-image-klein` appeared
    2026-10-14 (not in the brief; separate decision). The **9B is licence `other`**, checked before download.
  - **ComfyUI Desktop 0.8.27 is already installed** (`%LOCALAPPDATA%\Programs\ComfyUI`, basePath
    `Documents\ComfyUI`, uv venv CPython 3.12, `models/` holds only an SD1.5 checkpoint, `custom_nodes` empty).
    Its interpreter is `.venv\Scripts\python.exe` (**Python 3.12.11, torch 2.10.0+cu130, CUDA available,
    RTX 5070**), and **Git Bash cannot launch it** - `command not found` even though it exists and is
    executable; call it as `MSYS_NO_PATHCONV=1 cmd.exe /c ".venv\Scripts\python.exe script.py"`. Disk for
    weights: **C: 90.4 GB, D: 252.8 GB** free - keep weights on D: via `extra_models_config.yaml`.
  - **Order of work, declared**: SDXL-Turbo baseline first (proves harness, scorer and determinism end to end),
    then FLUX.2-klein-4B Q4_K_M with Q8_0 as its quant pair, then Z-Image-Turbo int8 + fp4 encoder, then the 9B
    only if its licence is acceptable. Every arm gets a prediction before its run.

- October 20 (lead 2, **no inference**): **the Maya video converges on the same knob, and its bandwidth model
  survives a check against our own rows.** Morgans Code, "Is $1,500 All You Need to Run DeepSeek V4.1 Flash?"
  (`mat0oOXVCcU`, 2026-10-20, manual subtitles, one comment). Note:
  `ai_bench/queue-20261016-shortlist/LEAD-20261020-maya-bandwidth.md`, `status: lead`.
  - **Project Maya**: MIT, 13 days old, 52 releases, **derived from Strata**, for GLM 5.3 Flash and DeepSeek
    V4.1 Flash; experts on GPU, then RAM, then NVMe. Its **1.1.17 fixed a real prefill bug** - prompts fed in
    **16-token windows** on multi-card splits - and a 32k prompt went **99 -> 1,010 tok/s**. That is the same
    variable as the other video's `-b`/`-ub`, in a different engine, so **chunk size is now the top of the test
    queue** and it is a prefill lever, which our one-sentence `RATE_PROMPT` cannot see.
  - **Its bandwidth model checked out on our numbers, measured the same day.** The GGUF tensor table gives
    **0.527 GiB of expert bytes per token** for Qwen3.6-35B-A3B (8 of 256 experts routed, 16.875 GiB of expert
    tensors). Our measured **47.4** and **83.0** tok/s imply **26.8** and **32.4 GB/s**; this box copies at
    **46.0 GB/s**. One constant (~29 GB/s) predicts both points within 12 %, so decode is bandwidth-bound and
    the cache's gain is predictable from how much of the expert set it holds.
  - **The uncomfortable half: we achieve 60-70 % of the bandwidth the box can move.** That gap is the honest
    headroom, and it is not a prefill knob - it points at thread count and expert-read pattern, which is
    consistent with `-t 16` buying only 3.5 % at rung 0.
  - **New instrument idea worth building**: **next-token agreement rate against a reference build**. The video
    prices quantisation that way (DeepSeek default build agrees with the original 92.6 % vs 96.4 % for the
    original run the same way; GLM small build disagrees 17 %). Our answer letters (92/93 everywhere) are far
    too coarse - they would not separate arms whose probabilities moved 0.5-1.7 pp.
  - **Not actionable here**: DeepSeek V4.1 Flash cannot run on 64 GB + 12 GB (178 GB at 2-3 bit, ~230 GB
    guidance); GLM 5.3 Flash's small build (~95 GB, runs with 32 GB RAM by streaming) is the only new candidate
    that could fit, and it would be a third engine - a decision, not a step. Strata **closed** Maya's upstream
    GLM PR, so nothing here argues for a version bump.

- October 20 (lead, **no run**): **a self-tuning video hands us the one llama.cpp knob this lab has never
  tested - `-b` / `-ub` - and its regime is ours.** Weights & Wonders, "I asked Qwen to Optimise Itself"
  (`B4QKh3mcxRs`, 2026-10-19): Qwen3.8-Flash-Next 3-bit, **82 GB on a 48 GB RTX 8000** (so a model bigger than
  the card, experts refetched per chunk - our `--cpu-moe --load-mode none` shape), an agent tuning llama.cpp for
  2 h under a quiz + OOM guard. Winner **`-b 8192 -ub 4096`** (automatic is 2048/512), which alone took its test
  job 36 -> 26 s; MTP three-ahead plus big chunks reached 23 s. Full note with the mapping to our rows and the
  proposed ladder: `ai_bench/queue-20261016-shortlist/LEAD-20261020-ubatch-video.md`, `status: lead`.
  - **Three of its findings replicate ours independently**: all-48-threads slowest (our 8/16/24 ladder),
    MTP alone wall-negative (our 2026-10-08: +31.2 % per token, -7.3 % wall), and squeezing KV slower
    (our q1: residency is 9-11x).
  - **One conflicts and should not be reconciled by discarding it**: their "expert cache in VRAM did not help"
    against our +75 % at rung 5,376. At 48 GB their experts mostly fit already; at 12 GB ours cannot. Both
    results put the same cost centre - expert fetches per chunk - and imply **ubatch and cache rung may stack**.
  - **Our instrument is blind to it**: `RATE_PROMPT` is one sentence, so prefill and ubatch have nothing to act
    on. Any `-b`/`-ub` test needs a 4k-16k-token prompt, separate prefill/TTFT/decode reporting with the first
    request before any warmup, and must run at **rung 4,096**, because 5,376 leaves only 683 MiB of VRAM for
    bigger compute buffers.
  - **Read its direction, not its decimals**: one run per configuration, no variance, and its intermediate
    numbers sit inside the 8-28 % start-to-start spread this lab has measured on Strata.

- October 20 (KV residency replication, **run**): **`--kv-resident 32768` is a 9-11x decode lever, and this
  lab's own 2026-10-16 measurement of it was an artifact of the machine's prior workload.**
  `ai_bench/queue-20261016-shortlist/` (`DECLARATION-20261020-q1.md` before the load, then
  `q1-kv-residency-20261020.md`, `result-q1-strata-kv-residency.json`, dated sections of
  `logs/engine-q1-strata-*.log`). Engine v0.1.40.3, pack `q2_0`, `--kv int8 --max-context 65536
  --resident-budget-gib 2`, arms differ by one token.
  - **The numbers, from the engine's own per-request lines, n=94 per arm:** base **7.2** tok/s (10-16) and
    **7.6** (10-20); `--kv-resident 32768` **8.1** (10-16) and **69.1** (10-20, 21.3-89.0), with a standalone
    repeat at **83.0** (n=6). Distributions do not overlap today (lowest resident 21.3 vs highest base 9.2).
    **Letters 92/93 in all four arm-runs**, so the knob moves rate and not answers.
  - **What explains it:** not the cache config (2,832 experts / 3.65 GiB vs 2,813 / 3.62), not the build, not
    the pack, not the parsing. The 10-16 base arm started **42 seconds after a 12,838-second Colibri run**
    ended, and the resident arm ran inside the same half hour; today both ran on a box rebooted overnight with
    36 GiB free. The streaming arm is insensitive to that state (7.2 vs 7.6) and the resident arm is not -
    **hypothesis, not measurement**: the test that would settle it is the A/B re-run straight after a heavy
    workload, which this item did not do.
  - **Standing consequence: a rate claim inherits the machine's prior workload.** Record what ran *before* a
    measurement, not only what runs during it - the one-workload rule has that second half.
  - **The flag has to go through the config's `args`**: `serve/server.py` has zero occurrences of `kv-resident`,
    the engine binary has 6. Read the placement back from the engine log, not from the server accepting a key.
  - **A bookkeeping correction against myself:** I declared q1 "never started" from `status.json`, while
    `REPORT.md` and `AGENTS.md` both recorded it finishing on 10-16 (3,585 s). The dry-run line sits above the
    real run block. **Per-item REPORT blocks and dated entries outrank status files.**
  - No engine resident afterwards; gates clear; nothing under the frozen instruments touched.

- October 20 (cache ceiling, **run**): **the engine clamps an over-sized cache instead of refusing it, and the
  real ceiling is the 0.5 GiB GPU floor.** `ai_bench/queue-20261016-shortlist/`
  (`DECLARATION-20261020-q2c.md` before any load, then `q2c-cache-ceiling-20261020.md`, `q2c-floor-6144.py`,
  `result-q2c-floor-6144.json`, `result-q2c-floor-repeats.json`, `result-q2c-admissible-rungs.json`).
  - **`--moe-cache-mib 6144` on this 12,227 MiB card does not fail.** It came up in **11.6 s** and served at
    **88.4-90.9 tok/s**, having granted about **5.6 GiB** (0.5 GiB less than asked) and leaving **405-429 MiB**
    free. Prediction said a CUDA allocation error and no server: **wrong**, and it is the useful half. The log
    line is `common_fit_params: failed to fit params to free device memory: n_gpu_layers already set by user
    to 99, abort` - the auto-fit declined and the cache took what was left.
  - **Swept against the floor**: 4,096 -> 1,942 MiB free (73.7/75.8 tok/s), 5,120 -> **911** (82.6/83.4),
    **5,376 -> 683 (82.7/83.6, the admissible maximum)**, 5,632 -> **453 (fails)**, 6,144 clamped -> 405-429
    (88-91 tok/s, fails). So **~83 tok/s is the best admissible configuration** and **+75 %** against the
    cache-off control, up from the +65 % the ladder's 4,096 rung showed.
  - **Standing consequence:** climb rungs until free VRAM approaches 512 MiB, stop before it, and **label any
    clamped run** - a clamped rung's cache size is not the number in the flag, so read the loaded configuration
    back from VRAM rather than trusting the command line.
  - **Comparability trap:** idle VRAM was **831 MiB** on today's clean desktop but ~**1,982 MiB** earlier in the
    same day, so the same rung reads ~1.1 GiB higher in the ladder's rows. Compare **engine-only** figures
    across sessions, never the totals.
  - No engine resident afterwards; gates clear. Twelve loads in this item, none longer than 23 s.

- **Standing rule (2026-10-20, Kevin's instruction): the README is updated whenever a result changes a
  recommendation *or* adds real knowledge - and it keeps a "Tried, and it made no difference" record.** Null
  results, wrong predictions, artifacts and abandoned arms belong in it beside the wins, because the next
  attempt otherwise repeats them. Three surfaces move together after every run: this file's dated entry, the
  README's recommendation section (§1), and the README's corrections (§4); then commit and push.

- October 20 (thread count, **run**): **`-t 16` is not a general default for CPU-MoE runs - once the expert
  cache is on, the thread count stops mattering.** `ai_bench/queue-20261016-shortlist/`
  (`DECLARATION-20261020-q2b.md` before the load, then `q2b-thread-rerun-20261020.md`,
  `result-q2b-thread-rerun.json`, `q2b-thread-rerun.py`). Same build b11480, same flags, **only `-t`
  different**, order forward then backward, n=2 per arm, 164 s for eight loads.
  - Rung 0: **t=8 48.80 -> t=16 50.50 tok/s (+3.5 %)**; rung 4096: **76.51 -> 76.86 (+0.5 %)**. Prediction
    scored **4/4**, including "2048/4096 still far above rung 0 under both thread counts".
  - **The caveat that keeps it out of the recommendations:** at rung 0 the 3.5 % sits **inside the arm's own
    spread** (t=8 runs 50.22/47.38 = 5.6 %, t=16 runs 52.58/48.42 = 7.9 %); at rung 4096 both arms are tight
    (1.5 % / 1.1 %) and the gap between them is 0.5 %, i.e. absent. A cache-off thread effect needs n>=4 per
    arm or a decode longer than 160 tokens; **n=2 cannot resolve 3.5 % against a 5-8 % spread.**
  - **Artifact recorded so it is not repeated:** the **first** request after a load reports prefill ~99 tok/s
    and the **second** 50-60, because the second prompt hits the prompt cache. A warmed prefill row measures
    prompt-cache reuse, not prefill; rate tables take first-probe prefill.
  - README updated accordingly: §1 gains the expert-cache bullet (the real recommendation - **+65 % decode at
    the 4,096 MiB rung**, with the VRAM-engagement and build-naming conditions) and the thread bullet; §4
    gains both refuted predictions and a new **"Tried, and it made no difference"** list carrying the decision
    loader migration, the two smallest cache rungs, the thread doubling and the prefill artifact.

- October 20 (expert-cache ladder, **run**): **q2, declared 2026-10-16 and never started, is measured - and
  the declared prediction is refuted on all three clauses.** `ai_bench/queue-20261016-shortlist/`
  (`DECLARATION-20261020-q2.md` before the run, then `q2-moe-cache-ladder-20261020.md`,
  `result-q2-moe-cache-mib-ladder.json`, `result-q2-warm-control.json`, `result-q2-vram.json`). One workload,
  staged `b11480`, `-t 8`, `--cpu-moe --load-mode none`, cold machine after an unclean reboot, 1,882 s.
  - **Decode rises monotonically to the top rung**: **47.4 / 45.3 / 45.7 / 58.6 / 66.8 / 78.3** tok/s at
    **0 / 256 / 512 / 1024 / 2048 / 4096** MiB - **+65 % at 4,096**, letters **90/93 at every rung** (same as
    the reference row), so the knob moves rate and not answers. Shape matters: a **dead zone to 512 MiB**
    (45.3-45.7 is at or below no cache), a knee at 512-1024, then near-linear. **Prefill gains first**
    (72 -> 93 -> 101 tok/s by 512) and flattens; decode gains last. The prediction said the opposite on
    every count, and said the control would be 35-40 tok/s when it is 47-50.
  - **The rung order had to be controlled, and it was worth 6 %, not 65 %.** The ladder runs 0 -> 4096 while
    every rung re-reads the same 20.4 GB file, so page-cache warming could manufacture the curve. Warm
    file cache, fresh process: rung 0 **50.25 / 50.13** against cold **47.44**, rung 4096 **79.39 / 81.17**
    against **78.28**. Repeatability: three rung-0 runs span 47.4-50.6, three rung-4096 runs span 78.3-81.2.
  - **Engagement had to be proven separately, because b11480 logs no MoE-cache line at all** - today's engine
    sections contain only prompt-cache warnings, which is exactly #30697's "silent knob" case, and a silent
    knob cannot be separated from an inert one by speed. VRAM does it: idle 1,982 MiB, rung 0 **7,229**,
    256 **7,493** (+264), 1024 **8,263** (+1,034), 4096 **11,335** (+4,106) of 12,227 - within 10 MiB of the
    request. **The rule from here: a `--moe-cache-mib` result without a VRAM-or-log engagement check is
    unscored.**
  - **4,096 is the top rung because the card is full, not because the curve flattens** - 892 MiB left against
    the 0.5 GiB floor, so a 6,144 rung is a *floor* question and the floor must be re-read before the load.
  - **Build naming is load-bearing**: b11480 is **LRU**; `#30637` made it 50/50 SLRU from **b11732**, so these
    rungs do not transfer to a newer binary. **`-t 8` is inherited, not optimal** (16 threads measured 32.3 vs
    30.4 on the a3b on 2026-10-19): a 16-thread rerun of the 0 and 4096 rungs is the cheap follow-up.
  - No engine resident afterwards, gates **39.0 GiB free physical / 43.6 GiB commit**. The box rebooted
    uncleanly at **2026-10-19 21:03:55** (Kernel-Power 41, no bugcheck code, no power-button timestamp), which
    is why the 07:30 scan had to be run by hand - the task recorded **Missed=1**, so check `Missed` rather
    than assuming a trigger fires.

- October 20 (Ollama native decision path, **run**): **the item owed since 2026-10-16 is closed, and the price
  the shortlist quoted was already paid.** `ai_bench/ollama-decision-20261020/` (`PREDICTION.md` first, then
  `REPORT.md`, `native_replay.py`, `result-laya-q8.json`), declared and run after the 10-20 scan, one workload,
  no download, no engine bump, no gate change, nothing under `local-llm-lab`'s frozen instruments touched.
  - **The installed build is 0.40.6, not 0.40.4** - `ollama --version` says so, so the "one ordinary upgrade"
    was an auto-update that had already happened. Every later note that prices the replay as an upgrade is
    stale; quote the version from the binary, not from this file's history.
  - **The native loader takes the decision architecture.** `FROM laya--Laya-Q8_0.gguf` (sha256 `c06528c5...`,
    449,397,600 B) created `laya-q8` (`ac917eb9321c`) first try, and `ollama ps` reports **1.1 GB, `100% GPU`,
    context 8192, runner `llamacpp`** - a CUDA device, unlike the CPU `/v1/systemone` rows.
  - **The screen reproduces, cell for cell.** Frozen 18 windows, frozen 0.85 threshold: native `--ask`
    **14/18, 0/4 caught, 0/14 false alarms**, identical with the two-option `--choice` workaround and identical
    to `decisions-20261007-v1`'s llama.cpp row. Sixth engine/model combination, same zero.
  - **The numbers move by half a point, not by an answer.** Per-window p(stuck) against the reference:
    **max |delta| 0.0168, mean 0.0052**. The "all 46 probabilities match exactly" clause stays **unscored**,
    because the CLI exposes one rounded scalar, not the vector.
  - **Latency was guessed the wrong way round:** **94 ms median / 125 ms warm p95**, against the reference's
    94/183 and Colibri's 1.7-2.1 s median. Same median, better tail.
  - **The finding that matters:** the CLI's *verdict* is not the lab's operating point. It answers **"yes" on
    14 of 18 windows** - **4/4 stalls caught with 10/14 false alarms**, where rule R6 gets 4/4 and 1/14. Anyone
    wiring `ollama run laya --ask` into an agent guard buys the catch rate at ten times the alarm rate; the
    confidence, not the verdict, is the usable output.
  - Deterministic: a second full pass reproduced all 18 answers and confidences exactly. Model unloaded after
    the run; gates re-read at 39.06 GiB free physical / 43.77 GiB commit. `laya-q8` (1.1 GB) stays in the
    Ollama store until a slot is needed.

- October 20 (news scan): **`NEWS-2026-10-20.md` is written against `NEWS-2026-10-19.md`, and its first
  job was to make "closed" unreadable as evidence.** Reading only - nothing downloaded, installed, built or
  run, no engine started, no inference, no benchmark, and nothing under `C:/Users/kevin/ai_bench` read or
  touched.
  - **Strata shipped a stable release one day after the beta: v0.2.1** (published **2026-10-20T08:19:38Z**,
    `prerelease: false`), engine packages **0.1.46**, update feed sequence 102, plus an attached
    **0.2.1.1** the same day (Windows long-path Terminal fix, Terminal 0.1.46.1, needs one reinstall).
    Seven of its eight new defaults are Radeon/Linux/Intel/two-card; what reaches us is the **draft layer
    now counted in the fit check (~1 GB of VRAM with MTP on)** against our 0.5 GiB free-VRAM floor, a
    per-model **MTP on/off switch**, and hand-set options no longer overwritten.
  - **The maintainer closed the tracker, so a closed issue means nothing.** On 2026-10-19T15:50-15:57Z he
    closed >1,300 open issues/PRs ("closed here does not mean rejected"), including **#2940, #2856, #2894,
    #3059, #2936, #3140, #3166**; reopening needs a retest on 0.2.0-beta, an area-prefixed title, the issue
    form and a `/reopen` the bot checks (#3075 passed it at 2026-10-20T14:58:03Z). **Every "closed" in these
    notes from 10-18/10-19 must be re-read against the source before being quoted as fixed.** I did that for
    the two text-level defaults: **`presence_penalty: 1.5` is still merged under every non-thinking request
    at `v0.2.1`** (`serve/server.py:4675` + `MODEL_CARD_SAMPLING` at 7594-7597, which lists it for
    `qwen4exp` instruct and both `qwen35moe` sets), so #2940's mechanism is present in 0.1.46 although the
    issue is closed; the **prefill chunk is unverified for 0.1.46** (the 0.2.1 notes never mention it and
    `setup.py:7028` still writes `--prefill auto`), so `--prefill 512` stays the declarable neutraliser.
    A **third** sampling hazard is visible in the same source (~4985-4995): on repeated reasoning the server
    retries with **temperature ≥ 1.0 and presence_penalty ≥ 1.5** without the client asking - declare it,
    claim nothing about when it arrived.
  - **0.1.46 is not a speed change for our card, on the first table in our class.** **#3189** (RTX 5090,
    nine arms, toolkit/flags/model/config held equal): **0.1.45 → 0.1.45.3 = +9.5 % at 16K and +10.7 % at
    32K**, CUDA toolkit irrelevant (±0.3 %), **0.1.45.3 → 0.1.46 = nothing for a single RTX 50**. The same
    report states the noise it fought: **8-28 % between engine starts at an unchanged setting (#1332)** -
    twelve times our own sub-1 % llama.cpp repeat spread, so any Strata A/B needs interleaved rounds.
    **#3252** (A100 sm_80: -9/-10 % decode, -20 % prefill) is real on a card we do not have and does not
    reproduce on the P100/A4000 the maintainer tested (0.2.1 tip 7-10 % faster than 0.1.45 there).
  - **The reference model's engine is the one that loses decode with context.** **#2464** (updated
    2026-10-20T13:59Z): Qwen3.6-35B-A3B on the q36 engine reads **109.3 / 85.7 / 40.3 / 23.4 / 14.6** tok/s
    at **256 / 4K / 32K / 65K / 114K** tokens, while **llama.cpp holds 92.2 / 91.3 / 87.3** on the same file.
    Mechanism is in our own `setup.py` read: q36 KV is **fp32**, `11 * 2 * 256 * 2 * 4` = **45,056 B/token**
    (**~1.4 GiB at 32K, ~2.8 GiB at 65K** on a 12 GB card), and `own_path_context()` gives **32,768** below
    16.5 GB of VRAM. The int8-KV PR that helped (#2698) was **closed in the reset, not merged**. So #2894's
    gate (`strata --families`, `setup.py:6779/6995` - one command, a run, unverified here) is no longer the
    only obstacle: if it clears, the comparison is fair at 4K-16K and misleading at 65K.
  - **Our own Coder pack changed upstream.** `ISTA-DASLab/…-GSQ-RCO-Coder-GGUF` is now **`bba88856f8c3`**
    (2026-10-19T17:48:41Z, first shard 29,608,446,496 B); ISTA replaced that shard and re-indexed the kept
    experts (**#3448**: 2 of 12,288 profile pairs still match). `setup.py:92` still pins `5348543e…`
    (`# 2026-09-29`), which is what our staged copy is - so our recorded Strata rows reproduce and **a fresh
    setup today fetches different bytes under the same name**. Any re-stage records its revision.
  - **llama.cpp changed our model family's numerics.** **#30865** (merged 2026-10-20T12:58:13Z) drops the
    two precision overrides in the **Kolibri-1 router**; builds on either side can differ in text, so the
    Kolibri item names its build. Two independent MTP breakages landed next door (**#30860**: qwen4exp +
    `--spec-type draft-mtp` aborts at load; **#30782**: 0 % draft acceptance after an update), so the
    +31.2 %/-7.3 % MTP result cannot cross a build boundary without re-baselining - print draft acceptance.
    **#30697** now shows **SLRU (#30637) changing which Vulkan settings work while the bug persists**, and
    its own case 3 loads with the cache **silent** - the engagement assertion is still mandatory.
  - **Colibri put our GGUF family on its CUDA chain**, which turns yesterday's trap into a choice: **#2252**
    (2026-10-20T03:13Z) gives qwen36 a CUDA chain for GGUF block formats, **#2250** adds qwen36's MTP head
    on Vulkan/CUDA/CPU, and **#2257/#2258** promote routed experts from the host pool to the card as a
    conversation routes them. So the GGUF probe is **two declared arms, CUDA and Vulkan**, with the log
    naming the kernels - **#2189's Q4_K question is still unanswered** (last comment 2026-10-18T08:14Z).
  - **Research index reached 2026-10-19, and the first paper is about our own harness split.** **2610.26632**
    "When the harness decides success: state that cannot be re-observed": deleting context costs a model
    **nothing when the fact can be re-looked-up and drops it to chance when it cannot**, a **92.5 pp**
    difference (90 % CI [89.5, 95.5]) - the cleanest external statement of why `longctx` and `ledger` fail
    differently, and of why the state-note-per-turn rule matters. **2610.26797** analyses **Jev/JevAny**
    calibration: a student inherits the teacher's bias and agreement with the teacher cannot reveal it -
    which is what a 0.85 threshold sweep silently assumes. **2610.26827** (evidence preservation: QA accuracy
    under-reports faithfulness loss), **2610.26722** (repetition-termination, the mechanism behind our ledger
    loop and Strata's repeat-recovery path), **2610.26650** (score a repair's target set and its update
    separately - the axis `repo2` approximates).
  - **Checked and unchanged:** Ollama 0.40.6 / 0.40.7-rc0 / installed 0.40.4 (the decision replay is now
    **owed for a fifth day**, minutes of work); Colibri no release since v2.0.0, #2189 and #2091 unchanged;
    the four HF core packs by revision and size; llama.cpp v0.7.0 with **fourteen b-tags in 24 h**, all
    `prerelease: true`; #30793 (0 comments), #29371, #29922; exllamav2 v0.3.2, koboldcpp v1.123.1, sglang
    v0.5.22, vllm v0.32.0. **`magnitudedev/magnitude` moved 0.2.9 → 0.2.10** (2026-10-20T05:56Z) and now
    **shows which backend it uses per GPU** - the attribution check our iGPU probe had to invent; our
    Magnitude row is a 0.2.9 row and any re-measure names the build.
  - **The ranked shortlist it hands the queue, cheapest first:** the Ollama native decision replay (fifth
    day); **our GGUF on Colibri as a two-arm CUDA-vs-Vulkan probe** (no download, but the engine predates
    #2252); the expert-cache ladder **naming its build** (SLRU from b11732) with the engagement assertion;
    the cold-vs-cold expert-profile pair, **now expected small** (the shipped profile is only the third sort
    key behind learned heat; stale vs rebuilt = 44.8 vs 43.6 tok/s inside ±5 %) and needing **n≥2 starts per
    arm** against the 8-28 % spread; Kolibri Q3_K_M on a **named** stock build with **first-request TTFT
    before any warmup**; **`STRATA_ADAPT_OVERLAP` pinned deliberately at 0.1.46** with interleaved rounds;
    and the **#3059 Windows file-cache patch**, still a build because the patch was closed by the reset, not
    merged. Also owed and not ranked: the eight Colibri arithmetic items at `--timeout 400`, and - new - a
    **Qwen3.6-on-Strata context ladder** only if `strata --families` clears the gate.

- October 19 (applied changes): **the two conclusions from the reading-fidelity run are in `config.yml` now**,
  both verified by a live call (`CFG-OK`) and a YAML parse. `slow` was `deepseek-flash` - the same tier as
  `smol`, so the "thorough analysis" role did no work; it is **`deepseek-v4-pro`** now. `defaultThinkingLevel`
  is **`low`**, because thinking was 56 % of generated tokens (355,055 of 639,605 in the four-day session) and
  every DeepSeek tier scored 9/9 on exact-fact extraction. Escalate with `--thinking high` when a turn is
  reasoning-heavy; revert is one line.
  - **Thread ladder on the local a3b (Qwen3-30B-A3B Q4_K_M, `--cpu-moe`, 256-token decode, fixed prompt):
    8 threads 30.4 tok/s, 16 threads 32.3 (+6 %), 24 threads 29.5 (-3 %).** This box has 24 logical cores,
    and every run so far used `-t 8`; the honest finding is that 8 was within 6 % of the optimum, not that
    it was wasting 2-3x - dual-channel memory saturates well before 24 threads and 24 oversubscribes.
    **Use `-t 16` for CPU-MoE runs from now on.**
  - **Scoreboard for the session's spend, kept because it reorders the levers: cache reads **$0.660 (55 %)**,
    output $0.384 (32 %), uncached input $0.166 (14 %), total $1.21. The largest measured gain is not model
    routing or thinking level but **not carrying a 430k median prompt**: re-briefed turns would cut cache
    reads ~14x, i.e. roughly 60-70 % of the total, and remove the compaction risk at the same time.
  - **`tools/start-lab-session.cmd` exists now, because a bare `omp` auto-resumes** the most recent session
    for the working directory - i.e. it would re-open the 848k-peak session and continue its shape.
    `--goal` is the documented bypass for autoResume. The script cds into the repo (per-project session
    namespace instead of accumulating under `%TEMP%`), passes a goal that names the state notes rather than
    restating them, and takes `high` (adds `--thinking high` for judgment-heavy work) and `check` (prints
    the resolved command, starts nothing) in either order. Verified by launching: a fresh session appeared
    under `sessions/-local-llm-lab/` with `model_change` and `thinking_level_change` records and no inherited
    turns; the empty test session was then removed.
  - **The nightly scan now passes `--thinking high` explicitly** (`tools/daily-news-scan.cmd`). Without it
    the new `defaultThinkingLevel: low` would have quietly downgraded the one job where reasoning keeps
    earning its keep - it corrected its own headline on 10-18 and recorded a reporter's retraction on 10-19.
    Verified with the same flag set through `omp -p` (returns SCAN-OK).

- October 19 (reading fidelity + how we work): **a top-group local model read yesterday's 50 KB scan
  faithfully and still made the two errors that matter.** `instruments/reading-fidelity-20261019/`, nine
  questions over `NEWS-2026-10-19.md`, ground truth frozen before either arm ran, temperature 0, no web.
  Cloud (DeepSeek V4.1 Flash through `omp --no-skills`) **9/9 in 9.9 s**; local (Qwen3-30B-A3B-Thinking
  Q4_K_M, llama.cpp b11461, `--cpu-moe`) **7/9 + one partial in 86.3 s**. The local arm survived the
  retraction (§1.3), the +22.6 % NUMA correction, and refused the Q4_K fast-path trap - but
  **substituted a merge timestamp for the build id `b11732`** and **inverted the two-sided backend
  comparison** (it gave Vulkan the 28.4/8.9 figures; the document gives those to CUDA-alone). That is the
  same error shape as this lab's own historical misses: plausible, locally well-formed, and wrong.
  Nine questions, one document, one sample each - the *shape* of the failure, not a rate.
  - **Why this instrument instead of the 414-check suite:** the top local group already scores 414/414 and
    692/693, i.e. at the suite's ceiling, so that suite has no headroom to detect a cloud-local difference
    on the tasks we actually run. Saturating instruments manufacture ties.
  - **Consequence:** extraction and transformation stay local; anything that pairs two numbers or names a
    specific build/commit/version goes to the cloud - or through local with a re-read step for exactly
    those two facts.
- October 19 (session forensics): **the work is not out of local reach; our habit of one giant session
  is.** The four-day session that produced this work: 493 turns with recorded usage, **median prompt
  430,322 tokens**, peak **848,437** (one compaction, fired at the peak), **83 % of turns above 131k** and
  producing 84 % of output tokens, total cost **$1.17** at **99.5 % cache-read**. So a 131k local row could
  not have taken most turns *as the session was structured* - yet the same turns, re-briefed from the state
  note, need 10-30k. The state-note-per-turn rule is what makes local viable, not a limitation of the
  models. Cost is also settled: an API session of this size is not a budget argument for local.

- October 19 (news scan): **`NEWS-2026-10-19.md` is written against `NEWS-2026-10-18.md`, and it
  replaces a number yesterday's file headlined with a pinned version of the same measurement.** Reading
  only - nothing downloaded, installed, built or run, no engine started, no inference, no benchmark, and
  nothing under `C:/Users/kevin/ai_bench` read or touched while the Colibri knowledge run owns the slot.
  - **The 0.1.44 decode regression now has a commit hash and a one-variable off-switch.** **#2936**
    (updated 2026-10-19T14:12Z, 13 comments) bisected 315 commits with 8 probe builds to **`661ff29`**,
    which flipped `adapt_overlap()` from `return !(e && e[0]=='0')` to `return e && e[0]=='1'` - ON by
    default on Linux CUDA in 0.1.43, **opt-in on every backend** from 0.1.44. **`STRATA_ADAPT_OVERLAP=1`
    restores 0.1.43 behaviour**, and the engine's own log line distinguishes the states (a *reason-less*
    `adaptive overlap: off` means every guard passed, i.e. it is just the new default). At tag `v0.1.45`
    the reporter verifies the function body and guard chain are **byte-identical to 0.1.44.1**.
  - **And the same thread corrects yesterday's headline, twice.** An added ESXi **NUMA-pinning** arm moved
    one arm by **+22.6 %**, so the *pinned* table is 0.1.44.1 **−8.3/−14.0 %**, 0.1.45 dual-off
    **−9.6/−11.0 %**, dual-ON **−7.5/−13.6 %** against 0.1.43 - **not −23/−27 %**, which was unpinned -
    and the reporter **retracts** their own earlier attribution to `STRATA_Q6K_EXPERTS`/
    `STRATA_MMQ_KQUANTS`. Two lab lessons: a host-placement change is larger than most effects we queue,
    and the bench host is part of the instrument (the 10-18 retraction is the same class).
  - **For our card the flip was the fix, not the bug.** The commit was made because **Blackwell desktops
    lose 19-21 % with overlap on** (#1964/#1975/#2010, quoted in the thread); the reporter's gain is a
    PCIe-pinned expert arena hiding a per-window PCIe wait. An RTX 5070 is a Blackwell desktop, so "do not
    move Strata for speed" must be rewritten as "unmeasured on our architecture, one env var to test".
    The 19-21 % figure is second-hand from the thread, not read at source - `status: lead` for us.
  - **Strata shipped v0.2.0-beta (2026-10-19T13:52:01Z) and it is `releases/latest`.** `prerelease:
    false` on a tag that literally says `-beta`, so `install.ps1`/`install.sh` (which resolve
    `releases/latest/download/...`) install it: **the `prerelease` field is uninformative in both
    directions across these two projects** (llama.cpp marks every rolling build, Strata marks none).
    Engine package **0.1.45.3**; app + terminal + engine, updated over a signed Ed25519 feed with
    test-start and rollback. Its notes never say `sm_120` and name **sm_86/sm_60** for the new decode
    defaults, with the identity gate (10 prompts, 4K and 20K exact prompt checks) identical on a 3060, an
    A4000 and a P100.
  - **Our card's first per-architecture table exists, and it is newer than 0.1.45.**
    `include/strata/core/sm120_series.hpp` is **ON by default on a compute capability 12.0 card** (five
    bitwise switches plus one KL-checked; measured on an RTX PRO 5000 Blackwell 72 GB with **every expert
    in VRAM**: a 4-token verify round 13.70 → 12.23 ms, same text). Its `git log` starts
    **2026-10-17T19:45:38Z**, i.e. after the 06:53Z v0.1.45 tag, so it arrived between 0.1.45 and
    0.1.45.3. Two parts are gated on SM count (fusions default only **on 80+ SM cards**;
    `STRATA_GR_DOWN_TG=2` below 80 SMs), and our card's SM count was **not** verified today, so which of
    the six apply here is open.
  - **A version bump also changes setup's thread count, which makes it a confound.** Setup "no longer
    writes half the logical threads" (it wrote 128 on a 256-thread machine); this box measures **24 cores
    / 24 logical** (no SMT), so the old rule wrote **12** and the new one writes **24**. The release's own
    measurement is that too many workers cost **0.65-0.73×** decode. Any Strata A/B across this release
    must pin the thread count explicitly.
  - **Two unfixed text-level defaults sit in the engine the installer now ships.** **#2940**
    (`presence_penalty: 1.5` on non-thinking, `temperature: 0` requests) is still open (2026-10-18T12:33Z)
    and the word `presence` appears **nowhere** in the 0.2.0-beta notes. **#2856** (filed 10-17, read in
    full today): on Windows with the prebuilt 0.1.45 HIP engine, prompts above ~512 tokens return
    **completely unrelated output**, caused by the new default prefill chunk (4096/2048/1024), with
    `--prefill 512` giving **4/4 correct** - and a second reporter's real-traffic split on an RTX 5090
    shows **draft acceptance falling 74.2 → 67.2 % uniformly**, >50K decode **−15 %**. Cheap neutraliser,
    declared experiment: `--prefill 512`.
  - **Our blocked item is blocked differently than yesterday's file said.** **#2894** now has two
    confirmations (2026-10-18 18:38Z/19:46Z) that `--build` **does not clear it**: the build succeeds and
    setup still prints `[X] this engine (0.1.45) does not run Qwen3.6-35B-A3B yet`. So it is a
    **capability gate**, not a prebuilt-binary problem, and "workaround: `--build`" is falsified. The
    release notes mention that model **only as an app-catalog entry**.
  - **llama.cpp replaced the expert cache's replacement policy.** **#30637 LRU → 50/50 SLRU**, merged
    2026-10-19T11:28:51Z (+60/−26), **1-5 % better than LRU** across two GPUs and two models
    (Gemma4-26B-A4B, Qwen3.8-Flash-Next); the disclosure says the author's AI assistant ran the
    experiments and wrote the change. Consequence for us: our staged **b11480 is LRU** and builds from
    **b11732** are SLRU, so **a `--moe-cache-mib` ladder is a measurement of one build's policy and must
    name the build**. Newest tag **b11734** (2026-10-19T14:08:40Z, ten builds past b11719); versioned
    release still **v0.7.0**.
  - **A measured Windows speed fix in our exact flags has its cost paid at the first request.** **#30449
    "Limit max CUDA pinned host buffer size to 4 GB"** (merged 2026-10-16T02:50:27Z) exists because
    without mmap (`--load-mode none`) CPU-resident MoE weights went into one `cudaMallocHost` that
    **fails on Windows and silently falls back to pageable**; **#30793** (2026-10-19T06:08:58Z) reports
    the other side, confirmed by reverting the PR: on a 384 GB box with CPU-resident experts, **first
    request TTFT 10 s → 60 s+**, RSS ~300 → 270-280 GB after load. Our throughput protocol's **64-token
    warmup would hide exactly this**, so first-request TTFT must be reported separately and before any
    warmup.
  - **Colibri backend routing can be silently wrong at 4-5×.** **#2239** (merged 2026-10-19T10:45:17Z):
    a CUDA run of a GGUF "computed every routed expert on the CPU" - RTX PRO 4000, **28.4/9 vs Vulkan
    115.6/48.5**; and **#2091** reports the reverse, a stale runtime plus `COLI_VULKAN=1` **silently
    forcing Vulkan**. **#2189's Q4_K question is unchanged** (Q4_K still unnamed among the fast-path
    kernels), so the "price our own GGUF" item now has three preconditions: the kernel question, a
    declared-and-verified backend, and the engine log naming which kernels ran. **71 PRs merged in a
    day**, no release since v2.0.0.
  - **Research: the index advanced to 2026-10-16, and the first new paper names a result we already
    have.** **2610.23818** "Acceptance Is Not Speed: Length Inflation in Training-Free Lossy Speculative
    Decoding": at each rule's most relaxed setting, relaxed verification accepts **1.34×** as many tokens
    per round but produces **1.54× longer completions**, and accuracy drops where verifier rounds are cut
    - with failures traced to **continued reasoning exhausting the budget needed for a final answer**.
    Our 2026-10-08 MTP result has the same shape (**+31.2 % per token, −7.3 % wall, +21.7 % tokens,
    accuracy unchanged**), though llama.cpp's spec path is lossless by design so the mechanism may not
    be the paper's. Actionable because Strata's `--spec-min-p 0.5` is a relaxed acceptance threshold: if
    that knob ever moves, **score answers and completion length, not accepted tokens**. Also read and
    relevant: **2610.23254** (most failed prompt-injection attacks are **ignored, 76-80 %, not refused**
    - our "0/4 caught, 0/14 false alarms" guard reporting cannot tell those apart), **2610.22953**
    (controlled Go terminology eval, fits `goproverbs`), **2610.22791** (harness and policy are mutually
    reinforcing - the sharper rationale for not adopting a second harness), **2610.23787** (DLite:
    draft acceptance loses up to 80 % under agentic context, which our MTP note already saw as 33 % on
    free-form code).
  - **Packs:** the core set held by revision and size (ISTA `ed59f920`, Myric `ed6030d7`, Qwen3.6
    APEX-MTP-Strata `30e1a1c8`, bartowski `ffd6001f`). `Aleph-Alpha/Kolibri-1` moved 2026-10-19T10:39Z for
    `Add transformers_version to config.json (#13)` **only** - recorded so `lastModified` there is not
    read as a weight change. `lte-ai/GLM-5.3-Flash-Strata-Q2Q3-Experts` restructured 20 → **1,533 files**
    (794.58 GiB). New Kolibri ports are MLX/EXL3/GLQ-trellis/FP8, none servable here.
  - **The ranked shortlist it hands the queue, cheapest first:** the Ollama native decision replay
    (0.40.6 - owed a fourth day); the cold-vs-cold expert-profile pair; the expert cache as **policy ×
    capacity × seed** now that the policy moved, with the cache-engaged assertion still mandatory; the
    Colibri GGUF probe with the backend declared and verified; Kolibri Q3_K_M on a stock build ≥ b11719
    **reporting first-request TTFT before any warmup**; **`STRATA_ADAPT_OVERLAP` on a 0.1.44+ engine**
    (new, one download, the only item that tests whether our card wants the opposite of what the
    reporter needed); and the **#3059 Windows file-cache patch** (largest measured upside, still needs a
    build) with a new caveat that the vendor says the 5070 test PC's file set already fits the page
    cache. Also owed and not ranked: the eight Colibri arithmetic items at `--timeout 400` (~1 h).
  - **Checked and unchanged:** Strata **#2940**, **#2747** (2026-10-16T09:31Z), **#2856**/**#2897**
    state; llama.cpp **#29922** (still open after #30673 merged), **#30059**, **#30697** (second reporter,
    still Vulkan); Ollama 0.40.6 stable with 0.40.7-rc0 unchanged and 0.40.4 installed; Colibri v2.0.0;
    the four HF core packs; `exllamav2` v0.3.2, `koboldcpp` v1.123.1, Magnitude CLI 0.2.9, `ik_llama.cpp`
    unchanged. **`sglang` moved to v0.5.22** (2026-10-19T02:55Z, not us) and **`ahwurm/localharness` to
    v0.19.2** (2026-10-19T05:49Z, which now carries **Strata as a fifth runtime row** - our placement
    problem in someone else's tool, still a second harness against a frozen one).
    `linny006/agent-eval-harness` is **still bot noise** (every-15-minute `+0/-0` commits). No video was
    mined.
  - **No engine bump was made and none is scheduled.** Today's file replaces the 10-18 recommendation
    ("a 0.1.43-era engine with #3059") with a narrower one: **0.1.45.3 is not disqualified by decode
    rate** (that number moved under host pinning), it is disqualified by **two unfixed text-level
    defaults** (#2940, and #2856's prefill chunk that `--prefill 512` neutralises) **and by setup's
    changed thread count** - all three declarable. Everything else waits for the Colibri run to release
    the slot.

- October 18 (news scan): **`NEWS-2026-10-18.md` is written against `NEWS-2026-10-17.md`, and it corrects
  this scan's own habit rather than yesterday's claims.** Reading only - nothing downloaded, installed,
  built or run, no engine started, no inference, no benchmark, and nothing under `C:/Users/kevin/ai_bench`
  read or touched while the Colibri knowledge run owns the slot.
  - **llama.cpp's rolling builds are all `prerelease: true` by construction** - the twelve newest `bNNNNN`
    tags return it, including b11712, which yesterday's file quoted as "latest tag" without qualification.
    So the flag carries **no** stability information there, and no future scan should read it as if it
    did. The Ollama field does mean something (0.40.6 is `prerelease: false` and is `releases/latest`);
    the two projects use it differently. Newest builds **b11719/b11718/b11717/b11716** (2026-10-18
    11:11/04:42/02:50Z and 2026-10-17 21:11Z); versioned release still **v0.7.0** (2026-10-15).
  - **The Strata 0.1.45 regression is now measured, bisected and two-sided.** **#2936**: single RTX 3090,
    88 GB RAM, arena fully pinned, same Qwen3.8-Flash-Next family, same llama.cpp submodule and cmake pins
    for all four arms - **0.1.43 102.6/118.4 tok/s, 0.1.45 rebuilt to match A 79.4/86.3 (−23 %/−27 %)**,
    A vs A' within 1 %, and an added **0.1.44.1** arm at 96.99/109.25 (**−6 %/−8 %**) which puts the start
    of the regression at **0.1.44**, with 0.1.45 additive on top. Build pins and the CPU expert pool are
    ruled out with numbers (82-85 µs/expert on both), and the shape is *GPU waiting, not computing slower*:
    **182 → 166 W** while host CPU busy rises 50.2 → 56.9 %. Suspects are all decode-scheduling (0.1.44's
    "pipelined-decode and latency work", `STRATA_ROUTE_TAIL_SKIP`, the MTP router guard, `pcie_frac`).
    **#3056** is the counterweight: sm_75 with `STRATA_SM75_PERF=1`, bitwise verified, **prefill +46 %**
    0.1.43.1 → 0.1.45 - so 0.1.45 is not uniformly slower, the direction follows what a release optimised.
  - **A 0.1.45 sampling default changes answers at temperature 0.** **#2940**: non-thinking requests
    inherit the model card's **`presence_penalty: 1.5`**, including `temperature: 0` requests, for ~25 %
    of decode; **server-side, not engine-side** (`serve/server.py:4193` merge order, reproduced on Windows
    + RTX PRO 6000 Blackwell, sm_120), and any repetition penalty also **switches `--pipeline-windows` off**
    for that request with a message printed once per process. It entered in 0.1.45, and our Strata A/B
    ladder stops at 0.1.41, so **no recorded number is affected** - it bounds future bumps and it makes
    "declare the server's default sampling block" part of every experiment declaration.
  - **A published retraction worth more than the claim it withdrew.** In the same thread a reporter's
    "second server-side slowdown path" was retracted as a **measurement artifact**: the bench box ran the
    chat agent on the same model, so **each agent turn reloaded a second 44 GB engine into RAM mid-bench**
    and the watchdog missed it (a pid-namespace mismatch), after which every `serve/` commit between
    0.1.44.1 and 0.1.45 measured 42-52 tok/s, identical. That is this lab's one-workload rule violated by
    someone else, with a whole false regression as the price.
  - **The byte-identity claim now has a measured counterexample on a card it excludes.** **#2932**
    (gfx906, 2× Radeon Pro VII, IQ3_S native pack): each version reproduces itself arm-to-arm, and
    **12 of 12 greedy texts differ between 0.1.43.1 and 0.1.45**, characters 9-259; 32k decode 51.3 → 44.8
    (−13 %) with 229 vs 208 verify windows; and `STRATA_TOPK_OLD=1` gives a **third** set of texts although
    #1749's docs say the ids should match. The release's identity gates are sm_60/sm_86/gfx1201/A750/M4 -
    **sm_120 and gfx906 are both outside** them - so our determinism notes are bounded by evidence now,
    not only by #1928's mechanism.
  - **The Colibri "price our own GGUF" item was partly answered by someone else, and the answer is
    quantisation-specific.** **#2189** (Windows, `qwen4exp` GGUF, 1.5-1.9 tok/s): the maintainer reads the
    shards' tensor types and reports **IQ4_NL and Q6_K run through 16-row interleaved kernels at 80-87 GB/s**
    while **IQ2_S runs per-row at ~16 GB/s** (#2198 lifts IQ2_S 2.59 → 3.19 and IQ3_S 2.21 → 4.26 GB/s per
    core, bit-identical), and his own i5-13500 reference does **9.0-9.4 tok/s decode / ~28 prefill** on
    IQ2_S experts - so the report is "several times below" what the kernels explain and he says so.
    **Q4_K, our pack's type, is not named anywhere in that reply**, so whether our experts take the
    interleaved kernel is unverified and is now a question to ask before a probe. The two Windows import
    bugs (locale-encoded JSON writes, an absolute `gguf.json` path joined onto the model dir) are fixed in
    **#2197**. Ten `vk chain` PRs merged in a day, twelve more open, plus thirteen `fix:` PRs filed
    2026-10-17T19:52-53Z.
  - **The only measured gain in today's file at our exact class comes from an offered patch, not a
    release.** **#3059**: Windows 11, 64 GB RAM, 16 GB card, **60,047-token fresh prompt**, same binary,
    same day, one switch - keeping the initial unbuffered load and then reopening the shards with
    `FILE_FLAG_OVERLAPPED` only so later expert reads can be served by the Windows file cache - gives
    **decode 28.5 → 36.0 tok/s (+26.3 %)**, prompt +5.5 %, TTFT −5.4 %, **identical text pair by pair**,
    with physical reads falling 678.4 → 24.7 MiB/s during decode. It also gives a mechanism to our own
    2026-10-06 observation that a minimal-startup reboot "was absorbed by the engine's file cache". It is
    a patch in an issue with no release after 0.1.45, so testing it is a build decision.
  - **Two pack facts that change what is worth trying.** `bartowski/Kolibri-1-GGUF` appeared
    **2026-10-18T03:32Z** (87 files, apache-2.0): **Q3_K_M 37,620,641,664 B (35.04 GiB)** and Q4_K_M
    46.34 GiB, with `.layout.json`/`.tensor-types.txt` per quant - the first **standard-quantizer**
    Kolibri-1 file, against our Hob-forge Q3_K_M at 37,523,996,640 B, i.e. **96.6 MB (92.2 MiB) apart** for
    the same quant name. Its published tensor-type map is **502 lines = 50 layers × 10 tensors + 2
    embeddings, quantized tensors only (no norms, no biases)**, so it **cannot** confirm the three tensor
    names #30673 added - recorded so nobody spends a request re-reading it. And **gpt-oss-120b's block is
    now measured**: `SoAIHQ/gpt-oss-120b-VISION-GGUF` is **61.49 GiB** against 58.46 GiB usable, joining
    the two independent checks. `lte-ai/GLM-5.3-Flash-Strata-Q2Q3-Experts` grew **481.03 → 721.12 GiB**.
  - **Strata's Windows/WDDM hazard and its QA burst:** **#3036** - parked-conversation snapshot copies
    corrupt at 262144 on Windows/WDDM, producing all-logits NaN, one-file fix verified on an RX 9070 XT
    (we serve 65,536, so it is a hazard class, not our config). Twelve same-voice items filed
    2026-10-18T11:10-13:27Z, two of which matter to us: **#3043** `strata-gguf --check` returns **success
    for an invalid architecture and wrapped tensor bounds**, and **#3045** a `PleReader` init can wait
    forever. Also **#1670** closed 2026-10-13 (comments continued today): **layer-major prefill for
    streamed experts, 4-6× long prompts on a 6 GB card** (62-99 → 378-443 tok/s prompt, 223.7K tokens
    ~2,500 s → ~520 s, decode unchanged) - the closure's disposition is unstated in the tracker.
  - **Ollama 0.40.7-rc0 adds nothing for this box:** #19010 OpenAI-Responses effort fallback, #19064
    letting llama-server infer the draft speculative type, and #19072 **`mlx: add PPLX Decider v1.2`** -
    a Qwen3.5-backed decision scorer with System One prompt encoding that only runs on **MLX**, i.e. not
    here. **0.40.6 stays the pin** for the owed decision replay (installed build 0.40.4).
  - **Research: the arXiv index still reaches only 2026-10-15**, so nothing new to report; two 10-15
    papers yesterday's file did not read do bear on instruments, though. **2610.22244** (agent guards
    across five languages with tool calls, observations and labels byte-identical: placebo-adjusted flip
    rate +1.5 pp French → +4.4 pp Amharic among nine sub-13B guards; recall losses all below 10B, frontier
    guards ≤ ~1 pp) is a controlled demonstration of the perturb-one-field design our 18-window screen
    uses. **2610.22187** (rating-scale sensitivity: 2 formats × 4 ranges × 2 signs) is the confound we
    never controlled in the one failure we localised - lev under-predicting the top of a 5-point scale
    (2.54 against 3.61 mean target, 121 of 144 targets at level 4).
  - **The ranked shortlist it hands the queue, cheapest first:** the Ollama native decision replay
    (0.40.6 - owed a third day); the cold-vs-cold expert-profile pair; the `--moe-cache-mib` ladder
    **extended upward with an assertion that the cache actually engaged** (today's #30697 comments report
    loads that print no cache line, i.e. a silent control); the warm/calibrated expert-cache seed; **our
    own GGUF on Colibri - but ask the Q4_K kernel question first**, since the reported 5x is IQ2_S-specific;
    **Kolibri Q3_K_M on stock llama.cpp ≥ b11719**, testing our Hob-forge file before paying for
    bartowski's; and the **#3059 Windows file-cache patch**, ranked last only because it needs a build and
    carrying the largest measured upside here. Also owed and not ranked: the eight Colibri arithmetic
    items at `--timeout 400` (~1 h) to close the 88.4-89.1 % bracket.
  - **Checked and unchanged:** Strata **#2894** (Qwen3.6 on the Windows prebuilt), **#2856**, **#2897**,
    **#2747** (now a five-report-wide family), **#2733**, **#2742**, **#2719**; llama.cpp **#29922** is
    still open despite #30673 merging (bookkeeping, not a signal), **#30059** and **#30637** unchanged;
    Ollama stable 0.40.6; no Colibri release since v2.0.0; the four HF core packs by revision and size;
    `sglang` v0.5.21, `exllamav2` v0.3.2, `koboldcpp` v1.123.1, Magnitude CLI 0.2.9. **vLLM moved to
    v0.32.0** (2026-10-18T06:50Z) and does not apply (needs full GPU residency). **`ahwurm/localharness`
    moved v0.18.1 → v0.19.1** (2026-10-17T15:06Z) with launch pricing from the model's tensor table and
    one-sentence refusals - our placement problem in someone else's tool. **`linny006/agent-eval-harness`
    "moved today" is bot noise**: commits every 15 minutes, `+0 added, -0 removed`, 0 files. No video was
    mined (the corpus is covered in the 10-16 file).

- October 17 (news scan): **`NEWS-2026-10-17.md` is written against `NEWS-2026-10-16.md` and it
  corrects one line of yesterday's "nothing moved" list.** Reading only - nothing downloaded,
  installed, built or run, no engine started, no inference, no benchmark, and nothing under
  `C:/Users/kevin/ai_bench` read or touched while the Colibri knowledge run owns the slot.
  **Corrected the same day by Main, independently against the APIs:** section 4 called Ollama v0.40.6 a
  prerelease - it is not (`prerelease: false`, and it is `releases/latest`), so the latest stable is
  **0.40.6** and the shortlist's Ollama replay costs one upgrade from the installed **0.40.4** rather
  than a decision about a release candidate. Verified at the same time: llama.cpp **PR #30673**
  (Kolibri-1 upstream support) merged 2026-10-17T11:00:18Z, **#29181** (CUDA grouped-expert fusion)
  merged 11:55:34Z - yesterday's file listed it as still open - **#30697** (`--moe-cache-mib` crashes at
  load on Vulkan, RX 6900 XT) open, Strata **v0.1.45** published 06:53:17Z with **#2894** (Qwen3.6
  setup fails on Windows with the prebuilt) open, and the newest llama.cpp tags are **b11715/b11714**.
  The scan's own schedule held: the 07:30 task ran unattended and exited 0.
  - **Magnitude tried first, at Kevin's word, and it is real - but not on our workload**
    (`MAGNITUDE-2026-10-17.md`). Getting it to run cost four findings worth keeping: the CLI tarball fails
    a layout check (the executable must be `magnitude.exe` *inside* a directory named `resources`); on
    Windows `serve` additionally requires `native.guardParent(0)`, so only the installed `Magnitude CLI`
    launcher can start it; the supported path is the silent user-scope installer (`/S`, 23 s, no UAC); and
    **discovery rejects a synthetic HF-cache entry** - our Qwen3.6-35B-A3B Q4_K_M, hardlinked into a
    Hub-shaped layout, stayed invisible across two restarts, so our reference model cannot be served by
    this engine at all. Its own assessment offers **22 of 73** catalog models here, every one Gemma-4-12B
    class or smaller: nothing in the 35B-A3B class. Measured on the one model we share with its catalog
    (MiniCPM5-2B, same fixed prompt, one workload at a time): **Magnitude Q4 300.8 / 379.1 tok/s and Q8
    297.5 / 317.9, against llama.cpp b11461 Q8_0 163.4 / 172.3** - **~1.8x at equal quantisation**, so the
    vendor's claim survives and **my own recorded prediction (94-135, refuted above ~244) failed twice**.
    Separately, the engine's assessment tool **underestimates its own engine by ~3x** (81-110 predicted
    against 298-318 measured). What it does not show: anything about the 35B MoE case, which is unrunnable
    there and is exactly where this lab's bottleneck (expert streaming) lives. Next if it matters: their
    largest catalog entry (Gemma 4 12B) plus a `ledger` run, to see whether the speed costs answers.

  - **Three state changes, each with a decision attached.** (1) **llama.cpp merged Kolibri-1 upstream**
    - PR **#30673, merged 2026-10-17T11:00:18Z** (78B / 3.46B active, 50 layers, 384 routed experts +
      1 shared, the fork's own architecture). **Every Kolibri number this lab has recorded came from the
    community `hob-b11434` build**; that dependency now has an upstream replacement. Unverified and the
    whole question: whether our staged **Q3_K_M 37.5 GB** (Hob-forge layout) loads in the upstream
    loader - the PR adds three tensor names (`post_attn_norm`, `post_ffn_norm`,
    `moe.router.expert_bias`). The cheap test is a load, and it costs one engine download past b11712.
    (2) **Strata v0.1.45 shipped 2026-10-17T06:53:17Z** and had three regression reports within eight
    hours: **#2894** Qwen3.6-35B-A3B setup refuses the prebuilt 0.1.45 engine on Windows even though it
    advertises sm_120 (RTX 5070 Ti; workaround is `--build`), **#2856** a regression on 32 GB RAM + 6 GB
    VRAM, **#2897** an OOM after the update. So **the "reference model on the second engine" item is
    blocked on Windows prebuilt**, and 0.1.45 is not a bump for a measurement run. (3) **Ollama 0.40.6**
    carries `gguf: add the q2_0 tensor and file types` (#18967) and `win: prevent orphaned runners`
    (#18500) - the failure mode we cleaned by hand on 2026-10-09. *(It is a **stable** release, not a
    prerelease, and it is `releases/latest` - see the correction above; the installed build is 0.40.4.)*
  - **0.1.45 read against our own geometry, and it contains two traps.** `--parallel N` is *not* for
    us and the release prices it: on a card that cannot hold every expert the slots take VRAM from the
    expert cache - **a request alone runs 4-11% slower**, and 12 GB allows 4 slots at 8K but **none at
    32K**, so our one-agent 65,536 configuration stays at one. The bigger default prompt chunk (4096 /
    2048 / 1024, `--prefill 512` restores) **changes text on long prompts** (mean KL 0.004 against
    chunk 512) - an output change, so any chunk A/B must score answers, not strings. Worth keeping:
    a resident-RAM copy that keeps the lend region (**#1896: +7% decode, +2.5% prompt on a 3060**), and
    a do-not-combine that names our own arm - `STRATA_EXCHANGE_ROTATE=1` must not be used with the
    resident copy **under `--expert-cache 1500`** (our arm B), where the engine did not start on one
    3060. And the identity claim ("byte-identical on every GPU machine we tested") lists **sm_60 /
    sm_86 / HIP gfx1201 / A750 / M4 - not sm_120**, with **the RTX 5070 explicitly not run**.
  - **A Windows/NVIDIA regression that predates the release, and it bounds our own note.** **#2453**
    (open since 2026-10-14, 7 comments): RTX 5060 Ti 16 GB, Qwen3.8-Flash-Next IQ3_S, 64K, int8 KV -
    **v0.1.42 69.2 tok/s against v0.1.44.1 55-58.8, repeatable** (`expert cache 4269 slots, 8.14 GiB`,
    91.1% hit, KV streaming 99.93%). Our 2026-10-08 "the engine bump is speed-neutral" covered
    0.1.39 -> 0.1.41; the ladder has moved since, and on Windows the direction is down.
  - **Strata #1928 explains a boundary on our determinism claims, with line references.** Greedy output
    depends on wall-clock timing because `DraftPolicy::choose` picks the verify window from an **EMA of
    measured round times** (`src/spec/draft_policy.cpp:60-89`, suffix drafter on by default,
    `suffix_draft = 3`) and a CPU expert rounds differently for one token than for two or more
    (`src/kernels/cpu/native_expert.cpp:115-131`). So the 2026-10-11 "the decision endpoint is
    deterministic" and "three byte-identical probes" readings stand **as measured** and are now
    conditional: declare the drafter state in any A/B whose claim rests on "same flags, same answer".
  - **#2901 is the first external count of our own loop class:** `STRATA_LOOP_BREAK=1` (opt-in) exists
    because across **4.06M tokens of one user's opencode sessions** (Swift 1.5 IQ3_XXS, 12 GB laptop)
    **11% of sessions longer than 3K tokens had a hard loop and 5.7% of all tokens were repetition**,
    one regex task running a 29K-token loop. It changes generated text, so it cannot be on during a
    scored run. Also filed today: **#2902** (setup's SHA-256 check is wrong for large shards and
    deletes correct files) - read it before any `setup.py` on a multi-shard pack.
  - **Other llama.cpp merges worth the line:** **#29181 grouped-experts top-k fusion merged
    2026-10-17T11:55Z** (bailingmoe2 16B.A1B Q8_0 tg128 **359.26 -> 432.82 tok/s, 1.20x**) - which
    also corrects yesterday's list, where it sat as "open with no update since 2026-09-24" - and
    **#30517 CUDA MMVQ low-bit** (q2_K 1.13-1.26 on a 5090, q4_K/q8_0 as the unchanged control; not our
    Strata-native pack). New bug reports: **#30697 `--moe-cache-mib` crashes at load on Vulkan
    (Windows)** - the flag our ladder item rests on is nine days old and still failing on another
    backend - and **#30675 `llama-server` can hang for tens of seconds with keep-alive connections**.
  - **Colibri's GGUF door opened:** **#2130 merged 2026-10-16T23:10Z, "GGUF models read natively, CPU
    kernels interleaved by 16 rows"** - our own Q4_K_M Qwen3.6 weights can be served without a
    conversion, and 16-row interleaving is exactly the remedy discussion #27149 measured (111x page
    amplification, 36x after a contiguous re-layout). **#2131** landed a warm-start fix for #2109
    (prefill the expert RAM cache, our calibrated-hot-set idea, issue still open); **#2103** is a fix in
    progress for the #2096 silent KV_SHARE corruption; **#2132** reports an engine exiting with
    *"cache served expert X for requested expert Y"* - an expert cache that can serve the wrong expert
    is the hazard that makes a knowledge run quietly wrong. No release since v2.0.0.
  - **Research:** **2610.21500** (2026-10-15) measures a remote KV tier leaving median TTFT unchanged
    while raising 16k p99 TTFT **3.96 -> 17.3 s**, a remote hit costing **0.88 s against 0.31 s to
    recompute** - the measurement that should make us refuse Strata #2734's LMCache integration without
    a tail-latency gate, and a third instance of "a cache that helps the mean can hurt the tail".
    **2610.22016** (2026-10-15): a frozen reader reads only caches near its own, similarity does not
    predict usability, and the failure is not gradual. Two eval designs (Kolab 115+ h of professional
    sessions; FDE-Gym 95 delivery tasks scored by the customer's own metric) and DropKV (engine work).
  - **Packs:** the core set did not move (ISTA 2026-09-29 `ed59f920`, Coder-Uncen IQ1_M 2026-10-12
    `b1478129`, Myric Kolibri APEX 2026-10-09 `ed6030d7`, Qwen3.6 APEX-MTP-Strata 2026-10-09
    `30e1a1c8`). `Aleph-Alpha/Kolibri-1` itself moved **2026-10-16T10:14Z**, the day the llama.cpp PR
    was opened. Two new giants are out of reach: `DeepSeek-V4.1-Flash-GSQ-Uncensored` **164.89 GiB**,
    `GLM-5.3-Flash-Strata-Q2Q3-Experts` **447.99 GiB**. gpt-oss-120b stays blocked (no verified build
    under 59 GiB). New engine lead, unverified: `magnitudedev/magnitude` (Apache-2.0, 7,048 stars, CLI
    0.2.9 on 2026-10-15) claims 2x Ollama and targets Pi/OpenCode/Codex on Windows/NVIDIA.
  - **The ranked shortlist it hands the queue, cheapest first:** the Ollama native decision replay
    (0.40.4/0.40.5, not the `-rc0`); a **cold-vs-cold** expert-profile pair (q4's open half); the
    `--moe-cache-mib` ladder **extended upward** (4096 was best and still rising); the warm/calibrated
    expert-cache seed at fixed capacity (owed, and now with three sources behind it); Coder IQ1_M at
    n >= 3 against #2763's 12 GB line; **price our own GGUF on Colibri natively before any scoring**;
    and **Kolibri Q3_K_M on stock llama.cpp >= b11712** - the highest-value item, ranked last only
    because it costs a download. Also owed and not ranked: the eight Colibri arithmetic items at
    `--timeout 400` (~1 h), which narrows the published 88.4-89.1% bracket.
  - **No video was mined today**, deliberately - the four already covered are in the 10-16 file, and
    re-reading them is the re-coverage the standing rule forbids.

- October 16 (news scan, first of a daily series): **`NEWS-2026-10-16.md` is written against the
  `NEWS-2026-10-14.md` baseline, and its first finding corrects the note before it.** Reading only:
  nothing downloaded, installed, built or run, no engine started, no inference, no benchmark, and
  nothing read or touched under `C:/Users/kevin/ai_bench` while the Colibri run owns the slot.
  - **The standing rule, and the mechanism that carries it.** A news scan is **daily** from here on,
    written to `NEWS-YYYY-MM-DD.md` in this repo and **never over an earlier day's scan**. It is
    **reading-only** - no downloads, no installs, no builds, no engine, no inference, no benchmark,
    and **nothing under `C:/Users/kevin/ai_bench` at all while a measured run is in flight**. Its job
    is to **feed the queue, not to re-cover what yesterday already checked**: a release, a pack or a
    paper already covered earns a line only when its *state* changes (a release landed, a PR merged,
    a blocked item unblocked).
    - **Launcher:** `tools/daily-news-scan.cmd` - one `omp -p` run with `--cwd` this repo and
      `--max-time 60m`, logging to `%TEMP%\daily-news-scan.log`. Its prompt points at this AGENTS.md
      entry rather than carrying the procedure, so the procedure cannot drift from the notes. It
      works out of `%USERPROFILE%\.local\bin\omp.exe` and was verified non-interactive (exit 0).
    - **Trigger:** the Windows scheduled task **`omp daily lab news scan`**, daily at **07:30**,
      `StartWhenAvailable` (a scan missed because the box was off runs when it next wakes), with a
      90-minute execution limit. Verified 2026-10-16 with `schtasks /query /tn "omp daily lab news
      scan" /v /fo list`: `Status: Ready`, `Next Run Time: 10/17/2026 7:30:00 AM`, `Task To Run:
      C:\Users\kevin\local-llm-lab\tools\daily-news-scan.cmd`, `Stop Task If Runs X Hours and X Mins:
      01:30:00`.
    - **Test it without running a scan:** `daily-news-scan.cmd "Reply with exactly: SCAN-OK"`
      (verified 2026-10-16 - the log runs start, the reply, exit 0, repo untouched).
    - **Commit rule for a scan:** add only the three paths it owns - `NEWS-<date>.md`, `README.md`,
      `AGENTS.md` - and **never `git add -A`**, so a scan can never sweep someone else's uncommitted
      change into its commit.
  - **What the first entry found, because it changes a decision.** llama.cpp's MoE expert cache is
    **already upstream**: PR **#29887** merged **2026-10-07T18:07:46Z** adding **`--moe-cache-mib N`**
    - a GPU cache for the routed experts kept in host memory, which is exactly our `--cpu-moe` case -
    shipping from **b11480**, with PR #30112 extending it across GPUs on 2026-10-08. That is one day
    after our pinned `b11461` and one day before `STRATA-ALTERNATIVES-2026-10-11.md` concluded "we
    cannot get this by bumping our pinned build - there is no upstream flag to set". The correct
    statement is that **our build predates it**. Its own numbers: RTX 4090 25.0 -> 39.4-40.7 tok/s
    (72-77% hit), RTX 5090 30.8 -> 54.5-67.8 (up to 2.20x, 89%). The cache size is **non-monotonic**
    (community reports on 12 GB cards include 32 -> 12 tok/s at an 8 GB cache and 35 -> 45 at
    2.4 GB), so the test is a **ladder**, not one setting. Same note, same class of correction:
    **#27149 is a Discussion, not a PR** (`pulls/27149` and `issues/27149` both 404), and two of our
    notes call it an unmerged PR.
  - **The ranked shortlist it hands the queue, cheapest first:** the Strata KV-residency A/B at fixed
    capacity (no download); the llama.cpp `--moe-cache-mib` ladder; a per-workload noise floor for
    every tune - Profile Studio measured `setup.py --calibrate` making agent turns **5.2% slower, 6
    of 6, p = 0.031**, because it tunes on 128- and 512-token chats, and a 2026-10-15 video watched a
    203 tok/s agent-written benchmark fall to ~140 on re-test; a warm expert cache at fixed capacity
    (Colibri #2109 asks for the same thing); Ollama's new native decision-model path (0.40.4);
    the Coder IQ1_M pack at n >= 3 against a 12 GB community report; and the reference model on the
    second engine, gated on Strata #2747's Qwen3.6 OOM.
  - The task's first automatic run is tomorrow, 07:30.

- October 16 (morning): **the owed Colibri comparison is running, and it is a daytime run rather than a
  night one.** Kevin said "run it now, overnight" on 10-15 at ~15:15; the machine's clock only reached the
  launch at **08:02 on 10-16** (the gap is the session, not the lab), so the 15-hour item now occupies today
  and should finish ~22:00. Gates at launch: free physical **31.38 GiB**, commit headroom **30.37 GiB** -
  both far above the 9/8 GiB floors - and nothing else loads a model meanwhile. It is the only inference
  workload on the box; if the machine is needed for product work today it should be stopped and restarted
  tonight, because an abort costs at most the items since the last checkpoint.
  - **Two declared changes made before it started, both declared in the queue rather than improvised.**
    (1) `i3-colibri-qwen36`'s timeout is **57,600 s (16 h)**, raised from 7200 with a `timeout_note` in
    `queue.json` recording why (measured 45.1 s/item at `--cap 32`; the correctness run answered 86 items in
    7,200 s before the old timeout killed it), and the item's own instrument wall is 15 h so the two cannot
    race. (2) The knowledge instrument now **checkpoints**: `score()` takes the result path and rewrites it
    with `partial: true`, `scored_items` and `declared_items` every 25 items, so a wall-clock kill leaves the
    finished items instead of nothing - the failure that cost 7,200 s of work on 10-15. Verified offline
    before the run (a 60-item gold-responder pass wrote at items 25 and 50, and `--check` still reports gold
    perfect and random at chance, 0.253) and **live at item 25** on 10-16: the file landed with
    `partial: true`, `scored_items: 25`, `declared_items: 1100`, **23/25 passed at 45.8 s/item** and no
    transport failures, which projects the full run at 50,380 s = **14.0 h**, i.e. finishing ~22:02.
  - The item runs with `--cap 32` (45.1 s/item vs 65.7 at the engine default), reads the model id from
    `/v1/models` (`qwen3.6-colibri`), and writes `knowledge-result-colibri-qwen36-ctx8192-cap32.json` - the
    label names the context the engine actually serves (8192), not the 131,072 the old label claimed.
  - **Found while sweeping up: the driver's timeout does not stop the instrument.** The 12:55 attempt ran
    **10,137 s (2.82 h)** - the driver killed the wrapper and cleared port 8000 at 14:55:23, and the
    instrument kept posting to a dead port until 15:44:22. Its file claims **102/1100 = 9.3 %**, with 989
    connection errors (`10054`/`10061`): the 111 items that answered are the ones that ran before the port
    was cleared, so they are positional, not a sample. Preserved as
    `overnight-20261011/contaminated-i3-orphan-20261015.json` and moved out of the instrument's directory.
    This is the second instance - `supervise.py`'s docstring records the 2026-10-12 orphan - so the item now
    sets its own 15 h wall against the driver's 16 h, and the instrument marks any run with a transport gap
    `scored: false` and exits 2 rather than publishing a 9.3 % that reads like a weak model. The three
    `knowledge-result-colibri-smoke-*.json` files are 4-item smoke samples used to price the run.
  - **The scan's shortlist is declared as a queue**, on Kevin's instruction ("proceed with that plan now all
    in order"): `ai_bench/queue-20261016-shortlist/` (README + queue.json + status.json), seven items in the
    scan's order, each with its question, **prediction recorded before the run**, instrument, cost and
    readiness. The serial rule, the gates and the STOP file carry over unchanged, and nothing in it starts an
    engine while the Colibri item holds the one inference slot (~21:45).
  - **Two items were prepared read-only and are ready to run.** Item 2's build is staged at
    `ai_bench/staged-llamacpp-b11480` from the win-cuda-13.4 release archives (sha256 recorded):
    `--version` reports **build 11480, commit `d6cf9acb2`** - PR #29887's own merge commit - and `--help`
    lists **`--moe-cache-mib N`**, while the pinned b11461 lists no such flag. b11480 is the *first* build
    carrying it, so the A/B drifts by one build rather than by two days of unrelated commits. Item 1's arms
    are pinned too: `--kv-resident` versus `--kv-streaming` with `--kv int8 --max-context 65536
    --resident-budget-gib 2` fixed, so capacity is not the variable. Item 5 needs no download at all - the
    installed Ollama is already **0.40.4** - item 6's pack measures **54.40 GiB** (fits D:'s 252.8 GiB, leaves
    ~4 GiB of 58.46 GiB usable RAM, so it is parked rather than started), and item 7 stays gated on the OOM
    issue **#2747**, re-checked open at 09:31:46Z today.
  - **The queue is executable and is waiting for the slot on its own.** `runner.py` mirrors the 10-11 driver
    (STOP file, `status.json`, `REPORT.md`, gates between items, engine ports cleared, no blind retries) and
    adds a **slot check**: while anything listens on the lab's Colibri port it refuses to start an engine, so
    the one-workload rule is enforced rather than remembered. `wait_for_slot.py` waited on that port and was
    launched at 09:36 to run the queue the moment the Colibri item stops. Verified without engines: dry run
    (gates 28.75 GiB free / 19.18 GiB headroom, plan in order, q6/q7 skipped with reasons), the refusal path
    against the live run, both supervisor branches, and q1's arm construction (identical except the
    `--kv-resident` flag). Item 4 also got sharper while implementing: the engine *does* have
    `--expert-profile-save` / `--expert-profile-save-every`, and the server says the next start begins from a
    saved profile - which our 10-11 warm test never asked for, so its "nothing persisted" reading was a
    missing flag, not a missing mechanism.
  - **An incident worth more than the code it cost: I ran the wrong `supervise.py`.** Testing the new
    queue's supervisor, a snippet put two sibling roots on `sys.path` and then said `import supervise`, which
    bound the *overnight* root's historical `supervise.py`. Its job is to wait for an orphan and then drive
    i4/i6, so it cleared the engine ports and logged a start of `[i4-reason-repeat, i6-gliner-replay]` at
    09:30:48 - **no item ever ran** (it was killed within minutes), and the only casualties are bookkeeping:
    a duplicate i4 block in that root's `REPORT.md` (annotated) and a `status.json` that briefly claimed a
    run that never happened (rewritten with the note). The engine in flight was unharmed - port 8000 is the
    same process from 08:02:57 and the item kept checkpointing through the incident. The new module is now
    `wait_for_slot.py` so no two sibling roots share a module name, and the rule this lab already applies to
    shells now applies to imports: name the module you mean, do not let `sys.path` order pick it for you.
  - **The public README is restructured and then reader-tested** (Kevin: "how best to present our work ...
    recommendations and conclusions first followed by supporting logic and then finally the nitty gritty
    details? visuals?"). It is now six numbered sections - what we would run, how to read any number here
    (with the measurement loop **diagrammed** in mermaid, because the branches are the point: a gate trip
    stops the queue, an artifact equal to the starter is unscored, any transport gap is unscored), the
    numbers with two SVG figures (knowledge with its standard-error whiskers; placement moving 65/93
    justifications and 0/93 letters), what we got wrong, where the numbers come from, the mechanics - with
    every earlier section preserved verbatim behind that spine. Then the step that mattered: a fresh reader
    with no context read the file and came back with **ten line-referenced defects**, all now fixed, which
    is the strongest argument yet for treating a README as something to test rather than to admire. The
    ones worth remembering: the document was two documents stapled together (a September block with no
    declared edge); the ranked table separated rows by 1-3 checks while the lab's own noise rule says
    sub-19-check differences are noise, so the rule is now applied *to the table*; the fast-models bullet
    mixed two different runs of gpt-oss (0/78 on its first sweep, 377 on a later one) in one sentence; the
    reproduce section told the reader to pull a model that appears in no ranked number; nine battery names
    and a page of jargon were undefined (there is now a battery table and a glossary); and `status: lead`
    was promised as a convention while appearing nowhere in the file.
  - **The shortlist queue ran, and two of its five predictions were wrong in instructive ways**
    (`ai_bench/queue-20261016-shortlist/REPORT.md` has the table per item). q1: `--kv-resident 32768` at a
    fixed 2 GiB budget leaves the letters **identical (92/93 both arms)** and moves decode 7.3 -> 8.4 tok/s,
    prefill 18.9 -> 22.1 and the expert-cache hit 46.8 -> 56.5 % - the hit-rate line is the mechanism, since
    the flag itself is not echoed. q2: the `--moe-cache-mib` ladder is **non-monotonic as predicted**
    (256/512 MiB sit *below* the control) but the best rung was the **largest tested**, 4096 MiB at
    73.6 tok/s, +56 % over the control and still rising - so the prediction's direction survived and its
    shape did not, and the ladder wants extending toward the 2 GiB VRAM reserve before anyone quotes "the"
    cache setting. q3: the noise floor is **sub-1 %** on a 160-token probe (47.80 vs 47.53 tok/s, 3.73 s
    both), i.e. a 5 % rate claim is ~9x the floor - which refutes the prediction that wall-time noise would
    swallow a 5 % claim, for this probe at least. Letters were identical at every rung of q2 and both arms
    of q1, which is the result that matters for scoring: neither knob changes the answers.
  - **q4 was a false success of mine, and it is the exact defect this lab hunts in other people's work.**
    It exited 0 in 62 s having tested nothing: `profile_saved: false`, so the from-profile half never ran.
    Two causes, both mine: the engine learns a profile through the *config keys*
    `expert_profile_save` / `expert_profile_save_every` (default **ten minutes**, or QUIT only), and
    `Engine.__exit__` stops engines with `taskkill /F` - so a profile saved at QUIT can never appear. The
    item now uses the config keys, sets the interval to a minute, keeps the warm phase long enough to cross
    it, and **fails** when the profile is absent. Re-running it was the first thing done with the slot free.
    The general rule this restates: an item must verify that the experiment it claims to have run actually
    ran, and exit non-zero when it did not. **The fixed re-run then produced a real answer and an explicit
    non-answer.** Real: the engine *does* learn and persist a profile - 40 warm-ups over 106 s wrote a
    196,632-byte `STRP` file (48 layers x 512 experts) at the one-minute interval, and it differs from the
    shipped profile (sha256 `3acf05d1...` vs `8f59b4aa...`), so the 2026-10-11 "nothing persisted" reading is
    settled as a missing configuration key, not a missing mechanism. Not answered: whether the learned
    profile *helps*, because the from-profile start ran cold (53.3 tok/s, 50.6 % hit) against a warm engine
    (64.3 tok/s, 56.1 %) - two conditions, no comparison. That needs a cold-vs-cold pair, and it is one item
    with a working mechanism behind it now. Note for scale: this engine's adaptive tier already sits at
    ~50-56 %, far above the 6 % random / 42 % calibrated figures from the llama.cpp discussion, so the open
    question here is narrower - learned against shipped.
  - **The Colibri comparison landed: the same knowledge, ~13x the wall.** The resumed run finished all 1,100
    items in 28,383 s (on top of the 12,616 s the first segment had already spent) and returned
    **967/1,100 = 87.9 %** with 17 requests lost to `ConnectionResetError`, i.e. my strict rule marked it
    unscored and the honest statement was a bracket. A declared repair item (`i3b-colibri-fill`) then split
    those 17 by cause: the **9 virology** items were transient (all answered on re-ask, 5 correct) while the
    **8 grade-school-math** items are *not* transport at all - they exceed the instrument's 200 s
    per-request budget (a 1024-token answer at ~4 tok/s needs ~256 s) and, because the server is single-slot,
    each retry queued behind the abandoned request, so four attempts compounded instead of recovering
    (6,678 s for 17 items, 835 s per GSM8K item). **Combined: 972/1,100 = 88.4 %**, with 8 items (0.73 %)
    unmeasured, so the bracket is 88.4-89.1 % - against llama.cpp's 974/1,100 = 88.5 % on the same items and
    the same model family, i.e. 0.14 points apart and far inside the 1.33-point paired standard error. **The
    i3 prediction is confirmed either way, and its second clause is confirmed emphatically: the interesting
    number was the wall time, and it is 11.4 h against 51 min - about 13x.** Three engines on one instrument
    now agree on knowledge (87.9 %, 88.5 %, 89.7 %) and differ by 19x in cost, which is the lab's "run a
    knowledge benchmark before claiming a model is smarter" plus its second half: serve it on the cheapest
    engine that can hold it. Closing the last 0.73 % needs `--timeout 400` on the eight arithmetic items
    (~an hour of Colibri), a declared follow-up rather than a third pass tonight.
- October 15: **the paused queue's remainder ran, and both repeats came back exactly as predicted.** The
  STOP file was deleted on Kevin's go-ahead ("after the fleet's builds stop") and the owed items ran serially
  through the driver's own gates (free physical 33.5-42.9 GiB, commit headroom 40.0-45.2 GiB); no gate was
  lowered, nothing was deleted, nothing was rebooted, no frozen artifact was edited.
  - **i4-reason-repeat: both predictions hit to the check.** Qwen3.6 + provisioning **90/93** and Strata
    **92/93** - the same counts night 1 recorded - with the letters reproducing across runs and only the
    free-form prose moving (mean distractors addressed 1.90 -> 1.89 on Strata, 2.08 on Qwen3.6). This is the
    first *repeat* of this instrument across runs, and it says the letter is stable where the prose is not.
    The first attempt ran only the Qwen arm: the console's nginx-mirror proxy held port **8080**, which is the
    lab's own `STRATA_PORT` (`shared.py:29`), and the driver clears its engine ports *between* items rather
    than before the first - so the Strata arm refused to start (`arm_exit_codes {qwen36: 0, strata: 2}`) and
    the arm under test was exactly what the conflict cost. Re-run after the port was clear: 647 s,
    `{qwen36: 0, strata: 0}`.
  - **i6-gliner-replay: the detection prediction held, the latency prediction was refuted by ~10x.** 0/4
    stalls caught, 14/18 correct at the frozen 0.85 threshold with **zero** flags either way - the same shape
    Laya gives, so this instrument still carries no stall signal from either decision model. Warm p95 was
    **2 937 ms**, then **3 703 ms** on the repeat, against a predicted 20-35 s, and the `gate_3s_passed`
    verdict *flips* between those two samples: the model sits at the gate, not inside it. That kills the
    2026-10-11 reading that the 27.56 s p95 was sequence-length cost and "no engine will fix it" - the same
    class of model on Colibri answers in ~1.7-2.1 s median. The engine log settles what was served:
    `[gliner_decide] microsoft/deberta-v3-large: DeBERTa-v2 24 layers x 1024 ... loaded in 1.7 s`, 36 x
    `POST /v1/systemone 200`.
  - **i3-colibri-qwen36: not run to completion, and it cannot be at the item's declared 7200 s.** Three
    defects were fixed first, all three of the kind that make a result lie. (a) Colibri advertises the model
    as **`qwen3.6-colibri`** and answers any other name with `404 model_not_found`, so the item's
    `qwen36-35b` failed all **1,100** requests in 12.9 s while `knowledge_run.py` exited **0** with a
    `0/1100` that read like a model verdict; the dead run is preserved as
    `dead-i3-model-not-found-20261015.json`, the item now reads the id from `/v1/models`, and the instrument
    records `transport_failures` + `scored: false` and exits **2** when every reply is a transport error
    (the "unscored, not failed" rule the new-task driver already had). (b) The item would have called
    `coli setup` three times at a 5400 s timeout each **against a complete directory** - the documented trap
    that downloads and then serves in the foreground, which deadlocked eight hours on 2026-10-12; it now
    detects the staged 21.44 GiB model and skips setup. (c) `laya_replay.py` hardcoded `engine` and
    `checkpoint`, so the GLiNER replay wrote `colibri v2.0.0 laya.exe` and the Laya checkpoint into its own
    result file while the engine log said `gliner_decide`; both are now `--engine`/`--checkpoint` arguments
    with the Laya values as defaults, and both frozen Laya results still reproduce those fields byte-for-byte.
  - **What that comparison actually costs, four-item samples of this same instrument:** engine default
    (cache 8/layer) **65.7 s/item** (~20 h for 1,100 items), `--no-think --effort minimal` 66.2 s/item (no
    effect - the cost is per-token, not output length), **`--cap 32` 45.1 s/item (~13.8 h)** with `T(1)` down
    from ~240 ms to 175-200 ms per token. The corrected run answered **86 items in 7 200 s** before the
    driver's timeout killed it (exit -9). The comparison is sound - the model answers in the instrument's own
    format, 4/4 on both samples - but it is a ~14-hour run, so it **waits on Kevin's call** rather than
    retrying; the item now declares `--cap 32` and the honest label `colibri-qwen36-ctx8192-cap32`, because
    the served context is the engine's default **8192**, not the 131,072 the old label claimed (no knowledge
    prompt is anywhere near 8k).
  - **Carried forward:** the knowledge instrument writes its result only at the end, so a timeout loses the
    whole run - 7 200 s produced no artifact. Smoke with `OVERNIGHT_LIMIT` first, and give it a
    checkpointing result file before it runs again (done the next morning, see the October 16 entry). One
    stale process was killed on Kevin's word: a second `fifteenball-server.exe` on 8199 (a private-copy DB)
    that the score work reported as stopped. The demo stack on 8093/8094/8123 is the one that matters, and
    the 8080 nginx mirror was restarted once the queue had released the port.
- October 12 (paused): **testing is paused until tonight, at Kevin's request.** The overnight queue's second
  pass is stopped, not abandoned: `ai_bench/overnight-20261011/OVERNIGHT-STOP` is in place so the driver
  starts nothing, the supervisor and its runner/item were killed by hand, and the engine ports were cleared.
  Night-1 results are intact in `status-night1.json`, `REPORT-night1.md` and `REPORT-SUMMARY.md`.
  **Three things are owed, in this order:** `i4-reason-repeat` and `i6-gliner-replay` (via
  `python runner.py --only i4-reason-repeat,i6-gliner-replay` after deleting the STOP file), then the
  **Colibri Qwen3.6-35B-A3B knowledge comparison** - its ~23 GB model is already complete on
  `D:\ai_bench-staged\colibri-models` (21.45 GiB, 50 files, which is the "23 GB" in the docs after the
  decimal/binary difference), so serve that directory and point the knowledge instrument at port 8000.
  **Do not use `coli setup` for it:** that command downloads and then runs the server in the foreground, so it
  never returns - which is what deadlocked the first attempt for eight hours.
  Confirmed while stopping: with the Colibri server resident, commit headroom sat at **7.5 GiB against the
  8 GiB gate**; once its port was cleared the same check read **35.76 GiB free / 20.94 GiB headroom**, so the
  guard was measuring a real resident model rather than drift. Also still true from this morning: free space
  on `C:` is partly pagefile allocation, and the lab's instruments plus their frozen inputs are now
  snapshotted into the repo under `instruments/` with a sha256 manifest.

- October 12 (morning): **the overnight queue's first pass is done and its results are in** - read
  `ai_bench/overnight-20261011/REPORT-SUMMARY.md`, `REPORT-night1.md` and `status-night1.json`; queue 2 is
  running as a harness job for the three items that needed a fix. Four of six items produced results, the
  resource gates held throughout (free physical 39.9-43.4 GiB, commit headroom dipping to 26.7 and
  recovering), and no frozen artifact was touched.
  - **Placement changes the prose, not the answers.** Strata at `--resident-budget-gib` 2 vs 8 on the same 93
    shared-correct items: **65 of 93 justifications differ** (my recorded prediction was 20-60%, so wider than
    expected), **the chosen letter differs on 0 of 93**, correctness 92 vs 92. This localises what the lab had
    only as "temperature 0 is not seed-stable on that engine": free-form text moves with placement, the scored
    answer does not. Our suite scores are placement-robust; text-based instruments (papers, fact lists) are
    not, which is exactly where that earlier variance appeared.
  - **Kolibri-1 78B leads on coding and trails on knowledge: 901/1100 = 81.9%**, against Qwen3.6-35B-A3B
    88.5% and Strata Q2_0 89.7% - a 6.6-point gap, and **wrong against my recorded prediction of 85-92%**.
    It is also the fastest at 1.46 s/item (Qwen3.6 2.80, Strata 1.93). Per subject: grade-school math 285/300
    (95%), world history 86, international law 84, astronomy 82, geography 81, religions 81, philosophy 80,
    prehistory 71, **virology 51** - the same virology floor the other two hit, so that is the item set, not
    the model. Model ranking here is task-dependent, measured.
  - **The paper form's topic variability is not stable**: re-run, Qwen3.6 produced 1 distinct topic again
    (2/2 runs deterministic) while **Strata produced 1, not the 2 of the first run** - so "Strata picks
    different topics" is a sometimes-property, not a fixed one.
  - **Two failures, both mine, both fixed.** Items 4 and 5 shared the suffix `-rep1`, so the paper run
    **overwrote the reasoning repeat's artifact** - re-running with distinct labels. And queue 2 was launched
    with a bare shell `&`: **the driver was reaped when the tool call returned** (the first item survived as an
    orphan), which is precisely the trap this lab's notes record under "never launch a batch with a bare
    shell `&`". Fix: `supervise.py`, launched through the harness, waits for the orphan, clears the ports and
    drives the rest.
  - **Two environment findings worth keeping.** Colibri's Qwen3.6-35B-A3B download reached 21.45 GiB of ~23 GB
    in two hours (~3 MB/s, the slowest source this lab has used; the Laya checkpoint did 0.84 GiB in 15 s) and
    resumes. And GLiNER2.5-Decide has a **version skew**: upstream renamed the architecture, so from revision
    `2125c8ac` the root `config.json` is `model_type: gliner2` / `[Gliner2ForSchemaExtraction]` and the pinned
    Colibri v2.0.0 refuses it ("unsupported model_type: gliner2"); revisions up to `a6ef71ce` carry
    `model_type: extractor` / `[SpanExtractor]`, which is what its doc describes. Pinned there.

- October 11 (evening): **an overnight queue is running** - read `ai_bench/overnight-20261011/README.md`
  before anything else; `status.json` and `REPORT.md` in that root say where it is, and a file named
  `OVERNIGHT-STOP` there cancels it before the next item. Six serial items, one inference workload at a
  time, gates re-checked before each item (a trip **stops** the queue, never lowers it), no frozen artifact
  edited, nothing deleted or rebooted. Predictions for every item were written down *before* its run.
  Items: Strata at `--resident-budget-gib` 2 vs 8 over the same 93 items (the placement/output instrument);
  **Kolibri-1** on the 1,100-item knowledge set; **Colibri's** own Qwen3.6-35B-A3B over the same items (same
  model, second engine); the repeat of our 93-item reasoning run; the paper form repeated; GLiNER2.5-Decide
  on Colibri over the frozen decision windows. Both smoke tests passed before the night started - the
  placement item end to end, Kolibri after fixing its launch.
  **Two launch facts worth keeping, both probed rather than guessed:** the community `hob-b11434` runtime
  (the only build that loads kolibri1) dies at load with `CUDA error: shared object initialization failed`
  in `launch_fattn` unless `-b 512 -ub 512` are set explicitly - with a 128k context the default micro-batch
  asks the flash-attention kernel for more shared memory than the card allows; and `-ctk/-ctv q8_0`
  *requires* `-fa on` (with `-fa off` the context fails to build, the opposite pairing to what the error
  suggests). Kolibri then loads in 26 s, matching the frozen note's 27.7 s, and answers at ~22 tok/s on a
  cold burst. Same day's disk work: the `D:` second NVMe (331.6 GiB free, throughput parity with `C:`) and
  the archived `staged-strata-20260930` are recorded in the research note.

- October 11: **Strata-alternative research** (no inference, no install, no gate touched, nothing
  deleted). Read `local-llm-lab/STRATA-ALTERNATIVES-2026-10-11.md`. The mechanism that makes an engine
  "like Strata" is streaming routed experts from disk inside a bounded memory budget, so a GPU becomes an
  optional tier rather than a requirement. **Colibrì** (`JustVugg/colibri`, tag v2.0.0 published
  2026-10-06T20:24:40Z, Apache-2.0, pure C, Windows, GPU optional, asset sha256s published) is the one real
  alternative: it has an engine for the Qwen3.8-Flash-Next we serve, and a **Jev-compatible
  `/v1/systemone`** with three native decision models on the CPU (Laya 0.85 GB, GLiNER2.5-Decide 1.95 GB,
  Clef 55 GB) - the cheapest test of a Strata alternative we have, and it needs no GPU. On Windows its CUDA
  DLL covers only `colibri`, `qwen36` and `kimi_k3`, so Qwen3.8 there is Vulkan/CPU, and its 186 GB download
  does not fit our free space (81 GiB, see the disk note below). **Name collision: Kolibri-1 78B is a model we measure; Colibrì is an
  unrelated engine.** StrataFlow (Coaade, 2026-10-05) is the same thesis - `.strata` format built from GGUF -
  but source-available (not OSI), CPU-only, no HTTP server, no release: watch only, plus an open lineage
  question about whether our MIT Strata shares its code. The unmerged llama.cpp proposal #27149 is still
  worth reading for its measurements [corrected 2026-10-16: it is **Discussion** #27149, not a PR -
  `pulls/27149` 404s - so "proposal" is the right word and "PR" was not; the interleaving findings stand]:
  GGUF expert interleaving costs **111x page amplification** (36x after
  a contiguous re-layout), and calibrating the hot set from real text lifts the hit rate from **6 % to 42 %**
  (56 % with LRU) - the next lever for our own expert cache. **Disk note, resolved the same day: free space
  fell 103 -> 81 -> 61 GiB across three measurements, and the cause is the pagefile.** `pagefile.sys` read
  32.57 GiB early and 50.79 GiB two hours later (written 2026-10-11 10:11, only 3.54 GiB in use) - an ~18 GiB
  allocation against a 20 GiB drop, with nothing in the lab's roots growing (the only new file over 300 MB is
  the 0.78 GiB Laya checkpoint), Windows Update at 0.03 GiB and no shadow copies. So engine loads raise commit
  charge, Windows grows the pagefile, and the space stays allocated until a reboot. **Free disk on this box is
  not a static resource, and a guard watching disk during an engine run is partly watching the pagefile.** At
  61 GiB no large Colibrì pack fits without deleting something; the decision models (0.85-1.95 GB, Laya staged
  already), OLMoE (14 GB), Qwen3-Coder-30B (19 GB) and Qwen3.6-35B-A3B (23 GB) do. **Then the same day found
  a second identical NVMe: `D:` (disk 0, same `NVMe P0527 Phison 1024GB` as `C:` on disk 1), 953.7 GiB with
  331.6 GiB free, already holding a 622 GiB models store (Kimi-K2.7-Code 554.3 GiB; Qwen3.8-Flash-Next as
  Ollama `UD-IQ1_S` 72.5 GiB - a different quantisation, checked and *not* a duplicate of our GSQ-RCO Q2_0,
  so nothing was deleted). Measured 1 GB sequential: `C:` 1187 write / 3212 read MB/s, `D:` 1261 / 3123 -
  parity, and enough read for expert streaming. So large routes do fit, on `D:`; frozen roots keep their
  absolute `C:` paths, so staging stays put and new downloads go to `D:`. Same note, addendum: a
  captions-less video (AgenticEngineering,
  2026-10-08, `egYyctiT2Kk`) named two engines the first search missed because they use different words for
  the same idea - **ds4/DwarfStar 4** (`antirez/ds4`, MIT, Metal/CUDA/ROCm, `--ssd-streaming`, own GGUFs,
  60-197 GiB models, persistent SHA1-keyed disk KV cache) and **FreeToken** (arXiv 2608.16157v1,
  bandwidth-adaptive, `ft bench bw` measures CPU-vs-PCIe bandwidth before scheduling). Both are
  hardware-blocked on this box; ds4's cache rule ("more cache helps only while the rest of the working set
  still fits") and its identical-logits result are the takeaways. Searching one phrasing of an idea is how
  you miss its implementations. **Ran the first recommended experiment** (`ai_bench/colibri-laya-20261011/`):
  Colibrì v2.0.0 (tag-pinned, zip sha256 verified) serving Laya (checkpoint pinned `7b928d82`), over the 18
  frozen windows with the verbatim `stuck` question from `decisions-20261005-v3/worker.py`, frozen inputs
  verified against `protocol.json`. Result: **14/18, 0/4 stalls caught, 0/14 false alarms at 0.85 - identical
  to our own Laya run**, so that failure is the model, not our serving path. New mechanism: at the
  checkpoint's default `max_len` 512 the head returned a near-constant **0.7179** for unrelated windows
  (truncation, not blindness); at 4096 its values are state-dependent but carry **no** stall signal (mean
  stall 0.5868 vs non-stall 0.5768; no threshold in 0.40-0.90 catches a stall) and the doc's two-option
  `choice` workaround points the wrong way (-0.021). Latency is the second finding: warm p95 **2765 ms** at
  4096, about 15x our Laya's 183 ms and close to our own 3 s gate. The sweep is label-tuned and is not
  validation. Server stopped, no gate touched. **The stall signal is in the transcript and a rule reads it**
  (`ai_bench/decision-signal-20261011/`, frozen features only, no inference): the discriminator is not the
  error flag but whether a repeated action produced a **byte-identical outcome** - three of the four labelled
  stalls repeat a *successful* action with the same output hash, which is why the 2026-09-25 rule (identical
  **error** repeat) caught only **1/4**. Error-agnostic identical-outcome catches **4/4 at 2/14 false
  alarms**; adding "no DISTINCT successful outcome" gives **4/4 at 1/14**; the variant that also demands no
  successful mutation gives 3/4 at 0/14. Against that, every neural decision model we have screened catches
  **0/4** (Laya on two engines, kev4, kev0, julia), Laya adds **zero** catches on top of the rule at every
  threshold down to 0.60, and the rule costs microseconds against Laya's 1562 ms. Descriptive, fitted on
  these 18 labels - a real detector needs a fresh labelled set. **Colibrì's GLiNER2.5-Decide run was skipped
  as redundant**: its own speed table predicts 25.7 s at 1923 tokens and our GLiNER verdict was p95 27.56 s,
  so that latency is sequence length (quadratic attention on a DeBERTa-large), not a serving path - no engine
  will fix it, only shorter states or a rule. Its checkpoint needs a root `config.json` (the opposite of
  Laya's gotcha) and ships **no calibration**, so its probabilities are raw softmax.
  **Calibrated-hot-set test on our own Strata: negative** (`ai_bench/strata-warmcache-20261011/`). One engine
  process, declaration unchanged (`--resident-budget-gib 2`), three cold probes, four to eight same-domain
  warm-ups, three warm probes: cold steady 22.4-26.4 s against warm 22.5-28.3 s, with the within-phase spread
  (4.65-7.14 tok/s) larger than any between-phase difference. `expert-profile.bin` is byte-identical after
  both runs (the pack's own file, dated 2026-10-07), so the engine persists no learned profile and a warm-up
  has nothing to carry over. Two by-products worth keeping: this engine **is** deterministic for this prompt
  and length (three byte-identical probes, 657-703 chars), so the earlier output variance belongs to long
  free-form generations rather than to the engine as such; and a trap - the endpoint returns its tokens in
  `reasoning_content`, so a collector reading only `content` silently measures 0 chars and "identical" empty
  outputs, which my first run did.
  Pending Kevin: whether to spend the ~2 GB on the GLiNER replication anyway.

- October 9 (small hours): the new-task suite ran live end to end - read
  `ai_bench/new-items-20261007/RESUME.md` and its REPORT.md section "The chain's last runs". The
  frozen three tasks (events 76, ledger 70, paths 75) now sit beside three new batteries: **ledger2**
  (226 checks, the fine-grained version of ledger), **repo** (78, a multi-file task) and **longctx**
  (40, a 222 KB / ~65k-token corpus that the models read in slices, not whole). Six-task total 565.
  - Declared provisioning, verified from the run (`provision.py` / `provision-20261008-v1`): served
    context 32,768 -> **131,072**, the host's contextWindow/maxTokens -> 131,072/32,768, and
    llama.cpp's thinking budget 6144 with a wrap-up message. The relay's Budget also demotes
    `quota_unknown` to a counted usage gap, and the reply cap goes 12,288 -> 32,768 (MiniCPM's `repo`
    had died on `length` at exactly 48,000 tokens).
  - Scores (565 checks, one run each): Qwen3.6 `ctx-v8` **562/565 in 1,330 s** - best and fastest full
    sweep - then Kolibri `ctx-v4` and its repeat `ctx-v9`, both **551/565, identical per task**
    (2,971 / 2,877 s), Nemotron `ctx-v7` 544, **Swift `ctx-v11` 530** (exempt, 32,768), MiniCPM
    `ctx-v5` 456, gpt-oss `ctx-v2` 432.
  - **The n=3 repeats then moved the two weakest a long way in both directions** (one workload at a
    time, serial): gpt-oss **432 -> 528/565** in 931 s with `repo` **0 -> 78** and `longctx` 15 -> 29;
    MiniCPM 445 -> 456 -> **522/565** with `repo` 43 -> 0 -> **68**. So `repo` - which looks stable
    within a model for the strong ones (Kolibri 78/78 x4, Qwen3.6 x5/6, Swift 43/78 x2) - is the most
    volatile battery for these two (0-78 and 0-68, effectively bimodal), and their single-run verdicts
    in the week summary were wrong in both directions.
  - **The context ladder is settled and the exemption confirmed.** Swift at 65,536 trips the monitor
    during model load - `gpu_free` 0.31 GiB against the 0.5 GiB floor at **24.8 s, reproduced at
    26.0 s** on a deliberate retry - while 32,768 holds 0.69-1.28 GiB free across two runs and
    131,072 sits at 0.49-0.50. So it is 32,768 or nothing, and the cost is a *load-time* peak:
    comparing `max_gpu` during generation (10.38 -> 11.18 GiB across the 32k/131k runs) is what made an
    earlier note predict 65,536 would fit. The chain's own gate skipped 98,304. Nemotron's third
    sample is **545/565** (3,303.8 s) against `ctx-v7`'s 544 - reproducible to one check - with
    `ledger2` 208/209 against 223 at 32,768, the same fourth-of-six shape in which Kolibri's 212s
    appear, so the position hypothesis now has two models behind it.
  - **A harness scoring bug leaves `longctx` unscored in some roots.** The harness resolves its
    scorer with a name-based `from staged_tasks_20260922 import TASKS` (`mimo-harness-20260925-v1`
    `run.py:324`), and the **frozen** module sometimes wins over the root's superset - the frozen
    module has neither `longctx` nor `ledger2`, and it is what raised
    `ValueError('unknown task: longctx')` in `newtasks-gptoss-20261009-r2` and `-r3` (r1 and every
    other root scored it fine). Those cells are **unscored, not failed**; the driver now records the
    harness's own `abnormal_evaluator_exit` as `unscored: true` so they cannot read as zeros. r3 also
    re-ran `paths` 75/75, which shows r2's 0/75 was the scorer's abnormal exit rather than the model.
    The mechanism is a name-resolution race (`from staged_tasks_20260922 import TASKS` inside the
    harness's `run.py:324`), and the instance that mattered for the Strata track is **fixed** by
    keeping the base module root-local - see the next bullet; the OMP cells are closed as failures by
    offline re-scoring. What remains open is a general fix for the OMP roots.
  - **Strata now scores the full new-task suite: 692/693, identical to Qwen3.6's best.** The port had
    to fix two things the hard way. (1) The template's `--resident-budget-gib 12` tripped the 3 GiB
    physical floor on its first session (free physical 3.18 GiB) although the engine loaded in 31.7 s
    and decoded at 66-79 tok/s, so the port declares **4 GiB** (the documented-safe value) in
    `strata-newtasks-20261009-v2`, where all nine sessions ran clean in 1,959 s. (2) `score_artifact`
    runs the task module from the **base module's own directory**, and the template used the harness's
    base - whose `HERE` is the frozen `completion-20260923-v1/source`, holding only events/ledger/paths
    - so six batteries came back `abnormal_evaluator_exit: 1`. The port now copies the base into the
    root (`source/relay_strata.py` plus siblings) and sets `lab.base` to it, which is the OMP
    templates' `lab.base=fresh` move; verified 6/6 through the production path before re-running. The
    v2 artifacts re-scored offline give the same cells as Qwen3.6 (ledger2 226, repo 78, longctx 40,
    repo2 **54/55**, perf 33, longctx2 40) with the same single miss, so a streamed Q2_0 pack at 4 GiB
    resident matches a fully resident 35B-A3B Q4_K_M on this suite. **Confirmed at n=2**: the fresh
    post-fix run `strata-newtasks-20261009-v3` reproduced five of six batteries exactly (which also
    validates the offline re-scores), and `longctx2` runs in `strata-newtasks-20261009-v4` because the
    4 GiB declaration leaves the 3 GiB floor marginal (v3 session minima 2.94-5.11 GiB; `perf` crossed
    it at 2.94 after its artifact was already complete) - 2 GiB is the safer value if the track
    continues. v3 engine loads were 16-18 s.
  - **gpt-oss's unscored `longctx` cells are closed as failures**: re-scoring both roots' artifacts
    offline gives **0/26** each (the model wrote a file with a syntax error), while r3's targeted
    re-run recovered `paths` 75/75.
  - **Provisioning is per model: the raise is load-bearing for two models and harmless elsewhere.**
    It is load-bearing for exactly two models: `longctx` reads a 235 KB module in chunks, so its
    *peak prompt* is what matters, and the wire captures give Swift 16,111 tokens, Qwen3.6 15,531 /
    26,778, Kolibri 20,431 - all inside
    32,768 - versus **MiniCPM 40,336 and Nemotron 43,221**, which exceed it. Swift proved the small
    window is enough: 40/40 at `n_ctx_slot = 32768`. **The raise does not cost `ledger2`** - an earlier
    draft of this entry claimed Kolibri's 226 -> 212 twice was a systematic context loss, and four
    targeted repeats (`newtasks-rep-20261009-q1/q2`, `-k1/k2`, `LAB_TASKS=ledger2,repo`) refuted it:
    at the *same* 131,072 context Kolibri scores **226/226 twice** when `ledger2` runs first, so the
    variable is loop position or plain variance.
  - **`repo` is the reproducible battery for models that can do it, and the most volatile one for the
    two weakest; `ledger2` is noisy everywhere** (the repeats plus every earlier run): Qwen3.6
    `ledger2` 207/212/212/224/226/226 (n=6, spread **19**), Kolibri 212/212/226/226/226 (n=5, spread
    **14**), Swift 226 twice, Nemotron 209/223, MiniCPM 144/199/**203**, gpt-oss 202/204/**219** -
    against `repo` 78/78 four times for Kolibri, 78/78 five times out of six for Qwen3.6, 43/78 twice
    for Swift, but **MiniCPM 0/43/68 and gpt-oss 0/78/77**. So any single-run `ledger2` difference
    below ~19 checks is noise, which retires earlier "X beats Y by 12 checks" readings in this family,
    and for MiniCPM/gpt-oss a single `repo` run says almost nothing. When `ledger2` does fail the traps
    are the known cluster (frozen 0/6/19 plus the Unicode-digit group; `-q1` had 19).
  - `events` and `paths` are saturated for the strong models; `repo` is 0/78 for MiniCPM at the raised
    context and was 0/78 for gpt-oss before its repeat scored 78.
  - **Swift's old 7/70 ledger was a reply-cap artifact, not a model verdict.** With the raised reply
    cap and quota it scores `ledger` **70/70** while keeping `ledger2` 226/226 - the report's Cause 1
    reproduced on a second model, beside a 226/226 ledger2 on byte-identical checks.
  - **Swift Bonsai 2 is EXEMPT from the context raise, and the reason is a load-time GPU peak.** Its
    runtime is the Prism fork; at 131,072 its KV drove `gpu_free` to **0.49 GiB against the 0.5 GiB
    floor** (`gpu_used` 11.18 of 12), and a 65,536 attempt (`LAB_CONTEXT`, an operator-declared
    per-build override) tripped even earlier - **24.8 s, `gpu_free` 0.31 GiB, before the model
    finished loading** - while physical RAM (34.4 GiB free) and commit (33.5 GiB) stayed comfortable.
    So the ceiling is the weight load, not the generation-time cache (comparing `max_gpu_used` across
    the 32k/131k runs, 10.38 -> 11.18 GiB, is what made this entry predict 65,536 would fit: wrong).
    32,768 is the only measured configuration that clears the floor (0.69-1.28 GiB free); the
    exemption therefore holds at both raised contexts, and `PROVISION_EXEMPT` says so. It skips both
    the engine flags and the host-window rewrite, since a half-skip would leave the host believing in
    a window the server does not serve. A draft briefly also excluded `longctx` from its loop on the
    assumption that a 32,768 window cannot hold the corpus; `ctx-v11` refuted that (40/40) and the
    exclusion was removed rather than kept as a dead switch.
  - The usage-gap tolerance is load-bearing: Kolibri's first six-task attempt aborted after three
    tasks on `quota_unknown`; every provisioned run after it finished all six.
  - **The nine-task loop then ran for the first time** (`newtasks-ext-20261009-v12`, Qwen3.6,
    2,707.5 s, no error): **565/565 on the six-task suite, every task clean and correct - the first
    perfect six-task sweep** - plus the three never-run batteries: `repo2` **54/55** (its one miss is
    case 27, `class2/unknown-kind-raises` - the per-instance registry was built but `register('nope')`
    was not made to raise; the four labelled classes are 22/6/5/7 checks, where the old `repo` split
    on three checks of one class), `perf` **33/33** (2,000,000 intervals inside a wall stated relative
    to the reference - the only battery here that prices engineering judgement, since a
    correct-but-quadratic solution passes everything else) and `longctx2` **40/40** (all nine planted
    frame-length sites found). Nine-task total **692/693**. At n=1 the new batteries are "no failure
    observed", not saturated.
  - Driver changes made to support that: the record is keyed by **root** (a repeat no longer
    overwrites the earlier run - the old model-keyed entry was migrated), `--root NAME` lets one model
    own several roots, and `LAB_TASKS=ledger2,repo` builds a declared loop subset (unknown names are
    refused, not dropped) for targeted repeats. `_build_into` was rewritten as one implementation and
    both branches verified by build; a fresh Swift build is byte-identical to the root that ran.
  - **Three declarations made on Kevin's instruction (2026-10-09).** (i) The **6 GiB worker-private cap
    is REMOVED** (`local-decisions-20260925-v1/run.py`: `WORKER_PRIVATE_CAP_GIB = None`, was 6). It
    stopped nimble at a measured 6.94 GiB private floor while every system floor passed. Unchanged: the
    eligibility gate (>=9 GiB physical / >=8 GiB commit / >=0.5 GiB GPU free), the runtime floors
    (3 / 2 / 0.5 GiB), the paging-pressure counter, and every historical root's record - loosening a
    bar is loud, per `skill://lab-evidence-discipline`. (ii) **`events` and `paths` are RETIRED from
    ranking**; the metric is the discriminating subset `ledger + ledger2 + repo + longctx` = **414
    checks** (`RANKED_TASKS` in `newtask_run.py`; `ranked_table.py` regenerates the table from each
    root's own evidence into `ranked-20261009.json`). They still run, as sanity checks. (iii)
    **Per-model context reporting**: every row carries the context it was served - 131,072 for the six
    local models, 32,768 for the exempt Swift, 65,536 for Strata - because nothing measured shows the
    raise hurting a battery and a row without its context is unreadable.
  - **The ranked table has two perfect rows**: Qwen3.6 `ext-v12` **414/414** and **Strata 414/414**
    (a declared combination of v2+v3+v4), then Qwen3.6 `ctx-v8` 411, Qwen3.6/Kolibri 400 (Kolibri twice
    and identical), Nemotron 394/393, Swift 379 (at 32,768), gpt-oss 377, MiniCPM 374, with the two
    weakest models' earlier runs at 305 / 294 / 283.
  - **The gpt-oss `longctx` cells have a root-local fix.** The harness resolves its scorer with a
    name-based import (`mimo-harness-20260925-v1/run.py:324`) and `sys.modules` caches whichever copy
    arrives first; the new-task roots now bind that name eagerly to their own superset right after
    putting their `source/` on `sys.path`, with an assert that the superset won.
  - **Now running** (one serial chain): nine-task sweeps for Kolibri / Nemotron / MiniCPM / gpt-oss /
    Swift, position-controlled `ledger2` repeats for Kolibri and Nemotron, and the Strata nine-task
    sweep at the safer **2 GiB** resident declaration (`strata-newtasks-20261009-v5`) - 4 GiB left the
    3 GiB physical floor marginal (v3 session minima 2.94-5.11 GiB).
  - **Incident worth keeping: a declared change to a *pinned* file stops every new root, by design.**
    Removing the worker cap edited `local-decisions-20260925-v1/run.py`, which every root's
    `manifest.json` pins by digest (120 files, including the monitor). The roots built after the edit
    died in `verify()` with `AssertionError: ['...local-decisions-20260925-v1\\run.py']` - the freeze
    working as designed, not a bug. The fix is a **declared re-pin, not a bypass**: the builder now
    recomputes the manifest and writes `evidence/pin-change.json` (old -> new digests) beside it, and
    the roots' inherited `protocol.json` field `decision_worker_private_cap_gib` is set to `null` with a
    note. Verified after rebuild: **120 pinned files, 0 mismatches, one re-pin recorded**. A separate
    driver bug of my own (a `model`/`name` NameError in the new context-recording block) killed seven
    invocations before they could start; it is fixed, and the failed roots are preserved as
    `newtasks-*-fail-pin-20261009` rather than deleted.
  - **Two new instruments, built and self-tested (2026-10-09, not yet run).** (i) The lab's first
    factual-knowledge instrument: `new-items-20261007/knowledge_items.py` + `knowledge_run.py`, 1,100
    pinned items (800 MMLU over 8 subjects for recall, 300 GSM8K as the procedural control so a
    quantisation effect can be told from a knowledge effect), sampling pinned per request because the
    Strata config declares no seed. Self-test before any engine touched it: **gold 1100/1100**, seeded
    random **0.253 on MMLU** and **0/300 on GSM8K** - and it caught two defects in my own scorer/fetcher
    first. (ii) `igpu_probe.py`, a declared **hardware probe** of Ollama's Vulkan iGPU against CUDA; the
    NPU has no engine path here (Ollama 0.40.0's log names no NPU backend).
  - **The knowledge A/B ran, and the two stacks are indistinguishable.** 1,100 pinned items per stack,
    sampling pinned per request. Qwen3.6-35B-A3B Q4_K_M: **974/1100 = 88.5 %** (MMLU 86.0 %, GSM8K
    95.3 %, 3,078 s). Qwen3.8-Flash-Next Q2_0 streamed: **987/1100 = 89.7 %** (MMLU 87.4 %, GSM8K
    96.0 %, **2,128 s**). The gap is 13 items = 1.2 points against a **1.33-point standard error**, so
    it is *not* better - it is the same. The prediction on record (a recall penalty for ~2-bit weights)
    **did not appear**; `virology` is 58 % for both (a dataset ceiling) and `prehistory` is the only
    visible gap (.86 vs .94, ~1.9 se). The streamed engine was also 31 % faster in wall time here.
  - **Cleanup found six orphaned `llama-server` processes and that is why Kolibri's block is testable.**
    The knowledge driver's `terminate()` does not kill llama-server on Windows, so six servers from the
    smoke/full runs survived, holding **~8.9 GiB** (free physical 35.9 -> **44.3 GiB** after
    `Stop-Process`). The driver now tree-kills by pid (`taskkill /F /T /PID`). Verified after cleanup:
    0 llama-server, GPU 1.51 GiB, only Ollama on 11434. Because free commit is now ~8 GiB better than when
    Kolibri crossed the 2 GiB floor, its nine-task and position runs were retried in fresh roots
    (`newtasks-nine9b-20261009-k1`, `newtasks-pos2b-20261009-k1`) rather than left blocked.
  - **The Intel iGPU probe is answered: 0.39x, and its first run was void.** With the card hidden via
    `CUDA_VISIBLE_DEVICES=-1` and `OLLAMA_IGPU_ENABLE=1`, `ollama ps` reports **59 % CPU / 41 % GPU** at
    **100.8 tok/s** against **10/90 % at 260.5 tok/s** on the 5070 - so Ollama's Vulkan iGPU path works
    and costs 2.6x, spilling to system RAM. The first attempt used `CUDA_VISIBLE_DEVICES=''`, which CUDA
    treats as *unset*: both arms ran on the 5070 and reported identical rates. **An instrument must
    verify its own attribution** (`ollama ps` is that check). The NPU has no path in any engine here.
  - **INTERPRETATION RULE worth carrying forward: a score equal to the starter's baseline is a no-op
    reading, not a model verdict.** The baselines (score the unmodified starter through the same scorer):
    events **2/76**, ledger **7/70**, paths 9/75, ledger2 **62/226**, repo **0/78**, longctx 1/40, repo2
    0/55, perf 1/33, longctx2 0/40 - pinned with the starters' sha256 in
    `new-items-20261007/starter-baselines-20261009.json`, with the nine affected cells listed in
    `starter-flags-20261009.json`. Four cells had been read as model behaviour and are not: **Swift's
    historical 7/70 and its `ledger2` 62/226** (artifact byte-identical to the starter), **both of
    gpt-oss's `repo` zeros**, and **MiniCPM's `repo` 0/78**. Consequence: Swift's edited `ledger2` is
    226/226/226 (it stays the most stable model there) and gpt-oss's edited `repo` is 72/77/78. A
    *clean* session can still be a no-op, so `clean_finish` cannot distinguish it - **hash the artifact
    against the starter**. Also: Nemotron's `longctx2` 0/40 was **unscored** (`abnormal_evaluator_exit`),
    not "all nine sites missed".
  - **Kolibri remains blocked, now twice-confirmed on fresh roots.** Its retries (`newtasks-nine9b-*`,
    `newtasks-pos2b-*`) scored exactly the starter (`events` 2/76, `ledger2` 62/226) with sessions at
    **commit 1.99-2.47 GiB against the 2 GiB floor**, where its known-good run held 3.35-4.7 GiB - same
    physical (~9.3 GiB free) and the same ~500k hard faults/s. Freeing 8.9 GiB of *physical* RAM by
    killing six orphaned servers did not restore commit headroom, because the committed bytes belong to
    other processes. The floor stays; the run needs a machine whose *commit* is ~3.5 GiB lighter.
  - Unchanged: no gate, one inference workload at a time, no app closed, no reboot, no lock or engine
    left resident, `.wslconfig memory=8GB`. Platform is the 64 GB dual-channel box throughout.
- October 8: the five queue items the October 7 plan created are EXECUTED. Read
  `ai_bench/new-items-20261007/REPORT.md`. One inference workload at a time, no gate changed,
  no reboot, no app closed, no lock or engine left resident.
  - (1) MTP versus plain at n=3 per arm, fresh roots: MTP is **+31.2 % per token** (50.3 vs
    38.3 effective tok/s) but only **-7.3 % wall**, because it emits **+21.7 % more tokens**, and
    it does NOT raise accuracy (plain 219, 221, 219; MTP 220, 219, 216). The single-pair
    "MTP scored higher" reading was run variance. First perfect sample in the coding series:
    Qwen3.6 `-v26-1` **221/221**, all three tasks clean, 972 s, 38.1k tokens.
  - (2) Rate sets: `events` (76/76) and `paths` (75/75) are saturated at every good
    configuration, so only `ledger` discriminates - and five of its 70 checks carry nearly all of
    it. Case 19 (ASCII-only digits; the U+0661 Arabic-Indic trap that both `isdigit()` and `int()`
    accept) fails 14/23 samples, case 7 (`"a"x` quoting) 12/23, case 5 (unclosed quote) 11/23,
    case 0 (empty text) 10/23, case 6 (blank record) 5/23. Only four samples ever scored 70/70.
  - (3) The ledger's early termination is ANSWERED: the engine truncates a reply that is still
    inside its thinking - its own log says *"the reply reached max tokens while still thinking, so
    it has no answer"* and the message ends `stopReason=length` with no tool call. 3 of 13 sessions,
    every one below 70/70; the other two 7/70s were external terminations (guard stop, 720 s wall).
    `clean_finish=false` / `exit 143` / `quota_unknown` also occur on 70/70 runs, so `clean` must
    not be read as failure. Mitigation tested in roots v19/v20: `reasoning_budget_tokens: 6144` and
    `reasoning_close_retry: true` each gave 3/3 at 70/70 with zero diagnostics (baseline 3/13), but
    n=3 per arm cannot establish the rate change - re-measure before relying on it.
  - (4) The v0.1.40.1 tool-call rescue is unexercised by this workload: 0 occurrences of tool-call
    markup inside reasoning across 26 sessions (a mangled `write` argument did appear, and the
    model recovered).
  - (5) Qwen3.6-35B-A3B (`qwen35moe`, 262 144 context) passes long context 3/3 at 32k/64k/131k/262k
    (206,147-token prompt) with 26-27 GiB free physical, GPU 7.71 GiB and load ~10 s at 262k -
    strictly cheaper than Kolibri for the same 3/3.
  - (6) WHOLE-HISTORY CENSUS, the biggest correction of the day: `census.py` classified all 178
    sessions on disk (2026-09-16 to 10-08, Pi 0.85.1/0.86.1/0.87.1 + OMP 18.3.1, llama.cpp and
    Strata) - 94 perfect, 44 genuine model errors, **23 replies truncated inside their thinking**
    (`stopReason=length`, no tool call, which ends the agent loop) and **17 external kills**. So 40 of
    84 sub-perfect sessions (48%) are harness or platform artifacts, not model errors.
  - (7) The truncation class has TWO causes, both under-provisioned constants: **reply cap** (19
    witnesses, `completion == allowance` exactly, thinking 12k-209k chars) and **context exhaustion**
    (6 witnesses, prompt 32,475-32,764 against a 32,768 served context; 4 of those 6 still scored
    well, so it is mostly benign when it lands on the closing turn). One engine-specific witness
    (Strata 0.1.39, 3,384 of a 12,288 allowance). `witnesses.py` reproduces the split.
  - (8) CAP RAISE FIXES CAUSE 1. `truncation-20261008-v1/v2` (cap 12,288 -> 32,768, quota -> 48,000,
    one declared change): **MiniCPM5-2B 76/76, 66/70, 75/75 = 217/221 (98.2%)** where its historical
    `paths` collapsed to 9/75 twice (its sweep collapse rate was 33%), and **gpt-oss-20b 75/76, 66/70,
    73/75 = 214/221 (96.8%)**, also 33% before. Both now 0%. No gate changed; the wall is unchanged.
  - (8c) THE SAME CLASS BIT THE LAB'S BEST MODEL, in a fresh run: in `newtasks-20261008-v3` (Swift
    Bonsai 2 PQ2, five tasks) the frozen ledger scored **7/70** while `ledger2` - which contains those
    same 70 checks byte-identical - scored **226/226** in the SAME sweep. Its wire shows the third turn
    using exactly 12,288 of a 12,288-token allowance, no tool call, loop ended after 6 tool calls. So
    a 7/70 for the best-scoring model was a harness constant, not a capability failure. Re-baseline on
    the five tasks: Qwen3.6 74/66/75/212/75, Swift 76/**7**/75/**226**/**43**, Nemotron 76/67/75/223/75
    (events/ledger/paths/ledger2/repo). Kolibri's completed sweep (fresh root, quota_unknown declared
    non-fatal) is **76/69/75/226/78 = 524/525: the only configuration perfect on the 226-check battery
    AND the only one that solves the multi-file task**. **NEW RANKING**: on the frozen suite Kolibri
    (99.5 %) sat behind Swift (100 %); on the two new axes Kolibri leads by 97 checks, i.e. the old
    ranking was an artefact of two saturated tasks plus a five-check ledger.
    (events/ledger/paths/ledger2/repo). **`repo` is orthogonal**: Swift scored 43/78 = the starter's
    score (no effective cross-module fix) while Qwen3.6 and Nemotron each reached 75/78. Kolibri's first
    attempt aborted on the runner's fatal `quota_unknown` path (declared non-fatal in a fresh root).
  - (8b) The Strata half of the same fix, now a RATE: `reasoning_budget_tokens: 6144` in the ledger
    declaration, ten fresh roots (`strata-20261008-v1..v10`) -> **10/10 at 70/70**. The engine's
    truncation diagnostic still fired in 2 of the 10, and **both of those scored 70/70**: the budget
    does not stop the cut, it moves it after the work is done. Pre-change, 13 sessions had 3
    truncations, all sub-70 (7, 7, 64). Fisher one-sided p = 0.161, so the rate alone is not
    significant - the mechanism is the argument. 4 of the 10 perfect runs reported clean=false/exit 143.
  - (9) THE MEASUREMENT WAS THE REAL BOTTLENECK. `events` (76/76) and `paths` (75/75) are saturated at
    every good configuration, and the frozen ledger concentrates its discrimination in five checks
    (case 19 = ASCII-only digits, the U+0661 trap, fails 14/23 top-group samples; then 7, 5, 0, 6).
    New instrument `new_tasks_20261008.py` = **`ledger2`, 226 checks** (frozen 70, indices 0-69
    byte-identical, + 106 labelled traps + 50 random valid ledgers). Verified: frozen reference
    226/226, the task's own buggy starter 62/226. Offline re-score of 62 saved artifacts splits the
    top group **208-226** where the frozen battery showed a 2-check spread: Swift and 11 Strata
    sessions at 226/226, seven sessions at 225 (only `csv-shape/lone-cr-terminators`), Qwen3.6
    plain/MTP and Kolibri at 208-212, i.e. Unicode digits + header variants. New task #2:
    `new_tasks_repo.py` = a **five-file cross-module repair** (`varint.py` + `store.py` + README +
    public tests + a shim), verified reference 78/78 vs starter 43/78. Both new tasks score through a
    superset module in the new-task root; live root `newtasks-20261008-v1` runs all five tasks.
    LIVE run of that root (Qwen3.6 plain, wall 1374 s): events 74/76, ledger 66/70, paths 75/75,
    **ledger2 212/226** with exactly the Unicode-digit profile the offline re-score predicted for
    this configuration, and **repo 75/78** whose three misses are one named defect - `len(account)`
    (characters) instead of the UTF-8 byte length in the append path.
  - (14) STRATA AT A RAISED CONTEXT (`strata-ctx-20261008-v*`): `--max-context` 32,768 -> **65,536**,
    verified by the engine's own startup line (`context 65536 tokens`), with the validated
    `reasoning_budget_tokens 6144`. **4 of 5 valid runs at 70/70, zero truncation diagnostics** - the
    context cause is gone. The one 7/70 is a harness bug worth remembering: the harness's execute loop
    terminates on `budget.failure`, and the relay's `Budget.account` sets `quota_unknown` when the
    engine reports no usage (a reporting gap, not an outcome), so the session was killed mid-turn at
    169 s with `final_text` empty and exit 143 - while the same condition landing AFTER the work cost
    nothing (v2 scored 70/70 with it). Fixed by wrapping the relay's `Budget` inside the root; v42/v43
    then ran clean. That is the SECOND place the same gap had to be declared non-fatal (the first was
    the candidates runner's sweep guard), and the first where the fix belonged to the RELAY.
    COST: free physical falls to 3.5-5.4 GiB at 64k versus ~10 GiB at 32k (~5 GiB against a 3 GiB
    floor). The engine's arithmetic puts 8-bit KV at ~13.7 KB/token (~0.85 GB at 64k), so most of the
    price is the prefill path, which is sized from the context (chunks up to 8,192 tokens). 64k is
    affordable; a larger context on this pack needs the prefill chunk bounded first.
  - (15) LONG-CONTEXT TASK BUILT (`new_tasks_longctx.py`): `legacy.py` is a deterministic **222 KB /
    ~65k-token, 1800-helper module with exactly one wrong function** and a minimal-edit rule (every
    other function's source must be unchanged). Verified: reference 40/40, its own buggy starter 15/40,
    and 40 checks in **0.32 s** after removing an O(n^2) `ast.get_source_segment` loop that took 63 s -
    over the relay's 30 s scorer limit, which would have scored every live run as zero. Provisioned
    six-task root `newtasks-ctx-20261008-v1` = frozen three + ledger2 + repo + longctx, with the
    provisioning folded into every new-task root from now on.
  - (24) OVERNIGHT 2026-10-08/09 (chain of four batches, 8,510 s). Qwen3.6's repeat produced the best
    six-task sweep recorded: **562/565 = 99.5 %**, all six tasks clean (76 / 69 / 75 / **224** / **78** /
    40). Nemotron-3.5-Lightning-30B provisioned: **544/565 = 96.3 %** in 3,377 s, with `repo` improving
    75/78 -> **78/78** and `ledger2` 223 -> 209 - session variance on that battery runs +/- 14 checks, so
    those two runs are the same configuration. Kolibri's repeat and the Swift retry (v10) are the other
    two batches; Swift's *first* attempt died at 122 s on the usage-gap smoke (see (22)) and was retried.
    Two driver bugs were found and fixed during the chain, both mine: the accumulate patch's record path
    was shadowed by a per-task dict named `record`, so every invocation after the first died at the
    record write *after* its batch had completed (no run data lost; the record was rebuilt from
    evidence), and the extended-loop option was added so a future root can run all nine tasks.
  - (22) `quota_unknown` HAS NOW COST THREE DIFFERENT THINGS - the general rule is that it must be
    demoted at the RELAY in every root, because the harness's `execute()` terminates a session whenever
    `budget.failure` is set and the relay sets that value when a response carries no usage. (a) the
    candidates runner's sweep guard (fixed with the declared tolerant tuple); (b) a Strata 64k ledger
    run killed mid-turn at 169 s with `final_text` empty (fixed by wrapping the relay's `Budget` in the
    Strata root); (c) **tonight, the Swift host smoke killed at 31 s (exit 143, no assistant turn),
    which aborted the whole Swift batch with `AssertionError('OMP native read smoke failed')`** - Swift
    Bonsai 2 reports no usage intermittently (its earlier root needed the same tolerance). Fixed by
    injecting a `_BudgetUsageTolerant` subclass into every new-task root's relay (and into the
    already-built Qwen3.6 root in place), so a usage gap is counted (`usage_gap`) instead of fatal.
    A runner-level guard alone is NOT sufficient: it protects the sweep, not the session.
  - (23) TWO NEW INSTRUMENTS AUTHORED AND VERIFIED, both staged but deliberately NOT in the six-task
    loop so tonight's batches stay comparable. `repo2` (55 checks: byte-length accounting, default-arg
    aliasing, buffer aliasing, swallowed ValueError - reference 55/55, starter 34/55 in 0.07 s) widens
    the multi-file axis after the census showed `repo` splits on exactly one class. `perf` (33 checks:
    30 correctness + 12 invalid-input + 2 graded scale tiers at 100k/1M intervals + API structure -
    reference 33/33 in 5.5 s, the quadratic starter 31/33 failing only the scale tiers) adds an axis
    no other task touches: engineering judgement about complexity. The scale tiers run in a
    subprocess with a 12 s timeout, because a quadratic candidate would otherwise hang the evaluator
    past the relay's 30 s scorer limit and zero the correctness checks with it.
  - (21) STRATA 0.1.41 STAGED AND A/B'D (`staged-strata-20261008/engine-src-v0.1.41`, BUILD.json
    0.1.41, plain-x64 asset sha256 verified, venv+configs preserved from the copied 0.1.40.3 install).
    15 ledger runs at the 64k / 12 GiB / budget-6144 declaration, **all 70/70**, so the engine's own
    rates decide: baseline 0.1.40.3 cold prompt 632.3 (615.9-657) / per-request 70.3 / cache hit 48.5%;
    A (0.1.41 defaults) 636.4 / 68.8 / 49.3% -> NEUTRAL, with the GPU cache holding 2,425 experts vs
    2,407 (the #1454 buffer savings) - take it for the behavioural fixes (hung-engine watchdog,
    `<function= NAME>` parsing, q8_1 clamp), not for speed; B (`--expert-cache 1500`) **REGRESSION**:
    579.6 cold prompt in all three runs against 615.9-657 elsewhere and 41.2% first cache hit vs 49.3% -
    the note's hint assumes an automatic cache bigger than useful, ours is already RAM-budgeted; C
    (`STRATA_ROUTE_RESIDENT=1`) 643.2 / 69.8 -> NO GAIN on a prefill-bound workload (43.6:1 read:write).
    The headline "prompts ~2x faster on Windows when the model is bigger than RAM" targets reads that
    BYPASS the cache (disk streaming); ours is RAM-bandwidth bound at ~630 tok/s and the disk-streaming
    config was never runnable under the 3 GiB floor. TWO OPERATIONAL LESSONS: the engine config is
    SHARED across roots, so an arm that does not declare a value inherits the previous arm's (arm C's
    first batch inherited B's cache setting; the driver now declares it per arm and reads the built
    config back), and a batch launched with a bare shell `&` is reaped when the tool call returns.
  - (20) KOLIBRI ON THE FULL SIX-TASK SUITE: 551/565 (97.5 %) - **exactly Qwen3.6's score, at 1.8x the
    time** (2,971 vs 1,642 agent seconds; 495 vs 274 s/task). Frozen three perfect (76/70/75 = 221/221),
    repo 78/78, longctx 40/40, ledger2 212/226 with the SAME failing profile as Qwen3.6 (the 14
    Unicode-digit checks; its earlier 226/226 was a different session - spread on the finer battery is
    real). So on equal score **Qwen3.6 + provisioning is the fastest successful combo**, and the two are
    indistinguishable on anything the old protocol could resolve. Two mechanics: `repo` hit the 720 s
    wall (44 turns, 60 tool calls; artifact already complete so the score stood - it and MiniCPM both hit
    that wall, so `repo` wants a declared longer wall like longctx), and ledger2 session variance means
    n=1 per task is not a verdict.
  - (19) MiniCPM's `repo` failure is THRASHING, not budget - the quota test refutes its own hypothesis.
    At a 48,000-token quota it ended on `length` at exactly the quota with 43/78 (= the starter); with
    the quota doubled to 96,000 it spent MORE (69,774 tokens, 73 tool calls, 68 turns), ran 18x longer
    than its other tasks (720.2 s - the first 720 s wall hit in the new-task family) and produced a
    WORSE artifact (0/78: the module does not import). Same sweep otherwise: events 76/76, ledger 66/70,
    paths 75/75, ledger2 199/226, longctx 40/40 = 456/565 (80.7 %) at 99.7 tok/s. `quota_unknown`
    appeared again as a budget failure - the harness terminates on `budget.failure` and this engine
    reports no usage intermittently.
  - (18) FAST MODELS ON THE FULL SUITE - the ranking inverts with the bar. gpt-oss-20b (159 s/task) and
    MiniCPM5-2B (176 s/task, 122 tok/s) are the fastest, and both FAIL every hard axis: gpt-oss repo
    **0/78** (all files parse but the module no longer imports - it broke the workspace in 20 clean
    turns) and longctx 15/40 (= the starter); MiniCPM repo 43/78 (= the starter) after ending on
    `length` at exactly its 48,000-token session quota, i.e. it looped until the harness cut it, though
    it did pass longctx 40/40. So the fastest configuration that is SUCCESSFUL ON THE WHOLE SUITE is
    **Qwen3.6 + provisioning**: 551/565 at 274 s/task, the only one passing both repo (78/78) and
    longctx (40/40), and 1.6x faster per task than the only other qualifier Kolibri (430 s/task,
    99.8 %, 226/226 ledger2, 78/78 repo, longctx unrun). On the frozen three alone gpt-oss is fastest
    (177 s, 98.6 %) - but that bar is the saturated one, and its repo 0/78 shows what it hides.
    MiniCPM has the best quality-per-second on the easy axes (121.7 tok/s, frozen three 218/221).
  - (17) PROVISIONED SIX-TASK SWEEP (`newtasks-ctx-20261008-v1`, Qwen3.6 plain, wall 1839 s):
    events 76/76, ledger **70/70**, paths 75/75, ledger2 212/226, repo **78/78**, longctx **40/40** =
    **551/565 (97.5 %)**. The frozen three are perfect for the first time in this configuration (the
    unprovisioned runs gave 215-219/221), and `repo` went 75/78 -> 78/78, both consistent with the cap,
    context and thinking-budget fixes recovering real checks. `longctx` was solved first try and cheap
    (108.6 s, 3,817 tokens for a 65k-token corpus - it greps rather than ingests), so at n=1 it is
    SATURATED for this model like events/paths; a harder variant (more planted defects, or a defect
    needing several distant functions) is what would make it discriminate. The residual shortfall for
    this configuration is now exactly ONE thing: the 14 Unicode-digit checks in ledger2.
  - (16) The community's nudge fix (OpenHands #3992/#3997) is NOT adopted: our prose-quits are completion
    summaries rather than mid-task plans, so a nudge would mostly get "DONE" back, and the narrow
    trigger that would help - a turn cut at the cap - is already covered by the cap raise and the
    thinking budget. Documented in HARNESS-TWEAKS-2026-10-08.md rather than implemented.
  - (11) CORRECTION to (6): the largest sub-perfect bucket is NOT a harness misread. A wider scan (99
    sub-perfect sessions) gives 50 prose-quits, 27 truncated turns, 18 external kills, 4 error stops -
    and ten sampled prose-quit closings are all COMPLETION SUMMARIES ("Solution complete", "solution.py
    repaired" + a bullet list), not mid-task plans. So that class is model self-verification failure
    (the model stops believing it is done, with 1-8 hidden checks still failing) and the harness share
    is **45 of 99 (45 %)**, not 50 %. Consequence: OpenHands' nudge fix (#3992) targets plans, so it
    would mostly get "DONE" from our models - an experiment, not an adoption.
  - (12) PROVISIONING BUILT AND VERIFIED (`provision-20261008-v1`, Qwen3.6 plain): served context
    32,768 -> **131,072**; the host descriptor the harness writes 32,768/12,288 -> **131,072/32,768**;
    and llama.cpp's `--reasoning-budget 6144` + `--reasoning-budget-message` (the llama.cpp equivalent
    of the Strata knob). Verified from the run's own artifacts: `n_ctx_slot = 131072` in all five
    session logs, the launch command carries both flags, `config/models.yml` reads 131072/32768, no
    unknown-argument error, **no hang** (the upstream `--reasoning-budget` hang reports did NOT
    reproduce on b11461). Tasks: events 76/76, ledger 67/70, paths 75/75 = **218/221**, all clean, at
    ~2x the wall of the unprovisioned root (449/414/159 s vs 184/136/245 s) and 3 checks better
    (215/221). The frozen harness is untouched: the host window is patched through the harness's own
    `configuration()` from inside the root, so historical manifests stay valid. Context shift is off by
    default in this build (rules out KV-shift corruption as a cause); `--cache-reuse` left at 0.
  - (13) RESEARCHED others' tweaks -> `local-llm-lab/HARNESS-TWEAKS-2026-10-08.md`. OpenHands #3992
    (nudge policy #3997 unmerged; mini-SWE-agent 3/4 vs OpenHands 1/4 on the same model because
    mini-SWE's format-error loop nudges-and-retries; their repro ran at 577 tokens and 73k/255k, i.e.
    neither length nor context). llama.cpp #20837 (tool calls printed inside thinking): **not our mode -
    0 hits in 324 transcripts** across five markup shapes, so Strata's rescue fix is not needed here.
    llama.cpp #22717 / forge #54: the reasoning-budget sampler hung in some 2026 builds, which is why
    (12) measures a generation instead of trusting the flag. SWE-bench Verified runs every model with
    mini-SWE-agent in a minimal bash environment - the community's comparability direction is LESS
    scaffold, which is why the census splits model from harness rather than adding scaffold.
  - (10) Rates aggregate now separates arms (`+MTP`, `+ledger2`), reports a **collapse rate** (top
    group 0%, MiniCPM/gpt-oss 33% historically, weak models 100%) and a `new_battery` section;
    `rates-20261007.json` regenerated. Queued and needing a decision: raise the served context
    (fixes cause 2 and finally exercises the 262k capability; the host's declared `contextWindow`
    lives in the frozen harness), the Strata thinking budget at n>=10, and re-baselining the top group
    on the two new tasks. Method notes: `clean_finish`/`exit 143`/`quota_unknown` are NOT failure
    signals here (they appear on 70/70 runs); attribute failures from the engine log and per-turn
    `stopReason` before counting them.
- October 7 (later): RETESTS of RAM-stopped work and one new capability, after Kevin asked what
  the extra RAM unlocks. One inference workload at a time, no gate changed, no reboot, no app
  killed.
  - Qwen3.8-27B Q4_K_M PROBED and found NOT viable for the harness on this card, for a
    measured reason. With llama.cpp b11461 (published today, 0.6.0-dev build 11461 commit
    4d756bc72) and `--fit on --fit-target 1536` at the protocol context 32768: load 12.6-13.6 s,
    prompt 254-370 tok/s, decode 4.28/4.05 tok/s (no head), 4.45/3.99 (MTP head), 4.62/4.26
    (DFlash head) - MTP/DFlash buy only +4-13% because draft acceptance on free-form code is
    ~33% (the same heads hit 0.90-0.97 on the repetitive tool-call turn). GPU used 8.5-10.1 GiB
    of the 18.97 GB of weights, so ~half sits in RAM and decode is RAM-bandwidth-bound. Tool
    calls, reasoning_content and the full roundtrip all pass, so it is functionally
    harness-compatible: only speed fails, and at ~4.3 tok/s the 720 s wall covers ~3,000 tokens
    against the 14k-24k the reference runs needed. CONCLUSIONS: host RAM removes the residency
    barrier, not the throughput barrier; "fits in RAM" is not "usable"; a dense 27B needs VRAM
    residency (a smaller quant) or it is not a time-bounded agent candidate here. The prepared
    root `candidates-20261007-v3` is declared and audited but deliberately NOT run, with that
    reason recorded. Read staged-27b-20261007/REPORT.md.
  - Also learned: b11461 works on this box and adds `--fit`/`--fit-target` auto-placement,
    `--spec-type draft-mtp|draft-dflash` with `-md` heads, `--n-cpu-moe`, `--cache-ram`,
    `--reasoning-effort`/`--reasoning-budget`. Its Windows build ships thin launchers: invoke
    llama-server.exe via subprocess with the full path, not `./llama-server.exe` from a POSIX
    shell, or argv[0] parsing fails with "command not found".
  - A3B all-experts-in-RAM RETESTED and now completes. `a3b-offload-20261007-v1` re-runs the
    exact 2026-09-24 configuration that died on the sustained paging guard (48 CPU expert
    layers = every routed expert in RAM, `--n-cpu-moe 48`, same driver/runtime/prompts/guards,
    ROOT repointed, runtime copied). Result: short 34.82 tok/s, long 33.11 tok/s median (3
    reps), long TTFT 7.16 s, load 7.90 s, cleanup verified. Min free physical 27.61 GiB where
    the 32 GB attempt aborted at 3.69 GiB. It is now the fastest placement in that family but
    only +2.7%/+1.2% over the 32-layer baseline, so the honest claim is "no longer impossible,
    not measurably better" - 3 reps do not separate them. 2026-09-24 root untouched.
  - NEW capability staged: Qwen3.8-27B (ggml-org, revision 71bc7b62) Q4_K_M 18.97 GB plus its
    MTP (1.68 GB) and DFlash (1.09 GB) draft heads, on llama.cpp b11461 (published
    2026-10-07T06:50Z, tag commit 4d756bc7, Windows CUDA 13.4 x64 asset digest
    62c91b76abe5a704304eb1d2a5041944953d438c1b1d9f6b56261ea36b0461cf). The b11461 cudart asset
    is byte-identical to the bundle already staged for b11429 (738f8c25...), so it was reused,
    not re-downloaded. This is the first model here whose weights (18.97 GB) cannot be fully
    GPU-resident on a 12 GB card and whose usefulness depends on 64 GB of host RAM.
  - Kolibri-1 (78B MoE, 3.46B active, Apache-2.0) is the payoff, and the configuration matters
    as much as the model. Q3_K_M 37.5 GB staged from Hob-forge revision 5d285d87 (HF LFS oid
    b797de9c...) on the community llama.cpp hob-b11434 (0.5.0-dev build 11434, commit 8798b654e
    = upstream 836d571 + kolibri1-llama.cpp.patch; required because stock llama.cpp has no
    kolibri1 support; release asset digest 5ab681ee...). With all 384 routed experts in system
    RAM (`--cpu-moe`, attention + shared expert on the card, q8_0 KV, context 32768):
      - mmap (default): load 7.1 s, prefill 349/352 tok/s, decode 38.20/34.14 tok/s, min free
        physical 17.08 GiB. This LOOKS fine but fails the harness: the one-shot prompt is about
        9.5k tokens, and with experts faulting in from disk prefill collapsed to 170 tok/s, so
        the 90 s host smoke and 720 s task walls could not hold.
      - --load-mode none (resident): load 27.7 s, prefill 881/972 tok/s on the same 9.8k-token
        prompt, decode 44.35/42.98 tok/s, min free physical 9.82 GiB (floor 3).
    So: 78B total / 3.46B active runs at ~43 tok/s decode and ~970 tok/s prefill on a 12 GB card
    because the expert pool lives in the 64 GB of RAM. Compare the dense 27B at 4.28 tok/s on the
    same box: three times the parameters, ten times the speed. Q4_K_M (44.2 GiB disk, 46.6 GB
    resident per the publisher) was rejected on arithmetic - it does not fit beside the desktop.
    Read ai_bench/staged-kolibri-20261007/REPORT.md.
    SCREEN RESULT (`candidates-20261007-v7`, first clean run): parser and host smoke passed;
    events 76/76 (240.9 s, 7,772 tokens), ledger 69/70 (240.5 s, 7,576 tokens, case 19 failed),
    paths 75/75 (358.0 s, 11,623 tokens) - every task clean, inside the 720 s wall, full usage
    reporting, no quota anomaly. First local candidate with two fully correct-and-clean tasks in
    one clean run; comparison table in candidates-20261007-v7/REPORT.md. Envelope: min free
    physical 9.12 GiB, min commit 16.58 GiB, min GPU free 7.70 GiB, max GPU used 3.96 GiB
    against floors 3/2/0.5; audit verified 120 protected files, no lock, no resident model.
    Repeat before treating the numbers as a model verdict (the MiniCPM paths outlier is the
    standing reason).
  - RUNNER TRAPS found by this work, both fixed only inside the new roots: (1) the frozen harness
    teardown asserts port-closed plus all-owned-pids-gone with a 5 s port grace, and a 37.5 GB
    server leaves the process table more slowly - `candidates-20261007-v6/-v7` override
    Session.__exit__ to extend the grace to 180 s, save cleanup-grace.json, and still re-raise if
    anything survives; (2) a candidates root must carry the scorer's sibling task modules
    (otherwise abnormal_evaluator_exit 2 = unscored zeros) and its generated
    source/relay_<model>.py must be deleted before a re-run in the same root.
  - FIRST APPLES-TO-APPLES THROUGHPUT TABLE, `throughput-20261007` (one script, one protocol, one
    server at a time: ctx 8192, 1k/4.9k-token /tokenize-calibrated prompts, temp 0, ignore_eos,
    64-token warmup + 3 reps of 256 tokens, floors checked every 2 s). Decode tok/s at 1k / 4.9k
    prompts, with min free physical: ling-3.0-tiny 226.3/224.6 (33.1 GiB); minicpm5-2b 187.6/173.9
    (37.4); spark-x2.5-4b 105.5/103.1 (35.5); granite3-moe-3b 84.3/n-a (41.2); swift-bonsai-2-pq2
    65.0/62.9 (32.7); gemma-4-26b-a4b 58.9/54.6 (30.3); kolibri-1-78b 42.2/40.9 (8.1);
    qwen3-30b-a3b-thinking 35.5/34.1 (25.3); qwen3-coder-30b-a3b 34.1/35.1 (23.4);
    nemotron-3.5-lightning-30b 35.2/33.8 (20.6); qwen38-27b dense 5.0/4.8 (21.7).
    - ANSWERS it settles: (a) yes, several already-tested models are faster in raw decode - the
      small dense ones by 2.5-5x (ling 226, minicpm 188, spark 106) and the mid-size MoEs by
      1.3-1.5x (swift 65, gemma 59); Kolibri is 7th of 12 completed rows and only the dense 27B is
      slower. (b) until this run the only strictly comparable throughput family was the A3B
      placement sweep; the quality axis (frozen coding protocol) has been comparable across
      models for a while. (c) the 30B-class MoE band is 34-36 tok/s with experts in RAM, and the
      78B Kolibri is only ~20% behind them at 2.5x the size, while the dense 27B is one seventh
      of the band - the RAM-based MoE recipe is what makes big models usable here.
    - ENGINE CONTROL: the identical qwen3-coder-30b-a3b model and placement on b10883 vs b11461 is
      within noise (34.1/35.1 vs 35.4/34.0 decode, prefill ~5% higher on b11461). b11461 buys
      features (--fit, MTP/DFlash, --n-cpu-moe, --reasoning-*), not speed for this model.
    - Two rows excluded with reasons: gpt-oss:20b from the Ollama store is rejected by every
      llama.cpp build here ("unknown model architecture: 'gptoss'"), and granite3-moe-3b has a
      4096-token native context so the 4.9k long prompt is refused (short-prompt decode 84 tok/s).
    - Harness-effective rate is NOT decode rate: from the coding screens, tokens/wall gives ling
      174-184, minicpm 119-127, spark 90-93, swift 45-47, kolibri 31.5-32.5, gemma 9.7-32.9.
  - Candidates for the next MoE test, researched: `ggml-org/Qwen3.6-35B-A3B-GGUF` (35B total /
    3B active, Q4_K_M 19.0 GiB, plus MTP and DFlash heads - the preferred publisher, newest
    small-active MoE); the three local 30B-class MoEs are benchmarked but not yet screened on the
    coding harness (nemotron-3.5-lightning:30b, qwen3:30b-a3b thinking, qwen3-coder:30b);
    Kolibri-1 has no alternative quantizer yet (only Hob-forge) and Q4_K_M needs 46.6 GB resident,
    so it needs the desktop footprint cut to fit; nemotron ONYX quants exist (compact 21.6 GB);
    gpt-oss would need an official GGUF re-download. Capability variant worth a run: Kolibri at
    64k-256k context (the publisher validated 253k tokens on this exact card).
  - SWIFT BONSAI 2 PQ2's missing row is FILLED and its earlier scores REPRODUCED. Root
    `candidates-20261007-v8` re-ran it with one declared change (quota_unknown non-fatal, which is
    what aborted the 2026-09-30 sweep before paths) and the extended teardown grace: events 76/76
    clean+correct (322.3 s, 15,251 tokens), ledger 70/70 correct (469.4 s, 21,014), paths 75/75
    correct (453.8 s, 20,490). Swift's complete set is 76/76, 70/70, 75/75 - by one ledger case the
    highest-scoring local candidate in the series, ahead of Kolibri-1 (76/76, 69/70, 75/75).
    Envelope: min free physical 35.62-35.87 GiB, min GPU free 0.87-0.92 GiB, max GPU used
    10.79 GiB, no floor tripped; audit verified 120 protected files. Effective rates 44.8-47.3
    tokens/wall-second (the harness-free benchmark for the same model: 65.0/62.9 tok/s decode).
    - REPRODUCIBILITY: events 76/76 and ledger 70/70 reproduced exactly two days apart and across
      the 32 -> 64 GB platform change. That is 2/2 identical, against Strata's ledger 7/70 vs
      70/70 and Gemma's events 76/76 vs 75/76 - so non-reproducibility here is task- and
      model-specific, not a blanket property of the harness. Curve: 23 task records now in
      C:/Users/kevin/local-llm-lab/harness-speed-20261007.json.
    - The `clean_finish: false` on ledger and paths is NOT a scoring loss: both artifacts scored
      full marks. The flag records no final summary text (ledger) and a post-artifact termination
      (paths, exit 143). The scorer reads the artifact, not the transcript.
  - OTHER MoEs SCREENED on the frozen protocol, four new roots (`moe-screens-20261007/screen_moe.py`
    builds one root per model from `candidates-20261007-v8/run.py`, declares the MoE rule
    `-ngl 99 --cpu-moe --load-mode none`, and screens them serially). Results, checks passed
    (events 76 + ledger 70 + paths 75 = 221) and wall per task:
      - NEMOTRON-3.5-LIGHTNING-30B (MoE 128 exp / 6 active, 23.7 GiB, b11461): 76/76, 67/70, 75/75
        = 218/221 = 98.6%, 3/3 clean, 403/561/452 s.
      - GPT-OSS-20B (MoE 32/4, MXFP4 official ggml-org GGUF, 11.3 GiB, b11461): 75/76, 68/70,
        75/75 = 218/221 = 98.6%, 3/3 clean, 66/58/52 s - AND by far the fastest task completion in
        the series, because it used only ~1.2-1.6k tokens per task instead of 7.6-21k. It had never
        run here: the Ollama-store copy is rejected by llama.cpp ("unknown model architecture:
        'gptoss'"), so the official MXFP4 GGUF was staged (revision ef9b12f2, sha256 27cd6c43...).
      - QWEN3-CODER-30B (MoE 128/8, 17.3 GiB, b10883): 67/76, 62/70, 75/75 = 204/221 = 92.3%, 3/3
        clean, 207/89/199 s.
      - QWEN3-30B-A3B-THINKING-2507 (MoE 128/8, 17.3 GiB, b10883): 66/76, 14/70, 0/75 = 80/221 =
        36.2%, 437/371/405 s. The paths artifact shipped a Python syntax error ("expected an
        indented block after 'for' statement on line 23") and ledger collapsed to 14/70, so the
        thinking variant of the same architecture is markedly worse at these tasks than the coder
        variant despite identical size/placement. 3/3 "clean" flags are meaningless here - the
        artifact was broken.
      - INELIGIBLE, with reasons: granite3-moe-3b (native context 4096 tokens; the protocol's
        one-shot prompt is ~9.5k, measured failing with HTTP 400) and gpt-oss-120b (63.4 GB MXFP4,
        cannot fit beside the desktop on a 63.46 GiB system).
    - Two driver bugs found and fixed while doing this, worth remembering: an Ollama blob has NO
      .gguf extension, so a root must link it under a .gguf name or the runner's
      `next((ROOT/'models'/name).glob('*.gguf'))` raises StopIteration; and a shell redirect to a
      path containing `..` from inside the root silently aborts the whole run (use absolute log
      paths).
  - RANKING after finishing the MoE set (`moe-screens-20261007/REPORT.md`, machine-readable in
    `local-llm-lab/ranking-20261007.json`). Success = checks passed / attempted; best observed
    multi-task sample per model; eff = tokens/wall (includes prefill and every turn).
    Overall: Swift dense 221/221 = 100.0% (eff 45.1, raw 63.9) > MiniCPM dense 220/221 = 99.55%
    (eff 121.1, raw 180.7) > KOLIBRI-1 MoE 220/221 = 99.55% (eff 32.3, raw 41.5) >
    NEMOTRON-3.5-LIGHTNING MoE 218/221 = 98.64% (eff 31.1, raw 34.5) > GPT-OSS-20B MoE 218/221 =
    98.64% (eff 23.7, raw 28.4) > Gemma MoE 144/146 = 98.63% (2 tasks only) > QWEN3-CODER-30B MoE
    204/221 = 92.31% > QWEN3-30B-A3B-THINKING MoE 80/221 = 36.2% (broken paths artifact) > ling
    18.1% > spark 8.1%.
    - MoE-only order: Kolibri-1 (most accurate, best MoE token rate), Nemotron (2nd), gpt-oss-20b
      (3rd by accuracy, FASTEST BY WALL TIME of everything: 176 s for the whole task set vs 264 s
      MiniCPM, 839 s Kolibri, 1246 s Swift - it wins on token frugality, 1.2-1.6k tokens per task
      against 7.6-21k), Gemma (2 tasks only), Qwen3-Coder, Qwen3-Thinking.
    - CONCLUSION: MoE + RAM residency buys SCALE (a 78B model that otherwise would not run) and
      token efficiency at equal accuracy, NOT speed - the two fastest models remain the two dense
      ones. And architecture is not destiny: Qwen3-Coder 92.3% vs its Thinking sibling 36.2% at
      identical size, quant, engine and placement (the thinking variant shipped a Python syntax
      error in the paths artifact and scored 14/70 on ledger).
    - Selection caveat recorded: these are best observed samples, not central estimates. MiniCPM's
      four scored runs read 99.55%, 98.64%, 66.97% (+1 unscored), and its paths alone was 75/75,
      75/75, 9/75 under identical declarations. Gemma has never completed a three-task sweep.
  - STRATA ENGINE BUMP and ledger RATE. Upstream moved four releases while we were pinned:
    v0.1.39 (installed 2026-10-06) -> v0.1.40.3 (published 2026-10-07T18:01Z). Upgraded in a COPY
    (`staged-strata-20261007/engine-src-v0.1.40.3`, source HEAD d5ea7133, engine binary 159.1 MB
    sha256 34cde150b21148e6cf192dbf2242e5544d3456c09ab0010837aaacfda11eca5b, release asset sha256
    766373e74d1e25c9e87d7464b1e0c04857ec9fb4326a4d50c3a9d53ea84b26e4 verified, venv/pack/config
    preserved, v0.1.39 tree untouched, old engine binaries backed up; `setup --check` passes).
    Record: staged-strata-20261007/upgrade-record.json.
    - Runs on v0.1.40.3 (64 GB, resident budget 24 GiB, mmap experts, lookahead off, declared walls
      events/paths 720 s and ledger 3600 s): LEDGER 7/70 (220.6 s, 12,546 tokens), 64/70 (337.1 s,
      16,000 tokens = session quota), **70/70 correct** (190.2 s, 8,190 tokens); EVENTS 76/76
      correct+clean (195.6 s, 8,848); PATHS 75/75 correct+clean (210.2 s, 10,010).
    - LEDGER RATE across both engines, five samples: 70/70 (v0.1.39), 70/70 (v0.1.40.3), 64/70, and
      7/70 twice. So the ledger completes about 2 of 5 times and its failure mode is early
      termination after 2-3 turns, not the wall - the same diagnosis as before, now with n=5.
    - The engine bump is correctness- and speed-neutral here: effective decode stayed in the same
      band (43.1-56.9 tok/s on v0.1.40.3 versus 45.8-48.9 on v0.1.39), events/paths unchanged. Its
      value is the mmap prompt-path fix, the tool-call rescue (a `<tool_call>` quoted in thinking
      or inside a code fence no longer executes), the short-prompt CPU-share opt-in, and the
      crash/NaN fixes - not raw speed.
  - NEW STRATA LEVER, only available because of the RAM: the upgraded `setup --check` on this
    64 GB machine lists Q2_0 (~48 GB RAM) FITS, IQ2_XS (~48) FITS, IQ3_XXS (~60) FITS, IQ3_S (~62)
    FITS, IQ1_M (~32) FITS - at 32 GB only IQ1_M fit, which is what every previous Strata run used.
    Strata's own measured table for an RTX 5070 12 GB gives decode at 32k context: Q2_0 ~88 tok/s,
    IQ2_XS ~65, IQ3_XXS ~57 (prompt ~571 / ~495 / ~435), against our measured IQ1_M 46-49 tok/s
    (prompt 550-670). Q2_0 is ~1.8x the decode at a HIGHER quant, and it is the full model rather
    than the Coder's half-experts build. Cost: the Coder repo publishes only IQ1_M, so this means
    the original family at Q2_0 - 66.4 GB of GGUFs of which only 37.6 GB is new, because Q2_0's
    second shard (316b46f3...) is byte-identical to the Coder IQ1_M shard 2 already staged and the
    mmproj is the same file (both hardlinked). Staged to `staged-strata-q2-0-20261007`; plan and
    hashes in local-llm-lab/q2_0-staging-plan.json.
    - Q2_0 INSTALLED, PACKED AND MEASURED. The pack built cleanly into
      `Staged-strata-data/packs/q2_0` and the engine wrote `strata-q2_0.json`
      (model_name qwen3.8-flash-next-q2_0). FIRST ATTEMPT FAILED ON A FLOOR, and that is itself the
      finding: with `--resident-budget-gib 24` the load drove free physical to **0.62 GiB** against
      the 3 GiB floor while the engine was filling the GPU expert cache, so it never answered and
      the monitor wrote STOP (`strata-20261007-v7`, preserved). Cause: Q2_0's native shard is
      37.6 GB against the Coder IQ1_M's 29.6 GB, and the mmap'd pages add to the 24 GiB resident
      copy. Q2_0's own advertised ~48 GB residency does not fit beside our desktop (~44 GiB free).
    - REPEATED AT A DECLARED 12 GiB BUDGET and it works better than budget 24 ever did:
      `strata-20261007-v8` scored **ledger 70/70 clean and correct** in 157.4 s with 9,642 tokens =
      **61.3 tokens/wall-second**, and the engine's own log shows **70.8-72.4 tok/s decode** with a
      70.1% expert-cache hit, load 23.8 s. Envelope: min free physical 4.95 GiB, min commit 23.23,
      min GPU free 0.71, max GPU used 10.95 GiB - every floor held. Compare IQ1_M on the same
      engine: 43.1-56.9 tok/s effective and 46-49 tok/s decode. So Q2_0 is ~1.5x the decode of
      IQ1_M here AT A SMALLER BUDGET, because the quant reads fewer bytes per expert and the cache
      hit rate is high - the earlier suspicion that a small budget would make Q2_0 slower was
      wrong, and the measurement settled it.
    - The earlier 1.8x expectation (Strata's ~88 tok/s at 32k) is not reached: we measure ~72, which
      is consistent with their table being a best case. Still a clear win over IQ1_M.
    - SECOND LEDGER SAMPLE (`strata-20261007-v9`, identical declarations): 70/70 clean and correct,
      137.2 s, 8,644 tokens = 63.0 effective tok/s. So the Q2_0 ledger is 2/2 complete-and-clean
      against IQ1_M's 2/5, and the full Q2_0 sweep is 221/221 with all three tasks clean. Report:
      `strata-runs-20261007/REPORT.md`.
    - FASTEST PERFECT-SCORING COMBO, computed over every task record
      (`local-llm-lab/all-task-records-20261007.json`, per-task table): exactly TWO configurations
      have ever passed 100% of checks on a full three-task sweep. Strata Q2_0 at budget 12
      (`strata-20261007-v8`: 221/221, events 208 + ledger 157 + paths 196 = 561.4 s wall, effective
      63.0 tok/s) and Swift Bonsai 2 PQ2 (`candidates-20261007-v8`: 221/221, 322 + 469 + 454 =
      1245.5 s wall, effective 45.6 tok/s). So Q2_0 is 2.2x faster on agent time and 2.0x faster
      including the model load per session (630.6 s versus 1257.7 s total), and 1.4x faster per
      token; it also beats the IQ1_M@24 tasks assembled across
      roots (596.0 s, 45.4 tok/s). Caveat: Q2_0's perfect rests on one full sweep plus a second clean
      ledger (v9), and events/paths are single samples; if 99% is acceptable instead of 100%,
      gpt-oss-20b is faster still (218/221 in 176.5 s) and MiniCPM5-2B does 220/221 in 264.3 s.
  - PLANNING PROBE: asked the Q2_0 model what the lab should do next, giving it only facts
    (machine, constraints, measured tables, on-disk inventory, anomalies) and no plan, queue or
    recommendation. Comparison written up in `local-llm-lab/plan-comparison-20261007.md` against a
    baseline I pre-registered BEFORE reading its answer (`my-plan-20261007-pre-registered.txt`).
    - It MATCHED my top priority unprompted: reproducibility first - re-run MiniCPM (its `paths`
      75/75, 75/75, 9/75), re-run Q2_0 at 12 GiB, replicate the other thin-evidence models, all with
      n>=3 in fresh directories. It also asked for owner authorization unprompted, refused
      gpt-oss-120b on fit grounds, and asked for load time to be reported separately from agent time.
    - It MISSED: the Kolibri long-context capability test, the b10883-vs-b11461 engine question, the
      Strata quant curve (IQ2_XS/IQ3_XXS), and any new-model acquisition. Two of those gaps are
      artefacts of my brief (it listed only on-disk models and no acquisition research).
    - It DISAGREED on one item: it proposed exploring the dense 27B at reduced context, whereas I treat
      it as settled. Existing data settles it its way or mine: the uniform benchmark ran that model at
      ctx 8192 and it still decoded at 5.00/4.76 tok/s, so context is not the blocker.
    - It ADDED: an audit of gpt-oss's token frugality (is 1.4k tokens/task real efficiency or an
      accounting artefact?), a why-do-fast-models-fail pass on ling/spark, and a gate-safety sweep
      before ranking.
    - Practical limit on "taking over": three attempts were needed to get an answer at all. Default
      `reasoning_effort: high` produced a 6,761-token think whose page-in rate armed the frozen
      sustained-paging guard (run stopped, root preserved, floors untouched); `reasoning_effort: low`
      with a 4,000-token cap spent the whole budget reasoning and emitted NO visible content; only the
      documented per-request `reasoning_budget_tokens: 2000` produced a plan. It is a model behind an
      API, not an agent - the agency lives in the harness.
  - ITEM 1 OF THE PLAN DONE (rates): 12 repeats in fresh roots plus the historical samples, aggregated
    into task-level distributions (`rates-20261007/aggregate.py`, JSON in
    `local-llm-lab/rates-20261007.json`). Task scores across every root that scored that task:
      - kolibri-1: events 76,76,76 (3/3 full) | ledger 68,69,70 (1/3 full) | paths 75,75,75 (3/3)
        -> 220/221, 219/221 and now 221/221: its third sample is the first perfect sweep.
      - nemotron-3.5-lightning-30b: events 76,76,76 (3/3) | ledger 67,68,68 (0/3) | paths 75,75,75
        (3/3) -> 218/221, 219/221, 219/221. The most stable large configuration measured.
      - gpt-oss-20b: events 75,76,0 (1/3) | ledger 68,65,66 (0/3) | paths 75,75,75 (3/3) -> 218/221,
        216/221 and one 141/221 caused by a single all-or-nothing events collapse.
      - minicpm5-2b: 6 full sweeps 0, 98.6, 99.5, 67.0, 96.8, 96.8 % (median 96.8); paths 4/6 full
        marks with the historic 9/75 outlier, ledger never full (63-69).
      - qwen3-coder-30b: 204/221, 197/221, 202/221 - consistent 89-92 %.
      - swift: 221/221 and 146/146 (two samples, events and ledger full marks both times).
      - strata Q2_0: ledger 70,70,7,70 (3/4 full - CORRECTION: root v15-1 at the same
        12 GiB budget, scored 7/70 in 97.6 s with 241 tokens, the identical early-termination mode the
        Coder pack shows, so the quant improves the completed runs but does NOT remove that failure
        mode); events 76,76,76 (3/3); paths 75,75,75 (3/3, one task per fresh root).
      - strata Coder IQ1_M: ledger 7,70,7,64,70 - bimodal, 2/5 full; events 76 and paths 75.
    CONCLUSION: events and paths are stable for good models; LEDGER is where every model loses points
    (no model but Swift and Strata Q2_0 ever scored 70/70); and each model has ONE characteristic
    failure mode (minicpm paths, gpt-oss events, Strata IQ1_M ledger) rather than general flakiness.
    That is what the "rate over n runs" convention (DECISIONS-AND-CONVENTIONS-20261007.md) is for.
  - TWO HARNESS CAUSES found by the repeats, both fixed and worth remembering:
    (1) the minicpm and kolibri repeat roots were built from a template carrying the STRICT quota
        guard, so their sweeps aborted after `events` on the engine's `quota_unknown` report, while
        the gpt-oss/nemotron templates carry the declared relaxation. Scores are unaffected; only
        sweep continuation is - check which declaration a template carries before mixing it into a
        rate set.
    (2) the Strata repeats tripped the 0.5 GiB free-VRAM floor twice (0.41/0.31, then 0.34/0.30 GiB,
        where the reference run held 0.71) even after the runner declared VRAM_RESERVE_MIB 2000 -
        because the ENGINE reads its run config, and `configure` had not been run in the new roots,
        so the config still said 1500. Roots v13 and v14 are preserved; v15 runs configure first.
  - ITEM 3 DONE - Kolibri-1 LONG CONTEXT, and the publisher's claim reproduces exactly: three planted
    access codes recovered 3/3 at every context tested - 32k (24,758-token prompt), 65k (50,260),
    131k (102,587) and **262k (206,188 tokens)** - on the same 12 GB card, with `--cpu-moe
    --load-mode none`, q8_0 KV and flash attention. Load 24.7-27.7 s at every size; VRAM cost rises
    from 4.5 to 7.3 GiB while free physical stays ~9 GiB, so context costs VRAM, not host RAM. The
    first 128k attempt failed on my probe, not the model: the prompt builder re-tokenized the growing
    text every round (O(n^2)) and timed out; it now tokenizes twice. Report:
    `kolibri-ctx-20261007/REPORT.md`. Implication: our 32k protocol is a choice, not a limit.
  - ITEM 4 DONE - Qwen3.6-35B-A3B (ggml-org revision baec3ebe, Q4_K_M 20.42 GB, plus MTP 1.06 GB and
    DFlash 0.42 GB heads, all sha256-verified) is the best large model here yet: coding screen
    **events 76/76, ledger 68/70, paths 75/75 = 219/221 = 99.1%**, all three tasks clean, 569 s of
    agent time, 38.1 effective tok/s, min free physical 24.26 GiB (Kolibri needs 8-9 GiB of headroom
    for the same accuracy class and runs at 32 tok/s). Uniform bench: load 9.6 s, prefill 1,087/1,147
    tok/s, decode **46.14/46.17 tok/s** plain; and **67.06/62.06 tok/s with its MTP head attached
    (+45% / +34%)** - the first speculative-decoding feature here that changes the picture, against
    +4-13% for the 27B's MTP. Root `candidates-20261007-v24` (plain) and `-v25` (MTP, declared);
    report `staged-qwen36-20261007/REPORT.md`.
  - ITEM 6 SUBSTITUTED, stated rather than silently dropped: the original form (download IQ2_XS 68 GB
    and IQ3_XXS 75.8 GB and compare quants) needs ~113 GB of disk against 129.5 GB free and about two
    hours, and its expected value is bounded because IQ1_M -> Q2_0 already showed a better quant
    reduces but does not remove the ledger failure (it is behavioural). Substituted with the
    resident-budget curve on the pack we already have (Q2_0 at 8 GiB, one task per fresh root), which
    tests the variable that is actually actionable on this box. The IQ2_XS/IQ3_XXS comparison stays
    available if disk and time are granted.
  - ITEM 6 SUBSTITUTE DONE - the resident-budget curve on the Q2_0 pack, one task per fresh root:
    at 12 GiB the ledger reads 70,70,7,70 (3/4) with min free physical 4.95 GiB; at 8 GiB it reads
    70,70,70 (3/3) but **one session sampled 2.990 GiB - below the 3 GiB floor - so the monitor
    tripped and wrote STOP** (the agent had finished, so the 70/70 stands; root v16-1 preserved).
    Events and paths are full at both, and effective rates are comparable (56.6-68.4 versus 61-66).
    COUNTERINTUITIVE RESULT WORTH KEEPING: a LARGER resident budget leaves MORE free RAM here, because
    fewer expert reads means less page-cache pressure from the pack and native files. Recommendation:
    keep 12 GiB; 16 GiB is an owner-decided experiment only (raising it is what tripped the load-time
    floor in v7); do not lower it to 8. The shared engine config was restored to budget 12, reserve
    2000 afterwards.
  - PLAN COMPLETE. All eight pre-registered items are done or explicitly substituted, with evidence:
    see `local-llm-lab/PLAN-EXECUTION-20261007.md` for the item-by-item summary and the five new queue
    items the work created (n=3 MTP-vs-plain arms; rate sets for the three best configurations; a probe
    into the ledger's early-termination behaviour; the tool-call-rescue effect; Qwen3.6 at long context).
  - ARCHITECTURE CHECK of the four models that clear 90% success on the coding protocol, read from
    their own GGUF metadata (`local-llm-lab/arch-check-20261007.json`): MiniCPM5-2B Q8 arch `llama`
    with 0 expert and 126 dense FFN tensors = DENSE; Swift Bonsai 2 PQ2 arch `qwen35` with 0 expert
    and 192 dense FFN tensors = DENSE (ternary-quantized); Gemma 4 26B-A4B arch `gemma4` with 90
    expert tensors and 128 experts / 8 active = MoE; Kolibri-1 78B arch `kolibri1` with 150 expert
    tensors and 384 experts / 6 active + 1 shared = MoE. So two of the four are MoE. CORRECTION:
    Swift Bonsai 2 PQ2 was labelled MoE in the first throughput report - it is not; that report now
    carries the corrected row plus a "kind column verified from GGUF headers" section. Implication:
    among the >=90% group the two fastest (MiniCPM 124 eff / 181 raw, Swift 45 eff / 64 raw) are
    both DENSE and fully GPU-resident, while the two MoE models are slower (Gemma 19-33 eff / 57
    raw, Kolibri 32 eff / 42 raw) but carry far more capacity - MoE plus RAM residency buys scale
    (a 78B model that otherwise would not run), not speed.

- October 7 resume after the RAM install: decision track finished on the 18-window set,
  suite and the two big runs prepared. No gate changed, no app killed, no reboot. Only
  resource action was `wsl --shutdown` (idle Ubuntu, already Stopped, 828 MiB reclaimed;
  free physical 42.35 -> 44.25 GiB). There was nothing else to free: GPU was 1411/12227 MiB
  used, all of it desktop compositing, and no model server was resident.
  - VRAM/RAM audit: 1411 MiB GPU used (mscopilot, LinkedIn, NVIDIA Overlay, webview2,
    explorer, Discord, Chrome, PowerToys, WhatsApp, Killer, Dell tray - all C+G display
    clients), 42.35 GiB free physical, 56 GiB commit free, no listener on 8080/11434/18091,
    no RUNNING.lock anywhere, ollama absent. No hog existed.
  - New root `decisions-20261007-v1` (runner byte-identical to the corrected -v2). Screened
    the three staged models that had never been run on `/v1/systemone`: laya 14/18 (0/4
    caught, 0/14 false alarms, p95 183 ms, p 0.386-0.693), kev0 14/18 (0/4, 0/14, p95
    169 ms, p 0.353-0.573), lev 14/18 (1/4, 1/14, p95 345 ms, p 0.139-0.895 - the only one
    of the three whose probability crosses 0.85). Peak server private 4.32 GiB vs the 6 GiB
    cap; min free physical 39.77 GiB; audit clean, no lock left.
  - Determinism probe (throwaway, `evidence/diagnostics/determinism.py`): lev and laya are
    BIT-IDENTICAL over two full passes of all 18 windows (max |delta p_stuck| 0.0, identical
    threshold crossings). The decision endpoint is deterministic, so a single screen here IS
    a point estimate - unlike the mimo agent harness. That refines the "report a rate over n
    runs" question: it applies to the agent harness, not to `/v1/systemone` scoring.
  - CORRECTION, nimble and the cap: nimble is NOT blocked and the 6 GiB cap is NOT an open
    decision. Kevin authorized an 8.0 GiB worker-private declaration for the GPU systemone
    track on 2026-10-05 and `decisions-20261005-v3` executed it: nimble 15/18, 2/4 stalls
    caught, 1/14 false alarms, p95 596 ms, peak private 6.94 GiB - the best 18-window result
    of all six staged models. The stale wording in RAM-INSTALL-2026-10-07.md Parts 4-5 is
    corrected in place. Conclusion carried forward: 18 archived windows cannot rank these
    models (4 of 6 never cross 0.85 at all); the published suite is the substrate.
  - Published suite DONE on the new platform, root `bespoke-suite-20261007-v1` (runner
    byte-identical to the 2026-10-05 root, inherits the 8.0 GiB v3 declaration). Inputs
    re-proved locally with no network: 13/13 subsets reproduce the committed
    `dataset_sha256` and count, 3,880 records. Results, macro/micro: nimble 75.65/77.11
    (carried), kev4 74.42/75.28 (carried), lev 68.41/71.11 (465 s), kev0 61.21/63.27
    (194 s), laya 58.01/62.04 (136 s). Peaks 4.34/3.02/2.03 GiB private, min free physical
    40.0 GiB, floors untouched, audit clean. By type, `score` is the weak primitive for all
    five (nimble 52.6, kev4 50.4, lev 31.9, kev0 33.0, laya 28.7 macro).
    - Decisive: the suite OVERTURNS the 18-window reading. lev was the only new model whose
      p crossed 0.85 there; on 3,880 labelled records it is 6 macro points behind the 4B kev4
      and 7.2 behind nimble. Nothing local beats kev4/nimble; published Jev 1.13.0 is 76.0.
    - lev's loss is one subset: summeval-consistency 0.194 (28/144 argmax) with mean expected
      score 2.54 against mean target 3.61 and 121 of 144 targets at level 4 - it
      under-predicts the top of the scale. laya has the same failure (31/144, 2.25). On
      helpsteer2 and summeval-relevance lev is the best of the three new models. laya is
      best of all five on civil_comments 0.937 and vitaminc-dev 0.790 yet last overall
      (aegis2 0.436, massive-de-DE 0.400).
  - Strata ledger DONE on the 64 GB platform, two roots, and it changes the conclusion.
    `strata-20261007-v1` (budget 4 -> 24 GiB, ledger wall 720 -> 3600 s, session margin 1800 s;
    the two declared changes, engine config snapshotted before the rewrite) scored 7/70 in
    79 s: exit 0, clean_finish false, 3,617 tokens, empty final message after 3 turns, passing
    cases {2,16,17,21,33,48,62} - the identical set the 32 GB run produced. The byte-identical
    repeat `strata-20261007-v2` scored **70/70, clean and correct**, 289.5 s, 14,171 tokens.
    CORRECTION: the 2026-10-06 "ledger 7/70 is wall-bound" note was wrong twice - run 1 stops
    by itself in 79 s (the 720 s wall was cutting a still-generating session, exit 143), and
    run 2 finishes the whole task in 289.5 s. The real property is non-reproducibility: same
    declaration, 7/70 or 70/70, 1 of 2 runs clean, exactly the MiniCPM-style lesson. Strata
    screens must be reported as a rate over runs.
  - Upgrade effect measured: engine load 16.4 s -> 35.4-36.4 s (bigger resident copy to read),
    decode 6.5-9.6 -> ~46-49 tok/s, so 5-7x faster and the ledger now completes inside its
    wall. Cost: budget 24 is NOT free RAM - min free physical 4.33-5.10 GiB (floor 3), min
    commit 22.05-22.37 GiB (floor 2), min GPU free 0.79-0.87 GiB (floor 0.5), peak hard
    page-ins ~460k/s during load. No guard trip, no STOP, monitor_errors [] in all runs, but
    the margin is thin: a longer task, larger context or heavier KV should start at budget
    16-20 and measure. The earlier "leaves roughly 35 GiB free" expectation is corrected in
    the root README.
  - Gemma 4 26B-A4B DONE, first time it has ever run here. `candidates-20261007-v1` (10.0 GB
    UD-IQ2_M hardlinked, inherited manifest, declared -ngl 24) ran clean through parser, host
    smoke and all three tasks, but produced UNSCORED ZEROS: every task returned
    `abnormal_evaluator_exit 2`. RUNNER TRAP, worth remembering: the candidates runner copies
    the audited relay to `<root>/source/relay_<model>.py` and the relay's `score_artifact`
    executes `source/staged_tasks_20260922.py` from that same directory, so a new root MUST
    carry that module and its siblings; the frozen `manifest.json` cannot catch the omission
    because the relay is generated at run time. Earlier roots had them by luck of copying.
    Re-scoring the preserved artifacts with the same frozen scorer gave events 76/76,
    ledger 66/70, paths 75/75.
  - Re-run with the fix in `candidates-20261007-v2` (the fix: `coding()` now copies the five
    sibling modules next to the relay) is runner-scored: parser and host smoke passed, events
    75/76 (553.8 s, case 15), ledger 69/70 (673.3 s, wall-cut, exit 143, case 19), then the
    sweep aborted on `Quota accounting stop: quota_unknown` because the wall-cut session
    reported no usage - the same accepted outcome the Swift Bonsai run recorded, so `paths`
    did not run under the fixed runner. Envelope: min free physical 28.50-30.95 GiB vs
    2.65-2.94 GiB in v6/v7/v8, min GPU free 1.84 GiB, min commit 39.75 GiB; audit verified 120
    protected files. Across the two runs: events 75-76/76, ledger 66-69/70, paths 75/75, never
    a clean three-task sweep, and the two runs differ in duration and clean-finish just like
    the Strata ledger pair.

- October 7 RAM INSTALLED AND VERIFIED (read-only checks plus one lock-free frozen
  preflight; no inference, no gate change). The box is now 64 GB DDR5-5600 dual
  channel: DIMM1 SK hynix HMCG88AGBUA084N plus DIMM2 Kingston 9905782-147.A00G
  (the ordered KVR56U46BD8-32, 2Rx8 CL46 non-ECC), both 34359738368 bytes, Speed
  and ConfiguredClockSpeed 5600 on both, no 4800/5200 down-bin. 63.46 GiB visible
  (31.46 before on 32 GB, so the same 0.54 GiB reserved). Dual channel proved by
  bandwidth, not a BIOS read: 16-thread memcpy 71.4 GB/s combined traffic (79.7%
  of the 89.6 GB/s peak, past the 44.8 GB/s single-channel ceiling), 8-thread read
  49.7 GB/s; BIOS "Memory Channel Mode = Dual" was NOT read (no BIOS access from
  Windows). No memory-corrected errors; the two boot WHEA-Logger ID 17 warnings are
  the RTX 5070 PCIe link, identical to the pairs on Oct 2/4/6, and Kernel-Power 41
  / EventLog 6008 records the install-time power removal at 01:51:32. Frozen
  preflight `decisions-20261005-v1/run.py preflight` passed read-only (creates no
  lock; the lock is written inside screen()): physical_available 44.14 GiB vs the
  9 GiB gate, commit headroom 56.89 vs 8, GPU free 10.60 vs 7.5, no listener on
  8080/11434, ollama absent. Platform change 32 -> 64 GB recorded; ALL gates
  unchanged (9/8/7.5 GiB, 3/2/0.5 floors, 6 GiB worker cap), .wslconfig still
  memory=8GB. Full evidence: RAM-VERIFY-2026-10-07.md. Still open: BitLocker status
  never confirmed (no recovery prompt on the post-install boot is evidence it was
  off or suspended), the real-load-test run and mdsched.exe reboot are Kevin's
  call, and the 6 GiB cap plus rate-over-n-runs reporting decisions are untouched.
  Nothing queued was started; the resume order is RAM-INSTALL-2026-10-07.md Part 4.

- October 7 RAM-install handoff and a Strata probe correction (no lab inference;
  a few read-only probe requests to the already-loaded Strata service). Read
  local-llm-lab/RAM-INSTALL-2026-10-07.md before shutting the PC down: it is the
  pre-shutdown checklist, the install steps, the post-boot verification and the
  resume queue. Live state: 32 GB still (DIMM1 only), no RUNNING.lock anywhere,
  no benchmark running, and no startup entry for Strata or llama.cpp (only
  Ollama), so the detached Strata service dies with the machine and nothing
  relaunches it. BitLocker still undetermined without elevation: check it before
  opening the case. CORRECTION: the Strata endpoint DOES honour per-request
  sampling - an earlier probe compared `choices[0].message.content` alone, but
  this reasoning model puts every token in `reasoning_content` at low
  max_tokens, so all cases compared the empty string; re-probing the trace gives
  6/6 distinct outputs. See staged-strata-20261005/SAMPLING-PROBE-NOTES.md. Two
  behaviours recorded: temperature 0 is not seed-stable on this engine, and a
  trivial prompt at 200 tokens still ends `finish_reason=length` with no visible
  content. Runner fix: decisions-20261005-v1 preflight now refuses to start while
  another engine is resident (it correctly caught strata.exe and listen:8080).
  Delta since Oct 5: llama.cpp b11461 (our staged build is b11429), Strata
  v0.1.40 / v0.1.40.1 (Windows RAM-budget and large-page-arena fixes; NVIDIA
  decode within about 3% of 0.1.39, so it does not fix the disk-bound ledger),
  OpenAI's hosted Decisions API with `llm-openai-decisions`, Ollaya, vLLM's
  2026-10-05 serving release, Kolibri-1 (78.1B MoE, Apache-2.0). Pending Kevin's
  decisions: the 6 GiB worker-private cap that blocked nimble, and reporting
  screens as a rate over n runs. No gate changed, no promotion.

- October 6 tooling: agent-skills adopted for dev/UX work, no inference. Read
  local-llm-lab/AGENT-SKILLS-2026-10-06.md. Vendored addyosmani/agent-skills
  (MIT, 25 skills) at commit 1401c8b8 under C:/Users/kevin/.omp/vendor, plus a
  lab-authored skill C:/Users/kevin/.omp/skills/lab-evidence-discipline; both
  registered via skills.customDirectories, 31 skills discovered. Measured
  screens are UNAFFECTED: mimo-harness already launches the harness with
  --no-extensions --no-skills from its own pinned omp.exe (v18.3.1), so no
  frozen evidence is invalidated. The PATH omp is a different binary (18.6.1);
  never quote one version for the other. Outstanding proposal, needs a decision
  and a new root: report scored screens as a rate over n runs against an
  explicit floor instead of a single run.

- October 5 news scan plus decision-track staging (no inference). Read
  local-llm-lab/NEWS-2026-10-05.md and STAGING-2026-10-05.md. Decision models
  reached mainline: llama.cpp v0.6.0 (build b11429) and Ollama 0.35.0 both serve
  the TypeSafe/Jev /v1/systemone API, and ggml-org publishes GGUFs (julia-1, laya,
  kev 0.8B/4B/9B, lev, nimble, clef, openjev). Staged and sha256-verified:
  llama.cpp b11429 Windows CUDA 13.4 runtime plus julia-1, laya, kev0 (Q8_0) and
  kev4, lev, nimble (Q4_K_M) under ai_bench/staged-decisions-20261005. New runner
  root ai_bench/decisions-20261005-v1 reuses the frozen 18-window inputs/labels
  and the 0.85 threshold / 3 s warm-p95 gate; offline mock self-test passed 18/18,
  4/4 stalls caught, 0 false alarms. Strata engine re-pinned v0.1.27 -> v0.1.39
  (api now OpenAI + Anthropic + Responses). No model loaded, no scored run, no
  app closed, gates unchanged: still HOLDING for the RAM module. Deferred (needs
  app closure): live screens, because the decision preflight fails at 6.73 GiB
  free vs the 9 GiB gate. Plan once RAM frees: run.py preflight, then screen
  julia-1, kev4, nimble one at a time, then audit, then evaluate the best on
  Bespoke's published 3,880-decision suite. Do not run inference before that.

- October 5 live decision screen ran (root ai_bench/decisions-20261005-v2; read its
  REPORT.md and RESUME.md). Gates were already satisfied at session start (12.72 GiB
  free physical vs the 9 GiB gate, commit 23.41 GiB, GPU free 9.91 GiB), so no app was
  closed and no reboot was used. julia-1: 11/18, 1/4 stalls caught, 4/14 false alarms,
  warm p95 638 ms, latency gate PASS. kev4 at `-np 1 -b 512 -ub 512`: 14/18, 0/4 caught,
  0/14 false alarms, warm p95 430 ms, PASS; it never crosses 0.85 (p 0.344-0.546).
  nimble is resource-stopped by the frozen 6 GiB worker-private cap: its floor is
  6.94 GiB at the minimum batch and `--no-warmup` does not move it, while every system
  floor passes (7.20 GiB free RAM vs 3, commit 17.38 GiB vs 2, GPU free 4.11 GiB vs
  0.5). The decision/embedding path needs an explicit batch (the default 512 rejects
  every frozen window) and the `state` encoding is a declared variable. v1 is preserved
  because its first live run died on two runner bugs. No gate changed, no promotion.
  Pending Kevin's decision: keep 6 GiB and end the track, or amend the cap for the GPU
  decision-server track in a NEW root and then screen nimble plus the Bespoke suite.

- October 6 published decision suite (Bespoke, 3,880 human-labelled records, 13 subsets) run
  through llama.cpp /v1/systemone. Read ai_bench/bespoke-suite-20261005-v1/REPORT.md. The
  subsets were rebuilt locally and every rebuilt payload reproduces the committed
  dataset_sha256 and id list byte-for-byte (13/13). kev4 (4B Q4_K_M) macro 74.4 / micro 75.3,
  wall 368 s; nimble (Bespoke-Nimble-9B-v3 Q4_K_M) macro 75.7 / micro 77.1, wall 622 s.
  Published references: nimble-9B BF16 74.8 / 75.9, Jev 1.13.0 76.0 / 77.3, so the local GGUF
  nimble matches the published BF16 run and is at Jev parity, and the 4B model is 1.2 macro
  points behind. Our serving path is not the repo's PyTorch scorer, so per-subset comparisons
  against the published table are indicative (civil_comments +20 points, unexplained). Score
  is the weak primitive for both models. Strata: engine re-pinned to v0.1.39 (main == tag
  6f32ec07), installed from the staged Coder pack and RUN. Read ai_bench/strata-20261005-v1/
  REPORT.md and FLAGS.md. Flags were chosen from the pinned tree plus the two recent videos
  that have captions (`--family coder --model IQ1_M --context 32768 --vision no --low-ram on
  --kv int8 --draft-vocab en`, then `--calibrate`: 19.5 -> 22.5 tok/s measured). The blocker
  was the low-RAM variant, not the engine: `--resident-experts`, plain `--mmap-experts` and
  `--resident-budget-gib 20` each drove free physical to 1.92-2.77 GiB against the 3 GiB floor,
  and a verified minimal-startup reboot (free 15.14 -> 18.19 GiB, GPU used 1313 -> 721 MiB) was
  absorbed by the engine's file cache. `--resident-budget-gib 4` + `STRATA_LOOKAHEAD=0` holds
  9.6-10.5 GiB free; no floor or metric changed. OMP screens at the usual 720 s wall: events
  76/76 correct, paths 75/75 correct, ledger 7/70 wall-bound (decode 6.5-9.6 tok/s on a 12 GB
  card, prompts ~9.4-10.4K tokens read at ~550-670 tok/s). `quota_unknown` on every run. The
  minimal-startup suppression was restored the same day (2026-10-06 13:13 UTC, state
  `restored`, verified, zero failures, startup shortcuts and Run values back).

- September 30 RAM upgrade decision and purchase (module ordered, not
  installed). Read C:/Users/kevin/local-llm-lab/RAM-UPGRADE-2026-09-30.md.
  The blocking constraint was confirmed as host RAM, not VRAM: Gemma 4 26B-A4B
  UD-IQ2_M at 32k bottomed 2.65-2.94 GiB against the 3 GiB floor in v6/v7/v8
  (about 14.5 GiB resident); MiMo larger-output ledger stopped at the RAM guard
  2.94 GiB; Strata original builds need about 26.6-43.8 GiB host RAM. Decision:
  upgrade rather than replace (used parity replacement is about $1,220-1,420,
  and 128 GB is $1,464 used / $1,400-1,900 new against a $1,000 budget).
  Ordered a used Kingston KVR56U46BD8-32, 32 GB (1 x 32 GB) DDR5-5600 2Rx8
  CL46 non-ECC UDIMM, eBay item 800722063307, $379.99 free shipping, returns
  through 2026-11-04. Correct spec for this board: DDR5 UDIMM non-ECC only,
  2 slots, DIMM2 empty, firmware max 64 GB. Install into DIMM2 for
  dual channel (about 44.8 to about 89.6 GB/s); verify two 32 GB modules at
  5600, 64 GB visible, BIOS Memory Channel Mode = Dual, and watch for a
  4800/5200 down-bin. Check/suspend BitLocker before opening the case. After
  install: record the 32 -> 64 GB platform change, keep ALL gates unchanged
  (9/8/7.5 GiB initial, 3/2/0.5 GiB floors, 6 GiB worker cap), keep
  .wslconfig memory=8GB, preserve the RAM-guard-stopped evidence as
  constrained-platform evidence, and use a NEW root for any re-run. No
  inference was run during the RAM research session.

- September 30 Strata engine reviewed and staged, nothing installed or run. Read
  C:/Users/kevin/local-llm-lab/STRATA-REVIEW-2026-09-30.md and
  C:/Users/kevin/ai_bench/queue-20260930-strata/. The engine (github.com/Niko1221/Strata,
  MIT, cloned at commit a79080535d1b2a71a3419a0d97d8e7dca194b0f1) serves
  Qwen3.8-Flash-Next by splitting it across GPU, RAM and SSD. Its thesis that the
  12 GB card is not the limit but system RAM is matches our own Gemma 4 26B-A4B
  measurement in candidates-20260929-v8. Original builds need 37-55 GB resident
  and stay out of reach here; the Coder pack (ISTA-DASLab GSQ-RCO IQ1_M, revision
  5348543e0147355ac9cbcb031184a3546350988e, per-file sha256 in staged.json) is
  documented to run on 32 GB with low-RAM mode mapping experts from disk, which
  revises the Strata exclusion previously recorded in BONSAI-REVIEW.md (dated
  UPDATE added there). Two things to remember: on a 12 GB card low-RAM mode is
  disk-bound so the open question is correctness and start-up, not speed; and
  Strata is an external server, so a new runner revision is needed that skips the
  llama-server launch and points the relay at its endpoint. The video behind this
  ("6x Faster Than llama.cpp") is marketing arithmetic: its 6x compares
  llama.cpp's 15 t/s on one build against 93 t/s on the fastest build, while the
  engine's own table puts the comparable 3-bit build at 53-62 t/s.

- September 30 12 GB addendum ran with no reboot. Read
  C:/Users/kevin/ai_bench/candidates-20260929-v8/REPORT.md. Swift Bonsai 2 PQ2
  (sha256 5912bb73...d5633d5) on the Prism runtime prism-b10743-adfffbe
  (win x64 cuda 13.3, zip sha256 c4f937e2...24c7bb plus the cudart bundle):
  events 76/76 clean and correct, ledger 70/70 correct but the run stopped on
  quota_unknown, which Budget.account sets when a response carries no
  completion_tokens, an engine usage-reporting gap rather than a model problem;
  paths therefore did not run. Best local result in the series so far.
  Gemma 4 26B-A4B UD-IQ2_M (sha256 3fe245f4...6b3c3a) was resource-stopped three
  times: v6 at -ngl 27 (22 s, events 2/76), v7 at -ngl 24 (104 s, 75/76), v8 at
  -ngl 24 with WSL down and stale sessions ended (235 s, 75/76). Deeper offload
  fixed VRAM (free 0.96 -> 1.92 GiB against a 1 GiB floor) but host RAM bottoms at
  about 2.7 GiB against a 3 GiB floor because the model consumes about 14.5 GiB
  regardless of offload. Non-reboot levers are exhausted for it: tray GPU apps
  closed, WSL shut down, two completed harness sessions ended, deeper offload. It
  needs the deferred minimal boot or a smaller declared configuration.
  Traps worth remembering: a resource stop leaves STOP in the root and blocks any
  further run there, and a failed attempt leaves source/relay_<model>.py that the
  next attempt asserts absent.

- September 30 follow-up roots v4 and v5. Read
  C:/Users/kevin/ai_bench/candidates-20260929-v5/REPORT.md. Caps were decided
  from measurement: decision input cap 2048 -> 4096 (gliner tokenizer needs 2555,
  2637 with schema; julia 1835; jeff 1951, so jeff/julia results are unaffected)
  and session output quota 16000 -> 24000. gliner then got a real verdict: 18/18
  windows, 0/4 stalls caught, 0/14 false alarms, p95 27.56 s, which fails the 3 s
  latency gate. The v4 quota change was INERT because mimo-harness constructs
  base.Budget(quota=16000, cap=12288) explicitly; v5 overrides the constructor and
  proves it (ledger used 17953 tokens, no quota stop). v5 added ling: Ling-3.0-tiny
  Q6_K, 6839076160 bytes, sha256 cb58a01e...73fc9b8 matching the pinned revision's
  LFS oid; bailingmoe3 loads in stock llama.cpp b10883; parser and host controls
  pass; events 2/76, ledger 29/70, paths 9/75; no promotion.
  Critical methodology note: MiniCPM5-2B paths scored 75/75, 75/75, 9/75 across
  v3, v4 and v5 under identical declared model, quant, context, wall and seed, and
  model selection is confirmed by the pinned enabledModels entry. The agent path is
  not reproducible run to run, so single-run scores on this harness are NOT point
  estimates and repeat runs are required before drawing model conclusions.
  Not started: the Gemma 4 26B-A4B item (needs the turboquant fork build) and
  Swift Bonsai 2 PQ2 (needs Prism b10743).

- September 29-30 candidate screen COMPLETE. Read
  C:/Users/kevin/ai_bench/candidates-20260929-v3/REPORT.md. Decision models, 18
  archived windows, frozen 0.85 threshold, 3 s warm p95 gate: jeff 18/18 but
  p95 6.27 s (FAIL), 0/4 stalls caught, 0/14 false alarms; julia 18/18, p95
  0.82 s (PASS) but 0/4 caught with 3/14 false alarms; gliner no verdict, its
  tokenizer exceeded the frozen 2048-token cap on natural-4 (2443 tokens).
  Coding, external scorer, 32k context, 720 s wall: MiniCPM5-2B Q8 events 76/76
  (quota_exhausted, not clean), ledger 67/70 clean, paths 75/75 clean, so 1/3
  correct-and-clean; Spark-X2.5-4B 2/76, 7/70, 9/75, 0/3. Both passed
  parser_passed and host_passed, and inputs_unchanged held for all runs. No
  promotion and no threshold tuning.
  Roots: v1 stopped on the resource guard (vmmemWSL held 8.31 GiB; worker peak
  4.81 GiB, under its 6 GiB cap); v2 ran the decision items and produced INVALID
  coding zeros because the root lacked source/staged_tasks_20260922.py, so the
  scorer never ran (unscored, not failed); v3 is the corrected root that graded
  the coding items. Fix applied outside the roots: .wslconfig memory=8GB, backup
  at ai_bench/wsl-cap-20260929/. No gate was lowered. Audit passed: 120 protected
  files, no run lock, no resident model. Rule consolidation: 25 to 25, 137
  prefixes, 142 checks, exact equivalence, nothing installed.

- September 29 12 GB model research note: read RESEARCH-2026-09-29.md.
  Covers Ling-3.0-tiny (fits, mainline bailingmoe3 support), Gemma 4 26B-A4B
  at UD-IQ2_M with turbo3 KV from a fork (engine experiment), Swift Bonsai 2
  PQ2 on the changed Prism runtime, and the arithmetic showing
  Qwen3.8-Flash-Next and Qwen3.8-27B Q4 do not fit 12 GB. A three-item staged
  addendum with pinned revisions is at ai_bench/queue-20260929-v2
  (staged.json, RESUME.md): staged, not run, nothing downloaded. The v1
  candidate queue at candidates-20260929-v1 keeps priority and remains
  frozen and awaiting ready plus a passing preflight.

- September 29 regular OMP installed on user PATH at ~/.local/bin/omp.exe,
  official 18.3.1. Default native deepseek/deepseek-flash, high thinking,
  existing persistent key; normal full harness. Global OMP AGENTS points to
  local-llm-lab/CONTINUE-HERE.md (tracked), the current lab handoff index.
  Fresh hosted smoke verified automatic notes, native model, read and approved
  nvidia-smi, clean Windows Job cleanup. 57 compatible prior approvals mapped
  to 114 Bash patterns, 127 matching checks passed. Historical complex
  PowerShell entries retained in migration audit, not broadened. Setup records
  under ai_bench/omp-setup-20260929. Candidate testing remains pending ready.

- September 29 candidate screen prepared, inference pending available RAM.
  Read C:/Users/kevin/ai_bench/candidates-20260929-v1/RESUME.md and
  BONSAI-REVIEW.md. Official Bonsai PQ2 unchanged; runtime and Swift changed.
  Jeff v1.1, Julia, GLiNER, MiniCPM5 Q8 and Spark Q8 pinned/downloaded;
  isolated dependencies and monitored runner ready, 120 files frozen.
  Preflight stopped at 7.26/7.35 GiB available RAM below original 9 GiB gate.
  User will close unused apps and reply ready; wait for that message, then
  recheck resources and proceed serially. No inference, apps closed, reboot
  or startup changes. No second agent or relaxed resource guards.

- September 28-29 MiMo larger-output/context retest finished. Read
  C:/Users/kevin/ai_bench/mimo-output-20260928-v1/SUMMARY.md. User authorized
  49,152 response/64,000 session tokens, with declared context increase to
  65,536; wall 720s unchanged. Ledger/Pi 0.87.1: 68/70, 699.1s, RAM guard
  at 2.94 GiB, >=52,890 tokens. Paths/Pi 0.86.1: 9/75, 628.1s, response cap,
  repeated reasoning sentence 3,043 times, starter unchanged. Neither clean.
  v1 stopped and preserved; v2 ran only unstarted paths after RAM recovered
  and unchanged preflight passed. Events not repeated. 40 protected hashes
  and 18 absent owned identities verified; models/ports/locks cleaned up.
  No reboot/startup changes/apps closed. No promotion or causal output-only
  claim. Next option: controlled reasoning/repetition handling, not more
  output alone. Rules 28 to 25, 132 prefixes, 137 checks, exact-equivalent.
  The timeout-only follow-up below is historical and has now been executed.

- September 28 local MiMo timeout-only retest completed and cleaned up. Read
  C:/Users/kevin/ai_bench/mimo-timeout-20260928-v1/REPORT.md. Wall 180 to 720s;
  same model/runtime/template/harnesses, 12,288 per-response and 16,000 session
  output caps. Pi 0.87.1 ledger 7/70, reasoning hit response cap at 146.1s;
  Pi 0.86.1 paths 75/75, session quota at 195.6s; OMP events 76/76 clean at
  110.9s. 1/3 correct-and-clean, 2/3 correct artifacts, zero 720s timeouts.
  Events finished below old deadline, so no causal timeout benefit established.
  35 hashes/configuration equality and 24 owned process identities verified;
  models unloaded, ports/locks cleared. No apps closed/reboot/startup changes.
  Next option is separately controlled output-cap increase; not run/authorized
  by the timeout-only request. Preserve all original and new evidence.

- September 28 hosted DeepSeek V4.1 Flash screen completed with OMP 18.3.1.
  Read C:/Users/kevin/ai_bench/deepseek-flash-20260928-v1/REPORT.md.
  Events 76/76 in 50.9s; corrected ledger 70/70 in 50.1s; paths 75/75 in
  33.1s, all three clean. Four coding sessions actually ran: original ledger
  also passed 70/70 but the shared request-byte cap interrupted finalization.
  v2 gives ledger/paths independent byte caps; originals preserved, no pooling.
  Hosted deepseek-flash identified by authenticated catalog as V4.1 Flash;
  explicit high thinking and exact reasoning roundtrip verified. Not a local
  placement or model-only comparison. 33 protected hashes, five cleanups and
  22 sampled process identities verified. No apps closed or models loaded.
  Rules consolidated 29 to 25, 128 prefixes preserved, 133 checks passed.

- September 28 new-harness screen complete: read
  C:/Users/kevin/ai_bench/new-harnesses-20260928-v1/REPORT.md.
  Six serial MiMo Q4 sessions; Goose 1.52.0 correct-and-clean 1/3
  (events 76/76, 42.1s), mini-SWE-agent 2.4.6 0/3. Isolated installs,
  explicit server reasoning on, unchanged resource gates, no promotion.
  v1 stopped after a known deadline cutoff; v2 ran only five unstarted
  sessions. Missing final usage remains a lower-bound token count.
  All protected inputs/frozen source snapshots and cleanup verified;
  no models/locks remain, no reboot/startup changes. Next: fresh-task
  server-thinking control, and separately mini's native text-command mode.
  Prior September 26 Pi/OMP labels do NOT establish an on/off comparison;
  read mimo-overnight-20260926-v1/THINKING-AUDIT.md under ai_bench.
  Approval rules consolidated 39 to 25 with 129 checks, exact-equivalent.

- September 25 Pi loop logger completed: read
  PI-LOOP-LOGGER-RESULTS-2026-09-25.md and
  C:/Users/kevin/ai_bench/pi-loop-logger-20260925-v1/REPORT.md.
  Opt-in, no judge calls/interventions, never installed globally. Nine checks
  and native Pi preservation of 18 calls/results passed. Three fresh serial
  coding sessions, 95 calls; labels frozen before reading flags. Exact-match
  rule missed one semantic loop (40 calls; 7 uncertain excluded), with one
  false alarm among 48 negative calls. Mean instrumented handler 0.050ms.
  Live categories exactly match replay. Events passed correctness; ledger
  timed out; paths finished but failed external correctness. v1 preflight
  stopped on a transient server before second inference; preserved evidence.
  v2 continuation ran only unstarted events/paths with unchanged observer and
  bounded settle wait. All 100 sampled owned identities absent; port/locks
  cleared, memory gates held, no reboot/startup changes. No promotion.
  Next candidate: operation similarity and progress tracking, with fresh
  validation; do not tune on these labels and claim independent validation.

- September 25 local decision follow-up completed: read
  LOCAL-DECISION-FOLLOWUP-2026-09-25.md and
  C:/Users/kevin/ai_bench/local-decisions-followup-20260925-v1/REPORT.md.
  Stuck-only OpenJev preserves all 46 synthetic probabilities exactly;
  paired median 4.04s to 3.03s, warm p95 3.34s fails the fixed 3s gate.
  On 18 real archived windows (single-reviewer labels frozen before scoring),
  OpenJev at 0.85 catches 0/4 stalls, false alarms 0/14; median 11.26s.
  Deterministic identical-failure/no-successful-mutation rule catches 1/4,
  false alarms 0/14; six checks pass. Successful-output loops outside scope.
  Compact representation and correlated small sample limit interpretation.
  Neither installed or promoted. All models unloaded, ten owned identities
  absent, port and lock cleared; gates unchanged. No reboot/startup changes.
  Next: cheap observation-only logging and independently labeled new sessions;
  do not tune on these evaluation labels and call the result validation.

- September 25 local decision trial completed: read
  LOCAL-DECISION-RESULTS-2026-09-25.md and
  C:/Users/kevin/ai_bench/local-decisions-20260925-v1/REPORT.md.
  CPU float32, four threads; 46 synthetic cases per model (6 diagnostic,
  20 development, 20 evaluation). Laya multilingual: unusably high stuck
  probabilities, disabled threshold, evaluation 10/20. OpenJev 0.8B v5:
  threshold 0.85, evaluation 18/20 with no false alarms but two missed
  failing-test loops; original diagnostic only 4/6. Median latency 4.15s
  exceeds the 3s gate. Neither promoted; no coding-model session was run.
  Audit fixed Windows venv launcher-only memory measurement to the full
  owned process tree; originals preserved, all cases replayed as monitored-v2.
  Peak private memory 2.38/4.52 GiB. All 92 replay probabilities exactly
  match originals; 184 requests total are not 184 independent cases.
  Laya tokenizer config migration verified against pinned upstream file.
  Hashes, 30 owned process identities absent, lock removal, and port closure
  verified. Native Pi test preserves nine calls/results; local hook opt-in,
  never globally installed. No reboot, startup changes, or relaxed gates.
  Next: separate OpenJev stuck-only latency control and fresh natural traces;
  do not retune on these evaluation labels and call it independent validation.

- September 24 key-free Jev alternatives researched: read
  JEV-LOCAL-ALTERNATIVES-2026-09-24.md. Seven ungated model repositories and
  four GitHub identities pinned; 23 code/config/report files archived in
  ai_bench/jev-research-20260924/alternatives. No installs, weights, or inference.
  Recommend isolated CPU Laya first, then AlexWortega OpenJev 0.8B comparison.
  Laya HTTP does not forward max_len; avoid silent history truncation and
  all-checkpoint preloading. NanoJev serving requires CUDA and stores FP32
  parameters even under bf16 autocast. OpenJudgement requires its wrapper
  and /v1/judgments; 8.455 GiB stored weights. OpenJev names are ambiguous.
  Existing hosted observer remains unchanged; local provider adapter is not
  implemented. Keep resource gates and serial inference; no reboot.

- September 24 Jev observer prepared and verified: read
  JEV-OBSERVER-RESULTS-2026-09-24.md. Isolated adapter at
  C:/Users/kevin/ai_bench/jev-pi-observer-20260924-v1 targets Pi 0.86.1,
  pins jev-1.13.0, logs only, defaults to network disabled. Eleven offline
  checks and native Pi loader/event smoke passed with mocked transport.
  Live six-case synthetic replay is pending TYPESAFE_API_KEY availability;
  actual Windows process/user environments were checked and had no key.
  No global installation, live API call, local inference, or reboot occurred.
  Use run.ps1's bounded actions; keep serial inference and A3B memory gates.

- September 24 deeper Jev compatibility review: read
  JEV-HARNESS-COMPATIBILITY-2026-09-24.md. Verified Windows Claude 2.1.266,
  OpenCode 1.17.15, Codex CLI 0.156.1 (hooks stable true; plugin_hooks removed).
  pi-local still selects 0.85.1; 0.86.1 is separate. Some Jev extensions ignore
  PI_CODING_AGENT_DIR. MoonTory/pi-jev-harness has loop-only logging mode, but
  needs isolated config/log paths and model pinning before our proposed trial.
  Claude replacement compaction targets gated function hooks at 2.1.274/278;
  OpenCode compactor validated against 2.0.7. No installations or inference.

- September 24 Jev research completed: JEV-RESEARCH-2026-09-24.md covers
  13 repositories and transcript material from nine videos. Eight repos pinned;
  15 implementation/package/report files inspected, no extensions installed or
  API/inference calls. Prefer evaluating a small existing Pi decision adapter
  on labeled replays before automatic routing or pruning. Static findings:
  iefnaf router colon parsing conflicts with Ollama model tags; jev-code score
  description exceeds current API limits. Latest Codex compaction audit proves
  integration, not efficacy. Preserve serial inference and memory guards.

- September 24 post-reboot stock A3B screen finished. Read
  C:/Users/kevin/ai_bench/a3b-offload-20260924-v1/REPORT.md and status.json.
  Six configurations completed; two loads stopped at unchanged memory guards;
  210 stored-evidence checks passed. No model server or benchmark lock remains.
  Baseline candidate: Qwen3-Coder, 32 CPU expert layers, 8 threads, context 8192,
  --load-mode none: 33.90/32.72 tok/s short/long raw continuation. This is not
  coding-quality validation or dynamic expert caching. All-CPU-experts loading
  stopped on the sustained paging guard. More threads gave mixed differences.
  Startup restoration succeeded on the authorized retry at 22:23 UTC. The
  administrator audit passed with no failures; see minimal-boot/boot-status.json
  and restore-verification.json. Original startup backup is preserved.
  No additional reboot occurred; do not reboot again or launch concurrent inference.
  Latest rule consolidation: 28 to 24, exact-equivalent, 114 checks passed.
  The following September 24 pre-reboot notes are historical, not live state.

- September 24 reboot continuation: user authorized a reversible minimal-startup
  reboot and automatic continuation of A3B work, plus exact-equivalent approval
  consolidation. FIRST read C:/Users/kevin/ai_bench/a3b-offload-20260924-v1/
  minimal-boot/RESUME.md and boot-status.json. One-time logon helper resumes
  session 01a0d0bf-e99f-70d3-aa5f-bc57f9bf7271 interactively. Do not reboot again.
  Restore temporary startup settings after the experiment session. Ollama
  autostart is suppressed, so verify process absence before adapting preflight
  to an unavailable Ollama endpoint. No inference has run yet. Use fixed helper
  script approval prefixes; do not accumulate arbitrary PowerShell payloads.
  Full setup applied: 17 services, 23 tasks, 13 Run values, 2 shortcuts and
  2 packaged app startups suppressed. Protected CoworkVMService is preserved.
  Inspect boot-status.json and verification.json for completion. No reboot is
  allowed until state is applied and verification has no failures. A one-time
  post-logon terminal continuation is registered; original settings are backed up.
  Core and accessible startup verification passed; 5 administrator-only optional
  task states are explicitly unverified after a canceled elevated read check.
  Administrator Apply had disabled them successfully. Restart guard validated;
  check reboot-requested.txt and actual LastBootUpTime before any further action.
  Approval consolidation IS installed: 37 rules to 24, 111 checks passed.

- September 24 current task: A3B-family expert-offloading research and resource
  preflight. New scope: A3B-OFFLOAD-RESEARCH-2026-09-24.md,
  A3B-OFFLOAD-PLAN-2026-09-24.md, benchmarks/a3b_preflight_20260924.py,
  and ai_bench/a3b-offload-20260924-v1. User authorized normal closure of unused
  applications for RAM headroom; preserve the active assistant and unsaved work.
  GoProverbs 10-feature weight sweep is authorized but queued after this work.
  Do not start a competing inference workload; inspect the new status first.
  Research/plan saved; isolated b10883 CUDA 13.3 installed with official archive
  SHA256 checks and RTX 5070 detection. Preflight-03: 4.80 GiB free physical,
  11.38 GiB commit, 9.75 GiB VRAM; no eligible placement and no inference run.
  Preferred 36-layer CPU expert placement needs about 16.17 GiB free RAM/commit
  and 8.37 GiB VRAM. Normal app closure found no eligible windows. Three
  resource/parser regression tests pass. Current qwen3:30b-a3b is Thinking-2507.

- September23 small-search verification completed. Read
  goproverbs/docs/NEURAL-VERIFY-RESULTS-2026-09-23.md.4/8/16 visits fit timing;
  16 selected.40 development cases had positive pooled reference gains, but the
  combined role failed its fixed nonnegative512-visit criterion. Validation40
  cases remain unqueried; no fresh games or default change.98 tests pass; hashes,
  gates and cleanup verified. No inference active. Do not tune this failed
  treatment or reclassify its neural-only subgroup as validated.

- September23 disagreement review completed79 cases at128/512 visits. Read
  goproverbs/docs/NEURAL-LED-DISAGREEMENT-RESULTS-2026-09-23.md. The fixed
  policy-protection candidate failed its development/validation gates; playing
  controller unchanged, no fresh matches launched.89 tests pass. All inference
  cleaned up. Do not tune thresholds on these labels and claim validation.

- User preference: after generating user-facing files, open them in their
  default Windows application using the file association. Do this as part of
  delivery rather than only providing a link. Applies to Markdown reports too.
  2026-09-29: .md/.markdown open in the native Markdown Viewer
  (winget id 0x4D44.mdmdview 1.16.0, Rust plus egui, one process, about 160 MiB)
  rather than an editor or a browser; Electron-based mdview was rejected as a
  second Chromium. Fallback is ai_bench/md-to-html.py plus the default browser;
  -Viewer association restores the Windows file association.
  Use the approved document-only helper for new files:
  `powershell.exe -NoProfile -File C:\Users\kevin\ai_bench\Open-Document.ps1 -FilePath C:\absolute\path\report.md`.
  Invoke this command directly, without an additional PowerShell command wrapper.
  Do not use raw Start-Process for new document paths: its approvals only cover
  specific historical targets. The helper validates document types and rejects
  executables/scripts. If it rejects a target, inspect the reason; do not bypass
  its checks. See ai_bench/codex-rules-cleanup-20260923/REPORT.md under the user home.

- September23 pass-agreement follow-up is complete and cleaned up. Read
  goproverbs/docs/NEURAL-LED-PASS-RESULTS-2026-09-23.md and pass-v1/status.json.
  Rule implemented;85 Python tests,45 live controls and5 endgame replays pass.
  All80 fresh games finished:neural-policy20/40, combined-neural21/40, neither
  establishes superiority. Zero overruns/fallbacks,31 agreements counted
  separately. No inference active; larger confirmation/default promotion held.
  The stopped-screen/pass-rule-proposed notes below are historical.

- September23 neural-led screens are stopped and cleaned up. Read
  goproverbs/docs/NEURAL-LED-SCREEN-RESULTS-2026-09-23.md before more Go inference.
  Neural-policy completed20pairs24/40, inconclusive. Combined timing was fixed
  with full-history-preserving container copies, but revised screen-v3 stopped
  on722-move nontermination after2 complete pairs (2/4). No active run. An endgame
  pass-policy change is proposed but not implemented; don't resume frozen runs
  or count the unfinished game as a loss. All80 Python tests passed.

- September 23 completion comparison is finished and cleaned up: read FOLLOWUP-RESULTS-2026-09-23.md and C:/Users/kevin/ai_bench/completion-20260923-v1/status.json. New prompt: 6/6 correct and clean; baseline 4/6 correct, 1/6 clean. Staged smoke 3/4 clean, so 30-run staging remains held. CPU reruns are prepared at C:/Users/kevin/ai_bench/cpu-headroom-20260923-v1 but held for 14 GiB physical / 10 GiB commit headroom. Check status/locks and live resources before any inference. User is freeing memory. Read both September 23 protocols; preserve frozen source/results. Go gate remains held; 9 Python and 14 focused WSL regressions passed.

- Overnight September 22 follow-up: inspect C:/Users/kevin/ai_bench/overnight-followup-20260922-v3/status.json and RUNNING.lock before any inference. The user authorized a serial, eight-hour queue for a repeat-call guard ablation, conditional guarded staging, and separately labeled 600-second CPU packing controls. Frozen source is under that directory; do not edit it or launch competing models. REPORT.md updates while it runs. A STOP file in that directory requests cancellation. The first preparation failed cleanup validation and was never launched; v2 was stopped and preserved after revealing a scorer/lifecycle bookkeeping bug. The validated replacement v3 separates correctness from cleanup status. Read OVERNIGHT-PLAN-2026-09-22.md for the fixed protocol.

- September 20 experiments: inspect C:/Users/kevin/ai_bench/round-20260920/status.json and RUNNING.lock before starting inference. Read RESULTS-2026-09-20.md for current results and benchmarks/EVALUATOR-V2.md for the new scoring contract. Keep the historical scorer unchanged. The isolated Pi 0.86.1 installation is in ai_bench/pi-lab-0861; pi-lab remains 0.85.1.
- Keep benchmark transcripts, wire captures, process metadata, and harness configuration outside the candidate's working directory. The original September 20 runs shared those files with the candidate; Bonsai's full-task run read them and looped. The isolated follow-up uses agent(isolated=True); preserve the original runs and label the changed workspace treatment separately. This directory layout is not a security boundary.

- Read REVIEW-2026-09-20.md before interpreting historical rankings or selecting new experiments. The archived local cycle failure was an exit-status bug; the Claude 10/10 artifact overwrites existing data during its self-test. Historical scores are preserved, and new evidence is in diagnostics/review-20260920/.

- Read README.md, METHODOLOGY.md, RESULTS.md, and RESEARCH-2026-09-15.md before selecting new experiments.
- Read RESULTS-2026-09-15.md for the latest executed round and Pi configuration corrections. Preserve failed runs and distinguish a CLI exit code from agent or program success.
- Read STREAMING-DIAGNOSIS-2026-09-16.md before interpreting the overnight hard-task zeros. A captured 4k-output request truncated tool JSON; 8k fixed that replay but not every new run. An experimental Omni 32k-context/12k-output profile delivered 115/115 terminal signals but only 2/10 program correctness. Input context and output allowance are separate controls; match compaction reserve to output allowance.
- Overnight follow-up: check C:/Users/kevin/ai_bench/overnight-20260916/status.json and RUNNING.lock before starting inference. The independent overnight runner owns its night-20260916-* aliases. Do not launch competing tests. RESULTS-2026-09-16-OVERNIGHT.md is regenerated as experiments finish; distinguish running records from final results. A STOP file in the overnight directory requests graceful cancellation.
- User preference, 2026-09-15: free VRAM before tests. Inspect nvidia-smi and ollama ps; unload resident models and stop confirmed idle model servers or other identified VRAM hogs before loading a benchmark model. Recheck GPU memory and record the before/after values. Do not indiscriminately kill Python, Node, browsers, the active assistant, Windows shell processes, or applications with unsaved work.
- Run one inference workload at a time. Unload the model after each experiment, including failures. Record context, quantization, server version, placement, and available RAM.
- Include popular Hugging Face variants, CPU-only approaches, and agent-harness comparisons (especially Pi). Downloads and likes indicate interest, not correctness.
- A model server (Ollama/llama.cpp), coding agent (Pi/Aider/OpenCode), and evaluator are separate experimental variables. Hold the others fixed when comparing one.
- Keep scripts and new notes ASCII. Windows and PowerShell are the primary environment.
- User preference, 2026-10-12: **commit and push after each change, in this repo.** Kevin asked for it
  explicitly and asked that it be remembered. Only `C:/Users/kevin/local-llm-lab` is a git repo (remote
  `https://github.com/kevinelong/local-llm-lab.git`, branch `main`, public); `C:/Users/kevin/ai_bench` is
  NOT a repo, so instruments, roots and evidence stay local and are referenced from the notes by path.
  Because the remote is public, before every commit: scan for secrets (API keys, tokens), keep the commit
  to notes and small text, and never add model weights, packs, logs or anything under `ai_bench` - the 37 GB
  Kolibri GGUF and the ~66 GB Strata pack live there and must never be committed. Push with the existing
  credential helper; if a push fails, report it rather than rewriting history.
- Licensing, 2026-10-12: this repository is **FSL-1.1-MIT** (Functional Source License 1.1, MIT future
  licence) - source-available, not OSI open source, converting to MIT two years after each version is
  published. See `LICENSE` and `NOTICE.md`. Two consequences to respect in future edits: **never paste
  third-party code or data into this repo without checking its licence** (the vendor packs keep their own
  terms, and the four Anthropic document skills must not be redistributed), and **never describe this repo as
  open source**. The FSL's only restriction is against a competing commercial product or service; Kevin
  confirmed "FSL" after asking for "the latest FLS licence", and the licensor line reads "Kevin Ernest
  Long" (taken from his existing `score` and `score-dist` licences, not guessed).
  **Scope, decided 2026-10-12:** FSL-1.1-MIT was applied to the repositories that are Kevin's *and* live or
  published - this one, `tek/tek-tube`, `local-llm-lab/goproverbs`, plus the ones that already carried it
  (`micro` = pool-table-streaming, `score`, `score-dist`, `fc`, `fc-app`, `fc-releases`). A full scan then
  found roughly **390** further git repositories under `C:/Users/kevin`, almost all dormant
  `Dropbox/IdeaProjects/*` and `Dropbox/GitHub/*` coursework from 2014-2017, and they are deliberately
  **not** relicensed. Three reasons, not to be re-litigated without Kevin's word: about fifty are copies of
  *other people's* projects (freeCodeCamp, angular.js, rancher, swift-nio, SwiftyJSON, django-model-utils,
  data-science-from-scratch, browserify-handbook, Metro-UI-CSS, Reacteroids, DrapsTV_Materials) whose licences
  are upstream's, and an FSL file there would misattribute authorship; about twenty are Dropbox
  **cloud-only placeholders**, so their contents are not on disk at all (reads fail with os error 1920) and
  would have to be hydrated first; and nearly all have **no git remote**, so a licence there changes nothing
  publicly while adding ~390 commits to dormant work this lab did not create. If Kevin names a subset (for
  example `Dropbox/!PROJECTS/`), do it path-scoped, one commit per repository, and leave dirty working trees
  alone - several of those repos have uncommitted work.
  **Completed the same day, via the GitHub API and without cloning anything** (Kevin asked whether "we can
  use gh to add the license directly to all public repos that we created": gh is not needed, and neither is
  WSL - the credential that `git push` already stores is enough). Audit of every public non-fork repo on the
  account: **262 repos, of which 213 already carried FSL-1.1-MIT** from an earlier pass, **46 had no licence
  file at all, and all 46 were written through the Contents API** (`PUT /repos/{owner}/{repo}/contents/
  LICENSE.md` with the file base64-encoded), reusing the preamble style of the existing 213 and verified
  46/46 to contain the full FSL-1.1-MIT body. **Three were deliberately left alone** because they carry other
  people's licences: `django-registration` (Copyright James Bennett), `mscgen` (GPL), `pdm` (BSD-3-Clause) -
  all three are third-party projects sitting on this account and should probably be archived or deleted
  rather than relicensed. **Caveat for future sessions:** GitHub's licence detection does not know FSL, so a
  repository's sidebar shows no licence even when the file is present - check the file, never the API's
  `license` field, when auditing this.
  **`goproverbs` was published the same day:** found locally at `local-llm-lab/goproverbs` (branch `master`,
  no remote until now, only the licence commit in it) and imported as **1,836 files / 29.9 MB**, pushed to
  <https://github.com/kevinelong/goproverbs>. Excluded and left local: `target/` (461 MB of build output),
  `dist/`, and **`results/**/*.jsonl` - 277 raw wire and per-game traces totalling 2.7 GB**, consistent with
  the lab's rule that captures are not published; the reports, fixtures, SGF records and the frozen
  per-experiment source snapshots under `results/` *are* committed. Check `LICENSE` *and* `LICENSE.md` when
  auditing a repo - `tek-tube` uses the latter and `goproverbs` the former, and guessing wrong twice cost two
  false alarms. Its licence preamble also needed correcting by hand: the first draft described
  "Go/weiqi proverb retrieval with neural verification" when the repository is the **Rust Go player engine**
  (README and Cargo.toml are authoritative) - read the README before writing a preamble.
- Preserve existing work.
