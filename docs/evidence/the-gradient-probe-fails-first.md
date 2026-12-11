# the-gradient-probe-fails-first

Row: `the-gradient-probe-fails-first`. A smooth ramp separates three defects that a photograph hides, and the row's
acceptance is that the tool writes the probe, reads it back, and reports **which** defect: a profile failure for a
P3-tagged file holding sRGB values, banding for quantised pixels.

## The probe

`tools/gradient-probe.py` writes a **1024x64** 8-bit PNG, no dependencies (its own PNG writer, reader and unfilter):

- **896 px** of a pure-red ramp `0..255` (banding);
- **six 21 px anchors** - the sRGB primaries, cyan, magenta and white - each encoded in **Display P3** coordinates
  (profile). A monochrome ramp encodes identically in sRGB and P3, so the anchors are what make "the profile was
  ignored" detectable at all;
- tag: a `cICP` chunk with primaries **12** (Display P3), transfer **13** (sRGB), matrix 0, full range.

The anchors are computed, not tabulated, through D65 sRGB -> XYZ -> P3:

| anchor | sRGB | P3 |
|---|---|---|
| sRGB red | (255, 0, 0) | (234, 51, 35) |
| sRGB green | (0, 255, 0) | (117, 251, 76) |
| sRGB blue | (0, 0, 255) | (0, 0, 245) |
| sRGB cyan | (0, 255, 255) | (117, 251, 253) |
| sRGB magenta | (255, 0, 255) | (234, 51, 247) |
| white | (255, 255, 255) | (255, 255, 255) |

## Selftest (exit 0), with the measured per-channel deltas

```
correct P3 probe         -> ok       ramp_step=  1 channel_delta=[0, 0, 0] anchor_vs_p3=0 anchor_vs_srgb=117
P3-tagged sRGB bytes     -> profile  ramp_step=  1 channel_delta=[0, 0, 0] anchor_vs_p3=117 anchor_vs_srgb=0
banded ramp              -> banding  ramp_step= 17 channel_delta=[16, 0, 0] anchor_vs_p3=0 anchor_vs_srgb=117
untagged                 -> profile  ramp_step=  1 channel_delta=[0, 0, 0] anchor_vs_p3=0 anchor_vs_srgb=117
SELFTEST OK
```

The two failures are separated by *which* measurement moved: a wrong profile moves the **anchors** (117 away from P3,
0 from sRGB), banding moves the **ramp step** (17 px per step, channel delta 16) and leaves the anchors alone. `ok`
requires both: anchors within 2 of P3 **and** ramp step <= 1 + tolerance.

## Applied and checked through the CLI

```
$ python tools/gradient-probe.py --apply --gallery renders/gradient-probe
wrote renders/gradient-probe\gradient-probe-p3.png
wrote renders/gradient-probe\gradient-probe-p3.json

$ python tools/gradient-probe.py --check renders/gradient-probe/gradient-probe-p3.png
verdict ok: anchors within 0 of P3, ramp step 1 (channel delta [0, 0, 0])     exit 0

$ python tools/gradient-probe.py --check renders/gradient-probe/wrong-profile-p3-tagged.png
verdict profile: the tag says Display P3 but the anchors hold sRGB values
                 (delta vs sRGB 0, vs P3 117) - the profile was ignored       exit 1
```

The gallery keeps both files: `gradient-probe-p3.png` (correct) and `wrong-profile-p3-tagged.png` (the defect the row
existed to catch), with the reference JSON beside them.

## Limit, stated rather than hidden

The tag is `cICP`, which libpng 1.6.45+ and recent viewers read; older readers ignore it and would see an untagged
image. The tool reports the tag it actually found (`cicp` in the JSON) and never assumes a viewer's behaviour; an
iCCP-tagged P3 file would be reported as "missing or non-P3 cICP tag", which is the correct answer for *this*
checker even if the file is well tagged for another one.
