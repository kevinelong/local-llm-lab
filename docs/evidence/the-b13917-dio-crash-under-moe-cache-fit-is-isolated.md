# Evidence: the intermittent CUDA 804 crash on `-lm dio` with `--moe-cache-fit`

Date: 2027-01-02 (Windows local, UTC-8; runs 10:02-10:14 local). Task:
`the-b13917-dio-crash-under-moe-cache-fit-is-isolated`. Structured results:
`results/dio-crash/readbacks.json`. Raw logs: `results/dio-crash/raw/` (896 KB;
one 25 KB `.err` per -lv 4 run, `.cmd.txt` and `.out` beside it; the -lv 5 runs keep
only an `.extract.txt`, plus the full crashing log as `debug-b13917-dio-3.err.gz`).

## Question and short answer

The earlier row (`the-b13915-build-readbacks-are-measured`, 2027-01-02 09:29-09:44)
saw 7 of 9 `-lm dio` runs die with `CUDA error: shared object initialization failed`
at `cudaFuncSetAttribute(MaxDynamicSharedMemorySize)` in `launch_mul_mat_q_impl`
(`mmq.cuh:1026`), and observed that every crashing run printed
`llama_context: CPU output buffer size = 0.95 MiB`, while every completing run printed
`CUDA_Host output buffer size = 0.95 MiB`.

This row isolates both halves:

1. **Why the context output buffer lands on CPU.** It is not a build decision. The
   output buffer's buffer type is chosen in `llama_context::output_reserve`
   (`ggml-org/llama.cpp` at `0ef1b2fa3`, `src/llama-context.cpp:3618-3633`): it asks for
   `ggml_backend_dev_host_buffer_type(model.dev_output())`, which is the CUDA backend's
   `CUDA_Host` pinned buffer type (the output layer is offloaded to `CUDA0` with
   `-ngl 99`). The allocation then goes through
   `ggml_backend_cuda_host_buffer_type_alloc_buffer`
   (`ggml/src/ggml-cuda/ggml-cuda.cu:1954-1966`), which calls `ggml_cuda_host_malloc()`
   (`cudaMallocHost`). When that returns null, the allocator **silently falls back to
   `ggml_backend_cpu_buffer_type()`** - a pageable CPU buffer whose name prints as
   `CPU` instead of `CUDA_Host`. `ggml_cuda_host_malloc()` logs the failure only at
   DEBUG level (`ggml/src/ggml-cuda/ggml-cuda.cu:171-187`):
   `ggml_cuda_host_malloc: failed to allocate <n> MiB of pinned memory: <cuda error>`.
   The same fallback hits the 17,795.31 MiB `CUDA_Host` model buffer (allocated in
   <= 4 GiB parts): a multi-buffer takes its printed name from its first part
   (`ggml/src/ggml-backend.cpp:1147`), so `load_tensors: CUDA_Host model buffer size =
   17795.31 MiB` is printed even when later parts fell back to CPU memory. That is why
   the expert weights in the fallen-back parts then fail
   `llama_moe_cache::supports_in_graph()` (`src/llama-moe-cache.cpp:2337-2363`, which
   requires the expert buffer type to equal the device host buffer type), so no
   `init_dev: N layers` line is printed and the in-graph MoE lookup is off: the tg
   graph then has `splits = 42` rather than `splits = 2` and the borrowed-bank
   `init_dev: 13 layers` line is absent.

2. **b13917-specific or Windows driver state?** Windows CUDA driver/runtime pinned-host
   state. The failure is a `cudaMallocHost` failure whose first error is
   `out of memory` (4032.00 MiB) and whose every later error is
   `resource already mapped` (1728.00 MiB, 4 x 64.00 MiB, then 0.95 MiB, 2.42 MiB,
   128.99 MiB) - on a machine with 33.5 GiB physical and 16.5-33.8 GiB commit free,
   both when runs crash and when runs complete. The identical command on **b13876**
   (older, 6ea86e841) reproduces the identical CPU output buffer and the identical
   CUDA 804 error in 8/8 runs in the same window; b13917 completed once with
   `CUDA_Host` and crashed 8/9. Two controls show the CPU output buffer and
   `tg splits = 42` are symptoms, not the cause: `GGML_CUDA_NO_PINNED=1` produces a
   CPU output buffer and `splits = 42` deterministically and **completes rc 0**, and
   `-lm mmap` runs with `splits = 42` and no `init_dev` line and **completes rc 0**
   on both builds. The crash is the driver's pinned-memory failure state, not a
   b13917 code path.

