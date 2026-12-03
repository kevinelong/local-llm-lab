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

## Queued 2026-12-03: every score carries the harness it was measured under

**The gap.** No results file here records which harness measured a score, so a harness change and a model change are
indistinguishable in our own history. The 2026-12-02 sweep gives the size of the confound: transcript 05 (Google's RSI
safety report) reports harness/sampling changes moving scores by **~2.36 points while the same model's RSI effect was not
statistically significant**, and transcript 01 (Anthropic's Python→Rust migration) reports a harness that was "98 % of the
tests passing" on 25 % of the inputs - in both cases the harness, not the model, was the thing that moved.

**What the row must do.** Every row of a results table carries `harness=<file@sha256|version>` and `engine=<llama.cpp build
sha or release>`; a results file missing either is refused by the gate that reads it, by name of the missing field. The
harness file's hash is taken from the file the run actually used, not from a constant in a script.

**Acceptance.** A results file with one row missing `harness=` fails a named check; the same file with both fields passes;
and a re-run of one model under an unchanged harness produces byte-identical harness fields (so the stamp is a fact about
the run, not about the machine's current checkout).

**Why it is queued and not done.** It needs the memory gates (>= 9 GiB free physical, >= 8 GiB commit headroom) and an
idle machine, and the machine was at 4.03 GiB commit headroom on 2026-11-29; it is a supervised run, not an unattended one.
