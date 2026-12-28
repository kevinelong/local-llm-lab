# Evidence: disk-streamed-moe-rss-and-recall-probe

Date: 2026-12-28. Row: `docs/rows/disk-streamed-moe-rss-and-recall-probe.json`.
Measured on the RTX 5070 12 GB / Core Ultra 9 285 / 63.46 GiB RAM / Windows 10.0.26300 box.

## The claim and the row

Source: `photos-posts/057.md` (Instagram reel `rupanayism`: "run an 80B model in 4.3 GB of RAM" -
expert weights stream off disk, Qwen3-Next-80B 4-bit at 4.3 GB RAM + 42 GB disk, 35B on an
iPhone 17 at about 1 tok/s, only about 3B params fire per token, "writes big, recalls small").

The row asked for one 35B-A3B Q4_K pack already held, one run with mmap and one with
`--no-mmap`, recording peak RSS, bytes read, decode tok/s and a 32K+ needle-in-haystack recall
probe, one inference workload at a time, gates unchanged, no download unless needed and
free-space checked on D:.

## Pack, build, flags

| field | value |
|---|---|
| pack | `ggml-org/Qwen3.6-35B-A3B-GGUF` `Q4_K_M`, revision `baec3ebee244827cda0f4557eafa8b28f7545fa6`, arch `qwen35moe` |
| file | `D:/ai_bench-models/Qwen3.6-35B-A3B-Q4_K_M.gguf`, 20,419,565,568 B (19.02 GiB) |
| sha256 | `671e47e0ec53c665d048b98c3ecbfd5236b5ca9c3e02ed19fc8f81f7b85140c7` (matches `qwen36-35b-staging-plan.json`) |
| build | llama.cpp `b13515`, `1.2.0-dev (build 13515, commit 3e3b48794)` |
| binary | `C:/Users/kevin/ai_bench/staged-llamacpp-b13515/bin/llama-server.exe` |
| build asset | `llama-b13515-bin-win-cuda-13.5-x64.zip`, 240,402,271 B, sha256 `ccd0f296f0d44c6ce1b26598066762de0e42276328cac14fe08d4ec22fed752a` (matches release) |
| common flags | `-m D:/ai_bench-models/Qwen3.6-35B-A3B-Q4_K_M.gguf --host 127.0.0.1 --port 18080 --alias moe-rss -c 32768 -np 1 -ngl 99 --cpu-moe -fa on -t 16 -b 2048 -ub 512 --jinja` |
| arm `mmap` | `--load-mode mmap` |
| arm `no_mmap` | `--load-mode none` |
| request settings | `temperature 0`, `seed 0`, `chat_template_kwargs: {"enable_thinking": false}` |

Why this pack and not Qwen4-35B-A3B: the Qwen4 `Q4_K_M` pack already held (`D:/models/Qwen4-35B-A3B-Q4_K_M`,
30.63 GiB, 3 shards) cannot run the resident (`--no-mmap`) arm on this box - the whole file must
be resident and 30.63 GiB exceeds the 30.7 GiB free physical / 20 GiB free commit measured before
the run. The Qwen3.6 35B-A3B Q4_K_M pack is the held equivalent that fits. No download was made.

Why `--load-mode none` for the no-mmap arm: this build rejects `--no-mmap`
(`llama-server.exe --no-mmap --version` -> `error: invalid argument: --no-mmap`). The build's
loader itself prints the equivalent warning under the mmap arm:
`tensor overrides to CPU are used with mmap enabled - consider using --load-mode none for better
performance`. In this build `--load-mode none` is the resident (non-mmap) load path.

## Results

Both arms: single llama-server process, one run each, same pack, same flags except the load mode,
same 31,925-token needle prompt (32K context).

| metric | mmap | no_mmap (`--load-mode none`) |
|---|---:|---:|
| peak RSS (peak working set) | **19,824.4 MiB** | **18,722.5 MiB** |
| peak private commit | 5,075.3 MiB | 22,625.8 MiB |
| load ready time | 7.87 s | 16.02 s |
| RSS at ready / after decode / after needle | 4,427.0 / 12,573.4 / 19,824.4 MiB | 18,242.2 / 18,644.8 / 18,722.5 MiB |
| bytes read (reported `bytes_read`) | **20,408,633,344 B** | **20,440,924,698 B** |
| D: physical-disk read delta | 20,408,633,344 B | 18,933,653,504 B |
| process IO read bytes | 32,291,767 B | 20,440,924,698 B |
| disk read delta already at ready | 20,408,633,344 B | 18,933,653,504 B |
| decode tok/s, median of 3 | **50.26** | **53.66** |
| decode runs (tok/s) | 40.54 / 50.55 / 50.26 | 52.54 / 53.66 / 53.72 |
| 32K needle recall | **1.0** (answer `CEDAR-ORBIT-7391`) | **1.0** (answer `CEDAR-ORBIT-7391`) |
| needle prefill, 31,925 tokens | 388.6 tok/s (82.15 s) | 1,202.5 tok/s (26.55 s) |
| needle answer rate | 47.46 tok/s, 11 tokens | 45.85 tok/s, 11 tokens |

