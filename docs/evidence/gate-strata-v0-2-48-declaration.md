# Evidence: gate-strata-v0-2-48-declaration

Date: 2026-12-31. Source: `NEWS-2026-12-31.md` sections 2, 13 and 14 (shortlist item 2),
and a **live claim-time re-check** of the Strata GitHub releases API, the release's own
`strata-feed.json`, and the issues named by this row. Edit only: **no download, build,
engine start, inference or benchmark was taken for this row**, and nothing was bumped on
this box.

## Change

`DECLARATION-TEMPLATE.md` section 1b now records **Strata v0.2.47 and v0.2.48** (plus the
intermediate v0.2.46 that 1b had skipped), and the section 11 copy-paste block names
`strata_release: "0.2.48"` with the per-platform engine split:

- **v0.2.48**: app **0.2.48**, **Control 0.1.100**, engines **0.1.100** for
  `nemochonk`/`hy4`/`q4_lite`, engines **0.1.99** for
  `dsv41`/`glimmer`/`inkling2`/`ling32`, **Windows main `strata-engine` CUDA13 still
  0.1.97 build `233fe3b3d560`** (680,746,609 B, sm_75/86/89/120/compute_120, min driver
  580.65), Windows HIP main 0.1.98 `d339af10f773`; feed **sequence 174**, `generated_at`
  12:27:14Z; 59 assets / 19,521,620,506 B; created 13:00:26Z, published 13:44:14Z.
- **v0.2.47**: app **0.2.47**, **Control 0.1.99**, every shape engine **0.1.99**;
  Windows main CUDA13 still **0.1.97** build `233fe3b3d560`; feed **sequence 173**;
  111 assets / 32,709,093,342 B; published 2026-12-30T15:16:12Z.
- **v0.2.46** (intermediate): app 0.2.46, Control 0.1.98, engines 0.1.97 / HIP 0.1.98,
  feed sequence 172.
- **Bump block**: **`#12357` open** on the unchanged Windows main engine 0.1.97 (CUDA13,
  sm_120) - Flash-Next decode -23..-33 %, prefill -23..-39 % vs 0.1.94, MTP acceptance
  down ~6pp; the Windows main engine did not move in v0.2.47 or v0.2.48, so the block
  stands.
- **Qwen4 v3.5 `hc_attn_up` wave**: `#12720`, `#12743`, `#12747`, `#12725` (all four
  closed completed 2026-12-31T15:22Z as housekeeping pointing at v0.2.48, **no reporter
  retest on 0.1.100**), and **`#12767`** (open) - the 0.1.99 borrowed-slot GGUF re-read.
- **No-bump decision on this box**: our `q2_0` Flash-Next pack runs on the unchanged
  main engine 0.1.97 under `#12357`; the v0.2.48 RTX 5070 12 GB `Compact` row
  (+3.8-11.4 %, 4/4 bit-exact) is a **vendor claim, not our row**; the Qwen4 v3.5 wave
  closed unreproduced. Bump stays gated on Kevin and is not recommended.

## Claim-time refresh (latest wins, read 2026-12-31 after 13:44Z)

`GET /repos/Niko1221/Strata/releases?per_page=5`:

| tag | created (UTC) | published (UTC) | prerelease | assets | bytes |
|---|---|---|---:|---:|---:|
| **v0.2.48** | 2026-12-31T13:00:26Z | **2026-12-31T13:44:14Z** | false | 59 | 19,521,620,506 |
| v0.2.47 | 2026-12-30T13:55:33Z | 2026-12-30T15:16:12Z | false | 111 | 32,709,093,342 |
| v0.2.46 | 2026-12-29T19:53:28Z | 2026-12-29T20:15:00Z | false | 48 | 8,998,291,455 |
| v0.2.45 | 2026-12-29T10:31:33Z | 2026-12-29T11:55:40Z | false | 98 | 34,988,190,649 |

**No v0.2.49 existed at the claim-time read; v0.2.48 is newest.** So nothing newer than
the row's title needs recording. The release bodies and the attached `strata-feed.json`
(86,328 B in v0.2.48; 83,656 B in v0.2.47; 87,256 B in v0.2.46) were parsed for components.

## Components (from the feed; Windows variants shown; the v0.2.48 feed carries the carried-forward packages)

v0.2.48 - app 0.2.48 (`pub_date` 12:27:11Z), Control **0.1.100** (Windows zip
64,521,326 B), feed sequence **174** `generated_at` 12:27:14Z (77 min before the
13:44:14Z page):

| component | engine | Windows CUDA13 build / bytes |
|---|---|---|
| `strata-engine` (main, Qwen3.8-Flash-Next) | **0.1.97** (carried) | `233fe3b3d560+cuda13.0`, 680,746,609 B |
| `q4_lite` | **0.1.100** | `d33650a2c170+cuda13.0`, 708,275,236 B |
| `nemochonk` | **0.1.100** | `41dcd0ad71a0+cuda13.0-win-x86_64`, 624,173,787 B |
| `hy4` | **0.1.100** | `release-0.1.100-hy4-cuda13`, 782,558,082 B |
| `dsv41` | **0.1.99** | `03bfd7fa6b43+cuda13.0-win-x86_64`, 467,345,174 B |
| `glimmer` | **0.1.99** | 587,744,978 B |
| `inkling2` | **0.1.99** | 425,232,851 B |
| `ling32` | **0.1.99** | 56,901,141 B |
| Windows HIP main | 0.1.98 | `d339af10f773+rocm10.2.0-win-x86_64`, 859,396,568 B |

