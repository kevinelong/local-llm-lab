# Evidence: b13762 benchmarked on the Qwen4 pack against b13759

Date: 2026-12-29 (Windows local, UTC-8). Task:
`the-b13762-build-is-benchmarked-on-the-qwen-pack`.

Latest-build test per the 2026-12-15 rule: llama.cpp **b13762** (`5b90097e9`) against **b13759**
(`fb64e154a`), the same repack pair as the b13759 row (default repack vs `--repack 0`,
`llama-bench -p 512 -n 128 -r 3`, CUDA RTX 5070). Raw llama-bench output is
`results/b13762/repack-pair.json`; the unedited per-arm markdown prints are in
`C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bench-logs/` (`*.json` = stdout, `*.err` = stderr,
`verbose-*.err` = `-v` load trace).

## Latest tag re-checked at claim time

At 2026-12-29T08:1xZ the GitHub releases list (`releases?per_page=8`) read: **b13793**
(2026-12-29T07:26:41Z, 36 assets, `llama-b13793-bin-win-cuda-13.5-x64.zip` present), b13792
(00:07:23Z), b13791 (12-28T23:52:06Z), b13789 (23:31:17Z, 2 assets), b13774 (22:59:15Z), b13773
(22:36:04Z), **b13762** (12-28T21:49:10Z, 36 assets), b13760 (0 assets). The repo has moved on
since b13762 was staged; **this row's acceptance and gate fix the pair as b13762 vs b13759**, and
b13762 is the staged build (and the build the 2026-12-29 quality-battery rows served with), so
b13762 was measured. b13793 is not staged here and belongs to a follow-up staging/benchmark row,
not this one.

## Builds

| build | version string | commit | release asset sha256 |
|---|---|---|---|
| **b13762** | `1.2.0-dev (build 13762, commit 5b90097e9)` | `5b90097e94a23f164010a16d061eb2eb60646785` | `llama-b13762-bin-win-cuda-13.5-x64.zip` `bfe7038508203c453f15a1e7b6f75c8c05102462f057679a28d20818f948f406` |
| **b13759** | `1.2.0-dev (build 13759, commit fb64e154a)` | `fb64e154a6a6a0615c3520a5c24559a80794fd2d` | `llama-b13759-bin-win-cuda-13.5-x64.zip` `ffcb26f303f1f82b21b5a3188fda4d15f9f1eca3924e033c3659e7bd56329d0e` |

Both staged under `C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin` and
`.../staged-llamacpp-b13759/bin`; the cudart zip sha256
`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` is identical for both.
`llama-bench --help` in b13762 exposes only `--repack <0|1>` (default 1); the off arm is
`--repack 0`, matching the b13759/b13418 rows.

## Model (the staged Qwen pack)

`D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` - ggml-org
Qwen4-35B-A3B Q4_K_M, 3 shards, 30.63 GiB (`qwen4exp 35B.A3B Q4_K - Medium`, 55.52 B params).
All three shards were re-hashed on 2026-12-29 and match the published values:

| shard | bytes | sha256 |
|---|---:|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | 10,948,032 | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | 27,989,660,224 | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | 4,897,230,240 | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

## Gates and placement

- Before the sequence: free physical 34.28 GiB (floor 9), commit free 22.73 GiB (floor 8); after:
  34.54 GiB / 23.47 GiB. GPU 1923 MiB idle -> 1895 MiB after. No llama-server or Strata process,
  `ollama ps` empty, WSL Stopped; one inference workload at a time.
- GPU: RTX 5070 12,199 MiB, compute capability 12.0, driver 13.4 (CUDA runtime 13.4); CPU backend
  `ggml-cpu-alderlake.dll`; CPU Intel Core Ultra 9 285 (8P+16E), `-t 16`.
