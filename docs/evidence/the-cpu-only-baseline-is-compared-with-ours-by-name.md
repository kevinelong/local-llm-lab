# the-cpu-only-baseline-is-compared-with-ours-by-name

Row: `the-cpu-only-baseline-is-compared-with-ours-by-name` (origin market, 2026-12-10 Watch Later sweep). Reading only -
no new run. Every number on the claimed side is the video's; every number on ours is from
`docs/evidence/a-35b-moe-on-this-card-is-measured.md` (the 2026-12-05 run) or the 2026-10-19 thread ladder quoted there.

## The claim

*Qwen 4 Without a GPU: 35B at 19 Tokens/s on a $16 Xeon* - `Uzqa1tA9m38`
(https://www.youtube.com/watch?v=Uzqa1tA9m38): a **19 tok/s** decode, a **36 GB** model file, **48 GB RAM minimum / 64 GB**
comfortable, a 16-core Xeon, and "30 % faster on the same processor" for one option over another (the transcript does not
say which option).

## Our numbers, by name

| ours | pack | size / quant | substrate | decode |
|---|---|---|---|---|
| Qwen4-35B-A3B **UD-IQ2_XXS** - the same model family | `unsloth/Qwen4-35B-A3B-GGUF` @ `85a51187`, sha256-verified both shards | **21.78 GiB**, 2.06 bpw | **CPU only, no GPU** | **21.31 tok/s** |
| Qwen3-Coder-30B-A3B **IQ4_XS** - the IQ4-class CPU entry | Coder pack | 15.24 GiB | CPU only | **31.33 ± 0.04 tok/s** (pp 143.14) |
| the thread ladder | same CPU-MoE workload, 256-token decode | - | 8 / 16 / 24 threads | 30.4 / **32.3** / 29.5 tok/s |

## The comparison, and why it is not an engine comparison

| | theirs | ours (same family) |
|---|---|---|
| model | Qwen4-35B-A3B | Qwen4-35B-A3B |
| file | **36 GB** | **21.78 GiB** (2.06 bpw) |
| RAM needed | 48 GB min / 64 GB | 32 GB box, pack mmapped |
| threads | 16-core Xeon | 24-core, `-t 16` (our ladder's peak) |
| decode | **19 tok/s** | **21.31 tok/s** |

**+12 % with ~1.65× fewer bytes.** That difference is the quantisation, not the engine: our pack is 2.06 bpw against their
IQ4-ish 36 GB file, so a smaller model is expected to outrun a larger one on the same class of CPU. **The two numbers are
not comparable as an engine claim**, and this row exists so they are never quoted side by side without that sentence.

The fair IQ4-class CPU number we own is the **31.33 tok/s** Coder-30B-A3B IQ4_XS - a *different model* (30B against 35B), so it
is a ballpark for "an IQ4-class CPU decode on this box", not a like-for-like against their 19.

**Our 32.3 tok/s** from the thread ladder is a *thread-scaling* measurement of a CPU-MoE workload, not of this pack; it is
named here because it is the number that gets quoted as "our CPU baseline" and it must carry its substrate with it.

## What a like-for-like would take

Their exact 36 GB pack, on this box's CPU, at `-t 16`, measured with `llama-bench -p 0 -n 128`. Not run: the pack is not
here and a 36 GB download does not fit the current `D:` headroom (36 GB free) without a eviction decision, and the same
build/pack blockers are recorded in `the-loop-file-shape-is-measured-not-assumed`. Until then the row's sentence is the
deliverable: **19 tok/s (36 GB, Xeon) against 21.31 tok/s (21.78 GiB IQ2_XXS, this box) is a quantisation difference, not
an engine difference.**