## Builds, model, prompt, host, gates

| build | commit | version string | staged | `llama-completion.exe` sha256 | `ggml-cuda.dll` sha256 |
|---|---|---|---|---|---|
| b13917 | `0ef1b2fa3ecc28d46507f290e1ebeef3b2c6360a` | `version: 1.3.0-dev (build 13917, commit 0ef1b2fa3)` | `C:/Users/kevin/ai_bench/staged-llamacpp-b13917` | `1cbcb787c33d8d3c79a7b248d5cc24e5fa6c98f86e101dbb6e81ca6200d8ce33` | `313496748ec6c36974a6e5519f650f5b09a8784306c218b7d8c3cf6d12d5b23d` |
| b13876 | `6ea86e84164929ef675bc0dbbfaef131f9117427` | `version: 1.3.0-dev (build 13876, commit 6ea86e841)` | `C:/Users/kevin/ai_bench/staged-llamacpp-b13876` | `15b00f2b0347f214e76a8c1a22473e17cd41fe3684eb023b794f765dac2cac95` | `353828fdfd31f1b1f433ee1cbb8a604d232fc98f17a4aebee88a5280560f1c93` |

Source read at b13917's commit `0ef1b2fa3ecc28d46507f290e1ebeef3b2c6360a` (GitHub
tarball; b13876 is `6ea86e841...`, 20+ commits earlier on the same files).

- **Model:** `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`
  (ggml-org Qwen4-35B-A3B-GGUF Q4_K_M, 3 shards, 30.63 GiB; shard 1 10,948,032 B sha256
  `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c`, re-checked in this
  session and matching the b13915 record).
- **Prompt:** `results/b13915/raw/prompt30k.txt` (136,304 B, sha256
  `b3133558adcf777494ec5c1b91e13cee79fd3c88c6447ff4845124e47b460a19`, 30,001 tokens with
  BOS; every completing run reports `30000 tokens` prompt eval).
- **Host:** Windows 11 build 26300 x64, RTX 5070 12 GB (driver 617.24), CUDA 13.5 from
  the staged zips; WSL Ubuntu Stopped; one llama process at a time; Ollama resident and
  idle (pid 58384). Gates held throughout: 33.5-33.6 GiB physical free, 16.5-33.8 GiB
  commit free (recorded before each run in `readbacks.json`).

## Command

The recorded runs (all at `-lv 4`) are the same command, differing only in the binary
and `-lm dio` / `-lm mmap`:

```
<build>/bin/llama-completion.exe \
  -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
  -ngl 99 -cmoe --moe-cache-fit -c 32768 -fa on -f results/b13915/raw/prompt30k.txt \
  -n 8 --temp 0 -no-cnv -lv 4 --no-warmup --simple-io --no-display-prompt -lm <dio|mmap>
```

The fit line is identical in every recorded run and equal to the previous row's:
`same as: --moe-cache-mib 4352 --moe-cache-host-mib 0 --moe-cache-cpu-share 0.00 -lm dio
-t 24 -tb 24 -ub 2048` (with `-lm mmap` when mmap was passed). Passing `-lm dio`
explicitly fixed the load mode instead of letting the fit choose it (it chose dio).

## Runs (all 17 dio runs, all 4 mmap control runs, the 2 no-pinned runs)

`rc` is the signed Windows exit code (`-1073740791` = `0xC0000409`); `ob` is the last
`llama_context: ... output buffer size` line of the run (the main context; `-lv 4` does
not show the fit-pass contexts, see the DEBUG re-runs below).

