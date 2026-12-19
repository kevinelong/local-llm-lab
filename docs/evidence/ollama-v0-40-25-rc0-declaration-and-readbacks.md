# Evidence: ollama-v0-40-25-rc0-declaration-and-readbacks

Date: 2026-12-19. Source: `NEWS-2026-12-19.md` (Ollama `v0.40.25-rc0` section) and
`NEWS-2026-12-19b.md` section 4 (the second 12-19 scan, read ~14:30Z 12-19).
Declaration edit only; no download, install, engine start or benchmark was run for this row.

## Change

`DECLARATION-TEMPLATE.md` now records Ollama `v0.40.25-rc0`, stable `v0.40.24` and the 12-19 readbacks:

- New section **1c. Dated Ollama release declarations** carries the 2026-12-19 entry:
  - **`v0.40.25-rc0`** prerelease, published **12-19T09:09:59Z** (created 07:55:59Z), 6 commits:
    `#20649` MLX NemoChonk quantized trunk import, `#20680` `muse-glimmer-1.5`, **`#20676`
    llama.cpp bump to `b13494`** (`22089e2be1`, commit 12-18T22:21:43Z), `#20590` MLX draft next
    block behind a lone verification, `#20661` tokenize control tokens written as text, `#20662`
    skip browser signin on headless Linux;
  - `b13494` carries `#34863`, `#31512`, `#34577`, `#33562`, `#35153`; it is **8 behind `#34768`**
    (first tag `b13502`) and predates `#35021`/`#34276`/`#26460`;
  - **stable `v0.40.24` unchanged**; 0 commits in the 12-19b window; installed pin remains **0.40.6**
    (last recorded, not re-read by this edit);
  - first-scan readbacks: `#20671` Windows CWE-428 unquoted autostart path (triggers only when the
    profile path contains a space, which `C:\Users\kevin` does not - record the registry value),
    `#20666` uninstaller hang, `#20669` qwen3.8:27b-mlx 24 GB regression, open PRs `#20664`
    non-finite floats, `#20672`/`#20673` tool-call collation/thinking;
  - second-scan readbacks (9 items 10:00-14:30Z): **`#20689`** PR `fs/gguf: read 32-bit lengths and
    dimensions in GGUF v1` (parser read v1's 32-bit fields as uint64; the old v1 test wrote 64-bit
    values and encoded the same mistake), **`#20685`** + **`#20686`** PRs `tools: decode / parse
    tool arguments containing raw control characters` (literal newlines/tabs inside JSON strings
    dropped the call; `#20686` partially addresses `#20266`), **`#20691`** open `gemma4:31b:
    llama-server segfaults (signal 139) on Radeon 890M (gfx1150, ROCm)` (3 of ~10 prompts within
    20 min, two image prompts earlier; AMD, not ours), `#20690` Llama 3 metadata layer rewritten on
    create, `#20688` resolved manifest-list child in `/api/tags`, `#20687`/`#20684`/`#20683`
    README/docs;
  - applicability: no bump to an rc, no run, none of these changes our recorded rows; the existing
    two-argument tool-call assertion is the instrument when a stable lands.
- Section 6 `tool_call_two_arguments` now also names Ollama `#20685`/`#20686` (raw control
  characters in JSON string tool arguments; `#20686` partially addresses `#20266`).
- Section 11 copy-paste block gained `ollama_release: "v0.40.25-rc0"`.
- Provenance paragraph records the 2026-12-19 Ollama addition and that no run was taken.

## Check run after the last edit

```
$ python tools/gate-ollama-rc0.py
gate: OK - Ollama rc0 declaration and readbacks are present
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 296 markdown file(s) under .../ollama-v0-40-25-rc0-declaration-and-readbacks
check-docs: 28 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

Base before the edit: `python tools/gate-ollama-rc0.py` exited 1 naming all missing tokens
(`v0.40.25-rc0`, `v0.40.24`, `#20689`, `#20685`, `#20686`, `#20691`); check-docs exited 0.

## Limitation

No download, install, engine start or issue/PR state re-read was performed. Every version,
timestamp, commit id and issue/PR state above is quoted from `NEWS-2026-12-19.md` and
`NEWS-2026-12-19b.md`.
