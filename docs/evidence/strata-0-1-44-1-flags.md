# Evidence: strata-0-1-44-1-flags-declaration

Date: 2026-12-28. Row: `docs/rows/strata-0-1-44-1-flags-declaration.json`.
Edit-only row: this file reads the repo's recorded Strata configs and evidence. No engine was
started, no model was loaded, no download or benchmark was run for this row.

## Source and platform (photos-posts/053.md)

Source: **photos-posts/053.md** (Google Photos screenshot `raw/053.jpg`, capture 2026-10-19
7:10:18 AM) - a ponkcoding X post plus a reply, transcribed in the note. The benchmark is
**Strata engine 0.1.44.1** on one **16 GB RTX 5080** (Blackwell, **sm_120**, 360 W limit,
driver 595.99.62, PCIe 5.0 x16), Ubuntu 26.04.1, CUDA 13.1, Ryzen 9 9950X, 92.9 GiB DDR5,
Qwen3.8-Flash-Next-IQ3_S (3.5 bpw, 83.6 GB, MTP draft layer), 4,360 experts in VRAM (8.3 GiB)
and the rest in a 46.8 GiB RAM arena. Its table: decode 124.8 / 134.6 / 128.7 tok/s and prefill
3,324 / 3,860 / 3,832 tok/s at 4K / 32K / 128K prompts, TTFT 1.27 / 8.52 / 33.45 s, expert cache
hit 0.891 / 0.837 / 0.841, MTP drafts accepted 73 / 84 / 84 %. The settings list quoted from 053:

```
--ctx-cache-auto  --prefill-auto  --spec 4  --spec-min-p 0.5
--max-context 131072  --kv-int8  --kv-resident 20480
--vram-reserve-mib 1024  --aux-cpus auto
--adapt-every 1  --adapt-sweep 160  --adapt-decay 0.97
env: STRATA_ADAPT_OVERLAP=1
```

**Platform difference, declared:** 053 is a **16 GB RTX 5080** (sm_120) with **92.9 GiB** RAM
on Ubuntu. This lab's box is an **RTX 5070, 12 GB** (Blackwell, compute 12.0 = **sm_120**),
64 GB DDR5 (63.46 GiB visible), Windows 11 (`HARDWARE.md`). Same compute capability, different
VRAM, RAM and OS, so 053's rates and its larger-card settings (`--kv-resident 20480`,
`--max-context 131072`, 1024 MiB reserve) are not directly transferable to our rows.

## Our declared Strata invocation (what the flags were checked against)

The repo records two generations of our Strata invocation; the 0.1.44.1 engine itself is not
one we have run (our recorded engines are 0.1.39, 0.1.40.3, 0.1.41 and 0.1.47 -
`instruments/strata-20261005-v1/FLAGS.md`, `STRATA-0.1.47-FIRST-LOAD-2026-10-22.md`,
`RESIDENT-ABOVE-8-2026-11-01.md`).

- **0.1.40.3 / q2_0 pack baseline** - `instruments/queue-20261016-shortlist/strata-cfg-base.json`
  (`args`): `--pack`/`--native`/`--ple-gguf`/`--expert-profile`, `--expert-cache auto`,
  `--prefill auto`, `--spec 4`, `--spec-min-p 0.5`, `--mtp`, `--kv int8`, `--pool-workers 15`,
  `--max-context 65536`, `--resident-budget-gib 2`, `--vram-reserve-mib 2000`; `env`:
  `STRATA_LOOKAHEAD=0`. The KV-residency arm
  `instruments/queue-20261016-shortlist/strata-cfg-kv-resident-32768.json` adds
  `--kv-resident 32768`. The same args (budget 2 or 8 GiB) are in
  `instruments/overnight-20261011/strata-cfg-resident2.json` and
  `instruments/overnight-20261011/strata-cfg-resident8.json`.
- **0.1.39 / Coder IQ1_M set** - `instruments/strata-20261005-v1/FLAGS.md`, `REPORT.md`,
  `RESUME.md`: setup wrote `--expert-cache auto --prefill auto --spec 4 --spec-min-p 0.5/0.50
  --mtp <rt> --max-context 32768 --kv int8 --resident-experts --pool-workers 15`; the chosen
  low-RAM variant was `--resident-budget-gib 4`, `--vram-reserve-mib 1500`,
  `--pcie-frac 0.75`, `--pool-workers 15`, `STRATA_LOOKAHEAD=0`.