| run | build | mode | rc | ob (MiB) | pp t/s | tg t/s | tg splits | init_dev lines | time |
|---|---|---|---:|---|---:|---:|---:|---|---|
| dio-b13917-1 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:04:00 |
| dio-b13917-2 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:04:29 |
| dio-b13917-3 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:04:44 |
| dio-b13917-4 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:04:58 |
| dio-b13876-1 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:05:12 |
| dio-b13876-2 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:05:27 |
| dio-b13876-3 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:05:41 |
| dio-b13876-4 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:05:55 |
| mmap-b13917-1 | b13917 | -lm mmap | 0 | CUDA_Host | 1602.69 | 28.89 | 42 | none | 10:06:23 |
| mmap-b13917-2 | b13917 | -lm mmap | 0 | CUDA_Host | 1899.75 | 29.06 | 42 | none | 10:06:46 |
| mmap-b13876-1 | b13876 | -lm mmap | 0 | CUDA_Host | 1805.29 | 29.73 | 42 | none | 10:07:10 |
| mmap-b13876-2 | b13876 | -lm mmap | 0 | CUDA_Host | 1860.45 | 30.96 | 42 | none | 10:07:33 |
| dio-b13917-5 | b13917 | -lm dio | **0** | **CUDA_Host** | 2985.66 | 51.54 | **2** | 40, 13 | 10:09:40 |
| nopin-b13917-1 | b13917 | -lm dio, `GGML_CUDA_NO_PINNED=1` | 0 | CPU | 2152.45 | 29.96 | 42 | none | 10:11:25 |
| nopin-b13917-2 | b13917 | -lm dio, `GGML_CUDA_NO_PINNED=1` | 0 | CPU | 2118.62 | 29.75 | 42 | none | 10:11:56 |
| dio-b13876-5 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:12:10 |
| dio-b13917-6 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:12:24 |
| dio-b13876-6 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:12:38 |
| dio-b13917-7 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:12:53 |
| dio-b13876-7 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:13:40 |
| dio-b13917-8 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:13:55 |
| dio-b13876-8 | b13876 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:14:09 |
| dio-b13917-9 | b13917 | -lm dio | -1073740791 | CPU | | | 42 | none | 10:14:23 |

Totals: **b13917 -lm dio: 8 crash, 1 complete (9 runs)**; **b13876 -lm dio: 8 crash,
0 complete (8 runs)**; **-lm mmap: 4/4 complete** (2 per build); **no-pinned: 2/2
complete with CPU output buffer**. Every crashing run has `output_buffer = CPU`, the
same four-line error block and `tg splits = 42`; the completing dio run has
`output_buffer = CUDA_Host`, `tg splits = 2`, `init_dev` 40 and 13 layers, and
`borrow_create: CUDA0: moved 13 layers`.

The crash error text (identical in every non-zero-rc run; verbatim from
`dio-b13917-1.err`):

```
CUDA error: shared object initialization failed
D:\a\llama.cpp\llama.cpp\ggml\src\ggml-cuda\ggml-cuda.cu:115: CUDA error
  current device: 0, in function launch_mul_mat_q_impl at D:\a\llama.cpp\llama.cpp\ggml\src\ggml-cuda\template-instances\../mmq.cuh:1026
  cudaFuncSetAttribute((mul_mat_q<type, J, fallback, prec_src1, has_fusion>), cudaFuncAttributeMaxDynamicSharedMemorySize, nbytes_shared)
```

## The DEBUG re-runs: what the pinned allocation actually returned

Three extra runs at `-lv 5` (same command plus `-lv 5`) on b13917, all recorded in
`readbacks.json` under `diagnostics.debug_runs` and the raw extracts:

| run | rc | ob | contexts with an output-buffer line | pinned failures | pp / tg t/s |
|---|---:|---|---:|---:|---|
| debug-b13917-dio | 0 | CUDA_Host | 8 (7 fit-pass + main) | 0 | 1351.66 / 36.98 |
| debug-b13917-dio-2 | 0 | CUDA_Host | 8 | 0 | 3301.08 / 52.09 |
| debug-b13917-dio-3 | -1073740791 | CPU | 8 (7 CUDA_Host + main CPU) | 9 | - |

Why -lv 4 hid the fit-pass contexts: `common_fit_log_scope` (`common/fit.cpp:35-49`)
demotes logs below its threshold (`GGML_LOG_LEVEL_ERROR` at `-lv 4`) to DEBUG, so the
fit-pass `llama_context: ... output buffer size` lines and any pinned-allocation
failures inside the fit pass appear only at `-lv 5`. (The DEBUG timing numbers are not
comparable with the -lv 4 numbers; `-lv 5` logging also slows load/prefill.)

In the crashing DEBUG run (`debug-b13917-dio-3`, full log
`results/dio-crash/raw/debug-b13917-dio-3.err.gz`), all seven fit-pass contexts
(no-alloc model, 0.00 MiB buffers) allocated the 0.95 MiB output buffer on `CUDA_Host`
successfully. Then the real model load hit the driver's pinned allocator:

