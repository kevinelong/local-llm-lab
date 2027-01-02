# RAM on the RTX 4060 Laptop 8 GB, and the b13810 host MoE cache

Date: 2026-12-29 (Windows local). Machine: NVIDIA GeForce RTX 4060 Laptop GPU (8,188 MiB VRAM,
driver 595.79, compute 8.9), 13th Gen Intel Core i9-13950HX (16 threads), Windows 10.0.26340.

## Main RAM measured (GlobalMemoryStatusEx, 2026-12-29)

| item | value |
|---|---|
| physical RAM | **15.65 GiB** (16 GB installed) |
| physical available at idle (52 % load, other apps running) | 7.51 GiB |
| commit limit / available | 26.67 GiB / 12.04 GiB (11 GiB pagefile) |
| VRAM total / free | 8,188 MiB / 7,956 MiB |

The first-party 8 GB result (`results/laptop-8gb-2026-12-28.json`) already said the same thing from
the other side: after loading Qwen4-35B-A3B UD-IQ2_XXS with `-ngl 99 -ncmoe 28`, 5,795 MiB of VRAM
is used and llama-server is 7.24 GiB private, leaving 0.28 GiB physical free. **The 16 GB RAM binds
before the 8 GB card.**

## What makes the best use of both pools (as of the 12-28/29 releases)

- **Weights are 23.9 GB (UD-IQ2_XXS); RAM is 15.65 GiB.** Every usable recipe is a spill recipe:
  the 8 GB card holds attention plus a slice of MoE layers, RAM holds the rest, and the NVMe is the
  third tier. The measured best on this box is the partial MoE offload `-ngl 99 -ncmoe 28`
  (13/41 MoE layers on GPU): **259.49 pp512 / 35.34 tg128** against `-ot exps=CPU` 242.16 / 23.18
  and naive `-ngl 10` 88.21 / 12.69 (`docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md`, first-party row).
- **Newest release that targets that shape: llama.cpp b13810** (tag and release 2026-12-29T23:46:57Z,
  commit 2bbde6cd1, 36 assets; `>= b13758`). It carries the three-tier MoE cache from #33248
  (b13758): `--moe-cache-mib` (device cache in VRAM), `--moe-cache-host-mib` (host RAM tier between
  device cache and the GGUF files, for models whose experts do not fit in RAM) and `--moe-cache-fit`
  (picks the cache arguments). The lab's b13805 run on the desktop Qwen4 Q4_K_M pack
  (`results/b13801/moe-cache-host.json`, 2 GiB device + 2 GiB host, `-ngl 99 -ncmoe 40`, 32 GB RAM):
  - host tier allocated 2,046.94 MiB, 0 pageable, 40 layers host 1,213 slots (11.8 %);
  - host hit rate **37.06 % at -ub 512** (225 large-batch tensors / 126.56 MiB served from host
    cache, 0 fallback) and **17.83 % at -ub 32**;
  - tg128: ub 512 **49.85** (host tier) vs 47.52 (device cache only) vs 46.20 (no cache); ub 32
    **41.48** vs 37.45 vs 45.32; host tier over device-only +4.9 % (ub 512) and +10.8 % (ub 32),
    ranges disjoint; pp512 ub 512 174.93 vs ub 32 55.43 (3.16x).
  - The earlier claim that the cache only engages at `-ub <= 32` did **not** reproduce for mmap'd
    host experts; the <= 32 limit is for experts not in host memory.
  - That run was on the 12 GB desktop with 32 GB RAM. **The 16 GB laptop was the untested case
    `--moe-cache-host-mib` was written for**; measured here below with b13810 and the UD-IQ2_XXS pack
    (result: host tier wins, +65 % tg128 over no cache at `-ub 512`).