v0.2.47 - app 0.2.47, Control **0.1.99** (Windows zip 64,452,145 B), feed sequence
**173** `generated_at` 13:40:46Z (1 h 35 min before the page); every shape engine
**0.1.99** (Windows cuda13: `dsv41` 467,345,174, `glimmer` 587,744,978, `hy4` 782,560,648,
`inkling2` 425,232,851, `ling32` 56,901,141, `nemochonk` 600,030,781, `q4_lite` 702,076,075;
most build `03bfd7fa6b43+cuda13.0-win-x86_64`); Windows main CUDA13 **0.1.97**
`233fe3b3d560+cuda13.0` 680,746,609 B, HIP main 0.1.98 `d339af10f773` 859,396,568 B.

v0.2.46 - app 0.2.46, Control 0.1.98 (Windows zip 64,410,025 B), feed sequence 172
`generated_at` 19:45:39Z; Windows CUDA13 main 0.1.97 `233fe3b3d560+cuda13.0`
680,746,609 B, HIP main 0.1.98 `d339af10f773`; shape engines 0.1.97 (`dsv41`/`glimmer`/
`nemochonk` build `233fe3b3d560`, `hy4` `f3e4f21b32`, `q4_lite` `233fe3b3d560` + HIP
0.1.98); `inkling2`/`ling32` stay 0.1.83. This fills the gap between the declared
v0.2.45 and v0.2.47.

## Bump block: `#12357` (live state at claim time)

- **`#12357` OPEN** (created 2026-12-29T21:22:41Z, updated 2026-12-31T14:54:25Z, 4
  comments): **[Engine] Flash-Next 0.1.97 (CUDA13, sm_120): decode -23~-33 %, prefill
  -23~-39 % vs 0.1.94, MTP acceptance down ~6pp; q4_lite/Qwen4 faster on the same
  machine.** After an in-place update of main engine and `q4_lite` to 0.1.97-windows-
  x86_64-cuda-cuda13 (v0.2.45, commit 233fe3b3d560), two Qwen3.8-Flash-Next instances on
  Windows lost 23-39 % decode/prefill with identical run configurations (MTP `--spec 4
  --spec-min-p 0.70`, `--kv-resident 32768`).
- Comments are Linux HIP only: RX 7800 XT (0.2.47, Control 0.1.99) and RX 7900 XT report
  `GPU_MAX_HW_QUEUES=8` recovers part of the gap (on gfx1100 prefill 3,379 -> 2,547 ->
  ~3,210 tok/s at ~29K; 0.1.98 still below 0.1.94). **Nothing in the thread shows the
  Windows sm_120 path recovering, and the Windows CUDA main engine in v0.2.47 and
  v0.2.48 is still 0.1.97 `233fe3b3d560`.** So the block is unchanged: a bump to v0.2.48
  does not move our Flash-Next engine and would not clear `#12357`.

## Qwen4 v3.5 `hc_attn_up` wave (live issue state at claim time)

All four were **closed `completed` at 2026-12-31T15:22Z** by the maintainer with the same
text: Strata v0.2.48 (0.1.100) "just shipped with a major Qwen4-35B-A3B update covering
crashes, memory & KV residency, Unsloth Dynamic v3.5 compatibility, and performance";
closing the pre-v0.2.48 report for tracker housekeeping and asking reporters to upgrade
and open fresh issues. **No reporter retested on 0.1.100** - the closes are housekeeping,
not confirmation of a fix. The reports were all on **0.1.99**:

- **`#12720`** (created 05:00:03Z): Qwen4-35B-A3B UD v3.5 `UD-Q4_K_XL` (also custom
  `UD-Q3_K_XL`), Windows 10, `q4_lite` 0.1.99-windows-x86_64-cuda-cuda13, RTX 3080
  Laptop 16 GB sm_86 - loads and answers short, then prefill fails `hc_attn_up.weight is
  not a resident BF16 tensor` and the engine exits.
- **`#12743`** (08:39Z): Unsloth `UD-Q5_K_M` (25.16 + 14.31 GiB), Windows 11 26100,
  RTX 3070 8 GB sm_86, Terminal 0.1.99 / app 0.2.47 - long prompt HTTP 400
  `prefill: hc_attn_up.weight is not a resident BF16 tensor`; short prompt works. A
  comment suggests `STRATA_HC_Q8=0` as a probe (Q8_0 HC projections skip the BF16 copy).
- **`#12747`** (09:03Z): `UD-Q4_K_XL`, Windows 11 Pro, RTX 5080 16 GB, engine 0.1.99 -
  `probe_http_400` at load after ~35 s, log `prefill: hc_attn_up.weight is not a
  resident BF16 tensor`; a second reporter "same issue here".
