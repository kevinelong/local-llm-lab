# Evidence: colibri-v2-5-0-probe

Date: 2026-12-29. Row: `docs/rows/colibri-v2-5-0-probe.json`.

Reading-only probe: the Colibri v2.5.0 release object was read back over the GitHub API and the
install gate was recorded. **Nothing was downloaded (0 B), no installer was run, no engine was
started, no model was loaded.** No benchmark or inference was executed for this row.

## Claim-time release check

Before writing this file, at **2026-12-29T20:15:05Z**, the release list was re-read:

```
gh api 'repos/JustVugg/colibri/releases?per_page=10'
v2.5.0  2026-12-28T15:20:13Z  prerelease=false  95 assets  7,924,129,207 B
v2.4.0  2026-12-06T22:21:28Z  prerelease=false   6 assets    150,262,692 B
v2.3.0  2026-12-03T12:21:31Z  prerelease=false   6 assets    150,031,738 B
```

**No newer release exists at claim time**: v2.5.0 is the newest release (v2.4.0 is the previous
one, 22 days earlier), so the row's recorded version stands unchanged.

Release object read back with
`gh api repos/JustVugg/colibri/releases/tags/v2.5.0`:

- tag **v2.5.0** (annotated tag object `c2d1b248bfba6e23906093e9426dde676ae1a833`, target
  commitish `main`); URL <https://github.com/JustVugg/colibri/releases/tag/v2.5.0>.
- created **2026-12-28T11:34:12Z**, published **2026-12-28T15:20:13Z**, name `colibri v2.5.0`,
  `prerelease: false`.
- **95 assets**, total **7,924,129,207 B (7.38 GiB)**.

## What the release object carries (release body + asset list)

- **Desktop installers, unsigned.** `colibri-2.5.0-windows-x86_64-setup.exe` 44,781,795 B
  (42.71 MiB), `colibri-2.5.0-macos-arm64.dmg` 61,964,423 B (59.09 MiB),
  `colibri-2.5.0-linux-x86_64.deb` 184,065,374 B (175.54 MiB),
  `colibri-2.5.0-linux-aarch64.deb` 149,922,632 B, `colibri-2.5.0-linux-x86_64.AppImage`
  171,637,240 B (163.69 MiB), portable zips/tarballs, `install.ps1` / `install.sh`,
  `SHA256SUMS.txt`. The release body states the desktop app is **"Not signed yet."**
- **`colibri launch` auto engine packages.** 75 `colibri-engine-2.5.0-*` assets cover Windows,
  Linux x86_64, Linux aarch64 and macOS across CUDA 13, ROCm, Metal, Vulkan and CPU builds; the
  body states `colibri launch` picks the engine package this computer needs, measures backends,
  and can tune the engine without compiling anything. A single Windows CUDA package is
  ~150 MB: `colibri-engine-2.5.0-windows-x86_64-cuda-qwen38.zip` is 151,678,277 B (144.65 MiB).
- **New models named by the release:** **NemoChonk-Nano** (Mistral 5 Nano 95B-A7B: CPU, CUDA down
  to V100, HIP, Metal build, pictures, prefix store, experts read whole from disk);
  **Amazon Ergo 1.1T** (55B active: CPU/CUDA/Vulkan); **Tencent Hy4-Flash** (220B, 12B active:
  CPU, CUDA chain and Vulkan chain); **Qwen3-ASR** 1.7B and 0.6B behind
  `/v1/audio/transcriptions`.
- **Other body claims relevant here:** Qwen3.8 and Qwen4 on 4 GB and 8 GB cards keep the CUDA
  chain; Intel SYCL Qwen3.6; Apple Metal chain engines; DGX Spark GB10; AMD Windows ROCm engine
  packages; V100/Volta; OpenAI and Anthropic API additions (`n`, prompt arrays, `seed`,
  `cached_tokens`, reasoning budget); 47 contributors. These are release-note claims, not measured
  here.

## Download and disk gate

- **Nothing was downloaded for this row: 0 B.** No asset (installer, engine package or
  `SHA256SUMS.txt`) was fetched; no hash was verified from the release.
- Free disk measured on this box at 2026-12-29T20:15Z:
  **C: 124,494,180,352 B (~115.94 GiB) free**, **D: 37,959,069,696 B (~35.35 GiB) free**
  (`shutil.disk_usage`, Windows build).
- Size against that free disk: the whole 95-asset release is **7,924,129,207 B (7.38 GiB)**, which
  would leave ~108.6 GiB on C: or ~28.0 GiB on D: if every asset were fetched. A minimal Windows
  install pair - the desktop zip (`colibri-v2.5.0-windows-x86_64-cuda.zip`, 204,631,134 B =
  195.15 MiB) plus one CUDA engine package (151,678,277 B = 144.65 MiB) - is **~339.8 MiB
  (0.33 GiB)**. Disk space is therefore not the binding constraint; authorization and an unsigned
  installer are.
- Models the release names are separate downloads and were not sized here; no model was fetched.

## Gate decision

**Decision: NOT INSTALLED. Nothing was downloaded (0 B).** This is a deliberate gate, not a
failure:

1. The release ships **unsigned** desktop installers and a CLI; installing a desktop app or engine
   package is a system change, and the row's note and `NEWS-2026-12-29.md` (section 5 and
   shortlist item 4) keep both the download and the install gated on Kevin's explicit go-ahead.
   No silent install was attempted.
2. This is a probe row: reading the release object and recording the gate is a complete result.
3. The lab's resource gates are unchanged for any later run (one inference workload at a time,
   >= 9 GiB free physical, >= 8 GiB commit headroom, >= 0.5 GiB GPU free, WSL shut down when
   idle). No engine was started, so no gate was touched.
4. Unblocking action if Kevin wants a probe: explicit approval to download the Windows desktop zip
   (~195 MiB) and one `colibri launch` CUDA engine package (~145 MiB), then a declared run naming
   the installed version and the engine package chosen. The release names no 12 GB sm_120
   benchmark entry (its linked issues are P5200 #3662, Radeon 8060S #3647, Turing #3651/#3652), so
   a run here would be a first read on this RTX 5070 12 GB card.

## Limits

- Signature state is taken from the release body's "Not signed yet."; no installer or binary was
  fetched, so no independent signature check was done.
- Asset sizes, counts and timestamps are GitHub API metadata only; `SHA256SUMS.txt` was not
  downloaded or checked.
- No model, engine, desktop app or CLI was installed or run; no inference, no benchmark, no gate
  changed.

Gate: `python tools/gate-colibri-250.py` (exit 0 on this file) and
`python tools/check-docs.py --root .`.
