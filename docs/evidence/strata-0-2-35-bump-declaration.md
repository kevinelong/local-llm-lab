# Evidence: strata-0-2-35-bump-declaration

Date: 2026-12-19. Source: `NEWS-2026-12-19b.md` section 3 (the second 12-19 scan, read ~14:30Z 12-19).
Declaration edit only; no download, engine start, install or benchmark was run for this row.

## Change

`DECLARATION-TEMPLATE.md` now records Strata **v0.2.35** and its readbacks:

- Section 1b gained the **2026-12-19 v0.2.35** declaration at the top of the dated list:
  - published **13:57:21Z** (created 12:55:26Z), **39 assets / 6,864,437,397 B**; v0.2.34 superseded;
  - feed **sequence 160**, `generated_at` **13:39:46Z**, `pub_date` 13:39:42Z (feed 18 min before page);
  - **app 0.2.35**, **Control 0.1.85** (zip 63,938,706 B, sha `f31c7dc6de6d`);
  - new **`strata-nemochonk` 0.1.85**: Windows cuda13 505,039,471 B, build
    `3be015c49a0c+cuda13.0-win-x86_64`, installed 650,634,676 B, sha `b7ddc9cfb202`, archs
    sm_75/80/86/89/90/120/compute_120, min driver 580.65; cuda12 723,412,755 B;
  - **NVIDIA Qwen4 main `strata-engine` stays 0.1.84** (cuda13 532,961,619 B, sha `17ad9e29bb36`;
    Qwen4 0.1.85 only on AMD and Mac), **`strata-q4-lite` Windows stays 0.1.84** (cuda13
    539,093,894 B, sha `6c7802119c9f`; 0.1.85 only HIP/mac), **`inkling2`/`hy4`/`ling32` stay
    0.1.83**; Windows installer 104,797,682 B;
  - NemoChonk-Nano-95B-A7B Ultra 47.22 GiB / Compact 35.53 GiB, DMTP-5 1.00 GiB; no Windows
    RTX 5070 (or any 12 GB) row measured on the final engines;
  - fixes **#10194** (Windows app update reopens old version -> fixed, reports Windows error),
    **#10186** (damaged engine detected/replaced from signed feed), **#10210** (custom GGUF stays
    custom), **#10174** (tool call after reasoning text), **#10203** (tool call without
    `</parameter>` closers), **#10195** (PR tool call after `</think>` ending on backtick),
    **#10225** (split GGUF loads again), **#10226** (Gemma 4 GGUF import / context window),
    **#10201** (server names a nearly full card and who ended each request), plus forced
    `tool_choice` waiting for NemoChonk `[/THINK]`, NemoChonk argmax scratch overflow and
    CPU-expert pool hang fixes, and AMD Qwen4 speed rows (#10214/#10187/#10217);
  - readbacks (no run taken): **#10307** CUDA engine by GPU index, **#8076** Windows zero-copy
    GGUF-in-place experts PR (`dispatch jobs` ~136.7 ms/round), **#10281** Muse Glimmer refused
    as Unknown (not supported), **#10275** sm_70 V100 fatal at ~175k (not our arch), **#10319**
    short-first admission retry, **#10318** GUI `xhigh` unreachable, **#10317** ModelScope hash
    loop on 0.2.31, **#10186** Control 0.1.83 vs engine 0.1.84 selection, **#10287** third-party
    AMD fork;
  - bump remains gated on Kevin (engine download ~505 MB nemochonk plus ~64 MB Control, or the
    105 MB app installer).
- Section 6 gained `strata_engine_selection` (#10307, #10186) and
  `strata_windows_zero_copy_experts` (#8076).
- Section 11 copy-paste block gained `strata_release: "0.2.35"` and updated the app/Control comment.
- Section 12 gained the 0.2.35 engine-version boundary row (Qwen4 stays 0.1.84, NOT 0.1.85) and
  readback rows for #10307, #8076, #10275 and #10281.
- Provenance paragraph records the 2026-12-19b addition and that no run was taken.

## Check run after the last edit

```
$ python tools/gate-strata-0-2-35.py
gate: OK - Strata 0.2.35 release declaration and readbacks are present
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 295 markdown file(s) under .../strata-0-2-35-bump-declaration
check-docs: 28 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

Base before the edit: `python tools/gate-strata-0-2-35.py` exited 1 naming all missing tokens
(`0.2.35`, `0.1.85`, `strata-nemochonk`, `sequence 160`, `13:39:46Z`, `#10194`, `#10186`, `#10210`,
`#10174`, `#10203`, `#10195`, `#10225`, `#10226`, `#10201`, `#10307`, `#8076`); check-docs exited 0.

## Limitation

No download, install or engine start was performed; the bump itself stays gated on Kevin. Every
component number, size, hash and issue state above is quoted from `NEWS-2026-12-19b.md` section 3.