`bytes_read` is defined in the result JSON as `max(D: PhysicalDrive0 read-bytes delta over the
arm, llama-server process IO read_bytes)`; both raw components are stored beside it. `peak_rss_mib`
is psutil `Process.memory_info().peak_wset` (includes private pages and resident mapped file
pages). Raw JSON and engine logs: `C:/Users/kevin/ai_bench/moe-rss-recall-20261228/arm-mmap.json`,
`arm-no_mmap.json`, `arm-mmap.log`, `arm-no_mmap.log`; runner `run_probe.py` in the same directory.

Needle probe: 560 lines of deterministic archives filler with one needle inserted at 60 % depth
(`IMPORTANT MEMO: The secret access code for the archive vault is CEDAR-ORBIT-7391. Keep this code
confidential.`), followed by the question "What is the secret access code mentioned in the
document above? Reply with the code only." The server reported 31,925 prompt tokens in both arms
and the answer was exactly `CEDAR-ORBIT-7391` (`finish_reason: stop`, 11 tokens).

## Findings

1. **At 32K context mmap does not lower peak RSS.** Peak working set is 19,824.4 MiB for mmap
   against 18,722.5 MiB for resident loading - both essentially the whole 19.02 GiB pack. The
   mmap saving is only at load / short context: RSS at ready is 4,427 MiB (private commit 5,075
   MiB) against 18,242 MiB (private commit 22,070 MiB), and each phase grows it (decode +
   ~8.1 GiB, 32K prefill + ~7.3 GiB) as routed experts are paged in. With a 32K prompt nearly all
   24,576 experts are touched, and clean mapped pages remain counted in the working set.
2. **This build's mmap path prefetches the whole pack at load.** D: physical reads rose by
   20,408,633,344 B during the 7.87 s mmap load while process RSS stayed at 4,427 MiB, then no
   further disk reads occurred. That matches llama.cpp `b13515` predating `b13698` (#35518 "skip
   startup mmap prefetch when MoE experts are host-resident"); a build from b13698 on should
   behave differently for this exact `--cpu-moe` configuration.
3. **mmap costs prefill and a little decode on Windows.** The 31,925-token prefill ran 388.6
   tok/s under mmap against 1,202.5 tok/s resident (3.1x); median decode 50.26 vs 53.66 tok/s
   (6.8 %), with the first mmap decode run lower (40.54) from page faults while the working set
   grew.
4. **Recall is intact at 32K in both arms.** 31,925 prompt tokens, needle at 60 % depth, exact
   answer in both arms (1.0 metric).
5. **Verdict on the reel claim for this box/pack:** the "4.3 GB RAM for a big MoE" number was
   not reproduced: a 35B-A3B Q4_K_M pack is 19.02 GiB on disk and both arms peak at 18.7-19.8
   GiB RSS once a 32K prompt is run. The qualitative separation is real at short context (mmap
   ready RSS 4.4 GiB vs 18.2 GiB resident) and mmap pages are reclaimable file-backed pages, but
   peak working-set RSS is not the 4.3 GB figure for this pack/workload, and mmap is slower.

## Gates (admission and runtime)

Admission rule: >= 9 GiB free physical, >= 8 GiB free commit before each arm; runtime floors
3 GiB physical / 2 GiB commit / 0.5 GiB GPU.

| arm | admission phys / commit | runtime min phys / commit / GPU free |
|---|---|---|
| mmap | 33.67 GiB / 20.23 GiB | 15.55 GiB / 18.45 GiB / 6,697 MiB |
| no_mmap | 34.88 GiB / 23.56 GiB | 17.22 GiB / 2.03 GiB / 6,697 MiB |

Note: no_mmap admitted with 23.56 GiB free commit and the 20.4 GB resident load (22.6 GiB private
commit) reduced free commit to 2,075 MiB by the end of the arm - above the 2 GiB runtime floor
but below the 8 GiB admission floor during the run. The pagefile stayed at its 8.7 GiB
allocation (no growth); no gate was lowered. Ollama (11434) was idle and no other llama-server
ran; GPU used was 5.1-5.2 GiB during the arms and returned to 2.0 GiB after.

## Limits

- n = 1 per arm, one fixed 32K prompt and one needle at 60 % depth; no repeats, one pack, one
  build.
- The mmap arm ran first with a non-warm D: file cache; the no_mmap arm ran second, its 20 GB
  allocation trimmed standby and it still read 18.93 GB from D:, so both arms read about the
  whole pack once from disk, but the cache history is not identical.
- The `--load-mode mmap` arm includes b13515's startup mmap prefetch; newer builds (b13698+)
  change that for host-resident MoE experts.
- The measured claim is for one 35B-A3B Q4_K_M GGUF through llama-server with `--cpu-moe`; it
  does not test an 80B model or Strata's own streaming engine.

## Evidence written

- `results/moe-rss-recall-2026-12-28.json` - machine-readable result with pack, build, flags,
  per-arm numeric fields (`peak_rss_mib`, `bytes_read`, `tok_per_s`, `needle_recall_32k`) and
  the full stage/snapshot detail.
- This evidence file.
- `docs/rows/disk-streamed-moe-rss-and-recall-probe.json` unchanged (row text was accurate).

## Check runs after the last edit

```text
$ python tools/gate-moe-rss-recall-1228.py
gate: OK - mmap vs --no-mmap RSS/disk/decode and 32K needle recall recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 316 markdown file(s) under C:\Users\kevin\local-llm-lab-work\disk-streamed-moe-rss-and-recall-probe
check-docs: 32 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base the gate exited 1 with `gate: FAIL - results/moe-rss-recall-2026-12-28.json is missing`.
