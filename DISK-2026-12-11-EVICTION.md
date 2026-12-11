# Eviction 2026-12-11 - 127 GiB reclaimed on D:, and why each pack was safe to remove

The loop row had filled `D:` to 4.7 GB free (100 %). Freeing space was not a taste question: each pack below is
either a **superseded generation**, an **experiment with no open row**, or a **duplicate staging copy**, and each
carries its source so it can be re-fetched. Nothing cited as an active row's input was touched.

| removed | GiB | source / revision | why it was safe |
|---|---|---|---|
| `models/Qwen3.8-Flash-Next` (UD-IQ1_S, 3 shards) | 68 | unsloth `Qwen3.8-Flash-Next-GGUF`, UD-IQ1_S, downloaded 2026-09-09 | previous generation; every current row names Qwen4/Qwen3.5-class packs. Its numbers in the 12-05 sweep are the *video's*, not ours |
| `models/qwen36-abliterated` (Q4_K) | 21 | `huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated-MTP-GGUF` (fetch.sh kept in git history of this note) | uncensored experiment, never a measured row; superseded by Qwen4 work |
| `models/coder-abliterated-27b` (MTP IQ4_XS) | 16 | abliterated coder 27B, IQ4_XS, 2026-11-14 | same class; not in the register's daily set |
| `ai_bench-staged/colibri-models/qwen36-35b` (safetensors) | 22 | staged copy for a Colibri run | duplicate of the abliterated pack above, in a different format |
| `build/llamacpp-b13000` | 1.5 | engine tree | superseded by the 59b7165+loop build (on `C:`); rebuildable |
| `models/colibri-inkling` (empty) | 0 | - | empty directory |
| **total** | **127** | | **D: 4.7 GB free -> 132 GB free** |

**Kept, with the reason in writing:** `models/archive` (124 GiB - the BF16 master of our coder chain and
gpt-oss-120b-MXFP4, both with revisions in its own ARCHIVE.md; a master cannot be derived from a quant),
`models/comfyui` (99.6, image work), both Qwen4 packs (IQ2_XXS 21.8 for the 12 GB table, Q4_K_M 30.6 for the loop
row), Bonsai, NariQ, Strata's SQ-10 and the two Inkling files (each cited by a measured row), `ollama` (102.8, the
register's daily tags), `build/iimage-target` (iimage's live cargo target, a junction), and `music` (103, not ours).

**Lesson recorded where it is read:** the drive that fills on this box is `D:` and the biggest single lever was a
model three generations old; the eviction table above is the check that must run before the next download rather
than after the drive reports 100 %.