- **`#12725`** (05:45Z): `UD-IQ4_XS` v3.5, Windows, RTX 5090 D v2 24 GB, app 0.2.47,
  engine 0.1.99 - load fails `probe_http_400`; expert cache auto-fill taken all 10,240
  slots leaving 0 MiB VRAM free so `hc_attn_up` cannot stay resident.

## `#12767` (open at claim time)

**`#12767` OPEN** (created 2026-12-31T11:45:59Z, updated 11:49:42Z, 3 comments): **0.1.99
re-reads borrowed expert slots from GGUF with all 10,240 experts in VRAM.** Linux x86_64
V100-SXM2-32GB, Control 0.1.99, engine `native-single-gpu@0.1.99`
(`0.1.99-linux-x86_64-cuda-cuda12`), **Qwen4-35B-A3B UD-Q4_K_XL** (40 layers x 256 experts
= 10,240 profile pairs), `--mmap-experts --expert-cache auto --prefill 4096` (no
`--resident-budget-gib`): `slots=10240/10240/10240`, expert cache 19.92 GiB of VRAM,
`experts_ram_gib=0.00`, `experts_ssd_gib=19.92`, "every expert is in the GPU cache". A
fresh 89,712-token prompt logged **40,286.6 MB expert reads / 292,219.2 MB OS reads /
163,270 major faults / 101.2 s**; a follow-up with 4,911 new tokens logged 4,229.6 MB /
31,896.9 MB / 12.5 s. The prompt path borrows **750 CUDA0 cache slots (1.51 GiB)** and,
with `experts_ram_gib=0.00`, each chunk appears to re-read them from the mmap'ed GGUF (same
symptom as `#1683`, different flag path). Open; not fixed by the v0.2.48 notes read here.
This is a Qwen4 / q4_lite-path readback: a Qwen4 row on 0.1.99 with `--mmap-experts` and
0 RAM experts records `experts_ram_gib=0.00` plus the expert-read line.

## Vendor claims recorded as claims (not our rows)

From the v0.2.48 release body: **RTX 5070 12 GB Windows `Compact` 128K+MTP** code
137.2 -> 142.4, prose 111.5 -> 119.1, copy 292.7 -> 326.0, 4K PP 4,437, **+3.8-11.4 %,
4/4 bit-exact**; RTX 5090 `GSQ-RCO-Q4_K_S` +31.3 % code / 2.22x JSON copy, 18/18
bit-exact; RTX 5060 Ti 16 GB short-prompt 3.37x (45-token NemoChonk prefill 830 -> 246
ms); NemoChonk 512K-1M prefill 4.28-4.49x on RTX 4090. From v0.2.47: RTX 5070 12 GB
`Compact` 128K row 3,683-4,406 tok/s prompt, 81.4 tok/s warm MTP, 64/64 exact; universal
all-GPU dynamic vision with 0 MiB idle VRAM. **None measured here; the RTX 5070 row is
explicitly a Qwen4 `Compact` vendor claim, and our pack is `q2_0` Qwen3.8-Flash-Next on
the main engine 0.1.97.**

## Decision on this box: no bump

- The Windows main `strata-engine` CUDA13 build did **not** change from v0.2.45 through
  v0.2.48: **0.1.97, `233fe3b3d560+cuda13.0`, 680,746,609 B**. Our `q2_0`
  Qwen3.8-Flash-Next pack runs on that main engine, and **`#12357` is open on it**, so a
  bump would not fix the documented decode/prefill regression.
- The only numbers that improved on RTX 5070 12 GB are vendor Qwen4 `Compact` claims
  (v0.2.48) and the v0.2.47 vision/prompt table - neither is our model/engine row.
- The Qwen4 v3.5 `hc_attn_up` wave closed unreproduced on 0.1.100, and `#12767` (0.1.99
  borrowed-slot re-read) is open.
- Therefore: declaration edit only; **no bump** (stays gated on Kevin).

## Gate and verification

Commands run after the edits:

- `python tools/gate-strata-0248.py` -> `gate: OK - Strata v0.2.48 / Control 0.1.100
  declaration recorded` (exit 0). The gate checks this evidence file exists and that
  the evidence+declaration carry `0.2.47`, `0.2.48`, `0.1.100`, `0.1.97`, `0.1.99`,
  `233fe3b3d560`, `#12357`, `#12720`, `hc_attn_up`, `174`, `bump`, and that
  `DECLARATION-TEMPLATE.md` carries `0.2.48`, `0.1.100`, `0.1.97`, `174`.
- `python tools/check-docs.py --root .` -> exit 0.

No model run, download, build or bump was taken; `docs/RESUME.md` does not exist in this
repository and was not touched; files changed are only the row's declared paths
(`DECLARATION-TEMPLATE.md`, `docs/evidence/gate-strata-v0-2-48-declaration.md`); the
gate script `tools/gate-strata-0248.py` was already committed and needed no change.