- **0.1.47 / q2_0 ladders** - `RESIDENT-ABOVE-8-2026-11-01.md` states the invocation as
  `--prefill 2048 --spec 4 --spec-min-p 0.5 --kv int8 --pool-workers 15 --max-context 65536`
  with `--reserve 900 --cache 1500` per arm. The arm records under `results/2026-10-27/chunk-reserve/`
  (`chunk-ladder-20261027.json`, `chunk-reserve-20261027-*.json`, `p*-a1.json`) declare only the
  overrides `prefill` (`auto` or `4096`), `reserve` (`900`/`1536`/`2000`), `resident` (`2`/`16`)
  and `cache` (`3000`/`2168`), plus `env` `{}` (or `STRATA_STAGE_TRIM=1` on two trim arms); the
  full 0.1.47 config JSONs are referenced by absolute path under
  `C:\Users\kevin\ai_bench\staged-strata-0.1.47\` and are not tracked in this repo.
  `README.md` records that `strata-q2_0-0.1.47.json` carries `--prefill auto` in its 28 args;
  `CHUNK-LADDER-AND-RESERVE-2026-10-26.md` calls 2000 "the config's 2000" reserve.

## Flag-by-flag status against our declared invocation

| Flag in 053 | In our declared invocation? | Value / where checked (file path) |
|---|---|---|
| `--spec` | **Declared** | `--spec 4` in `instruments/queue-20261016-shortlist/strata-cfg-base.json` and `strata-cfg-kv-resident-32768.json`, in `instruments/overnight-20261011/strata-cfg-resident2.json` / `-resident8.json`, in `instruments/strata-20261005-v1/FLAGS.md` and `REPORT.md`, and in `RESIDENT-ABOVE-8-2026-11-01.md` (same value 4 as 053). |
| `--spec-min-p` | **Declared** | `--spec-min-p 0.5` in the same q2_0 configs (`instruments/queue-20261016-shortlist/strata-cfg-base.json`, `strata-cfg-kv-resident-32768.json`), `instruments/overnight-20261011/strata-cfg-*.json`, `FLAGS.md`/`REPORT.md` (0.50) and `RESIDENT-ABOVE-8-2026-11-01.md` (same value 0.5 as 053). |
| `--adapt-every` | **Not declared** | Not in any config or runner here. It appears only in scan/report text about other users' arms: `AGENTS.md` (2026-11-25, #7154), `NEWS-2026-11-19.md` line 87, `NEWS-2026-12-04.md` line 196. Our invocation leaves the adaptation interval at the engine default. |
| `--adapt-sweep` | **Not declared** | No occurrence anywhere in this repo outside `docs/rows/strata-0-1-44-1-flags-declaration.json` and `tools/gate-strata-01441-flags.py`. Note our scan notes spell the 0.1.47-era flag `--adapt-swaps` (e.g. `NEWS-2026-10-16.md` line 134, `NEWS-2026-11-19.md` line 87), and that one is also not in our invocation. |
| `--adapt-decay` | **Not declared** | Not in our configs; it appears only in notes about others' arms: `NEWS-2026-11-19.md` line 87 (`--adapt-decay 0.97`), `AGENTS.md` (2026-11-25, #7154: `--adapt-decay 0.70`). |
| `--ctx-cache-auto` | **Not declared** | No occurrence anywhere in this repo outside `docs/rows/strata-0-1-44-1-flags-declaration.json` and `tools/gate-strata-01441-flags.py`. None of our declared q2_0 / Coder configs (`instruments/queue-20261016-shortlist/strata-cfg-base.json`, `instruments/strata-20261005-v1/FLAGS.md`) carries it. |
| `--prefill-auto` | **Not declared by this exact spelling; the auto-prefill setting is declared as `--prefill auto`** | `strata-cfg-base.json` and `strata-cfg-kv-resident-32768.json` carry the two argv tokens `"--prefill", "auto"`; `instruments/strata-20261005-v1/FLAGS.md`/`REPORT.md` and `instruments/overnight-20261011/strata-cfg-*.json` likewise; `results/2026-10-27/chunk-reserve/*.json` declare `prefill: "auto"` in the auto arms and `"4096"` in the fixed-chunk arms; `README.md` notes `strata-q2_0-0.1.47.json` carries `--prefill auto`. The single hyphenated token `--prefill-auto` from 053 is not in our invocation. |
| `--kv-resident` | **Declared, at a different value: `--kv-resident 32768` (053 uses 20480)** | `instruments/queue-20261016-shortlist/strata-cfg-kv-resident-32768.json` (`args`: `--kv-resident`, `32768`); the paired control `strata-cfg-base.json`, the `instruments/overnight-20261011/` configs and `instruments/strata-20261005-v1/FLAGS.md` omit it. The 0.1.47 arm JSONs in `results/2026-10-27/chunk-reserve/` declare only overrides, so `--kv-resident` in the 0.1.47 base config is not recorded in this repo. |
| `--vram-reserve-mib` | **Declared, at different values: 1500, 2000, and 900/1536/2000 (053 uses 1024)** | `instruments/strata-20261005-v1/FLAGS.md` / `REPORT.md` / `RESUME.md` (`--vram-reserve-mib 1500`, config key `vram_reserve_mib`); `instruments/queue-20261016-shortlist/strata-cfg-base.json` and `strata-cfg-kv-resident-32768.json` (`--vram-reserve-mib 2000`); `instruments/overnight-20261011/strata-cfg-*.json` (2000); `results/2026-10-27/chunk-reserve/*.json` (`declared.reserve` 900/1536/2000, readback `arg_reserve_mib`); `CHUNK-LADDER-AND-RESERVE-2026-10-26.md`; field `vram_reserve_mib` in `DECLARATION-TEMPLATE.md`. |
| `--aux-cpus` | **Not declared** | No occurrence anywhere in this repo outside `docs/rows/strata-0-1-44-1-flags-declaration.json` and `tools/gate-strata-01441-flags.py`. Our declaration sets CPU workers with `--pool-workers 15` instead (`instruments/queue-20261016-shortlist/strata-cfg-base.json`, `instruments/strata-20261005-v1/FLAGS.md`, `RESIDENT-ABOVE-8-2026-11-01.md`). |
| `STRATA_ADAPT_OVERLAP` | **Not declared / never set by our invocation** | No declared config or runner here sets it: the `env` blocks in `instruments/queue-20261016-shortlist/strata-cfg-base.json`, `strata-cfg-kv-resident-32768.json` and `instruments/overnight-20261011/strata-cfg-*.json` hold only `STRATA_LOOKAHEAD: "0"`; `results/2026-10-27/chunk-reserve/` has `env` `{}` except two `STRATA_STAGE_TRIM=1` arms (`chunk-ladder-20261027.json`, `chunk-reserve-20261027-r1536.json`). Our notes list it as an untried shortlist item (`SHORTLIST-2026-10-26-untried.md` item 12) and quote it only from others' reports (`NEWS-2026-10-19.md` #2936, `NEWS-2026-10-24.md` #3966). |

Summary: of the eleven 053 settings, **four flags are declared** in our invocation
(`--spec`, `--spec-min-p`, `--kv-resident`, `--vram-reserve-mib`) and the auto-prefill
setting is **declared** under the two-token spelling `--prefill auto`; **six tokens are not
declared** (`--adapt-every`, `--adapt-sweep`, `--adapt-decay`, `--ctx-cache-auto`,
`--aux-cpus`, `STRATA_ADAPT_OVERLAP`) and the exact hyphenated `--prefill-auto` is not present.
Where a flag is shared, three values differ from 053:
`--kv-resident` 32768 vs 20480, `--vram-reserve-mib` 2000 (or 1500/900/1536) vs 1024, and
`--max-context` 65536/32768 in our configs vs 131072 (not in the acceptance flag list; noted
for context). Reads of other spellings or defaults on 0.1.44.1 are not claimed: no 0.1.44.1
binary was run, and `--ctx-cache-auto`, `--aux-cpus`, `--adapt-sweep` appear nowhere in our
repo.

## Not done, and why

No inference, download, install or engine start was performed; the row is an edit-only
declaration check. Whether the engine 0.1.44.1 accepts the hyphenated spellings in 053
(`--ctx-cache-auto`, `--prefill-auto`, `--kv-int8`, `--aux-cpus`) was not tested here - our
0.1.40.3/0.1.47 configs use the space forms `--prefill auto` and `--kv int8`, and the 0.1.47
full config lives outside the repo.

## Check run after the last edit

```
$ python tools/gate-strata-01441-flags.py
gate: OK - Strata 0.1.44.1 flag declaration status recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 313 markdown file(s) under ...
check-docs: 32 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before this file) the gate exited 1 with
`gate: FAIL - docs/evidence/strata-0-1-44-1-flags.md is missing`; check-docs exited 0.
