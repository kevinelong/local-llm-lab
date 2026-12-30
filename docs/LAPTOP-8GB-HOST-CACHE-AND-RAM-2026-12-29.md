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
    self-reported source, lower quality reference; not measured here.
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

## Files

- This note: `docs/LAPTOP-8GB-HOST-CACHE-AND-RAM-2026-12-29.md`.
- Prior laptop rows: `results/laptop-8gb-2026-12-28.json`, `docs/PROCESS-AND-RECOMMENDATIONS-2026-12-28.md`.
- Desktop host-cache row: `results/b13801/moe-cache-host.json`, `docs/evidence/b13801-moe-cache-host.md`.
- Laptop result: `results/b13810-hostcache-laptop-2026-12-29.json` (18 runs, per-arm stats, readback, serve probe).
