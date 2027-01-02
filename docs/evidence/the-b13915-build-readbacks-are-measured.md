# Evidence: b13915 readbacks measured on the Qwen4 Q4_K_M pack (built as b13917)

Date: 2027-01-02 (Windows local, UTC-8; commands run 09:29-09:44 local). Task:
`the-b13915-build-readbacks-are-measured`. Structured results:
`results/b13915/readbacks.json`. Raw logs: `results/b13915/raw/` (490 KB; the two
759 KB `-v` parser logs stand in `C:/Users/kevin/ai_bench/staged-llamacpp-b13917/bench-logs-b13917/`,
and the relevant lines are kept as `results/b13915/raw/tmpl-b13917.parser-extract.txt`
and `tmpl-b13876.parser-extract.txt`).

## Claim-time re-target: pooled b13915, measured on b13917

The row pooled **b13915** (the first tag carrying #36394 fused radix TOP_K) and the gate
accepts any build `N >= 13915`. The staging row
(`the-latest-llamacpp-tag-b13915-is-staged-with-checksum-verified-assets`) re-read the
release API at claim time (2027-01-02T15:30Z) and staged **b13917** instead:

- `b13917` published `2027-01-02T15:23:24Z`, 35 assets, target commit
  `0ef1b2fa3ecc28d46507f290e1ebeef3b2c6360a`
- GitHub compare `b13915...b13917`: `status=ahead, ahead_by=2, behind_by=0`
  (`a63d4d3e82` #34914, `0ef1b2fa3e` #36372) - b13915 plus two commits.

Staged at `C:/Users/kevin/ai_bench/staged-llamacpp-b13917/` (STAGE.json, both zips
verified against the GitHub asset digests, 56 files in `bin/`):

```
$ bin/llama-cli.exe --version
version: 1.3.0-dev (build 13917, commit 0ef1b2fa3)
```

Release assets: `llama-b13917-bin-win-cuda-13.5-x64.zip` sha256
`f4aeb55af4e3c9d22eab19b45cc3c03068a50e39a61e1a6d6c7ea8892c45f091` (231,858,124 B) and
`cudart-llama-bin-win-cuda-13.5-x64.zip` sha256
`c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba` (426,314,199 B),
both matching the recorded release digest.

### PR ancestry in b13917 (checked against the GitHub API)

| PR | state | merge commit | in b13917 |
|---|---|---|---|
| **#36394** cuda: fused single-block radix TOP_K kernel | merged 2027-01-02T08:17:51Z | `b65beb749ecc59eb38139a82c4c473dda7c01584` | **yes** (compare merge...0ef1b2fa3 ahead 13, behind 0) |
| **#36520** chat: pass add_generation_prompt to Jinja when false (fixes #36518) | merged 2027-01-01T21:15:30Z | `af9545a50850bd6ccde01ff25f4b419139dacd29` | **yes** (compare merge...0ef1b2fa3 ahead 22, behind 0) |
| **#36561** CUDA: count the scratch of the MUL_MAT_ID fallback in the compute buffer | **open PR, not merged** (`merged_at` null) | fix commit `7f29bfe2c1a5`, not in b13917 | **no** |
| **#36594** llama: fix the act type check with per-sequence KV streams (fixes #36589) | **open PR, not merged** | - | **no** |

## Model, gates, and workload placement

**Model (staged Qwen pack).** `D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf`
- ggml-org Qwen4-35B-A3B-GGUF Q4_K_M, 3 shards, 30.63 GiB (`qwen4exp 35B.A3B Q4_K - Medium`,
  55.52 B params). All three shards re-hashed in this session (`sha256sum`, 51 s; 2027-01-02)
and match the b13876/b13810 record:

| shard | bytes | sha256 |
|---|---:|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | 10,948,032 | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | 27,989,660,224 | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | 4,897,230,240 | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

**Gates (floors 9 GiB free physical, 8 GiB commit headroom), read from Windows:**

| point | free physical GiB | commit free GiB | GPU used MiB |
|---|---:|---:|---:|
| before the --temp 0 pair | 33.63 | 15.82 | 1,637 |
| before the 30K fit arms | 33.57 | 15.89 | 1,334 |
| after the 30K fit arms / probes | 33.57 | 15.89 | 1,334 |

Every arm ran serially, one llama process at a time (`llama-cli`, `llama-bench`,
`llama-completion`, `llama-server`); Ollama resident but idle (`ollama.exe` pid 58384),
no llama-server or Strata process, WSL Ubuntu **Stopped**.

## 1. #36394 - radix TOP_K readback: pp512 / tg128 pair and one --temp 0 repeat

Build (`build_number 13917`, `build_commit 0ef1b2fa3`, `repack true` in every llama-bench
JSON). Flags are the same as the b13876 row: `-ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512`.

```
$ llama-bench.exe -m D:/models/Qwen4-35B-A3B-Q4_K_M/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
    -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -p 512 -n 128 -r 3 -o json
```

One discarded warm-up (pp512 328.96 +/- 43.75, tg128 44.01 +/- 0.63, 22 s) preceded three
recorded invocations (19-20 s each); each invocation reports mean +/- sd over its `-r 3`
repetitions:

| invocation | pp512 t/s (mean +/- sd) | tg128 t/s (mean +/- sd) | wall s |
|---|---|---:|---:|
| 1 | 446.53 +/- 64.42 | 46.53 +/- 0.48 | 19 |
| 2 | 453.08 +/- 70.02 | 46.63 +/- 0.41 | 20 |
| 3 | 445.50 +/- 66.77 | 46.48 +/- 0.30 | 20 |
| **mean +/- sd over 3** | **448.37 +/- 4.18** | **46.55 +/- 0.08** | |

`n = 3` invocations (9 llama-bench repetitions per metric). The earlier b13876 row on the
same pack and flags read pp512 460.81 and tg128 48.03 - 2.7 % / 3.1 % higher - but that is a
different session and day, not a controlled A/B; noted for scale only, no build-to-build
claim is made here.

**One --temp 0 repeat (determinism).**

```
$ llama-cli.exe -m <pack> -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -c 4096 -n 64 \
    --temp 0 --top-k 40 --seed 1 --no-warmup -st --simple-io --no-display-prompt \
    -p "In one short paragraph, explain why the sky is blue."
```

Two runs (9 s, 8 s), rc 0 each. Default `top_k = 40` runs before the `temp = 0` greedy
sampler, so the CUDA TOP_K path is exercised on every step. The generated 343-byte text is
**byte-identical** across the two runs (sha256
`bb16c5519c07e2653b126db649a0c587dc5d7af60702c8ea9bf7a062c2b4033d`); the only stdout
difference is the trailing `[ Prompt: 18.9 t/s | Generation: 29.3 t/s ]` timing line.
`results/b13915/raw/temp0-run{A,B}.{out,core.txt,err}`.

## 2. #36504 / #36561 - --moe-cache-fit line vs explicit -ub on a ~30K prompt

#36561 (the PR that moves the MUL_MAT_ID fallback scratch into the result allocation, likely
fixing #36504) is **open and not in b13917**, so this is the pre-#36561 fit behaviour.
Instrument: `llama-completion.exe` (raw completion, takes the common args) with `-lv 4` for
the `common_moe_cache_fit:` / `sched_reserve:` INFO lines.

Prompt: `results/b13915/raw/prompt30k.txt` (136,304 B, sha256
`b3133558adcf777494ec5c1b91e13cee79fd3c88c6447ff4845124e47b460a19`), tokenized with
`llama-tokenize --ids` to 30,001 tokens including BOS; every run reports
`30000 tokens` prompt eval.

Common flags: `-ngl 99 -cmoe --moe-cache-fit -c 32768 -fa on -f prompt30k.txt -n 8 --temp 0
-no-cnv -lv 4 --no-warmup --simple-io --no-display-prompt`.

### The fit line (fit left to choose everything, `-ub` not given)

Printed at load on this 12,219 MiB RTX 5070 (11,035 MiB free at fit), 17,280 MiB of experts
in the CPU, 34,037 MiB of RAM available; identical on the short-prompt smoke and the 30K runs:

```
common_moe_cache_fit: MoE cache arguments, 17280 MiB of experts in the CPU:
common_moe_cache_fit:   experts in the CPU     : kept as given
common_moe_cache_fit:   --ubatch-size          : 2048 (2142 MiB of compute buffers on the devices, the cache keeps 2100 MiB of experts in them during generation)
common_moe_cache_fit:   --load-mode            : dio (17795 MiB of host weights in pinned memory, 33999 MiB of RAM available)
common_moe_cache_fit:   --moe-cache-cpu-share  : 0.00 (not measured on this machine)
common_moe_cache_fit:   --threads              : 24, batch 24 (not changed)
common_moe_cache_fit:   --moe-cache-mib        : 4352 (11035 free - 2581 model - 863 context - 2142 compute - 1024 margin - 72, at most the 17795 MiB of host weights)
common_moe_cache_fit:   --moe-cache-host-mib   : 0 (the host experts are in pinned memory)
common_moe_cache_fit: same as: --moe-cache-mib 4352 --moe-cache-host-mib 0 --moe-cache-cpu-share 0.00 -lm dio -t 24 -tb 24 -ub 2048
```

So on this card the b13917 fit picks **`-ub 2048`**, `--moe-cache-mib 4352`,
`--moe-cache-host-mib 0`, `--moe-cache-cpu-share 0.00`, `-lm dio`, `-t 24 -tb 24`, i.e. the
fit line is `--moe-cache-mib 4352 --moe-cache-host-mib 0 --moe-cache-cpu-share 0.00 -lm dio
-t 24 -tb 24 -ub 2048` (not the issue's 8 GB RTX 5060 `-ub 4096`; #36504's mechanism needs
#36561's scratch accounting, which this build does not carry).

### Fit line vs explicit -ub (the comparison)

| arm | explicit ub | fit kept ub | fit moe-cache-mib | compute buffer reported | load-mode chosen | 30K outcome |
|---|---:|---:|---:|---:|---|---|
| fit auto | (unset) | 2048 | 4352 | 2084.03 MiB | dio | 1 run rc 0: **prefill 1341.80 t/s, decode 47.72 t/s** (22,358 ms / 30,000 tok, wall 39 s); 2 reruns crashed (below) |
| fit auto, `-lm mmap` | (unset) | 2048 | 4352 | 2084.03 MiB | mmap | rc 0: **1492.87 t/s / 25.25 t/s** (20,096 ms, wall 30 s) |
| explicit `-ub 512 -b 2048` | 512 | 512 | 5974 | 521.00 MiB | dio | crashed x2; with `-lm mmap` rc 0: **765.44 t/s / 31.23 t/s** (39,193 ms, wall 49 s) |
| explicit `-ub 1024 -b 2048` | 1024 | 1024 | 5455 | 1042.00 MiB | dio | crashed |
| explicit `-ub 2048 -b 2048` | 2048 | 2048 | 4352 | 2084.03 MiB | dio | crashed |
| explicit `-ub 4096 -b 4096` | 4096 | 4096 | 2337 | 4329.50 MiB | dio | crashed |

The fit line scales as expected: `cache = 11035 - 2581 model - 863 context - compute(ub) -
1024 margin - 72`, and an explicit `-ub` is "kept as given" while the fit still derives the
rest. No `--moe-cache-fit` arm on this pack reached a CUDA OOM.

### The crashed dio runs (recorded, not hidden)

`llama -lm dio` runs: 2 completed (the first fit-auto run, and the b13876 control below),
**7 crashed**. Every crash dies at the first prompt kernel launch, 13-17 s in, rc
-1073740791 (`0xC0000409`):

```
E CUDA error: shared object initialization failed
E   current device: 0, in function launch_mul_mat_q_impl at D:\a\llama.cpp\llama.cpp\ggml\src\ggml-cuda\template-instances\../mmq.cuh:1026
E   cudaFuncSetAttribute((mul_mat_q<type, J, fallback, prec_src1, has_fusion>), cudaFuncAttributeMaxDynamicSharedMemorySize, nbytes_shared)
D:\a\llama.cpp\llama.cpp\ggml\src\ggml-cuda\ggml-cuda.cu:115: CUDA error
```

Observed correlate (from the logs, not a proven cause): every run that completed placed the
context output buffer on `CUDA_Host` (`llama_context: CUDA_Host output buffer size = 0.95
MiB`) and printed the borrowed-bank `init_dev: 13 layers` / `tg splits = 2` graph, while every
crashing dio run placed it on `CPU` (`llama_context: CPU output buffer size = 0.95 MiB`,
`tg splits = 42`, no borrowed-bank `init_dev` line) even though the fit line and VRAM figures
(`11035 free`) were identical. Controls: the same auto-fit command on the **b13876** binary
(staged 2026-12-31) completed the 30K prompt (rc 0, wall 38 s, prefill 1319.80 t/s, decode
49.00 t/s, identical fit line, `CUDA_Host` output buffer); both `-lm mmap` runs completed.
The error string matches the known intermittent Windows CUDA `shared object initialization
failed` at `cudaFuncSetAttribute` (closed-stale #28112 on sm_121; open #35599 on sm_120
fattn); whether it is b13917-specific or environment/driver state was not established in
this row.

## 3. #36520 - chat template generation_prompt_default regression

#36520 passes `add_generation_prompt` to Jinja unconditionally (`inp["add_generation_prompt"]
= inputs.add_generation_prompt`), fixing #36518: a template that guards its assistant suffix
with `add_generation_prompt is undefined or add_generation_prompt` made both extraction
renders (false and true) emit the suffix, so the extracted generation prompt was empty.

Template (`results/b13915/raw/test-template-undefined-default.jinja`):

```jinja
{%- for message in messages -%}
<|{{ message['role'] }}|>{{ message['content'] }}<|end|>
{%- endfor -%}
{%- if add_generation_prompt is undefined or add_generation_prompt -%}
<|assistant|>
{%- endif -%}
```

Command (run on b13917 and, as the before-arm, on b13876, which is 19 commits behind the
#36520 merge `af9545a508`):

```
$ llama-cli.exe -m <pack> -ngl 99 -ncmoe 40 -fa on -t 16 -b 2048 -ub 512 -c 4096 -n 8 \
    --temp 0 --top-k 40 --seed 1 --no-warmup -st -p hello --jinja \
    --chat-template-file results/b13915/raw/test-template-undefined-default.jinja \
    -v --simple-io --no-display-prompt
```

The differential autoparser logs the extracted prompt (`common_chat_templates_apply_jinja:
generated parser: ... parser generation prompt: <value>`) in all 4 parser builds per run:

| build | parser generation prompt | autoparser builds | verdict |
|---|---|---|---|
| **b13917** (after #36520) | **`<|assistant|>`** | 4/4 non-empty | fixed |
| b13876 (before #36520) | *(empty)* | 4/4 empty | bug present |

Extracts: `results/b13915/raw/tmpl-b13917.parser-extract.txt` (`46: parser generation prompt:
<|assistant|>`), `tmpl-b13876.parser-extract.txt` (`46: parser generation prompt: `). Both
runs exited 0 and generated the same 8-token reply; the difference is the extracted parser
generation prompt, i.e. the `generation_prompt_default` regression is fixed in b13917.

## 4. #36589 / #36594 caution - --act-type bf16 with -np > 1 --no-kv-unified

#36589 (first bad #33975): `--act-type bf16` aborts at context creation with `-np > 1
--no-kv-unified`; #36594 is the open fix PR and is not in b13917. Reproduced on the staged
Qwen4 pack and b13917 (aborts in 1 s, rc -1073740791):

```
$ llama-server.exe -m <pack> -ngl 99 -ncmoe 40 --no-warmup -c 3072 -np 3 --no-kv-unified \
    --act-type bf16 --host 127.0.0.1 --port 18099 -lv 4
D:/a/llama.cpp/llama.cpp/src/models/qwen4exp.cpp:1344: GGML_ASSERT(sel->ne[0] == k->ne[2] && sel->ne[1] % n_stream == 0) failed
```

Control with `-np 2`: no abort - `resolve_act_type: act_type = bf16`, model loaded and
listening on 127.0.0.1:18099 (stopped by our 150 s timeout, rc 124, no request sent), because
the one-sequence check graph splits 512 tokens into `n_stream = 2` streams and 512 % 2 == 0
(512 % 3 != 0; matches #36589 noting `-c 4096 -np 4` works).

**Rule recorded:** keep `--act-type bf16` out of any `-np > 1 --no-kv-unified` arm on b13917;
use unified KV, `-np 1`, or a `-np` that divides 512.

## Verdict

- **Build:** b13915 was pooled; claim-time staging and this row measured **b13917**
  (`0ef1b2fa3ecc28d46507f290e1ebeef3b2c6360a`, build 13917, = b13915 + 2 commits); the gate
  accepts build >= 13915.
- **#36394 radix TOP_K readback:** builds and runs on the Qwen4 Q4_K_M pack; llama-bench
  pp512 **448.37 +/- 4.18 t/s**, tg128 **46.55 +/- 0.08 t/s** (n = 3 invocations, -r 3, same
  flags as the b13876 row); `--temp 0` generation is byte-identical across 2 runs (343 B,
  sha256 `bb16c551...`).
- **#36504 / #36561:** b13917 does not contain #36561 (open). The fit line on this (not the
  issue's 8 GB) card picks `-ub 2048`, `--moe-cache-mib 4352`, `-lm dio`
  (`--moe-cache-mib 4352 --moe-cache-host-mib 0 --moe-cache-cpu-share 0.00 -lm dio -t 24
  -tb 24 -ub 2048`); explicit `-ub 512/1024/2048/4096` are kept and re-derive the cache
  (5974/5455/4352/2337 MiB). No OOM on the ~30K prompt in any arm that launched; 7 of 9
  `-lm dio` runs died with the known intermittent CUDA 804 at `cudaFuncSetAttribute`
  (b13876 completed the same command; both `-lm mmap` arms completed: fit auto 1492.87 t/s
  prefill / 25.25 decode, ub 512 765.44 / 31.23).
- **#36520:** fixed - the template's extracted generation prompt is `<|assistant|>` on
  b13917 vs empty on b13876.
- **#36589 / #36594 caution holds:** `--act-type bf16` with `-np 3 --no-kv-unified` aborts in
  1 s (`GGML_ASSERT ... qwen4exp.cpp:1344`); `-np 2` and unified KV are unaffected.

## Checks run after the last edit

```
$ python tools/gate-b13915-results.py
gate: OK - b13915 readbacks recorded
$ python tools/check-docs.py --root .
check-docs: ok
```
