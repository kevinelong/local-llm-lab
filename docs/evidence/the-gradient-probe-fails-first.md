# the-gradient-probe-fails-first - evidence

Date: 2026-12-05. Branch `plan/the-gradient-probe-fails-first` (worktree). No model was loaded, no
inference was run, no GPU gate was touched: this row is an instrument, its planted defects, and the
file it writes. Pillow 12.2.0 is installed here and is used as an *independent* CMS and an independent
encoder; the tool itself imports nothing outside the standard library.

## Acceptance, run in this worktree

| command | exit | what it printed |
|---|---|---|
| `python tools/gradient-probe.py --selftest` | **0** | `PASS all checks`, 15 checks; first line is the measured floor `8-bit encoding floor: max 1.91 LSB, mean 0.32 LSB` |
| `python tools/gradient-probe.py --apply .scratch-gp/gallery2` | **0** | wrote `gradient-probe-p3.png` (**2,533 B**) + `gradient-probe-p3.json` (**110,122 B**), graded itself `OK` |
| `python tools/gradient-probe.py --check <gallery>/gradient-probe-p3.png --ref <gallery>/gradient-probe-p3.json` | **0** | `OK`, deltas `R 0.42/1.91  G 0.26/0.53  B 0.27/0.57` mean_abs/max |
| `python tools/gradient-probe.py --check <gallery>/tagged-p3-srgb-bytes.png --ref <gallery>/gradient-probe-p3.json` | **1** | `PROFILE` - the acceptance case, and `tests.banding` is false |
| `python tools/check-docs.py --root .` | **0** | `check-docs: ok` (220 markdown files, 12 rows) |
| `python tools/check-rows.py --root . --quiet` | **0** | `OK 12 row(s)` |
| `python -m py_compile tools/gradient-probe.py` | **0** | - |

The gallery the acceptance names is whatever directory `--apply` is given; `.scratch-gp/gallery2` was
used here and removed afterwards, because a gallery of generated files is not evidence - the JSON pins
its own ramp bytes, the profile and its hash, so the probe regenerates identically anywhere.

## The acceptance case, verbatim

```
$ python tools/gradient-probe.py --check .scratch-gp/gallery2/tagged-p3-srgb-bytes.png --ref .scratch-gp/gallery2/gradient-probe-p3.json
PROFILE  .scratch-gp\gallery2\tagged-p3-srgb-bytes.png
  profile Display P3 (gradient probe) (add539450ba5eadd)
  deltas LSB  R mean -9.73 mean_abs 11.89 max 49.35@198  G mean +0.64 mean_abs 1.18 max 2.29@139  B mean +2.86 mean_abs 2.86 max 4.82@26
  structure   R distinct 256/214 run 5/8 rev 0  G distinct 129/131 run 9/9 rev 0  B distinct 91/94 run 12/12 rev 0
  FAIL profile: tagged Display P3 but the pixels read 49.4 codes away from the colour the ramp asks for, smoothly, with 256, 129, 91 distinct codes - the bytes are not P3-encoded values
$ echo $?
1
```

