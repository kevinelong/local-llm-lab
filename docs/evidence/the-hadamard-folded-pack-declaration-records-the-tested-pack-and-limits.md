# Evidence: the-hadamard-folded-pack-declaration-records-the-tested-pack-and-limits

Date: 2026-12-17. Source measurement: `results/qwen4-b13333-2026-12-15.md` (llama.cpp b13333,
2026-12-15).

## Change

`DECLARATION-TEMPLATE.md` gained three fields in section 2 (Pack identity) and the copy-paste block
(section 11), plus a dated paragraph and a provenance line:

- `hadamard_folded_pack` - the tested public pack is
  `jan1k/Qwen4-35B-A3B-Genesis-Hadamard-NVFP4-GGUF` / `Qwen4-35B-A3B-Genesis-Hadamard-NVFP4.gguf`,
  **43,106,810,016 B (40.14 GiB)**, loaded on llama.cpp **`b13333`** on **2026-12-15**. The loader
  logged `load_tensors_hadamard: loaded 120 Hadamard-folded weight(s) (0 inverse-lookup) using 2
  rotation(s) and 4 sign vector(s)`; metadata gives `prism.hadamard.block_size = 16` (block size
  16), `weight_names arr[str,120]`, arch `qwen4exp`. The **120 folded MoE expert weights** are
  `blk.N.ffn_{gate,up,down}_exps.weight`, i.e. 120 folded MoE expert weights with 2 rotations and
  4 sign vectors at block size 16. The run answered `Paris` (exit 0) and benchmarked pp512
  559.48 ± 68.12 t/s / tg128 36.45 ± 0.07 t/s (one observation, internal `-r 3`).
- `hadamard_folded_pack_sha256` - the tested file's sha256 is
  `10914727f24d9b658950e751eb4d094cf3e729f64f39521c47d0103c193fa980` (matches the HF LFS oid).
  The exact `#34647` "V6-Clean 2.5 bpw H512" pack named in the PR was not publicly locatable, so
  this is the public folded pack that was actually tested.
- `hadamard_folded_pack_limits` - two limits on what the load proves:
  `attn_qkv_gate` folding was **NOT exercised** (the pack does not fold `attn_qkv_gate.weight`, so
  only `#34647`'s first hunk, accepting `LLM_ARCH_QWEN4EXP`, ran), and **numerical equivalence is
  untested** (smoke-only per the PR author; no KL or task comparison was run).

`tools/gate-hadamard-declaration.py` was not modified; it already required the three field names,
the repo/size/sha256/b13333 facts, the folding arithmetic, both caveats and the 2026-12-15 date.

## Check run after the last edit

```
$ python tools/gate-hadamard-declaration.py
gate-hadamard-declaration: OK - folded-pack facts and limits are declared
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 286 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-hadamard-folded-pack-declaration-records-the-tested-pack-and-limits
check-docs: 19 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

At base (before the edit) the gate exited 1 and named every missing item:

```
gate-hadamard-declaration: FAIL - missing hadamard_folded_pack field, hadamard_folded_pack_sha256 field, hadamard_folded_pack_limits field, repo name, size, sha256, b13333, 120 folded weights, 2 rotations and 4 sign vectors, block size 16, attn_qkv_gate not exercised, numerical equivalence untested, 2026-12-15 date
gate_exit=1
```

So the gate has been seen to fail and pass. The check reads the declaration text only; no model was
loaded and no weight was downloaded for this task.
