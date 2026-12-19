# Evidence: the-llamacpp-gate-names-b13516-and-its-readbacks

Date: 2026-12-19. Source: `NEWS-2026-12-19b.md` section 2 (the second 12-19 scan, read ~14:30Z 12-19).
Edit only; no download, engine start, or benchmark was run for this row.

## Change

`DECLARATION-TEMPLATE.md` now names the newest llama.cpp build gate and the open readbacks:

- Section 1 `llama_cpp_version` row: the build gate is `b13516` / `b13515` (set 2026-12-19), while the
  older feature boundary `>= b12383` for `-nkvo` + `--moe-cache-mib` (`#31775`) stays in force below it.
- Section 6 gained `llama_cpp_build_gate_1219`:
  - **`b13515`** is the newest **release object**: commit `3e3b487943`, published **2026-12-19T14:25:25Z**,
    36 assets, 5,885,081,238 B, carrying `#34276` (router `/v1/models` reports allocated `n_ctx` as
    `context_length`, closing `#34258`).
  - **`b13516` is tag-only**: commit `8f3abefc73` (11:24:07Z), release **404**, carrying `#26460`
    (re-create the KV cache when flash attention resolves to disabled).
  - `master` `075e6c75d9` is **ahead 2** of `b13515` / 1 ahead of `b13516` with `#35218` (server: drop
    `u8path()`); `compare/b13507...b13515` is ahead 8 / behind 0; `v1.2.0` unchanged.
  - Open readbacks recorded from the same scan (none was tested here): `#35211` (`llama-cli -rea off`
    still thinks on Muse Glimmer 1.5), `#35154` (open PR `--cache-type-k-swa`/`--cache-type-v-swa`;
    4-bit KV for Glimmer not yet in llama.cpp), `#35226` (open PR DFlash draft device check,
    17.02 -> 64.31 decode t/s aggregate on CUDA), `#35206` (open PR NemoChonk recurrent rollback,
    CPU/Metal validated), `#35215` (Metal 90K prompt decode `Compute error ret=-3` + `draft-mtp` hang),
    `#35219` (Vulkan 8-bit SSBO field check, Turnip Adreno), `#35145` (Vulkan coopmat2 f32
    `vk::DeviceLostError` on RTX 5090), `#35056` (Windows x64 CUDA 12.4 `b13435` detects no CUDA GPU;
    ours is CUDA 13.5, so `--list-devices` naming `CUDA0` stays the load check).
- Section 12 gained boundary rows for `#34276` (first tag `b13515`), `#26460` (first tag `b13516`,
  tag-only) and `#35218` (master only, ahead 2 of `b13515`).
- Section 11 copy-paste block gained `llama_cpp_gate: "b13516/b13515"`.
- Provenance paragraph records the 2026-12-19 addition and that no run was taken.
- `tools/gate-llamacpp-b13516.py` now additionally requires `#35145` (the acceptance names
  `#35219`/`#35145` as a pair), `#34276`, `#26460`, `ahead 2`, `release object` and `master`.

## Check run after the last edit

```
$ python tools/gate-llamacpp-b13516.py
gate: OK - llama.cpp gate names b13516/b13515 and the required readbacks
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 294 markdown file(s) under ...
check-docs: 28 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) the gate exited 1 with
`gate: FAIL - DECLARATION-TEMPLATE.md is missing: b13516, b13515, 14:25:25Z, 8f3abefc73, #35218, #35211, #35154, #35226, #35206, #35215, #35219, #35056`,
so it has been seen to fail and pass.
