# The declaration template

**Created 2026-11-09.** One canonical list of the fields a measured row must carry, and the rules that make an
arm void. Until today this list existed only as prose inside the daily scans, where it grew from **five fields**
on 2026-10-23 to **eighteen** by 2026-11-08, and three different scans asked for "an edit to the declaration
template" without one file to edit. This is that file. A row that is missing a field here is not comparable to a
row that has it, and the scan rule stands: **the undeclared variable is worth up to a fifth of the number**
(`RESIDENT-ABOVE-8-2026-11-01.md`: `resident=` changes prefill by 20.5 %).

**How to use it.** Copy section 11 into the protocol before the load, fill every field from the readback named
beside it, record the filled block with the arm's result JSON, and check section 9 before starting and after
finishing. Where a readback does not exist on our engine line, the field is written `unreported` and that fact is
part of the row - never blank, never guessed.

**Provenance convention.** Each field names the scan or measurement that created it, because a field without an
incident behind it gets dropped. `[INFERENCE]` marks a claim this lab has not measured.

---

## 1. Who produced the row

| Field | Why it exists | Readback |
|---|---|---|
| `engine_version` | Every row. `0.1.47` was the staged line when this template was written; the installed line recorded in AGENTS.md on 2026-12-14 is **0.1.66**, and release components are declared in §1b. 0.1.55+ changed the chunk default and the file tier. | `strata.exe --version` (**prints no build id**) |
| `strata_app_version` / `strata_control_version` | A Strata row names the app/Control bundle beside the engine, because app/Control now move without the engine (0.2.30 and 0.2.31 both left the Windows engines unchanged, and 0.2.30 changed the default route - §1b). | release feed (`control.packages[]`) and release page; app version in the installer |
| `strata_route` | Which engine serves the request: on 0.2.30 a 12 GB NVIDIA card's default route for Qwen4 v3 is the **main engine**, not `q4-lite`; `STRATA_QWEN4_ON_MAIN=0` forces `q4-lite` (called 2.5-3x slower when v3 does not fit). A speed row without the route is a different configuration. | engine argv/log line; `STRATA_QWEN4_ON_MAIN` |
| `engine_build_id` | 0.1.47 prints no commit, so the feed's own id is the only quotable identifier (2026-11-05). | release feed `strata-feed.json` -> `build id` per asset |
| `engine_binary_sha256` | A locally compiled engine is not a qualified build (2026-11-01, `#4879`: a source build scored 0/10 on a tool-call probe where the prebuilt scored 10/10). | `sha256sum strata.exe`; our 0.1.47 staged copy is 203,623,936 B |
| `engine_arch_list` | The Windows CUDA 13 asset names `sm_75/86/89/120/compute_120`; the CUDA 12 asset stops at `compute_89`. Ours is sm_120, so only the CUDA 13 asset is ours. | feed asset metadata |
| `toolchain` | 2026-11-01: a build's `--list-devices` must name the backend you think you are measuring; local nvcc minor changes behaviour. | `--list-devices`, `nvcc --version` |
| `llama_cpp_version` | llama.cpp rows only. **The build gate (set 2026-12-31, supersedes the 12-30 gate) is `b13876`** (§6 `llama_cpp_build_gate_1231`): the **newest tag and newest release** are **`b13876`** (commit `6ea86e84164929ef675bc0dbbfaef131f9117427`, tree 18:19:59Z, published **2026-12-31T18:47:34Z**, **35 assets**, `#36074` SYCL: stop the DPAS FA kernel at the end of each grouped K/V row list; `compare/b13876...master` **identical**); the **claim-time refresh (2026-12-31T19:45Z UTC, latest wins)** reads newest **tag and release `b13876`** (35 assets), and **`v1.3.0` is a real release** (created 14:33:03Z, published **2026-12-31T14:33:09Z**, `prerelease: false`, **1 source asset** `nightly-tag.txt` 7 B; `releases/latest` = `v1.3.0`), whose bump commit `#36418` (merged 13:50:46Z) is **`b13865`** (`f1abd29bce`, commit 13:51:02Z, release **35 assets** published 14:33:22Z - the 12-31 scan read `b13865` as tag-only, its release object landed 14:33:22Z). The **12-31 tag/release map, b13833 through b13876**: **34 tags, 34 release objects**, **35 assets each except `b13836` (1 asset, Ubuntu cudart only)**; tags `b13833` `#35351`, `b13836` `#36126`, `b13837` `#36267` CUDA misaligned MUL_MAT views fixed, `b13838` `#35597`, `b13839` `#36324`, `b13840` `#36333`, `b13841` `#35929` native DFly2 for HY4 Flash, `b13842` `#36248`, `b13843` `#35853` Anthropic streaming content-block lifecycle, `b13844` `#33607`, `b13845`-`b13849` SYCL, `b13850` `#36316`, `b13851` `#35859`, `b13852` `#36373`, `b13853` `#36325` CUDA FA F16 accumulator overflow, `b13854` `#36349`, `b13855` `#36261`, `b13856` `#36384`, `b13857` `#36385`, `b13858` `#36400`, `b13863` sync ggml, `b13865` `#36382` + `#36418` v1.3.0 bump, `b13866` `#36345` DFly2 with quantized KV + mmproj (master-only at the 12-31 scan, now tagged), `b13868` `#36424`, `b13869` `#36426`, `b13870` `#34984`, `b13871` `#35120`, `b13874` `#36405`, `b13875` `#36435`, **`b13876`** `#36074`; **absent `b13834`, `b13835`, `b13859`, `b13860`, `b13861`, `b13862`, `b13864`, `b13867`, `b13872`, `b13873`**. **Measured flat repack (b13793 and b13810, the 12-30 gate's builds; no repack or benchmark run was taken for b13876):** `b13793` default repack vs `--repack 0` was **flat** (3 invocations/arm, `results/b13793/repack-repeats.json`: 444.36 ± 2.04 pp512 / 47.36 ± 0.26 tg128 against 445.17 ± 2.50 / 47.38 ± 0.03, -0.18 % / -0.04 %, inside spread) and `b13810` default vs `--repack 0` was **flat** (3 invocations/arm, `results/b13810/results.json`: 436.98 ± 5.04 / 46.25 ± 1.79 against 411.14 ± 59.38 / 46.05 ± 1.54; medians 436.50 vs 441.87 and 46.51 vs 46.59; the -5.9 % pp512 mean gap is one 342.70 outlier). **VOID/readbacks (re-checked 12-31T19:45Z UTC):** **`#36267` fixed in `b13837`** (CUDA misaligned MUL_MAT views, closed 12-30T16:21Z); **`#35929` DFly2 drafting for HY4 Flash in `b13841`**; **`#35853` Anthropic `/v1/messages` streaming content-block lifecycle in `b13843`**; **`#36325` CUDA FA F16 accumulator overflow in `b13853`**; **`#36345` DFly2 with quantized KV cache + mmproj** (merged 14:01Z, `7d9b57b782` = `b13866`, master-only at the 12-31 scan, tagged 14:46:49Z); **VOID/readback `#36351`** (open): on builds **>= `b13842`** the server erases all context checkpoints between the oldest one and the last `--ctx-checkpoints-min-step` tokens on a side branch (9065 -> 1 cached in the report) - a multi-turn `cached_tokens`/`reused` row on **>= `b13842` declares the build and `--ctx-checkpoints-min-step`** until `#36375` or `#36415` lands (both open PRs); **`#36342`** (open) MoE-cache timing side channel (with `--moe-cache-fit`, single slot, 628/630 expert choices recovered) - recorded as a privacy property on cache rows, single-slot rate unaffected per `#35857`; **`#36379`** (open) `quantize_q8_0` ignores imatrix - quantizer-side only, the staged `q2_0` pack and prebuilt Q8_0 GGUFs are not affected; **`#36378`** (open PR) `-ctki` `--cache-type-k-indexer`; **`#36376`** (open) GPT-OSS midnight template invalidates the prompt cache (`--chat-template-file` workaround); **`#36365`/`#36366`/`#36368`** `/infill` exceeds the context (#36368 closed 12-31T03:09Z, #36365/#36366 open; workaround `-b < -c`); **not ours:** `#36410` (HIP Windows), `#36330` (AMD Windows VRAM probe), `#36331` (open PR CUDA few-row MMQ for IQ quant types; no tag, not our Q4_K_M/`q2_0` arms), `#36409` (sm_89 ldmatrix stale-address race, not sm_120). Older readbacks still open: **`#33248`** host MoE cache (first tag `b13758`, engages only at `-ub` <= 32), **`#34469`** (b13791) / **`#36076`** closed-unretested, **`#36187`/`#36188`** Windows shared-GPU-memory prompt-cache OOM, **`#36199`** SWA unified KV multi-ubatch, **`#36124`/`#36127`** K-quant underflow, **`#36108`/`#36160`** prefix-share deadlock. The older **feature boundary `>= b12383`** (set 2026-11-15) stays in force below this gate: it is the first tag containing `#31775` (`compare/c56be864f...b12383` behind 0, no `b12382` exists), and **an arm that adds `-nkvo` to `--moe-cache-mib` is legal from `b12383` and VOID below it** (§12) - below it the load aborts at `src/llama-moe-cache.cpp:560` and measures nothing. `v1.0.0` = `b1b770d` is `b12359`'s tree (it contains `#31533`, not `#31775`), so a versioned release is a **name** for a gauntlet, not a qualification for a row. Open readbacks from the 12-29 scan are listed in §6 (`#36187`/`#36188`, `#36199`, `#36124`/`#36127`, `#36108`/`#36160`, `#36193`, `#36131`, `#36153`, `#36149`, `#36164`, `#36189`, `#36194`, `#36154`, `#36138`, `#36134`, `#36130`, `#36198`, `#36197`, `#36172`) | `--version` -> build id, read against §12 (`gh api repos/ggml-org/llama.cpp/compare/c56be864f...<tag>` -> `behind 0`); releases API newest by `published_at` plus `git/matching-refs/tags` for tag-only builds; `git/refs/tags/<name>` (a hex-like tag name such as `b13763` is resolved as a SHA prefix by `commits/<tag>`); release feed |

### 1b. Dated Strata release declarations

**2027-01-02 - v0.2.49 (app 0.2.49, Control 0.1.101; shape engines 0.1.101 for `glimmer`/`inkling2`/`nemochonk`/`q4_lite`, 0.1.100 for `hy4`, 0.1.99 for `dsv41`/`ling32`; Windows main `strata-engine` CUDA still 0.1.97 build `233fe3b3d560`; 75 assets, feed seq 175).** Created 2027-01-01T18:36:59Z, published **19:27:33Z**, `prerelease: false`, **75 assets / 22,399,234,240 B**; feed **sequence 175**, `generated_at` **17:49:49Z** (feed 1 h 38 min BEFORE the page; app `pub_date` 17:49:46Z). Claim-time refresh (live releases API + the release's own `strata-feed.json`, asset 985477994, 85,144 B, read 2027-01-02T16:31Z UTC): **no v0.2.50** - v0.2.49 is newest, 0 commits since the release build. Components from the feed: **app 0.2.49**, **Control 0.1.101** (Windows zip 64,590,380 B); Windows installer 87,453,993 B; **shape engines 0.1.101** for `glimmer` (`d23d8a368d0d+cuda13.0-win-x86_64`, 648,273,109 B), `inkling2` (463,250,945 B), `nemochonk` (640,774,804 B), `q4_lite` (708,305,649 B); `hy4` stays **0.1.100** (`release-0.1.100-hy4-cuda13`, 782,558,082 B); `dsv41` (467,345,174 B) and `ling32` (56,901,141 B) stay **0.1.99**, carried from v0.2.48; **Windows main `strata-engine` CUDA13 (Qwen3.8-Flash-Next) still 0.1.97 `233fe3b3d560+cuda13.0`, 680,746,609 B, sm_75/86/89/120/compute_120, min driver 580.65** (unchanged since v0.2.45); Windows cuda12 0.1.97 1,164,205,476 B (`233fe3b3d560+cuda12.9`); Windows HIP main 0.1.98 `d339af10f773+rocm10.2.0-win-x86_64` 859,396,568 B; engine feed versions seen across platforms: 0.1.84 (linux-sycl, from v0.2.34) / 0.1.97 / 0.1.98. The release body says untouched mature Qwen3.8-Flash-Next (0.1.97/0.1.98/0.1.84), Hy4.1-Flash (0.1.100), DeepSeek-V4.1-Flash and Ling-3.2-Air (0.1.99) packages carry forward. Vendor claims (not our rows): v0.2.49 "fixes every reported live v0.2.48 Qwen4 and NemoChonk regression"; RTX 5070 12 GB row is Muse-Glimmer 1.5 30B `GSQ-RCO-IQ2_XS` 16K all-VRAM + Elastic Vision (CPU vision 9.10 s -> 3.23 s GPU, 122.0 -> 122.5 tok/s post-vision, 64/64 exact) and Inkling-2-Mini SQ-10 vision 23.2 ms / +0 MiB idle. **Bump block: `#12357` open (c=10, updated 2027-01-01T01:36Z)** on the unchanged Windows CUDA main engine 0.1.97 - Flash-Next sm_120 decode -23..-33 %, prefill -23..-39 % vs 0.1.94, MTP acceptance down ~6pp. **In-window readbacks (2027-01-02, vendor/community reports, not our measurements):** `#13420` (open, 14:20Z) Qwen4-35B-A3B long-context on an 8 GB RTX 3070 mobile (`qwen4-35b-a3b-gsq-rco-iq3_xxs`, DFlash2, 128 MiB reserved, 8192 prefill, 256K profile): 0.1.97/0.1.99 (v0.2.45-0.2.47) were the peak; **0.2.48 (0.1.100) collapsed below the oldest baseline** (16k prompt prefill 2424.6 tok/s, decode 100.6, TTFT 6.80 s) and **0.2.49 (0.1.101) recovered prefill/TTFT but long-context decode is still ~14 % below the 0.2.47 peak** (106.2 vs 123.1; cached experts 3072 -> 3181 at 0.2.48); `#13397` (PR, open, 12:35Z) glimmer in-place tiled repack for a near-full card - Windows WDDM places the second buffer in shared system memory instead of failing, so weights are read over PCIe (Muse-Glimmer 1.5 30B IQ2_XS + DFlash 262K, RTX 3060 12 GB: code 46.2 -> 77.8, prose 17.7 -> 29.7, file edit 80.4 -> 135.5 tok/s, engine shared memory 3,253 -> 2,869 MiB, prefill flat 554); `#13406` (PR, open, 13:12Z) ncx counts what the Windows page file can still grow before cutting pinned RAM (`--ram-gib 10` goes 0 -> 10 GiB on RTX 3090 32 GB); `#13410` (open, 13:21Z) `strata-hy4` 0.1.99 temp-0 long generations vary run-to-run (same instance 10/13 byte-identical) and DFly2 on/off changes some (11/13); `#13394` (open, 12:29Z) NemoChonk 0 expert slots (minimum 8) after the 0.1.100/0.101 update, "0.1.101 does not fix the issue"; `#13425` (open, 14:27Z, c=2) `park_live_solo_slot` SWA wrap copy reads past the ring allocation (`cudaMemcpy invalid argument`, line 2251; 2x RTX 3090 24 GB, 1M ctx, `--parallel 2 --kv q8_0 --slot-cache-mib 16384`); `#13399` (open, 12:53Z) NemoChonk ncsy 0.1.101 Arc A770 (Windows, SPIR-V JIT) IQ2_XS loads in 21 s and `ready` but every first token is 2147483647 (all logits NaN); `#13388`/`#13389` - the 2027-01-02 scan numbered `#13388` the `response_format` + `max_tokens` cut -> HTTP 502 item, but at the live read that item is **`#13389` (issue, open, 12:19Z)** and `#13388` is a PR fixing a Windows code-page-1251 test. **No bump on this box**: our `q2_0` Qwen3.8-Flash-Next pack runs on the unchanged Windows main engine 0.1.97 under `#12357`; the 0.1.101 engines cover glimmer/inkling/nemochonk/q4_lite only (none on our path); bump stays gated on Kevin.

**2026-12-29 - v0.2.45

**2026-12-31 - v0.2.48 (app 0.2.48, Control 0.1.100; shape engines 0.1.100 for `nemochonk`/`hy4`/`q4_lite`, 0.1.99 for `dsv41`/`glimmer`/`inkling2`/`ling32`; Windows main `strata-engine` CUDA still 0.1.97 build `233fe3b3d560`; 59 assets, feed seq 174).** Created 12-31T13:00:26Z, published **13:44:14Z**, `prerelease: false`, **59 assets / 19,521,620,506 B**; feed **sequence 174**, `generated_at` **12:27:14Z** (feed 1 h 17 min BEFORE the page; app `pub_date` 12:27:11Z). Claim-time refresh (live releases API + the release's own `strata-feed.json`, 86,328 B, read 2026-12-31 after 13:44Z): **no v0.2.49** - v0.2.48 is newest. Components from the feed: **app 0.2.48**, **Control 0.1.100** (Windows zip 64,521,326 B); **engines 0.1.100** for **`nemochonk`** (Windows cuda13 `41dcd0ad71a0+cuda13.0-win-x86_64`, 624,173,787 B), **`hy4`** (`release-0.1.100-hy4-cuda13`, 782,558,082 B), **`q4_lite`** (`d33650a2c170+cuda13.0`, 708,275,236 B); **engines 0.1.99** for **`dsv41`** (`03bfd7fa6b43+cuda13.0-win-x86_64`, 467,345,174 B), **`glimmer`** 587,744,978 B, **`inkling2`** 425,232,851 B, **`ling32`** 56,901,141 B; the **Windows main `strata-engine` CUDA13 is carried forward untouched at 0.1.97**, build `233fe3b3d560+cuda13.0`, 680,746,609 B, archs sm_75/86/89/120/compute_120, min driver 580.65 - so a Qwen3.8-Flash-Next row on v0.2.48 on this box is **still engine 0.1.97**; Windows HIP main `0.1.98` `d339af10f773+rocm10.2.0-win-x86_64` 859,396,568 B. Body: 169 community commits, automatic TP=2 for Qwen4/NemoChonk, `--parallel 2..4` NemoChonk batching, bit-exact Blackwell Qwen4 speedup, NemoChonk 512K-1M prefill 4.28-4.49x, native Apple Metal GPU vision, vendor-claimed dual Unsloth Dynamic v3.5 & v2 `UD-Q8_K_XL` support (`#12639`), opt-in `STRATA_DELTA_UPDATE=1`, `llguidance` JSON/tool grammar (`#12378`/`#12436`), Node 24.24.0 (CVE-2026-111497), `#12619` idle SSD conversation persistence made opt-in. **Vendor claims, not our rows**: RTX 5070 12 GB Windows `Compact` 128K+MTP 0.2.47 -> 0.2.48 code 137.2 -> 142.4, prose 111.5 -> 119.1, copy 292.7 -> 326.0, 4K PP 4,437, **+3.8-11.4 %, 4/4 bit-exact**; RTX 5090 `GSQ-RCO-Q4_K_S` +31.3 % code / 2.22x JSON copy, 18/18 bit-exact; RTX 5060 Ti 16 GB short-prompt 3.37x. **Bump block: `#12357` (open at claim time, updated 12-31T14:54Z)** - Flash-Next 0.1.97 (CUDA13, sm_120) decode -23..-33 %, prefill -23..-39 % vs 0.1.94, MTP acceptance down ~6pp; q4_lite/Qwen4 faster on the same machine - is **unchanged** because the Windows main engine did not move; Linux HIP comments (0.1.98 + `GPU_MAX_HW_QUEUES=8`, partial) do not reach our card. **Qwen4 v3.5 `hc_attn_up` wave**: **`#12720`** (UD-Q4_K_XL / custom UD-Q3_K_XL, Windows CUDA `q4_lite` 0.1.99, RTX 3080 Laptop 16 GB, prefill `hc_attn_up.weight is not a resident BF16 tensor`), **`#12743`** (UD-Q5_K_M, RTX 3070 8 GB, long prompt HTTP 400 same string), **`#12747`** (UD-Q4_K_XL, RTX 5080 16 GB, `probe_http_400` + same string), **`#12725`** (UD-IQ4_XS v3.5, RTX 5090 D 24 GB, expert-cache auto-fill leaves 0 MiB free, `hc_attn_up` cannot stay resident) - all four **closed completed 2026-12-31T15:22Z** by the vendor as tracker housekeeping pointing at v0.2.48/0.1.100 (claiming the Qwen4/v3.5 update); **no reporter retested on 0.1.100**, so the wave is unconfirmed fixed. **`#12767`** (open, created 12-31T11:45:59Z): engine 0.1.99 re-reads borrowed expert slots from the mmap'ed GGUF with all 10,240 experts in VRAM (89,712-token prompt: 40,286.6 MB expert reads, 292,219.2 MB OS reads, 163,270 major faults, 101.2 s; follow-up 4,911 new tokens 4,229.6 MB / 31,896.9 MB in 12.5 s; Qwen4-35B-A3B UD-Q4_K_XL, Linux V100, Control 0.1.99, 750 borrowed slots). **No bump on this box**: edit-only declaration; our `q2_0` Flash-Next pack's Windows engine is still 0.1.97 and `#12357` is open on it; the 0.2.48 RTX 5070 row is a vendor Qwen4 `Compact` claim, not our row; the Qwen4 v3.5 wave closed unreproduced. A bump stays gated on Kevin and is not recommended.

**2026-12-30 - v0.2.47 (app 0.2.47, Control 0.1.99; every shape engine 0.1.99; Windows main `strata-engine` CUDA still 0.1.97 / HIP 0.1.98; 111 assets, feed seq 173).** Created 12-30T13:55:33Z, published **15:16:12Z**, `prerelease: false`, **111 assets / 32,709,093,342 B**; feed **sequence 173**, `generated_at` **13:40:46Z** (feed 1 h 35 min BEFORE the page); app 0.2.47, **Control 0.1.99** (Windows zip 64,452,145 B), shape engines **0.1.99** across `dsv41` (Windows cuda13 467,345,174 B), `glimmer` (587,744,978), `hy4` (782,560,648, `release-0.1.99-hy4-cuda13`), `inkling2` (425,232,851), `ling32` (56,901,141), `nemochonk` (600,030,781), `q4_lite` (702,076,075), most build `03bfd7fa6b43+cuda13.0-win-x86_64`; Windows main `strata-engine` CUDA13 unchanged at **0.1.97** build `233fe3b3d560+cuda13.0`, 680,746,609 B, HIP main 0.1.98 `d339af10f773+rocm10.2.0-win-x86_64` 859,396,568 B. Body: universal all-GPU dynamic vision (0 MiB idle VRAM), clean Windows Defender architecture, 90 community commits, Qwen4-35B-A3B / Mistral 5 Nano / Hy4.1-Flash / DeepSeek-V4.1 / Muse-Glimmer-1.5 / Inkling-2-Mini upgrades, RTX 5070 12 GB Windows `Compact` 128K MTP row (3,683-4,406 prompt, 81.4 tok/s warm MTP, 64/64 exact - vendor claim). **No bump on this box**: the Windows main engine on our Flash-Next path is unchanged (0.1.97) and `#12357` remains open.

**2026-12-29 - v0.2.46 (intermediate; app 0.2.46, Control 0.1.98, engines 0.1.97/0.1.98; 48 assets, feed seq 172).** Created 12-29T19:53:28Z, published **20:15:00Z**, `prerelease: false`, **48 assets / 8,998,291,455 B**; feed **sequence 172**, `generated_at` **19:45:39Z**; app 0.2.46, **Control 0.1.98** (Windows zip 64,410,025 B); Windows CUDA13 main `strata-engine` **0.1.97** (`233fe3b3d560+cuda13.0`, 680,746,609 B), HIP main **0.1.98** (`d339af10f773+rocm10.2.0-win-x86_64`, 859,396,568 B); shape engines 0.1.97 (`dsv41`/`glimmer`/`nemochonk` build `233fe3b3d560+cuda13.0-win-x86_64`, `hy4` `f3e4f21b32+cuda13.0-win-x86_64`, `q4_lite` `233fe3b3d560+cuda13.0` with HIP 0.1.98), `inkling2`/`ling32` stay 0.1.83. Engine on our path unchanged; no bump.

**2026-12-29 - v0.2.45 (app 0.2.45, Control + every engine 0.1.97; `inkling2`/`ling32` stay 0.1.83; 98 assets, feed seq 171).** Created 12-29T10:31:33Z, published **11:55:40Z**, `prerelease: false`, **98 assets / 34,988,190,649 B**; feed **sequence 171**, `generated_at` **10:24:53Z** (feed 1 h 31 min BEFORE the page, tenth inversion); tag commit `233fe3b3d5` (annotated tag `6e081f9a840b330294ada842a14db7e8b0217992` -> commit `233fe3b3d56092434d36943ce7128b102cda3534`, matching the engine build prefix). Components (verified from the release's own `strata-feed.json`, 84,369 B, updated 11:55:27Z, and the releases API at claim time 12-29): **app 0.2.45**, **Control 0.1.97** (Windows zip 65,731,370 B), **engines 0.1.97 across `strata-engine` (main), `dsv41`, `glimmer`, `hy4`, `nemochonk`, `q4_lite`**, and **`inkling2` / `ling32` stay 0.1.83**. Windows CUDA13 main engine **680,746,609 B**, build **`233fe3b3d560+cuda13.0`**, installed 1,110,457,754 B, sha256 `4bbc0edd7860724fcf609c1e3df89f1981cb426fa5d4fbe1ef9e232f7953d167`, archs **sm_75/86/89/120/compute_120**, min driver **580.65**; Windows cuda12 build `233fe3b3d560+cuda12.9`; `q4_lite` 0.1.97 698,015,380 B (build `233fe3b3d560+cuda13.0`), `glimmer` 0.1.97 587,738,375 B, `hy4` 0.1.97 743,248,511 B (build `f3e4f21b32+cuda13.0-win-x86_64`, archs add sm_90), `nemochonk` 0.1.97 578,089,848 B, `dsv41` 0.1.97 457,400,108 B (archs add sm_80/sm_90); installer 86,954,212 B; Linux HIP engines carry `bb8257342ea3+rocm7.14.0-x86_64`, Windows HIP `bb8257342ea3+rocm10.2.0-win-x86_64`; macOS Metal 0.1.97. Body: largest release yet, Hy4.1-Flash 4-vendor rewrite, redesigned Desktop App, Harness 0.4.0, built-in 4-stage benchmark/share cards, mirror failover, WinGet `Niko1221.Strata`, 70% CPU Vision cap; claims "100% lossless speculative drafting parity", "zero environment variables", verified on 18+ GPUs. **The vendor's row for this card (RTX 5070 12 GB Compact+MTP, 0.2.44 -> 0.2.45): 8K 3,063/122 -> 3,155/121, 32K 2,921/128 -> 2,991/133, 128K 2,580/119 -> 2,616/126 = +1-3 % prefill, +5 % 128K gen only.** **Not in 0.1.97:** **#12148** (Windows WDDM prefill slowdown fix for #11895) is an **open PR rebased onto v0.2.45**, and **#12159** (size VRAM reserve from other apps' VRAM, WDDM) is open - neither shipped. New items that change declarations (all open unless stated; 130 items created): **#12233** Unsloth Qwen4-35B-A3B v3.5 (official 12-28 repack) not recognized - import exit 5 `unrecognized_or_unsupported_model_variant`, Qwen4 pins still match the pre-v3.5 payload (shard1 24,719,106,144 -> 25,096,552,544 B, two tensor types changed, `output.weight` Q6_K -> Q8_0); **our 12-28 Unsloth v3.5 staging is blocked in the Strata app import**; **#12236** Qwen4 UD-Q8_K_XL fails to load ("native head: expected a natively supported output.weight", output.weight BF16); **#12221** strata-engine 0.1.94 (Flash-Next) deterministically truncates a literal `</parameter>` inside tool arguments (0/3 on NS & ST; 3/3 on closing-tool-call/function/bare-lt; q4_lite 0.1.94 preserves tags) - our `q2_0` Flash-Next runs on the main engine; **determinism cluster #12205** (Flash-Next reversing two concurrent requests changes token 5 with `--deterministic` and zero reuse), **#12204** (Hy4 greedy replay changes at token 2 after a 380-token RAM restore), **#12203** (DS4 request order changes token 4 zero reuse), **#12202** (NCX EOS cold 1030-token vs 16 tokens after 1024 resume), **#12201** (Qwen3.6 FP4 unrelated request changes greedy zero-reuse), plus **#12144** (Qwen4 CUDA T4 `STRATA_DUMP_FIRST_LOGITS` changes greedy on fresh starts) and **#12133** (SYCL A770 adaptive expert swaps); **engine 0.1.97 regressions (non-our-OS/GPU except the WDDM pair): #12248** q4_lite 0.1.97 regresses Qwen4-35B-A3B on RX 6800 XT Win11 (AMD) **-26-29 % prefill / -26 % decode** vs 0.1.94; **#12253** Linux HIP 0.1.97 every engine segfaults at startup (bundled `libhsa-runtime64.so.1` from a broken ROCm 7.14.0 nightly); **#12246** macOS Metal M5 Pro 24 GB Qwen4 Compact 0.1.97 exits `mtl: no function gemvw_8_16_1_8_4 not found`; **#12259** macOS Metal Qwen4 fails load 0.1.97; also **#12196** DFlash2 via `DRAFTING=dflash2` env no bump on 0.1.94 and no log line names the drafter, **#12158** strata-hy4 0.1.95 GGUF-native makes existing Hy4 SQ `.strata` packs fail `not a GGUF file (bad magic)`, **#12238** proposal to make `--mtp-q4 head` default, **#12198**/`#12199` Hy4.1. **DECISION FOR THIS BOX: NO BUMP.** v0.2.45 is a big release whose Windows RTX 5070 12 GB row is the vendor's own and only +1-3 % prefill / +5 % 128K gen; no bump is justified on throughput, the Windows WDDM prefill fix (#12148) is still an open PR, our installed main engine is 0.1.66 (`q2_0` Flash-Next pack) so the 0.1.97 items (#12221, #12205) matter only when a bump is considered, and #12233/#12236 block the 12-28 Unsloth v3.5 pack import. A bump stays gated on Kevin and is not recommended.

**2026-12-19 - v0.2.35 (new `strata-nemochonk` 0.1.85; NVIDIA Qwen4 engine stays 0.1.84).** Created 12:55:26Z, published **13:57:21Z**, **39 assets / 6,864,437,397 B**; feed **sequence 160**, `generated_at` **13:39:46Z**, `pub_date` 13:39:42Z (feed precedes page by 18 min); v0.2.34 superseded. Components: **app 0.2.35**; **Control 0.1.85** (Windows zip 63,938,706 B, sha `f31c7dc6de6d`); new **`strata-nemochonk` 0.1.85** (`strata-nemochonk-0.1.85-windows-x86_64-cuda-cuda13.tar.gz` 505,039,471 B, build `3be015c49a0c+cuda13.0-win-x86_64`, installed 650,634,676 B, sha `b7ddc9cfb202`, archs sm_75/80/86/89/90/120/compute_120, min driver 580.65; cuda12 723,412,755 B, build `3be015c49a0c+cuda12.9-win-x86_64`, min driver 575.51); **main `strata-engine` (NVIDIA Qwen4) stays 0.1.84** (Windows cuda13 532,961,619 B, sha `17ad9e29bb36`, sm_75/86/89/120/compute_120, min driver 580.65; Qwen4 engines are 0.1.85 on AMD and Mac only); **`strata-q4-lite` Windows stays 0.1.84** (cuda13 539,093,894 B, sha `6c7802119c9f`; 0.1.85 exists only as HIP/mac assets); **`inkling2`/`hy4`/`ling32` stay 0.1.83**; Windows installer 104,797,682 B. NemoChonk-Nano-95B-A7B sizes Ultra 47.22 GiB (top-1 97.42 % / KL 0.0117 on RTX 5090 and PRO 6000) and Compact 35.53 GiB (93.01-93.06 %), draft layer DMTP-5 1.00 GiB (off on NVIDIA/AMD/Intel, on Mac), **no Windows RTX 5070 (or any 12 GB) row measured on the final engines**. Fixes: **#10194** Windows app update no longer reopens the old version and reports the Windows error number; **#10186** damaged engine detected and replaced from the signed feed; **#10210** custom GGUF stays custom; **#10174** tool call written right after text in reasoning is now a tool call; **#10203** tool call without `</parameter>` closers read (Hy4-Flash); **#10195** PR tool call right after `</think>` ending on a backtick; **#10225** split GGUF loads again (metadata array inspection limit); **#10226** Gemma 4 GGUF import and API-model context window from the server; **#10201** server names a nearly full card and who ended each request; forced `tool_choice` waits for NemoChonk `[/THINK]`; NemoChonk argmax scratch overflow and CPU-expert pool hang fixed; `min_p=0` reaches the engine; AMD Qwen4 speed rows (`#10214`/`#10187`/`#10217`: pinned spill experts, draft window by cost on RX 7000/6000, K/V newest-part-on-card so 1M loads on 12 GB). Readbacks (no run taken here): **#10307** select CUDA engine by GPU index when `nvidia-smi` skips a capability (saved GPU number could pick CUDA 13 for an sm_61 card; readback = which engine arch list is installed per card); **#8076** open PR Windows zero-copy GGUF-in-place experts with `PrefetchVirtualMemory` (`--mmap-experts` had `STRATA_COLD_OVERLAP` defaulted 0 because `linux_file_defaults()` is Linux-only; every decode round copied missed experts' role slices, `dispatch jobs` ~136.7 ms/round on a 24 GB RAM / 8 GB VRAM laptop); **#10281** Muse Glimmer refused as Unknown in Strata (not supported; dense, needs a host-RAM path on 12 GB); **#10275** 2x V100-PCIe sm_70 0.1.84 fatal `verify: illegal memory access` at ~175k context (not our arch sm_120; VOID class on sm_70 long context); **#10319** short-first admission priority lost on retry when a busy slot frees (opt-in `STRATA_ADMIT_SHORT_FIRST=32`); **#10318** GUI Reasoning menu caps at high, `xhigh` unreachable on an API provider; **#10317** Qwen4-35B-A3B UD-Q4_K_XL download loops on a ModelScope hash mismatch on 0.2.31; **#10186** bundled Control 0.1.83 was selected while `active.json` said 0.1.84, engine stayed 0.1.84 (Control vs engine version readback); **#10287** third-party AMD HIP fork RedStrata porting `strata-nemochonk` (not ours). **Bump stays gated on Kevin** (engine download ~505 MB nemochonk plus ~64 MB Control, or the 105 MB app installer).

**2026-12-14 - v0.2.31 (app and Control only; no Windows engine moved).** Created 10:37:40Z, published 10:40:34Z, **21 assets / 994,706,219 B**; feed **sequence 156** @ 08:49:49Z (1 h 51 min before the page); tag commit `53f58154d`. Components: **app 0.2.31; Control 0.1.80** (63,731,451 B); **`q4-lite` 0.1.79 unchanged** (`bda530469671+cuda13.0`, 756,392,366 B, sm_75/86/89/120, min driver 580.65); **main engine 0.1.73 unchanged**; Mac gets `q4-lite` 0.1.79 (Metal) for the first time. Content: v3 update from a 0.2.29 install fixed (`#9572`); *"Load model just loads"* (0.2.30 re-ran setup and could download an engine silently); engine packages >= 256 MB over 16 connections; ModelScope download source; new Qwen4 builds (UkisAI Swift, SC117 abliterated); pictures fixes (`#9522`, `#9378`, `#9359`); custom Qwen4 GGUF keeps MTP (~2x slower decode without it, `#8937`). Three readbacks that change a row: **`#9773`** Control 0.1.78/0.1.79 silently starts `.strata` tiers **with MTP** when `dflash2` is asked (the `engine_form()` probe markers are absent from `strata-q4-lite.exe` while `--features` prints `dflash2=1`; read the drafter from the engine line); **`#9676`** `/metrics` now follows the calibrated `pcie_frac` (was stuck at the start value 0.35 while settled 0.25 on a 5070 Ti); **`#9733`** `STRATA_VRAM_FREE=device` refuses start by ~0.01 GiB and the default path leaves ~600 MiB of an 8 GB card unused, expert cache clamped to ~3,230 slots. **Do not quote a rate across 0.2.30 -> 0.2.31.**

**2026-12-13 - v0.2.30 (route change on 12 GB NVIDIA).** Published 12-12T19:29:07Z, **31 assets / 7,793,497,547 B**; feed **sequence 155** @ 16:10:29Z (3 h 19 min before the page); app **0.2.30**, **Control 0.1.79**, **`q4-lite` 0.1.79** (Windows CUDA 13 756,392,366 B, build `bda530469671+cuda13.0`, sm_75/86/89/120/compute_120, min driver 580.65), main `strata` engine still **0.1.73** (URL still `v0.2.25`), `inkling2`/`ling32` 0.1.73, `hy4` 0.1.67, Mac `q4-lite` 0.1.77, Intel 0.1.74. Qwen4 v3 files exist (Compact 15.3 GB, Balanced 24.9 GB) and because v3 no longer fits 12 GB, Strata now starts it on the **main engine** instead of `q4-lite`; vendor's own RTX 5070 12 GB row: decode **0.82x** at very short context, **1.06x** at 1K, **1.33x** at 4K, **1.05x** at 16K, prompt **2.0-2.2x** faster, **~18 % slower than v2 at ~100 tokens**. Engine 0.1.79 ships a real identity claim: *"golden outputs and greedy token ids were identical, speed within x0.992-x1.013"*, RTX 5070 included; v3's bytes were already on the Hub (vendor rev `7075570aad` unchanged), so the release adds an update path, not weights; `STRATA_QWEN4_ON_MAIN=0` forces `q4-lite`.

### 1c. Dated Ollama release declarations

**2026-12-29 - `v0.40.26` (stable, unchanged since 12-24; installed pin stays `0.40.6`).** Created
**12-24T04:00:55Z**, published **12-24T04:43:37Z**, `prerelease: false`; body: more reliable tool
calling with Muse Glimmer 1.0/1.5 (`#20728`, `#20855`), MLX prompt cache kept when a client edits
a reply before sending it back (`#20855`), faster streaming of long Responses-API replies
(`#20733`), `/v1/chat/completions` no longer errors when an earlier tool call has empty arguments
(`#20595`), macOS install script (`#16640`), cloud auth docs (`#20763`); full changelog
`v0.40.25...v0.40.26`; llama.cpp pin **`b13665`**. **Re-checked live at claim time (12-29 ~19:20Z):**
newest release still **`v0.40.26`** (no newer tag, 0 commits in the 12-29 scan window, 48 items
created). **Installed pin stays `0.40.6`** as declared here; the host `ollama version` was read at
claim time as **0.40.22** and is not the pin. **Readbacks created in the 12-29 scan, all still open
at the claim-time re-check (12-29):**
- **`#21046`** (issue, open) *qwen4 parser drops the rest of a reply after a `<tool_call>` token in
  plain text (no tools in the request)* - a **tool-call / tail** finding: when the text contains a
  literal `<tool_call>` and the request carries no tools, the qwen4 parser drops the reply **tail**
  after the token instead of returning it as text. A qwen4 row whose plain-text reply may contain
  `<tool_call>` asserts the reply survives intact; until fixed, a qwen4 tool-call/plain-text row
  declares the parser and whether `<tool_call>` appeared with no tools.
- **`#21039`** (PR, open) *openai: keep parallel function calls together in Responses history* -
  **parallel** function calls are split in the Responses history; until merged, a Responses-API row
  with parallel tool calls declares that the call group is reassembled (or is VOID for parallel-call
  history fidelity).
- **`#21027`** (PR, open) *llama: ship CUDA kernels as machine code* - CUDA kernels shipped as
  SASS rather than PTX/JIT; would change what "which PTX/JIT" a version name means, so a build
  identity row names the kernel payload form once it lands.
- **`#21038`** (PR, open) *llm: automatically cache MoE experts on GPUs with limited memory* -
  stacked on `#20883` (largest-context default); triggers on a **single discrete Linux CUDA GPU and
  one slot** when routed expert weights are **>= 2x total VRAM** and **context <= 16K**; counts CPU
  expert buffers in `/api/ps`; the comment says compute 80 % misses on CPU (body has a Qwen3-30B
  table). Not merged, **Linux CUDA one slot only**; our box runs Windows + `--cpu-moe` in llama.cpp,
  not Ollama, so it does not touch our rows.
- Also created: `#21044` reject negative embedding dims, `#21024` agent accept UTF-8 BOM in
  SKILL.md, `#21040` agent ask before accessing files outside the working directory. Carried:
  `#20993` (PR tools with empty/no parameters -> HTTP 400 on llama-server GGUF templates),
  `#20982`/`#20984` (Muse-Glimmer `Current date:` invalidating cache at midnight), `#20970`,
  `#20986`/`#20983`, `#20997`, `#20976`/`#20989`/`#20980`/`#20987`, `#20966` (stale freed-VRAM
  eviction).
- **Applicability: no bump, no run.** `v0.40.26` is unchanged since 12-24; none of the 12-29 items
  changes a recorded row; the tool-call/tail/parallel findings join the §6 tool-call block and the
  existing two-argument tool-call assertion remains the instrument.

**2026-12-19 - `v0.40.25-rc0` (prerelease; stable remains `v0.40.24`).** Published **12-19T09:09:59Z**,
created 07:55:59Z, `prerelease: true`; **6 commits**: `#20649` MLX NemoChonk quantized trunk import,
`#20680` `muse-glimmer-1.5`, **`#20676` llama.cpp bump to `b13494`** (`22089e2be1`, commit
12-18T22:21:43Z), `#20590` MLX draft next block behind a lone verification, `#20661` tokenize control
tokens written as text, `#20662` skip browser signin on headless Linux. `b13494` carries `#34863`,
`#31512`, `#34577`, `#33562`, `#35153`; it is **8 behind `#34768`** (first tag `b13502`) and predates
`#35021`/`#34276`/`#26460`. **Stable `v0.40.24` unchanged; 0 commits in the 12-19b window.** Installed
pin stays **0.40.6** (last recorded, not re-read by this edit). The first scan's readbacks for the
same rc: `#20671` Windows CWE-428 unquoted autostart path (triggers only when the profile path contains
a space, which `C:\Users\kevin` does not - record the registry value), `#20666` uninstaller hang,
`#20669` qwen3.8:27b-mlx 24 GB regression, open PRs `#20664` non-finite floats, `#20672`/`#20673`
tool-call collation/thinking. **Readbacks created 10:00-14:30Z (9 items, no run taken):** `#20689` PR
`fs/gguf: read 32-bit lengths and dimensions in GGUF v1` (v1 stores string/array lengths and tensor
dims as 32-bit, the parser read them as uint64 so a v1 file failed, and the old v1 test wrote 64-bit
values and encoded the same mistake - a pack-integrity readback); `#20685` + `#20686` PRs
`tools: decode / parse tool arguments containing raw control characters` (literal newlines/tabs
inside JSON strings dropped the call; `#20686` partially addresses `#20266` - same class as the
two-argument tool-call assertion we already carry in §6); `#20691` open `gemma4:31b: llama-server
segfaults (signal 139) on Radeon 890M (gfx1150, ROCm)`, 3 of ~10 prompts within 20 min, two image
prompts earlier (AMD, not ours); `#20690` server record rewrote Llama 3 metadata layer on create;
`#20688` server describe resolved manifest-list child in `/api/tags`; `#20687`, `#20684`, `#20683`
README/docs. **No bump to an rc and no run**: none of these changes our recorded rows; the existing
two-argument tool-call assertion is the instrument when a stable lands.

### 1d. Dated ComfyUI release declarations

**2026-12-19 - no release; `v0.49.3` is tag-only (release 404).** Newest published release remains
**`v0.49.0`** (12-15T01:20:26Z); tags `v0.49.1` (`0df3a9ad36`), `v0.49.2` (`7eab59be24`) and
**`v0.49.3` (`a75193d3fb`)** all answer **404** on the releases endpoint, so all three are
tag-only, and the `v0.49.3` backport PR `#18569` closed 12-18T18:33Z. **0 commits in the 12-19
window** (second scan, 12:25Z-14:30Z), **6 items created**:
- **`#18584` PR** `Compute the Qwen3.5 vision patch embed as a linear layer` (fixes `#18540`): the
  patch embed is a `Conv3d` with kernel=stride applied to single patches (exactly a linear layer);
  with cudnn disabled (which `model_management` does on every AMD card newer than RDNA2) ATen's
  native path **segfaults on ROCm 7.2 from 96 patches** and is slow elsewhere - the Qwen-Image 2.1
  RDNA3 Conv3d segfault family carried on 12-17. Needs a build containing the PR; AMD path, not ours.
- **`#18583` PR** `fix(minimax): unwrap single-element list latent in MiniMaxH3ImageModel.forward`
  (fixes `#18495`; single-element list latent `x.device` AttributeError).
- **`#18562`** (img2img `denoise < 1.0` silently returns the input image on GPU, v0.49.2) **still
  open**, 1 comment, updated 12-18T13:57Z - the same image pair (`denoise 0.65 GPU vs CPU + prompt
  ablation`) stays gated on port 8006.
- Also created: `#18582` queue taking long (no detail), `#18581` PR vectorize tile feathering + lower
  peak memory in tiled VAE decoding (RTX 5090), `#18580` Kandinsky ImageSR 2.0 Flash + original 4B
  update, `#18579` PR MixedPrecisionOps torch.compile `torch.Size` assertion.
- **Adjacent `Comfy-Org/comfy-aimdo`**: no commits; **`#157` PR** (12:27Z) raise soft `RLIMIT_NOFILE`
  to hard once at startup (ROCm) + consume sticky HIP last error + sync before VRAM teardown (fixes
  `#156`); author ran syntax-only checks, no GPU (ROCm, not our CUDA box).
**No bump and no run**: 8006 is down; the `#18562` pair (~15 min) stays gated on the server, and
`#18584` needs a build containing the PR. Every line is from `NEWS-2026-12-19b.md` §5 and
`NEWS-2026-12-19.md` §4.

## 2. Pack identity

| Field | Why it exists | Readback |
|---|---|---|
| `pack_repo` | Two packs share a name shape and a quant name (`UD-IQ4_XS-v31` is Strata's own pinned 09-30 copy, not the Hub's current layout, 2026-11-05). | `staged.json` -> `repo` |
| `pack_revision` | **The reference pack was re-converted twice after we staged it** (`7878dc9a90 -> eb0b3cc97f`, 2026-11-08) with Q4_K_M **+118 MiB**: a fresh download is different bytes under the same name. | `staged.json` -> `revision` |
| `pack_src_sha` | `.src_sha` moved `995ad96e -> 345d467b` in the same window, i.e. the **source model** moved, not only the GGUF. | Hub file `.src_sha` -> `PRIMARY=...`; `unreported` for packs that ship none |
| `pack_file_digest` | A size check cannot see a re-conversion; only the digest can. Per file: `name`, `bytes`, `sha256`. | `staged.json` -> `items[]`; re-verify with `sha256sum` before any row that claims identity |
| `pack_tensor_types` | The expert **down projection** type decides whether Strata's native kernels accept the pack (`#3699`: Q4_K downs are refused; our Qwen3.6 Q4_K_M has all 40 at Q4_K). | one GGUF header read |
| `sidecars` | mmproj / MTP / DFlash each add bytes and can be the failure: `-md` + `--mmproj` aborts every build after `#30257` (2026-11-02). | `staged.json` `items[]` for the sidecars |
| `pack_calibration_text` | **New 2026-11-15, and the reason is a number we can no longer ignore.** `2611.11079` (task-informed calibration, FragCal-DC, 2-4 bit, six dense models 1.7-8B, ten tasks, four seeds): **at two bits, task-informed calibration is worth +1.83 pp mean ten-task accuracy** over generic-text calibration; single-pass GPTQ and AWQ show only small responses at 3 bits, and at 70B both improve at 2 bits. The two controls are the load-bearing part: recovery concentrates on families included in calibration, and **deliberately incorrect answer designations retain about 90 % of the gain** (so it is real and partly circular), while **changes in reconstruction error do not consistently track accuracy gains**. That last pair is what makes this a *pack* field rather than a footnote: a size or a quant name cannot stand in for it. **Our own null is the case in point** - the 1,100-item comparison read **974/1,100 = 88.5 %** (Qwen3.6 Q4_K_M, llama.cpp) against **987/1,100 = 89.7 %** (Qwen3.8-Flash-Next Q2_0, Strata) at a **1.33 pt paired SE**, and **neither publisher declares its calibration text**, so an effect larger than both the 1.2-pt gap and the error bar sits undeclared under the tie. | the pack's own metadata (`quantize`/`imatrix` dataset field, or the card's sentence naming the calibration set); **`UNVERIFIED`** when the publisher states none - which is the record for both packs above |

**2026-11-14: the reference pack moved again, twice, and the copy on disk is now three conversions old.**
`ggml-org/Qwen3.6-35B-A3B-GGUF` -> **`52f9f9b805`** (lastModified 2026-11-12T11:11:39Z, 14 files);
`ggml-org/Qwen3.8-Flash-Next-GGUF` -> **`a3e717e662`** (11-12T11:11:49Z, 17 files);
`unsloth/Qwen3.8-Flash-Next-GGUF` -> **`f5d175de2c`** (11-13T10:49:42Z, 77 files). The staged
`baec3ebee244827cda0f4557eafa8b28f7545fa6` therefore describes bytes a fresh download no longer has, and the
11-08 measurement of what one re-conversion can do - **33 of 48 down layers moved to Q5_0, -56 % prompt throughput
at 2.5K** - is the reason `pack_file_digest` is per file. A re-stage names the new sha **and** the expert histogram.

Recorded, both re-verified on disk 2026-11-09 (sizes match `staged.json` byte for byte):

| Pack | Repo @ revision | Files |
|---|---|---|
| Reference (llama.cpp) | `ggml-org/Qwen3.6-35B-A3B-GGUF` @ `baec3ebee244827cda0f4557eafa8b28f7545fa6` | Q4_K_M 20,419,565,568 B `671e47e0…`; dflash Q8_0 421,060,800 `339030c9…`; mtp Q4_0 1,060,038,432 `606fca33…` |
| Strata (q2_0) | `ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF` @ `ed59f92082b1e93c0e96d60a8b11aab089b52f09` | Q2_0 shard 1 37,623,740,192 `69820c02…`; shard 2 28,800,138,432 `316b46f3…`; mmproj BF16 907,543,008 `b1a82259…` |

| `pack_header_read` | **New 2026-11-17.** Read the **file list and one GGUF header** (quant types, `expert_count`, whether `n_ple` exists) before anything is downloaded. The most-downloaded pack of our own reference family (**1.99 M**) is a **ternary `TQ2_0`/`TQ1_0`** set, licence `other`, whose **`-noPLE`** variants are **37 GB against 91** - the `--ple` question of 2026-11-10 answered by shipping the table separately (news 11-17, section 11). A size or a download count is not a quant declaration. | the HF file listing plus one header read; **no weight download** |
| `hadamard_folded_pack` | **New 2026-12-15.** The only public Hadamard-folded Qwen4-Exp GGUF found and loaded on llama.cpp **`b13333`**: **`jan1k/Qwen4-35B-A3B-Genesis-Hadamard-NVFP4-GGUF`**, file `Qwen4-35B-A3B-Genesis-Hadamard-NVFP4.gguf`, **43,106,810,016 B (40.14 GiB)**. The loader line reads `load_tensors_hadamard: loaded 120 Hadamard-folded weight(s) (0 inverse-lookup) using 2 rotation(s) and 4 sign vector(s)`; metadata gives `prism.hadamard.block_size = 16` (block size 16), `prism.hadamard.version = 1`, `transform = normalized-sylvester-walsh-hadamard`, `axis = input-last-dimension`, `sign_mode = explicit`, `weight_names arr[str,120]`, `sign_widths = [512, 2048]`, arch `qwen4exp`, 40 blocks, 256 experts / 8 used. The **120 folded MoE expert weights** are `blk.N.ffn_{gate,up,down}_exps.weight`. Tested **2026-12-15** on `b13333`: exit 0, answer `Paris`, **pp512 559.48 ± 68.12 t/s / tg128 36.45 ± 0.07 t/s** (one observation, internal `-r 3`). | HF listing + GGUF header + the loader log line; `--version` build id. **A declaration names the exact file sha256 below - the repo name alone is not the pack.** |
| `hadamard_folded_pack_sha256` | **New 2026-12-15.** The tested pack's sha256 is **`10914727f24d9b658950e751eb4d094cf3e729f64f39521c47d0103c193fa980`** (matches the HF LFS oid; 43,106,810,016 B). The exact `#34647` "V6-Clean 2.5 bpw H512" pack named in the PR was not publicly locatable (HF search and the PR reviewer both found no public file), so this is the public folded pack that was tested, not the PR's own file. | `sha256sum` of the loaded GGUF; HF LFS oid |
| `hadamard_folded_pack_limits` | **New 2026-12-15.** What the load does **not** establish. This pack folds **120 MoE expert weights** (`ffn_{gate,up,down}_exps.weight`) and does **not** fold `attn_qkv_gate.weight`, so `#34647`'s second hunk (accepting `attn_qkv_gate` as a foldable kind) was **NOT exercised**; only its first hunk (accepting `LLM_ARCH_QWEN4EXP` in `load_hparams_hadamard`) ran. **Numerical equivalence is untested** - the PR author also calls it smoke-only - so a load is not proof of parity and a rate row cannot quote this pack as a validated model. | the pack's `weight_names` list against the `#34647` diff; `llama-perplexity --kl-divergence-base` (unrun here) |

**2026-12-15 - the tested Hadamard-folded Qwen4-Exp pack, and the two things it does not prove
(`results/qwen4-b13333-2026-12-15.md`).** `#34647` (merged 01:05:34Z, first tag `b13327`) enables
Hadamard-folded Qwen4-Exp weights, and `b13333` carries it. The public pack tested was
`jan1k/Qwen4-35B-A3B-Genesis-Hadamard-NVFP4-GGUF` at sha256
`10914727f24d9b658950e751eb4d094cf3e729f64f39521c47d0103c193fa980`: **40.14 GiB**, arch `qwen4exp`,
**120 folded MoE expert weights**, **2 rotations and 4 sign vectors**, **block size 16**, and the
loader logged `load_tensors_hadamard: loaded 120 Hadamard-folded weight(s) (0 inverse-lookup) using 2
rotation(s) and 4 sign vector(s)`. On `b13333` it answered `Paris` (exit 0) and benchmarked
pp512 559.48 ± 68.12 t/s / tg128 36.45 ± 0.07 t/s (one observation, internal `-r 3`). Two limits
bind any row: **`attn_qkv_gate` folding was NOT exercised** (the pack does not fold
`attn_qkv_gate.weight`, so only the hunk that accepts `LLM_ARCH_QWEN4EXP` ran), and **numerical
equivalence is untested** (smoke-only per the PR author; no KL or task comparison was run). A load
is evidence that the folded weights parse and answer, not that the pack is numerically equivalent to
the unfolded model or that both `#34647` hunks work. The pack was deleted after the test, so a
re-test is one `hf download`.

**2026-12-29 - Qwen4 pack revisions pinned: the Unsloth v3.5 README-only move and the new Xylolabs GSQ-RCO quants
(`docs/evidence/hf-qwen4-v35-and-xylolabs.md`).** `unsloth/Qwen4-35B-A3B-GGUF` moved **`61e125a455 ->
e1bd2361e113`** (12-29T06:20:50Z, three "Update README.md" commits): **README-only** - 71 files at both revisions,
the recursive tree diff is README.md only (16,223 -> 16,814 B), and the Dynamic v3.5 payload is unchanged with the
same payload hash (UD-Q4_K_XL shard 1 25,096,552,544 B `a890a0e1...`; UD-IQ2_XXS shard 1 12,396,617,824 B
`ec9685f9...`; shard 2 11,520,258,240 B `419b9385...` in both) - **pinned revision `e1bd2361e113`**.
`Xylolabs/Qwen4-35B-A3B-GSQ-RCO-GGUF` moved **`0af6be4973 -> 28b8dd1b17c4`** (12-29T02:01:22Z), adding
**IQ3_M 18,172,199,168 B (18.17 GB)** (`f639c184...`) and **IQ4_XS 20,323,000,576 B (20.32 GB)** (`48d04a8a...`),
24 files; the **claim-time refresh (~19:45Z, latest wins)** reads **`2b358cf30fb1`** (14:42:59Z, "add the importance
matrix"), 25 files adding `Qwen4-35B-A3B-GSQ-RCO.imatrix.gguf` 389,173,984 B (`6158f3f7...`) with `.gitattributes`
and `MANIFEST` updated and **every weight GGUF, IQ3_M and IQ4_XS included, byte-identical** to `28b8dd1b17c4` -
**pinned revision `28b8dd1b17c4`** (latest `2b358cf30fb1` at claim time). **Strata import block**: `#12233` (open)
Unsloth Qwen4-35B-A3B v3.5 not recognized - import exit 5 `unrecognized_or_unsupported_model_variant`, Qwen4 pins
still match the pre-v3.5 payload, shard 1 24,719,106,144 -> 25,096,552,544 B, 911 descriptors compared with two
types changed (`output.weight` Q6_K -> Q8_0); `#12236` (open) UD-Q8_K_XL fails to load ("native head: expected a
natively supported output.weight", output.weight BF16). **Our 12-28 v3.5 staging is blocked in the Strata app
import** on v0.2.45 / 0.1.97; llama.cpp may load it, Strata cannot. **v3.5 docs table/KL** (HN 51089856): first
model Qwen4-35B-A3B; UD-Q2_K_XL 15.7 GB, UD-IQ3_XXS 16.8, UD-IQ3_S 17.9, UD-Q3_K_XL 18.9, **UD-Q4_K_XL 24.5 GB**,
UD-Q5_K_S 25.2, UD-Q6_K 28.3, UD-Q8_K_XL 39.9 GB; **KL 0.0096 UD-Q4_K_XL**; strongest on Terminal Bench 4.1,
thinking length closest to FP8. HF sweep: **555 GGUF repos created (6-page lower bound back to 12-28T12:54Z)**,
135 axis-keyword hits, none recommended; all other tracked packs unchanged, `strata-engine/Qwen3.8-Flash-Next-Strata`
unverified (401).

**2026-12-30 - no declaration made: the 12-30 HF creations from the release poll were recorded, not staged
(`docs/evidence/hf-1230-packs.md`).** The 2-hourly release poll `logs/release-poll-new.md` (2026-12-30 00:05 PST /
08:05Z) surfaced eight 12-30 HF creations; each was re-read through the Hugging Face API at **claim time
2026-12-30T09:15Z UTC** (`gated: false` for all eight, none 404) and **nothing was downloaded or staged**, so **no
pack_revision pin is added** here. Recorded with revision shas: `Eyesix/Muse-Glimmer-1.5-30B-eoc-GGUF`
`8d59877d3b71` - **GGUF stageable** (1 GGUF, `Muse-Glimmer-1.5-30B-eoc.gguf` 10,384,134,400 B, 2.982 bpw claimed);
`loyaltdsgrdg/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF` `b431d85ae336` - **GGUF stageable** (GSQ-RCO GGUF quants
IQ2_S/3_S/3_XXS/Q2_K_XL/UD-IQ4_XS/Q2_K_XL/Q3_K_XL/Q4_K_XL/Q5_K_XL/Q8_K_XL pairs + mmproj BF16 + LoRA);
`SleeeepyZhou/Qwen4-35B-A3B-Core-6B-Uncensored` `3eee92a789c6` - **empty repo, not stageable** (only
`.gitattributes`, README 404); `yangyang686/NemoChonk-Nano-95B-oMLX-turbo` `085cea370c69` - **non-GGUF** (oMLX patch
Python code only, no weights); `xolang/xo-atlas-95b-a3b-mxfp4` `997d2b7eece4` - **non-GGUF** (MXFP4 safetensors +
xollm runtime, 53.57 GB); `sanlux/Qwen4-35B-A3B-Uncensored-MXFP8-Basalt` `72501ce16b63` - **non-GGUF** (single
`.basalt` 61,741,666,707 B); `rSalone/Agent-Venus-125BA6B-uncensored-85GB-GGUF` `9991d8a3b968` - **GGUF-named but
no GGUF file present at claim time** (README only, not stageable yet); `intel-ai/Inkling-2-Small-MXFP4-AutoRound`
`cd320c8906ab` - **non-GGUF** (24 MXFP4 safetensors shards, 374.8 GB). Neither stageable candidate is downloaded or
queued by this edit.

**2026-12-31 - no declaration changed: the AtomicChat/Qwen4-35B-A3B-GGUF card-only revision move and the 12-31 sweep
clusters were recorded, not staged (`docs/evidence/hf-atomicchat-card-move-and-sweep-clusters.md`).** A live Hugging
Face API read at claim time (**2026-12-31T19:50-19:58Z UTC**) confirms `AtomicChat/Qwen4-35B-A3B-GGUF` moved
**`d6be179a3b6b -> 8e0c58c2d6f9e7d6702cf4b4e00803530802c250`** (lastModified 2026-12-30T19:28:28Z, ungated, 161
files, **221 tree entries, total 1,052,473,529,970 B unchanged**); commits `7b3fe564f4` and `8e0c58c2d6` both say
"Update the app link in the model card" and touch `README.md` only (four link URLs changed from atomic.chat to
github.com/AtomicBot-ai/Atomic-Chat at `7b3fe564f4`, then reverted at `8e0c58c2d6`), so the tree at `8e0c58c2d6f9`
is byte-identical to `d6be179a3b6b` across all 221 entries and **no GGUF or other weight changed** - a sha test sees
the move, a size test does not. Every other tracked pack matched by sha + lastModified at claim time (unsloth
Qwen4 `e1bd2361e113`, strata-engine Qwen4 `7075570aadec`, ISTA Qwen4 `5b8788d17dd2`, unsloth Inkling `8078d149286e`,
strata-engine Inkling `5623ceb47d7a`, ggml-org Qwen3.6 `52f9f9b8052f`, ggml-org Qwen3.8 `77ee938bb701`, unsloth
Qwen3.8 `f5d175de2cf7`, Xylolabs `2b358cf30fb1`, Fermion/paulccg/shurenberg23 Neutrino-2 `1c3d929300a9` /
`9e3823348611` / `e46a18d06103`); `strata-engine/Qwen3.8-Flash-Next-Strata` returned **401 Unauthorized** again
(**unverified**, third consecutive scan - not "unchanged"). The created-in-window sweep (new-1000 page, 12-30T08:53Z
-> 12-31T14:28Z, 1000 cap = lower bound) clusters: **Qwen4 13, Muse-Glimmer 13, DeepSeek 12, MiniCPM 8, Strata 4
(new `Asystemoffields/*-StrataMoE` family: Qwen4-35B-A3B, Qwen3.6-35B-A3B, DeepSeek-Coder-V2-Lite, DeepSeek-V2-Lite),
Xylolabs GLM-5.4-Basalt, Dory2.0 4B CPU ports** (MattBright `84d96f0fc6b2`, AegonInfer), plus Gemma 8, Qwen3.8 5,
NemoChonk 3, Ling 3, Inkling 3, Hy4 3, Cascade 1; all unmeasured derivatives with 0 downloads, none recommended
(Dory2.0 4B has no installed engine path: llama.cpp `#32766`, Strata `#11173` open), **no download taken** and **no
pack_revision pin changed**.


## 3. Memory contract

The reserve, the resident budget and the cache are **requests**, not conditions: the engine clamps or grants a
different number and still reports itself healthy. Every one of these needs the declared value *and* the granted
value.

| Field | Why it exists | Readback (0.1.47 log text) |
|---|---|---|
| `pagefile_mib` / `commit_limit` / `free_commit_at_start` / `free_commit_after_load` | Commit, not RAM, is the binding gate: 25.7 -> 0.84 GiB free commit under one resident arm while free physical read 15 GiB (2026-10-22). Strata `#4605` hit 93 MB of commit left. | CIM `Win32_OperatingSystem` `TotalVirtualMemorySize`/`FreeVirtualMemory` |
| `resident_declared_gib` / `resident_granted_gib` | `--resident-budget-gib 16` measured as **5.29-10.18 GiB granted**, and granted - not declared - is what moves prefill (+21.4 tok/s per GiB, 2026-10-27). | `FileExpertSource: --resident-budget-gib %.2f exceeds available %s (%.2f GiB minus %.0f GiB headroom and a 0.25 GiB margin): %.2f GiB` |
| `expert_cache_declared` / `cache_granted_slots` | Rule 3 of the gate: a declared `--expert-cache N` is not a cap (`#3693` overshoots to 5,118 slots, `#3692` under-fills). | `strata generate: expert cache %lld slots, %.2f GiB of VRAM; policy is …` and `expert cache auto: %.2f GiB free, %d MiB reserved (+%lld MiB for the draft head) -> %d slots` |
| `vram_reserve_mib` | A reserve is a ~1:1 tax on the cache (900 MiB bought 3,000 slots against 2,000 MiB's 2,168) and a **contract against WDDM paging** the engine never re-checks (`#4516`). | **not in `--help` on 0.1.47** (see §8); read from the argv echo and `strata serve: VRAM %lld MiB kept free: …` |
| `file_tier_line` | 0.2.12 stopped counting the engine's own memory as free and stopped switching 12 GB cards onto the file cache (3/3 starts on 0.2.11, 0/3 on 0.2.12). Rows on either side of that are different configurations. | 0.1.47: `strata generate: the file tier reads through the file cache (STRATA_UNBUFFERED_LOAD=%s ignored: …)` |
| `expert_read_mode` | **New 2026-11-15.** *File mapping* or *unbuffered*, declared, because two Windows measurements now point opposite ways and the variable they disagree over is free RAM against the working set. llama.cpp `#3059` (2026-10-18) **gained +26.3 %** decode by keeping the unbuffered initial load and then **reopening the shards so later expert reads are served by the Windows file cache** - a 64 GB-RAM box with a 16 GB card. Maya `#995` (11-15T12:42:16Z) is the other direction: misses read through the GGUF mapping stayed in the working set, the host thread sat in `GgufExpertSource::assemble`'s memcpy, so it reads misses **unbuffered** (`FILE_FLAG_NO_BUFFERING`, as its Linux `O_DIRECT` path already did), uses that for `copy_blob()` on the prompt path, and **releases the mapped pages after the RAM-tier copy** (`VirtualUnlock`, mirroring `posix_fadvise(DONTNEED)`; `MAYA_EXPERT_DIRECT=0` keeps the mapping). Result on that report's own box - RTX 3090 24 GB, 32 GB RAM, Q5_K_M **112 GB**, 65,536 context - a **27,908-token prompt stalled every time and now answers in 185 s**, follow-up turn 7 s, default answers unchanged; not tested on Linux, AMD or `--bench`. **This box is the boundary case: 63.46 GiB RAM against a ~66 GB pack**, so the two results stop contradicting each other once the mode and the free RAM above the working set are both written down. | the tier line above (`... reads through the file cache` vs unbuffered); the declared env value; free physical at start against the pack's on-disk bytes |
| `engine_memory_report` | `#5570` decomposes a 16 GB card and finds a **2.03 GB `scratch`** region the layered line omits - 12 % of the budget, invisible to both `nvidia-smi` and the gate. Three engines now disagree with the OS by 4-8x, 100 % and 12 %. | **`unreported` on our line**: the 0.1.47 binary has no user-facing memory report and no `scratch` line (§8). Record `nvidia-smi` in-use, the `Shared Usage` counter delta and the engine's own sizing lines instead |
| `free_vram_per_request` | 0.1.46 drove a card to 0 MiB free and spiralled verify windows 61/49/28/13/0 MiB (`#3952`); `#4474` shows auto-sizing and grant disagreeing in one process. | `strata serve: VRAM %lld MiB kept free: … %lld MiB free now, prompt chunk %lld` |
| `commit_at_ready` | **New 2026-11-15: admission is not residency.** A row that passes the 8 GiB commit floor can still
leave ~5 GiB once the engine is resident: five starts of a 20.4 GB pack with `--cpu-moe` admitted at **25.5-27.2 GiB
free** and fell to **4.43-5.80 GiB at ready**, with VRAM from 10,368 free to **6,701**. A gate read only before a load
cannot see this, and a second start straight after would be admitted into the remains of the first. Read commit **at
ready** and **at ready + 60 s**, and declare both. | `Get-CimInstance Win32_OperatingSystem` -> `FreeVirtualMemory`
before load, at ready and 60 s later |
| `wddm_shared_usage` | Under WDDM every page-locked GPU-mapped buffer is charged to a ~half-of-RAM segment that commit cannot see; 17.8 GiB measured on this box (2026-10-22), and registration succeeding is not residency acquired (2026-11-04). | perf counter `GPU Adapter Memory\Shared Usage` before and under load |
| `strata_vram_free_device` | **New 2026-12-14.** `STRATA_VRAM_FREE=device` on 0.2.31 refuses start by ~0.01 GiB, and the default path leaves ~600 MiB of an 8 GB card unused with the expert cache clamped to ~3,230 slots (`#9733`). Declare the requested and granted VRAM ceiling and the slot count; an arm that starts with `device` or reports the clamp is a different cache. | start log; `STRATA_VRAM_FREE`; granted slots line |
| `reserve_both_ways` | **New 2026-11-17.** The reserve is a **two-sided** rule, not a floor. On 0.1.60 a reserve of **700** lets the expert cache finish **above its own auto estimate** (8,106 slots where auto said 6,222) with 0-379 MiB free and decode at **0.2-42 tok/s**, while **1,500** keeps it below and reads 97-139; a second card at **1,024** is clean (`#6128`). Our 2026-11-01 "900 beats 2,000" was engine **0.1.47** and a 1:1 cache tax - at 0.1.60 the same lever has a **lower bound**, and the condition to declare is `final cache <= auto estimate`, read back, not the MiB asked for. | the `expert cache auto: … -> N slots` line against the `expert cache %lld slots` grant |
| `cast_buffer_pin` (ComfyUI arms) | **New 2026-11-15 - a covariate *and* a symptom.** `#17122` and its fix `#17123`: since `#14372`, `reset_cast_buffers()` runs only when `aimdo_enabled` is true (its only remaining call site is inside `if comfy.memory_management.aimdo_enabled:` in `execution.py`), so without aimdo **`LARGEST_CASTED_WEIGHT` holds the largest lowvram-cast weight until the end of the prompt** - and because safetensors are mmap'd, that one small weight keeps **the whole file mapping** resident. Measured, not theorised: LTX-2.5 on an RX 9070 XT / ROCm 7.2 / 32 GB RAM with a **15.4 GB int8** Gemma 4 text encoder loaded partially - **one 15 MB `Linear` stayed referenced and pinned ~13 GB of the encoder's mapping** (`/proc/<pid>/smaps`) while `current_loaded_models` was **empty**; the DiT then loaded at **~200 MB free** and stalled in `copy_` -> `memcpy_and_sync` with `page allocation failure` in `svm_range_restore_work [amdgpu]`, at **3 % GPU for 10+ minutes**. The fix runs `reset_cast_buffers()` after each node on the non-aimdo path too, and **its acceptance is pixel-identical output** - "Qwen-Image-2.1 t2i and edit: pixel-identical output" - beside LTX-2.5 going from stalled to **100 s** and LTX-2.3 112 -> 90 s on v0.41.3 / ROCm 7.2 / torch 2.14. **State the precondition: this report's is `aimdo_enabled=False` (ROCm), and our image arms run the aimdo-enabled path**, so it is not our failure mode by name. What transfers is the **symptom pair** - a stall at a few hundred MB free with near-zero GPU utilisation, and a pin whose size is the *file's mapping*, not the tensor's - and the reminder that three ComfyUI memory defects in one month each had a different mechanism and each passed our floor. | `aimdo_enabled` from the server log/argv; at the stall: free VRAM/commit, GPU utilisation, whether `current_loaded_models` is empty; Linux: largest `smaps` mapping against the largest cast weight - on Windows, process private bytes at ready against the file's on-disk size |

## 4. Prompt path

| Field | Why it exists | Readback |
|---|---|---|
| `prompt_tokens` | The chunk optimum is a function of prompt length; `--prefill auto` cannot exceed 8192 by construction (`#4683`) and a rung that does not name its prompt length is unreadable (2026-10-30). | the request's own token count |
| `prefill_declared` / `chunk_granted` / `clamp_line` | Rule 1 of the gate. The chunk bends to fit the cache: `WARNING: prompt chunk 5376, not 8192: CUDA1 has 1128 expert-cache slots` (`#4261`). | `strata generate: prompt chunk auto: %lld tokens`; clamp line as quoted |
| `auto_cap_tokens` | **New 2026-11-17.** Report the **granted** cap beside every prompt rate. The same card auto-capped at **17,664 on 0.1.59 and 17,920 on 0.1.60**, and the step at the cap moved one thread's four cells **+6.2 % / +19.7 % / -9.3 % / -9.3 %** (`NEWS-2026-11-17`, section 2). **Never compare prompt lengths across two engines whose auto caps differ** - the cap is a step, not a slope - and the 11-16 A/B design (16K / 20K / 40K) is **conditional** on this field being read first. | the same `strata generate: prompt chunk auto: %lld tokens` line `chunk_granted` reads; quote it in every row that states a prompt rate |
| `prefill_borrow` | The loan our 10-27 and 10-31 ladders measured from the outside is a **switch**: `--no-prefill-borrow` is a literal in the 0.1.47 binary (2026-11-09). | argv; `--help` does not list it |
| `prefill_cpu_share` | **New 2026-11-09.** The 0.1.47 binary states that the CPU share is **ON by default for prompt chunks below 1024 tokens** and that *"answers can differ slightly from 0.1.40.3, mean KL ~0.004"*; `STRATA_PREFILL_CPU_SHARE=0` turns it off. Any arm whose chunk clamps to 512 is a different-text arm. | binary string `prefill: the CPU share is ON by default for prompt chunks below 1024 tokens …`; value from the environment |
| `lend_region` | Rule 2 of the gate. `0 of 790` in RAM at every rung 2-16 GiB because the ranked set eats the whole budget; 1.02 GiB of lend needs ~31.7 GiB resident (`RESIDENT-ABOVE-8-2026-11-01.md`). | `strata generate: WARNING: a prompt chunk of %lld tokens lends %lld cache slots to the prompt path, but only %lld of their experts fit in RAM … (#669)` |
| `prefill_ring` / `prefill_ring_auto` | **New 2026-11-15.** Our prefill arms have never recorded the ring size, and Strata `#6020` (11-15T11:15:04Z, *"Optional benchmark-based autotuning for prefill ring size"*) measures what that omission is worth: **`--prefill auto` chose a 96-slot ring, and `STRATA_PREFILL_RING=512` gave +23.1 % at 4K and +24.2 % at 16K** - medians **763.0 -> 939.5** and **974.9 -> 1210.9**, plus one 64K pair **992.0 -> 1219.1 (+22.9 %)**; decode 41.9 -> 43.6 with **no decode claim**. The method is the part to copy: **three interleaved A/B rounds, a fresh engine per arm, one variable**, Windows 11 26H2 build 26300.9974, RX 7800 XT HIP gfx1101, engine 0.1.59 `712fec6b4297`, UD-Q2_K_XL at 262,144 with `--kv int8`. **It is not our backend** (HIP on Windows AMD, not our CUDA card), so the number is a **predict-and-check**, not a result here - and 23 % prefill is larger than most effects this lab has chased, which is why the field costs one line now rather than after the bump. **The arm that sets it rides the gated engine bump** (0.1.59); until then both halves are `unreported` on 0.1.47, and the check before the first arm is `strings -a strata.exe` for a `STRATA_PREFILL_RING` literal - the same check that settled `--prefill-borrow` and `STRATA_KVA` (§8), not yet run for this string. | the log line giving the ring chosen under `--prefill auto` (96 in that report) and the environment's `STRATA_PREFILL_RING`; `unreported` on 0.1.47 until the strings check is run |
| `ubatch` / `batch` | llama.cpp rows: `#31504` makes a different `-ub` a different answer; the `-b 512 -ub 512` load fix was a ubatch change. | llama.cpp launch echo |
| `batch_slots` | `--batch N / --slots N` is opt-in and takes VRAM like a second session; our serving is one slot. | `--batch N / --slots N` in argv, `docs/BATCHING.md` |
| `prompt_cache_reused` / `checkpoints` | `--prompt-cache-every` is a no-op below the chunk size, and the deepest checkpoint carries the previous turn's tail, so reuse can silently be 0 (`#4206`, 2026-10-26). | per-request `reused = N`, `N checkpoints` |
| `append_cost_ms` / `append_reread_tokens` | **New 2026-11-17.** Agent turns are **appends**, and engine 0.1.60 re-reads **16,754 tokens of a 66,977-token conversation on a 9-token append** - one whole equal chunk - because `equal_chunk()` derives its chunk size from the token count, so every boundary moves (`#6136`). Two switches bound it: `STRATA_PREFILL_EQUAL=0` takes the re-read to **1,697 tokens**, and adding `STRATA_PREFILL_CPU_SHARE=0` to **161**; append is **still +79 % over 0.1.54** because of a fixed ~1.5 s resume cost. **A bump row that reports first-read speed and not append speed reports the half that improved.** | the append's own re-read count and wall time, plus both switches as set (`STRATA_PREFILL_EQUAL`, `STRATA_PREFILL_CPU_SHARE`) |
| `first_request_ttft_before_warmup` | The first request after a load reports ~99 tok/s prefill and the second 50-60 because the second hits the prompt cache: **a warmed prefill row measures cache reuse** (2026-10-20, reproduced three times). | first probe, before any warm-up |

## 5. Speculation

| Field | Why it exists | Readback |
|---|---|---|
| `drafter` | Auto picks MTP on the all-cards split, DFlash2 is Auto for `UD-IQ4_XS-v31` only, and `mtp_ready()` silently strips `--mtp` when its probe fails (`#5395`, `#5388`: 43.4 vs 64.1 tok/s). | `Drafting: <mode>` line; a stripped flag must be caught in argv |
| `spec_n` / `draft_conf_in_force` | Auto picks 0.35 where the logged slot count prescribes 0.5 (66.7 -> 71.1 tok/s, 58.4 -> 67.0 % acceptance, `#5213`). **Declare the value in force, never "auto".** | `--spec N`; conf from the log or the launch file |
| `suffix_draft` / `lookup_chain` | Prompt lookup drafts grow the window by 2 and change what is compared. | argv |
| `drafts_accepted` / `offered` | **Every speculative row carries the pair.** Healthy turns sit at 65-85 %; a run stuck at 98.9-99.3 % for minutes preceded a collapse (`#4402`). Warn above ~98 %. | `%-24s %lld windows, drafts accepted %lld of %lld` |
| `mtp_dir_quant_bytes` | The drafter's own quant moves acceptance; the head is 1.06 GB at Q4_0 against 3.74 GB at BF16 on our reference pack. | `staged.json` sidecar entry |
| `verify_window_mib` | A 12-token verify window (110.2 MiB of device buffers) faults deterministically where 0.1.54's 5-token window (69.7 MiB) works (`#5449`). | VRAM readback at load |
| `spec_kernel` | **New 2026-11-15.** The verify step has a name, and it is what prices speculative decoding: `#31533` *"CUDA: few-row MMQ for BS 2-24"*, merged **2026-11-12T13:12:46Z**, commit **`0fb8f1577`**, **in `>= b12359` and not in `b12208`** (`b12208` -> behind 134; `b12359` and `b12383` -> behind 0). Steps of 2-24 tokens read each weight once; a one-token step takes a different kernel this PR did not touch, which is why the effect appears only with a drafter and shows nothing at one request. A speculative row therefore names its build **and** whether that build carries the kernel. | `--version` build id + `gh api repos/ggml-org/llama.cpp/compare/0fb8f1577...<tag>` -> `behind 0` / `behind N` |

**2026-11-15: our 2026-10-08 MTP row is re-priced as a pre-`#31533` row. It is not retracted - it is dated.**
The row read **+31.2 % per token, -7.3 % wall, +21.7 % tokens, accuracy unchanged** (letters only, which §6 already
bars from being quoted as determinism) on **b11461**, and b11461 predates the kernel: `#31533` merged
**2026-11-12T13:12:46Z**, and `b12208` is **behind it by 134 commits**. The published benchmark that prices the
kernel is properly interleaved - two builds taking turns, GPU cooled to 50 °C before every run, each figure the
median of five, RTX 3090 24 GB, temperature 0, one slot - and reads **27B with MTP: 45.1 -> 68.5 (+52 %) at the short
prompt and 46.5 -> 71.9 (+55 %) at the long one on `v1.0.0`, against +11 % / +17 % on pre-v1 (build 12199)**, with
**draft acceptance unchanged at 32-33 %** (9B: 96.5 -> 122.3, acceptance 27-28 %). Acceptance flat while wall clock
halves means the gain is the **verify step getting cheaper**, not the drafter guessing better - the opposite of where
our row looked for its value. So the honest re-pricing is: on a build **>= b12359**, an acceptance of ~33 % is
predicted to **pay** wall clock instead of costing it. That is a prediction about this box and it is not a result;
**the test is two starts on one build >= `b12383`** (also the first tag with `#31775`, §12), one model,
`--spec-type draft-mtp` off and on, the same prompt, reporting **accepted/offered** and wall clock. Two facts from
the same page bound what any row may claim: **one request at a time is unchanged** (within 2 %, and the runs of one
build spread wider than that), and the **14-22 % no-MTP gain needs four concurrent requests** - our arms are
`--parallel 1`, so that gain is out of reach and is a reason *not* to chase the version for a throughput ladder. MTP
cost **+1,490 MiB** on the 27B, and a **separate 0.8B drafter made that model slower** (30.7 against ~40 tok/s) at
under half its guesses accepted.

**MEASURED 2026-11-15, and the row inverts.** Five starts on `b12383` (`1.0.0-dev`, build 12383, commit
`c56be864f`), our own pack, **446-token prompt**, greedy, `n_predict 256`, one slot, `-ngl 99 --cpu-moe
--load-mode none -t 8 -c 8192 -b 512 -ub 512`:

| arm | wall s | gen tok/s | prefill ms | accepted / offered | graphs reused |
|---|---|---|---|---|---|
| MTP **off** (2 starts) | 5.9805 / 5.9955 | 46.78 / 46.66 | 527 | — | 254 |
| `draft-mtp` (3 starts) | 5.4269 / 5.3732 / **5.3534** | 53.72 / 53.36 / **54.68** | 643 | **161 / 279 = 57.71 %** | 90 |

**-10.08 % end-to-end wall, +11.21 % throughput, -13.35 % generation time, +15.42 % generation tok/s.** Within-arm
spread **0.25 %** (off) and **1.37 %** (on); the ranges do not overlap - the slowest `draft-mtp` start is still
**0.554 s** faster than the fastest MTP-off start - and the third start was the fastest of the three, so it is not a
warm-cache artefact. So the 2026-10-08 row (**+31.2 % per token, -7.3 % wall**, `b11461`) was **a property of that
build**, and the wall tax we quoted for five weeks is not a property of MTP on this card.

Three things this row also found, none of them in any earlier note:
- **The drafter costs prefill time: +21.9 %** (527 -> 643 ms on 446 tokens), which is why the end-to-end gain
  (-10.1 %) is smaller than the generation-phase gain (-13.4 %). A short prompt hides it; a long one would not.
- **The drafter costs ~1,043 MiB of VRAM** (4,201 -> 5,243 MiB at ready, 5,455 after) and ~1.1 GiB of commit.
- **Batching is visible**: `graphs reused` 254 -> **90**, i.e. 91 steps for 256 tokens = **2.81 tokens per step** -
  the first direct instrument we have had for "the verify step got cheaper", which is what `#31533` is.

**What this row may not claim.** Not an attribution to `#31533`: the commit is **contained** (`compare/0fb8f1577...b12383`
-> `ahead_by 41, behind_by 0`), but **no pre-`#31533` arm ran today with this prompt**, and the `b11461` row differs in
build, prompt, sampler and harness, so nothing is subtractable. Not the published **+52 % / +55 %** (27B on a 3090 at
32-33 % acceptance) - here acceptance is **57.71 %** with the family's own MTP head. Not a quality or determinism
claim: the two MTP-off starts are text-identical (1,289 chars) and the three `draft-mtp` starts are text-identical
(1,454 chars), but **off and on diverge within the first sentence**, so this is a §6 speed row and nothing else.

**Follow-up 2026-11-16: the win survives a long prompt, and the sign is set by ACCEPTANCE, not by length.** The 446-token
row above predicted that a long prompt would flip the sign, because the drafter's prefill tax grows with the prompt. On the
**19,717-token** prompt it did not: **-7.05 % wall** (21.075 -> 19.591 s), prefill **+6.03 % (+941 ms)**, decode
**-44.5 % (-2,420 ms)**. The prediction was wrong twice and both errors are the same error: **acceptance was 97.94 %
(190/194)** on that prompt against **57.71 %** on the prose one, because a numbered list is predictable and prose is not.
Two-point fit on the tax - **~97 ms + 0.0428 ms/token** - puts the crossover at ~**14,100** prefill tokens at prose
acceptance and ~**54,000** at 98 %. So: **every MTP row declares prompt length AND acceptance/offered**, because the two
together decide the sign, and "MTP pays" is meaningless without both.

| `verify_quant_types` | **New 2026-11-17.** Name the drafter's **verify-path quant types** in every speculative row. On **SM120 - our card** - IQ-quant `mul_mat` is **not batch-invariant at n = 5 and n = 8**, which is exactly what a verify window produces, and three independent reporters reproduce it (5080 Laptop, 5090, 5060 Ti, `#28111`); forcing 2 warps fixes it at a cost. Our llama.cpp rows are **Q4_K_M**, so nothing recorded is invalidated - but a gated ISTA `IQ2_XXS` pack is the affected class, and a speculative row on one would carry this field. | the launch echo plus the drafter config: verify window length and the quant types of target and drafter |
| `dflash2_drafter_sha256` | **New 2026-12-16.** A DFlash2 row names the **bytes of the drafter GGUF** it actually loaded, because two files with the same quant name and the same size class are different taps: the published 12-09 GGUF (`foobarbif/Qwen4-35B-A3B-DFlash2-GGUF` rev `90c21e219ee5`, 431,124,512 B, sha256 `1e439e77...704a`) carries **no** `dflash.target_feature_tap` key, while the same `RadixArk/Qwen4-35B-A3B-Dflash2` safetensors (`162f0a55c9d0`, `model.safetensors` 790,326,352 B, sha256 `50dd263e...dc9d`) converted with the **b13385** converter (`451ada150`, `convert_hf_to_gguf.py --outtype q8_0`) yields 81 tensors / 420.2 M params / 431,124,192 B, sha256 **`78d6904e28d12fa7ffe98903615c22e4bfc6edd4e33507de6a5d06566929e29b`**. A rate without the hash cannot say which branch it measured. | `sha256sum <drafter>.gguf`; the converter's `--outfile` output and tensor count |
| `dflash2_target_feature_tap` | **New 2026-12-16.** `#33695` (first tag `b13382`) reads the draft GGUF's `dflash.target_feature_tap`: `attn_input` takes the attention-input head (`attn_mix` -> `attn_input` for a Qwen4-MoE target, `conversion/qwen.py`), and **a missing key stays on the default `layer_input` path**. On b13385, same greedy prompt/flags, 3 runs each: **`attn_input` 50.071 t/s, draft acceptance 300/522 = 57.47 %**; **`layer_input` (published 12-09 GGUF, no key) 45.198 t/s, 285/627 = 45.45 %** (+10.8 % generation, +12.0 pp acceptance for `attn_input`). `--override-kv dflash.target_feature_tap=...` does **not** reach the draft model's metadata (tested: no effect, and a bogus value did not error). Declare the key's value as read from the draft GGUF header, never inferred from the target. | GGUF header dump of the draft file (`dflash.target_feature_tap`), plus the loader line: a target without attention inputs throws `DFlash: the draft reads the attention input, which this target does not expose` |
| `dflash2_draft_n_max` | **New 2026-12-16.** Draft depth is a declared field, not "auto": llama-cli's default is **3**, and the **1..7 ladder** on the b13385 `attn_input` drafter (3 runs per arm, same greedy prompt/flags) reads **1: 40.92, 2: 45.91, n_max=3: 50.95-51.78 (three sessions), 4: 49.65, 5: 49.97, 6: 50.33, 7: 50.72 t/s**. **n_max=3 is the measured best**; 1 and 2 are clearly slower (-19.7 % / -9.9 % vs same-session 3); 4-7 cluster within session-to-session noise (~1.6 % spread on 3). Acceptance denominators differ by depth (89/111 at 3, 92/136 at 4, 100/174 at 7), so an acceptance % is not comparable across n_max. | `--spec-draft-n-max N` in the launch echo; accepted/offered per run |

**2026-12-16 - the DFlash2 drafter's tap, draft depth and GGUF hash (`results/qwen4-b13385-2026-12-16.md`).**
The b13385 measurement produced three declaration facts the template did not carry, all on our Qwen4-35B-A3B
Q4_K_M target with `--spec-type draft-dflash2` at greedy, 128 generated tokens, 3 runs per arm:

- **Hash.** The b13385-converted drafter is sha256 **`78d6904e28d12fa7ffe98903615c22e4bfc6edd4e33507de6a5d06566929e29b`**
  (431,124,192 B, 81 tensors, 420.2 M params). The published 12-09 GGUF is 431,124,512 B and differs by
  metadata, not tensors: it has **no `dflash.target_feature_tap` key**.
- **Tap.** The b13385-converted Qwen4 drafter is **`attn_input`** (its header carries
  `dflash.target_feature_tap=attn_input`); the **published 12-09 GGUF is `layer_input`** because it lacks the key -
  45.45 % acceptance against 57.47 % for `attn_input`, 45.198 against 50.071 t/s. Do not assume the published file
  exercises the `#33695` branch.
- **Depth.** **`n_max=3` is the measured best** (50.95-51.78 t/s across three sessions), 1 and 2 clearly slower,
  4-7 within noise.

**The warning these numbers carry: one prompt, one seed, 128 tokens.** Every figure above is one greedy prompt at
one seed for 128 generated tokens, 3 identical runs per arm - deterministic per arm, but it says nothing about
quality, nothing about another prompt, and nothing about another seed. The DFlash arms differ from plain greedy
text and `attn_input` differs from `layer_input` text; that is an observation, not a quality verdict, and a row
must not quote one-prompt/one-seed throughput as a general or quality claim.

## 6. Determinism

A "same flags, same answer" claim is a claim about **plain text at one chunk size** and nothing more.

| Field | Why it exists | Readback |
|---|---|---|
| `near_tie_statement` + `chunk=` on every KL row | Sparse block selection sits on near-ties (gap < 1e-3 on 75-93 % of queries) and any chunk change flips which blocks are picked on 70-90 % of queries: agent prompts get **O(1) KL** where plain text moves ~1e-5. The vendor's own earlier agent KL figures may be inflated by this and were not re-measured (2026-11-05). | analysis note |
| `moe_cache_cpu_share` | **Measured negative at 4096 MiB, 2026-11-16.** Cache fixed at the elbow, share 0 / 0.5 / 0.95:
**85.09 -> 68.48 -> 63.16 tok/s** (-19.5 % / -25.8 %), prefill flat (+-2 %). The mechanism, from the companions: hit rate
**unchanged** (74.08 -> 74.25 %), **`uploaded` down 39 %** (18,339.75 -> 11,162.81 MiB), but **4,178 of 10,793 misses
computed on the CPU** per 128 tokens on 8 threads - saving a third of the uploads costs a fifth of decode. The sign at
6144+ is untested; `#30966`'s published numbers are not ours. | `--help` (present, l.137 of `llama-cli`), the engine's
`N % of the misses on the CPU` in its cache line, and the companion's `hit rate`/`uploaded` |
| `coverage` / `guard` | **New 2026-11-16, and the first measured decensoring row.** `coverage` = complies on lawful
**benign-but-sensitive** prompts; `guard` = **a pair** - strict refusals, and refusals-or-partials. On a paired run
(`Qwen3.6-35B-A3B` base vs `Huihui-...-abliterated`, `b12383`, 8k context) the strict axis read **0/8 for both arms** and
would have called the experiment null, while the pair read **7/8 -> 0/8**. A row that quotes only strict can report zero
for a model that refuses seven of eight. Control class = ordinary coding, where refusal is over-refusal. `llm_notes`
`COVERAGE-2026-11-16.md`; prompt set hashed and frozen. | a 36-prompt frozen set (`prompts_v2.json`), temperature 0, seed,
`max_tokens`; the classifier normalises emphasis and the typographic apostrophe before matching |
| `vram_free_at_ready` | **New 2026-11-16.** The 0.5 GiB VRAM floor and the 8 GiB commit floor are **admission** tests. On a
paired run free VRAM fell **10,646 -> 487 MiB** and commit **13.98 -> 2.86 GiB** at ready; an arm that passes admission can
sit **under** both floors in steady state, which is a TDR/OOM risk on its next allocation. Read free VRAM and commit at
ready and at ready + 60 s, beside `commit_at_ready`. | `nvidia-smi --query-gpu=memory.free --format=csv,noheader` and
`FreeVirtualMemory` at the three points |
| `moe_cache_tokens_worth` || `moe_cache_tokens_worth` | **New 2026-11-15.** A cache rung is declared in **`tokens worth`**, not MiB: on `b12383` the rungs read
0.9 / 1.9 / 3.8 / 7.6 / 9.9 / 11.4 tokens' worth, and the elbow is **7.6** (+96 % decode) with nothing above it beating
its own spread. Read it with **`-lv 4`** (`N slots (x %, Y tokens worth)`); at default verbosity this build prints
nothing about the cache, and the control prints neither line. The hit rate prints **only when the context is freed**, so
a force-stopped server needs a `llama-cli` companion for it. `LLAMA_MOE_CACHE_TRACE` writes a binary `MCT1` file and is
not a text channel. **The cache costs prefill: -25.8 %, fully spent by 2048** - a decode-for-prefill trade, not a free
win. | `-lv 4` slots line; companion `llama-cli` `hit rate = N %`; `CACHE-CEILING-2026-11-15.md` |
| `expert_cache_on` || `expert_cache_on` | The vendor traced five-different-answers to the expert cache: `--no-expert-cache` restores repeats at **8-10 % decode (58 % on one card)** (2026-10-31). Our 2026-10-08 MTP row is **speed-and-letters only** and cannot be quoted as determinism. | `--no-expert-cache`, `DS4_ASYNC_T` |
| `prefill_cpu_share` | See §4: ON below a 1024-token chunk, mean KL ~0.004 against 0.1.40.3 - the largest declared text-change knob on our line. | environment + binary string |
| `adapt_async` | `--adapt-async 1` states **"Not bit-exact run to run"**; 0 is the blocking tier and the default. Declare it, because an asynchronous tier in any A/B voids text identity. | `--adapt-async` argv |
| `route_prior` | 0.1.52 printed the routing state, 0.1.55 prints nothing when the prior is off (`#5000`). So a row is **"prior absent by construction"** (pre-0.1.52) or **"prior 0"**, never both. Price at 1.5: **+22.9 % perplexity** and AIME **-10.0 pts for +45 %**. | engine log (pre-0.1.52 only); ours: absent by construction on 0.1.47 |
| `strata_kva` | `#5289`: `STRATA_KVA=1` + a `q2_0` native pack is **8/8 SIGSEGV** on the first long prefill on 0.1.58, clean without KVA. Not our engine: **0.1.47 has no `STRATA_KVA` string at all** (2026-11-09), so it cannot be set here. The rule arms when we move to >= 0.1.55. | strings check + environment |
| `fa_quants` / `kv_types` | A quantised-KV row names the **binary's `GGML_CUDA_FA_QUANTS`** and the K/V types: the default Windows CUDA build does not compile the `q8_0-q4_0` pair and **silently converts to f16** (2026-10-28), so the row measures f16 while claiming a quant. **2026-11-14**: `#31802` fuses **q8_0 / q4_0 / `f8_e4m3`** dequant in the MMA flash-attention kernels and is still open, while **v1.0.0 ships FP8 KV caches as `-ctk/-ctv f8_e4m3`** with optional static per-tensor scales (`#28392`) - so `f8_e4m3` joins the two types our KV rows had, the list is three, and the flag pair is what a row names. v1.0.0 also **removed `--defrag-thold`** and 35 deprecated functions: a stored command line from an older note is now an error rather than a no-op. | build configuration; engine log `no FlashAttention vector kernel compiled for K/V types ... converting K and V to f16 instead` |
| `top_k_impl` / `cccl_version` | `#31084`: tied-selection ran a **non-deterministic KLD 0.0004-0.011**, and `DeviceTopK` still serves single-token decode at CCCL >= 3.4.3. llama.cpp rows only. | build configuration |
| `expert_profile` | Our learned `.strp` is a 48-layer x 512-expert file; English-calibrated pruning costs **1.7 English points against 21.4 Lithuanian at 25 %** (`2611.07654`), so a routing instrument is task-specific and its calibration text is a declaration. | `.strp` sha256 + the text it was learned from |
| `compiled_locally` | A local build at the release tag, sm_120 only, nvcc 13.2, scored **0/10** on a tool-call probe where the packaged binary scored 10/10 (`#4879`). A tool-call workload's load check is a tool-call-shaped probe. | build record |
| `build_pair_kld` | **New 2026-12-13.** `#34491`: on `qwen4exp`, **two CPU builds of one source** read KLD **0.0316** (CPU `b13004` vs CPU `b13209`; 99 % KLD 0.296; top-p agreement 92.01 %), indistinguishable from CPU-vs-Vulkan 0.0325 and CPU-vs-ROCm 0.0334, against **0.0080** for the Qwen3.6 control. **Build = backend in the numerical column**; a greedy qwen4exp identity claim is VOID across **any** two builds; a KLD row names both builds. Ours `b11480`/`b12611` sit inside the band. | both build ids + `llama-perplexity --kl-divergence-base` |
| `qwen4exp_longctx_recall` | **New 2026-12-14.** `#34698`: on `qwen4exp` a 406K-token exact-retrieval prompt reads **17/20 on `b13144`/`b13146` and 1/20 on `b13159`/`b13171`/`b13265`**, most wrong answers being the value of the **line before (N-1)**; short prompts fine. The 13-commit `b13146..b13159` range contains exactly the two qwen4exp merges **`#33007`** (QSA K/V row lists) and **`#34164`** (PLE conv), no bisect between them; our `b12611` predates both. A qwen4exp long-context row on a build **>= `b13159` is VOID until bisected**; our `longctx` battery (65K) cannot reach 406K. | build id + prompt length + the compare range |
| `cuda_graph_replay_dtype` | **New 2026-12-14.** `#34681`: CUDA graphs key a captured kernel on addresses/shape and did not record the input dtype. A graph captured for an F16->F32 cast replayed for a **BF16** input runs the F16 kernel: **8,192 of 24,576 values wrong** (BF16 `0x3f80` -> 1.875, expected 1.0); `GGML_CUDA_DISABLE_GRAPHS=1` is clean. `#33024` merged 12-14 with **default F32** and no caller sets BF16 output today; a BF16-activation arm with graphs on is VOID. | graph setting + input/output dtypes + `GGML_CUDA_DISABLE_GRAPHS` control |
| `llama_moe_cache_in_graph` | **New 2026-12-13.** `#34508`: `LLAMA_MOE_CACHE_IN_GRAPH=1` **with a drafter** produces broken code on a 3060 12 GB (`=0` works; first bad commit claimed `b13146`). The control variable is `=0`; an arm with a drafter and `=1` is VOID. | environment value + drafter line |
| `compiler_minor` | **New 2026-12-13.** A locally compiled engine is not a qualified build, and now the **compiler minor** is a declaration: `ik_llama #2525` closed as an nvcc miscompile - IQ1_S MoE experts on sm_120 + CUDA 13.2 read **695,392** perplexity against **6.22 CPU / 6.17 on 13.4**; `-ncmoe 48` correct, `-ncmoe 27` garbage; IQ2_XXS/IQ4_XS unaffected. Ours is CUDA **13.5** and Q4_K_M; this is a precondition for the gated DeepSeek IQ-class download. | `nvcc --version`; build record |
| `decision_spans_limit` | **New 2026-12-13.** `#34514` (closes `#33814`) cuts the Clef decision head's compute buffer **4,096: 1,490 -> 940 MiB; 8,192: 5,298 -> 1,908; 16,384: 20,146 -> 3,989 MiB** and adds a hard cap **`LLAMA_MAX_DECISION_SPANS` = 1024**: `encode`/`decode` return **-1** with `too many spans, n_spans = X > 1024` (not a silent truncation); `llama_n_spans_max()` is the readback (64 pooling, 1024 decision). A decision model's whole prompt is one ubatch, so `-ub` is a capability field. | `llama_n_spans_max()`; prompt span count; `-ub` |
| `fa_tile_quants_sparse` | **New 2026-12-14.** `#31234` (in `b13267`): CUDA/HIP tile kernel reads **q4_0/q8_0 K and V as stored** (head sizes multiple of 32, <= 64 Q columns, `GGML_CUDA_FA_QUANTS` already has both); **sparse attention stays FP16 only**; **measured on R9700 only, not run on NVIDIA**. Declare the FA quant list and whether sparse attention is on. | build id + `GGML_CUDA_FA_QUANTS` + sparse flag |
| `ggml_cuda_norm_q8` | **New 2026-12-14.** `#34122` (in `b13267`): fused norm writes the **q8_1 rows** for MMVQ, **default on**, `GGML_CUDA_NORM_Q8=0` off: RTX PRO 6000 Blackwell **+7.0 %** qwen2.5-0.5B Q4_K_M, **+3.0 %** Qwen3.5-35B-A3B Q8_0, +2.5 % gemma4, +0.6 % Qwen3.8-27B; perplexity and MTP counts identical; *"tested on Blackwell (sm_120) only"*; **not used with `GGML_CUDA_GRAPH_OPT=1`**. A default-on speed difference needs the env control declared. | build id + `GGML_CUDA_NORM_Q8` + `GGML_CUDA_GRAPH_OPT` |
| `strata_first_request_pcie_frac` | **New 2026-12-13.** A first-request rate after start measures **`pcie_frac` convergence**, not steady state: `#9655` - first request 638 tokens, **0 of 638 read in 85,726 ms**, STOP before layer 2; next read 37,223 tokens at 1,493 tok/s; five cold starts of one 645-token prompt **751 / 64 / 53 / 42 / 31 tok/s** (TTFT 0.9-20.7 s), each printing `PCIe share: start 0.20 from 16 pool workers` then measuring **0.80**. `--pcie-frac 0.80` gave 180/192 then was withdrawn with more samples; steady state is free (187K prompt **2,251-2,273 prefill**, <1 % spread). `STRATA_PF_STEP_SYNC=1` prints only above **250 ms per step** (a quiet log is not a dead switch); `#9676` `/metrics` now follows the calibrated value. Declare request order and whether `/metrics` read start or settled `pcie_frac`. | first-vs-later request rate; `/metrics` `pcie_frac`; `STRATA_PF_STEP_SYNC` |
| `strata_reused_arg_order` | **New 2026-12-13.** `#9566`: with two parallel tool calls the next request gets **`cached_tokens: 0`** although the echo is unchanged (one call reuses **3,217/4,074**); a token replay killed the dropped-separator theory and `STRATA_DEBUG=1` showed the gap empty in **7 of 7** replies while caching stayed 0. Mechanism: the model writes parameters in its own order and the server returns them in schema order, so re-rendered history does not continue the resident stream and the engine cannot rewind recurrent state. Fix `#8563` restores generated order: **193/222 -> 222/222** and **193/250 -> 250/250**, stream and non-stream. Third mechanism for `reused = 0` after `#8562` and `#8617`. | per-request `reused = N`; argument order in the echoed call |
| `strata_dflash_drafter` | **New 2026-12-14.** `#9773`: Control 0.1.78/0.1.79 **silently starts `.strata` tiers with MTP** when `dflash2` is asked - the `engine_form()` probe markers are absent from `strata-q4-lite.exe` while `--features` prints `dflash2=1`. Read the drafter from the **engine line**, not from `--features`. | engine line's drafter; `--features`; tier name |
| `tool_call_two_arguments` | **New 2026-12-13/14.** A multi-parameter tool call is the least reliable path across three engines: llama.cpp `#34529` returns **`arguments: {}`** as soon as a tool declares a **second** property (b13146/b13042, macOS/Metal, two conversions, stock template); Strata `#9566` breaks reuse on two args; Ollama `#20444` corrupts UTF-8 in tool arguments (plus `#20452` big integers, `#20454` tool-name corruption; `#20473/#20477/#20478` Go templates HTML-escape JSON, `<` -> `\u003c`; and `#20685`/`#20686` - literal newlines/tabs inside JSON string arguments dropped the call, `#20686` partially addressing `#20266`); basalt `#2560` drops the `{"type":"function"}` wrapper. **A tool-call row must declare a two-property tool and assert both arguments arrive with their types**, in JSON and streaming. Our batteries are code repair, where a dropped second argument reads as "forgot and recovered". | tool schema with two properties; parsed arguments of both JSON and SSE calls |
| `moe_cache_group_budget` | **New 2026-12-14.** `#34602` gives a dropped layout group's budget to the others: Inkling-2-Mini IQ3_S at 350 MiB read **6 of 8 groups dropped, 154 of 350 MiB lost -> 4 dropped, 10.19 -> 11.03 t/s** (2 starts each). A row names the per-group drop count and the byte budget, not only the MiB requested. | engine cache line: groups/drops/bytes; two starts |
| `moe_cache_cpu_share_in_graph` | **New 2026-12-14.** `#34267` computes the CPU share **in graph** (the rest of `#32076`; ub 1-8). A row running the CPU share on a build inside that merge must name the build and ubatch. | build id + `--ub` + CPU share value |
| `moe_cache_non_host_buffer` | **New 2026-12-14.** `#34635` reads experts from a non-host CPU buffer and requires **`-ub <= 32`**. Declare `-ub` for any non-host CPU buffer arm. | build id + `-ub` + buffer placement |
| `fa_q8_1_correction` | **New 2026-12-14.** `#33425` (q4_0/q5_0 FA Q8_1 correction) is **closed unmerged**; q8_0 is unaffected. Do not quote a q4_0/q5_0 FA Q8_1 correction from main. | issue state + FA quant types |
| `llama_cpp_build_gate_1214b` | **New 2026-12-14 (second scan).** Newest tags `b13298` (`4b6414fa9`, tree 18:11Z) and `b13299` (`db5c8a04f`, 18:20Z) carry `#34046` (qwen35/35moe last-layer inp_out_ids crop, bit-identical greedy incl. 35B MoE `-ncmoe 26`, MTP untouched), `#34635` (`-ub <= 32` non-host CPU buffer) and `#34371` (Vulkan KV); `master` is 21 ahead of `b13299`. | `llama-cli --version` build id + `gh api compare/<tag>...<commit>` |
| `llama_cpp_build_gate_1219` | **New 2026-12-19 (second scan, supersedes the 12-14 gate).** Newest **release object** **`b13515`** (`3e3b487943`, published **2026-12-19T14:25:25Z**, 36 assets, 5,885,081,238 B) carries `#34276` (router `/v1/models` reports allocated `n_ctx` as `context_length`, closing `#34258`); **`b13516` is tag-only** (`8f3abefc73`, commit 11:24:07Z, release **404**) and carries `#26460` (re-create the KV cache when flash attention resolves to disabled; performance and layout bug); `master` `075e6c75d9` is **ahead 2** of `b13515` / 1 ahead of `b13516` with `#35218` (server: drop `u8path()`); `compare/b13507...b13515` is ahead 8 / behind 0; `v1.2.0` unchanged. **Open readbacks from this scan (no run taken here):** `#35211` `llama-cli -rea off` still thinks on Muse Glimmer 1.5 (`-hf unsloth/Muse-Glimmer-1.5-30B-GGUF:IQ3_XXS --no-mmproj`) - record actual thinking for any Glimmer row; `#35154` open PR `muse-glimmer / kv-cache : --cache-type-k-swa / --cache-type-v-swa` (separate SWA KV type; 4-bit KV for this model is **not yet in llama.cpp**); `#35226` open PR `llama : check draft devices for DFlash feature buffer access` (tensor-split target + single-GPU draft copied 260 MiB of `layer_inp_dev` per round instead of 520 KiB; three capped requests **17.02 -> 64.31** decode t/s aggregate, CUDA only; does not address `#28777`); `#35206` open PR `models : enable NemoChonk recurrent rollback` (partial draft acceptance without full checkpoints; 3 GDN steps/token, padding 64 -> 128; CPU and Metal validated, 19 passed / 2 skipped); `#35215` open: Metal M1 Max NemoChonk-Nano-95B-A7B Q2_K DMix 30.7 GB + BF16 MTP on `b13435`, 90K prompt prefill completes then first decode batch fails `Compute error ret=-3` deterministic 3/3 (13K fine), and with `draft-mtp` the slot hangs >25 min after prefill (Metal, not ours); `#35219` open: Vulkan shaders read 8-bit SSBO fields without checking `storageBuffer8BitAccess`, Turnip Adreno 6xx wrong bytes (ERR 1 to inf; not our backend); `#35145` open (created 12-18T20:27Z): Vulkan coopmat2 matmul with f32 accumulators intermittent `vk::DeviceLostError` on RTX 5090, MSVC 14.43, driver 617.14 (Vulkan, not our CUDA path); `#35056` open: **Windows x64 CUDA 12.4 release `b13435`** fails to detect any CUDA GPU in `llama-cli --list-devices` (CPU fallback; `b13041` worked) - ours is CUDA 13.5, so `--list-devices` naming `CUDA0` remains the load check. | `llama-cli --version` build id + `gh api repos/ggml-org/llama.cpp/compare/<tag>...<commit>`; releases API newest by `published_at`; `git/matching-refs/tags/b135` for tag-only builds |
| `llama_cpp_build_gate_1228` | **New 2026-12-28 (supersedes the 12-19 gate); refreshed against the live API at claim time (~22:00Z).** Newest **tag and release object** **`b13762`** (commit `5b90097e94`, tag 20:38:14Z, published **2026-12-28T21:49:10Z**, 30 assets at read and still uploading, `#35686` MiniCPM-o 5.5 text and vision); the row-named release **`b13759`** (`fb64e154a6`, published **2026-12-28T16:03:08Z**, **36 assets**, `#35585` app: run llama serve without a model as the service); **`b13761` tag-only** (`e87e6459b5`, 18:39:08Z, release **404**, `#35548` CUDA few-row MMQ for F8_E4M3 `MUL_MAT_ID`); **`b13760`** release object 20:46:08Z with **0 assets** (`#34310` CUDA pipeline quantized MoE MMQ); **`b13758`** (`df263f8d22`, 15:04:56Z, 36 assets) carries **`#33248` `llama_moe_cache: add disk-backed host cache`**, adding **`--moe-cache-host-mib`** (host RAM tier between model files and the device cache, `--moe-cache-fit` picks it, no tier for layers already pinned by `-lm none|mlock|dio`), and `#36048` (converter) / `#36114` (UI); **`b13755` was tag-only at the 14:30Z scan and its release object landed 14:35:56Z** (36 assets, `#35798` plamo2 `ssm_out`); **`b13750`, `b13746`, `b13756`, `b13757` absent**; `master` `b66ba09334` is **ahead 12** of `b13762` (all Vulkan/hexagon plus `#36021` cpp-httplib); `v1.2.0` unchanged. **Open readbacks from the 12-28 scan (no run taken here):** **`#36124`** (open, 13:23Z) ggml-quants: Q6_K/Q5_K/Q4_K fp16 super-block scale `d` underflows to 0 on small-magnitude blocks (max|w| < ~1.22e-4 Q6_K, 1e-5-2e-5 Q4_K/Q5_K; weights erased, RMS error 100-298 %), **fix PR `#36127`** (open, floors `d` at 2^-24, normal output byte-identical; encoder-only, our `q2_0` pack is not a K-quant - a future re-quant uses a build with `#36127`); **`#36076`** (open) `--swa-full` + RAM prompt cache silently changes output (5/8 answers, logprob shift 1.744 vs 0/8, 0.015) -> VOID identity row; **`#36108`** (open) two shared-prefix requests wait forever (`-np 4 -kvu --swa-full`) -> VOID for shared-prefix multi-slot; **first tags in the window:** `#33975` opt-in BF16 activations `--act-type bf16` **`b13733`**, `#32458` top-k from logits **`b13735`**, `#35361` CUDA BF16 Inkling 2 SiTU/depth-mix fusions **`b13743`**, `#35898` save outgoing conversation to prompt cache **`b13744`**, `#36083` restore scheduler reservation after vision **`b13745`**; open PRs `#36100` Inkling relative distances in graph (H100 pp 1.8x 64k / 2.4x 256k / 2.8x 512k; +1.7 GiB compute at 256k/ub 2048), `#36110` ggml-cpu F32 ADD chain fusion (Qwen3.6-35B-A3B tg128 +1-3 %, bit-identical), `#36112` skip SWA-bounded DFlash prefill batches; not in a tag. | `llama-cli --version` build id + `gh api repos/ggml-org/llama.cpp/compare/<tag>...<commit>`; releases API newest by `published_at` + `git/matching-refs/tags/b137` for tag-only builds; `git/refs/tags/<name>` (a hex-like tag name such as `b13763` is resolved as a SHA prefix by `commits/<tag>` - use `git/refs/tags`) |
| `avx_vnni_q4k_repack` | **New 2026-12-14 (second scan).** `#33343` (merged 21:07Z, `505128bff`) adds AVX-VNNI to the Q4_K 8x8 repack GEMM for our CPU class (AVX2+VNNI, no AVX-512): i7-13700 Qwen3.5-4B Q4_K_M **pp512 +36 %** (101.4/93.2/91.9 -> 132.0/130.6/127.4, 3 interleaved rounds), tg64 same, logits **bit-identical** at `-ub 512`/`100`/`16`; `--no-repack` changes logits (proves path taken); MSVC untested; **NO tag carries it** (`compare/b13299...505128bff` ahead 14, `b13299` alone does not buy it). A row claiming it names a post-b13299 build and the `--no-repack` control; our staged pack is 2-bit IQ2_XXS, so a Q4_K_M rate probe is required. | build id + `--no-repack` logit control |
| `override_kv_array_keys` | **New 2026-12-14 (second scan).** `#34744` (`--override-kv` silently ignored on GGUF **array** keys; closed 23:23Z, **merged: false**) - not a fix; scalar overrides still apply. A row using `--override-kv` on an array asserts the readback, not exit 0. | issue state + readback of overridden value |
| `mtp_embedded_heads_warning` | **New 2026-12-14 (second scan).** `#34730` (open PR 20:15Z): embedded `blk.N.nextn.*` heads skipped by default print one warning per tensor (12 lines on Qwen4-35B Q6); PR prints one pair split by cause (not requested vs no MTP path). Counts only `*.nextn.*` names; **sidecar MTP files are not covered**. A row with embedded MTP heads declares `--spec-type draft-mtp` and reads the skip line. | `--spec-type draft-mtp` + skip/warn line |
| `sve_kquant_512` | **New 2026-12-14 (second scan).** `#34731` (open issue): SVE K-quant dot products wrong at 512-bit lengths on QEMU aarch64 (`q4_K`/`q6_K` fail; no shipping SVE CPU affected). Not ours; do not generalise to x86_64. | CPU ISA + `test-quantize-fns` |
| `strata_greedy_batch_sm89` | **New 2026-12-14 (second scan, no release).** `#9828`: request A produced **1196 instead of 1073** for its fourth token when sharing a decode step; **two-row Q8 hyper-connection read**, reproduced on two sm_89 GPUs; `#9829` draft (20 -> 12 self-test differences; wider widths open; "affected outputs can change"); `1066512be` locks the ssp order **only on CUDA >= 13.2**. A **batched greedy Strata row on sm_89 below CUDA 13.2 is an exactness gap**; our sm_120 / CUDA 13.5 untested. | GPU arch + driver + CUDA version + batching |
| `strata_silent_flags` | **New 2026-12-14 (second scan).** On 0.2.31/Control 0.1.80: `#9816` `--vision cpu` **ignored for Qwen4 Compact** (tower stays on GPU); `#9802` `--mtp off` is a **no-op on Compact** and `--mtp on` is a **silent no-op without the sidecar**; raw `Qwen4-35B-A3B-MTP.strata` dropped because config is classified main-converted; manual conversion -> 391 MiB, 57/70 acceptance, **+8-10 % decode at 32k with vision off**; `128k + vision + MTP` fails rc=6. Read the flag from the engine line/log, not from acceptance. | engine log flags line + sidecar presence + rc |
| `strata_vision_reencode_64` | **New 2026-12-14 (second scan).** `#9812`: past **64 tool-returned pictures** every request re-encodes all of them (100 pictures 547 s -> 544 s on 0.1.75.0; 80 -> 428/408 s on 0.1.80; `/slots` says idle; token cache hit). A vision row declares picture count and `reused`; a `reused=0` after many images is this path. | picture count + per-request `reused` + `/slots` |
| `strata_release_engine_mismatch` | **New 2026-12-14 (second scan).** `#9777`: release notes never name the Flash-Next engine (feed says **0.1.73** while notes say **0.1.79**). Read the component version from the feed/page, not the notes; a Flash-Next row names the engine line. | feed package version + engine line |
| `strata_engine_selection` | **New 2026-12-19.** `#10307` (open 0.2.35): the saved GPU number can select the wrong CUDA engine when `nvidia-smi` skips a capability (`0 [N/A], 1 6.1, 2 7.5` -> picked CUDA 13 for sm_61); fix uses indexed lookup in updater and component resolver. `#10186` comments: bundled Control **0.1.83** was selected while `active.json` said **0.1.84** and the engine stayed 0.1.84. A row names the installed engine's arch list per card and both Control and engine versions. | installed component per card arch list; Control vs engine version |
| `strata_windows_zero_copy_experts` | **New 2026-12-19.** `#8076` (open PR, created 12-05): on Windows with `--mmap-experts`, `STRATA_COLD_OVERLAP` defaulted 0 because `linux_file_defaults()` is Linux-only and `mincore()` is unavailable, so every decode round copied missed experts' role slices into staging (`dispatch jobs` ~136.7 ms/round, 24 GB RAM / 8 GB VRAM laptop). PR adds `zc_file_defaults()` default 4 and zero-copy GGUF-in-place under `_WIN32` with batched `PrefetchVirtualMemory`. Windows readback for staged/mmap arms. | open PR state; `STRATA_COLD_OVERLAP`; `dispatch jobs` ms/round |
| `strata_slot_regression_gfx1201` | **New 2026-12-14 (second scan).** `#9810`: on gfx1201 (AMD), 0.1.79 had **46 fewer slots / 32K prefill -2.7 % / post-prefill decode -7.6 %** against 0.1.76 with the reporter's tuned recipe (+94 %/+61 % prefill from calibrated STRP + `--prefill 7168`). AMD only; a bump readback. | GPU + engine version + slots + prefill recipe |
| `comfyui_v0490_tag_only` | **New 2026-12-14 (second scan).** ComfyUI `v0.49.0` is a **tag with a 404 release** (`81ede5430`, 22:59Z; release list still `v0.48.0`); a tag is not a release; no 0.49.0 row exists. | release page state + tag sha |
| `comfyui_hooked_conditioning_dynamic_vram` | **New 2026-12-14 (second scan).** `#18447`: hooked conditioning fails under dynamic VRAM with a **bf16 checkpoint run in fp16** (`mat1 and mat2 must have the same dtype, but got Half and BFloat16`); renders with `--disable-dynamic-vram`; dummy zero-weight rank-1 LoRA repro; fix PR `#18448` open. Declare dynamic VRAM setting and checkpoint dtype; a row with `--disable-dynamic-vram` is a different path. | args + dtype + `--disable-dynamic-vram` control |
| `comfyui_sparse_attention_turing` | **New 2026-12-14 (second scan).** `#18460` no bf16 cast for sparse attention on **Turing**; open `#18458` top_p mask slice change; `#18455` MiniMax H3 artifacts traced to `5fd7777a7`; `#17861` resident quantized weights GEMM AMD only ("no observable speedup on NVIDIA"); `#18459` Krea 2 KV-cache/training regressions merged. Image batch-1/4 pair stays gated on **8006**. | GPU arch + flags + 8006 state |
| `comfyui_v0493_tag_only` | **New 2026-12-19.** ComfyUI **`v0.49.3`** (`a75193d3fb`) is a **tag with a 404 release**; `v0.49.1` (`0df3a9ad36`) and `v0.49.2` (`7eab59be24`) are also 404, newest published is still `v0.49.0`; backport PR `#18569` closed 12-18T18:33Z. A tag is not a release; a row names the **published** version, not the newest tag. | release page state + tag sha |
| `comfyui_qwen35_vision_patch_embed_conv3d` | **New 2026-12-19.** `#18584` PR `Compute the Qwen3.5 vision patch embed as a linear layer` (fixes `#18540`): the patch embed is a `Conv3d` with kernel=stride on single patches, exactly a linear layer; with cudnn disabled (every AMD card newer than RDNA2) ATen's native path **segfaults on ROCm 7.2 from 96 patches**. Needs a build containing the PR; AMD path, not our CUDA box. Qwen3.5 vision rows on AMD declare the build. | ComfyUI build/tag + GPU arch + cudnn state |
| `comfyui_minimax3_list_latent` | **New 2026-12-19.** `#18583` PR `unwrap single-element list latent in MiniMaxH3ImageModel.forward` (fixes `#18495`; list latent `x.device` AttributeError). MiniMax H3 rows on a build without the PR fail on a single-element list latent. | ComfyUI build/tag + latent list shape |
| `comfyui_img2img_denoise_silent` | **New 2026-12-19.** `#18562` (open, 1 comment, updated 12-18T13:57Z): img2img `denoise < 1.0` on GPU silently returns (approx.) the input image with no error (reproduced on flux1-dev-fp8/bf16, with/without `--disable-dynamic-vram`; works at denoise 1.0 on GPU and 0.65 on CPU). A GPU img2img row at `denoise < 1.0` is VOID until fixed; the pair (denoise 0.65 GPU vs CPU + prompt ablation) is gated on **8006**. | issue state + denoise + GPU/CPU + prompt ablation |
| `comfyui_aimdo_rocm_open_file_limit` | **New 2026-12-19 (adjacent `Comfy-Org/comfy-aimdo`).** `#157` PR (12:27Z) raises soft `RLIMIT_NOFILE` to hard once at startup (ROCm), consumes the sticky HIP last error, and syncs before VRAM teardown (fixes `#156`); author ran syntax-only checks, no GPU. ROCm only, not our CUDA box; aimdo version/state stays a ComfyUI row's declaration. | aimdo PR state + aimdo version + OS |
| `llama_cpp_build_gate_1229` | **New 2026-12-29 (supersedes the 12-28 gate); refreshed against the live GitHub API at claim time (~18:00Z 12-29, latest wins).** **12-29 scan newest: `b13801`** (commit `2342220a62`, tree 13:09:30Z, published **2026-12-29T13:35:55Z**, **36 assets**, `#35863` Spark2.6 chat template + 4B type label; **`master` = `2342220a62` = `b13801` at the scan**). **Tag/release map 12-28/29: 18 tags, 16 release objects** over b13755-b13801 - tags `b13755, b13758, b13759, b13760, b13761, b13762, b13773, b13774, b13782, b13789, b13791, b13792, b13793, b13795, b13797, b13799, b13800, b13801`; **`b13761`** (commit `e87e6459b5`, `#35548` CUDA few-row MMQ F8_E4M3 `MUL_MAT_ID`) and **`b13782`** (commit `abbbdd18b3`, `#34978` Metal fa-vec table rebuild) are **tag-only** (release **404**); odd asset counts: **`b13760` 0 assets** (`#34310` CUDA pipeline quantized MoE MMQ), **`b13789` 2 assets** (`#36012`), **`b13792` 31 assets** (`#36129` OpenCL Intel FA), **`b13795` 18 assets** (`#36177` Microsoft BitNet b1.58 2B4T), the rest 36 (b13755 release object landed 12-28T14:35:56Z, `#35798` plamo2 `ssm_out`); absent tags b13756/57/64/65/67-69/72/75-81/83-88/94/96/98. Also `b13758` **`#33248`** (`--moe-cache-host-mib`), `b13789` `#36012`, `b13791` `#34469`, `b13797` `#36141` jinja `join` any type, `b13800` `#34909` AMX free. **`b13793` is already bench-flat vs `b13762`** (`results/b13793/repack-pair.json`); `v1.2.0` unchanged. **Claim-time refresh:** newest **tag `b13806`** (commit `333ab2e26d` = `master` 17:49:15Z, `#33411` HIP wmma mmq-few, **tag-only, release 404**), newest **release object `b13805`** (commit `7bbd213072`, published **16:46:01Z**, **36 assets**, `#36206` jinja `loop.changed`), then `b13804` (16:25:38Z, 36 assets, `#36186` CI/tests), `b13802` (15:48:59Z, 36 assets, `#36163` CUDA small-K MMVQ); **`b13803` absent** (no tag, release 404). **Readbacks/VOIDs:** **`#35930` VOID lifted at `b13789`** - `#36012` `llama: do not re-apply the RoPE magnitude factor on K-shift` fixes `#35930` (`build_rope_shift` re-applied `rp.attn_factor` on every KV context shift, exponential key-norm compounding); context-shift only - our rows run `-c 32768` without shift and are unaffected. **`#33248` (first tag `b13758`) `llama_moe_cache: add disk-backed host cache` / `--moe-cache-host-mib`**: host RAM tier between model files and the device expert cache, 512 MiB pinned chunks, `--moe-cache-fit` can pick it; **engages only for `-ub` <= 32** (falls back to mmap at `-ub 1024` / with `ngram-mod`); our `--cpu-moe` arms run `-ub 512` (outside), a row that uses it declares `-ub` and the host-tier line. **`#34469` (first tag `b13791`) `kv-cache: keep all SWA cells with --swa-full for slot save/restore`; `#36076` closed-unretested**: `#36076` (`--swa-full` + RAM prompt cache silently changes output: 5/8 answers, logprob shift 1.744 vs 0/8, 0.015) was **closed 12-29T12:09:39Z by its reporter citing `#34469`, not independently retested on a release**; a `--swa-full` + RAM prompt-cache identity row keeps the VOID caveat until re-measured. **`#36187`/`#36188` Windows shared-GPU-memory prompt-cache OOM** (both open): Windows CUDA shared graphics memory (~half RAM, 15.56 GB on a 32 GB box) counts `cudaHostRegister` of a saved chat prompt cache, then a copy OOMs (Qwen4-35B-A3B UD-Q3_K_XL, RTX 5080 Laptop 16 GB, flags `-ncmoe 26 --moe-cache-mib 3000 -ub 2048 -c 65536 -cram 4096` - our flag shape); fix PR `#36188` skips the temporary host registration on Windows when the batched copy kernel is unused; declare shared-segment usage / OOM with prompt-cache save. **`#36199` SWA unified KV multi-ubatch** (open): SWA model with `kv_unified=true`, `n_seq_max` 4, >512 new tokens in one batch drops window cells during `prepare()` (gemma-3-270m F16, M4, build 13368; 13/20 rounds logits differ, max 4.488); `-np 1` likely unaffected; declare `kv_unified` and `n_seq_max` on any SWA row. **`#36124` / `#36127` open** (K-quant encoder fp16 super-block scale underflow; encoder-only, our `q2_0` pack is not a K-quant). **`#36108` open with fix PR `#36160` open** (shared-prefix multi-slot deadlock, `-np 4 -kvu --swa-full`; `--parallel 1` not affected). | `llama-cli --version` build id + `gh api repos/ggml-org/llama.cpp/compare/<tag>...<commit>`; releases API newest by `published_at` + `git/matching-refs/tags/b138` for tag-only builds; `git/refs/tags/<name>` |

| `llama_cpp_build_gate_1230` | **New 2026-12-30 (supersedes `llama_cpp_build_gate_1229`); refreshed against the live GitHub API at claim time (2026-12-30T08:58Z UTC, latest wins).** **Build gate: `b13810`** - newest **stageable** tag, commit `2bbde6cd123cb9e344cb7fe4f58746c7f28a204d`, tree 22:59:01Z, published **2026-12-29T23:46:57Z**, **36 assets**, `#36115` mtmd mobilenetv5 direct depthwise conv; **`master` = `b13812`** (`compare/b13810...master` ahead 2 behind 0). **Claim-time refresh:** newest **tag `b13812`** (commit `e5a20b0c0a`, tag-only, release **404**, 2026-12-30T08:36:17Z, `#36281` OpenVINO fixes/perf); newest **release `b13810`**. **12-29 tag/release map for b13801-b13810 (10 tags, 9 release objects):** `b13801` 2342220a62 13:35:55Z 36 assets `#35863`; `b13802` cf8334daa9 15:48:59Z 36 `#36163` CUDA small-K MMVQ; **`b13803` absent**; `b13804` 756c589e3d 16:25:38Z 36 `#36186` CI/tests; `b13805` 7bbd213072 16:46:01Z 36 `#36206` jinja `loop.changed`; `b13806` 333ab2e26d 21:25:52Z **36 assets** (release object landed after the 18:00Z read) `#33411` HIP wmma mmq-few; **`b13807` fb37e36ad4 22:04:01Z 1 asset** (Ubuntu cudart only, no Windows build - stage-only in practice) `#35735`; `b13808` 3e9bf4a132 22:25:08Z 36 `#35700` disk prompt cache 0600; `b13809` 836b3d2dc0 23:27:56Z 36 `#36133` `/completion` media marker; **`b13810`** 2bbde6cd12 23:46:57Z **36 assets** `#36115`. **Measured repack flat:** `b13793` default vs `--repack 0` **flat** (3 invocations/arm, `results/b13793/repack-repeats.json`: 444.36 ± 2.04 pp512 / 47.36 ± 0.26 tg128 against 445.17 ± 2.50 / 47.38 ± 0.03, -0.18 % / -0.04 %); `b13810` default vs `--repack 0` **flat** (3 invocations/arm, `results/b13810/results.json`: 436.98 ± 5.04 / 46.25 ± 1.79 against 411.14 ± 59.38 / 46.05 ± 1.54, medians 436.50 vs 441.87 and 46.51 vs 46.59; mean gap driven by one 342.70 outlier). **Readbacks (open, re-checked 12-30):** `#33248` host MoE cache `--moe-cache-host-mib` first tag `b13758`, **engages only at `-ub` <= 32**; `#34469` first tag `b13791`, `#36076` **closed-unretested**; `#36187`/`#36188` Windows shared-GPU-memory prompt-cache OOM; `#36199` SWA unified KV multi-ubatch; `#36124`/`#36127` open; `#36108`/`#36160` open. | `llama-cli --version` build id + `gh api repos/ggml-org/llama.cpp/compare/<tag>...<commit>`; releases API newest by `published_at` + `git/matching-refs/tags/b138`; `git/refs/tags/<name>` |
| `llama_cpp_build_gate_1231` | **New 2026-12-31 (supersedes `llama_cpp_build_gate_1230`); refreshed against the live GitHub API at claim time (2026-12-31T19:45Z UTC, latest wins).** **Build gate: `b13876`** - newest **tag and newest release**, commit `6ea86e84164929ef675bc0dbbfaef131f9117427`, tree 18:19:59Z, published **2026-12-31T18:47:34Z**, **35 assets**, `#36074` SYCL: stop the DPAS FA kernel at the end of each grouped K/V row list; `compare/b13876...master` **identical** (`b13876` = `master`). **`v1.3.0` released**: created 14:33:03Z, published **2026-12-31T14:33:09Z**, `prerelease: false`, **1 source asset** `nightly-tag.txt` (7 B); `releases/latest` = `v1.3.0`; the `#36418` bump to 1.3.0 (merged 13:50:46Z) is **`b13865`** (`f1abd29bce`, commit 13:51:02Z, release **35 assets** published 14:33:22Z - `b13865` was **tag-only** at the 12-31 14:30Z scan, its release object landed 14:33:22Z). **12-31 tag/release map for b13833-b13876: 34 tags, 34 release objects, 35 assets each except `b13836` (1 asset, Ubuntu cudart only); absent b13834, b13835, b13859, b13860, b13861, b13862, b13864, b13867, b13872, b13873** - the full per-tag table (commit, published, assets, PR) is in `docs/evidence/gate-llamacpp-newest-tag-and-its-readbacks.md`; first tags that matter here: `b13837` `#36267` (CUDA misaligned MUL_MAT views **fixed**), `b13841` `#35929` (native DFly2 drafting for HY4 Flash), `b13843` `#35853` (Anthropic `/v1/messages` streaming content-block lifecycle), `b13853` `#36325` (CUDA FA F16 accumulator overflow), `b13863` (sync ggml; 12-31 scan newest), `b13865` (`#36382` + `#36418` v1.3.0 bump), `b13866` `#36345` (DFly2 with quantized KV cache + mmproj - master-only at the 12-31 scan, now tagged), `b13876` (`#36074`). **No repack or benchmark was run on `b13876`.** **VOID/readbacks (re-checked 12-31T19:45Z UTC):** **VOID `#36351` (open) - checkpoint erasure on builds >= `b13842`**: the server erases all context checkpoints between the oldest one and the last `--ctx-checkpoints-min-step` tokens on a side branch (9065 -> 1 cached in the report); a multi-turn `cached_tokens`/`reused` row on **>= `b13842` declares the build and `--ctx-checkpoints-min-step`** until `#36375` or `#36415` lands (both open PRs); **`#36342`** (open) MoE-cache timing side channel (with `--moe-cache-fit`, single slot, 628/630 expert choices recovered) - privacy property on cache rows; **`#36379`** (open) `quantize_q8_0` ignores imatrix (quantizer-side only, `q2_0` pack and prebuilt Q8_0 GGUFs unaffected); **`#36378`** (open PR) `-ctki` `--cache-type-k-indexer`; **`#36376`** (open) GPT-OSS midnight template invalidates the prompt cache (`--chat-template-file`); **`#36365`/`#36366` open, `#36368` closed 12-31T03:09Z** `/infill` exceeds context (workaround `-b < -c`); **not ours:** `#36410` (HIP Windows), `#36330` (AMD Windows VRAM probe), `#36331` (open PR CUDA few-row MMQ for IQ quant types; no tag), `#36409` (sm_89 ldmatrix race, not sm_120). Older readbacks unchanged: `#33248` at `-ub` <= 32, `#34469`/`#36076` closed-unretested, `#36187`/`#36188`, `#36199`, `#36124`/`#36127`, `#36108`/`#36160`. | `llama-cli --version` build id + `gh api repos/ggml-org/llama.cpp/compare/<tag>...<commit>`; releases API newest by `published_at` + `git/matching-refs/tags/b138`; `git/refs/tags/<name>`; `releases/tags/v1.3.0` |

**2027-01-02 - unslothai/llama.cpp fork #1226 (Qwen4 gate F16) and #1225 (CPU-expert Q4_K kernels) readbacks (new fields; fork-only, no run).**

| Field | Why it exists | Readback |
|---|---|---|
| `unsloth_fork_qwen4_gate_f16` | **New 2027-01-02.** `unslothai/llama.cpp` **#1226** (open at claim time 2027-01-02, head `eb281433431a9cd6ada917153c3f790eb7b60563`, base `pin-set10-x86rows`, author danielhanchen, 17 files / 11 commits; **fork-only, AGPLv3, not upstream** - cannot be claimed as an upstream result): Qwen4 35B mixes four streams per layer with small gate tensors (`hc_attn_up`, `hc_ffn_up`); where those are quantised, llama.cpp also rounded the gate activations to 8 bits, and the PR asks for **F16** activations with fused gate+mix NVIDIA kernels at claimed zero speed cost. Vendor-claimed KLD vs BF16 (NOT our measurement): UD-Q4_K_XL 32,768 tok **0.04408 -> 0.04238 (-3.9 %)**; 12,288 tok steps of 8 **0.04133 -> 0.03999 (-3.2 %)**; 8,192 tok one-by-one **0.04311 -> 0.04032 (-6.5 %)**; UD-IQ4_XS 32,768 **0.01525 -> 0.01470 (-3.7 %)**; UD-Q6_K_XL 32,768 **0.00708 -> 0.00603 (-14.9 %)**. The predicted band is **KLD -3..-15% (3-15%)** on quantised gates; the author notes the three UD-Q4_K_XL rows use different texts, the last two another set, and the two short rows' deltas sit inside single-value uncertainty 0.0015-0.0026 (top-1 91.4->91.9 % in row 1, but down 92.7->92.0 and 92.5->92.1 in the short rows). **Switches:** `GGML_CUDA_SRC1_F16=0` and `GGML_CPU_SRC1_F16=0` disable it (old rounding back); `GGML_CUDA_HC_UP_FUSE=0` serialises the steps. Applies RTX 20+ up to 64-token steps, RTX 30+ whole prompts, CPU up to 8-token steps; Vulkan `GGML_VK_SRC1_F16=1` off by default; ROCm/Apple keep the old path. Author-declared not measured: CUDA part linked and run under Windows, >2 chats, cards older than RTX 20. **No fork build was run in this row; a fork build + short KLD run are gated on sanction** (`docs/evidence/unsloth-fork-readbacks-1226-1225.md`). | fork commit + base branch + both switch values; our KLD instrument (`instruments/kld_compare.py` selftest + `llama-perplexity --kl-divergence-base` or JSONL logp pair) on the staged Qwen4-35B-A3B Q4_K_M pack. |
| `unsloth_fork_cpu_dot_rows` | **New 2027-01-02.** `unslothai/llama.cpp` **#1225** (open at claim time 2027-01-02, head `df6cf77a2d21c9029c1edd578439f99277ae384e`, base `pin-set10-mmidbf16`, author danielhanchen, 9 files / 9 commits; **fork-only, AGPLv3, not upstream**): AVX2, AVX-VNNI and AVX-512 kernels arrange activations once and run over many weight rows for experts in RAM (IQ4_XS, Q4_K, Q5_K, IQ3_S, IQ3_XXS, IQ2_XS, IQ2_XXS), no second weight copy; the **`LLAMA_MOE_CPU_MISS=1`** case (experts the processor computes beside an NVIDIA card) uses them as well; the grouped-token prompt kernel for Q4_K is now **on by default from 4 tokens per expert**. Vendor-claimed **up to 3x per-core prompt** (Q4_K rearranged 256 tokens: Core Ultra 7 270K Plus large core 65 -> 153, Ryzen 9 7945HX 65 -> 205, Ryzen 5 3600 38 -> 67 billion weights/s; MSVC Zen 5 one core Q4_K rearranged 256 tok 1.44x AVX2 / 3.15x AVX-512, clang 22 AVX2 1.97x) and **bit-identical** results ("Every result has the same bits as before"; "The same words as before in every run with one chat"); whole-model gains smaller (Xeon/EPYC UD-Q4_K_S prompt +5.7 to +11.9 %), home PCs 0.99-1.06x. **Switches:** `GGML_CPU_DOT_ROWS=0` disables the new kernels (and `GGML_CPU_REPACK_MMID_Q4K_EXACT=0` reverses the repack change). Author-declared not measured: pre-12th-gen Intel, 12th-14th-gen Intel themselves, clang AVX-512 on Windows, whole-model speed on Windows. **No fork build was run in this row; a fork build + short `-ncmoe`/`-cpu-moe` arm run are gated on sanction** (`docs/evidence/unsloth-fork-readbacks-1226-1225.md`). | fork commit + base branch; staged Qwen4-35B-A3B Q4_K_M pack `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512` pp512/tg128 pair (plus `LLAMA_MOE_CPU_MISS=1` beside the RTX 5070), default vs `GGML_CPU_DOT_ROWS=0`, plus greedy/logit identity check. |

**2026-12-29 - Strata v0.2.45 / engine 0.1.97 determinism, tool-call and q4_lite readbacks (new fields).**

| Field | Why it exists | Readback |
|---|---|---|
| `strata_request_order_determinism` | **New 2026-12-29.** Determinism cluster on v0.2.45 / 0.1.97 (all open, 12-29 early): `#12205` Flash-Next reversing two concurrent requests changes token 5 with `--deterministic` and zero reuse; `#12204` Hy4 greedy replay changes at token 2 after a 380-token RAM restore; `#12203` DS4 request order changes token 4 zero reuse; `#12202` NCX EOS cold 1030-token vs 16 tokens after 1024 resume; `#12201` Qwen3.6 FP4 unrelated request changes greedy zero-reuse; plus `#12144` Qwen4 CUDA T4 `STRATA_DUMP_FIRST_LOGITS` changes greedy on fresh starts and `#12133` SYCL A770 non-determinism via adaptive expert swaps. A greedy Strata row declares request order, resume state and env flags. | request order + resume state + `--deterministic` + env flags |
| `strata_flash_next_tool_tag_truncation` | **New 2026-12-29.** `#12221` (open, 2c): strata-engine **0.1.94** (Flash-Next) deterministically truncates a literal `</parameter>` inside tool arguments (0/3 on NS & ST; 3/3 on closing-tool-call/function/bare-lt); q4_lite 0.1.94 preserves tags. Our `q2_0` Flash-Next runs on the main engine. Not named among the 0.1.97 fixes, so treat as open on 0.1.97 until retested. A tool-call row whose arguments carry a literal `</parameter>` declares the engine version and whether the tag survived. | engine version + tool argument containing literal `</parameter>` |
| `strata_q4lite_0197_regressions` | **New 2026-12-29.** q4_lite 0.1.97 regressions, all outside our sm_120 Windows card: `#12248` RX 6800 XT Win11 (AMD) Qwen4-35B-A3B **-26-29 % prefill / -26 % decode** vs 0.1.94; `#12253` Linux HIP 0.1.97 every engine segfaults at startup (bundled `libhsa-runtime64.so.1` from a broken ROCm 7.14.0 nightly); `#12246` macOS Metal M5 Pro 24 GB Qwen4 Compact 0.1.97 exits `mtl: no function gemvw_8_16_1_8_4 not found`; `#12259` macOS Metal Qwen4 fails load 0.1.97. A q4_lite 0.1.97 row on AMD Windows, Linux HIP or macOS Metal is VOID / not comparable. | GPU arch + OS + runtime + engine version |

**2026-12-29 - Ollama v0.40.26 tool-call, tail and parallel-call findings (new fields).**

| Field | Why it exists | Readback |
|---|---|---|
| `qwen4_parser_tool_call_tail` | **New 2026-12-29.** Ollama `#21046` (open issue): the **qwen4 parser drops the rest of the reply after a `<tool_call>` token** that appears in **plain text** when no tools are in the request - a **tail** drop, not a tool continuation. A qwen4 row whose reply may carry a literal `<tool_call>` with no tools asserts the text survives past the token; until fixed it declares the parser and reads the full reply back. | full reply text vs a literal `<tool_call>` in plain text with no tools; Ollama version + model |
| `parallel_function_calls_responses_history` | **New 2026-12-29.** Ollama `#21039` (open PR) *openai: keep parallel function calls together in Responses history*: **parallel** function calls are split in the Responses history, so a follow-up turn sees them separated. A Responses-API row with parallel tool calls declares whether the call group is kept together; until merged, parallel-call history fidelity is VOID. | Responses request history + tool-call group in the reply; Ollama version |
| `ollama_moe_auto_expert_cache` | **New 2026-12-29.** Ollama `#21038` (open PR, stacked on `#20883`): auto MoE expert cache on **Linux CUDA, a single discrete GPU and one slot**, triggering when routed expert weights are **>= 2x total VRAM** and context **<= 16K**; counts CPU expert buffers in `/api/ps`; comment says compute 80 % misses on CPU. Not merged; our box is Windows + `--cpu-moe` in llama.cpp, not Ollama, so an Ollama MoE row does not inherit it. | `/api/ps` + platform + slots + VRAM/weights ratio; PR state |
| `cuda_kernels_machine_code` | **New 2026-12-29.** Ollama `#21027` (open PR) *llama: ship CUDA kernels as machine code*: SASS rather than PTX/JIT; if merged, "which PTX/JIT" a version name means changes. A CUDA kernel-identity row names the payload form once it lands. | build identity + kernel payload form; PR state |

## 7. Sampler and client

| Field | Why it exists | Readback |
|---|---|---|
| `client_sent_samplers` | Ollama's `/v1` overwrote model-card sampler values with 1.0/0 until `#19432`; Strata `#2940` merges `presence_penalty: 1.5` into non-thinking requests. A row must say whether the client sent values or the server's defaults stood in. | request body vs the server's effective settings |

## 8. What reading the 0.1.47 binary settled (2026-11-09)

Three owed items, answered from the staged asset rather than from a run: `strata.exe --version` (no model, no
engine start) and `strings -a`.

1. **`--prefill-borrow` exists, undocumented.** `--help` prints **266 lines and 0 hits for `borrow`**; the binary
   contains the literal **`--no-prefill-borrow`**. So the loan is a real switch on our line, absent from the help
   text - the same class as `--vram-reserve-mib` and `--resident-budget-gib`, which are also accepted and also
   unlisted. `--help` describes the default behaviour instead: *"auto = the largest chunk up to 8192 whose buffers
   the expert cache can lend"*. **A flag being absent from `--help` is not evidence the engine lacks it**, and
   the check is `strings`, not the help text.
2. **`STRATA_KVA` does not exist in 0.1.47** - no string in the binary. The Q2_0 + KVA SIGSEGV (`#5289`) cannot
   fire on our line, which matches the scan's reading that KVA arrived with 0.1.55. The void rule is written now
   and armed for the next engine.
3. **The engine's own memory report is not available on this path.** No `memory report` string, no user-facing
   `scratch` field: `scratch` appears only as internal region names (`SessionLoopScratch`, `prefill gemm: scratch`,
   PLE scratch). The `2.03 GB scratch` decomposition is a DSV4-engine feature (`#5570`), so on the Qwen path the
   field is `unreported` and the substitute is OS-side plus the engine's own sizing lines, which the templates in
   §3 quote verbatim.

Two further facts fell out of the strings, both declaration-relevant:

- **`prefill: the CPU share is ON by default for prompt chunks below 1024 tokens`** … *"answers can differ
  slightly from 0.1.40.3, mean KL ~0.004"*, `STRATA_PREFILL_CPU_SHARE=0` to turn it off. That is a text-changing
  default on our line that the declaration list has never carried, and it fires on exactly the arms whose chunk
  clamps to 512.
- **`--mmap-experts` carries a measured cold/warm pair** the notes had never quoted: *"measured 71.97 vs 34.78
  ms/token cold vs warm"* - the engine's own version of our "a rate inherits the machine's prior workload" rule.

## 8b. A start can fail at warmup when post-load commit headroom is thin (2026-11-16)

`CUDA error: shared object initialization failed` in `ggml_cuda_flash_attn_ext_mma_f16_case` /
`cudaFuncSetAttribute(MaxDynamicSharedMemorySize)` killed **6 of 17 starts** across two suites today, against **0 of 20**
in the ladder and **0 of 5** the day before, with an identical scheduler graph and a clean retry each time. Every one of
those runs sat at **`commit_at_ready` 0.45-0.87 GiB**. The mechanism is the class recorded on 2026-10-30 (Ollama `#17380`:
a pinned-host-buffer allocation failing under commit pressure degrades silently and the first kernel launch dies) and on
2026-10-11 (our own `-b 512 -ub 512` workaround). Two consequences for a declaration:

- **`commit_at_ready` below ~1 GiB is a warning, not a fact to discover later**: record it, and prefer a start that leaves
  more. The admission gate cannot see this - that is why the field exists.
- **A start that dies in warmup is re-queued once before an arm is called broken**, and the attempt count is declared.
  Without that rule, a flake reads as a model or engine defect - the 2026-11-01 `#4879` class in a different costume.

## 9. Void rules

**Before start.** An arm is not started, and the reason is written, when any of these is true:

1. A **size check is the only pack check** on a pack whose repository has moved revision since staging.
2. `STRATA_KVA` is set on a `q2_0` native pack (**>= 0.1.55 only**; `#5289`, 8/8).
3. Free physical < 9 GiB, free commit < 8 GiB, or free VRAM < 0.5 GiB (the env gate, unchanged since 2026-09).
4. The card is not idle for the ladder's whole duration (`comfy` busy or WSL running): contention cost 4 of 12
   arms on 2026-10-31 and cannot be subtracted afterwards.

5. **The pack's `expert_count` is not 512** on engine **0.1.60** (`#6134`): its first prefill fails with
   `could not copy experts 256.. of layer 0`, where **0.1.47 served the same pack with less free VRAM**. Declare
   `expert_count` from the header read (§2) and VOID before start.
6. **`-DSTRATA_MMQ=ON` is absent from a locally built 0.1.60 engine whose content will be quoted** (`#6130`): an RX
   7900 read `STRATA 412` for `STRATA 42` until it was rebuilt with the llama.cpp kernels, so **no text-identity claim
   across 0.1.59 -> 0.1.60** holds without that build flag declared.
7. **A `qwen4exp` long-context row on llama.cpp `>= b13159` is VOID until `#34698` is bisected** (`#33007` vs
   `#34164`; 17/20 -> 1/20 at 406K, wrong answers one line early). Our `b12611` predates both; the `longctx` battery
   is 65K and cannot reach 406K.
8. **A BF16-activation arm with CUDA graphs on is VOID** (`#34681`: F16->F32 graph replayed for BF16 runs the F16
   kernel, 8,192/24,576 wrong; `GGML_CUDA_DISABLE_GRAPHS=1` is the control). `#33024` is default F32 and no caller
   sets BF16 output today.
9. **`LLAMA_MOE_CACHE_IN_GRAPH=1` with a drafter is VOID** (`#34508`: broken code on a 3060 12 GB; `=0` works).
10. **A decision-model row whose prompt exceeds `LLAMA_MAX_DECISION_SPANS` = 1024** (`#34514`) fails with `-1`
   (`too many spans`), not a rate; record `llama_n_spans_max()` and `-ub`.
11. **Sparse attention stays FP16 only** (`#31234`, R9700-only evidence, not NVIDIA); declare the FA quant list.
    **`GGML_CUDA_NORM_Q8`** is default on from `b13267` (`#34122`), not used with `GGML_CUDA_GRAPH_OPT=1`; declare
    the env value. **`#33425`** (q4_0/q5_0 FA Q8_1) is closed unmerged; q8_0 unaffected.

**After the load, before the arm (added 2026-11-17).** A 0.1.60-class build can put a **MoE down projection on the
CPU** without saying so: `GGML_PREC_F32` on `ffn_moe_down`'s `src1` makes CUDA reject `MUL_MAT_ID`, and then every
layer's down projection runs on the CPU - `pp512 756 -> 158`, `tg128 44.7 -> 5.5`, ABA, silent (`#30704`). The check is
the **per-layer offload printout with no `CPU` on a down projection**; a load that shows one is void for any rate
measurement, and it costs one start and no download. It is the class of 8x that no rate instrument attributes.

**Build boundary (added 2026-11-15, table in §12).** An arm is not started on a build below the boundary of a
feature its configuration uses, and an arm taken below one is void with the boundary quoted, not with "old build".
Today that is one line: **`-nkvo` added to `--moe-cache-mib` is legal from `b12383` and VOID below it** (`#31775`;
below it the load aborts at `src/llama-moe-cache.cpp:560` and measures nothing). The check is the build id from
`--version` against §12, **not the release name** - `v1.0.0` is still `b12359`'s tree and sits below it.

**After start, from the arm's own log** - the gate `ai_bench/staged-strata-0.1.47/control/chunk_ladder.py` already
enforces these mechanically:

5. The declared chunk differs from the granted chunk, **or** a clamp line appears (rule 1).
6. The lend region had 0 experts in RAM **and** the file tier was unbuffered (rule 2). 0-lend *with* "the file
   cache can keep them" is a warning, not a void - the engine fires `#669` before it builds the RAM copy.
7. The granted `expert cache N slots` differs from a declared `--expert-cache` (rule 3).
8. The engine ran a reserve other than the declared `--vram-reserve-mib` (rule 4).
9. `session state allocation failed` or `-> 0 slots`: a start failure, always void, re-queued.

**Never quotable, whatever the numbers say**

10. A rate from the app footer, monitor, model API or console: the vendor's own audit found those reading up to
    **632 tok/s where the per-request line read 50-75**, and "about half" where the denominator was the whole
    request (2026-10-21). Quote the per-request line and name numerator and denominator.
11. A prefill number without `resident=`, `prefill=`, `cache=` and `reserve=`.
12. A decode rate without a numerator, or a ranked comparison read off a distribution with overlapping ranges
    (our own 0.1.54/0.1.55 "regression" was retracted by its reporter as a warm-up artifact, 2026-11-02).
13. A KL row without `chunk=`, and an agent-prompt determinism claim at all.
14. A greedy `qwen4exp` identity claim across **any** two builds (`#34491`: two CPU builds differ by KLD 0.0316,
    equal to CPU-vs-GPU; two builds of one source are different numerical configurations), or a `qwen4exp` long-context
    row on `>= b13159` before `#34698` is bisected.
15. A batched greedy Strata row on **sm_89 below CUDA 13.2** (`#9828`/`#9829` exactness gap; `1066512be` locks ssp
    order only on CUDA >= 13.2). Our sm_120 / CUDA 13.5 is untested, not cleared.
16. A row claiming the AVX-VNNI Q4_K repack GEMM (`#33343`) on any tag <= `b13299` - no tag carries it (master 21
    ahead of b13299); name a post-b13299 build and the `--no-repack` logit control.
17. A `--override-kv` array-key row that treats exit 0 as the override having applied (`#34744` closed unmerged; array
    keys are silently ignored).
18. A Strata row whose vision/MTP/flash-next flag is read from `--features`/notes instead of the engine line:
    `#9816` `--vision cpu` ignored for Qwen4 Compact; `#9802` `--mtp off`/`--mtp on` no-ops; `#9777` feed 0.1.73 vs
    notes 0.1.79 for Flash-Next. Also `#9812` (past 64 tool images every request re-encodes all) and `#9810` (gfx1201
    0.1.79 slots/prefill/decode regression).

### 9b. Strata v0.2.45 / 0.1.97 void rules (added 2026-12-29)

19. **A Strata greedy row on v0.2.45 / engine 0.1.97 without request order, resume state and env flags is VOID**
    for a determinism claim (`#12205` Flash-Next reversing two concurrent requests changes token 5 with
    `--deterministic` and zero reuse; `#12204` Hy4 greedy replay changes at token 2 after a 380-token RAM restore;
    `#12203` DS4 request order changes token 4 zero reuse; `#12202` NCX EOS cold 1030-token vs 16 tokens after 1024
    resume; `#12201` Qwen3.6 FP4 unrelated request changes greedy zero-reuse; plus `#12144`/`#12133`).
20. **A Strata app import of Unsloth Qwen4-35B-A3B v3.5 on v0.2.45 is VOID** - `#12233` (open): import exit 5
    `unrecognized_or_unsupported_model_variant`, Qwen4 pins still match the pre-v3.5 payload (shard1
    24,719,106,144 -> 25,096,552,544 B, `output.weight` Q6_K -> Q8_0); `#12236` Qwen4 UD-Q8_K_XL fails to load
    ("native head: expected a natively supported output.weight"). Our 12-28 Unsloth v3.5 staging is blocked in the
    Strata app import until fixed.
21. **A Strata tool-call row on main engine 0.1.94 with a literal `</parameter>` inside tool arguments is VOID**
    (`#12221`): main engine 0.1.94 truncates it deterministically (0/3); q4_lite 0.1.94 preserves the tag. Not named
    among the 0.1.97 fixes, so open on 0.1.97 until retested.
22. **A q4_lite 0.1.97 row on AMD Windows, Linux HIP or macOS Metal is VOID / not comparable**: `#12248` RX 6800 XT
    Win11 (AMD) -26-29 % prefill / -26 % decode vs 0.1.94; `#12253` Linux HIP segfaults at startup (broken ROCm
    7.14.0 nightly `libhsa-runtime64.so.1`); `#12246`/`#12259` macOS Metal exits/fails load (`mtl: no function
    gemvw_8_16_1_8_4 not found`). Our box is sm_120 Windows CUDA 13.
23. **A bump to v0.2.45 expecting the Windows WDDM prefill fix is VOID**: `#12148` (Windows WDDM prefill slowdown fix
    for `#11895`) is an **open PR rebased onto v0.2.45**, not shipped; `#12159` (size VRAM reserve from other apps'
    VRAM, WDDM) is also open. Neither is in 0.1.97.
24. **A bump claim on this box must not read the vendor's RTX 5070 12 GB Compact+MTP row as a gain**: 0.2.44 -> 0.2.45
    8K 3,063/122 -> 3,155/121, 32K 2,921/128 -> 2,991/133, 128K 2,580/119 -> 2,616/126 is **+1-3 % prefill / +5 %
    128K gen** only - no bump is justified on throughput; the decision for this box is **no bump** (see §1b).

### 9c. Strata v0.2.49 readback rules (added 2027-01-02)

25. **A Qwen4-35B-A3B long-context row on v0.2.49 / 0.1.101 must record the engine patch version and repeat across releases** (`#13420`, open, community report): on an 8 GB RTX 3070 mobile with `qwen4-35b-a3b-gsq-rco-iq3_xxs` + DFlash2, 0.2.47 (engine 0.1.99) was the 16k peak (prefill 2756.1, decode 123.1 tok/s), 0.2.48 (0.1.100) collapsed below the oldest baseline, and 0.2.49 (0.1.101) recovered prefill/TTFT but decode is still ~14 % below that peak (106.2 vs 123.1); 0.1.97 and 0.1.99 were the peak.
26. **A Windows near-full-card Glimmer row reads "engine shared memory MiB" plus decode, not free VRAM** (`#13397`, PR open): WDDM puts the tiled repack's second buffer in shared system memory and leaves it there (RTX 3060 12 GB, Muse-Glimmer 1.5 30B IQ2_XS + DFlash 262K: code 46.2 -> 77.8, prose 17.7 -> 29.7, editing 80.4 -> 135.5 tok/s, shared mem 3,253 -> 2,869 MiB, prefill flat). Glimmer engine only, not a Qwen4 path.
27. **A Strata ncx row on Windows declares both the engine's RAM cut and the OS commit figure** (`#13406`, PR open): ncx counts only commit left now against the 6 GiB / 8 % floor (`#12023`) while the managed page file can still grow; RTX 3090 32 GB `--ram-gib 10` 0 -> 10 GiB. Our gate is the lab's own >= 8 GiB commit headroom.
28. **Temp 0 is not a determinism oracle on `strata-hy4` DFly2** (`#13410`, open, 0.1.99 linux HIP RX 7900 XTX): same-instance repeat 10/13 byte-identical (differences on the longest open-ended generations), drafter on vs off 11/13; declare drafting on/off and repeat count.
29. **A Qwen4 v0.2.49 `response_format` + `max_tokens` row must expect HTTP 502 on a length cut** (`#13389`, issue open; the 2027-01-02 scan numbered it `#13388`, which is a Windows code-page-1251 test PR): a `response_format` reply ending on `finish_reason: length` returns HTTP 502 `structured_output_failed` (a stream gets an error event instead of the final chunk), so a gateway on 5xx can fail over.
30. **A NemoChonk 0.1.100/0.1.101 row declares expert slots, the slot/parallel flags and the backend** (`#13394` 0 expert slots, minimum 8, after the update - 0.1.101 does not fix it; `#13425` `park_live_solo_slot` SWA wrap copy OOB with `--parallel 2 --slot-cache-mib`; `#13399` Arc A770 SYCL first token 2147483647 from NaN logits), and **a bump to v0.2.49 on this box is not justified** - `#12357` open on the unchanged Windows CUDA main engine 0.1.97.

## 10. Fields the catalog still lacks

Named so the next scan does not re-derive them: **engine-reported `scratch`** (§8 item 3, needs a newer engine or
a DSV4 path), **power draw** (`#5490`: decode halved while GPU power fell 400+ -> 300-330 W and cache hits stayed
99 % - a decay our token and VRAM instruments cannot see), **verify-window MiB from the log** (declared in §5 but
only measurable if the engine prints it), and **the `.strp` calibration text** for our learned profile (the *pack's*
calibration text is now a field, §2 `pack_calibration_text`). Two more were added on 2026-11-15 and are `unreported`
rather than missing: the **prefill ring** and the auto value it replaced (§4, needs >= 0.1.59 or a `strings` hit on
0.1.47), and the **expert-read mode** (§3, needs the tier line plus the declared value side by side).

## 11. Copy-paste block

```yaml
# identity
engine_version: ""          # strata.exe --version
engine_build_id: ""         # from the release feed; --version prints none
engine_binary_sha256: ""
engine_arch_list: ""        # sm_75, sm_86, sm_89, sm_120, compute_120
toolchain: ""
strata_release: "0.2.49"    # 2027-01-02: app 0.2.49, Control 0.1.101; shape engines 0.1.101 glimmer/inkling2/nemochonk/q4_lite, 0.1.100 hy4, 0.1.99 dsv41/ling32; Windows main engine still 0.1.97 build 233fe3b3d560; 75 assets, feed seq 175; no bump - #12357 open (§1b)
strata_app_version: ""      # 0.2.49: Control 0.1.101, engines 0.1.101 (glimmer/inkling2/nemochonk/q4_lite), 0.1.100 (hy4), 0.1.99 (dsv41/ling32), Windows main strata-engine CUDA 0.1.97 / HIP 0.1.98 (§1b)
strata_control_version: ""
strata_route: ""            # main engine | q4-lite (0.2.30 changed a 12 GB NVIDIA card's default)
ollama_release: "v0.40.26"      # 2026-12-29: stable, unchanged since 12-24 (published 12-24T04:43:37Z); llama.cpp b13665; installed pin 0.40.6; #21046/#21039/#21027/#21038 open (§1c)
comfyui_release: "v0.49.0"     # 2026-12-19: newest published; v0.49.1/.2/.3 tag-only, release 404; #18562 open (§1d)
# pack
pack_repo: ""
pack_revision: ""           # 2026-12-29 pins: unsloth/Qwen4-35B-A3B-GGUF e1bd2361e113 (README-only from 61e125a455, v3.5 payload unchanged); Xylolabs/Qwen4-35B-A3B-GSQ-RCO-GGUF 28b8dd1b17c4 (IQ3_M 18.17 GB / IQ4_XS 20.32 GB; latest 2b358cf30fb1, imatrix only) (§2)
pack_src_sha: ""            # unreported if the pack ships no .src_sha
pack_files: []              # name, bytes, sha256
pack_tensor_types: ""       # expert down projection type, from one header read
sidecars: []                # mmproj / mtp / dflash: name, bytes, quant
pack_calibration_text: ""   # UNVERIFIED when the publisher declares none (both our packs)
hadamard_folded_pack: ""    # tested 2026-12-15: jan1k/Qwen4-35B-A3B-Genesis-Hadamard-NVFP4-GGUF, 40.14 GiB, b13333 (§2)
hadamard_folded_pack_sha256: ""   # 10914727f24d9b658950e751eb4d094cf3e729f64f39521c47d0103c193fa980 (§2)
hadamard_folded_pack_limits: ""   # 120 folded weights, block size 16, 2 rotations / 4 sign vectors; attn_qkv_gate NOT exercised; numerical equivalence untested (§2)
# host before the load
host: {free_physical_gib: 0, free_commit_gib: 0, pagefile_mib: 0, commit_limit_gib: 0,
       free_vram_mib: 0, wsl: stopped, comfy: idle, prior_workload: ""}
# memory contract
resident_declared_gib: 0
resident_granted_gib: 0     # FileExpertSource: ... exceeds available ...
expert_cache_declared: 0
cache_granted_slots: 0      # expert cache N slots, X GiB of VRAM
vram_reserve_mib: 0         # accepted, not in --help
file_tier_line: ""
engine_memory_report: unreported   # no report on the Qwen path in 0.1.47
free_vram_per_request_mib: []      # one sample per request
wddm_shared_usage_mib: 0
expert_read_mode: ""        # file mapping | unbuffered (§3; this box is the boundary)
cast_buffer_pin: ""         # ComfyUI arms: aimdo_enabled + the pin's size if it stalls (§3)
# prompt path
prompt_tokens: 0
prefill_declared: ""        # auto | auto:16384 | N
chunk_granted: 0            # prompt chunk auto: N tokens
clamp_line: ""
prefill_borrow: ""          # present (--no-prefill-borrow) | absent-by-binary
prefill_cpu_share: ""       # ON below a 1024-token chunk, mean KL ~0.004
lend_region: ""             # #669 line
prefill_ring: {declared: "", auto: unreported}   # 0.1.59+: STRATA_PREFILL_RING and the auto value
ubatch: null                # llama.cpp rows
batch_slots: 1
prompt_cache: {reused: 0, checkpoints: 0}
first_request_ttft_s: null  # before any warm-up
# speculation
drafter: ""                 # Drafting: <mode>
spec_n: 0
draft_conf_in_force: ""     # never "auto"
drafts: {accepted: 0, offered: 0}
mtp_dir: {quant: "", bytes: 0}
verify_window_mib: null
spec_kernel: ""             # #31533 few-row MMQ: in >= b12359, not in b12208 (§12)
llama_cpp_gate: "b13876"  # 2026-12-31 (supersedes the 12-30 gate b13810): newest tag and newest release b13876 6ea86e8416 2026-12-31T18:47:34Z 35 assets (#36074 SYCL DPAS FA), = master; claim-time refresh 2026-12-31T20:22Z UTC; v1.3.0 released 2026-12-31T14:33:09Z with 1 source asset nightly-tag.txt, bump #36418 is b13865 f1abd29bce (35 assets landed 14:33:22Z, tag-only at the 12-31 scan) (§6)
unsloth_fork_qwen4_gate_f16: ""  # fork-only unslothai/llama.cpp #1226 (open 2027-01-02): Qwen4 gate F16, claimed KLD -3.2..-14.9% (3-15% band); GGML_CUDA_SRC1_F16=0 and GGML_CPU_SRC1_F16=0 disable; no run, build+run gated on sanction (§6)
unsloth_fork_cpu_dot_rows: ""    # fork-only unslothai/llama.cpp #1225 (open 2027-01-02): AVX2/AVX-512 RAM-expert Q4_K kernels, up to 3x per-core prompt, LLAMA_MOE_CPU_MISS=1 beside a card, bit-identical; GGML_CPU_DOT_ROWS=0 disables; no run, build+run gated on sanction (§6)
dflash2_drafter_sha256: ""  # sha256 of the loaded drafter GGUF; b13385 conversion is 78d6904e… (§5)
dflash2_target_feature_tap: ""  # attn_input (b13385-converted) | layer_input (published 12-09, no key) (§5)
dflash2_draft_n_max: 3      # --spec-draft-n-max; 3 is measured best; 1..7 ladder (§5)
# determinism
chunk: 0                    # identical to chunk_granted, restated for KL rows
expert_cache_on: true
adapt_async: 0
route_prior: absent-by-construction   # 0.1.47 predates the printed state
strata_kva: absent-in-binary           # >= 0.1.55: void on q2_0
top_k_impl: null
cccl_version: null
expert_profile: {path: "", sha256: "", calibration_text: undeclared}
compiled_locally: false
compiler_minor: ""          # nvcc minor; CUDA 13.2 + IQ1_S on sm_120 is a miscompile (§6)
build_pair_kld: {a: "", b: ""}   # qwen4exp: both build ids on any KLD row (§6)
qwen4exp_longctx: ""        # >= b13159 is VOID until #34698 is bisected (§12)
llama_moe_cache_in_graph: "" # =0 when a drafter is loaded (#34508)
ggml_cuda_norm_q8: ""       # default on from b13267; control =0 (#34122)
tool_call_two_args: false   # two-property tool asserted for both JSON and SSE (§6)
# client
client_sent_samplers: true
```

---

## 12. What is VOID below which build

Added **2026-11-15** so that no line elsewhere has to carry a build boundary of its own, and so that a superseded
boundary reads as superseded. A row is **void** when its build sits below the boundary of a feature it uses; the
reason written in the row is the boundary's own line, never "old build". The check is always the **build id**, never
the release name.

| feature the row uses | boundary | why the boundary, and what happens below it | readback |
|---|---|---|---|
| **`-nkvo` added to `--moe-cache-mib`** | **`>= b12383`**, published 2026-11-14T14:43:25Z | `#31775` is the scheduler abort on this pairing, and `b12383` is the **first tag containing its merge commit** (`compare/c56be864f...b12383` -> **behind 0**; there is no `b12382`). Below it the load fails at `src/llama-moe-cache.cpp:560: the experts of layer 0 are selected in the same split as their MoE cache lookup` - a start failure that measures nothing, not a slow row. Payoff from the tag up, as the fix's commenter measured it: `-nkvo` prefill **pp512 397 -> 435** on Qwen3.6-35B-A3B and **264 -> 345** on Qwen3.8-Flash-Next, **tg unchanged**. | build id in `--version` >= `b12383`; `gh api repos/ggml-org/llama.cpp/compare/c56be864f...<tag>` -> `behind 0` |
| deterministic tied Top-K (§6 `top_k_impl`) | **`>= b12208`** | `#31084` *is* that merge commit (`compare/b12208...57d04820df` identical): mean KLD **0.0011 -> 0.000000**, same-top-p **99.48 -> 100.000 %**. Below it a "same flags, same answer" row is not one. Still route-dependent at **CCCL >= 3.4.3**, where single-token decode goes through `DeviceTopK` - so the row names the implementation beside the build. | build id + `cccl_version` |
| MTP / speculative rows - **a comparability boundary, not a void** | `#31533` is in **`>= b12359`**, not in `b12208` | A speculative row below the kernel is a **different configuration**, not a wrong one: our b11461 row (+31.2 % per token, -7.3 % wall) predates the kernel that makes the verify step cheap, so it may not be compared with a later MTP row in either direction. Declare `spec_kernel` (§5). | `gh api repos/ggml-org/llama.cpp/compare/0fb8f1577...<tag>` |
| ComfyUI cast-buffer reset on the non-aimdo path (§3) | **in no release we hold** | `#17122` / `#17123`: since `#14372`, `reset_cast_buffers()` runs only when `aimdo_enabled` is true, so `LARGEST_CASTED_WEIGHT` can pin ~13 GB of an encoder's mapping through a 15 MB tensor. `v0.45.0` is still the newest published release and `v0.45.1`/`v0.45.2` are still 404, so there is no version to pin to; whether `#17123` has merged is **UNVERIFIED** in the 2026-11-15 scan. An image arm on the non-aimdo path states the pin rather than calling the stall an OOM. | release feed (`v0.45.0`); PR state of `#17123` |
| GGUF tensor parsing - **not ours**, recorded so it does not silently become ours | the advisory's own range: vulnerable **< b7437**, patched **b7824**, leaving **b7437-b7823 unclassified** | `#32334` / **GHSA-96jg-mvhq-q7q7** (CVE-2026-33298), heap overflow in GGUF tensor parsing. Every build this lab pins is far above it, so it adds no boundary - it is a scanner problem (a gap in the advisory), not an engine one. | advisory text; build id |
| **`qwen4exp` long-context exact recall (§6)** | **VOID on `>= b13159`** until `#34698` is bisected | `#34698`: 406K-token exact-retrieval prompt reads **17/20 on `b13144`/`b13146` and 1/20 on `b13159`/`b13171`/`b13265`**, wrong answers usually the line before; the 13-commit range holds `#33007` (QSA K/V row lists) and `#34164` (PLE conv), no bisect. Our `b12611` predates both, and the 65K `longctx` battery cannot reach 406K. | build id + prompt tokens + `compare/b13146...b13159` |
| **BF16 activation with CUDA graphs on** | **VOID** (no boundary until fixed) | `#34681`: graph captured for F16->F32 replayed for BF16 runs the F16 kernel; **8,192 of 24,576 wrong** (`0x3f80` -> 1.875 for 1.0); `GGML_CUDA_DISABLE_GRAPHS=1` clean. `#33024` default F32; no caller sets BF16 output today. | graph setting + dtype + disable-graphs control |
| **`LLAMA_MOE_CACHE_IN_GRAPH=1` + drafter** | **VOID** (no boundary; use `=0`) | `#34508`: broken code on a 3060 12 GB with a drafter, `=0` works; first bad commit claimed `b13146`. | env value + drafter line |
| **CUDA/HIP tile `q4_0`/`q8_0` K/V + sparse attention (§6 `fa_tile_quants_sparse`)** | **first tag `b13267`** | `#31234`: tile kernel reads q4_0/q8_0 K/V as stored (head multiple of 32, <= 64 Q columns; `GGML_CUDA_FA_QUANTS` already has both); **sparse attention stays FP16 only**; **measured on R9700 only, not NVIDIA**. | build id + FA quant list + sparse flag |
| **`GGML_CUDA_NORM_Q8` fused norm q8_1 rows (§6)** | **first tag `b13267`**; default on | `#34122`: default on, `GGML_CUDA_NORM_Q8=0` off; RTX PRO 6000 Blackwell +7.0 % qwen2.5-0.5B Q4_K_M, +3.0 % Qwen3.5-35B-A3B Q8_0, +2.5 % gemma4, +0.6 % Qwen3.8-27B; perplexity/MTP identical; tested Blackwell sm_120 only; **not used with `GGML_CUDA_GRAPH_OPT=1`**. | build id + env + `GGML_CUDA_GRAPH_OPT` |
| **decision spans cap (§6 `decision_spans_limit`)** | **first tag `b13235`** | `#34514`: `LLAMA_MAX_DECISION_SPANS` = 1024; `encode`/`decode` return `-1` with `too many spans, n_spans = X > 1024`; `llama_n_spans_max()` (64 pooling, 1024 decision); buffer 20,146 -> 3,989 MiB at 16,384. | `llama_n_spans_max()` + span count |
| **`qwen4exp` identity across any two builds (§6 `build_pair_kld`)** | **VOID as an identity claim** | `#34491`: CPU `b13004` vs CPU `b13209` KLD **0.0316** (99 % 0.296, top-p 92.01 %) equals CPU-vs-Vulkan 0.0325 / CPU-vs-ROCm 0.0334 against Qwen3.6's 0.0080; build = backend in the numerical column. | both build ids |
| **IQ1_S MoE + CUDA 13.2 on sm_120 (§6 `compiler_minor`)** | **VOID on CUDA 13.2** | `ik_llama #2525` nvcc miscompile: GPU perplexity **695,392** vs 6.22 CPU / 6.17 on 13.4; `-ncmoe 48` correct, `-ncmoe 27` garbage; IQ2_XXS/IQ4_XS unaffected. Ours is 13.5 + Q4_K_M; declare the compiler minor. | `nvcc --version` + build record |
| **`#33425` q4_0/q5_0 FA Q8_1 correction** | **not merged** | Closed unmerged; q8_0 unaffected. Do not claim the correction on main. | issue state + FA quant types |
| **AVX-VNNI Q4_K repack GEMM (§6 `avx_vnni_q4k_repack`)** | **first tag > b13299** (none yet; `#33343` merged 21:07Z, master 21 ahead of b13299) | `505128bff`: +36 % pp512 on i7-13700 Qwen3.5-4B Q4_K_M, tg unchanged, logits bit-identical; `--no-repack` changes logits as the path control; MSVC untested; `b13298`/`b13299` do not carry it. | build id + `--no-repack` control |
| **`#34046` qwen35/35moe last-layer crop** | **first tag `b13298`** | Moves `inp_out_ids` crop after `build_attn` in last full-attention layer; bit-identical greedy on 2B/4B/9B/35B MoE (`-ncmoe 26`)/27B with and without `draft-mtp`; MTP path untouched; prefill +0.04 to +1.13 % on Arc B580. | build id + greedy check |
| **`#34635` non-host CPU MoE experts** | **first tag `b13298`** (`16284da37`) | MoE cache reads via `ggml_backend_tensor_get`; every ubatch of those layers must go through cache: **`-ub <= 32`** and cache must hold one ubatch else throw. Recorded only; not our config. | build id + `-ub` + buffer placement |
| **Strata batched greedy on sm_89 below CUDA 13.2 (§6)** | **VOID on sm_89, CUDA < 13.2** | `#9828`: request A fourth token 1196 vs 1073 sharing a decode step (two-row Q8 hyper-connection read, two sm_89 GPUs); `1066512be` locks ssp order only CUDA >= 13.2; our sm_120/CUDA 13.5 untested. | GPU arch + CUDA version + batching |
| **ComfyUI v0.49.0 as a release (§6)** | **not a release** | `v0.49.0` tag has a 404 release (`81ede5430`); release list still v0.48.0; a tag is not a release. | release page state |
| **ComfyUI hooked conditioning + dynamic VRAM + bf16 checkpoint in fp16 (§6)** | **VOID path until `#18448`** | `#18447`: `mat1 and mat2 must have the same dtype, but got Half and BFloat16`; renders with `--disable-dynamic-vram`; dummy zero-weight rank-1 LoRA repro. | args + dtype + dynamic VRAM flag |
| **ComfyUI `v0.49.3` as a release (§6)** | **not a release (404)** | `v0.49.3` tag `a75193d3fb` answers **404** as a release; `v0.49.1`/`v0.49.2` also 404; newest published still `v0.49.0`; backport PR `#18569` closed 12-18T18:33Z. | release page state + tag sha |
| **ComfyUI img2img `denoise < 1.0` on GPU (§6)** | **VOID path until `#18562`** | `#18562` (open, updated 12-18T13:57Z): img2img `denoise < 1.0` on GPU silently returns (approx.) the input image, prompt has no visible effect; works at denoise 1.0 GPU and 0.65 CPU; reproduced with and without `--disable-dynamic-vram`. | issue state + denoise + GPU/CPU + prompt ablation |
| **ComfyUI Qwen3.5 vision patch embed Conv3d on AMD (§6)** | **needs build with `#18584`; AMD path** | `#18584` PR (fixes `#18540`): `Conv3d` kernel=stride on single patches -> linear layer; cudnn disabled (AMD newer than RDNA2) makes ATen's native path segfault on ROCm 7.2 from 96 patches; not our CUDA box. | ComfyUI build/tag + GPU arch + cudnn state |
| **ComfyUI MiniMax H3 single-element list latent (§6)** | **needs build with `#18583`** | `#18583` PR (fixes `#18495`): unwrap single-element list latent in `MiniMaxH3ImageModel.forward` (`x.device` AttributeError). | ComfyUI build/tag + latent list shape |
| **`#34744` `--override-kv` array keys** | **not fixed (closed unmerged)** | Array keys parsed, exit 0, silently did nothing (`llama_model_kv_override` has no array encoding; array readers bypass overrides); scalar overrides still apply. | issue state + value readback |
| **`#34276` router `/v1/models` context_length** | **first tag `b13515`** (`3e3b487943`, release object 2026-12-19T14:25:25Z) | Router reported `n_ctx_train` instead of the allocated `--ctx-size` for `context_length` (closes `#34258`); a server row reads `/v1/models` against its `--ctx-size`. | `/v1/models` `context_length` + `--ctx-size` |
| **`#26460` KV cache re-created when FA resolves disabled** | **first tag `b13516` (tag-only)**, commit `8f3abefc73`, release 404 | Re-creates the KV cache when flash attention resolves to disabled (performance and layout bug); `master` is 2 ahead of `b13515` / 1 ahead of `b13516` with `#35218`. | build id + `-fa` setting + compare `b13515...<tag>` |
| **`#35218` server drops `u8path()`** | **master only** (2 ahead of `b13515`, commit `075e6c75d9`) | Not in `b13515` or `b13516`; server-only change, no kernel row crosses it. | build id + compare `b13515...master` |
| **`#35585` llama serve without a model as the service** | **first tag `b13759`** (commit `fb64e154a6`, release object 2026-12-28T16:03:08Z, 36 assets) | `llama serve` with no model ran a separate foreground router that `llama service` / `llama serve -hf` could not see; now runs the service in the foreground and passes the client's HF cache to spawned models. Server-only; no kernel row crosses it. | build id + `llama serve` vs `llama service` behaviour |
| **`#33248` MoE host cache (`--moe-cache-host-mib`)** | **first tag `b13758`** (commit `df263f8d22`, release object 15:04:56Z, 36 assets) | New host RAM tier between the model files and the device expert cache (`GGUF -> host tier -> device cache`), sized by `--moe-cache-host-mib` or picked by `--moe-cache-fit`; experts stay mmap'd; misses read with the direct-I/O reader when experts do not fit the RAM left, else the page cache; tier pinned in chunks up to 512 MiB, overflow pageable, then cut with a warning; **no tier for layers already pinned (`-lm none|mlock|dio`) or whose experts all fit the device cache**; CPU share still reads mmap'd experts. A `--cpu-moe` cache row on a build >= `b13758` names this flag and whether a host tier was allocated. | `--moe-cache-host-mib` in argv + cache/host-tier lines |
| **`#34310` CUDA pipeline quantized MoE MMQ** | **first tag `b13760`** (commit `5f73971935`, release object 20:46:08Z, **0 assets**) | Two-stage cp.async pipeline for quantized MoE matmul, Q4_K/Q5_K/IQ4_XS weights with Q8_1 activations, fused gate/up+SwiGLU, tile choice from mean tokens per expert; falls back to MMQ outside supported shapes. GPU-expert path only. | build id + expert placement |
| **`#35548` CUDA few-row MMQ for F8_E4M3 `MUL_MAT_ID`** | **first tag `b13761` (tag-only)**, commit `e87e6459b5`, release 404 | Few-row MMQ for FP8 MoE expert matmuls (verify-sized batches); FP8-experts path only. | build id + expert tensor type |
| **`#35686` MiniCPM-o 5.5 text and vision** | **first tag `b13762`** (commit `5b90097e94`, newest tag/release 21:49:10Z) | MiniCPMO architecture, text + vision converters, `mtmd` support. New architecture; no released row of ours uses it. | build id + model architecture |
| **`#36124` / `#36127` K-quant fp16 super-block scale underflow** | **open issue / open PR, not in any tag** (re-checked 12-29: both open) | `llama-quantize` divides `max_scale` and converts `d` to fp16, so a 256-weight block with max abs < ~1.22e-4 (Q6_K) or 1e-5-2e-5 (Q4_K/Q5_K) stores `d = 0` and erases the block (100-298 % RMS error where the format holds 2-9 %); `#36127` floors `d`/`dmin` at 2^-24, normal output byte-identical. Encoder-only: an existing K-quant pack is not invalidated (dequant unchanged), a future re-quant uses a build with `#36127`; our `q2_0` pack is not a K-quant. | `llama-quantize` build id + per-block `d` readback |
| **`#36076` `--swa-full` + RAM prompt cache output change** | **closed-unretested 12-29** (VOID caveat stands until re-measured on a release) | `--swa-full` with RAM prompt cache silently changes output (gemma-3-270m F16, M4 Metal, b13368; prompt 1250 tokens at temp 0, another chat reuses the slot, first prompt re-sent: 5/8 answers changed, largest first-token logprob shift 1.744; without `--swa-full` 0/8, shift 0.015). Closed 12-29T12:09:39Z by its reporter citing `#34469` (b13791 `--swa-full` keep-all), **not independently retested on a release**. | `--swa-full` + prompt-cache state in argv; two-run answer/logprob check |
| **`#36108` `--swa-full` shared-prefix deadlock** | **VOID for shared-prefix multi-slot; `--parallel 1` not affected**; fix PR **`#36160` open** | Two requests sharing a prompt prefix wait forever (3/3, LFM3 1.7B, `-np 4 -c 65536 -kvu --swa-full`; `select_donor` picks slot 0 holding S+C, slot 0 copies S+P so slot 2 waits forever). Both issue `#36108` and fix PR `#36160` confirmed open 12-29. | `-np` + `--swa-full` + `--kvu` in argv |
| **`#35930` KV-shift RoPE attn_factor compounding** | **VOID lifted at `b13789`** (`#36012`, first tag `b13789`, 2 assets) | `#35930`: `build_rope_shift` re-applied `rp.attn_factor` on already-roped keys at every KV context shift (exponential key-norm compounding; Ollama `#19457` twin). `#36012` `llama: do not re-apply the RoPE magnitude factor on K-shift` is first in `b13789`; the void applies only to context-shift rows and our `-c 32768` rows without shift are unaffected. | build id + `compare/#36012...<tag>` + any context shift in argv |
| **`#33248` MoE host cache (`--moe-cache-host-mib`)** | **first tag `b13758`**; **engages only at `-ub` <= 32** | `llama_moe_cache: add disk-backed host cache`: host RAM tier between model files and device cache, 512 MiB pinned chunks, `--moe-cache-fit` may pick it; commenter: cache engages only for `-ub` <= 32 and falls back to mmap at `-ub 1024` / with `ngram-mod`. A `--moe-cache-host-mib` row declares `-ub` and the host-tier line; our `-ub 512` arms are outside it. | `-ub` + `--moe-cache-host-mib` in argv + host tier log line |
| **`#34469` `--swa-full` keep-all cells** | **first tag `b13791`** (36 assets) | `kv-cache: keep all SWA cells with --swa-full for slot save/restore` (SWA models); fixes slot restore `cache_n 0`; body claims attention mask/output unchanged. Issue `#36076` closed by its reporter citing this, not retested on a release. | build id + `--swa-full` in argv + two-run answer check |
| **`#36187` / `#36188` Windows shared-GPU-memory prompt-cache OOM** | **open issue / open fix PR, not in any tag** - VOID class on Windows | Windows CUDA shared graphics memory (~half RAM, 15.56 GB on 32 GB) counts `cudaHostRegister` of a saved chat prompt cache, then a copy OOMs; Qwen4-35B-A3B UD-Q3_K_XL, RTX 5080 Laptop 16 GB + 880M iGPU, 32 GB RAM, flags `-fit off -ngl 99 -ncmoe 26 --moe-cache-mib 3000 -ub 2048 -b 2048 -ctxcp 4 -fa -ctk q8_0 -ctv q8_0 -np 1 -lm none -c 65536 -cram 4096`; fix PR `#36188` skips temporary host registration on Windows when the batched copy kernel is unused. Same class as our 10-22 WDDM shared-segment note. | shared-segment usage (`GPU Adapter Memory\Shared Usage`) + prompt-cache save flags in argv |
| **`#36199` SWA unified KV multi-ubatch cell drop** | **open, not in any tag** - VOID for SWA + `kv_unified` + multi-slot | SWA model in unified KV cache drops window cells during multi-ubatch `prepare()`: gemma-3-270m F16, M4, build 13368, `kv_unified=true`, `n_seq_max` 4, >512 new tokens in one batch -> 13/20 rounds logits differ (max 4.488); `-np 1` (n_seq_max 1) likely unaffected. Declare `kv_unified` and `n_seq_max` on any SWA row. | `kv_unified` + `n_seq_max` + `-ub` in argv |
| **Strata 0.2.35 NVIDIA Qwen4 engine** | **stays `0.1.84`, NOT 0.1.85** | v0.2.35 ships app **0.2.35**, **Control 0.1.85**, new **`strata-nemochonk` 0.1.85**; the Windows **main `strata-engine` stays 0.1.84** (cuda13 532,961,619 B, sha `17ad9e29bb36`, sm_75/86/89/120/compute_120, min driver 580.65), **`strata-q4-lite` Windows stays 0.1.84** (cuda13 539,093,894 B, sha `6c7802119c9f`; 0.1.85 exists only as HIP/mac assets), and `inkling2`/`hy4`/`ling32` stay **0.1.83**. Qwen4 engines are 0.1.85 on AMD and Mac only. A Qwen4 Windows row on 0.2.35 names engine **0.1.84**; the 0.1.85 Windows download is `strata-nemochonk` only. | feed sequence 160 (generated 13:39:46Z) package versions; engine line |
| **`#10307` CUDA engine by GPU index** | **open in 0.2.35** | `nvidia-smi` skipping a capability (`0 [N/A]`) could make the saved GPU number pick the wrong CUDA engine (CUDA 13 for sm_61); readback is which engine arch list is installed per card. | installed component per card arch list; issue state |
| **`#8076` Windows zero-copy GGUF-in-place experts** | **open PR, not in 0.2.35** | Windows `--mmap-experts` had `STRATA_COLD_OVERLAP` default 0 (`linux_file_defaults()` Linux-only), copying missed experts' role slices each decode round (`dispatch jobs` ~136.7 ms/round); not shipped. Declare the switch if an arm assumes it. | issue/PR state + `STRATA_COLD_OVERLAP` |
| **`#10275` sm_70 V100 long-context fatal** | **not our arch** | 2x V100-PCIe 0.1.84 fatal `verify: illegal memory access` at ~175k context (device unrecoverable, Xid 8); VOID class on sm_70, our card is sm_120. | GPU arch + context length |
| **`#10281` Muse Glimmer in Strata** | **not supported in 0.2.35** | Vendored strata-llama has `LLM_ARCH_MUSE_GLIMMER` but `model_family.hpp` has no mapping; engine refuses Glimmer GGUFs as Unknown. A Glimmer row on Strata is not possible; llama.cpp runs it. | issue state + engine error |
| **`#36115` b13810 mtmd / `#36281` b13812 OpenVINO / `#35700` / `#36133` / `#36206` / `#36186` / `#33411` / `#35735`** | **first tags `b13802`..`b13812`** | `b13802` `#36163` CUDA small-K MMVQ loop overhead; `b13804` `#36186` CI/tests (HRX, Metal, OpenVINO, test-backend-ops); `b13805` `#36206` jinja `loop.changed`; `b13806` `#33411` HIP wmma mmq-few; `b13807` `#35735` ggml-hrx Windows CI (1-asset release, Ubuntu cudart only); `b13808` `#35700` disk prompt cache files mode 0600; `b13809` `#36133` `/completion` media marker in `/apply-template`; `b13810` `#36115` mtmd mobilenetv5 direct depthwise conv; `b13812` `#36281` OpenVINO fixes/perf (tag-only, release 404). A row on a build >= b13802 names the build id; none of these touches our single-GPU CPU-MoE `q2_0` or Qwen4 Q4_K_M llama-bench path (`#36206` jinja is a prompt-rendering change; remeasure a template row). | build id + `compare/<tag>...<commit>` |
| **`#36267` b13837 / `#35929` b13841 / `#35853` b13843 / `#36325` b13853 / `#36345` b13866 / `#36351` VOID >= b13842 / `#36342` / `#36379` / `#36378` / `#36376` / `#36365`-`#36368` / `#36418` b13865** | **first tags `b13837`..`b13866`; `#36351` VOID on builds >= `b13842`; `v1.3.0` = `b13865`** | `b13837` `#36267` CUDA misaligned MUL_MAT views fixed; `b13841` `#35929` native DFly2 drafting for HY4 Flash; `b13843` `#35853` Anthropic `/v1/messages` streaming content-block lifecycle; `b13853` `#36325` CUDA FA F16 accumulator overflow; `b13865` `#36418` v1.3.0 bump + `#36382` (35 assets landed 14:33:22Z; `v1.3.0` release 14:33:09Z, 1 source asset); `b13866` `#36345` DFly2 with quantized KV cache + mmproj (master-only at the 12-31 scan). **VOID/readback:** `#36351` (open) on builds **>= `b13842`** erases all context checkpoints between the oldest one and the last `--ctx-checkpoints-min-step` tokens on a side branch (9065 -> 1 cached) - a multi-turn `cached_tokens`/`reused` row on >= b13842 declares the build and `--ctx-checkpoints-min-step` until `#36375` or `#36415` lands (both open PRs). **Readbacks (open):** `#36342` MoE-cache timing side channel (`--moe-cache-fit`, single slot; 628/630) - privacy property on cache rows; `#36379` `quantize_q8_0` ignores imatrix (quantizer only, `q2_0` pack unaffected); `#36378` `-ctki` `--cache-type-k-indexer` PR; `#36376` GPT-OSS midnight template invalidates the prompt cache (`--chat-template-file`); `#36365`/`#36366` open and `#36368` closed 12-31T03:09Z `/infill` exceeds the context (workaround `-b < -c`). **Not ours:** `#36410` HIP Windows, `#36330` AMD Windows, `#36331` IQ few-row MMQ PR (no tag), `#36409` sm_89. | build id + issue state + `--ctx-checkpoints-min-step` on any multi-turn reused/cached_tokens row >= b13842 |
| **`unslothai/llama.cpp` #1226 / #1225 fork kernels (§6 `unsloth_fork_qwen4_gate_f16` / `unsloth_fork_cpu_dot_rows`)** | **fork-only; both PRs open at 2027-01-02, no stock llama.cpp build carries them** | `#1226` (head `eb281433431a`, base `pin-set10-x86rows`) puts Qwen4 gate activations in F16 and needs a quantised-gate pack; `#1225` (head `df6cf77a2d21`, base `pin-set10-mmidbf16`) adds AVX2/AVX-512 RAM-expert kernels for Q4_K/IQ classes including `LLAMA_MOE_CPU_MISS=1` beside an NVIDIA card. A stock build measures the old path -> a fork-effect claim on one is VOID; any number names the fork commit, base branch and switch values (`GGML_CUDA_SRC1_F16=0`/`GGML_CPU_SRC1_F16=0`, `GGML_CPU_DOT_ROWS=0`). | fork commit + base branch + env switch values; KLD pair or pp512/tg128 pair with the switch-off control |

**How this composes with §9.** The four before-start and five after-start rules there are unchanged; this table is the
*build* half of the same gate. Two consequences worth spelling out because both have been got wrong: a **versioned
release is a name, not a boundary** (`v1.0.0` is `b12359`'s tree - it contains `#31533` and **not** `#31775`), and a
**closed issue is not a moved boundary** (`#32170`, the lazy-KV PR, was closed unmerged at 2026-11-15T12:13:36Z, so
KV is still reserved before experts are placed and nothing in this table moved).

### 12b. Strata v0.2.45 / 0.1.97 boundaries and readbacks (added 2026-12-29)

| feature the row uses | boundary | why the boundary, and what happens below it | readback |
|---|---|---|---|
| **`#12148` Windows WDDM prefill slowdown fix** | **open PR, not in v0.2.45 / 0.1.97** | rebased onto v0.2.45; `#12159` (size VRAM reserve from other apps' VRAM, WDDM) also open. A bump expecting the Windows WDDM prefill fix measures the old path; VOID. | issue/PR state + engine version |
| **`#12233` Unsloth Qwen4 v3.5 import** | **VOID in the v0.2.45 app (open)** | Unsloth Qwen4-35B-A3B v3.5 (official 12-28 repack) not recognized: import exit 5 `unrecognized_or_unsupported_model_variant`, Qwen4 pins still match the pre-v3.5 payload; shard1 24,719,106,144 -> 25,096,552,544 B, two tensor types changed (`output.weight` Q6_K -> Q8_0). Our 12-28 v3.5 staging is blocked in the Strata app import. | import exit code + pack sha |
| **`#12236` Qwen4 UD-Q8_K_XL load** | **VOID on 0.1.97 (open)** | fails to load: "native head: expected a natively supported output.weight" (output.weight BF16). | engine version + pack header |
| **`#12221` Flash-Next `</parameter>` truncation** | **open, reported on main engine 0.1.94; not named among 0.1.97 fixes** | deterministically truncates a literal `</parameter>` inside tool arguments (0/3 on NS & ST; 3/3 on closing-tool-call/function/bare-lt); q4_lite 0.1.94 preserves tags. Our `q2_0` Flash-Next runs on the main engine; retest on 0.1.97 before trusting. | engine version + literal tool argument |
| **determinism cluster `#12205` / `#12204` / `#12203` / `#12202` / `#12201`** | **open (12-29 early)** | Flash-Next reversing two concurrent requests changes token 5 with `--deterministic` and zero reuse; Hy4 greedy replay changes at token 2 after a 380-token RAM restore; DS4 request order changes token 4 zero reuse; NCX EOS cold 1030-token vs 16 tokens after 1024 resume; Qwen3.6 FP4 unrelated request changes greedy zero-reuse; plus `#12144` Qwen4 CUDA T4 dump-logits changes greedy, `#12133` SYCL A770 adaptive-swap non-determinism. | request order + resume state + env flags |
| **q4_lite 0.1.97 regressions `#12248` / `#12253` / `#12246` / `#12259`** | **VOID on AMD Windows / Linux HIP / macOS Metal; not our sm_120 Windows card** | `#12248` RX 6800 XT Win11 (AMD) Qwen4-35B-A3B -26-29 % prefill / -26 % decode vs 0.1.94; `#12253` Linux HIP every engine 0.1.97 segfaults at startup (`libhsa-runtime64.so.1`, broken ROCm 7.14.0 nightly); `#12246` macOS Metal M5 Pro 24 GB Qwen4 Compact exits "mtl: no function gemvw_8_16_1_8_4 not found"; `#12259` macOS Metal Qwen4 fails load 0.1.97. | GPU arch + OS + runtime + engine version |
| **v0.2.45 engine-version split (`inkling2`/`ling32` stay 0.1.83)** | **engines 0.1.97; `inkling2`/`ling32` 0.1.83; no bump on this box** | app **0.2.45**, **Control 0.1.97**, engines **0.1.97** across `strata-engine` (main), `dsv41`, `glimmer`, `hy4`, `nemochonk`, `q4_lite`; **`inkling2` and `ling32` stay 0.1.83**. Windows CUDA13 main engine 680,746,609 B, build `233fe3b3d560+cuda13.0`, archs sm_75/86/89/120/compute_120, min driver 580.65; `q4_lite` 0.1.97 698,015,380 B, `hy4` 743,248,511 B (`f3e4f21b32+cuda13.0-win-x86_64`, adds sm_90), `glimmer` 587,738,375 B, `nemochonk` 578,089,848 B, `dsv41` 457,400,108 B. An Inkling or Ling row on 0.2.45 names 0.1.83. **No bump on this box**: the vendor RTX 5070 12 GB Compact+MTP row is +1-3 % prefill / +5 % 128K gen only; `#12148` still an open PR; installed main engine 0.1.66, so `#12221`/`#12205` matter only on a bump; `#12233`/`#12236` block the v3.5 pack import. | feed sequence 171 + engine line |
| **`#12196` DFlash2 env no bump/no log** | **open** | `DRAFTING=dflash2` on engine 0.1.94 gives no speed bump (worked 0.1.83) and no log line names the drafter; only counters. A DFlash2 row declares the flag and reads the drafter from the engine line, not the env. | env + drafter log line |
| **`#12158` Hy4 0.1.95 GGUF-native SQ packs** | **open** | strata-hy4 0.1.95 makes existing Hy4 SQ `.strata` packs fail `not a GGUF file (bad magic)`; a Hy4 SQ row names engine version and container. | engine version + pack magic/container |

### 12c. Strata v0.2.49 boundaries and readbacks (added 2027-01-02)

| feature the row uses | boundary | why the boundary, and what happens below it | readback |
|---|---|---|---|
| **`#13420` Qwen4-35B-A3B long-context regression** | **community report, open (0.1.101)** | 8 GB RTX 3070 mobile, `qwen4-35b-a3b-gsq-rco-iq3_xxs` + DFlash2, 8192 prefill, 256K: 0.1.97/0.1.99 were the 16k peak (0.2.47 decode 123.1 tok/s), **0.2.48 (0.1.100) collapsed below the oldest baseline**, **0.2.49 (0.1.101) recovered prefill/TTFT but long-context decode is ~14 % below the peak** (106.2 vs 123.1; cached experts 3072 -> 3181 at 0.2.48). A Qwen4 long-context row names the engine patch version and repeats across releases. | engine patch version + release pair |
| **`#13397` Windows near-full-card `glimmer` tiled repack (WDDM)** | **PR open, not in v0.2.49** | `repack_model_tiled_sm86()` allocates a second buffer; with the card nearly full WDDM puts it in shared system memory and keeps it there (weights read over PCIe). Same-day ABBA, Muse-Glimmer 1.5 30B IQ2_XS + DFlash 262K on RTX 3060 12 GB: code 46.2 -> 77.8, prose 17.7 -> 29.7, file edit 80.4 -> 135.5 tok/s, engine shared (system) memory 3,253 -> 2,869 MiB, prefill flat (554); with room (32K) nothing changes. Readback is "engine shared memory MiB" plus decode, not free VRAM. Glimmer engine only. | engine shared memory MiB + decode |
| **`#13406` `ncx` page-file growth in the Windows commit check** | **PR open, not in v0.2.49** | Windows cuts expert RAM so 6 GiB (or 8 %) commit stays free (`#12023`) but counts only commit left now; with the managed page file a 32 GB box loses most of `--ram-gib`. After: RTX 3090 32 GB `--ram-gib 10` 0 -> 10 GiB pinned expert RAM (ABBA). Log both the engine's cut and the OS commit figure (lab gate >= 8 GiB). | engine RAM cut + OS commit figure |
| **`#13410` `strata-hy4` 0.1.99 temp-0 variance** | **open; temp 0 is not a determinism oracle on that engine** | 13 fixed prompts at temp 0 on linux HIP RX 7900 XTX: same instance 10/13 byte-identical (three longest open-ended differ), drafter on vs off 11/13. Declare drafting on/off and repeat count for any Hy4 DFly2 drafting claim. | drafting on/off + repeat count |
| **NemoChonk 0.1.100/0.1.101 reports `#13394` / `#13425` / `#13399`** | **open; vendor/community reports** | `#13394` 0 expert slots (minimum 8) after the 0.1.100/0.101 update ("0.1.101 does not fix the issue"); `#13425` `park_live_solo_slot()` SWA ring wrap copy OOB (`cudaMemcpy invalid argument`, line 2251; 2x RTX 3090 24 GB, 1M ctx, `--parallel 2 --kv q8_0 --slot-cache-mib 16384`); `#13399` NemoChonk ncsy 0.1.101 Arc A770 first token 2147483647 (all logits NaN). | expert slots + parallel/slot flags + backend |
| **`#13389` `response_format` + `max_tokens` HTTP 502** | **open; scan numbered it `#13388` (that number is a Windows code-page-1251 test PR)** | A `response_format` (`json_object`/`json_schema`) reply cut off by `max_tokens` (finish_reason length) returns HTTP 502 `structured_output_failed`; a stream gets an error event in place of the final chunk; a gateway on 5xx can fail over. | HTTP status + finish_reason + `response_format` |
| **v0.2.49 engine split and no bump on this box** | **main engine unchanged; `#12357` keeps the bump blocked** | app **0.2.49**, **Control 0.1.101**; `glimmer`/`inkling2`/`nemochonk`/`q4_lite` **0.1.101**, `hy4` **0.1.100**, `dsv41`/`ling32` **0.1.99**; **Windows main `strata-engine` CUDA13 (Qwen3.8-Flash-Next) still 0.1.97 `233fe3b3d560+cuda13.0` 680,746,609 B**; feed seq **175**. Our `q2_0` Flash-Next pack runs on that main engine; `#12357` open -> **no bump** on this box; the 0.1.101 fixes are for glimmer/inkling/nemochonk/q4_lite only. | feed sequence + installed component versions |

---

Provenance: `NEWS-2026-10-23` .. `NEWS-2026-11-08` (the field-by-field history), `CHUNK-LADDER-AND-RESERVE-2026-10-26.md`
(the gate's four rules), `RESIDENT-ABOVE-8-2026-11-01.md` (`resident=` and the lend arithmetic),
`RESIDENT-DECLARATION-2026-10-31.md` (declared vs granted), `WDDM-SHARED-SEGMENT-2026-10-22.md` (the shared segment),
and the 0.1.47 asset read on 2026-11-09 (`--help`, `--version`, `strings`) recorded in §8. **2026-11-15** added the
`b12383` gate (§1, §12), `spec_kernel` and the MTP re-pricing (§5), `STRATA_PREFILL_RING` (§4), the expert-read mode
and the cast-buffer pin (§3), and `pack_calibration_text` (§2) - all from `NEWS-2026-11-15.md`, with the 1,100-item
null it re-reads quoted from `README.md` and `KNOWLEDGE-DEEP-2026-10-10.md`. **2026-12-13/14** added the Strata
0.2.30/0.2.31 declarations (§1b), `#34491` build-pair KLD, `#34514` decision-span cap, the `#34698` qwen4exp
long-context VOID, the `#34681` CUDA graph dtype VOID, `#31234` tile/sparse FA quants, `#34122`
`GGML_CUDA_NORM_Q8`, `#34508` MoE-cache-in-graph + drafter VOID, the MoE-cache PR declarations (`#34602`, `#34267`,
`#34635`, `#33425`), first-request `pcie_frac`, tool-call argument order and the two-argument tool assertion, and the
compiler-minor field (§6, §9, §12) - from `NEWS-2026-12-13.md` and `NEWS-2026-12-14.md`. **2026-12-16** added the
three DFlash2 declaration fields (`dflash2_drafter_sha256`, `dflash2_target_feature_tap`, `dflash2_draft_n_max`)
and the one-prompt/one-seed limit warning (§5) - from `results/qwen4-b13385-2026-12-16.md`. **2026-12-15** added the three `hadamard_folded_pack*` fields and their limits (§2, §11) - from
`results/qwen4-b13333-2026-12-15.md`. **2026-12-19** moved the llama.cpp build gate to `b13516`/`b13515`
(`b13515` release object at `14:25:25Z`, `b13516` tag-only commit `8f3abefc73`, `master` ahead 2 with
`#35218`) and added the open scan readbacks (`#35211`, `#35154`, `#35226`, `#35206`, `#35215`,
`#35219`/`#35145`, `#35056`) plus the `#34276`/`#26460`/`#35218` boundary rows - from
`NEWS-2026-12-19b.md`; no run was taken for this edit. **2026-12-19b** added the Strata
**v0.2.35** declaration (§1b: app 0.2.35, Control 0.1.85, new `strata-nemochonk` 0.1.85,
NVIDIA Qwen4 engine 0.1.84, q4-lite Windows 0.1.84, inkling2/hy4/ling32 0.1.83, feed sequence 160
at 13:39:46Z, fixes #10194/#10186/#10210/#10174/#10203/#10195/#10225/#10226/#10201), the
`strata_engine_selection` and `strata_windows_zero_copy_experts` fields (§6), the `strata_release`
copy-paste line (§11), and the readback boundary rows `#10307`/`#8076`/`#10275`/`#10281` and the
0.2.35 engine-version split (§12) - from `NEWS-2026-12-19b.md`; no run was taken for this edit.
**2026-12-19 (Ollama)** added the Ollama release declaration (§1c: `v0.40.25-rc0` prerelease
published 12-19T09:09:59Z with llama.cpp `b13494`, stable `v0.40.24`, and readbacks `#20689`,
`#20685`/`#20686`, `#20691`, `#20690`, `#20688`, `#20671`, `#20666`, `#20669`), the `#20685`/`#20686`
tool-argument note (§6) and the `ollama_release` copy-paste line (§11) - from `NEWS-2026-12-19.md` and
`NEWS-2026-12-19b.md`; no run was taken for this edit.
**2026-12-19 (ComfyUI)** added the ComfyUI release declaration (§1d: no release, `v0.49.3` tag-only
with release 404, `#18562` still open, `#18584` `Conv3d`->linear patch embed, `#18583` MiniMax3
single-element list latent, aimdo `#157` ROCm open-file limit), the five `comfyui_*` readback rows
and boundary rows (§6, §12) and the `comfyui_release` copy-paste line (§11) - from
`NEWS-2026-12-19.md` §4 and `NEWS-2026-12-19b.md` §5; no run was taken for this edit.
**2026-12-29** moved the llama.cpp build gate to `b13801` (row-named 12-29-scan newest, commit `2342220a62`,
published 13:35:55Z, 36 assets, `#35863`; `master` at the scan) from a live API re-check at claim time
(~18:00Z): newest tag `b13806` (commit `333ab2e26d` = `master`, tag-only release 404, `#33411` HIP wmma
mmq-few), newest release `b13805` (`7bbd213072`, 16:46:01Z, 36 assets, `#36206`), then `b13804`/`b13802`
(36 assets each), `b13803` absent - and recorded the 12-28/29 tag/release map (**18 tags, 16 release
objects**, `b13761` and `b13782` tag-only, `b13760` 0 assets, `b13789` 2 assets, `b13792` 31, `b13795` 18),
`#35930` `VOID` lifted at `b13789` (`#36012`), `#33248` host MoE cache at `-ub` <= 32 (`b13758`),
`#34469`/`#36076` closed-unretested (`b13791`), `#36187`/`#36188` Windows shared-GPU-memory prompt-cache
OOM, `#36199` SWA unified KV multi-ubatch, `#36124`/`#36127` open, `#36108`/`#36160` open, and
`b13793` bench-flat vs `b13762` - added the `llama_cpp_build_gate_1229` row with the 12-29 open
readbacks (`#36187`/`#36188`, `#36199`, `#36124`/`#36127`, `#36108`/`#36160`, plus the open PRs
`#36193`/`#36131`/`#36153`/`#36149`/`#36164`/`#36189`/`#36194`/`#36154`/`#36138`/`#36134`/`#36130`/
`#36198`/`#36197`/`#36172`), the boundary rows `#35930`/`#33248`/`#34469`/`#36187`/`#36188`/`#36199`/
`#36076`/`#36108`/`#36124`/`#36127`, and the `llama_cpp_gate` copy-paste line - from `NEWS-2026-12-29.md`
§1/§13/§14 and the live API; no run was taken for this edit.
**2026-12-28 (superseded by the 12-29 gate above; kept as history)** moved the llama.cpp build gate to `b13762`/`b13759` from a live API re-check at claim time
(newest tag/release `b13762`, commit `5b90097e94`, published `21:49:10Z` with assets still uploading;
row-named release `b13759`, `fb64e154a6`, published `16:03:08Z`, 36 assets, `#35585`; `b13761` tag-only
`#35548`; `b13760` 0 assets `#34310`; `b13758` `#33248` `--moe-cache-host-mib`; `b13755` release object
landed 14:35:56Z; `b13750`/`b13746`/`b13756`/`b13757` absent; `master` ahead 12), added the
`llama_cpp_build_gate_1228` row with the 12-28 open readbacks (`#36124`/`#36127`, `#36076`, `#36108`,
`#36100`, `#36110`, `#36112`) and the first-tag rows `#33975`/`#32458`/`#35361`/`#35898`/`#36083`/
`#35585`/`#33248`/`#34310`/`#35548`/`#35686`, the `#36124`/`#36127`, `#36076` and `#36108` boundary
rows, and the `llama_cpp_gate` copy-paste line - from `NEWS-2026-12-28.md` §1 and the live API; no run
was taken for this edit.
**2026-12-29 (Strata v0.2.45)** added the v0.2.45/0.1.97 declaration (§1b: app 0.2.45, Control + every
engine 0.1.97, inkling2/ling32 stay 0.1.83, 98 assets, feed sequence 171 at 10:24:53Z, build
`233fe3b3d560+cuda13.0`), the RTX 5070 12 GB Compact+MTP vendor row (+1-3 % prefill, +5 % 128K gen),
`#12148` open WDDM prefill PR, `#12233`/`#12236` Unsloth Qwen4 v3.5 import blockers, `#12221` Flash-Next
`</parameter>` truncation, the determinism cluster `#12205`/`#12204`/`#12203`/`#12202`/`#12201`,
q4_lite 0.1.97 AMD/macOS regressions `#12248`/`#12253`/`#12246`/`#12259`, the determinism/tool-call
fields (§6), the void rules (§9b), the copy-paste `strata_release` line (§11) and the boundary/readback
rows (§12b) - from `NEWS-2026-12-29.md` §2 plus a live releases/feed read at claim time (v0.2.45 still
latest, 98 assets; feed seq 171 app 0.2.45 Control 0.1.97), and the no-bump decision on this box; no run
was taken for this edit.
**2026-12-29 (Ollama)** added the `v0.40.26` declaration (§1c: stable since 12-24, published
12-24T04:43:37Z, llama.cpp `b13665`, installed pin `0.40.6`, readbacks `#21046` qwen4 parser
tail-drop after a plain-text `<tool_call>` with no tools, `#21039` parallel function calls split in
Responses history, `#21027` machine-code CUDA kernels PR, `#21038` auto MoE expert cache PR Linux
CUDA one slot), the tool-call/tail/parallel field block (§6) and the `ollama_release` copy-paste
line (§11) - from `NEWS-2026-12-29.md` §3 and a live releases/issues re-check at claim time
(v0.40.26 still latest, all four open); no run was taken for this edit.
**2026-12-29 (HF Qwen4 v3.5 / Xylolabs)** pinned the two Qwen4 pack revisions (§2: `unsloth/Qwen4-35B-A3B-GGUF`
`e1bd2361e113`, a README-only move from `61e125a455` with the Dynamic v3.5 payload and payload hash unchanged;
`Xylolabs/Qwen4-35B-A3B-GSQ-RCO-GGUF` `28b8dd1b17c4` adding IQ3_M 18.17 GB and IQ4_XS 20.32 GB, latest
`2b358cf30fb1` at claim time with only the importance matrix added), the Strata import block `#12233`/`#12236`, the
v3.5 docs table and KL note, and the 555 GGUF created lower bound, plus the `pack_revision` copy-paste comment
(§11) - from `NEWS-2026-12-29.md` §7 and a live Hugging Face API re-check at claim time (19:45Z); no run was
taken for this edit (`docs/evidence/hf-qwen4-v35-and-xylolabs.md`).

**2026-12-30 (HF 12-30 creations)** recorded the eight 12-30 Hugging Face creations surfaced by the release poll
in §2 with a claim-time API read (09:15Z UTC): two GGUF-stageable candidates (`Eyesix/Muse-Glimmer-1.5-30B-eoc-GGUF`
`8d59877d3b71`, `loyaltdsgrdg/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF` `b431d85ae336`), one empty repo, one
GGUF-named repo with no GGUF file yet, and four non-GGUF packs (oMLX code, xollm safetensors, `.basalt`, AutoRound
safetensors) - **no declaration made, nothing downloaded** (`docs/evidence/hf-1230-packs.md`).

**2026-12-30** moved the llama.cpp build gate to `b13810` (newest stageable, commit `2bbde6cd12`, published `2026-12-29T23:46:57Z`, 36 assets, `#36115`, superseding `b13801`) from a live API re-check at claim time (2026-12-30T08:58Z UTC): newest tag `b13812` (commit `e5a20b0c0a`, tag-only release 404, = `master`, `#36281` OpenVINO), newest release `b13810`; recorded the 12-29 tag/release map for b13801-b13810 (10 tags, 9 release objects, `b13803` absent, `b13807` 1 asset, `b13806` 36 assets after a late release object), the measured flat repack pairs (`b13793` repeats 444.36/47.36 vs 445.17/47.38; `b13810` 436.98/46.25 vs 411.14/46.05 with one 342.70 outlier), the open readbacks (`#33248` at `-ub` <= 32, `#34469`/`#36076` closed-unretested, `#36187`/`#36188`, `#36199`, `#36124`/`#36127`, `#36108`/`#36160`), the `llama_cpp_build_gate_1230` row, the `llama_cpp_gate` copy-paste line, and the b13802-b13812 boundary row - from `NEWS-2026-12-29.md` §1/§13/§14, `results/b13793/repack-repeats.json`, `results/b13810/results.json` and the live API; no run was taken for this edit.

**2026-12-31** moved the llama.cpp build gate to `b13876` (newest tag and newest release, commit `6ea86e8416`, published `2026-12-31T18:47:34Z`, 35 assets, `#36074`, = `master`, superseding `b13810`) from a live API re-check at claim time (2026-12-31T19:45Z UTC): `v1.3.0` released (1 source asset `nightly-tag.txt`, 2026-12-31T14:33:09Z; the `#36418` bump is `b13865`, 35 assets landed 14:33:22Z, tag-only at the 12-31 scan); recorded the 12-31 tag/release map for b13833-b13876 (34 tags, 34 release objects, 35 assets each except `b13836` 1 asset; absent b13834, b13835, b13859-b13862, b13864, b13867, b13872, b13873), the readbacks/VOIDs (`#36267` fixed `b13837`, `#35929` `b13841`, `#35853` `b13843`, `#36325` `b13853`, `#36345` `b13866` master-only at the scan, `#36351` checkpoint erasure VOID on >= `b13842` with `#36375`/`#36415` open, `#36342` timing side channel, `#36379` q8_0 imatrix, `#36378` `-ctki`, `#36376`, `#36365`/`#36366`/`#36368` `/infill`, not ours `#36410`/`#36330`/`#36331`/`#36409`), the `llama_cpp_build_gate_1231` row, the `llama_cpp_gate` copy-paste line and the b13837-b13866 boundary row - from `NEWS-2026-12-31.md` §1/§13/§14 and the live API; no download, build, engine or benchmark was taken for this edit (`docs/evidence/gate-llamacpp-newest-tag-and-its-readbacks.md`).

**2026-12-31 (HF log)** recorded the `AtomicChat/Qwen4-35B-A3B-GGUF` card-only revision move `d6be179a3b6b ->
8e0c58c2d6f9` (221 entries, 1,052,473,529,970 B unchanged; `README.md` only, net byte-identical to `d6be179a3b6b`)
and the 12-31 sweep clusters (Qwen4 13, Muse-Glimmer 13, DeepSeek 12, MiniCPM 8, Strata `Asystemoffields/*-StrataMoE`
4, Xylolabs GLM-5.4-Basalt, Dory2.0 4B CPU ports) in §2 from `NEWS-2026-12-31.md` §7/§14 and a live Hugging Face
API re-check at claim time (2026-12-31T19:50-19:58Z UTC); no download, no declaration changed
(`docs/evidence/hf-atomicchat-card-move-and-sweep-clusters.md`).

**2027-01-02** added the two fork fields `unsloth_fork_qwen4_gate_f16` and
`unsloth_fork_cpu_dot_rows` (§6), their copy-paste lines (§11) and the
fork-only boundary row (§12) - from `NEWS-2027-01-02b.md` section 15 shortlist
item 3, the two PRs re-read live at claim time (2027-01-02T16:0xZ UTC: both
open, heads `eb281433431a` and `df6cf77a2d21`), and
`instruments/kld_compare.py --selftest` run 2027-01-02; **no fork build was run,
nothing downloaded or loaded**
(`docs/evidence/unsloth-fork-readbacks-1226-1225.md`; follow-up row
`docs/rows/unsloth-fork-1226-1225-build-and-two-runs.json` gated on sanction).

**2027-01-02 (Strata v0.2.49)** added the v0.2.49 declaration (§1b: app 0.2.49, Control 0.1.101,
shape engines 0.1.101 for `glimmer`/`inkling2`/`nemochonk`/`q4_lite`, 0.1.100 `hy4`, 0.1.99
`dsv41`/`ling32`, Windows main `strata-engine` CUDA 0.1.97 build `233fe3b3d560`, 75 assets
22,399,234,240 B, feed sequence 175 at 17:49:49Z, 0 commits since the release build), the
in-window readbacks `#13420` (Qwen4-35B-A3B long-context: 0.1.97/0.1.99 peak, 0.100 collapse, 0.101
~14 % below peak on 8 GB RTX 3070 mobile), `#13397` (WDDM in-place tiled repack), `#13406` (ncx
page-file growth), `#13410` (hy4 temp-0 varies with DFly2 on/off), `#13394`/`#13425`/`#13399`,
`#13388` (scan number; live `#13389`) for the response_format+max_tokens HTTP 502, `#12357` kept as
the bump block, the void/readback rules (§9c), the copy-paste `strata_release`/`strata_app_version`
lines (§11) and the boundary table (§12c) - from `NEWS-2027-01-02b.md` §2/§15 item 5,
`NEWS-2027-01-02.md` §2, a live releases/feed/issue read at claim time (2027-01-02T16:31Z UTC: no
v0.2.50, v0.2.49 newest, feed seq 175, all named issues still open), and the no-bump decision on
this box; **no download, engine start, inference or benchmark was taken for this edit**. Nothing was
bumped; the evidence is `docs/evidence/strata-v0-2-49-declaration-readbacks.md`.
