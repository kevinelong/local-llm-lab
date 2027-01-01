# Laptop swarm request (2027-01-01): single vs planner_reviewer on the 8 GB RTX 4060

Request from `kevinelong/swarm-lab` (row `a5-laptop-8gb-swarm-request`) to the 8 GB VRAM laptop.
Coordination rule 2027-01-01: laptop testing goes through the GitHub llm repos (local-llm-lab),
not ad-hoc chat - this file and `docs/rows/laptop-swarm-single-vs-planner-reviewer-2027-01-01.json`
are the request, and `results/laptop-swarm-<date>.json` in this repo is the answer.

**Laptop checklist:** `docs/LAPTOP-NEXT-STEPS-SWARM-2027-01-01.md` (prereqs, commands, gates, result shape, ledger command).

`swarm-lab` asks whether the architecture split it measured on the desktop (2026-12-30,
`single` 15/30 vs `planner_reviewer` 21/30 at 2.91x tokens, MiMo-V2.6-Distill-Qwen-9B Q4_K_M on
llama.cpp b13810, RTX 5070 12 GB) survives on the laptop's own 35B-A3B 2-bit MoE recipe.

## What to run

- **Arms**: `single` and `planner_reviewer` - one `llama-server` with `-np 4` parallel slots,
  one model load for both arms (the runner launches the server and refuses a second launch).
- **Frozen task set**: `tasks/swarm-tasks.json` in `kevinelong/swarm-lab` (private repo) - 10
  tasks (4 patch, 3 implement, 3 triage), frozen 2026-12-30. Fingerprints checked with
  `python tools/score_swarm.py --verify-freeze` (exit 0, measured 2027-01-01):
  - task file sha256 `2218ac9a2025b1be7e433213cab4e841cfd942af8e94e26ecc31eece95792f6c`
    (CRLF-normalised; the raw file on disk hashes to `34769d3d...`)
  - tasks/ manifest sha256 `31f498fb36ead211bcf79d8910de71611a4b9e7cf8b45121b647a4c0545e8aa1`
    over 34 files
  Verify both before the run with `python tools/score_swarm.py --verify-freeze`; if they differ,
  stop and say so rather than running a different task set.
- **Protocol** (the same as the 12-30 desktop baseline, so the two compare):
  `--repeats 3 --slots 4 --max-tokens 1024 --temperature 0.0 --seed 0` (repeat `r` uses seed
  `0 + r*1000`); 60 runs total (10 tasks x 3 repeats x 2 arms), scored by the frozen external
  scorer `tools/score_swarm.py` outside the agent sandboxes.

## The 8 GB laptop recipe (measured 2026-12-28; do not change it without recording why)

| field | value |
|---|---|
| machine | NVIDIA GeForce RTX 4060 Laptop GPU, 8,188 MiB VRAM; 15.65 GiB RAM; i9-13950HX, 16 threads; Windows 10.0.26340; model drive C: NVMe (D: is an SD card reader, 2-3x slower) |
| model | `unsloth/Qwen4-35B-A3B-GGUF` **UD-IQ2_XXS**, revision `e1bd2361e113c6445bcacb4f1f9c8b99e46a2dda`, 2 shards, 23,916,876,064 bytes, sha256-verified 2026-12-28 |
| model path | `C:/Users/kevin/models/qwen4-35b-a3b-ud-iq2-xxs/UD-IQ2_XXS/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf` (pass shard `00001-of-00002`) |
| engine | **llama.cpp b13762 or newer** (`>= b13762`); b13762 = commit `5b90097e9`, CUDA 13.5 Windows x64, `C:/Users/kevin/tools/llama-b13762/bin/llama-server.exe`; b13810 (`2bbde6cd1`) is also installed at `C:/Users/kevin/tools/llama-b13810`. Record the build and commit actually used |
| placement | **`-ngl 99 -ncmoe 28`** - 13/41 MoE layers on GPU, 28 on CPU (everything else is a spill recipe: the 16 GB RAM binds before the 8 GB card) |
| flags | `-fa on -ctk q8_0 -ctv q8_0 -t 16 -b 2048 -ub 512 --jinja`; context `-c 16384` (4096 tokens per slot at `-np 4`; the 12-30 desktop baseline ran `-c 8192`, 2048 per slot) |
| measured with that recipe | 259.49 pp512 / 35.34 tg128 tok/s (`results/laptop-8gb-2026-12-28.json`, `hybrid-ncmoe28-nvme` arm); server at `-np 1`: 5,795 MiB VRAM used / 2,162 free, 6.93 GiB working set, 0.28 GiB free physical after load, 34.1 tok/s median speed probe |

Caveats already measured on this machine (from the 12-29/12-30 laptop runs):

- The 16 GB RAM binds first. The server's private commit grows over a long session (8 -> 14.2 GiB
  in the 12-29 harness-swap run, generation falling 34 -> 6-11 tok/s, restart restores it). If the
  runner's `-np 4` run goes slow or the commit grows, restart the server (the runner launches it
  per invocation) and record the caveat - do not compare a thrashing run against a clean one.
