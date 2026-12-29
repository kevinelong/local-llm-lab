# Evidence: b13805 measured with the --moe-cache-host-mib host MoE cache at -ub 32 and -ub 512

Date: 2026-12-29 (Windows local, UTC-8). Task:
`the-latest-llamacpp-tag-b13801-is-benchmarked-with-moe-cache-host-mib`.
Raw results: `results/b13801/moe-cache-host.json`. Logs: `C:/Users/kevin/ai_bench/staged-llamacpp-b13805/moe-host-logs/`
(per-arm `.stderr.log`, `.stdout.log`, `.cmd.txt`; batch summaries `batch-results.json`, `batch-nocache.json`).

## Claim-time build re-check (latest wins)

At 2026-12-29T20:2xZ the live API read:

| item | value |
|---|---|
| newest tag | **b13806** (commit `333ab2e26d`, tag-only: `releases/tags/b13806` 404, no assets) |
| newest release object | **b13805**, published 2026-12-29T16:46:01Z, **36 assets**, commit `7bbd213072979b31829186d401fdfd8bd917e655`, `#36206` jinja `loop.changed` |
| also in window | b13804 (16:25:38Z, 36 assets), b13802 (15:48:59Z, 36 assets), **b13801** (13:35:55Z, 36 assets, row-named) |

b13806 has no release assets to stage, so **b13805** is the newest stageable Windows CUDA release and is
`>= b13801` (latest wins). Staged under `C:/Users/kevin/ai_bench/staged-llamacpp-b13805` with checksum
verification (STAGE.json):

| asset | bytes | GitHub digest / local sha256 | match |
|---|---:|---|---|
| `llama-b13805-bin-win-cuda-13.5-x64.zip` | 230,797,161 | `7d44b7b48cba7247c4cc21b34ce04cd071a17c5bdbfd1fbbf0d3f094398fe8df` | true |
| `cudart-llama-bin-win-cuda-13.5-x64.zip` | 426,314,199 | `c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` | true |

```
$ bin/llama-cli.exe --version
version: 1.2.0-dev (build 13805, commit 7bbd21307)
built with Clang 22.1.8 for Windows x86_64
```

Binaries used: `bin/llama-completion.exe` sha256 `6897a89abc7a1f0f1e6b8263a74f58ca2264a216f35323e43128671e2b45b1d8`,
`bin/llama-completion-impl.dll` `a6957f7ceadf41d22bd468e610ecf0c7a92f32b1c35ba0f4037c51d1e897b7a6`.

## Model

The staged q2_0 pack is absent (deleted 2026-12-07), so the row note's fallback is used: the staged
**Qwen4-35B-A3B Q4_K_M** pack (`ggml-org/Qwen4-35B-A3B-GGUF`, 3 shards, 30.63 GiB; `qwen4exp`, 40 blocks,
256 experts, top-8):

`D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`
sha256 `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` (all three shards re-hashed in this
session, 25.7 s, matching the published values; the full shard list is in the JSON).

## Instrument (llama-bench cannot take the flag in b13805)

`llama-bench` in b13805 has no moe-cache option at all: its `--help` lists none, `llama-bench-impl.dll`
carries no moe-cache string, `tools/llama-bench/llama-bench.cpp` at b13805 has no cache option, and passing
the flag exits 1:

```
error: invalid parameter for argument: --moe-cache-host-mib
```

So the pair was measured with `bin/llama-completion.exe` (the raw-completion CLI, which takes all common
args), one fresh process per arm:

- Prompt: 463 words + period, tokenized by `llama-tokenize --show-count` to **exactly 512 tokens**; the
  timing line reads `prompt eval time = ... ms / 512 tokens` -> **pp512**.
- Generation: `-n 129` gives `eval time = ... ms / 128 runs` -> **tg128**; greedy `--temp 0 --ignore-eos`.
- Common flags: `-ngl 99 -ncmoe 40 -fa on -t 16 -c 1024 -b 2048 -lm mmap -no-cnv -lv 4`
  (`-lv 4` is required for the `impl:` / `llama_moe_cache:` INFO lines: common maps `GGML_LOG_LEVEL_INFO` to
  verbosity 4).
- Output text identical in all 12 pair runs and all 6 no-cache control runs:
  sha256 `6d3ed041e695e4470d9ae62959fac5ceff5e5e739ce4e82e83c531af1a3f3998` (3077 B).

Each arm ran 3 times, interleaved by round: host-ub32, host-ub512, device-cache-only-ub32,
device-cache-only-ub512 (plus 3x2 no-cache controls afterwards). Placement readback (host-ub32):
`16.88 GiB of mmap'd host experts, 27.2-27.6 GiB of memory available, direct I/O off`;
`40 layers, q4_K: 1212 slots (11.8%, 3.8 tokens worth)`; CUDA0 at ub32: `12199 = 6139 free + 4749 self
(model 2581 + context 2135 + compute 32) + 1311 unaccounted`; Host 30830 = model 28781 + host tier 2046 + 1.