```
0.04.074.208 D ggml_cuda_host_malloc: failed to allocate 4032.00 MiB of pinned memory: out of memory
0.04.074.542 D ggml_cuda_host_malloc: failed to allocate 1728.00 MiB of pinned memory: resource already mapped
0.04.075.676 D ggml_cuda_host_malloc: failed to allocate 64.00 MiB of pinned memory: resource already mapped
0.04.075.997 D ggml_cuda_host_malloc: failed to allocate 64.00 MiB of pinned memory: resource already mapped
0.04.076.010 D ggml_cuda_host_malloc: failed to allocate 64.00 MiB of pinned memory: resource already mapped
0.04.076.017 D ggml_cuda_host_malloc: failed to allocate 64.00 MiB of pinned memory: resource already mapped
0.12.943.860 D ggml_cuda_host_malloc: failed to allocate 0.95 MiB of pinned memory: resource already mapped
0.13.198.253 D ggml_cuda_host_malloc: failed to allocate 2.42 MiB of pinned memory: resource already mapped
0.13.204.142 D ggml_cuda_host_malloc: failed to allocate 128.99 MiB of pinned memory: resource already mapped
```

and the same run then shows, in order:

```
0.04.075.653 I load_tensors:    CUDA_Host model buffer size = 17795.31 MiB     (multi-buffer named by part 0; parts fell back)
0.12.943.924 I llama_context:        CPU  output buffer size =     0.95 MiB    (after the 0.95 MiB pinned failure)
(no "init_dev: 40 layers" line; borrow_create prints, then warmup "skipped: borrowed")
0.13.315.217 I sched_reserve: graph (pp bs=2048, tg bs=1): nodes = 5420 / 5621, splits = 122 / 42, input objects = 6 / 7
0.13.446.788 E CUDA error: shared object initialization failed
```

In the two completing DEBUG runs `ggml_cuda_host_malloc` never fails (`pinned_failure_lines`
empty); all 8 contexts (7 fit-pass + main) print `CUDA_Host output buffer size = 0.95
MiB`, the main context prints `init_dev: 40 layers` and `init_dev: 13 layers`, and the
tg graph is `splits = 122 / 2`.

So the sequence in a crashing run is: the **first** large pinned allocation
(`cudaMallocHost`, 4032.00 MiB, one of the <=4 GiB parts of the 17.8 GiB `-lm dio`
host weight buffer) fails with CUDA `out of memory`; from that point every later
`cudaMallocHost` in the process fails with CUDA `resource already mapped` (including
the 0.95 MiB output buffer and the CUDA `CUDA_Host` compute buffer at
`128.99 MiB`), each silently falling back to pageable CPU memory; the expert weights
in the fallen-back parts make `supports_in_graph()` false (no `init_dev` lines, tg
`splits = 42`, no borrowed-bank graph); then the first prompt kernel launch fails in
`cudaFuncSetAttribute` with `CUDA error: shared object initialization failed`
(exit code -1073740791 = 0xC0000409). The 0.95 MiB output-buffer line is simply the
user-visible INFO marker of the pinned-allocation failure state.

## Controls that decouple the crash from the output buffer and graph shape

- **`-lm mmap` (4 runs: 2 per build):** model experts live in `CPU_Mapped` buffers
  (no 17.8 GiB of `cudaMallocHost`), output buffer `CUDA_Host`, **no `init_dev` line,
  `tg splits = 42`** - the same graph shape as a crashing dio run - and all 4 complete
  rc 0 (pp 1602.69-1899.75 t/s, tg 28.89-30.96 t/s).
- **`GGML_CUDA_NO_PINNED=1` with `-lm dio` (2 runs on b13917):** forces
  `ggml_cuda_host_malloc()` to return null (`ggml-cuda.cu:172-174`), so every pinned
  allocation deterministically falls back: `load_tensors: CPU model buffer size =
  17795.31 MiB`, `CPU output buffer size = 0.95 MiB`, no `init_dev`, `tg splits = 42`.
  Both complete rc 0 (pp 2152.45 / 2118.62, tg 29.96 / 29.75).
- **Passing dio run `dio-b13917-5`:** same command as the crashing runs, `CUDA_Host`
  output buffer, `init_dev` 40 + 13, `tg splits = 2`, completed pp 2985.66 / tg 51.54.

Together: a CPU output buffer or `tg splits = 42` alone does not crash; the crash
appears only in the driver state where `cudaMallocHost` fails (`out of memory` then
`resource already mapped`), which is also what produces the CPU output buffer.

## b13917-specific or Windows driver state: the state flips between runs

Timeline within this session (all on the same machine, same model, same command shape):

