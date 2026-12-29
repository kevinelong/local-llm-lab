# Evidence: strata-v0-2-45-declaration

Date: 2026-12-29. Sources: `NEWS-2026-12-29.md` section 2 (daily scan 24.0 h, read 12-29) and a
live claim-time re-check of the Strata releases API and the release's `strata-feed.json` at
~12-29 10:45-10:55 local (~17:45Z? no: local run time ~10:45; the feed/API read returned the same
v0.2.45 object as the scan). Declaration edit only; no download, engine start, install or
benchmark was run for this row.

## Claim-time refresh (live API + feed)

`gh api repos/Niko1221/Strata/releases?per_page=3` and `releases/latest` at claim time: newest
release is still **v0.2.45** - created **2026-12-29T10:31:33Z**, published **2026-12-29T11:55:40Z**,
`prerelease: false`, **98 assets**; the two below it are v0.2.44 (33 assets, 12-25) and v0.2.43
(33 assets, 12-25). No newer release landed; the scan's v0.2.45 is the record.

The release's own `strata-feed.json` asset (id 964816937, 84,369 B, updated 2026-12-29T11:55:27Z),
parsed with `jq`:

- **sequence 171**, `generated_at` **2026-12-29T10:24:53Z** (1 h 31 min before the release page,
  tenth inversion of the feed/page order);
- **app 0.2.45**, **control 0.1.97**;
- **engine packages all 0.1.97** (main `strata-engine`; Windows CUDA13 cuda13 680,746,609 B, build
  `233fe3b3d560+cuda13.0`, installed 1,110,457,754 B, sha256 `4bbc0edd7860724fcf609c1e3df89f1981cb426fa5d4fbe1ef9e232f7953d167`,
  archs sm_75/86/89/120/compute_120, min driver 580.65; Windows cuda12 build `233fe3b3d560+cuda12.9`;
  Linux CUDA 0.1.97; HIP rx6000/rx7900/rx9070/halo 0.1.97 with build `bb8257342ea3+rocm7.14.0-x86_64`;
  Windows HIP `bb8257342ea3+rocm10.2.0-win-x86_64`; Windows SYCL 0.1.97; macOS Metal 0.1.97);
- **shape engines: `dsv41`, `glimmer`, `hy4`, `nemochonk`, `q4_lite` all 0.1.97** on Windows (q4_lite
  698,015,380 B build `233fe3b3d560+cuda13.0`; hy4 743,248,511 B build
  `f3e4f21b32+cuda13.0-win-x86_64`, archs add sm_90; glimmer 587,738,375 B; nemochonk 578,089,848 B;
  dsv41 457,400,108 B, archs add sm_80/sm_90); **`inkling2` and `ling32` stay 0.1.83** (14 and 9
  package rows; an old inkling2 0.1.73 row and old q4_lite 0.1.74/0.1.79/0.1.84 rows remain in the
  feed for platforms not covered);
- annotated tag `v0.2.45` -> tag object `6e081f9a840b330294ada842a14db7e8b0217992` -> commit
  **`233fe3b3d56092434d36943ce7128b102cda3534`**, matching the engine build prefix `233fe3b3d560`.

From the scan (`NEWS-2026-12-29.md` §2): 98 assets / 34,988,190,649 B, Control Windows zip
65,731,370 B, installer 86,954,212 B; body: Hy4.1-Flash 4-vendor rewrite, redesigned Desktop App,
Harness 0.4.0, built-in 4-stage benchmark/share cards, mirror failover, WinGet
`Niko1221.Strata`, 70% CPU Vision cap; claims "100% lossless speculative drafting parity",
"zero environment variables".

## Change

`DECLARATION-TEMPLATE.md` now records **Strata v0.2.45 / engine 0.1.97** and the **no bump**
decision on this box:

