# Evidence: strata-v0-2-49-declaration-readbacks

Date: 2027-01-02. Sources: `NEWS-2027-01-02.md` section 2 (daily scan 18.6 h) and
`NEWS-2027-01-02b.md` section 2/15 item 5 (second scan 5.6 h), plus a **live claim-time
re-check** at 2027-01-02T16:31Z UTC of the Strata releases API, the v0.2.49 release body
and its `strata-feed.json` (asset 985477994), and the issues named by this row. Edit only:
**no download, build, engine start, inference or benchmark was taken for this row**, and
nothing was bumped on this box. All in-window issues are **vendor/community reports, not
our measurements**.

## Change

`DECLARATION-TEMPLATE.md` now records **Strata v0.2.49** with its in-window readbacks and
keeps **`#12357` as the bump block**, with the **no bump** decision on this box:

- **Section 1b** gains the 2027-01-02 v0.2.49 entry at the top of the dated list:
  - created **2027-01-01T18:36:59Z**, published **19:27:33Z**, `prerelease: false`,
    **75 assets / 22,399,234,240 B**; feed **sequence 175**, `generated_at`
    **2027-01-01T17:49:49Z** (feed 1 h 38 min BEFORE the page; app `pub_date`
    17:49:46Z); **0 commits since the release build** (main head `3a78c82f1d`);
  - **app 0.2.49**, **Control 0.1.101** (Windows zip 64,590,380 B); Windows installer
    87,453,993 B;
  - **shape engines**: `glimmer`/`inkling2`/`nemochonk`/`q4_lite` **0.1.101** (Windows
    cuda13 `d23d8a368d0d+cuda13.0-win-x86_64`: 648,273,109 / 463,250,945 / 640,774,804 /
    708,305,649 B), `hy4` **0.1.100** (`release-0.1.100-hy4-cuda13`, 782,558,082 B,
    carried from v0.2.48), `dsv41`/`ling32` **0.1.99** (467,345,174 / 56,901,141 B,
    carried from v0.2.47);
  - **Windows main `strata-engine` CUDA13 (Qwen3.8-Flash-Next) still 0.1.97
    `233fe3b3d560+cuda13.0`, 680,746,609 B, sm_75/86/89/120/compute_120, min driver
    580.65** - unchanged since v0.2.45; Windows cuda12 0.1.97 1,164,205,476 B
    (`233fe3b3d560+cuda12.9`); Windows HIP main 0.1.98 `d339af10f773+rocm10.2.0-win-x86_64`
    859,396,568 B; feed engine versions seen: 0.1.84 (linux-sycl, from v0.2.34) /
    0.1.97 / 0.1.98;
  - vendor claims, not our rows: release body says v0.2.49 fixes "every reported live
    v0.2.48 Qwen4 and NemoChonk regression"; RTX 5070 12 GB row is Muse-Glimmer 1.5 30B
    `GSQ-RCO-IQ2_XS` 16K all-VRAM + Elastic Vision (CPU vision 9.10 s -> 3.23 s GPU,
    122.0 -> 122.5 tok/s post-vision, 64/64 exact) and Inkling-2-Mini SQ-10 vision
    23.2 ms / +0 MiB idle;
  - **in-window readbacks (2027-01-02)**:
    - **`#13420`** (open issue, 14:20Z) Qwen4-35B-A3B long-context on an **8 GB RTX 3070
      mobile** + 32 GB RAM, `qwen4-35b-a3b-gsq-rco-iq3_xxs`, DFlash2, 128 MiB reserved,
      8192 prefill, 256K: 8 releases 0.2.42 -> 0.2.49 / engines 0.1.94 -> 0.1.101;
      **0.1.97/0.1.99 were the peak** (0.2.47 0.1.99: 16k prefill 2756.1, decode 123.1
      tok/s); **0.2.48 (0.1.100) collapsed below the oldest baseline** (prefill 2424.6,
      decode 100.6, TTFT 6.80 s); **0.2.49 (0.1.101) recovered prefill/TTFT but
      long-context decode is still ~14 % below the peak** (106.2 vs 123.1); cached experts
      3072 -> 3181 at 0.2.48; system-memory use also rose;
    - **`#13397`** (open PR, 12:35Z) `glimmer`: rearrange tiled weights in place when the
      card is nearly full - **Windows WDDM does not fail the second `cudaMalloc`, it
      places the buffer in shared system memory** and leaves it there, so weights are read
      over PCIe. Same-day ABBA, Muse-Glimmer 1.5 30B IQ2_XS + DFlash 262K on RTX 3060
      12 GB: code 46.2 -> 77.8, prose 17.7 -> 29.7, file edit 80.4 -> 135.5 tok/s; engine
      shared (system) memory 3,253 -> 2,869 MiB; prefill flat 554; unchanged with room
      (32K). Glimmer engine only, not a Qwen4 path;
    - **`#13406`** (open PR, 13:12Z) `ncx`: count what the Windows page file can still
      grow before cutting the pinned RAM - Windows cuts expert RAM to keep 6 GiB (or 8 %)
      of commit free (`#12023`) counting only commit left now; after the fix RTX 3090
      32 GB `--ram-gib 10` goes **0 -> 10 GiB** pinned expert RAM (ABBA);
    - **`#13410`** (open issue, 13:21Z) `strata-hy4` 0.1.99 (v0.2.47, linux HIP RX 7900
      XTX): **temp-0 long generations are not self-consistent run-to-run** (same instance
      10/13 byte-identical; the three differences are the longest open-ended generations)
      and **DFly2 on vs off changes some** (11/13 byte-identical); offered as a
      measurement, not a defect;
    - **`#13394`** (open issue, 12:29Z) NemoChonk: after the 0.1.100/0.101 update the VRAM
      budget reports **0 expert slots (minimum 8)** and strided trunk upload 2.72 GiB;
      "0.1.101 does not fix the issue";
    - **`#13425`** (open issue, 14:27Z, c=2) `park_live_solo_slot()` SWA ring wrap copy
      reads past the ring allocation and exits code 1 (`cudaMemcpy invalid argument`,
      line 2251): 2x RTX 3090 24 GB, 1,048,576 ctx, `--parallel 2 --kv q8_0
      --slot-cache-mib 16384`;
    - **`#13399`** (open issue, 12:53Z, c=2) NemoChonk ncsy 0.1.101 on an Arc A770
      (Windows, SPIR-V JIT): IQ2_XS loads in 21 s and `ready`, but every request's first
      token is **2147483647** (every logit NaN);
    - **`#13388` / `#13389`** - the 2027-01-02 scan numbered `#13388` the `response_format`
      + `max_tokens` -> **HTTP 502** item; at the live read that item is **`#13389`**
      (open issue, 12:19Z, `[Engine] serve: a response_format answer cut off by
      max_tokens returns HTTP 502 instead of a length finish`: HTTP 502
      `structured_output_failed`, stream gets an error event in place of the final
      chunk), and **`#13388` is a PR fixing a Windows code-page-1251 test**
      (`direct_file_ansi_path_win_test`). The declaration and §9c/§12c record both
      numbers with the correction;
  - **bump block**: **`#12357` open** (c=10, created 2026-12-29T21:22:41Z, updated
    2027-01-01T01:36:25Z) on the unchanged **Windows main engine 0.1.97** (Flash-Next
    CUDA13 sm_120 decode -23..-33 %, prefill -23..-39 % vs 0.1.94, MTP acceptance down
    ~6pp);
  - **no bump on this box**: our `q2_0` Qwen3.8-Flash-Next pack runs on the unchanged
    Windows main `strata-engine` 0.1.97; the 0.1.101 engines cover
    glimmer/inkling/nemochonk/q4_lite only (none on our path); `#12357` keeps the bump
    blocked; bump stays gated on Kevin.
