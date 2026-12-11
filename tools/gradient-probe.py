#!/usr/bin/env python3
"""gradient-probe.py - banding and a wrong colour profile as a red test, not an opinion.

A smooth ramp exposes three defects at once: banding from 8-bit quantisation, a colour profile that was ignored,
and dithering a photographic render would hide. This tool writes the probe, reads it back, and - given any PNG -
says WHICH defect it has:

  profile   the tag and the bytes disagree: a P3-tagged file whose anchor patches hold sRGB values, or a file whose
            anchors are right for neither space. Reported as a profile failure, never as banding.
  banding   the ramp's steps are larger than 8-bit quantisation explains (the pixels were pushed through a quantiser,
            a dither that repeats, or a resize with nearest-neighbour).
  ok        anchors within tolerance of the P3 expectation and steps <= 1 per channel.

The probe is 1024x64: 896 px of a pure-red ramp (banding), then six 21 px anchor patches of the sRGB primaries and
white (profile). The anchors are what distinguish the two failures, because a monochrome ramp encodes identically in
sRGB and P3 - the bytes are the same, only the meaning differs.

Tag: a PNG `cICP` chunk, primaries 12 (Display P3), transfer 13 (sRGB), matrix 0, full range. iCCP is the other
accepted way to tag P3; this tool writes cICP and reads either cICP or nothing, and says so in the report rather than
assuming a viewer's behaviour.

Usage
  python tools/gradient-probe.py --selftest
  python tools/gradient-probe.py --apply --gallery <dir>
  python tools/gradient-probe.py --check <file.png> [--json <reference.json>]
"""
import argparse
import binascii
import json
import os
import struct
import sys
import zlib

W, H = 1024, 64
RAMP_W = 896
ANCHOR_NAMES = ["sRGB red", "sRGB green", "sRGB blue", "sRGB cyan", "sRGB magenta", "white"]
SRGB_PRIMARIES = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (0, 255, 255), (255, 0, 255), (255, 255, 255)]

# D65 sRGB <-> XYZ <-> Display P3 (linear), the standard matrices
SRGB_TO_XYZ = [
    [0.4123907992659595, 0.35758433938387796, 0.1804807884018343],
    [0.21263900587151036, 0.7151686787677559, 0.07219231536073371],
    [0.01933081871559185, 0.11919477979462599, 0.9505321522496607],
]
P3_TO_XYZ = [
    [0.4865709486482162, 0.26566769316909306, 0.1982172852343625],
    [0.2289745640697488, 0.6917385218365064, 0.079286914093745],
    [0.0, 0.04511338185890264, 1.043944368900976],
]


def matmul(m, v):
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]


