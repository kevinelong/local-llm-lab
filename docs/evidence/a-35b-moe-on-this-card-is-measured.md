# A Qwen 4 35B-A3B pack on this 12 GB card, measured with the same instrument as Bonsai and gpt-oss
(a-35b-moe-on-this-card-is-measured, 2026-12-05)

Row 2 of `docs/MARKET-SWEEP-2026-12-05.md`. Two videos, both 2026-12-05, both about a **35B-A3B on a 16 GB card** - one step
above ours. Our placement table had Bonsai 27B (**64.80** tok/s), gpt-oss hybrid (**20.07**), Coder IQ4 on CPU (**31.33**)
and no Qwen-4-class entry. This is that entry, measured with the same binary, the same threads and the same two lines.

## Verdict, first

| row | pack | placement | tg128 (tok/s) | pp512 (tok/s) |
|---|---|---|---|---|
| **Qwen4-35B-A3B UD-IQ2_XXS (this row)** | 21.78 GiB, 2.06 bpw | `-ngl 99 -ncmoe 0` | **126.04** (126.04-126.67, n=14) | **2,466** median (2,455-2,500 in 12 of 14; two at 3,794 / 3,864) |
| Ternary Bonsai 2.5 27B Q2_0 | 7.14 GiB | `-ngl 99` (all on card) | 64.80 ± 0.23 | 1594.60 ± 6.69 |
| gpt-oss "hybrid" (the row's other target) | - | - | 20.07 | - |
| Qwen3-Coder-30B-A3B IQ4_XS | 15.24 GiB | CPU only | 31.33 ± 0.04 | 143.14 ± 5.70 |

**It beats both targets, and it is the fastest pack measured on this box so far**: **1.95x** Bonsai's decode and **1.55x** its
prefill at the median (2.42x on the two unexplained fast prefill readings), **6.3x** the gpt-oss hybrid figure, and **4.0x**
the Coder MoE on CPU - on a pack **2.9x Bonsai's size**, 21.78 GiB against 7.14, of which **10.73 GiB (the Engram table)
stays in host RAM** and never enters the card.

Caveat on the second target, stated because the acceptance names it: **`20.07` has no measured row behind it in this
repository.** `grep -rn "20\.07"` finds it only in the row's own note/acceptance and in this file's source sweep - the recorded
gpt-oss numbers here are **7.1 tok/s cold** (llama-cli, 120b MXFP4, CPU, 2026-12-04, `CONTINUE-HERE.md`) and **12-15 tok/s**
warm through `llama-server`. The comparison below is against the row's stated 20.07; the honest bracket is that the measured
gpt-oss rows on this box are 7.1 and 12-15, and 126 beats all three.

## The pack

`D:/models/qwen4-35b-a3b/`, from `unsloth/Qwen4-35B-A3B-GGUF` at revision **`85a51187d937d87d799be9a10fa30732ee31432c`**
(`lastModified 2026-12-04T05:25:36Z`, apache-2.0, ungated), quant **UD-IQ2_XXS**:

| file | bytes | sha256 | checked |
|---|---|---|---|
| `Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf` | 11,876,524,128 | `514843cfeff9b3d621db01b91ede4607b8796b2a3ad84a22120914bbc1cfa295` | **match** |
| `Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf` | 11,520,258,240 | `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4` | **match** |

Downloaded in 24 range-parallel chunks per shard (~70 MB/s aggregate; a single stream measured **1.56 MB/s**, 45x slower -
the reason two attempts at 4 and 16 connections came before the full fetch).

Header, read from the first shard with `gguf_tensors.py`'s reader (no weights touched):

```
general.architecture = qwen4exp          general.file_type = 19 (IQ2_XXS)
general.name         = Qwen4-35B-A3B     qwen4exp.block_count = 41
qwen4exp.context_length = 1048576        qwen4exp.embedding_length = 2048
qwen4exp.expert_count = 256              qwen4exp.expert_used_count = 8
qwen4exp.expert_feed_forward_length = 512
qwen4exp.attention.head_count = 16       qwen4exp.attention.head_count_kv = 2
qwen4exp.embedding_length_per_layer_input = 128
split.no = 0  split.count = 2  split.tensors.count = 912
```

**The architecture is `qwen4exp` - the same graph string as Qwen3.8-Flash-Next**, which is why this pack loads in a stock
build with no fork, and why the preflight needed no `-SupportedArch` escape. Expert types are mixed by design: `ffn_up_exps`
IQ2_XXS x24 / IQ2_XS x8 / IQ2_S x8 / Q4_K x1, `ffn_down_exps` IQ2_XS x24 / IQ2_S x8 / IQ3_XXS x8 / Q4_K x1 - 41 expert layers.

## Preflight (the acceptance's first clause)

```
$ powershell -NoProfile -File C:/Users/kevin/model-pack-safety/scripts/check-packs.ps1 -Path D:/models/qwen4-35b-a3b
PASS Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf tensor-end=11876524128 file-size=11876524128 padding=0 template-sha256=50383841da44f207c2963a785171af043576cd160e905140878537cf72dd4e78
PASS Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf tensor-end=11520258240 file-size=11520258240 padding=0 template-sha256=none warning=no-chat-template
SUMMARY packs=2 passed=2 refused=0 warnings=1 | warnings: Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf (no-chat-template)
exit=0
```

The single warning is the tool working as documented, not a gap in the read: **shard 2 is not a loadable pack on its own**, so
it carries no chat template, and the checker names that rather than calling it clean.

## Engine and gates

- Runtime **`llama.cpp 1.1.1-dev, build 12994, commit c3e91d61a`**, Clang 22.1.8 Windows x86_64, CUDA backend
  `ggml-cuda.dll` with `cudart64_13.dll` alongside (`llama-bench --list-devices` -> `CUDA0: NVIDIA GeForce RTX 5070
  (12199 MiB, 11035 MiB free)`). The same binary as the Bonsai row, so no build variable between the two.
- Gates before the first load: **free physical 37.58 GiB** (floor 9), **commit free 36.20 GiB of a 78.96 GiB limit** (floor 8),
  GPU **11,035 MiB free** of 12,199, driver 617.24. No other inference workload resident; gates re-read before the interleaved
  run (40.0 GiB free).
- Every bench cell declares `-t 16 -fa on`, `-p 512 -n 128`, `-r 3` unless stated; the backend column reads **CUDA** in every
  row, not `-ngl`'s intent.

## The measurement (the acceptance's second clause)

`llama-bench -m <shard 1> -ngl 99 -ncmoe N -t 16 -fa on`, one cell per process, **interleaved** (0, 32, 2, 40, 8, 24, 1, 16),
free physical 40.0 GiB before every cell. Peak VRAM sampled at 0.5 s from `nvidia-smi` during an r=2 run of the same cell.

| `-ncmoe` | MoE layers on CPU | pp512 (tok/s) | tg128 (tok/s) | peak VRAM (MiB) | free VRAM (MiB) |
|---|---|---|---|---|---|
| **0** | 0 | **2,466 median** (see below) | **126.04 ± 0.96** | 11,780 | 419 |
| 1 | 1 | 2996.62 ± 128.16 | 123.09 ± 0.85 | 11,754 | 445 |
| 2 | 2 | 3078.82 ± 153.26 | 119.82 ± 0.91 | 11,760 | 439 |
| 8 | 8 | 1951.74 ± 149.30 | 103.01 ± 1.03 | 10,290 | 1,909 |
| 16 | 16 | 1415.77 ± 109.41 | 85.94 ± 0.28 | 8,884 | 3,315 |
| 24 | 24 | 1182.68 ± 132.73 | 74.08 ± 0.72 | - | - |
| 32 | 32 | 961.03 ± 124.12 | 63.22 ± 0.46 | - | - |
| 40 | all 41 | 803.73 ± 99.87 | 56.51 ± 0.68 | 3,311 | 8,888 |
| - | CPU only (`-ngl 0`) | 626.06 ± 51.44 | 21.31 ± 0.56 | 0 | 12,199 |

**Decode is monotone in GPU-resident experts with no knee below the top**: every layer moved to the CPU costs ~1.7 tok/s of
decode, full offload (ncmoe 0) is the best cell, and the trend is reproducible - the cells re-measured after the first pass
(1: 3,017.87 / 122.91; 2: 3,142.03 / 120.02; 8: 2,020.84 / 101.98; 16: 1,471.23 / 86.21 and 1,459.09 / 85.16; 40: 811.05 /
54.28 and 814.47 / 55.94) land within 3 % of the table. Repeat runs of the three top cells:

| cell | tg128 across runs |
|---|---|
| ncmoe 0 | 126.32 ± 0.84 (r3) · 126.04 ± 0.96 (r3) · 126.16 ± 0.91 (r2, VRAM sampling) · 126.04-126.67 in 14 runs |
| ncmoe 1 | 122.90 ± 0.69 · 123.42 ± 0.82 · 123.09 ± 0.85 · 122.91 ± 0.91 |
| ncmoe 2 | 119.49 ± 0.64 · 119.07 ± 0.88 (r5) · 119.82 ± 0.91 · 119.68 ± 0.84 · 120.02 ± 0.88 |

**Prefill is the one column that does not behave, and it fails at ncmoe 0 only.** That cell was measured **14 times**: twelve
read **2,455.46-2,500.49** (median 2,465.31) and two read **3,794.51** and **3,864.14**. Decode in those same 14 runs never
left 126.04-126.67. Three explanations were tested and refuted: priming the OS page cache with a full read of both shards
(3.9 s, ~6 GB/s) then re-benching gave 2,476.44; repetition count does not matter (r=2 2,498.03, r=3 2,461.72, r=5 in the
steady band); and it is not clock ramp - back-to-back runs read 2,479.58, 2,461.95, 2,455.46 with the card at 2,865 MHz,
36-47 W, 38 °C. **So the quotable prefill figure is 2,466 (median), the two ~3,800 readings are unexplained and recorded as
outliers rather than averaged in**, and the prefill *ordering* at the top of the ladder is the opposite of the decode one:
ncmoe 1 and 2 prefilled at ~3,018 and ~3,142 in the same session where ncmoe 0 sat at 2,466 - the fastest decode cell is not
the fastest prefill cell.

## What actually sits where (declared, not guessed)

`llama-bench -v -ngl 99 -ncmoe 2` prints the placement, and it is the reason a 21.78 GiB pack decodes at 126 tok/s on 12 GB:

```
create_tensor: loading tensor per_layer_token_embd.weight
add: tensor per_layer_token_embd.weight (size = 10986 MiB) lazy read enabled
load_tensors: enabling prefetch for 'per_layer_token_embd.weight'
load_tensors:   CPU_Mapped model buffer size =   272.81 MiB
load_tensors:        CUDA0 model buffer size = 10166.81 MiB
load_tensors:   CPU_Mapped model buffer size = 10986.57 MiB
llama_kv_cache:      CUDA0 KV buffer size =     5.00 MiB
llama_kv_cache:      CUDA0 KV buffer size =     1.25 MiB
sched_reserve:      CUDA0 compute buffer size =   129.90 MiB   (pp512: 511.82 MiB)
```

- **The Engram / per-layer-input table (10,986 MiB) is host-resident (`CPU_Mapped`, lazy read, prefetch on)** and the loader
  puts it there itself; `-ngl 99` does not move it to the card. That is the whole reason the pack fits: the backbone
  (10,167 MiB at ncmoe 2, 10,579 MiB at ncmoe 0) is what must fit in VRAM.
- **KV is 6.25 MiB at 4K** - the 30 linear-attention layers of this architecture mean the cache is not the pressure here,
  which is why a 1M-context pack can run on 12 GB at all.
- Total params as the bench counts them: **56.38 B** - the 35B backbone plus the ~20.5B Engram table.

## The artifact this run caught, and the rule it earns

The first ladder ran the eight cells **sequentially, ending at `-ncmoe 0`**. That last cell read **pp512 96.71 ± 1.00 /
tg128 10.33 ± 0.01** - an 11.9x decode collapse and a 40x prefill collapse, with an extremely tight spread, i.e. exactly the
shape of a real engine cliff. A standalone repeat of the same cell read **126.32 ± 0.84 / 2466.06 ± 109.82**, and three
independent later runs agreed. **The 10.33 was the state of the machine, not the configuration**: the cell that runs last in a
long sequence of 20 GB loads is not the cell that runs first, which is this lab's own 2026-10-20 lesson ("a rate inherits the
machine's prior workload") arriving in a bench instrument. Consequences written into the tables above: cells are interleaved,
each in its own process, and the first and last cell of any ladder are re-run standalone before a number is quoted.

**What carries no cliff, measured the same way:** the earlier sequential ladder's other seven cells agree with the interleaved
run within 3 % (40: 830.01 vs 803.73; 32: 988.01 vs 961.03; 24: 1202.79 vs 1182.68; 16: 1471.05 vs 1415.77; 8: 2019.58 vs
1951.74), so the contamination hit the last cell only. Recorded because it separates "the ladder is right" from "the last
cell is wrong", and only repeats could tell them apart.

## Does it answer, or just decode? (the garbage-load guard)

The Bonsai row's lesson was a pack that loads cleanly and answers nonsense. At the headline cell:

```
$ llama-cli -m <shard 1> -ngl 99 -ncmoe 0 -t 16 -fa on -c 4096 -n 160 --temp 0 -st -p "Write one sentence about the sea."
[Start thinking]
The user wants one sentence about the sea. Simple creative request. Let me write something evocative, not overwrought.
...
"The sea keeps its own time, patient and indifferent, rising and falling to a rhythm older than any name given to it."
[ Prompt: 95.0 t/s | Generation: 117.9 t/s ]
```

Coherent, on-instruction, and the template's thinking block is visible (this pack's chat template emits `[Start thinking]`;
the `enable_thinking: false` fix recorded for Bonsai applies to this family too and was **not** used here, so a harness test
must set it).