- Flags every arm: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3`.
- Placement: `-ncmoe 40` keeps 40 MoE layers' experts host-resident (same layout as the b13759 row).

## Command lines and results (the recorded runs)

All four arms exited 0; each row is the mean ± standard deviation printed by `llama-bench` over
`-r 3` repetitions.

| build | arm | pp512 t/s | tg128 t/s | exit |
|---|---|---:|---:|---:|
| b13762 | default (repack on) | 436.96 ± 57.68 | 47.09 ± 0.34 | 0 |
| b13762 | `--repack 0` | 440.45 ± 61.40 | 46.58 ± 0.54 | 0 |
| b13759 | default (repack on) | 431.45 ± 55.81 | 47.13 ± 0.33 | 0 |
| b13759 | `--repack 0` | 437.30 ± 55.70 | 46.33 ± 1.12 | 0 |

Commands (only the binary path and `--repack 0` vary):

```
C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13762/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3
C:/Users/kevin/ai_bench/staged-llamacpp-b13759/bin/llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 --repack 0
```

## Same-session repeats (recorded alongside the pair)

The order was: cold first b13762 default, then interleaved b13762 default / b13759 default /
b13762 repack0 / b13759 repack0 / b13762 default / b13759 default / b13762 default / b13759
default. Every observation is in `runs`/`repeats` in `repack-pair.json`.

| build | arm | runs (pp512 t/s) | runs (tg128 t/s) | median pp512 / tg128 (warm) |
|---|---|---|---|---:|
| b13762 | default | 436.96, 437.90, 444.59 (cold first: 190.41) | 47.09, 46.43, 46.46 (cold: 34.82) | 437.90 / 46.46 |
| b13759 | default | 431.45, 439.41, 439.97 | 47.13, 46.30, 46.18 | 439.41 / 46.30 |
| b13762 | `--repack 0` | 440.45 | 46.58 | - |
| b13759 | `--repack 0` | 437.30 | 46.33 | - |

Warm default means over the three runs: b13762 439.82 pp512 / 46.66 tg128, b13759 436.94 / 46.54.
Load times from `-v` runs: b13762 5.11 s then 6.68 s; b13759 5.22 s then 6.64 s (both builds
carry the #35518 startup-prefetch skip, so warm loads are ~5-7 s, not b13418's 17-21 s).

## Reading

1. **Verdict: b13762 neither improves on nor regresses from b13759 on this pack and flags; the
   two builds are equal within noise.** Default arms: pp512 436.96 against 431.45 (**+1.3 %**),
   tg128 47.09 against 47.13 (**-0.1 %**). Repack-0 arms: pp512 440.45 against 437.30 (**+0.7 %**),
   tg128 46.58 against 46.33 (**+0.5 %**). Warm default medians of three runs: pp512 437.90
   against 439.41 (**-0.3 %**), tg128 46.46 against 46.30 (**+0.4 %**). Every pp512 spread
   (±56-63, ~13 %) and the tg128 run ranges overlap across builds; no difference here exceeds the
   measurement spread.
2. **Repack arm still unresolved.** On b13762 default 436.96 / 47.09 against `--repack 0`
   440.45 / 46.58; on b13759 431.45 / 47.13 against 437.30 / 46.33 - the spread exceeds the
   difference on both builds, exactly as recorded on 2026-12-28.
3. **Cold-vs-warm state, same as the 2026-12-28 session.** The first run after staging read
   190.41 / 34.82 (cold OS cache), matching b13759's cold 169.77 / 32.96 and b13418's 162-195
   band; the warm runs are 431-445 pp512 / 46.2-47.1 tg128 on both builds. Absolute numbers are
   not comparable across sessions: today b13759's warm medians (439.41 / 46.30) are **+2.2 % /
   +10.1 %** above the 2026-12-28 b13759 medians (429.84 / 42.07). Only the same-session pair is
   used for the verdict.
4. **Limits.** `-r 3` per arm, one session, one prompt shape, one model; pp512 spread ±56-63
   (~13 %) and tg128 ±0.3-1.1; no quality or text-identity claim was made or measured in this
   row; run-to-run state (OS standby cache, other application working sets) is the dominant
   covariate and is declared above.

## Check run after the last edit

```
$ python tools/gate-b13762-results.py
gate: OK - b13762 repack pair recorded against b13759
gate_exit=0
$ python tools/check-docs.py --root .
check-docs: 332 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-b13762-build-is-benchmarked-on-the-qwen-pack
check-docs: 44 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```