- `-np 4` is the one setting the 8 GB numbers above did not measure (they were `-np 1`). If VRAM
  or RAM is short at 16K context, drop to `-c 8192` (2048 per slot, the desktop baseline's context)
  and record the change; do not change `-ngl`, `-ncmoe` or the quant.
- Do not pass `--reasoning off` on this Qwen4 template with `reasoning_effort=low`.
- Keep the shards on C: NVMe (D: is an SD card reader).

## The command

Run from the `kevinelong/swarm-lab` repo root on the laptop (the runner writes the raw report
under `results/` in that repo; copy the finished files into this repo as below). Bash `\`
continuations; in cmd.exe use `^`:

```
python tools/swarm_runner.py --run --arch single --arch planner_reviewer --repeats 3 --slots 4 \
  --model C:/Users/kevin/models/qwen4-35b-a3b-ud-iq2-xxs/UD-IQ2_XXS/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf \
  --server-bin C:/Users/kevin/tools/llama-b13762/bin/llama-server.exe \
  --max-tokens 1024 --temperature 0.0 --seed 0 \
  --extra-arg=-ngl --extra-arg=99 --extra-arg=-ncmoe --extra-arg=28 \
  --extra-arg=-fa --extra-arg=on --extra-arg=-ctk --extra-arg=q8_0 --extra-arg=-ctv --extra-arg=q8_0 \
  --extra-arg=-c --extra-arg=16384 --extra-arg=-t --extra-arg=16 \
  --extra-arg=-b --extra-arg=2048 --extra-arg=-ub --extra-arg=512 --extra-arg=--jinja \
  --out results/laptop-swarm-raw-2027-01-01.json
```

The runner itself adds `-m <model> -np 4 --host 127.0.0.1 --port 8080`. Before it starts a model
it measures the lab memory gates (`>= 9 GiB` free physical, `>= 8 GiB` commit headroom) and
refuses below them (`python tools/swarm_runner.py --check-gates` prints the numbers). An
already-running `llama-server` started with `-np 4` works too: pass `--base-url http://127.0.0.1:8080`
instead of `--model`/`--server-bin`.

Provenance: `kevinelong/swarm-lab` (private) holds `swarm/`, `tools/swarm_runner.py`,
`tools/score_swarm.py` and `tasks/` at the commit that carries the matching request
(`docs/LAPTOP-SWARM-REQUEST.md`). If the laptop cannot clone that repo, share the tree over the
tailnet; the two task-set sha256 values above are the check that it is the frozen set.

## What to send back, and where

Push to **kevinelong/local-llm-lab**:

- `results/laptop-swarm-<date>.json` (the date the run is made, e.g.
  `results/laptop-swarm-2027-01-01.json`) - one JSON object:
  - `date`, `machine` (GPU, VRAM MiB, RAM GiB, CPU, threads, Windows build, model drive),
    `engine` (llama.cpp build + commit + binary path), `model` (repo, revision, quant, sha256,
    shard path, bytes), `server_args`, `command`, `task_set` (file sha256, manifest sha256),
    `protocol` (`arms`: single, planner_reviewer; `repeats` 3; `slots` 4; `temperature` 0.0;
    `seed` 0; `max_tokens` 1024), `gate_verdict` (memory gates before start), `caveats`;
  - `arms.single` and `arms.planner_reviewer`, each with: `runs` (per task per repeat: `passed`,
    `seed`, `tokens.prompt/completion/total`, `wall_seconds`, `exit_code`, `changed_files`,
    `steps` min `id`/`role`/`slot`/`total_tokens`/`seconds`), `outcome_vectors` (per task,
    `[r0, r1, r2]`, 1 = external acceptance passed), `passed`, `n_runs`, `pass_rate`,
    `total_tokens`, `tokens_per_passing_run`, `total_wall_seconds`.
  - `results/laptop-swarm-raw-<date>.json` alongside it is welcome (the runner's raw report) but
    the summary above is what the row is graded on.
- Commit message in the repo's style, e.g.
  `laptop: single vs planner_reviewer swarm on the 8 GB RTX 4060 (llama.cpp b13762, Qwen4-35B-A3B UD-IQ2_XXS -ncmoe 28): single x/30 vs planner_reviewer y/30`
  with bullets carrying the outcome vectors, tokens and wall time.

## What the answer is read against

The desktop 12-30 baseline (`results/swarm-baseline-20261230.json` in swarm-lab): `single` 15/30
(50.0 %, 16,881 tokens, 71.7 s) vs `planner_reviewer` 21/30 (70.0 %, 49,176 tokens, 135.6 s) on
MiMo-V2.6-Distill-Qwen-9B Q4_K_M, llama.cpp b13810. The request raises solved rate by 20 points
at 2.91x tokens on that model; the laptop result says whether the same split holds for
Qwen4-35B-A3B UD-IQ2_XXS at `-ncmoe 28` on the 8 GB machine, and at what token and wall cost.

This row is parked `blocked` in `docs/rows/` on purpose: it is a request for the laptop, not a
desktop row, so the desktop loop does not claim it. When the laptop pushes
`results/laptop-swarm-<date>.json`, the row can be recorded done.