That file is the probe's own pixels *without* the P3 encoding: the profile tag is the probe's, the bytes
are the sRGB rail. The verdict is `profile` and the banding test is **false** - the structure is smooth
and uses the full 8-bit range (256 distinct red codes against the probe's 214), which is exactly why it
is not banding. Exit 1, so it is a red test.

## The planted defects, and what each measured

| planted file | verdict | deltas mean_abs / max, LSB (R, G, B) | structure it rested on |
|---|---|---|---|
| the probe itself | `ok` | 0.42/1.91, 0.26/0.53, 0.27/0.57 | distinct 214/131/94, runs 8/9/12 - identical to the reference bytes |
| P3 tag, sRGB bytes | `profile` | **11.89/49.35**, 1.18/2.29, 2.86/4.82 | 256/129/91 distinct, runs 5/9/12: full range, not banded |
| sRGB tag, P3 bytes | `profile` | - | the same defect from the other side (tag `sRGB (gradient probe control)`) |
| 6-bit quantised | `banding` | 2.08/7.89, 1.56/3.62, 1.58/3.82 | runs **32/33/45** against 8/9/12; 54/33/24 distinct against 214/131/94 |
| dithered +-1 per column | `dither` | small | **512** steps against the ramp's direction, per channel; a correct ramp reads 0 |
| no iCCP chunk | `profile` | measured as if sRGB, announced in `notes` | no tag to verify |

The two failures the row cares about are separated by *which test fired*, not by a threshold guess: the
profile case has the full code range and no long runs, the banding case has runs 4x the probe's own and a
quarter of its distinct codes.

## Refusals are refusals, not failures of the render

| file | exit | line |
|---|---|---|
| truncated PNG (400 B) | **2** | `REFUSED chunk 'iCCP' claims 356 bytes but the file ends at 400: it is truncated` |
| 16-bit PNG | **2** | `REFUSED bit depth is 16; this probe compares 8-bit output` |
| a `--ref` for another ramp | **2** | `REFUSED the reference JSON carries different ramp bytes than this probe writes, ...` |
| a missing path | **2** | `ERROR [Errno 2] No such file or directory: ...` |

CRC is checked per chunk, so a damaged file cannot decode into plausible garbage. A tool that cannot
see a file must not call it a wrong render, and exit 2 is how that is said.

## Independent colour management (Pillow 12.2.0 / lcms)

- `Pillow/ImageCms agrees within 0.55 LSB over 1024 columns, and the file on disk within 0.55` -
  the generated ICC profile is accepted by lcms, identified as a matrix-shaper, and its transform
  matches this decoder on the constructed pixels **and** on the PNG read back from disk.
- `foreign-encoder-rgb ... grades ok (deltas 1.91 0.53 0.57)` and `foreign-encoder-rgba ...` - files
  written by Pillow, whose rows are adaptively filtered and whose RGBA stride is 4 bytes, grade `ok`
  with the same deltas as the probe's own unfiltered file. That exercises the Sub/Up/Paeth unfilters
  and the RGBA path against a real encoder rather than against ourselves.
- The profile test is semantic, not a hash: colorants 0.00001 and curve 0.000004 from Display P3 for
  the probe's own profile, 0.093 for the sRGB control that must be rejected. Apple's own P3 profile
  would pass with different bytes; this one does not need to be redistributed.

## Two things that were wrong before they were right

1. **ICC `parametricCurveType` parameter order is `(g, a, b, c, d)` - exponent first.** Passing
   `(a, b, g, c, d)` still parses, and lcms still opens the profile, but every mid-tone reads white
   (128,128,128 -> 255,255,255). It was caught by the Pillow cross-check before the probe graded
   anything, and it is why that cross-check is in `--selftest` rather than in a note.
2. **A string replace in the editor matched its own output and deleted ~750 lines** of an untracked
   file, mid-edit. Nothing measured was lost - the run above is the rebuilt file, re-measured end to
   end - but the lesson is the one this lab keeps paying for: a content-addressed edit on a file that
   was never committed has one copy. The rebuild removed no capability; `--selftest` is what says so.

## What is fragile

- The banding thresholds are **self-referential**: a file is banded when its runs are longer than the
  probe's own bytes force (2x) or it uses fewer than 60 % of their distinct codes. That catches
  quantisation coarser than 8 bit; it cannot catch a render that is *smoother* than the reference, and
  it would need retuning if the ramp changed, because the floor (1.91 LSB max) is a property of this
  ramp's P3 encoding, not a constant of colour.
- `TOLERANCES.delta_lsb = 3.0` sits ~1.1 LSB above the measured floor. A render that lands between the
  floor and 3.0 passes; the acceptance defect is 49.4, so the margin to a false pass is large but the
  margin to a near-threshold proposal is not - print the floor before arguing about a 2.9.
- The dither test counts steps against the ramp's direction. A small-amplitude stochastic dither, or a
  dither applied before the final rounding, can pass as `ok`; the per-channel delta is then the number
  to read, and the verdict is not the whole story.
- `probe_columns()` returns a module-level cache and is documented read-only. Mutating an entry would
  poison every later grade in the same process; nothing does.
