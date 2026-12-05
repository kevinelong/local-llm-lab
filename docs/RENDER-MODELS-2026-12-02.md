# Render models: what a picture row has to declare

Started 2026-12-02. The colour-fidelity half was added **2026-12-05** by row
`the-gradient-probe-fails-first`: `tools/gradient-probe.py`, graded in
`docs/evidence/the-gradient-probe-fails-first.md`. Nothing in this note is a claim about a generator
until a generator has been graded, and none has.

## 1. Why a render row needs a colour section

A render-model row here has been judged by what the picture *shows* - does the diagram carry its
labels, does the same prompt at the same seed give the same bytes - and never by what the file says
about its own colour. Those are different questions, and a photograph hides the difference:

| what the row sees | what the file can be doing |
|---|---|
| a plausible picture | tagged Display P3, written with sRGB numbers: right-looking, wrong everywhere |
| a plausible picture | no ICC profile at all: the viewer guesses, and a wide-gamut file is rendered dull |
| a clean edge | 6-bit output dressed as 8: the ramp steps, the photograph does not show it |
| a smooth ramp | dithered noise over a coarse ramp: the mean is right, the structure is not |

The fixes are in three different places - the encoder's colour management, its bit depth, and its
dithering - so a single "colour: fail" is not actionable. A ramp separates them; a photograph does
not, which is why this instrument exists before the pictures are trusted.

## 2. Three defects, three fixes

| symptom on a ramp | mechanism | where the fix goes | verdict |
|---|---|---|---|
| every code reads away from the intended colour, smoothly, with the full complement of distinct codes | the bytes and the profile disagree: a P3 tag over sRGB numbers, or the tag was dropped | colour management in the encoder | `profile` |
| long plateaus and few distinct codes; the mean delta can look almost fine | quantisation coarser than 8 bits (a 6-bit path, a narrow ramp, a lossy rounding) | bit depth, or a real dither, or the range | `banding` |
| codes oscillate around the ideal, stepping backwards on a rising ramp | a dither over a coarse ramp, which hides banding in a photograph | produce more levels instead of noise | `dither` |

Verdict precedence is *profile*, then *banding*, then *dither*: a file with the wrong profile has no
meaningful pixels to grade, and a banded file is banded whatever its dither says. Each test's
individual result is reported beside the verdict, so nothing is hidden by the ordering.

## 3. The probe

`python tools/gradient-probe.py --apply GALLERY` writes two files:

- `gradient-probe-p3.png` - **1024x64, RGB, 8 bit, non-interlaced**, a horizontal ramp that is constant
  down every row, carrying an **iCCP** chunk with a Display P3 matrix/TRC profile.
- `gradient-probe-p3.json` - the reference: the ramp definition, the profile's hash and colorants, the
  matrices used, the tolerances, and per column the **sRGB codes the colour should read as** and the
  **P3 bytes written**. The pinned bytes are also what makes a `--ref` checkable rather than trusted.

The ramp's intended colour is an sRGB triple per column, `(t, 0.35 + 0.50t, 0.55 + 0.35t)`, and the file
stores those colours **encoded in P3**. Both spaces contain every pixel, so nothing clips and the
reference is exact rather than conditional on a gamut mapping. sRGB and P3 share a white point and a
transfer curve, which means a *neutral* ramp would read identically in either space - the ramp is
deliberately coloured so that a swapped profile cannot cancel out. The red channel carries the largest
P3/sRGB difference here (up to ~49 codes); green and blue differ by only a few, so red is the axis that
catches a swap.

Grading decodes the PNG **through its own profile**, parsed from the file: device codes -> TRC ->
linear device RGB -> PCS XYZ (D50) -> linear sRGB -> sRGB codes, compared with the intent. The D50
adaptation cancels between the two matrices, so this equals the D65-domain arithmetic; it is written in
the PCS domain because that is what the ICC profile states. Parsing the file rather than using a
constant matrix is the whole point: a constant would agree with our own encoder by construction, and
would therefore pass the defect it exists to catch.

The profile is generated, not copied: P3 primaries and D65 white point, Bradford-adapted to the D50 PCS,
with the sRGB transfer function as an ICC `parametricCurveType` type 3. Nothing Apple ships is
redistributed. The tag is not compared by hash - a legitimate Apple profile has different bytes for the
same transform - so it is compared semantically, by sampling colorants and curve (tolerance 0.004 and
0.006; the generated profile measures 0.00001 and 0.000004, the sRGB control 0.093).