- **Section 9c** adds the six v0.2.49 void/readback rules (Qwen4 long-context engine
  version + release pair; Windows near-full-card Glimmer engine shared-memory readback;
  ncx engine cut + OS commit figure; Hy4 temp-0 not a determinism oracle; response_format
  + max_tokens HTTP 502; NemoChonk expert slots/parallel flags/backend and no bump).
- **Section 11** updates `strata_release` to `"0.2.49"` and `strata_app_version` to the
  0.2.49 split (Control 0.1.101; engines 0.1.101 glimmer/inkling2/nemochonk/q4_lite,
  0.1.100 hy4, 0.1.99 dsv41/ling32; Windows main CUDA 0.1.97 / HIP 0.1.98), carrying
  `#12357`, 75 assets, feed seq 175.
- **Section 12c** adds the boundary/readback table rows.
- Provenance paragraph records this 2027-01-02 addition and that no run was taken.

## Claim-time refresh (live read, 2027-01-02T16:31Z UTC)

`GET /repos/Niko1221/Strata/releases?per_page=3`:

| tag | created (UTC) | published (UTC) | prerelease | assets | bytes |
|---|---|---|---:|---:|---:|
| **v0.2.49** | 2027-01-01T18:36:59Z | **2027-01-01T19:27:33Z** | false | 75 | 22,399,234,240 |
| v0.2.48 | 2026-12-31T13:00:26Z | 2026-12-31T13:44:14Z | false | 59 | 19,521,620,506 |
| v0.2.47 | 2026-12-30T13:55:33Z | 2026-12-30T15:16:12Z | false | 111 | 32,709,093,342 |

