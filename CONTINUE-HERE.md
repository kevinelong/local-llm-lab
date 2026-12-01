# Local LLM and harness lab: continue here

Updated **2026-11-29**. Owner: Kevin, machine DARKTEXAS.

## Where this file lives, and why

This is now the **tracked** handoff: `local-llm-lab/CONTINUE-HERE.md`. It replaces two copies that could not be trusted:

- `C:/Users/kevin/ai_bench/CONTINUE-HERE.md` — 79 KB, last touched **2026-10-27**, and **not in any repository** (ai_bench is
  a directory of project repositories, not one itself). Kept verbatim as `instruments/CONTINUE-HERE-2026-10-27.md`.
- `instruments/CONTINUE-HERE.md` — tracked, but **2026-10-12**, so GitHub carried a two-week-old picture while the real note
  was unversioned on one disk. Kept as `instruments/CONTINUE-HERE-2026-10-12.md`.

The rule this fixes is the lab's own: *a state note that cannot be committed does not satisfy it.*

## Machine state, measured 2026-11-29

- **free physical 23.75 GiB** of 63.46
- **commit free 4.03 GiB** of a 71.96 limit — **below the 8 GiB loading floor. Do not start an engine or a model.**
- WSL `Ubuntu` **stopped** (its ~4.7 GiB is already returned)
- Ollama listening on `127.0.0.1:11434` with **no models resident** (`api/ps` empty)
- no `llama-server`, no Strata engine, no inference in this session

## What is parked, unchanged

- **Image track**: read `image-models-20261020/PIN-20261021.md`, section *RESUME AFTER REBOOT* — the tracked resume note
  (nine commits, the numbers worth keeping, the four suites and their counts, the launch commands).
- **Model track**: the **2026-09-29 candidate tests** still wait for Kevin's explicit ready message after RAM is freed, run
  with the approved fixed runners and their memory/paging gates. Never lower a gate to make a run start.

## The other half of this machine (product tracks)

- **iimage** `0.197.1` — 34 gates (30 deterministic + 4 app-driven), plan queue empty, nightly sweep scheduled as
  `devloop-nightly` at 02:30 through `harness-lab/tools/nightly.ps1`.
- **zimage-scenes** `0.12.0` — one blocked row (`reference-conditioning-per-character`), its evidence branches pushed.
- **arm-anatomy-3d** — published and live on GitHub Pages.

## Gates that decide whether a run may start

`>= 9 GiB free physical`, `>= 8 GiB commit headroom`, **one** inference workload and **one** agent at a time, WSL shut down
when idle. These are gates, not preferences: a run that starts under them describes a machine nobody was measuring.

## Disk, before anything is downloaded

`DISK-2026-11-29.md` records what is where and what is safe to reclaim: 140 GB of cargo debug artifacts on D, a 46.5 GB WSL
vhdx on C that only compacts by hand, and a hypothesis about ~850 GB of invisible space on G that needs an elevated
`vssadmin` to confirm. Free space at that measurement: C 50.1 GB, D 368 GB, G 47.6 GB.
