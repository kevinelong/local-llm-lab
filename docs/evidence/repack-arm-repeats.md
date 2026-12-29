# Evidence: the --repack 0 arm of llama.cpp b13793 measured with repeats

Date: 2026-12-29 (Windows local, PST). Task: `the-repack-arm-is-measured-with-repeats`.
Structured record: `results/b13793/repack-repeats.json`.

## Verdict

**The default repack does NOT improve on `--repack 0` beyond the measurement spread.** On
llama.cpp **b13793** (`e7cf04479`) with the Qwen4-35B-A3B-Q4_K_M pack and the same flags as the
b13793 row (`-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3`), three separate
`llama-bench` invocations per arm (first invocation of each arm discarded) give:

| arm | pp512 mean ± sd (t/s) | pp512 min-max | tg128 mean ± sd (t/s) | tg128 min-max |
|---|---:|---:|---:|---:|
| default repack (no flag) | **444.36 ± 2.04** | 442.42-446.48 | **47.36 ± 0.26** | 47.20-47.66 |
| `--repack 0` | **445.17 ± 2.50** | 442.62-447.62 | **47.38 ± 0.03** | 47.34-47.40 |
| difference (default - off) | **-0.81 (-0.18 %)** | | **-0.02 (-0.04 %)** | |

Both differences are smaller than the spread of repeating the same arm: pp512 between-invocation
sample sd is 2.04 / 2.50 t/s and the range is 4.06 / 5.00 t/s; tg128 between-invocation sd is 0.26
/ 0.03 t/s and the range is 0.46 / 0.06 t/s. `llama-bench`'s own ± over the `-r 3` repetitions inside
each invocation is ±49.91-57.29 t/s on pp512 (≈11-13 % of the mean) and ±0.34-0.63 t/s on tg128, so
pp512 is dominated by within-invocation spread. **`--repack 0` is not slower than the default, and
the default repack is not a measurable speed lever on this pack, build and flags.**

## What was run

- Build: llama.cpp **b13793**, `1.2.0-dev (build 13793, commit e7cf04479)`, release asset
  `llama-b13793-bin-win-cuda-13.5-x64.zip` at
  `C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bin/llama-bench.exe`
  (sha256 `874ebc736878e580447e1fdf46c3183d68737f15031b6a0035796aaa181d18d1`;
  `llama-bench-impl.dll` sha256 `ccb6cae50e4a664e62bb2c134e50f4940f4518c6f46c5b97ff4d879cba254127`).
- Model: `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`
  (ggml-org Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB). All three shards were re-hashed this
  session (`sha256sum`, 48 s) and match the published values:
  - shard 1 `10,948,032` B `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c`
  - shard 2 `27,989,660,224` B `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634`
  - shard 3 `4,897,230,240` B `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7`
- GPU: RTX 5070 12,227 MiB (nvidia-smi), compute capability 12.0, driver 13.4, CUDA runtime 13.4.
  CPU: Intel Core Ultra 9 285 (8P+16E), `-t 16`. OS: Windows 10.0.26300.
- Gates: before the sequence free physical **34.04 GiB** (floor 9), commit free **23.26 GiB**
  (floor 8), GPU 1851 MiB idle, `ollama ps` empty, no `llama-bench`/`llama-server`/Strata process,
  WSL Stopped. After: 34.03 / 23.25 GiB, GPU 1851 MiB. One inference workload at a time.
- Raw output per invocation: `C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bench-logs-repeats/`
  (`<label>.json` = stdout, `<label>.err` = stderr; `invocations.json` = parsed list).

## Order and why the first invocation of each arm is excluded

Order: `default-warmup` (discarded), `repack0-warmup` (discarded), then three interleaved warm
rounds `default-r1`, `repack0-r1`, `default-r2`, `repack0-r2`, `default-r3`, `repack0-r3`.
The discarded default-first invocation read pp512 267.11 / tg128 40.80, still climbing after load
and cold state; the discarded `--repack 0` first invocation read 446.46 / 47.54. Dropping each arm's
first invocation mirrors the b13793 row, which excluded its first warm invocation for the same
post-cold recovery on b13793.

| label | arm | pp512 ± within-invocation sd | tg128 ± within-invocation sd |
|---|---|---:|---:|
| default-warmup (discarded) | default | 267.11 ± 35.34 | 40.80 ± 2.62 |
| repack0-warmup (discarded) | `--repack 0` | 446.46 ± 59.99 | 47.54 ± 0.56 |
| default-r1 | default | 446.48 ± 53.05 | 47.20 ± 0.42 |
| repack0-r1 | `--repack 0` | 442.62 ± 55.07 | 47.39 ± 0.44 |
| default-r2 | default | 442.42 ± 55.66 | 47.66 ± 0.59 |
| repack0-r2 | `--repack 0` | 447.62 ± 53.34 | 47.34 ± 0.45 |
| default-r3 | default | 444.17 ± 49.91 | 47.22 ± 0.63 |
| repack0-r3 | `--repack 0` | 445.27 ± 57.29 | 47.40 ± 0.34 |

Command lines (identical except `--repack 0` on the off arm):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
```

The `--repack 0` tables carry an `rpk` column reading `0`, confirming the flag reached llama-bench;
the default tables omit it (default repack on).

## Relation to the earlier b13793 row

`docs/evidence/b13793-results.md` recorded one invocation per arm: default 435.59 / 47.07 against
`--repack 0` 431.00 / 42.97, and called the repack arm unresolved. This run reproduces the default
arm (444.36 / 47.36 over 3 invocations against 435.59 / 47.07) and finds `--repack 0` at
445.17 / 47.38, not 431.00 / 42.97; the earlier 42.97 tg128 was a single invocation during that
session's sequence and does not hold up under repeats. Both arms sit in the same 442-448 pp512 /
47.2-47.7 tg128 band here.

## Contamination note (a void first attempt)

A first attempt at ~03:20 local ran while the **stopmotion250 nightly Blender render** (pid 66248,
started 03:00:02, 716 poses on CPU, ~25 cores busy) was running. It read pp512 149-307 and tg128
2.17-2.88 t/s (the GPU idled at ~1 % while the CPU was oversubscribed); the sequence was stopped,
the partial logs preserved under
`C:/Users/kevin/ai_bench/staged-llamacpp-b13793/bench-logs-repeats-CONTAMINATED-blender/`, and the
whole sequence rerun after the nightly pipeline exited at 03:33:01 (`status.json` result ok) with
the CPU idle. The recorded run above started at 03:35:15 local.

## Limits

Single session, one process per invocation, one prompt shape (pp512/tg128), one model, one card,
`-r 3` per invocation; no quality or text-identity claim is made or measured. Run-to-run state
remains the dominant covariate on pp512, which is why the repeats and the interleaved order exist.

## Checks

```
$ python tools/gate-repack-arm-repeats.py
gate: OK - both repack arms of b13793 measured with repeats
$ python tools/check-docs.py --root .
check-docs: ok
```
