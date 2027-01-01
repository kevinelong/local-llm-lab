# Laptop next steps: run the blocked swarm row (2027-01-01)

The row `laptop-swarm-single-vs-planner-reviewer-2027-01-01` is parked **blocked** on purpose:
it is a request for the 8 GB RTX 4060 laptop, not a desktop row, so the desktop loop does not
claim it. This file is the laptop's checklist; the full recipe and expected result shape are in
`docs/laptop-swarm-request-2027-01-01.md`.

## What the laptop needs

- `kevinelong/local-llm-lab` and `kevinelong/swarm-lab` cloned locally (both private; if the
  laptop cannot clone swarm-lab, ask for a tailnet copy of the tree - the task-set hashes below
  are the check that it is the frozen set).
- Model already staged on C: NVMe (not the D: SD card reader):
  `C:/Users/kevin/models/qwen4-35b-a3b-ud-iq2-xxs/UD-IQ2_XXS/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf`
  (unsloth/Qwen4-35B-A3B-GGUF UD-IQ2_XXS, rev `e1bd2361e113c6445bcacb4f1f9c8b99e46a2dda`).
- `llama-server.exe` from **b13762 or newer** (`C:/Users/kevin/tools/llama-b13762/bin/llama-server.exe`;
  b13810 at `C:/Users/kevin/tools/llama-b13810` also works - record build and commit used).
- Python 3.11 and git on PATH. Close other heavy apps first: the runner checks the lab gates
  (`>= 9 GiB` free physical, `>= 8 GiB` commit headroom) and refuses below them; on 16 GB RAM
  that means little else open.

## Steps

1. Pull both repos (PowerShell):
   ```
   git -C C:\Users\kevin\local-llm-lab pull
   git -C C:\Users\kevin\swarm-lab pull
   ```
2. Verify the frozen task set and the memory gates:
   ```
   cd C:\Users\kevin\swarm-lab
   python tools\score_swarm.py --verify-freeze
   python tools\swarm_runner.py --check-gates
   ```
   Expected freeze: task file sha256 `2218ac9a2025b1be7e433213cab4e841cfd942af8e94e26ecc31eece95792f6c`
   (CRLF-normalised), manifest `31f498fb36ead211bcf79d8910de71611a4b9e7cf8b45121b647a4c0545e8aa1`.
   If it differs, stop and report - do not run a different task set.
3. Run both arms (single, planner_reviewer), 10 tasks x 3 repeats, 4 slots, greedy:
   ```
   python tools\swarm_runner.py --run --arch single --arch planner_reviewer --repeats 3 --slots 4 ^
     --model C:/Users/kevin/models/qwen4-35b-a3b-ud-iq2-xxs/UD-IQ2_XXS/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf ^
     --server-bin C:/Users/kevin/tools/llama-b13762/bin/llama-server.exe ^
     --max-tokens 1024 --temperature 0.0 --seed 0 ^
     --extra-arg=-ngl --extra-arg=99 --extra-arg=-ncmoe --extra-arg=28 ^
     --extra-arg=-fa --extra-arg=on --extra-arg=-ctk --extra-arg=q8_0 --extra-arg=-ctv --extra-arg=q8_0 ^
     --extra-arg=-c --extra-arg=16384 --extra-arg=-t --extra-arg=16 ^
     --extra-arg=-b --extra-arg=2048 --extra-arg=-ub --extra-arg=512 --extra-arg=--jinja ^
     --out results\laptop-swarm-raw-2027-01-01.json
   ```
   (cmd.exe uses `^`; in PowerShell use backticks or put it on one line.)
   - Expected duration: 60 runs; the desktop baseline took ~10 min, expect ~30-90 min on
     `-ngl 99 -ncmoe 28` at ~34 tok/s. Do not run anything else at the same time.
   - Measured caveat on this laptop: server private commit grows over long sessions (8 -> 14 GiB,
     generation falling 34 -> 6-11 tok/s). If the run goes slow, stop, restart the server (delete
     no files - the runner launches the server per invocation) and re-run; record the caveat.
   - `-np 4` was not measured in the 12-28 numbers. If 16K context is short on VRAM/RAM, drop
     `-c` to `8192` (2048/slot, the desktop baseline's context) and **record the change**; do not
     change `-ngl`, `-ncmoe` or the quant.
4. Build the summary JSON `results/laptop-swarm-<date>.json` in **local-llm-lab** from the raw
   report: machine, engine (build+commit), model (repo, revision, quant, sha256, path), recipe,
   `task_set` hashes, `protocol`, `gate_verdict`, `caveats`, and for each arm `single` /
   `planner_reviewer`: outcome vectors (per task `[r0,r1,r2]`, 1 = external acceptance passed),
   `passed`, `n_runs`, `pass_rate`, `total_tokens`, `tokens_per_passing_run`, `total_wall_seconds`,
   and per-run `tokens`, `wall_seconds`, `exit_code`, `changed_files`. Copy the raw report
   alongside as `results/laptop-swarm-raw-<date>.json`.
5. Commit and push to local-llm-lab, e.g.
   `laptop: single vs planner_reviewer swarm on the 8 GB RTX 4060 (llama.cpp b13762, Qwen4-35B-A3B UD-IQ2_XXS -ncmoe 28): single x/30 vs planner_reviewer y/30`
   with bullets carrying the vectors, tokens and wall time.
6. Acceptance (run from local-llm-lab root, must exit 0):
   ```
   python -c "import glob,sys; fs=glob.glob('results/laptop-swarm-*.json'); sys.exit(0 if fs else 1)"
   python tools\check-docs.py --root .
   ```
7. Record the row done in the ledger (after the push, `verified_commit` = the push commit):
   ```
   bun C:\Users\kevin\plan-loop\scripts\plan-state.ts set --repo C:\Users\kevin\local-llm-lab ^
     --row laptop-swarm-single-vs-planner-reviewer-2027-01-01 --status done ^
     --field verified_commit=<push sha> --note "laptop run; see results/laptop-swarm-<date>.json"
   ```
   (If bun is not available on the laptop, push the result and leave the row - the desktop
   manager cycle will record it.)

## Read against

The desktop 12-30 baseline (swarm-lab `results/swarm-baseline-20261230.json`): `single` 15/30
(50.0 %, 16,881 tokens, 71.7 s) vs `planner_reviewer` 21/30 (70.0 %, 49,176 tokens, 135.6 s) on
MiMo-V2.6-Distill-Qwen-9B Q4_K_M, llama.cpp b13810. The question: does the +20-point split hold
for Qwen4-35B-A3B UD-IQ2_XXS at `-ncmoe 28` on the 8 GB machine, and at what token/wall cost.