- 10:02:57-10:04:00: dio-b13917-1 crash.
- 10:04:00-10:05:55: 4 b13917 dio crashes, 4 b13876 dio crashes (interleaved).
- 10:06:23-10:07:33: 4 mmap controls complete (`CUDA_Host`).
- 10:08:19: debug-b13917-dio (lv 5) completes (`CUDA_Host`).
- 10:09:40: dio-b13917-5 completes (`CUDA_Host`, pp 2985.66 / tg 51.54).
- 10:10:03: debug-b13917-dio-2 (lv 5) completes (`CUDA_Host`).
- 10:10:04-10:10:18: debug-b13917-dio-3 (lv 5) crashes (`CPU`, the pinned failure chain above).
- 10:11:25-10:11:56: both `GGML_CUDA_NO_PINNED=1` runs complete (`CPU`).
- 10:12:10-10:14:23: b13876 dio crashes (5, 6, 7, 8), b13917 dio crashes (6, 7, 8, 9).

Free physical was 33.51-33.63 GiB and commit free 16.51-33.85 GiB before both
crashing and completing runs (e.g. dio-b13917-5 completed at 33.60/16.62 GiB;
debug-b13917-dio-3 crashed at 33.57/30.83 GiB), so neither free physical nor free
commit separates the two outcomes or explains a `cudaMallocHost` "out of memory" on a
4 GiB request. What separates them is the driver's pinned allocation answer: succeed
(completing run, `CUDA_Host` output buffer), or fail `out of memory` on the first big
chunk and then `resource already mapped` on every later one (crashing run, `CPU`
output buffer).

**Not build-specific.** b13876 - the 2026-12-31 build, 20+ commits behind b13917 and
without its two new commits (`a63d4d3e82` #34914, `0ef1b2fa3e` #36372) - crashed
identically: 8/8 `-lm dio` runs, `CPU` output buffer, the same four-line CUDA error
block. The same b13876 binary completed the same command earlier the same morning
when pinned allocations succeeded (`results/b13915/raw/fit-30k-b13876-auto.err`: rc 0,
`CUDA_Host` output buffer, `init_dev` 40 + 13, `tg splits = 2`, pp 1319.80 / tg 49.00
t/s). b13917 itself completed once in this session (`dio-b13917-5`) and crashed 8/9.
Both builds therefore have both outcomes, decided by the pinned-allocation state of
the moment.

**Limitation.** Which system/driver condition flips `cudaMallocHost` from succeeding
to `out of memory` + `resource already mapped` between processes was not established;
it is not free physical memory or free commit as reported by `GlobalMemoryStatusEx`.
The error strings and the per-process persistence of `resource already mapped` point
at the CUDA/Windows driver's pinned-host path (a driver/runtime state, WDDM host
pinning), not at llama.cpp code or a build difference.

## Verdict

- **The CPU output buffer is the silent fallback of a failed `cudaMallocHost`**, not a
  b13917 decision: `output_reserve` asks for `CUDA_Host`,
  `ggml_backend_cuda_host_buffer_type_alloc_buffer` returns a pageable `CPU` buffer
  when `ggml_cuda_host_malloc()` (cudaMallocHost) fails, and the failure is logged only
  at DEBUG (`ggml_cuda_host_malloc: failed to allocate 0.95 MiB of pinned memory:
  resource already mapped`). The same fallback on the model's `CUDA_Host` parts is
  hidden by the multi-buffer's first-part name and disables the in-graph MoE lookup
  (`supports_in_graph`), giving `tg splits = 42` and no `init_dev` line.
- **The CUDA 804 crash is a Windows CUDA driver/runtime pinned-host state, not
  b13917-specific.** b13876 reproduces the CPU output buffer and the same
  `CUDA error: shared object initialization failed` at `cudaFuncSetAttribute` in
  8/8 -lm dio runs (and completed once earlier the same morning); b13917 completed
  once and crashed 8/9; the driver's pinned-allocator errors are `out of memory` then
  `resource already mapped` for the rest of the crashing process.
- **The CPU output buffer and `tg splits = 42` are symptoms, not the cause:**
  `GGML_CUDA_NO_PINNED=1` (CPU output buffer, splits 42) completes rc 0, and `-lm mmap`
  (splits 42, no init_dev) completes rc 0 on both builds.
- **Practical rule:** for this `--moe-cache-fit -cmoe -c 32768` 30K-prompt shape on
  this box, use `-lm mmap` (4/4 complete on both builds) or retry `-lm dio` when the
  driver state allows the 17.8 GiB of pinned host chunks (1/9 in the crash window,
  3/3 in the 10:08-10:10 window including the DEBUG runs). Do not read a `CPU output
  buffer` as a b13917 regression, and keep `-lv 5` in mind when a pinned failure needs
  its `ggml_cuda_host_malloc` reason.
