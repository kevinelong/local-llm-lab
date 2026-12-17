# Evidence: the-dflash2-drafter-declaration-names-its-tap-and-draft-depth

Date: 2026-12-16. Source measurement: `results/qwen4-b13385-2026-12-16.md` (b13385, 2026-12-16).

## Change

`DECLARATION-TEMPLATE.md` section 5 (Speculation) gained three fields and a dated paragraph:

- `dflash2_drafter_sha256` - names the loaded drafter GGUF bytes; the b13385-converted Qwen4 drafter is
  sha256 `78d6904e28d12fa7ffe98903615c22e4bfc6edd4e33507de6a5d06566929e29b` (431,124,192 B, 81 tensors,
  420.2 M params), against the published 12-09 GGUF (`foobarbif/Qwen4-35B-A3B-DFlash2-GGUF` rev
  `90c21e219ee5`, 431,124,512 B, sha256 `1e439e77...704a`, no `dflash.target_feature_tap` key).
- `dflash2_target_feature_tap` - the b13385-converted Qwen4 drafter is `attn_input`; the published 12-09
  GGUF has no tap key and so is `layer_input`. Measured on b13385, 3 runs per arm, greedy:
  `attn_input` 50.071 t/s / 300 of 522 = 57.47 % acceptance; `layer_input` 45.198 t/s /
  285 of 627 = 45.45 %.
- `dflash2_draft_n_max` - the 1..7 ladder (3 runs per arm) is 1: 40.92, 2: 45.91, n_max=3: 50.95-51.78
  (three sessions), 4: 49.65, 5: 49.97, 6: 50.33, 7: 50.72 t/s; n_max=3 is the measured best, 1 and 2
  clearly slower, 4-7 within session-to-session noise.
- The dated paragraph states the limit: **one prompt, one seed, 128 tokens** - deterministic per arm but
  no quality, prompt-transfer or multi-seed claim follows from it.

The copy-paste block (section 11) carries the three fields, and the provenance paragraph records the addition.

`tools/gate-dflash2-declaration.py` additionally requires the phrases `b13385`, `12-09`, `measured best`,
`one prompt` and `one seed` (it already required the three field names, `attn_input`, `layer_input`,
`n_max=3`, `78d6904e`).

## Check run after the last edit

```
$ python tools/gate-dflash2-declaration.py
gate: OK - DFlash2 declaration fields and measurement limits are present
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 281 markdown file(s) under ...
check-docs: 18 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) the gate exited 1 with
`gate: FAIL - DECLARATION-TEMPLATE.md is missing: dflash2_drafter_sha256, dflash2_target_feature_tap, dflash2_draft_n_max, attn_input, layer_input, n_max=3, 78d6904e`,
so it has been seen to fail and pass.