## Readings

- **A 21.78 GiB 2-bit MoE decodes at 126 tok/s on this card**, because only 10.6 GiB of it is asked to live in VRAM. That
  replaces the old "a 35B needs 16 GB" framing: on 12 GB the constraint is the *host-resident Engram*, not the backbone.
- **Placement, not quantisation, is the lever at this size**: the same bytes go from 21.31 (CPU) to 56.51 (all MoE on CPU) to
  126.04 (all MoE on GPU). A `-ncmoe` left at a "safe" value on a card this size costs half the speed.
- **The cost of the top cell is VRAM headroom, not throughput**: 419 MiB free at peak, under this lab's 0.5 GiB free-VRAM
  floor, on every cell from ncmoe 2 up. `-ncmoe 16` is the cheapest cell that clears the floor (3,315 MiB free) and still
  reads **84.61** - 1.31x Bonsai, and above both targets. A long agent session on this box should start at 16, not at 0.
- **For agent work the best cell is not the fastest-decode cell**: ncmoe 0 decodes 126.04 but prefilled at 2,466, while
  ncmoe 1/2 prefilled at ~3,018/~3,142 (both ~22 % better) at 122.91/120.02 decode - a turn that reads a prompt pays that
  difference back immediately. ncmoe 1 also leaves 445 MiB vs 419, so the trade costs nothing else.
