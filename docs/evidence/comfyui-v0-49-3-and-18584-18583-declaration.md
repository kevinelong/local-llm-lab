# Evidence: comfyui-v0-49-3-and-18584-18583-declaration

Date: 2026-12-19. Source: `NEWS-2026-12-19.md` section 4 (ComfyUI) and
`NEWS-2026-12-19b.md` section 5 (second 12-19 scan, 12:25Z-14:30Z).
Declaration edit only; no download, install, engine start or image generation was run for this row.

## Change

`DECLARATION-TEMPLATE.md` now records ComfyUI `v0.49.3` as tag-only / release 404, `#18562`
still open, and the `#18584` / `#18583` readbacks:

- New section **1d. Dated ComfyUI release declarations** carries the 2026-12-19 entry:
  - newest published release is still **`v0.49.0`** (12-15T01:20:26Z); tags `v0.49.1`
    (`0df3a9ad36`), `v0.49.2` (`7eab59be24`) and **`v0.49.3` (`a75193d3fb`)** all answer **404**
    on the releases endpoint; backport PR `#18569` for v0.49.3 closed 12-18T18:33Z; 0 commits,
    6 items created;
  - **`#18584`** PR `Compute the Qwen3.5 vision patch embed as a linear layer` (fixes `#18540`):
    the patch embed is a `Conv3d` with kernel=stride on single patches, exactly a linear layer;
    with cudnn disabled (every AMD card newer than RDNA2) ATen's native path **segfaults on ROCm
    7.2 from 96 patches** and is slow elsewhere - the Qwen-Image 2.1 RDNA3 Conv3d segfault
    family carried on 12-17; needs a build containing the PR, AMD path, not ours;
  - **`#18583`** PR `unwrap single-element list latent in MiniMaxH3ImageModel.forward` (fixes
    `#18495`; list latent `x.device` AttributeError);
  - **`#18562`** (img2img `denoise < 1.0` silently returns the input image on GPU, v0.49.2)
    **still open**, 1 comment, updated 12-18T13:57Z - the same image pair (`denoise 0.65 GPU vs
    CPU + prompt ablation`) stays gated on port 8006;
  - also `#18582` queue taking long, `#18581` PR vectorize tile feathering + lower peak memory in
    tiled VAE decoding, `#18580` Kandinsky ImageSR 2.0 Flash, `#18579` PR MixedPrecisionOps
    torch.compile `torch.Size` assertion;
  - adjacent `Comfy-Org/comfy-aimdo`: no commits; **`#157`** PR (12:27Z) raises soft
    `RLIMIT_NOFILE` to hard once at startup (ROCm) + consumes the sticky HIP last error + syncs
    before VRAM teardown (fixes `#156`); author ran syntax-only checks, no GPU (ROCm, not our
    CUDA box);
  - no bump and no run: 8006 is down, `#18562` pair gated on the server, `#18584` needs a build.
- Section 6 gained five readback rows: `comfyui_v0493_tag_only`,
  `comfyui_qwen35_vision_patch_embed_conv3d`, `comfyui_minimax3_list_latent`,
  `comfyui_img2img_denoise_silent`, `comfyui_aimdo_rocm_open_file_limit`.
- Section 12 gained four boundary rows: `v0.49.3` as a release (404), img2img `denoise < 1.0`
  GPU path VOID until `#18562`, Qwen3.5 vision `Conv3d` on AMD needing a build with `#18584`,
  MiniMax H3 single-element list latent needing a build with `#18583`.
- Section 11 copy-paste block gained `comfyui_release: "v0.49.0"`.
- Provenance paragraph records the 2026-12-19 ComfyUI addition and that no run was taken.

`tools/gate-comfyui-1219.py` is unchanged: the existing gate already asserts the tokens
`v0.49.3`, `404`, `#18562`, `#18584`, `#18583` and `Conv3d`/`MiniMax3`.

## Check run after the last edit

```
$ python tools/gate-comfyui-1219.py
gate: OK - ComfyUI v0.49.3 404 and #18584/#18583 readbacks are present
gate_exit=0

$ python tools/check-docs.py --root .
check-docs: 297 markdown file(s) under ...
check-docs: 28 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```

Base before the edit: `python tools/gate-comfyui-1219.py` exited 1 naming all missing tokens
(`v0.49.3`, `#18562`, `#18584`, `#18583`); `python tools/check-docs.py --root .` exited 0.

## Limitation

No download, install, engine start, image generation or issue/PR state re-read was performed.
Every version, timestamp, tag sha and issue/PR state above is quoted from `NEWS-2026-12-19.md`
and `NEWS-2026-12-19b.md`.