def matinv(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    return [
        [(e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det],
        [(f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det],
        [(d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det],
    ]


def srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c):
    c = max(0.0, min(1.0, c))
    v = 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055
    return int(round(v * 255))


def srgb_to_p3(rgb):
    """The same colour, encoded in Display-P3 coordinates (what a P3-tagged PNG must contain)."""
    lin = [srgb_to_linear(c) for c in rgb]
    xyz = matmul(SRGB_TO_XYZ, lin)
    p3 = matmul(matinv(P3_TO_XYZ), xyz)
    return tuple(linear_to_srgb(c) for c in p3)


# ------------------------------------------------------------------ PNG (no deps)

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path, pixels, tag_p3=True):
    """8-bit RGB, row filter 0, plus a cICP chunk when tag_p3 (primaries 12 = Display P3, transfer 13)."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            raw.extend(pixels[y][x])
    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    if tag_p3:
        out += chunk(b"cICP", bytes([12, 13, 0, 1]))  # primaries P3, transfer sRGB, matrix identity, full range
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(out)


def read_png(path):
    """Returns (pixels, cicp_or_None). Unfilters all five PNG filter types."""
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"{path}: not a PNG")
    at, cicp, idat, w, h, depth, ctype = 8, None, bytearray(), None, None, None, None
    while at < len(data):
        (ln,) = struct.unpack(">I", data[at:at + 4])
        tag = data[at + 4:at + 8]
        body = data[at + 8:at + 8 + ln]
        at += 12 + ln
        if tag == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
        elif tag == b"cICP":
            cicp = tuple(body[:4])
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break
    if depth != 8 or ctype not in (2, 6):
        raise SystemExit(f"{path}: only 8-bit RGB/RGBA is supported (depth={depth} colour={ctype})")
    bpp = 3 if ctype == 2 else 4
    stride = w * bpp
    raw = zlib.decompress(bytes(idat))
    prev = bytearray(stride)
    rows = []
    pos = 0
    for _ in range(h):
        ft = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        rows.append([tuple(line[x * bpp:x * bpp + 3]) for x in range(w)])
        prev = line
    return rows, cicp


# ------------------------------------------------------------------ the probe

def probe_pixels(correct=True, quantise_levels=0):
    """896 px pure-red ramp + six anchor patches.

    correct=True writes the anchors in P3 coordinates (a correctly tagged file); correct=False writes the sRGB values
    under a P3 tag (the profile-ignored defect). quantise_levels>0 snaps the ramp to that many steps (banding).
    """
    px = [[(0, 0, 0) for _ in range(W)] for _ in range(H)]
    for y in range(H):
        for x in range(RAMP_W):
            v = int(round(x * 255 / (RAMP_W - 1)))
            if quantise_levels > 1:
                v = int(round(v * (quantise_levels - 1) / 255)) * 255 // (quantise_levels - 1)
            px[y][x] = (v, 0, 0)
        for k, base in enumerate(SRGB_PRIMARIES):
            colour = base if not correct else srgb_to_p3(base)
            for x in range(RAMP_W + k * 21, RAMP_W + (k + 1) * 21):
                px[y][x] = colour
    return px


def reference():
    return {
        "probe": "1024x64, 896 px pure-red ramp + 6 anchors x 21 px",
        "tag": {"chunk": "cICP", "primaries": 12, "transfer": 13, "matrix": 0, "full_range": 1,
                "meaning": "Display P3 primaries, sRGB transfer"},
        "anchors": [{"name": n, "srgb": list(s), "p3": list(srgb_to_p3(s))} for n, s in zip(ANCHOR_NAMES, SRGB_PRIMARIES)],
        "ramp": {"x_from": 0, "x_to": RAMP_W - 1, "expected_step": 255 / (RAMP_W - 1), "channel": "r"},
        "tolerance": 2,
    }


def measure(rows, cicp):
    """Per-channel deltas for the ramp, anchor deltas for the profile, and the largest step."""
    h = len(rows)
    w = len(rows[0])
    # ramp: the ideal value at x, measured at the middle row
    mid = h // 2
    ramp_delta = [0, 0, 0]
    steps = []
    for x in range(1, min(RAMP_W, w)):
        a, b = rows[mid][x - 1], rows[mid][x]
        for c in range(3):
            ramp_delta[c] = max(ramp_delta[c], abs(b[c] - a[c]) - 1)  # 1 is the 8-bit baseline step
        steps.append(abs(b[0] - a[0]))
    # anchors: compare to what the tag implies. If the values match sRGB instead of P3, the profile was ignored.
    ref = reference()
    anchor_vs_p3, anchor_vs_srgb = [], []
    for k, a in enumerate(ref["anchors"]):
        x = RAMP_W + k * 21 + 10
        if x >= w:
            continue
        px = rows[mid][x]
        anchor_vs_p3.append(max(abs(px[c] - a["p3"][c]) for c in range(3)))
        anchor_vs_srgb.append(max(abs(px[c] - a["srgb"][c]) for c in range(3)))
    profile_matches_srgb = anchor_vs_srgb and max(anchor_vs_srgb) <= 2 and max(anchor_vs_p3) > 2
    return {
        "ramp_max_step": max(steps) if steps else 0,
        "ramp_channel_delta": ramp_delta,
        "anchor_max_delta_vs_p3": max(anchor_vs_p3) if anchor_vs_p3 else None,
        "anchor_max_delta_vs_srgb": max(anchor_vs_srgb) if anchor_vs_srgb else None,
        "cicp": cicp,
        "profile_matches_srgb": bool(profile_matches_srgb),
    }


def classify(m):
    tol = reference()["tolerance"]
    tag_ok = m["cicp"] == (12, 13, 0, 1)
    if not tag_ok:
        return "profile", f"missing or non-P3 cICP tag: {m['cicp']!r} (expected (12, 13, 0, 1)); a viewer cannot know the space"
    if m["profile_matches_srgb"]:
        return "profile", ("the tag says Display P3 but the anchors hold sRGB values "
                           f"(delta vs sRGB {m['anchor_max_delta_vs_srgb']}, vs P3 {m['anchor_max_delta_vs_p3']}) - the profile was ignored")
    if m["anchor_max_delta_vs_p3"] is None or m["anchor_max_delta_vs_p3"] > tol:
        return "profile", f"anchors match neither space (vs P3 {m['anchor_max_delta_vs_p3']}, vs sRGB {m['anchor_max_delta_vs_srgb']})"
    if m["ramp_max_step"] > 1 + tol:
        return "banding", (f"largest ramp step {m['ramp_max_step']} > 1+tol: the pixels were quantised "
                           f"(channel delta {m['ramp_channel_delta']})")
    return "ok", (f"anchors within {m['anchor_max_delta_vs_p3']} of P3, ramp step {m['ramp_max_step']} "
                  f"(channel delta {m['ramp_channel_delta']})")


# ------------------------------------------------------------------ modes

def selftest():
    import tempfile
    tmp = tempfile.mkdtemp(prefix="gradient-probe-selftest-")
    ok = True

    cases = [
        ("correct P3 probe", probe_pixels(correct=True), True, "ok"),
        ("P3-tagged sRGB bytes", probe_pixels(correct=False), True, "profile"),
        ("banded ramp", probe_pixels(correct=True, quantise_levels=16), True, "banding"),
        ("untagged", probe_pixels(correct=True), False, "profile"),
    ]
    for name, px, tag, want in cases:
        path = os.path.join(tmp, name.replace(" ", "_") + ".png")
        write_png(path, px, tag_p3=tag)
        rows, cicp = read_png(path)
        m = measure(rows, cicp)
        got, why = classify(m)
        print(f"{name:24} -> {got:8} ramp_step={m['ramp_max_step']:>3} channel_delta={m['ramp_channel_delta']} "
              f"anchor_vs_p3={m['anchor_max_delta_vs_p3']} anchor_vs_srgb={m['anchor_max_delta_vs_srgb']}")
        print(f"{'':26}{why}")
        if got != want:
            ok = False

    # the reference JSON must carry the anchors the checker uses, so a person can read the expectation
    ref = reference()
    if len(ref["anchors"]) != 6 or ref["anchors"][0]["p3"] == ref["anchors"][0]["srgb"]:
        print("SELFTEST FAIL: reference anchors are wrong", file=sys.stderr)
        ok = False
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: correct=P3 ok, P3-tagged sRGB bytes=profile, quantised=banding, untagged=profile" if ok
          else "SELFTEST FAILED")
    return 0 if ok else 1


def apply(gallery):
    os.makedirs(gallery, exist_ok=True)
    png = os.path.join(gallery, "gradient-probe-p3.png")
    write_png(png, probe_pixels(correct=True), tag_p3=True)
    js = os.path.join(gallery, "gradient-probe-p3.json")
    with open(js, "w", encoding="utf-8", newline="\n") as f:
        json.dump(reference(), f, indent=1)
        f.write("\n")
    print(f"wrote {png}\nwrote {js}")
    return 0


def check(path, ref_path=None):
    rows, cicp = read_png(path)
    if ref_path:
        ref = json.load(open(ref_path, encoding="utf-8"))
        want = ref.get("tag", {})
        if cicp is not None and want:
            got = {"primaries": cicp[0], "transfer": cicp[1], "matrix": cicp[2], "full_range": cicp[3]}
            if any(want.get(k) != v for k, v in got.items() if k in want):
                print(f"PROFILE: tag {got} does not match the reference {want}")
                return 1
    m = measure(rows, cicp)
    verdict, why = classify(m)
    print(json.dumps({"verdict": verdict, "why": why, **m}, indent=1))
    return 0 if verdict == "ok" else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--gallery")
    ap.add_argument("--check")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.apply:
        if not a.gallery:
            print("--apply needs --gallery <dir>", file=sys.stderr)
            return 2
        return apply(a.gallery)
    if a.check:
        return check(a.check, a.json)
    print("need --selftest, --apply --gallery <dir>, or --check <file>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