- **The other side of that sentence, stated rather than buried**: with no GPU at all this pack reads **21.31** tok/s, i.e.
  **0.68x the Coder-30B-A3B IQ4_XS on the same CPU path** (31.33). The Qwen4 pack is the fastest thing on this box only while
  the card has 8+ GiB to spare for its backbone; it is not a CPU fallback.
- **The 15-16 GB-card videos' premise is confirmed from one step below**: the class runs here, at a number the 16 GB card
  would not improve much on. The 2026-12-04 third-party row for the same family on an 8 GB / 14 GiB box was **37.23 tok/s**
  with experts forced to CPU; our 126 comes from 63.5 GiB of host RAM holding the Engram table and 10.6 GiB of VRAM holding
  the backbone.

## NOT established here, on purpose

- **Quality.** This row is a speed row, measured the way Bonsai and gpt-oss were. A 2.06 bpw Qwen4 is the pack the
  2026-12-04 sweep flagged as risky ("Qwen4 35B-A3B is difficult to quantize... much higher KLD at the same BPW"), and nothing
  here tests that. The facts/paper instrument and the KLD harness are both available; a row has been filed for it.
- **gpt-oss `20.07`'s provenance** (above). If that number matters to a reader, it needs its own measured cell.
- **Why `-ncmoe 0` prefill sometimes reads 3,800.** Two of fourteen runs, with decode unchanged and three plausible causes
  refuted. A post-hoc explanation is not one; the outlier is recorded and the median is quoted.
- **The Engram table's per-token cost.** It is 10.73 GiB in host RAM and the decode numbers already contain its price; a
  separate A/B of `--no-engram`-style placement was not run because the loader offers no switch that keeps it off.
- **Long context.** Every cell here is at llama-bench's small context (KV 6.25 MiB). At 65K the cache is still tiny on this
  architecture, but that is an inference from the 6.25 MiB at 4K, not a measurement.

## Artifacts

- Packs: `D:/models/qwen4-35b-a3b/` (both shards + sha256 above).
- Bench logs and llama-cli transcripts: `C:/Users/kevin/AppData/Local/Temp/omp-scratch/`
  (`bench-vram-*.log`, `cli-n0.log`, `cli-n1.log`, `cli-n2.log`, `cli-n4.log`, `cli-n8.log`, `q4-gates.ps1`, `dlchunks.sh`).
  Scratch, not committed - the numbers they produced are the tables above.
- Engine: `C:/Users/kevin/AppData/Local/Temp/omp-scratch/b12994cuda/` (build 12994, commit c3e91d61a).