**No v0.2.50 exists at the claim-time read; v0.2.49 is newest.** The row's note said to
re-check and record a newer release; none landed. The v0.2.49 `strata-feed.json` asset
(985477994, 85,144 B, updated 2027-01-01T19:27:17Z) parsed live: `sequence: 175`,
`generated_at: 2027-01-01T17:49:49Z`, app 0.2.49 `pub_date` 17:49:46Z, `control.version`
0.1.101 (windows-x86_64 package 64,590,380 B). Engine packages: Windows CUDA13 main
0.1.97 `233fe3b3d560+cuda13.0` 680,746,609 B min driver 580.65 archs
sm_75/86/89/120/compute_120; Windows cuda12 0.1.97 1,164,205,476 B; Windows sycl 0.1.97
93,767,255 B; Windows HIP 0.1.98 `d339af10f773+rocm10.2.0-win-x86_64` 859,396,568 B;
`shape_engines.packages` Windows entries as listed above. Live issue states (all open):
`#12357` c=10 updated 2027-01-01T01:36:25Z; `#13420`, `#13397`, `#13406`, `#13410`,
`#13394`, `#13425`, `#13399`, `#13389`.

## Decision on this box: no bump

- The Windows main `strata-engine` CUDA13 build did **not** change from v0.2.45 through
  v0.2.49: **0.1.97, `233fe3b3d560+cuda13.0`, 680,746,609 B**. Our `q2_0`
  Qwen3.8-Flash-Next pack runs on that main engine, and **`#12357` is open on it**.
- The 0.1.101 engines are `glimmer`/`inkling2`/`nemochonk`/`q4_lite`; `hy4` is 0.1.100 and
  `dsv41`/`ling32` are 0.1.99. None is the Qwen3.8-Flash-Next path.
- The in-window reports are vendor/community reports: `#13420` says 0.1.101 is still ~14 %
  below the 0.1.99 peak at long-context decode; `#13397` and `#13406` are open PRs not in
  v0.2.49; `#13394` says 0.1.101 does not fix the NemoChonk 0-slot failure.
- Therefore: declaration edit only; **no bump** (stays gated on Kevin).

## Gate and verification

Commands run after the edits:

- `python tools/gate-strata-0249.py` -> `gate: OK - Strata v0.2.49 readbacks recorded`
  (exit 0). The gate checks this evidence file exists and that evidence+declaration carry
  `0.2.49`, `#13420`, `#13397`, `#13406`, `#13410`, `#13394`, `#13425`, `#13399`,
  `#13388`, `#12357`, `175`, `0.1.97` and `no bump`/`bump blocked`; and that
  `DECLARATION-TEMPLATE.md` carries `0.2.49`, `175`, `0.1.97`, `#12357`.
- `python tools/check-docs.py --root .` -> exit 0.

No model run, download, build or bump was taken; `docs/RESUME.md` does not exist in this
repository and was not touched; files changed are only the row's declared paths
(`DECLARATION-TEMPLATE.md`, `docs/evidence/strata-v0-2-49-declaration-readbacks.md`); the
gate script `tools/gate-strata-0249.py` was already committed and needed no change.