- **Other recent releases that touch this machine (assessment, not yet measured here):**
  - **llama.cpp b13810** also carries `#36141` (jinja `join` on non-string items - tool schemas with
    null/bool values), `#36012` RoPE K-shift fix (only matters with KV shift; our rows do not use
    it), `#34469` `--swa-full` (SWA models), `#34909` AMX free (Raptor Lake has no AMX).
    `#36188` (Windows shared-GPU-memory OOM, #36187) is an **open PR**, not in a release.
    b13793 was bench-flat against b13762; on the desktop b13810 default repack vs `--repack 0` was
    flat within noise (`docs/evidence/the-latest-llamacpp-tag-b13810-is-benchmarked-on-the-qwen-pack.md`).
  - **Muse Glimmer 1.5 30B "true8gb" GPTQ GGUF** (7.496 GiB on disk, ~6.96 GiB on GPU; 16K f16 or
    32K q8_0 KV inside 8 GB with `-ngl 99 -ot "^token_embd\.weight=CPU" -fit off -b 256 -ub 256
    -fa on`; T4 decode 8.6-9.3 tok/s; self-reported PPL 9.75 vs 7.78 for UD-IQ2_XXS at 12 GB+).
    Fits the card alone and leaves the 16 GB RAM free - the opposite trade to MoE offload; one
    self-reported source, lower quality reference. **Measured on the laptop 2027-01-01** - see
    "Muse Glimmer 1.5 30B True-8GB GPTQ on the laptop" below (`results/muse-glimmer-1.5-30b-true8gb-laptop-2027-01-01.json`).
  - **Strata v0.2.45 / engines 0.1.97** (shipped 12-29): has the 8 GB tuning recipe
    (`STRATA_RAM_KEEP_GIB=0`, `STRATA_RESIDENT_HEADROOM_GIB=2`, `--vram-reserve-mib 640`,
    `--kv-resident`, `--prefill 4096`) but the third-party 8 GB numbers show a RAM cliff
    (8 GB + 32 GB RAM ~120 tok/s vs +16 GB ~20 tok/s) and `#12233` blocks Unsloth Qwen4 v3.5
    import. Not the best fit for 16 GB RAM; lab note already says the bump is not recommended.
  - **Unsloth Studio 12-28 change** (Linux RTX 3070 Ti 8 GB, UD-Q4_K_XL: min free VRAM at the
    tightest point 128 -> 416 MiB; expert cache on card 3,855 -> 3,501 MiB) - Linux-only settings
    change in the launcher; useful as a flag reference (32K window, q8 KV), not a Windows recipe.
  - **Colibri v2.5.0** (12-28, 95 assets, 4-8 GB Qwen4 CUDA chain): unprobed, gated on download.
  - Qwen4 v3.5 (`e1bd2361e113`) is README-only (payload unchanged); Xylolabs IQ3_M 18.17 GB /
    IQ4_XS 20.32 GB are larger than 15.65 GiB RAM; Gemma 4 E4B Q4_K_M 4.98 GB is a web-list
    mention only.

## The b13810 host-cache test on the laptop

Build: `C:/Users/kevin/tools/llama-b13810` - Windows CUDA 13.5 x64 zips from the b13810 release,
sha256 checked against the GitHub digests (`llama-b13810-bin-win-cuda-13.5-x64.zip`
`2a3cc52466584f68a44306c59bdb2bafd0f6af91611ba20de95c5ce8e1aa39d8`, cudart
`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba`); `llama-cli.exe --version` reads
`build 13810, commit 2bbde6cd1`; `--moe-cache-mib`, `--moe-cache-host-mib`, `--moe-cache-fit` present.

Design (mirrors the b13805 desktop row, adapted to the 8 GB laptop):
`llama-completion.exe -m <UD-IQ2_XXS shard 1> -p "<the 512-token prompt from results/b13801>" -n 129
--ignore-eos 0 -s 1234 -c 1024 -b 2048 -ub {32,512} -ngl 99 -ncmoe 28 -fa on -t 16 -lm mmap -no-cnv
-lv 4 --temp 0` plus, per arm, `--moe-cache-mib 2048 --moe-cache-host-mib 2048` (host tier),
`--moe-cache-mib 2048` (device cache only), or neither (no cache); 3 interleaved repeats per arm;
memory/VRAM gates before and after; host-tier readback lines captured from stderr; results into
`results/b13810-hostcache-laptop-2026-12-29.json`.

## Result - b13810 host-cache matrix on the laptop (18 runs, 3 interleaved rounds)

All 18 runs exited 0, generated identical output (`stdout` sha256 identical across all 18), prompt 512
tokens, 128 eval runs. VRAM placement: CUDA0 model buffer 5,018.82 MiB, host experts mmap'd 16.91 GiB
(5.91 GiB of them behind the MoE cache), compute 521 MiB, KV 25 MiB at `-c 1024`, RS 63.09 MiB.
Gates: 15.65 GiB physical, 8.98 GiB free before / 9.91 GiB after (load 42 % -> 36 %), commit 11.36 ->
12.62 GiB, GPU idle 0 MiB used / 7,956 MiB free (other user apps resident).

| arm | flags | pp512 tok/s mean [min-max] sd | tg128 tok/s mean [min-max] sd |
|---|---|---:|---:|
| **host, ub 512** | `--moe-cache-mib 2048 --moe-cache-host-mib 2048 -ub 512` | **320.27** [311.62-328.37] sd 8.39 | **53.59** [52.02-54.89] sd 1.45 |
| host, ub 32 | `--moe-cache-mib 2048 --moe-cache-host-mib 2048 -ub 32` | 191.53 [178.50-207.89] sd 14.97 | 54.79 [52.55-58.88] sd 3.55 |
| device only, ub 32 | `--moe-cache-mib 2048 -ub 32` | 181.92 [165.90-206.17] sd 21.36 | 49.84 [46.40-52.85] sd 3.25 |
| device only, ub 512 | `--moe-cache-mib 2048 -ub 512` | 271.72 [249.73-286.84] sd 19.48 | 38.61 [38.13-39.14] sd 0.51 |
| no cache, ub 32 | none, `-ub 32` | 59.93 [43.02-88.17] sd 24.62 | 32.47 [31.67-33.71] sd 1.09 |
| no cache, ub 512 | none, `-ub 512` | 356.20 [263.47-454.66] sd 95.72 | 32.43 [30.39-35.79] sd 2.93 |

- **Host tier vs device cache only: tg128 +38.8 % at ub 512 (53.59 vs 38.61, ranges disjoint) and
  +9.9 % at ub 32 (54.79 vs 49.84); pp512 +17.9 % at ub 512 (320.27 vs 271.72, ranges disjoint) and
  +5.3 % at ub 32.** Host tier vs no cache: tg128 **+65.2 %** (ub 512) and **+68.7 %** (ub 32);
  device-only vs no cache: +19.1 % (ub 512) and +53.5 % (ub 32).
- **ub 512 is the right batch size with the host tier**: 1.67x the pp512 of ub 32 (320.27 vs 191.53)
  at -2.2 % tg128 (53.59 vs 54.79). Without a cache, ub 32 pp collapses (59.93) because each ubatch
  hits the disk; no-cache ub 512 pp is fast on average (356.20) but swings 263-455 (sd 95.72).
- **Host-tier readback (identical in all three repeats of each arm):** `CUDA0 MoE cache size =
  2047.10 MiB for 6056.00 MiB of host experts`, `CUDA_Host MoE host cache size = 2047.10 MiB, 0.00 MiB
  pageable`, `5.91 GiB of mmap'd host experts, 1.49-2.94 GiB of memory available, direct I/O on`.
  - ub 512: host hit rate **69.46 %** (hits 1383, misses 608, fallback 0), disk reads 1800 /
    515.56 MiB, 174 expert tensors (48.48 MiB) uploaded from the host cache vs 5,916 from the model
    files; device `ubatch <= 8` hit rate 93.15 %; warmup 2421/2996 slots.
  - ub 32: host hit rate **14.56 %** (hits 485, misses 2846, fallback 0), disk reads 8013 /
    2,409.89 MiB; device `ubatch <= 8` hit rate 96.95 %; warmup 2421/2421 slots.
  - The desktop b13805 run saw 37.06 % (ub 512) / 17.83 % (ub 32) at `-ncmoe 40` on Q4_K_M with 17,280
    MiB of host experts (2 GiB cache = 11.8 % of host experts); here the same 2 GiB cache covers
    6,056 MiB of host experts (33.8 %), which is why the hit rate is higher.
- **The 2 GiB device cache fits the 32K serve shape**: one probe each at `-c 32768 -ctk q8_0 -ctv q8_0
  -np 1 -ub 512 -fa on -n 33` with `--moe-cache-host-mib 2048`: `--moe-cache-mib 2048` exit 0
  (pp512 311.27, 32-run tg 33.41, KV 425 MiB) and `--moe-cache-mib 1024` exit 0 (280.89 / 36.95).
  Single run per size; not part of the 3x6 matrix.
- **Verdict: on b13810 with Qwen4-35B-A3B UD-IQ2_XXS on this 16 GB RAM laptop, the recent host MoE
  cache is a real win** - `--moe-cache-mib 2048 --moe-cache-host-mib 2048 -ub 512` is the best arm by
  tg128 (+65 % over no cache) and the best pp512 with small spread. The previous b13762 serve recipe
  had no cache (-ncmoe 28 only) and suffered the RAM/disk thrash measured in the harness-swap run.
- Caveats: `-c 1024` matrix context (parity with the b13805 row); other apps resident (load 36-42 %)
  unlike the quiet-boot first-party row; page cache and thermals drifted across rounds (r1 slower,
  r3 faster; arms interleaved and rotated); the host tier takes 2 GiB of the 15.65 GiB RAM.

## Result - the real 32K serve recipe (`llama-server -c 32768 -ctk q8_0 -ctv q8_0 -b 2048 -ub 512 -fa on -ngl 99 -ncmoe 28`, 12 runs, 4 interleaved rounds)

Same 3 arms (host 2 GiB device + 2 GiB host, dev 2 GiB device, none), each arm a fresh server.
Requests via `/completion`: the 512-token prompt, and a 28,214-token prompt (512-token prompt
repeated 55x, token-count verified); `n_predict 128, temperature 0, seed 1234, ignore_eos, cache_prompt false`.
Server start 3.5-10.2 s; all 12 runs served both requests; no timeouts.

| arm | short-512 pp mean [range] | short-512 tg mean [range] | 28K pp mean [range] | 28K tg mean [range] |
|---|---:|---:|---:|---:|
| **host** | **122.0** [91.7-180.7] | **27.7** [19.2-44.7] | 370.0 [339.9-391.2] | **47.8** [36.7-56.0] |
| dev | 125.2 [73.0-187.9] | 29.3 [16.9-41.0] | 178.6 [116.8-230.2] | 25.1 [20.3-36.9] |
| none | 50.9 [38.2-78.7] | 17.2 [12.6-28.1] | **822.1** [771.6-941.1] | 36.2 [35.3-37.2] |

Per-round 28K decode (tok/s): r1 host 54.7 / dev 21.3 / none 35.8 (order host,dev,none); r2
36.7 / 20.3 / 36.7 (dev,none,host); r3 43.8 / 21.8 / 37.2 (none,host,dev); r4 56.0 / 36.9 / 35.3
(host,dev,none). 28K prompt eval (tok/s): r1 380.8 / 228.5 / 801.3; r2 368.3 / 116.8 / 774.3;
r3 339.9 / 138.7 / 771.6; r4 391.2 / 230.2 / 941.1.

- **Decode at depth: the host-tier win holds.** host vs dev-only **4/4 rounds, mean 47.8 vs 25.1
  (+90.6 %)**; host vs no cache **3/4 rounds with one tie** (r2 36.68 vs 36.74), mean 47.8 vs 36.2
  (+31.9 %). dev-only is the worst arm at 32K (mean 25.1, vs 36.2 for none).
- **Prefill at 28K flips: no cache is 2.2x the host arm** (822.1 vs 370.0 tok/s, 4/4 rounds) and 4.6x
  the dev arm. Mechanism: the cache arms log `direct I/O on` (bypassing the OS page cache, serving
  misses from the 2 GiB RAM tier), while `none` uses plain mmap and lets the OS page cache hold the
  host experts - at the price of 0.27-0.39 GiB physical available and 97-98 % load after the 28K
  request (cache arms leave 1.1-1.7 GiB / 89-93 %).
- **Cold 512-token request: cache arms are ~2.4x faster than none in prefill and ~1.6x in decode**
  (host vs none: 122.0 vs 50.9 pp, 27.7 vs 17.2 tg; 4/4 and 3/4 rounds); host and dev are
  statistically the same (122 vs 125 pp, 27.7 vs 29.3 tg). Short-512 absolute numbers swing ~2x
  across rounds (warm-up / page-cache state, not temperature: 46-49 C -> 53-57 C, 2250 -> 2550 MHz,
  33-76 W).
- **VRAM: fits, with ~92 MiB headroom.** KV at 32K q8_0 = 425 MiB (340 + 85). With the 2 GiB device
  cache `llama-server` uses 7,863-7,869 of 8,188 MiB (92-94 MiB free); `none` uses 5,815-5,863
  (2,094-2,142 MiB free). Placement from the 32K probe: CUDA0 model 5,018.82, compute 521 + 32.6,
  MoE cache 2,047.10, host cache 2,047.10, host experts 5.91 GiB behind the cache (16.91 GiB mmap'd
  in total).
- **RAM cost:** host tier takes 2 GiB of the 15.65 GiB; commit available at server start is
  1.35-1.46 GiB (dev 3.3-3.5, none 5.5-5.8); after the 28K request 0.72-0.9 GiB commit, 1.1-1.7 GiB
  physical. It completed, but this is the edge for the laptop with other apps resident.
- **Output determinism caveat:** the 28,214-token request produced an *identical* 128-token output
  in all 12 runs (sha `add7e1859d…`), but the short-512 output differs between the cache arms
  (`883da2dd87…`, host == dev, stable over 4 rounds) and none (`8f7faf2ca2…`, stable). Follow-up
  probes show these are greedy near-tie flips: on `The capital of France is` llama-server gives
  none -> "Netherlands", host/dev -> "United States" (q8_0), while llama-completion at q8_0 gives
  "United States" for all three and at f16 KV gives host/dev "Netherlands" vs none "United States";
  `List the prime numbers below 30` is identical on all arms. Not corruption - the IQ2_XXS model
  has near-tied continuations that flip with execution path / cache flags - but outputs are not
  bit-identical across cache flags.
- **Verdict:** at the real 32K q8_0-KV serve recipe the host MoE cache keeps the decode win at depth
  (and on cold short prompts) that it had at `-c 1024`, but loses long-prompt prefill to no-cache
  (2.2x) because the OS page cache can serve the mmap'd experts; device-only is the worst arm at
  32K. For decode-heavy serve with prefix reuse, `--moe-cache-mib 2048 --moe-cache-host-mib 2048` is
  still the best of the three, at the cost of 92 MiB VRAM headroom and ~2 GiB RAM. A 1 GiB device
  cache variant (headroom arm) is measured next.

## Result - 1 GiB device cache + 2 GiB host at the 32K serve recipe (12 runs, 3 interleaved rounds)

`--moe-cache-mib 1024 --moe-cache-host-mib 2048` (host1g) against host (`--moe-cache-mib 2048
--moe-cache-host-mib 2048`), dev (`--moe-cache-mib 2048`) and none; 4 arms x 3 rounds = 12 fresh-server
runs, same requests (512- and 28,214-token prompts, `n_predict 128`, greedy, `cache_prompt false`).

| arm | VRAM used / free at start | short-512 pp | short-512 tg | 28K pp | 28K tg |
|---|---:|---:|---:|---:|---:|
| **host1g** (1G dev + 2G host) | **6,841 / 1,116 MiB** | **227.6** | 37.6 | 758.6 | 43.2 |
| host (2G dev + 2G host) | 7,865 / 92 MiB | 207.8 | **47.2** | 386.8 | **54.7** |
| dev (2G dev) | 7,865 / 92 MiB | 185.1 | 40.0 | 241.2 | 44.1 |
| none | 5,815 / 2,142 MiB | 81.4 | 28.1 | **950.0** | 34.4 |

Means of 3 runs (sd): host1g long pp 758.62 (sd 4.23) / tg 43.18 (sd 0.30); host 386.78 (17.24) /
54.70 (0.37); dev 241.17 (11.67) / 44.07 (0.38); none 949.95 (28.04) / 34.40 (0.84). Per-round 28K
decode host1g/host/dev/none: r1 42.8/55.1/43.8/35.1; r2 43.2/54.6/44.0/33.5; r3 43.4/54.4/44.5/34.7.
28K prefill: r1 759.6/367.1/247.1/948.8; r2 754.0/394.3/227.7/922.5; r3 762.3/398.9/248.7/978.5.
This session is low-variance (sd <= 0.84 on all long-tg arms); the earlier 4-round run had dev at
20.3-37.0 tok/s, so only within-session comparisons are used.

- **VRAM headroom restored:** host1g uses 6,841 MiB at server start (6,909 after the 28K generation)
  / 1,048-1,116 MiB free of 8,188, vs 92-94 MiB free for both 2 GiB device-cache arms.
- **Decode at 28K depth: host1g keeps the +25.5 % win over no-cache (43.18 vs 34.40, 3/3 rounds) but
  does NOT keep the 2+2 GiB arm's decode win:** it is 21.1 % below host 2+2 (54.70, 3/3 rounds) and
  ties/loses by 2.0 % to device-only 2G (44.07; loses 3/3 by 1.6-2.4 %). Short-512 decode is likewise
  -20.3 % vs host (37.59 vs 47.15) and -6.1 % vs dev, +33.6 % vs none.
- **Prefill recovers:** 28K prefill 758.62 tok/s = **+96.1 % vs host 2+2 (386.78, 3/3 rounds)**,
  +214.6 % vs dev (241.17), still -20.1 % vs no-cache (949.95). Short-512 pp 227.58 is the best of
  the four (+9.5 % host, +23.0 % dev, +179.4 % none).
- **32K probe readback (llama-completion, `-n 33`):** host1g: CUDA0 MoE cache 1,023.13 MiB for
  6,056 MiB host experts (1,209/1,725 slots; 8 layers borrowed into the compute buffer), host cache
  2,047.10 MiB, `ubatch <= 8` hit rate 77.13 % (2G: 81.84 %), **host hit rate 62.30 % (2G: 69.69 %)**,
  disk reads 1,899 / 549.67 MiB (2G: 1,206 / 350.35 MiB), fallback 0, direct I/O on, 5.91 GiB mmap'd
  host experts behind the cache. Fewer device slots -> more device misses -> lower host hit rate and
  more disk reads -> the -21 % decode.
- **RAM:** commit available at server start 0.84-2.74 GiB (host 1.53-1.78, dev 3.33-3.57, none
  5.56-5.75); physical after the 28K request 1.82-2.30 GiB (host 0.59-1.85, dev 2.43-3.15, none
  0.30-1.03 at 93-98 % load).
- **Verdict:** 1 GiB device + 2 GiB host does not keep the full win of the 2+2 GiB arm - decode at
  depth falls 21 % to device-only level - but it keeps the +25 % decode win over no-cache, recovers
  prefill to 2x the 2+2 arm (80 % of no-cache) and gives back ~1.1 GiB of VRAM. Choose host1g for
  VRAM-safe, prefill-friendly serve; choose 2 GiB + 2 GiB when decode at depth is the priority.

## Result - 1.5 GiB device cache + 2 GiB host at the 32K serve recipe (12 runs, 3 interleaved rounds)

`--moe-cache-mib 1536 --moe-cache-host-mib 2048` (host15g) against host (2048+2048), dev (2048) and
none; 4 arms x 3 rounds = 12 fresh-server runs, same requests (512 and 28,214 tokens, `n_predict 128`,
greedy, `cache_prompt false`), run ~2026-12-29 23:52 -> 2026-12-30 00:09 PST.

| arm | VRAM used / free at start | short-512 pp | short-512 tg | 28K pp | 28K tg |
|---|---:|---:|---:|---:|---:|
| **host15g** (1.5G dev + 2G host) | 7,353 / 604 MiB | **279.9** | 42.2 | **935.4** | 49.6 |
| host (2G dev + 2G host) | 7,865 / 92 MiB | 214.7 | **47.3** | 404.4 | **54.9** |
| dev (2G dev) | 7,865 / 92 MiB | 187.5 | 39.5 | 243.8 | 43.5 |
| none | 5,815 / 2,142 MiB | 94.8 | 27.7 | 955.8 | 35.3 |

Means of 3 runs (sd): host15g short 279.88 (4.22) / 42.21 (1.17), long 935.39 (8.00) / 49.64 (0.54);
host 214.66 (13.36) / 47.29 (0.41), 404.39 (19.10) / 54.90 (0.52); dev 187.53 (7.41) / 39.52 (1.58),
243.77 (3.04) / 43.49 (0.34); none 94.82 (6.88) / 27.73 (1.75), 955.76 (24.22) / 35.27 (1.21).
Per-round 28K decode host15g/host/dev/none: r1 49.7/54.4/43.9/36.6; r2 50.2/55.4/43.2/34.2;
r3 49.1/54.9/43.4/35.1. 28K prefill: r1 938.5/388.7/246.3/976.7; r2 941.4/398.8/244.6/929.2;
r3 926.3/425.7/240.4/961.4.

- **Decode at 28K depth: 49.64 tok/s.** **+14.1 % vs device-only 2G** (43.49, wins 3/3 by 13.0-16.2 %),
  **+40.7 % vs no-cache** (35.27, wins 3/3), only **-9.6 % vs 2G+2G** (54.90, loses 3/3 by 8.6-10.7 %).
  Short-512 decode 42.21: -10.7 % vs 2G+2G, +6.8 % vs dev, +52.2 % vs none.
- **Prefill: 935.39 tok/s** = **+131.3 % vs 2G+2G** (404.39, 3/3), +283.7 % vs dev (243.77, 3/3),
  **parity with no-cache** (955.76; -2.1 % mean, per-round -3.9 %, +1.3 %, -3.6 %). Short-512 pp 279.88
  is the best of the four (+30.4 % host, +49.2 % dev, +195.2 % none).
- **VRAM: 7,353 used at server start, 7,421 / 536 free after the 28K generation -> 536-604 MiB free**
  (1G: 1,048-1,116; 2G: 88-94; none: 2,094-2,142).
- **RAM:** commit available at server start 1.95-2.12 GiB (host 1.55-1.66, dev 3.36-3.62, none
  5.45-5.77); physical after the 28K request 1.47-1.59 GiB (host 1.04-1.44, none 0.26-0.51 at
  96-98 % load).
- **32K probe readback (`-n 33`):** CUDA0 MoE cache 1,535.09 MiB for 6,056 MiB host experts
  (1,815/2,331 slots; 6 layers borrowed into the compute buffer), host cache 2,047.10 MiB,
  `ubatch <= 8` hit 79.74 %, **host hit rate 68.37 %**, disk 1,401 reads / 408.95 MiB, fallback 0;
  probe pp512 297.47 / tg 41.63 (single run).
- **Device-cache sweep at 32K with the 2 GiB host tier (means; 1G/1.5G/2G from separate sessions,
  host/dev/none arms stable across them):**

| device cache | VRAM free (start / after) | 28K decode tg | 28K prefill pp | short-512 pp / tg |
|---|---:|---:|---:|---:|
| 1 GiB (1024) | 1,116 / 1,048 MiB | 43.18 | 758.62 | 227.6 / 37.6 |
| **1.5 GiB (1536)** | **604 / 536 MiB** | **49.64** | **935.39** | **279.9 / 42.2** |
| 2 GiB (2048) | 92 / 88 MiB | 54.70 | 386.78-404.39 | 207.8-214.7 / 47.2 |
| none (0) | 2,142 / 2,094 MiB | 34.40-35.27 | 949.95-955.76 | 81.4-94.8 / 27.7-28.1 |
| 2 GiB device-only (no host tier) | 92 / 88 MiB | 43.49-44.07 | 241.17-243.77 | 185.1-187.5 / 39.5-40.0 |

- **Verdict:** **1.5 GiB device + 2 GiB host is the balance point at 32K serve.** It keeps the
  device-cache decode win (+14.1 % over 2G device-only) and the no-cache decode win (+40.7 %), raises
  prefill to parity with no-cache (2.3x the 2G+2G arm), and leaves 0.5-0.6 GiB VRAM free - giving up
  only 9.6 % decode vs 2G+2G. Versus 1G+2G it trades ~0.5 GiB VRAM headroom for +15 % decode and
  +23 % prefill (cross-session, directional). If decode is everything and 92 MiB VRAM free is
  acceptable, 2G+2G remains the max; otherwise 1.5G+2G dominates the sweep.

## Result - where the prefill cliff sits: device-cache sweep 1.25 -> 2 GiB at the 32K serve recipe (44 runs, 2026-12-30)

Same 32K serve recipe (`llama-server -c 32768 -ctk q8_0 -ctv q8_0 -b 2048 -ub 512 -fa on -ngl 99 -ncmoe 28`,
fresh server per arm per round), host tier fixed at 2 GiB, `--moe-cache-mib M` swept across four sweeps in
one session: scan `1280, 1536, 1792, 2048, none` x 3 rounds; `1792, 1856, 1920, 1984, 2048` x 3; `2016, 2032,
2040, 2048` x 2; and `2032, 2040, 2048` with `-ctk/ctv q4_0` x 2. 44 runs; two runs of the first sweep
(r3 host_1280, host_1536) ran while the machine was degraded (server start 7 s, 20-24 W, decode 23-26
tok/s) and are excluded from the means. `results/b13810-hostcache-serve32k-cliff-laptop-2026-12-30.json`.

| device cache MiB | VRAM used / free at start | 28K prefill pp (n) | 28K decode tg | short-512 pp / tg |
|---:|---:|---:|---:|---:|
| 1,280 | 7,097 / 860 | 866.2 (2) | 46.9 | 253.9 / 38.5 |
| 1,536 | 7,353 / 604 | 935.5 (2) | 49.9 | 283.9 / 42.4 |
| 1,792 | 7,609 / 348 | 985.5 / 955.6 (3+3) | 53.2 / 51.6 | 294.5 / 39.5 |
| 1,856 | 7,673 / 284 | 974.8 (3) | 52.1 | 249.5 / 41.0 |
| 1,920 | 7,737 / 220 | 983.7 (3) | 51.3 | 284.6 / 44.8 |
| 1,984 | 7,801 / 156 | 987.0 (3) | 53.7 | 290.4 / 46.6 |
| 2,016 | 7,833 / 124 | 1,010.8 (2) | 50.4 | 309.5 / 46.8 |
| **2,032** | 7,849 / **108** | **1,001.5** (2) | 55.6 | 287.0 / 44.6 |
| **2,040** | 7,857 / **100** | **411.7** (2) | 54.4 | 211.9 / 46.8 |
| 2,048 | 7,865 / 92 | 406.3 / 409.2 (5) | 54.3 / 54.4 | 210.1-223.2 / 44.9-47.8 |
| none (0) | 5,815 / 2,142 | 972.2 (3) | 34.7 | 107.2 / 27.8 |
| q4_0 KV, 2,032 | 7,649 / 308 | 947.7 (2) | 50.7 | 314.4 / 35.9 |
| q4_0 KV, 2,040 | 7,657 / 300 | 951.8 (2) | 52.2 | 308.8 / 35.2 |
| q4_0 KV, 2,048 | 7,665 / 292 | 946.9 (2) | 51.7 | 311.4 / 36.9 |

- **The cliff sits between 2,032 and 2,040 MiB of device cache: 108 -> 100 MiB of free VRAM.** 28K prefill
  drops 2.4x (1,001.5 -> 411.7 tok/s) across that 8 MiB step, consistently in both repeats; 28K decode
  is unchanged (55.6 -> 54.4, the 2,040/2,048 arms are in fact the fastest decoders). Below the cliff,
  prefill and decode both rise with the cache (866 -> 1,011 pp, 46.9 -> 55.6 tg from 1.25 to ~2 GiB) and
  the 1,984-2,032 plateau sits at ~990-1,010 pp, roughly the no-cache prefill (972.2) but with 55 vs 35
  decode.
- **The cliff follows free VRAM, not the cache size.** With `-ctk/ctv q4_0` (KV 212 MiB instead of
  425 MiB, +212 MiB free) the 2,040 and 2,048 MiB arms are fast again: 951.8 / 946.9 pp at 300 / 292 MiB
  free (and 2,032 at 308 free: 947.7). So the rule on this box is a floor of about 100-108 MiB of
  nvidia-smi free VRAM at server start with this 32K q8_0 KV recipe; 2 GiB + 2 GiB sits 8-16 MiB under it
  and pays the 2.4x prefill penalty.
- **Practical ceiling: `--moe-cache-mib 2032 --moe-cache-host-mib 2048`** is the largest device cache
  that keeps the cliff away at 32K q8_0 KV (108 MiB free, 1,001.5 pp / 55.6 tg, n = 2); 1.5 GiB stays
  ~500 MiB clear of the floor and is the conservative balance point. Short-512 prefill also drops at the
  cliff (287 -> 212 pp) while short decode does not.
- Caveats: the 1.25/1.5 GiB rows are n = 2 clean rounds of the first sweep; free VRAM is nvidia-smi
  `memory.free` at server start (8,188 MiB total, ~231 MiB other apps resident); all arms completed both
  requests (no OOM, no timeouts); the earlier 32K runs showed the greedy 28K output identical across cache
  arms, not re-checked on the 2,016-2,048 arms.

## Does another app's VRAM use break it? (2,032 + 2,048 with an external holder)

`results/b13810-hostcache-serve32k-2032-vramhold-laptop-2026-12-30.json` (26 runs: 8 arms x 2 rounds at
the 32K serve recipe, plus 5 headroom arms x 2 rounds). An external Python process (`vram_hold.py`, the
bundled `cudart64_13.dll` `cudaMalloc` + `cudaMemset`) was started **before** llama-server to simulate
another app holding VRAM; each holder carries ~83 MiB of CUDA context, so the observed nvidia-smi "used"
is larger than the requested MiB (16 -> 99, 32 -> 115, 64 -> 147, 128 -> 211, 256 -> 339, 512 -> 595).

**2,032 MiB device + 2,048 MiB host, `-c 32768 -ctk/ctv q8_0`:**

| arm | holder used MiB | free VRAM at start | 28K pp | 28K tg | short-512 pp / tg |
|---|---:|---:|---:|---:|---:|
| **base (no holder)** | 0 | **108** | **995.5** | 53.8 | 298.3 / 38.9 |
| hold 16 MiB | 99 | 65 | **389.0** | 54.9 | 204.5 / 45.9 |
| hold 32 MiB | 115 | 49 | 393.8 | 54.7 | 220.2 / 47.3 |
| hold 64 MiB | 147 | 73 | 392.0 | 54.3 | 219.9 / 47.2 |
| hold 128 MiB | 211 | 73 | 219.9 | 51.4 | 145.2 / 47.1 |
| hold 256 MiB | 339 | 57 | 206.3 | 47.5 | 70.7 / 38.7 |
| hold 512 MiB | 595 | 57 | 205.7 | 42.8 | 70.5 / 35.7 |
| ref 2,040 no holder | 0 | 100 | 427.0 | 54.9 | 228.6 / 47.7 |

**Headroom protection (2,048 host, `-c 32768 -ctk/ctv q8_0`):**

| arm | device cache | holder used MiB | free VRAM at start | 28K pp | 28K tg | short-512 pp / tg |
|---|---:|---:|---:|---:|---:|---:|
| c1536_h0 | 1,536 | 0 | 604 | 936.4 | 49.2 | 298.6 / 44.0 |
| c1536_h128 | 1,536 | 211 | 393 | 938.4 | 49.7 | 288.3 / 43.6 |
| c1536_h256 | 1,536 | 339 | 265 | 938.1 | 49.6 | 293.9 / 43.8 |
| c1536_h512 | 1,536 | 595 | 65 | 369.0 | 45.6 | 210.3 / 43.3 |
| c1280_h512 | 1,280 | 595 | 265 | 865.9 | 46.5 | 279.5 / 41.5 |

- **Yes - another app's VRAM use re-creates the cliff.** The 2,032 + 2,048 arm is fast only on an
  otherwise idle GPU: **a holder of just 16 MiB (99 MiB used with its context) drops 28K prefill from
  995.5 to 389.0 pp (-61 %)** while decode stays 54.9. Holding 128 MiB (211 used) drops prefill to
  219.9 pp and decode to 51.4; 256 / 512 MiB (339 / 595 used) -> 206.3 / 205.7 pp and 47.5 / 42.8 tg.
  The no-holder 2,040 reference (100 free) reproduces the cliff (427.0 pp / 54.9 tg).
- **The rule holds across all 26 runs: free VRAM at server start >= 108 MiB -> fast (866-1,018 pp for
  28K prefill); <= 100 MiB -> cliff (206-427 pp).** Every fast run had 108, 265, 393, 604 or 860 MiB
  free; every cliff run had 49-100 MiB free. No run violates it.
- **Buying headroom buys tolerance.** 1,536 device (604 free) absorbs holders up to 256 MiB (339 used,
  265 free at start: 938.1 pp / 49.6 tg, identical to base 936.4) and breaks at 512 MiB (595 used, 65
  free: 369.0 pp). 1,280 device (860 free) absorbs 512 MiB (595 used, 265 free: 865.9 pp / 46.5 tg,
  matching its no-holder 866.2 / 46.9).
- **What the server logs show:** identical allocations in every arm (5,018.82 MiB CUDA0 model buffer,
  340 + 85 MiB KV, 2,031.03 MiB MoE cache = 24 layers iq2_xs 2,060 slots + 4 layers 342 slots,
  2,047.10 MiB host cache), startup 7-11 s everywhere, nothing fails or falls back. Yet the server's
  share of dedicated VRAM (nvidia-smi used minus holder used) shrinks with the holder: 7,849 at base,
  7,793 at hold 16, 7,737 at hold 64, 7,673 at hold 128, 7,561 at hold 256, 7,305 at hold 512, with
  ~50-73 MiB always kept free - consistent with WDDM paging part of the server's buffers to shared
  memory [INFERENCE].
- **Pick:** leave ~500-600 MiB of free VRAM at server start for other apps. `--moe-cache-mib 1536
  --moe-cache-host-mib 2048` (604 free) tolerates other apps using up to ~500 MiB; `--moe-cache-mib
  1280 --moe-cache-host-mib 2048` (860 free) tolerates ~750 MiB with a modest prefill/decode cost.
  `--moe-cache-mib 2032` (108 free) is only right when the GPU is otherwise idle.
- Caveats: holders were CUDA allocations started before the server (an app that takes VRAM after the
  server is up, or non-CUDA WDDM apps/browsers, were not tested); 2 rounds per arm, interleaved rotated
  order, machine quiet; all 26 runs ready and producing identical greedy output (short 883da2dd...,
  long add7e185...); free VRAM is nvidia-smi memory.free at server start (8,188 MiB total).

## Host tier at 1536 device: 2,048 vs 2,560 vs 3,072 vs 3,584 MiB (12 runs, 2026-12-30)

`results/b13810-hostcache-serve32k-1536-hosttier-laptop-2026-12-30.json` (12 runs, 4 host tiers x 3
interleaved rounds, fresh server each; plus 4 `llama-completion` probes for the residual readback). All
arms: 1,536 MiB device cache, 604 MiB VRAM free, 425 MiB q8_0 KV, 5.91 GiB of mmap'd host experts;
only `--moe-cache-host-mib H` changes. 28K = 28,214-token request, 128 tokens generated.

| host tier MiB | host cache readback | host slots | host hit rate (512-tok probe) | disk read (probe) | 28K pp | 28K tg | commit avail at start (3 rounds, GiB) | phys avail after long (GiB) |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2,048 | 2,047.10 MiB | 33.8 % | 68.37 % | 408.95 MiB | 918.6 | 48.77 | 2.45 / 0.68 / 1.12 | 1.01 / 1.16 / 1.79 |
| 2,560 | 2,559.05 MiB | 42.3 % | 69.94 % | 387.38 MiB | 948.5 | 50.32 | 1.88 / 0.90 / 0.70 | 0.96 / 1.43 / 1.08 |
| 3,072 | 3,071.07 MiB | 50.7 % | 69.94 % | 387.38 MiB | 930.3 | 52.10 | 1.50 / 0.33 / 0.88 | 0.78 / 0.87 / 0.99 |
| 3,584 | 3,583.92 MiB | 59.2 % | 69.94 % | 387.38 MiB | 910.6 | 55.26 | 0.76 / 0.79 / 0.73 | 0.66 / 0.71 / 0.58 |

Means of 3 runs. sd: 28K pp 19.3 / 13.3 / 5.1 / 7.5; 28K tg 1.43 / 0.72 / 0.18 / 0.21. Per-round 28K tg
(2048, 2560, 3072, 3584): r1 48.66 / 49.98 / 52.21 / 55.31; r2 47.40 / 51.15 / 51.90 / 55.44; r3 50.25
/ 49.82 / 52.20 / 55.04.

- **Yes, 1,536 + 2,048 is the pick for VRAM headroom** (604 MiB free absorbs ~500 MiB of other apps'
  VRAM, see the holder section) and it still does 48.8 tok/s decode / 918.6 pp prefill at 28K depth.
- **A bigger host tier buys decode, one-for-one in RAM:** 2,560 -> 50.32 tok/s (+3.2 %, beats 2,048 in
  2/3 rounds), 3,072 -> 52.10 (+6.8 %, 3/3), 3,584 -> 55.26 (+13.3 %, 3/3) - the last matches the
  2,032 + 2,048 arm's decode (53.8-55.6) while keeping 604 MiB of VRAM free. 28K prefill is flat across
  tiers (911-949 pp, within session noise). VRAM free stays 604 MiB in every arm: the host tier is RAM,
  not VRAM.
- **RAM cost:** the host tier is pinned, non-pageable RAM (`CUDA_Host MoE host cache size = ..., 0.00 MiB
  of it pageable`). Commit available at server start fell to 0.68-2.45 GiB at 2,048, 0.70-1.88 at 2,560,
  0.33-1.50 at 3,072 and 0.73-0.79 at 3,584 GiB; physical available after the 28K request was
  0.58-0.71 GiB at 3,584 (other apps resident at 40-48 % load); the commit limit grew 26.67 -> 27.67 GiB
  during the session (pagefile). All 12 runs started in 4.6-10.2 s and completed - tight at 3,584, but
  no OOM, no thrash-driven slowdown (tg actually rises).
- **Probes:** host slots grow 33.8 -> 42.3 -> 50.7 -> 59.2 % of host experts; on the 512-token probe the
  host hit rate saturates at 2,560 (68.37 -> 69.94 %, disk 408.95 -> 387.38 MiB) - the short probe does
  not show the 28K working set, which keeps improving to 3,584.
- **Pick:** 1,536 + 3,584 if the box can spare ~3 GiB of pinned RAM for a server (gives 2+2-class
  decode at 604 MiB VRAM free); 1,536 + 3,072 as the RAM middle (52.1 tg, commit >= 0.33 GiB);
  1,536 + 2,048 if RAM margin matters more than 2-6 tok/s; 2,560 is only +3 % decode for +512 MiB.
- Caveats: n = 3 single session with other apps resident (load 40-48 %); prefill differences are within
  the earlier session spread for 1,536 + 2,048 (935-938 pp / 49.2-49.6 tg in its own session); short-512
  r1 for 2,048 was cold (27.5 tg vs 39.0 / 38.3); all 12 runs ready with identical greedy output
  (short 883da2dd..., long add7e185...); >3,584 not tested.

## 1,536 device + 3,072 host with a 256 MiB holder (9 runs, 2026-12-30)

`results/b13810-hostcache-serve32k-1536h3072-hold-laptop-2026-12-30.json` (9 runs: 3 holder levels x
3 interleaved rounds at the 32K q8_0-KV serve recipe, `--moe-cache-mib 1536 --moe-cache-host-mib 3072`;
external CUDA holder started before the server; 256 MiB requested = 339 MiB used with context).

| arm | holder used MiB | free VRAM at start | 28K pp | 28K tg | short-512 pp / tg | commit avail at start (GiB) | phys after long (GiB) |
|---|---:|---:|---:|---:|---:|---|---|
| no holder | 0 | 604 | 955.5 | 52.85 | 260.1 / 44.7 | 1.11 / 1.38 / 1.45 | 1.01 / 1.27 / 1.16 |
| **holder 256 MiB** | **339** | **265** | **957.2** | **53.44** | 208.0 / 43.8 | 0.86 / 0.97 / 0.97 | 1.02 / 1.28 / 0.65 |
| holder 512 MiB | 595 | 65 | **378.8** | 53.52 | 191.4 / 45.2 | 0.65 / 0.68 / 0.75 | 1.01 / 1.11 / 0.71 |

Means of 3 runs. sd: 28K pp 1.4 / 5.1 / 5.1; 28K tg 0.95 / 0.96 / 0.24. Per-round 28K tg (h0, h256, h512):
r1 52.18 / 52.34 / 53.37; r2 52.43 / 54.10 / 53.80; r3 53.94 / 53.87 / 53.40.

- **Works with no penalty.** Free VRAM at server start 265 MiB (above the 108 MiB floor); 28K prefill
  957.2 pp / decode 53.44 tok/s vs the no-holder base 955.5 pp / 52.85 tok/s (within noise; tg is
  slightly higher in 2/3 rounds). The protection comes from the 1,536 device cache leaving 604 MiB
  free: 339 used still leaves 265. A 512 MiB holder (595 used, 65 free) reproduces the prefill cliff
  (378.8 pp) with decode unchanged (53.5) - the same rule as the 2,032 + 2,048 holder sweep.
- **Host tier is RAM-only:** VRAM used/free here (339 / 265) match the earlier 1,536 + 2,048 holder
  256 arm (c1536_h256: 339 used, 265 free, 938.1 pp / 49.62 tg), so the 3,072 host tier adds ~+3.8 tok/s
  decode over 2,048 at the same VRAM protection.
- **RAM:** commit available at server start 0.86-0.97 GiB with the holder (base 1.11-1.45), after the
  short request 0.45-0.55 GiB, after the 28K request 0.38-1.35 GiB; physical after long 0.65-1.28 GiB.
  Commit limit unchanged (26.67 GiB before and after - no pagefile growth this session); all 9 servers
  started in 4.5-4.6 s and completed; identical greedy output (short 883da2dd..., long add7e185...).
- Caveats: CUDA holder started before the server (+ ~83 MiB context); 3 rounds; short-512 jittery (r3
  h256 109 pp vs 277 r1; short pp mean 208.0 vs base 260.1) - the 28K request is the basis; non-CUDA
  WDDM apps / VRAM taken after server start not tested.

## 1,536 device + 2,560/3,072/2,048 host tier with a 256 MiB holder (15 runs, 2026-12-31)

`results/b13810-hostcache-serve32k-1536-hostmargin-laptop-2026-12-31.json` (15 runs: 5 arms x 3
interleaved rounds at the 32K q8_0-KV serve recipe, `--moe-cache-mib 1536`, host tier 2,048 / 2,560 /
3,072, external CUDA holder 0 / 256 / 512 MiB started before the server; 256 MiB = 339 MiB used with
context, 512 = 595).

| arm | host MiB | holder used MiB | free VRAM at start | 28K pp | 28K tg | short-512 pp / tg | commit avail at start (GiB) | after long (GiB) | commit total (GiB) |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| h2048_h256 | 2,048 | 339 | 265 | 936.5 | 49.65 | 273.9 / 42.7 | 1.18 / 0.53 / 0.58 | 0.78 / 0.98 / 0.99 | 28.69 / 27.90 / 27.86 |
| h2560_h0 | 2,560 | 0 | 604 | 954.0 | 50.89 | 286.9 / 40.9 | 0.55 / 0.58 / 0.57 | 0.97 / 1.00 / 0.84 | 28.03 / 27.91 / 27.94 |
| **h2560_h256** | **2,560** | **339** | **265** | **957.5** | **50.88** | 289.2 / 44.2 | **0.88 / 0.81 / 0.90** | **1.38 / 1.27 / 1.26** | 28.75 / 28.69 / 28.68 |
| **h3072_h256** | **3,072** | **339** | **265** | **957.6** | **53.26** | 284.7 / 45.5 | **0.56 / 0.57 / 0.46** | **0.95 / 1.07 / 0.85** | 28.88 / 28.96 / 28.85 |
| h2560_h512 | 2,560 | 595 | 65 | **371.3** | 50.60 | 203.2 / 44.8 | 0.69 / 0.61 / 0.61 | 1.13 / 1.07 / 1.07 | 28.75 / 28.69 / 28.76 |

Means of 3 runs (sd, in order of arms: 28K pp 4.6 / 14.7 / 2.1 / 6.8 / 29.7; 28K tg 0.78 / 0.67 / 0.68 /
0.42 / 0.04). Per-round 28K tg: h2560_h256 50.16 / 50.96 / 51.51; h3072_h256 52.78 / 53.44 / 53.55. All
15 runs ready (start 3.6-7.6 s), identical greedy output (short 883da2dd87..., long add7e1859d...).

- **2,560 host survives a 256 MiB holder with no penalty:** 28K 957.5 pp / 50.88 tg vs 954.0 / 50.89
  without the holder; free VRAM at start 265 MiB (339 used), above the ~108 MiB floor. A 512 MiB
  holder (595 used, 65 free) reproduces the cliff (371.3 pp, decode 50.6 unchanged).
- **2,560 vs 3,072 at the same 256 MiB holder:** prefill equal (957.5 vs 957.6); decode 50.88 vs 53.26
  (+2.38 tok/s, +4.7 % for 3,072). RAM margin: commit available at server start 0.81-0.90 GiB at 2,560
  vs 0.46-0.57 at 3,072 (+0.35 GiB); after the 28K request 1.26-1.38 vs 0.85-1.07 (+0.38); commit limit
  28.68-28.75 vs 28.85-28.96 (3,072 grew the pagefile ~0.17 GiB more); phys after long 0.75-1.19 vs
  0.49-1.11.
- 2,048 host + 256 holder: 936.5 pp / 49.65 tg (2,560 is +2.5 % tg over 2,048); commit start 0.53-1.18
  (noisy - one round high), after long 0.78-0.99.
- Pick: **2,560 host** when RAM margin matters (0.8-0.9 GiB commit at start with a 256 MiB GPU app,
  50.9 tg); **3,072 host** when decode matters (+4.7 %, 53.3 tg) and ~0.5 GiB commit at start is fine;
  2,048 only as fallback. The server script defaults to 2,560 and accepts `QWEN_HOST_MIB=3072` (or 2048).
- Caveats: commit/physical figures are noisy (other apps vary; commit limit 27.86-28.96 GiB across
  arms, pagefile growth); holder is a CUDA allocation started before the server (+~83 MiB context);
  3 rounds single session; short-512 jittery; non-CUDA WDDM apps / VRAM taken after server start not
  tested.

### The four holder tests (2026-12-31)

| # | test | host MiB | holder MiB (used) | free VRAM at start | 28K pp | 28K tg | commit avail at start (GiB) | result |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | 1536 dev + 2048 host + 256 holder | 2,048 | 256 (339) | 265 | 936.5 | 49.65 | 0.53-1.18 | works; lowest decode of the four |
| 2 | 1536 dev + 2560 host + 256 holder | 2,560 | 256 (339) | 265 | **957.5** | **50.88** | **0.81-0.90** | works, no penalty - **default** |
| 3 | 1536 dev + 3072 host + 256 holder | 3,072 | 256 (339) | 265 | 957.6 | **53.26** | 0.46-0.57 | works; +4.7 % decode, ~0.35 GiB less commit |
| 4 | 1536 dev + 2560 host + 512 holder | 2,560 | 512 (595) | 65 | **371.3** | 50.60 | 0.61-0.69 | **cliff** (prefill 2.6x lower, decode unchanged) |

(The fifth arm of the run, `h2560_h0` = no holder, 954.0 pp / 50.89 tg, 604 free, is the baseline
control and not one of the four.)

### Recommendation (server recipe, 2026-12-31)

- **Default: `--moe-cache-mib 1536 --moe-cache-host-mib 2560`** (pinned in
  `C:\Users\kevin\local-llm\start-server-qwen4-35b-a3b.cmd`). Tolerates a 256 MiB GPU app (339 MiB
  used, 265 MiB free at server start), 28K ~957 pp / ~51 tg, commit available at start ~0.8-0.9 GiB.
- `set QWEN_HOST_MIB=3072` for +4.7 % decode (53.3 tg) at ~0.5 GiB commit at start.
- `set QWEN_HOST_MIB=2048` for more RAM margin (~49.7 tg, -2.5 %).
- Never run with another GPU app holding >= ~595 MiB: free VRAM at server start below ~108 MiB drops
  28K prefill 2.5-2.7x (371 pp). The script refuses to start below 7,840 MiB free.

## Muse Glimmer 1.5 30B True-8GB GPTQ on the laptop (2027-01-01)

`verycoololiver/Muse-Glimmer-1.5-30B-8GB-GGUF` file `muse-glimmer-1.5-30b-true8gb-gptq.gguf`
(8,048,719,488 B, revision `a67d1fb4ba42`, sha256 `99db6615...e70f` verified; Apache-2.0, base
`meta-models/Muse-Glimmer-1.5-30B`) downloaded to
`C:/Users/kevin/models/muse-glimmer-1.5-30b-true8gb/` (8.0 GB; C: free after download 144 GB).
Tested with **llama.cpp b13810**, the vendor's 8 GB flags `-ngl 99 -ot "^token_embd\.weight=CPU"
-fit off -b 256 -ub 256 -fa on -t 16 --jinja`, and the same two `/completion` prompts as the
Qwen4 32K runs (n_predict 128, temp 0, seed 1234, ignore_eos, cache_prompt off); 2 rounds x 3
configs + llama-bench (pp512/tg128, 3 reps) + a chat sanity. Raw: `muse-glimmer-raw.json`,
`muse-glimmer-run.py` in `C:/Users/kevin/tools/llama-b13810/`.

| config | KV / ctx | VRAM used / free at start (MiB) | short-512 pp (r1 / r2) | short-512 tg | 28K pp | 28K tg |
|---|---|---|---:|---:|---:|---:|
| **c32k_q8** | q8_0 KV, 32,768 | **7,571 / 386** | 278.5 / **625.7** | 23.9 | **726.1** (720.4 / 731.8) | **22.21** (22.18 / 22.24) |
| c16k_f16 | f16 KV, 16,384 | 7,577 / 380 | 392.8 / 635.7 | 25.5 | - | - |
| c16k_q8 | q8_0 KV, 16,384 | 7,451 / 506 | 569.9 / 637.2 | 24.9 | - | - |

- **Fits the 8 GB card fully:** 53/53 layers on GPU, CUDA0 model buffer 7,112.25 MiB, CPU-mapped
  `token_embd` 551.09 MiB; 32K q8_0 KV peak 7,577 MiB used / 380 MiB free after the 28K request
  (71 C, 105 W, 2,265-2,325 MHz, 98 % util, no throttle across rounds; server start 3.5-9.1 s,
  8.6-15.6 s for the 16K f16 arm). 16K f16 fits at 7,577/380; 16K q8_0 at 7,451/506. Compare the
  vendor T4 row (32K q8_0: 7,603 MiB peak, 295.4 pp / 8.60 tg).
- **llama-bench (3 reps, vendor flags): pp512 685.68 +/- 67.98, tg128 26.45 +/- 1.39 tok/s**
  (model 8,035,595,776 B / 27.85 B params). Qwen4 first-party b13762 llama-bench (different flags
  `-b 2048 -ub 512 -ncmoe 28`): 259.49 pp512 / 35.34 tg128.
- **RAM is the point:** no pinned MoE host tier - physical available 1.86-2.30 GiB at server start
  and 0.85-1.02 GiB after the 28K request (load 85-94 %), commit available **4.16-4.40 GiB at start**
  / 2.28-2.85 GiB after the 28K request, commit limit constant 26.67 GiB (no pagefile growth).
  Qwen4 1536+2560 pins 2.5 GiB: commit 0.55-0.58 GiB at start (no holder) / 0.81-0.90 (256 MiB holder).
- **Against Qwen4 1536+2560 on the same 32K q8_0-KV recipe and prompts** (`c1536h2560_h0` from
  2026-12-31: 28K 954.0 pp / 50.89 tg, short 286.9 pp / 40.88 tg, 7,353/604): Muse Glimmer is
  **-23.9 % prefill and -56.4 % decode at 28K depth** (726.1 pp / 22.21 tg), **-41.5 % short-512
  decode** (23.9 vs 40.88), but **+118 % warm short-512 prefill** (625.7 vs 286.9; first request after
  load is slow, 278.5 pp). Qwen4 `QWEN_HOST_MIB=3072` is faster still (53.26 tg at depth).
- **Chat sanity:** `/v1/chat/completions` "Reply with exactly: OK" -> content `OK`, 369 chars of
  reasoning (default reasoning effort; 93 completion tokens incl. reasoning for 157 prompt tokens),
  finish `stop`, 4.46 s wall; `--jinja` works. Vendor default sampling is temp 1.0 / top-p .95 /
  top-k 64; our throughput runs used greedy.
- **Quality caveat:** vendor self-reported WikiText-2 PPL 9.7481 / median KLD 0.1451 / top-1
  76.61 % vs 7.7821 for `UD-IQ2_XXS` reference (12 GB+ tier) - lower quality, not scored on the
  desktop here. mmproj (2.06 GB) not downloaded; vision, LoRA, >32K context not tested.
- **Verdict:** a real fully-on-card 8 GB option that returns ~2.5 GiB RAM and ~3.5 GiB commit
  headroom, at the cost of ~2.3x slower decode at 28K depth than our Qwen4 host-cache recipe and
  lower vendor-reported quality. Keep our pinned Qwen4 recipe as default; Muse Glimmer is the
  fallback when other apps need RAM (or the card almost alone at 380-386 MiB free).
- Raw: `C:/Users/kevin/tools/llama-b13810/hostcache-logs/muse-glimmer-raw.json`; result row
  `results/muse-glimmer-1.5-30b-true8gb-laptop-2027-01-01.json`.

## b13917 vs b13810 at the pinned 32K recipe (2027-01-02)

`b13917` (release 2027-01-02T15:23:24Z, commit `0ef1b2fa3`; both Windows CUDA 13.5 zips fetched and
sha256-verified to the release digests: `f4aeb55a...` 231,858,124 B and `c2bf4cc2...` 426,314,199 B;
extracted to `C:/Users/kevin/tools/llama-b13917/bin/`, `llama-cli --version` = build 13917) run on the
pinned laptop recipe `--moe-cache-mib 1536 --moe-cache-host-mib 2560 -c 32768 -ctk q8_0 -ctv q8_0
-b 2048 -ub 512 -fa on -ngl 99 -ncmoe 28 -t 16 -np 1 -lm mmap --jinja` against the same-session
b13810 control. 2 builds x 3 interleaved rotated fresh-server rounds = 6 runs, one server at a time,
short-512 + 28,214-token `/completion` requests (n_predict 128, temp 0, seed 1234, ignore_eos,
cache_prompt off), 278 s total.

| build | VRAM start used/free | short-512 pp | short-512 tg | 28K pp | 28K tg | start s |
|---|---:|---:|---:|---:|---:|---:|
| b13810 | 7,353 / 604 | 259.71 (sd 44.38) | 44.27 (sd 0.97) | 950.16 (sd 8.22) | 50.72 (sd 0.36) | 4.6-9.9 |
| **b13917** | 7,353 / 604 | 252.15 (sd 35.79) | **50.10** (sd 2.49) | **1094.52** (sd 8.94) | **56.96** (sd 0.36) | 4.6-6.2 |
| delta | same | -2.9 % (noise) | **+13.2 %** | **+15.2 %** | **+12.3 %** | |

- **b13917 wins at depth on every round:** 28K prefill +15.19 % (950.16 -> 1094.52 tok/s) and decode
  +12.30 % (50.72 -> 56.96 tok/s); short-512 decode +13.17 % (44.27 -> 50.10); short prompt eval is
  noise (-2.9 %, ranges overlap).
- **Fit is identical:** 7,353/604 MiB at start; CUDA0 model 5,018.82 MiB; KV 340 + 85 MiB; CUDA0
  MoE cache 1,535.09 MiB; CUDA_Host cache 2,559.05 MiB; 5.91 GiB mmap host experts; warmup
  1,815/1,815 slots in 0.56-0.60 s; no OOM/fallback/CUDA errors.
- **Numerics drift, not a prompt bug:** b13810 short512 hash `883da2dd8796...` / long28214
  `add7e1859db3...`; b13917 both requests `add7e1859db3...` (stable over rounds). The two prompts
  are the same repeated filler (short is a prefix of long), so greedy output on the short prompt
  moved to the long-prompt continuation under b13917's numerics changes (#36325 FA F16 accumulator
  overflow, #34914, #36372). Chat smoke with `--jinja`: "Reply with exactly: OK" -> `OK` with
  reasoning, finish stop, 16 completion / 27 prompt tokens.
- **RAM after 28K:** b13917 physical available 1.07-1.19 GiB, commit available 1.11 GiB, commit
  total 28.69-28.70 GiB; b13810 0.77-0.93 GiB, 1.21-1.26 GiB, 27.67-27.68 GiB (pagefile ~1 GiB
  larger in the b13917 rounds; not a build allocation difference).
- **Verdict:** b13917 is a straight-speed win for the pinned recipe with the same 604 MiB VRAM
  headroom (+15 % prefill, +12 % decode at 28K). Not yet moved into the start script; the script
  still points at b13810. Not re-tested: external VRAM holder / free-VRAM cliff, long multi-turn
  sessions, `--moe-cache-fit`, KV q4_0.
- Raw runs: `C:/Users/kevin/tools/llama-b13917/hostcache-logs/serve32k-build-ab-raw.json`;
  script `C:/Users/kevin/tools/llama-b13917/serve32k-build-ab-run.py`; result
  `results/b13917-hostcache-serve32k-ab-laptop-2027-01-02.json`.

## Files

- This note: `docs/LAPTOP-8GB-HOST-CACHE-AND-RAM-2026-12-29.md`.
- Prior laptop rows: `results/laptop-8gb-2026-12-28.json`, `docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md`.
- Desktop host-cache row: `results/b13801/moe-cache-host.json`, `docs/evidence/b13801-moe-cache-host.md`.
- Laptop result: `results/b13810-hostcache-laptop-2026-12-29.json` (18 runs, per-arm stats, readback, serve probe).
- Laptop 32K serve result: `results/b13810-hostcache-serve32k-laptop-2026-12-29.json` (12 runs, per-arm stats, paired rounds, determinism probes).
- Laptop 32K serve 1G-device result: `results/b13810-hostcache-serve32k-1gdev2ghost-laptop-2026-12-29.json` (12 runs, 4 arms, paired rounds, 32K readback).
- Laptop 32K serve 1.5G-device result: `results/b13810-hostcache-serve32k-15gdev2ghost-laptop-2026-12-30.json` (12 runs, 4 arms, paired rounds, 32K readback).
- Laptop 32K serve device-cache cliff sweep: `results/b13810-hostcache-serve32k-cliff-laptop-2026-12-30.json` (44 runs: 1280-2048 scan, 1792-2048 fine, 2016-2048 fine, q4_0-KV control; cliff between 2,032 and 2,040 MiB = 108 vs 100 MiB free VRAM).
- Laptop 32K serve 2032+2048 with external VRAM holder: `results/b13810-hostcache-serve32k-2032-vramhold-laptop-2026-12-30.json` (26 runs: 2032 + holders 16-512 MiB, 2040 reference, headroom arms 1536/1280; a 16 MiB holder (99 MiB used) breaks the 2032 fast path; free VRAM at server start >= 108 MiB = fast, <= 100 = cliff in all 26 runs).
- Laptop 32K serve host-tier sweep at 1536 device: `results/b13810-hostcache-serve32k-1536-hosttier-laptop-2026-12-30.json` (12 runs + 4 probes: host 2048/2560/3072/3584 -> 28K tg 48.77 / 50.32 / 52.10 / 55.26 tok/s, prefill flat ~911-949 pp, VRAM 604 free in all; RAM commit margin shrinks to 0.33-0.79 GiB at 3072/3584).
- Laptop 32K serve 1536+3072 with external holder: `results/b13810-hostcache-serve32k-1536h3072-hold-laptop-2026-12-30.json` (9 runs: holder 0 / 256 / 512 MiB -> 28K pp 955.5 / 957.2 / 378.8, tg 52.85 / 53.44 / 53.52, free VRAM 604 / 265 / 65; 256 MiB holder costs nothing; 512 MiB holder hits the cliff).
- Laptop 32K serve 1536 + host 2048/2560/3072 with 256 MiB holder: `results/b13810-hostcache-serve32k-1536-hostmargin-laptop-2026-12-31.json` (15 runs: h2560_h0 954.0 pp / 50.89 tg; h2560_h256 957.5 / 50.88 (265 free); h3072_h256 957.6 / 53.26 (265 free); h2048_h256 936.5 / 49.65; h2560_h512 371.3 / 50.60 (65 free); 2560 has 0.35-0.38 GiB more commit margin at ~4.7 % less decode than 3072).
- Laptop Muse Glimmer 1.5 30B True-8GB GPTQ: `results/muse-glimmer-1.5-30b-true8gb-laptop-2027-01-01.json` (6 server runs over 3 configs + llama-bench: 32K q8_0 7,571/386 MiB VRAM, 28K 726.1 pp / 22.21 tg, bench 685.7 pp512 / 26.45 tg128, commit 4.16-4.40 GiB at start).
- Laptop b13917 vs b13810 at the pinned 32K recipe: `results/b13917-hostcache-serve32k-ab-laptop-2027-01-02.json` (6 interleaved runs: b13917 28K +15.2 % prefill / +12.3 % decode, same 7,353/604 MiB VRAM and cache allocation).