- Section **1b** gained the **2026-12-29 v0.2.45** declaration at the top of the dated list:
  - created 10:31:33Z, published **11:55:40Z**, `prerelease: false`, **98 assets** /
    34,988,190,649 B; feed **sequence 171**, `generated_at` 10:24:53Z (feed 1 h 31 min before the
    page);
  - **app 0.2.45**, **Control 0.1.97**, **engines 0.1.97** across `strata-engine` (main), `dsv41`,
    `glimmer`, `hy4`, `nemochonk`, `q4_lite`; **`inkling2` and `ling32` stay 0.1.83**; Windows
    CUDA13 main engine 680,746,609 B build `233fe3b3d560+cuda13.0`, archs sm_75/86/89/120/
    compute_120, min driver 580.65;
  - the vendor's row for this card, **Windows RTX 5070 12 GB Compact+MTP** (0.2.44 -> 0.2.45):
    8K **3,063/122 -> 3,155/121**, 32K **2,921/128 -> 2,991/133**, 128K **2,580/119 -> 2,616/126**
    = **+1-3% prefill, +5% 128K gen**;
  - **#12148** (Windows WDDM prefill slowdown fix for #11895) is an **open PR rebased onto
    v0.2.45**, and **#12159** (size VRAM reserve from other apps' VRAM, WDDM) is open - neither is
    in 0.1.97;
  - **#12233** Unsloth Qwen4-35B-A3B v3.5 (official 12-28 repack) not recognized - import exit 5
    `unrecognized_or_unsupported_model_variant`, Qwen4 pins still match the pre-v3.5 payload
    (shard1 24,719,106,144 -> 25,096,552,544 B, `output.weight` Q6_K -> Q8_0); **#12236** Qwen4
    UD-Q8_K_XL fails to load ("native head: expected a natively supported output.weight").
    **Our 12-28 Unsloth v3.5 staging is blocked in the Strata app import**;
  - **#12221** strata-engine 0.1.94 (Flash-Next) deterministically truncates a literal
    `</parameter>` inside tool arguments (0/3; q4_lite 0.1.94 preserves tags); our `q2_0`
    Flash-Next runs on the main engine;
  - **determinism cluster** (all open, 12-29 early): **#12205** Flash-Next reversing two concurrent
    requests changes token 5 with `--deterministic` and zero reuse; **#12204** Hy4 greedy replay
    changes at token 2 after a 380-token RAM restore; **#12203** DS4 request order changes token 4
    zero reuse; **#12202** NCX EOS cold 1030-token vs 16 tokens after 1024 resume; **#12201**
    Qwen3.6 FP4 unrelated request changes greedy zero-reuse; plus #12144 and #12133;
  - engine 0.1.97 regressions, non-our-OS/GPU except the WDDM pair: **#12248** q4_lite 0.1.97
    regresses Qwen4-35B-A3B on RX 6800 XT Win11 (AMD) **-26-29% prefill / -26% decode** vs 0.1.94;
    **#12253** Linux HIP 0.1.97 every engine segfaults at startup (bundled
    `libhsa-runtime64.so.1` from a broken ROCm 7.14.0 nightly); **#12246** macOS Metal M5 Pro
    24 GB Qwen4 Compact 0.1.97 exits `mtl: no function gemvw_8_16_1_8_4 not found`; **#12259**
    macOS Metal Qwen4 fails load 0.1.97;
  - **no bump on this box**: the only vendor throughput row is +1-3% prefill / +5% 128K gen,
    #12148 is still an open PR, the installed main engine is 0.1.66 (`q2_0` Flash-Next pack) so
    the 0.1.97 items (#12221, #12205) matter only when a bump is considered, and #12233/#12236
    block the Unsloth v3.5 pack import. A bump stays gated on Kevin and is not recommended.
- Section **6** gained three fields via a new 2026-12-29 sub-table: `strata_request_order_determinism`
  (the #12205/#12204/#12203/#12202/#12201 cluster, request order / resume state / env flags),
  `strata_flash_next_tool_tag_truncation` (#12221), and `strata_q4lite_0197_regressions`
  (#12248/#12253/#12246/#12259).
- Section **9b** gained the v0.2.45/0.1.97 void rules: greedy rows without request order, resume
  state and env flags; v3.5 app import (#12233) and UD-Q8_K_XL load (#12236); main engine 0.1.94
  tool-call rows carrying literal `</parameter>` (#12221); q4_lite 0.1.97 on AMD Windows, Linux
  HIP, macOS Metal (#12248/#12253/#12246/#12259); a bump expecting #12148; and reading the RTX
  5070 12 GB row as more than +1-3% PP / +5% 128K gen.
- Section **11** copy-paste block updated to `strata_release: "0.2.45"` with the 0.1.97/0.1.83
  split and the no-bump note.
- Section **12b** gained the boundary/readback rows: #12148 open PR, #12233, #12236, #12221,
  the determinism cluster #12205/#12204/#12203/#12202/#12201, q4_lite 0.1.97 AMD/macOS/Linux
  regressions #12248/#12253/#12246/#12259, the v0.2.45 engine-version split (inkling2/ling32
  stay 0.1.83; no bump), #12196 and #12158.
- The provenance paragraph records this 2026-12-29 addition and that no run was taken.

`tools/gate-strata-0245.py` was extended with the remaining required tokens (RTX 5070,
Compact+MTP, +1-3%, +5%, the full determinism cluster, the four q4_lite regression numbers,
build `233fe3b3d560`, and "no bump" in the evidence).

## Check run after the last edit

```
$ python tools/gate-strata-0245.py
gate: OK - Strata v0.2.45 / 0.1.97 declaration recorded
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 341 markdown file(s) under C:\Users\kevin\local-llm-lab-work\strata-v0-2-45-declaration
check-docs: 55 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

## Limitation

No download, install or engine start was performed; the bump itself stays gated on Kevin and the
decision recorded here is no bump on this box. Every component number, size, hash and issue state
above is quoted from `NEWS-2026-12-29.md` section 2 and the live releases/feed read described
under "Claim-time refresh".
