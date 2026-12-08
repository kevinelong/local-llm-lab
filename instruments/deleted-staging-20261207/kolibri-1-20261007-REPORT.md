# staged-kolibri-20261007 REPORT: Kolibri-1 (78B MoE) with all experts in system RAM

The shape the 64 GB upgrade is supposed to unlock: a model far larger than anything screened
here, whose speed comes from a small active parameter count rather than from VRAM residency.

## Staged, pinned and verified

| Item | Size | sha256 | Source |
|---|---|---|---|
| Kolibri-1-Q3_K_M.gguf | 37,523,996,640 | b797de9cebb5f8b6e12e32a57c76776c83c2c077e6804fa4835aa6ab5e9e79da | Hob-forge/Kolibri-1-GGUF revision 5d285d87d8eea1135fa7c5be09721694b76bd59b, HF LFS oid |
| hob-llama.cpp-b11434-win-cuda-13.4-x64.zip | 153,174,551 | 5ab681eee0745f0c275ed0d489e3c6132b18268194eda8f4611407589e72fdbe | GitHub release asset digest (Seraphiel102/llama.cpp tag hob-b11434) |

- Model: Aleph Alpha Kolibri-1, 78,103,074,560 parameters, 3.46B active per token, 262,144
  context, Apache-2.0, German/English, MoE with 384 routed experts (top-6) plus a shared expert.
- Runtime: `0.5.0-dev (build 11434, commit 8798b654e)` = upstream commit 836d571 with
  `kolibri1-llama.cpp.patch`. This is a COMMUNITY build, not an official ggml-org release, and
  it is required because stock llama.cpp does not implement the `kolibri1` architecture. It was
  staged isolated under this directory, hash-pinned from the release API, and used by one root
  (`candidates-20261007-v4/-v6`) only. The cudart bundle came from the already-staged
  CUDA 13.4 archive.
- Q3_K_M was chosen over Q4_K_M deliberately: Q4_K_M is 44.2 GiB on disk and the publisher
  measures 46.6 GB resident, which would not leave room beside the desktop on a 63.46 GiB
  system. Q3_K_M is imatrix-quantized and the publisher's own reference test puts it at 66/67
  top-1 agreement with mean KL 0.034 against their float64 reference.

## mmap is the wrong configuration here, and it took a harness failure to see it

The first probe used the default (mmap) load. It looked good in isolation - 38.2/34.1 tok/s
decode - but the harness's one-shot prompt is about 9.5k tokens, and with the 37.5 GB of
experts faulting in from disk the server's own log showed prefill collapsing to ~170 tok/s
("n_tokens = 4096, progress = 0.43" after 30.8 s), so the frozen 90 s host smoke and the 720 s
task walls could not hold. Re-measured with the experts resident instead of mmap-faulted, on a
9,832-token prompt to match the harness:

| Configuration | Load | Prefill (979 / 9.8k tokens) | Decode (short / long) | Min free physical |
|---|---|---|---|---|
| default (mmap experts) | 7.1 s | 349 / 352 tok/s | 38.20 / 34.14 tok/s | 17.08 GiB |
| `--load-mode none` (resident) | 27.7 s | 881 / **972 tok/s** | **44.35 / 42.98 tok/s** | 9.82 GiB |

The resident configuration costs 20 s of load and about 7 GiB of headroom and buys 2.8x the
prefill and 15% more decode. Every floor still holds with room to spare (3 GiB physical,
2 GiB commit, 0.5 GiB VRAM). This is the configuration the coding screen uses.

## Probe result: this is what the RAM bought

| Metric | Value |
|---|---|
| Load | 7.1 s |
| Decode, 979-token prompt | **38.20 tok/s** |
| Decode, 4910-token prompt | **34.14 tok/s** |
| Prefill | 349 / 352 tok/s |
| Peak GPU used | 3.88 GiB (attention and non-expert weights only) |
| Min free physical RAM | 17.08 GiB |
| Min GPU free | 7.79 GiB |
| Hard page-ins, max | 10,663/s |
| Native tool call / `reasoning_content` / full roundtrip | pass / pass / pass |

Declared placement: `-ngl 99 --cpu-moe -fa on -ctk q8_0 -ctv q8_0`, context 32768, one slot,
sampling temperature 1.0 / top_p 0.97 / top_k 128 (the publisher's recommendation) for the
probe. Evidence: `evidence/probe-kolibri/`.

For scale: the same box runs a dense Qwen3.8-27B Q4_K_M at 4.28 tok/s
(`../staged-27b-20261007/REPORT.md`) because half its weights sit in RAM, while this 78B MoE -
three times the parameters - runs at 34-38 tok/s because 3.46B of them are active and the
expert pool lives in RAM where the upgrade put it.

## Runner note discovered here

The frozen candidates harness asserts, in the session teardown, that the port is closed and
every sampled owned process has exited, with a 5 s grace for the port. A 37.5 GB server needs
longer than that to disappear from the process table, so the assertion fired twice with the
port already closed and every pid gone moments later (evidence: `evidence/teardown/`,
`../candidates-20261007-v5/kolibri-1-parser/status.json`). The fix is in
`candidates-20261007-v6/run.py`: a documented `Session.__exit__` override that extends the
grace to 180 s, saves `cleanup-grace.json`, and re-raises if anything is still alive - the same
property, a longer window. The frozen harness and every frozen root are untouched.