```text
python tools/gradient-probe.py --selftest           # plants each defect, asserts the verdict, prints deltas
python tools/gradient-probe.py --apply GALLERY      # writes the probe and its reference JSON
python tools/gradient-probe.py --check IMAGE --ref GALLERY/gradient-probe-p3.json
```

`--check` exits 0 on `ok` and 1 on any failure, so it is a gate. A file it cannot read - truncated,
16 bit, interlaced, not a PNG - is **refused with exit 2 and the reason**, never graded as a defect of
the render: a tool that cannot see a file must not call it wrong.

Tolerances, and where each number comes from:

| field | value | where it comes from |
|---|---|---|
| `delta_lsb` | 3.0 | the measured 8-bit encoding floor of this ramp is **1.91 LSB max, 0.32 mean**; a correct render must clear it, and the acceptance defect reads 49.4 |
| `run_factor` | 2.0 | a run twice as long as the probe's own bytes force cannot be 8-bit quantisation |
| `level_ratio` | 0.6 | fewer distinct codes than 60 % of the probe's is the same defect, stated in the code domain |
| `dither_reversals` | 0.15 | a correct 8-bit ramp reverses **0** times; an alternating dither reverses on ~50 % of steps |

## 4. What a picture row must declare

| field | how to read it | why |
|---|---|---|
| profile, as the file carries it | `--check` names the description and the sha256 of the iCCP chunk | a row that cannot say which profile its bytes are in cannot be compared with another row |
| gamut and bit depth | from the same parse: `RGB` 8 bit, or wider/deeper | 16-bit and 8-bit files are not the same instrument, and the probe reads only 8 |
| verdict and per-channel delta | `--check`, the three numbers per channel | a pass at 0.4 LSB and a pass at 2.9 LSB are different claims about an encoder |
| the reference the row was graded against | the JSON's own hash | a gallery graded against an older probe is not comparable with one graded today |

A row that quotes a render rate or a prompt score without these is not measuring the same file twice,
and the difference is invisible in the picture.

## 5. Measured here (2026-12-05, branch `plan/the-gradient-probe-fails-first`)

`python tools/gradient-probe.py --selftest` -> **exit 0, 15 checks pass**. No model was loaded, no
inference was run: this is an instrument and its planted defects.

| planted file | verdict | measured per-channel delta, mean_abs / max (LSB) | structure |
|---|---|---|---|
| the probe itself | `ok` | R 0.42/1.91, G 0.26/0.53, B 0.27/0.57 | distinct 214/131/94, runs 8/9/12 - identical to the reference bytes |
| P3 tag, sRGB bytes | `profile` | R **11.89/49.35**, G 1.18/2.29, B 2.86/4.82 | 256/129/91 distinct: full range, so **not** banding |
| sRGB tag, P3 bytes | `profile` | - | the wrong-profile branch, from the other side |
| 6-bit quantised | `banding` | R 2.08/7.89, G 1.56/3.62, B 1.58/3.82 | runs **32/33/45** against 8/9/12; 54/33/24 distinct against 214/131/94 |
| dithered +-1 | `dither` | small | **512** reversals per channel against 0 |
| no iCCP chunk | `profile` | measured as if sRGB, announced | no tag to verify |
| Pillow-written RGB and RGBA, same bytes | `ok` | 1.91/0.53/0.57 max | a foreign encoder's adaptive filtering decodes identically |

Independent colour management: **Pillow 12.2.0 / lcms** opens the generated profile, identifies it as a
matrix-shaper, and converts the ramp within **0.55 LSB** of this decoder - on the constructed pixels and
on the file read back from disk. Pillow is not required to run the tool; when it is absent `--selftest`
prints `SKIP independent-cms` and says why, rather than passing quietly.

## 6. Limits, and what is owed

- **8-bit only.** A 16-bit probe needs a different banding rule (its runs are legitimate), so a 16-bit
  file is refused rather than graded with the wrong yardstick.
- **Matrix/TRC profiles only.** A LUT-based display profile (`mft1`/`mft2`) is refused with a reason;
  this probe has no table interpolator, and pretending otherwise would grade a file through a transform
  it does not have.
- **The dither rule is a structure test**, not a psychovisual one: it counts steps against the ramp's
  direction. A stochastic dither with a very small amplitude may pass as `ok` while still costing
  precision; the per-channel delta is the number to read then.
- **No generator has been graded yet.** The instrument's failure modes are proven against planted
  defects on this branch; applying it to a render model's output - and filing what it finds as a row -
  is the next step, not something this note has done.
- The profile is written with rendering intent 0 and no LUTs, so "what the profile implies" here means
  the colorimetric transform, which is the only one a matrix/TRC profile defines.