## Gates (before and after; floors 9 GiB free physical, 8 GiB commit free)

| point | free physical GiB | commit free GiB | GPU used MiB | state |
|---|---:|---:|---:|---|
| session before | 32.30 | 22.27 | 1,745 / 12,227 | no llama/strata process, `ollama ps` empty, WSL Stopped, C: 114.55 GiB free, D: 35.35 GiB free |
| batch first arm before | 32.19 | 21.86 | idle | first pair arm |
| batch last arm after | 32.04 | 21.71 | idle | last pair arm |
| session after | 32.42 | 21.92 | 1,781 / 12,227 | no llama/strata process, `ollama ps` empty, WSL Stopped, C: 113.98 GiB free, D: 35.35 GiB free |

Every arm's pre/post readings are in the JSON (min pre-run physical 32.02 GiB, min commit 21.62 GiB; all
above floors). One inference workload at a time: 18 serial `llama-completion` processes (12 pair + 6
no-cache control), never two at once.

## Results (n = 3 per arm, mean [min-max], sd; tok/s)

| arm | flags | pp512 | tg128 |
|---|---|---:|---:|
| **ub 32 + host tier** | `--moe-cache-mib 2048 --moe-cache-host-mib 2048 -ub 32` | **55.43** [52.61-60.07] sd 3.31 | **41.48** [39.69-44.23] sd 1.97 |
| **ub 512 + host tier** | `--moe-cache-mib 2048 --moe-cache-host-mib 2048 -ub 512` | **174.93** [170.17-180.02] sd 4.03 | **49.85** [49.77-50.01] sd 0.11 |
| control: device cache only, ub 32 | `--moe-cache-mib 2048 -ub 32` | 59.07 [58.25-59.98] sd 0.71 | 37.45 [37.01-38.03] sd 0.43 |
| control: device cache only, ub 512 | `--moe-cache-mib 2048 -ub 512` | 180.83 [177.00-183.01] sd 2.72 | 47.52 [47.28-47.75] sd 0.19 |
| control: no cache, ub 32 | no cache flags, `-ub 32` | 64.49 [63.57-65.07] sd 0.66 | 45.32 [43.53-46.80] sd 1.35 |
| control: no cache, ub 512 | no cache flags, `-ub 512` | 164.32 [163.29-165.69] sd 1.01 | 46.20 [45.36-46.66] sd 0.59 |

Command lines (only `-ub`, the cache flags and the prompt differ; full argv including the 512-token prompt
is in `command_line` per arm in the JSON):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13805/bin/llama-completion.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -p <512-token prompt> -n 129 --ignore-eos --temp 0 -s 1234 -c 1024 -b 2048 -ub 32 -ngl 99 -ncmoe 40 -fa on -t 16 -lm mmap -no-cnv -lv 4 --moe-cache-mib 2048 --moe-cache-host-mib 2048
... same ... -ub 512 ... --moe-cache-mib 2048 --moe-cache-host-mib 2048
```

### Host-tier readback (#33248) - read at BOTH -ub sizes

`--moe-cache-host-mib` requires `--moe-cache-mib` (or `--moe-cache-fit`); the tier is allocated at context
creation and its counters print on the clean exit (and in the `impl:` lines at `-lv 4`):

**ub 32** (identical counters in all 3 repeats):

```
impl:      CUDA0 MoE cache size =  2046.94 MiB for 17280.00 MiB of host experts, 0% of the misses on the CPU
impl:  CUDA_Host MoE host cache size =  2046.94 MiB, 0.00 MiB of it pageable
impl: 40 layers, q4_K:  1212 slots (11.8%, 3.8 tokens worth)
impl: 40 layers, host:  1213 slots (11.8%)
warmup: populated 1212/1212 MoE cache slots, 2.00 GiB in 0.88 s
llama_moe_cache: ubatch <= 8: hits = 31555, misses = 9930 (0 on the CPU), hit rate = 76.06%, uploaded = 16756.88 MiB
llama_moe_cache: ubatch  > 8: hits = 2288, misses = 30836 (0 on the CPU), hit rate = 6.91%, uploaded = 52035.75 MiB
llama_moe_cache: device misses: host hits = 7269, host misses = 33497, fallback experts = 0, host hit rate = 17.83%; disk: reads = 98556, read = 56526.19 MiB
```

**ub 512** (identical counters in all 3 repeats):

```
impl:      CUDA0 MoE cache size =  2046.94 MiB for 17280.00 MiB of host experts, 0% of the misses on the CPU
impl:  CUDA_Host MoE host cache size =  2046.94 MiB, 0.00 MiB of it pageable
impl: 40 layers, q4_K:  1212 slots (11.8%, 3.8 tokens worth)
impl: 40 layers, host:  1213 slots (11.8%)
warmup: populated 1212/1498 MoE cache slots, 2.00 GiB in 0.84 s
llama_moe_cache: ubatch <= 8: hits = 33479, misses = 7998 (0 on the CPU), hit rate = 80.72%, uploaded = 13496.62 MiB
llama_moe_cache: large batches: 1965 experts copied from the cache, 1105.31 MiB
llama_moe_cache: large batches: 225 expert tensors uploaded from the host cache, 126.56 MiB, 11388 from the model files
llama_moe_cache: device misses: host hits = 2964, host misses = 5034, fallback experts = 0, host hit rate = 37.06%; disk: reads = 14994, read = 8494.88 MiB
llama_moe_cache: CUDA0 compute buffer: 8 layers, 286 slots, filled 2 times
```

Control (device cache only, no `--moe-cache-host-mib`): no `MoE host cache size` line and no host
counters; the only cache lines are the device cache size and (at ub 512) `large batches: 1965 experts
copied from the cache, 1105.31 MiB`. Probe with the default `-lm auto` (`b13805-auto-ub512`): the host tier
is still allocated (2046.94 MiB, 0.00 pageable, same 2964 host hits / 5034 misses), pp512 178.38, tg128
49.06 - inside the `-lm mmap` host-ub512 ranges.

## Verdict

1. **The host tier was read back and engaged at BOTH -ub 32 and -ub 512.** Allocated 2046.94 MiB pinned
   (0.00 MiB pageable), 1213 slots (11.8% of 40 x 256), and it served misses: `host hits = 7269`
   (17.83% of 40,766 device misses) at ub 32 and `host hits = 2964` (37.06% of 7,998) at ub 512, with
   `fallback experts = 0` in both. At ub 512 the large-batch path also read 225 expert tensors (126.56 MiB)
   from the host cache. **The commenter's "#33248 cache engages only at -ub <= 32 / falls back to mmap at
   -ub 1024" did NOT reproduce as an engagement gate for mmap'd host experts in b13805**; the `-ub <= 32`
   hard limit in the source is for experts that are *not* in host memory (`docs/moe-cache.md`,
   `llama-moe-cache.cpp`: "experts not in host memory need the MoE cache: a ubatch of at most 32 tokens, ...").
   Limits: -ub 1024 and ngram-mod were not tested, and the prompt is 512 tokens (the ub 512 arm runs one
   512-token ubatch; a >512-token prompt at -ub 512 would exercise multiple large ubatches).
2. **Host tier vs device cache only (same 2 GiB device cache): tg128 improves at both ub sizes with
   disjoint ranges** - ub 32 41.48 vs 37.45 tok/s (**+10.8%**, ranges 39.69-44.23 vs 37.01-38.03, spread
   4.54 vs 1.02); ub 512 49.85 vs 47.52 (**+4.9%**, ranges 49.77-50.01 vs 47.28-47.75, spread 0.24 vs
   0.47). pp512 is slightly lower with the host tier in both arms - 55.43 vs 59.07 (-6.2%) at ub 32 and
   174.93 vs 180.83 (-3.3%) at ub 512 - a consistent direction but the ub 32 ranges overlap (spread 7.46
   vs 1.73), so no pp regression is claimed at ub 32.
3. **ub 512 vs ub 32 with the host tier: pp512 174.93 vs 55.43 (3.16x), tg128 49.85 vs 41.48 (+20.2%).**
   The logs give the mechanism: at ub 32 the 512-token prompt is 16 ubatches of 32 tokens, the `ubatch > 8`
   path misses 30,836 times and uploads 52,035.75 MiB; at ub 512 it is one 512-token ubatch (no `ubatch >
   8` line) and the context borrows 286 slots of 8 layers from the 524.09 MiB compute buffer for small
   ubatches (warmup 1212/1498 slots), lifting the decode hit rate from 76.06% to 80.72%.
4. **Against no cache at all**: ub 512 host cache tg128 49.85 vs 46.20 (+7.9%), pp512 174.93 vs 164.32;
   ub 32 host cache tg128 41.48 vs 45.32 (-8.5%), device-cache-only 37.45 (-17.4%), pp512 55.43/59.07 vs
   64.49. On this pack and box the 2 GiB + 2 GiB cache pair is a decode gain at -ub 512 and a decode loss
   at -ub 32.

## Limits

- `llama-completion`'s prompt eval is a one-shot measurement per process (context warmup and clock ramp
  included), not `llama-bench`'s steady-state pp512; these pp512 numbers are not comparable to the b13793
  `llama-bench` row (435 tok/s). Every arm here uses the same instrument, order and prompt.
- One model, one 512-token prompt, 128 generated tokens, greedy, one session, n = 3 per arm; spreads are
  shown above.
- The 30.63 GiB model fits the 63.46 GiB box's page cache (`direct I/O off`, 27.2-27.6 GiB memory
  available), so this does not measure the disk-bound regime `--moe-cache-host-mib` was built for (models
  larger than RAM).
- No quality claim beyond the identical 128-token output text across all 18 runs; cache and host-tier
  counters are deterministic across repeats while `memory available` and warmup seconds vary slightly.
- `--moe-cache-mib 2048` + `--moe-cache-host-mib 2048` were chosen to fit the 12 GB card (CUDA0 free 6,139
  MiB after the 40-layer host placement); no cache-size sweep was run.
