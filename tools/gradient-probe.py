"""gradient-probe.py - a synthetic gradient is rendered, decoded and compared, so banding and a wrong
profile are a red test rather than an opinion.

Three defects hide in a smooth ramp, and they need different fixes, which is why the probe separates
them instead of reporting one number:

  * a dropped or wrong colour profile - a file tagged Display P3 whose bytes are sRGB values, or a file
    with no profile at all. The colour is wrong everywhere, smoothly; the fix is in the encoder.
  * banding - the ramp is quantised to fewer levels than 8 bits require. The mean delta can look fine
    while the picture steps; the fix is in the bit depth or the dither.
  * dithering - a render that oscillates around the ideal to hide banding. A photographic image hides
    this; a ramp does not, because a correct 8-bit ramp never steps backwards.

What the probe is:

  * 1024x64, RGB, 8 bit, a horizontal ramp, and an iCCP chunk carrying a Display P3 matrix/TRC profile
    this file builds itself (no Apple binary is redistributed: the profile is D50-adapted colourants
    plus the sRGB transfer curve as an ICC parametricCurveType, which is what Display P3 specifies).
  * the ramp's *intended* colour is an sRGB triple per column, (t, 0.35 + 0.50t, 0.55 + 0.35t). The file
    stores those colours *encoded in P3*, so every pixel is in both gamuts and nothing clips. The
    reference JSON therefore holds the sRGB codes the colour should read as, which is what a viewer
    that trusts the profile must produce.

Decoding uses the file's **own** profile, parsed here, so the comparison is against the values that
profile implies - not against a hard-coded matrix that would agree with our own encoder by construction.
The transform is device codes -> TRC -> linear device RGB -> PCS XYZ (D50) -> linear sRGB -> sRGB codes.
The D50 adaptation cancels between the two matrices, so this equals the D65-domain arithmetic; it is
written in the PCS domain because that is what the ICC profile actually states.

Usage:
  python tools/gradient-probe.py --selftest            # plant each defect, assert the verdict, print deltas
  python tools/gradient-probe.py --apply GALLERY       # write the probe image + reference JSON into GALLERY
  python tools/gradient-probe.py --check IMAGE [--ref JSON]
                                                       # grade a rendered ramp against the reference

Verdicts: "ok", "profile", "banding", "dither". --check exits 0 on ok and 1 on any failure, so it is
usable as a gate; --selftest exits 0 only when every planted defect was classified as intended.
--ref is checked, not trusted: it has to describe this probe's own bytes (the JSON pins them), and its
tolerances win. A file this probe cannot read - truncated, 16 bit, interlaced, not a PNG - is refused
with exit 2 and the reason, never graded as a failure of the render.

Only the standard library is used for the image and the colour: zlib for PNG, struct for ICC. Pillow is
not required; where it is installed --selftest additionally runs an independent CMS over the same
pixels, and says so when it cannot.
"""

import argparse
import hashlib
import json
import struct
import sys
import tempfile
import zlib
from pathlib import Path

WIDTH = 1024
HEIGHT = 64
PROBE_NAME = "gradient-probe-p3"

# ---------------------------------------------------------------- colour machinery
# Display P3 and sRGB primaries, both D65-referred; the ICC PCS is D50, so each is Bradford-adapted
# before its colorants go into a profile or a matrix.
P3_PRIMARIES = ((0.680, 0.320), (0.265, 0.690), (0.150, 0.060))
SRGB_PRIMARIES = ((0.640, 0.330), (0.300, 0.600), (0.150, 0.060))
D65 = (0.3127, 0.3290)
D50 = (0.3457, 0.3585)
BRADFORD = ((0.8951, 0.2664, -0.1614),
            (-0.7502, 1.7135, 0.0367),
            (0.0389, -0.0685, 1.0296))

# sRGB transfer function (IEC 61966-2-1), which Display P3 also specifies.
SRGB_LINEAR_SLOPE = 1.0 / 12.92
SRGB_LINEAR_LIMIT = 0.04045
SRGB_GAMMA = 2.4
SRGB_A = 1.0 / 1.055
SRGB_B = 0.055 / 1.055


def _mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3))
                 for i in range(3))


def _mv(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def _inv(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    if abs(det) < 1e-12:
        raise ValueError("singular matrix")
    return ((( e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det),
            (( f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det),
            (( d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det))


def _xy_to_xyz(x, y):
    return (x / y, 1.0, (1.0 - x - y) / y)


def _rgb_to_xyz(primaries, white):
    columns = [_xy_to_xyz(*p) for p in primaries]
    m = tuple(tuple(columns[j][i] for j in range(3)) for i in range(3))
    scale = _mv(_inv(m), _xy_to_xyz(*white))
    return tuple(tuple(m[i][j] * scale[j] for j in range(3)) for i in range(3))


def _bradford(src_white, dst_white):
    src = _mv(BRADFORD, src_white)
    dst = _mv(BRADFORD, dst_white)
    diag = ((dst[0] / src[0], 0.0, 0.0), (0.0, dst[1] / src[1], 0.0), (0.0, 0.0, dst[2] / src[2]))
    return _mul(_inv(BRADFORD), _mul(diag, BRADFORD))


_ADAPT = _bradford(_xy_to_xyz(*D65), _xy_to_xyz(*D50))
P3_TO_XYZ_D50 = _mul(_ADAPT, _rgb_to_xyz(P3_PRIMARIES, D65))
SRGB_TO_XYZ_D50 = _mul(_ADAPT, _rgb_to_xyz(SRGB_PRIMARIES, D65))
XYZ_D50_TO_SRGB = _inv(SRGB_TO_XYZ_D50)
D50_XYZ = _xy_to_xyz(*D50)


def srgb_decode(v):
    """sRGB code value 0..1 -> linear light."""
    return v / 12.92 if v <= SRGB_LINEAR_LIMIT else ((v + 0.055) / 1.055) ** SRGB_GAMMA


def srgb_encode(x):
    """Linear light -> sRGB code value 0..1, clipped."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1.0 / SRGB_GAMMA) - 0.055


# ---------------------------------------------------------------- the ICC profile we write
def _s15(x):
    return struct.pack(">i", int(round(x * 65536.0)))


def _s15_read(data, offset):
    return struct.unpack_from(">i", data, offset)[0] / 65536.0


def _text_tag(text):
    """ICC 'desc' tag, v4 layout: ASCII count, the string, then fixed fields we leave zero."""
    raw = text.encode("ascii") + b"\0"
    return b"desc" + b"\0" * 4 + struct.pack(">I", len(raw)) + raw + b"\0" * (4 * 3 + 2 + 1 + 67)


def _xyz_tag(value):
    return b"XYZ " + b"\0" * 4 + b"".join(_s15(c) for c in value)


def _para_tag(function_type, params):
    return (b"para" + b"\0" * 4 + struct.pack(">HH", function_type, 0)
            + b"".join(_s15(p) for p in params))


def _profile_bytes(description, matrix):
    """One ICC v4 matrix/TRC display profile: D50-adapted colorants, the sRGB curve, and a chad tag.

    Parameter order in a parametricCurveType is (g, a, b, c, d) - exponent first. Getting that wrong is
    silent: the curve still parses, and every mid-tone reads white.
    """
    trc = _para_tag(3, (SRGB_GAMMA, SRGB_A, SRGB_B, SRGB_LINEAR_SLOPE, SRGB_LINEAR_LIMIT))
    chad = (b"sf32" + b"\0" * 4
            + b"".join(_s15(_ADAPT[i][j]) for i in range(3) for j in range(3)))
    tags = [
        (b"desc", _text_tag(description)),
        (b"cprt", _text_tag("Public domain: generated by tools/gradient-probe.py")),
        (b"wtpt", _xyz_tag(D50_XYZ)),
        (b"chad", chad),
        (b"rXYZ", _xyz_tag([matrix[i][0] for i in range(3)])),
        (b"gXYZ", _xyz_tag([matrix[i][1] for i in range(3)])),
        (b"bXYZ", _xyz_tag([matrix[i][2] for i in range(3)])),
        (b"rTRC", trc), (b"gTRC", trc), (b"bTRC", trc),
    ]
    tags.sort(key=lambda tag: tag[0])
    table = b""
    body = b""
    offset = 128 + 4 + 12 * len(tags)
    for signature, payload in tags:
        table += signature + struct.pack(">II", offset + len(body), len(payload))
        body += payload + b"\0" * ((4 - len(payload) % 4) % 4)
    header = bytearray(128)
    struct.pack_into(">I", header, 0, offset + len(body))
    struct.pack_into(">I", header, 8, 0x04300000)          # ICC 4.3
    header[12:16] = b"mntr"                                # display device profile
    header[16:20] = b"RGB "
    header[20:24] = b"XYZ "
    struct.pack_into(">6H", header, 24, 2026, 12, 5, 0, 0, 0)
    header[36:40] = b"acsp"
    header[40:44] = b"MSFT"
    struct.pack_into(">3i", header, 68, *[int(round(c * 65536)) for c in D50_XYZ])
    header[80:84] = b"none"
    return bytes(header) + struct.pack(">I", len(tags)) + table + body


def build_p3_profile(description="Display P3 (gradient probe)"):
    """The probe's profile: Display P3, as the ICC states it."""
    return _profile_bytes(description, P3_TO_XYZ_D50)

def build_srgb_profile(description="sRGB (gradient probe control)"):
    """The same construction with sRGB primaries - the control the profile test must reject."""
    return _profile_bytes(description, SRGB_TO_XYZ_D50)

# ---------------------------------------------------------------- reading an ICC profile
class ProfileError(ValueError):
    """The profile cannot be turned into a transform; the reason is the message."""


def _parse_xyz(data):
    if data[:4] != b"XYZ ":
        raise ProfileError("tag is %r, not XYZ" % data[:4])
    return tuple(_s15_read(data, 8 + 4 * i) for i in range(3))


def _curve_from_tag(data):
    signature = data[:4]
    if signature == b"para":
        function_type = struct.unpack_from(">H", data, 8)[0]
        count = {0: 1, 1: 3, 2: 4, 3: 5, 4: 7}.get(function_type)
        if count is None:
            raise ProfileError("parametricCurveType %d is not defined" % function_type)
        return _para_curve(function_type, [_s15_read(data, 12 + 4 * i) for i in range(count)])
    if signature == b"curv":
        count = struct.unpack_from(">I", data, 8)[0]
        if count == 0:
            return lambda v: v
        if count == 1:
            gamma = struct.unpack_from(">H", data, 12)[0] / 256.0
            return lambda v, g=gamma: max(v, 0.0) ** g
        return _table_curve([struct.unpack_from(">H", data, 12 + 2 * i)[0] / 65535.0
                             for i in range(count)])
    raise ProfileError("transfer curve type %r is not supported" % signature)


def _para_curve(function_type, p):
    if function_type == 0:
        g, = p
        return lambda v, g=g: max(v, 0.0) ** g
    if function_type == 1:
        g, a, b = p
        return lambda v, g=g, a=a, b=b: ((a * v + b) ** g if v >= -b / a else 0.0)
    if function_type == 2:
        g, a, b, c = p
        return lambda v, g=g, a=a, b=b, c=c: ((a * v + b) ** g + c if v >= -b / a else c)
    if function_type == 3:
        g, a, b, c, d = p
        return lambda v, g=g, a=a, b=b, c=c, d=d: ((a * v + b) ** g if v >= d else c * v)
    if function_type == 4:
        g, a, b, c, d, e, f = p
        return lambda v, g=g, a=a, b=b, c=c, d=d, e=e, f=f: (
            (a * v + b) ** g + e if v >= d else c * v + f)
    raise ProfileError("parametricCurveType %d is not defined" % function_type)


def _table_curve(table):
    last = len(table) - 1

    def curve(v):
        if v <= 0.0:
            return table[0]
        if v >= 1.0:
            return table[last]
        position = v * last
        low = int(position)
        frac = position - low
        return table[low] * (1.0 - frac) + table[min(low + 1, last)] * frac

    return curve


def parse_profile(data):
    """Turn ICC bytes into (description, matrix, curves). Raises ProfileError carrying the reason."""
    if len(data) < 132 or data[36:40] != b"acsp":
        raise ProfileError("not an ICC profile (no 'acsp' signature)")
    # ICC 4-character signatures are space-padded: an RGB profile states 'RGB ', not 'RGB'.
    device_class = data[12:16].decode("latin-1").strip()
    colour_space = data[16:20].decode("latin-1").strip()
    pcs = data[20:24].decode("latin-1").strip()
    if device_class not in ("mntr", "scnr"):
        raise ProfileError("device class %r is not a display or scanner profile" % device_class)
    if colour_space != "RGB":
        raise ProfileError("data colour space is %r, not RGB" % colour_space)
    if pcs != "XYZ":
        raise ProfileError("PCS is %r, not XYZ" % pcs)
    count = struct.unpack_from(">I", data, 128)[0]
    tags = {}
    for index in range(count):
        base = 132 + 12 * index
        signature = data[base:base + 4]
        offset, size = struct.unpack_from(">II", data, base + 4)
        if offset + size > len(data):
            raise ProfileError("tag %r runs past the end of the profile" % signature)
        tags[signature] = data[offset:offset + size]
    description = "unamed"
    if b"desc" in tags:
        raw = tags[b"desc"][12:].split(b"\0", 1)[0]
        description = raw.decode("latin-1", "replace")
    missing = [s for s in (b"rXYZ", b"gXYZ", b"bXYZ", b"rTRC", b"gTRC", b"bTRC") if s not in tags]
    if missing:
        raise ProfileError("matrix/TRC tags missing: %s"
                           % ", ".join(m.decode("latin-1") for m in missing))
    matrix = tuple(tuple(_parse_xyz(tags[sig])[i] for sig in (b"rXYZ", b"gXYZ", b"bXYZ"))
                   for i in range(3))
    curves = [_curve_from_tag(tags[sig]) for sig in (b"rTRC", b"gTRC", b"bTRC")]
    return {"description": description, "class": device_class, "pcs": pcs,
            "matrix": matrix, "curves": curves}


def profile_is_display_p3(parsed, colorant_tolerance=0.004, curve_tolerance=0.006):
    """Semantic test: the colorants and the transfer curve, not the bytes.

    Apple's Display P3 profile and this file's builder produce different bytes for the same transform,
    so a hash comparison would reject a perfectly good profile. The comparison is done by sampling.
    """
    colorant_dev = max(abs(parsed["matrix"][i][j] - P3_TO_XYZ_D50[i][j])
                       for i in range(3) for j in range(3))
    curve_dev = 0.0
    for v in range(256):
        x = v / 255.0
        reference = srgb_decode(x)
        for curve in parsed["curves"]:
            curve_dev = max(curve_dev, abs(curve(x) - reference))
    return colorant_dev <= colorant_tolerance and curve_dev <= curve_tolerance, colorant_dev, curve_dev


# ---------------------------------------------------------------- PNG, both directions
def _chunk(signature, payload):
    return (struct.pack(">I", len(payload)) + signature + payload
            + struct.pack(">I", zlib.crc32(signature + payload) & 0xFFFFFFFF))


def write_png(path, pixels, width, height, icc, comment=None):
    """pixels: one bytearray per row, each width*3 bytes."""
    raw = b"".join(b"\0" + bytes(row) for row in pixels)
    chunks = [_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))]
    if icc:
        chunks.append(_chunk(b"iCCP", b"Display P3\0\0" + zlib.compress(icc, 9)))
    if comment:
        chunks.append(_chunk(b"tEXt", b"Software\0" + comment.encode("latin-1")))
    chunks.append(_chunk(b"IDAT", zlib.compress(raw, 9)))
    chunks.append(_chunk(b"IEND", b""))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + b"".join(chunks))


class PngError(ValueError):
    """The file is not a PNG this probe can read; the reason is the message."""


class ReferenceError(ValueError):
    """A --ref JSON describes a different probe, so grading against it would measure nothing."""


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def read_png(path):
    """Decode an 8-bit non-interlaced RGB/RGBA PNG, checking every chunk's CRC."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise PngError("not a PNG (bad signature)")
    offset = 8
    header = None
    idat = b""
    icc = None
    present = []
    while offset + 8 <= len(data):
        length, signature = struct.unpack_from(">I4s", data, offset)
        if offset + 12 + length > len(data):
            raise PngError("chunk %r claims %d bytes but the file ends at %d: it is truncated"
                           % (signature.decode("latin-1"), length, len(data)))
        payload = data[offset + 8:offset + 8 + length]
        stored = struct.unpack_from(">I", data, offset + 8 + length)[0]
        if zlib.crc32(signature + payload) & 0xFFFFFFFF != stored:
            raise PngError("chunk %r fails its CRC: the file is damaged"
                           % signature.decode("latin-1"))
        offset += 12 + length
        present.append(signature.decode("latin-1"))
        if signature == b"IHDR":
            header = struct.unpack(">IIBBBBB", payload)
        elif signature == b"iCCP":
            _, rest = payload.split(b"\0", 1)
            if rest[0] != 0:
                raise PngError("iCCP compression method %d is not deflate" % rest[0])
            icc = zlib.decompress(rest[1:])
        elif signature == b"IDAT":
            idat += payload
        elif signature == b"IEND":
            break
    if header is None:
        raise PngError("no IHDR chunk")
    width, height, depth, colour_type, compression, filter_method, interlace = header
    if depth != 8:
        raise PngError("bit depth is %d; this probe compares 8-bit output" % depth)
    if colour_type not in (2, 6):
        raise PngError("colour type is %d; this probe needs RGB (2) or RGBA (6)" % colour_type)
    if interlace != 0:
        raise PngError("interlaced PNG; the probe reads only non-interlaced files")
    if compression != 0 or filter_method != 0:
        raise PngError("unsupported compression or filter method")
    bpp = 3 if colour_type == 2 else 4
    stride = width * bpp
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        raise PngError("IDAT does not inflate: %s" % exc)
    if len(raw) != (stride + 1) * height:
        raise PngError("pixel data is %d bytes, expected %d" % (len(raw), (stride + 1) * height))
    rows = []
    previous = bytearray(stride)
    position = 0
    for _ in range(height):
        kind = raw[position]
        line = bytearray(raw[position + 1:position + 1 + stride])
        position += stride + 1
        if kind == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif kind == 2:
            for i in range(stride):
                line[i] = (line[i] + previous[i]) & 0xFF
        elif kind == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + previous[i]) >> 1)) & 0xFF
        elif kind == 4:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                upleft = previous[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(left, previous[i], upleft)) & 0xFF
        elif kind != 0:
            raise PngError("filter type %d is not defined" % kind)
        rows.append(line)
        previous = line
    return {"width": width, "height": height, "colour_type": colour_type, "bpp": bpp,
            "rows": rows, "icc": icc, "chunks": present}


# ---------------------------------------------------------------- the probe and its reference
def ramp_target(t):
    """The colour the ramp asks for, in sRGB code values - all in gamut in both spaces."""
    return (t, 0.35 + 0.50 * t, 0.55 + 0.35 * t)


def srgb_unit_to_p3_bytes(target):
    """sRGB code values 0..1 -> the Display P3 codes that encode the same colour."""
    xyz = _mv(SRGB_TO_XYZ_D50, [srgb_decode(c) for c in target])
    linear_p3 = _mv(_inv(P3_TO_XYZ_D50), xyz)
    return [int(round(srgb_encode(v) * 255.0)) for v in linear_p3]


def decode_device_codes(codes, matrix, curves):
    """Device codes -> linear device RGB -> PCS XYZ -> linear sRGB -> sRGB codes."""
    linear = [curves[i](codes[i] / 255.0) for i in range(3)]
    linear_srgb = _mv(XYZ_D50_TO_SRGB, _mv(matrix, linear))
    return [min(255.0, max(0.0, srgb_encode(v) * 255.0)) for v in linear_srgb]


_COLUMNS = None


def probe_columns():
    """Every column's intent and its 8-bit encoding, once. Read-only: do not mutate."""
    global _COLUMNS
    if _COLUMNS is None:
        columns = []
        for x in range(WIDTH):
            t = x / (WIDTH - 1.0)
            target = ramp_target(t)
            columns.append({"x": x, "t": t,
                            "srgb": [c * 255.0 for c in target],
                            "p3": srgb_unit_to_p3_bytes(target)})
        _COLUMNS = columns
    return _COLUMNS


# The delta tolerance is the encoding floor plus a margin, not a round number: 8-bit P3 codes round to
# sRGB with up to 1.91 LSB of error here, and --selftest prints that floor every run.
TOLERANCES = {
    "delta_lsb": 3.0,
    "run_factor": 2.0,          # a run this many times longer than the probe's bytes force is banding
    "level_ratio": 0.6,         # fewer distinct codes than this share of the probe's is banding
    "dither_reversals": 0.15,   # this share of steps against the ramp's direction is dithering
}


def reference_document(profile_bytes, image_name):
    columns = probe_columns()
    return {
        "probe": PROBE_NAME,
        "tool": "tools/gradient-probe.py",
        "generated": "2026-12-05",
        "image": {"file": image_name, "width": WIDTH, "height": HEIGHT,
                  "bit_depth": 8, "colour_type": "RGB", "interlace": 0},
        "profile": {
            "description": "Display P3 (gradient probe)",
            "sha256": hashlib.sha256(profile_bytes).hexdigest(),
            "bytes": len(profile_bytes),
            "class": "mntr", "data_colour_space": "RGB", "pcs": "XYZ", "version": "4.3",
            "colorants_d50": [[round(P3_TO_XYZ_D50[i][j], 6) for j in range(3)] for i in range(3)],
            "white_point_d50": [round(c, 6) for c in D50_XYZ],
            "transfer": "sRGB (IEC 61966-2-1) as parametricCurveType 3",
        },
        "ramp": {
            "description": "horizontal, constant down every row",
            "target_space": "sRGB code values",
            "target": "t, 0.35 + 0.50*t, 0.55 + 0.35*t for t = x/(width-1)",
            "stored_space": "Display P3 code values, 8 bit, rounded",
        },
        "matrices": {
            "srgb_to_xyz_d50": [[round(v, 8) for v in row] for row in SRGB_TO_XYZ_D50],
            "p3_to_xyz_d50": [[round(v, 8) for v in row] for row in P3_TO_XYZ_D50],
        },
        "tolerances": TOLERANCES,
        "columns": {
            "x": [c["x"] for c in columns],
            "t": [round(c["t"], 6) for c in columns],
            "srgb_8bit": [[int(round(v)) for v in c["srgb"]] for c in columns],
            "p3_8bit": [c["p3"] for c in columns],
        },
    }


def write_probe(gallery):
    gallery = Path(gallery)
    gallery.mkdir(parents=True, exist_ok=True)
    profile = build_p3_profile()
    image_path = gallery / ("%s.png" % PROBE_NAME)
    row = bytearray()
    for column in probe_columns():
        row.extend(column["p3"])
    write_png(image_path, [bytearray(row) for _ in range(HEIGHT)], WIDTH, HEIGHT, profile,
              comment="tools/gradient-probe.py %s" % PROBE_NAME)
    reference = reference_document(profile, image_path.name)
    json_path = gallery / ("%s.json" % PROBE_NAME)
    json_path.write_text(json.dumps(reference, indent=1) + "\n", encoding="utf-8")
    return image_path, json_path, reference


# ---------------------------------------------------------------- grading
def _column_codes(png):
    """Row 0's RGB triples, plus how far the other rows stray from it."""
    width, height, bpp, rows = png["width"], png["height"], png["bpp"], png["rows"]
    first = rows[0]
    codes = [[first[bpp * x], first[bpp * x + 1], first[bpp * x + 2]] for x in range(width)]
    spread = 0
    for y in range(1, height):
        line = rows[y]
        for x in range(width):
            for c in range(3):
                spread = max(spread, abs(line[bpp * x + c] - codes[x][c]))
    return codes, spread


def _runs(series):
    longest = current = 1
    for i in range(1, len(series)):
        current = current + 1 if series[i] == series[i - 1] else 1
        longest = max(longest, current)
    return longest


def _reversals(series, ideal):
    """Steps that go against the direction the probe's own bytes take."""
    backward = 0
    for i in range(1, len(series)):
        direction = 1 if ideal[i] >= ideal[i - 1] else -1
        if (series[i] - series[i - 1]) * direction < 0:
            backward += 1
    return backward


def grade(image_path, reference=None):
    """Decode a PNG through its own profile and compare it with the probe's intent.

    A reference document, when given, is checked rather than trusted: it has to describe this probe's
    bytes. Its tolerances win, so a gallery graded against a pinned JSON is graded against that JSON.
    """
    image_path = Path(image_path)
    report = {"image": str(image_path), "failures": [], "notes": []}
    tolerances = dict(TOLERANCES)
    if reference is not None:
        if reference.get("probe") != PROBE_NAME:
            raise ReferenceError("the reference describes %r, not %r"
                                 % (reference.get("probe"), PROBE_NAME))
        pinned = reference.get("columns", {}).get("p3_8bit")
        if pinned != [c["p3"] for c in probe_columns()]:
            raise ReferenceError("the reference JSON carries different ramp bytes than this probe "
                                 "writes, so the comparison would be against a different image")
        report["reference"] = {
            "probe": PROBE_NAME,
            "p3_sha256": hashlib.sha256(json.dumps(pinned).encode()).hexdigest(),
        }
        for key, value in (reference.get("tolerances") or {}).items():
            if key in tolerances and isinstance(value, (int, float)):
                tolerances[key] = float(value)

    png = read_png(image_path)
    report["size"] = "%dx%d" % (png["width"], png["height"])
    report["chunks"] = png["chunks"]
    if png["width"] != WIDTH:
        report["failures"].append("width is %d columns, the probe is %d"
                                  % (png["width"], WIDTH))

    parsed = None
    profile_kind = "untagged"
    if png["icc"] is None:
        report["notes"].append("no iCCP chunk: measured as if the file were sRGB")
        matrix, curves = SRGB_TO_XYZ_D50, [srgb_decode] * 3
    else:
        try:
            parsed = parse_profile(png["icc"])
        except ProfileError as exc:
            report["failures"].append("the embedded profile cannot be used: %s" % exc)
            matrix, curves = SRGB_TO_XYZ_D50, [srgb_decode] * 3
            profile_kind = "unreadable"
        else:
            matrix, curves = parsed["matrix"], parsed["curves"]
            is_p3, colorant_dev, curve_dev = profile_is_display_p3(parsed)
            report["profile"] = {
                "description": parsed["description"],
                "sha256": hashlib.sha256(png["icc"]).hexdigest(),
                "colorant_deviation": round(colorant_dev, 6),
                "curve_deviation": round(curve_dev, 6),
            }
            if is_p3:
                profile_kind = "display-p3"
            elif colorant_dev < 0.02:
                profile_kind = "srgb-like"
            else:
                profile_kind = "other"

    codes, spread = _column_codes(png)
    report["row_spread"] = spread
    if spread > tolerances["delta_lsb"]:
        report["notes"].append("rows differ by up to %d codes: the ramp is not constant down its rows"
                               % spread)

    columns = probe_columns()
    count = min(len(codes), len(columns))
    decoded = [decode_device_codes(codes[x], matrix, curves) for x in range(count)]
    expected = [columns[x]["srgb"] for x in range(count)]

    per_channel = {}
    for c, name in enumerate("RGB"):
        deltas = [decoded[x][c] - expected[x][c] for x in range(count)]
        per_channel[name] = {
            "mean": round(sum(deltas) / len(deltas), 3),
            "mean_abs": round(sum(abs(d) for d in deltas) / len(deltas), 3),
            "max_abs": round(max(abs(d) for d in deltas), 3),
            "at": max(range(count), key=lambda x: abs(deltas[x])),
        }
    report["deltas_lsb"] = per_channel
    worst = max(per_channel[k]["max_abs"] for k in "RGB")

    # Structure is measured on the samples the file stores, so banding is a property of the pixels
    # rather than of the profile - and it is compared with the probe's own 8-bit bytes, because their
    # runs are already as long as 8-bit quantisation forces at the dark end of the ramp.
    structure = {}
    for c, name in enumerate("RGB"):
        series = [codes[x][c] for x in range(count)]
        ideal = [columns[x]["p3"][c] for x in range(count)]
        structure[name] = {
            "distinct": len(set(series)),
            "ideal_distinct": len(set(ideal)),
            "longest_run": _runs(series),
            "ideal_run": _runs(ideal),
            "allowed_run": _runs(ideal) + 1,
            "reversals": _reversals(series, ideal),
            "steps": count - 1,
        }
    report["structure"] = structure

    banding = any(s["longest_run"] > tolerances["run_factor"] * s["allowed_run"]
                  for s in structure.values())
    too_few = any(s["distinct"] < tolerances["level_ratio"] * s["ideal_distinct"]
                  for s in structure.values())
    dithering = any(s["reversals"] > tolerances["dither_reversals"] * s["steps"]
                    for s in structure.values())
    report["tests"] = {"profile_tagged_p3": profile_kind == "display-p3",
                       "profile_delta": worst > tolerances["delta_lsb"],
                       "banding": banding or too_few,
                       "dither": dithering}

    if profile_kind != "display-p3":
        verdict = "profile"
        report["failures"].append(
            "profile: %s; the probe is Display P3, and colour cannot be verified without it"
            % {"untagged": "the file carries no ICC profile",
               "srgb-like": "the file is tagged with an sRGB-like profile (%s)"
                            % (parsed["description"] if parsed else "?"),
               "unreadable": "the embedded profile is not usable",
               "other": "the embedded profile is neither Display P3 nor sRGB-like (%s)"
                        % (parsed["description"] if parsed else "?")}[profile_kind])
    elif banding or too_few:
        verdict = "banding"
        report["failures"].append(
            "banding: longest run %d codes against the %d the probe's own bytes force, and %s "
            "distinct codes against %d"
            % (max(s["longest_run"] for s in structure.values()),
               max(s["ideal_run"] for s in structure.values()),
               ", ".join(str(s["distinct"]) for s in structure.values()),
               max(s["ideal_distinct"] for s in structure.values())))
    elif dithering:
        verdict = "dither"
        report["failures"].append(
            "dither: %s steps against the ramp's direction"
            % ", ".join(str(s["reversals"]) for s in structure.values()))
    elif worst > tolerances["delta_lsb"]:
        verdict = "profile"
        report["failures"].append(
            "profile: tagged Display P3 but the pixels read %.1f codes away from the colour the ramp "
            "asks for, smoothly, with %s distinct codes - the bytes are not P3-encoded values"
            % (worst, ", ".join(str(s["distinct"]) for s in structure.values())))
    else:
        verdict = "ok"

    report["verdict"] = verdict
    return report


def format_report(report):
    lines = ["%s  %s" % (report["verdict"].upper(), report["image"])]
    if "profile" in report:
        lines.append("  profile %s (%s)" % (report["profile"]["description"],
                                           report["profile"]["sha256"][:16]))
    lines.append("  deltas LSB  " + "  ".join(
        "%s mean %+.2f mean_abs %.2f max %.2f@%d" % (k, report["deltas_lsb"][k]["mean"],
                                                     report["deltas_lsb"][k]["mean_abs"],
                                                     report["deltas_lsb"][k]["max_abs"],
                                                     report["deltas_lsb"][k]["at"])
        for k in "RGB"))
    lines.append("  structure   " + "  ".join(
        "%s distinct %d/%d run %d/%d rev %d" % (k, report["structure"][k]["distinct"],
                                                report["structure"][k]["ideal_distinct"],
                                                report["structure"][k]["longest_run"],
                                                report["structure"][k]["ideal_run"],
                                                report["structure"][k]["reversals"])
        for k in "RGB"))
    for note in report["notes"]:
        lines.append("  note: %s" % note)
    for failure in report["failures"]:
        lines.append("  FAIL %s" % failure)
    return "\n".join(lines)


# ---------------------------------------------------------------- the checks
def _pixel_floor():
    """How far a correct 8-bit encoding of this ramp lands from the intent, by construction."""
    worst = 0.0
    total = 0.0
    for column in probe_columns():
        decoded = decode_device_codes(column["p3"], P3_TO_XYZ_D50, [srgb_decode] * 3)
        for c in range(3):
            delta = abs(decoded[c] - column["srgb"][c])
            worst = max(worst, delta)
            total += delta
    return worst, total / (3.0 * WIDTH)


def _plant(gallery, name, *, values, tag):
    """Write a probe-shaped PNG with chosen bytes and a chosen profile."""
    row = bytearray()
    for triple in values:
        row.extend(triple)
    path = Path(gallery) / name
    write_png(path, [bytearray(row) for _ in range(HEIGHT)], WIDTH, HEIGHT, tag)
    return path


def selftest():
    ok = True
    columns = probe_columns()
    p3_values = [c["p3"] for c in columns]
    srgb_values = [[int(round(v)) for v in c["srgb"]] for c in columns]
    profile = build_p3_profile()
    srgb_profile = build_srgb_profile()

    floor_worst, floor_mean = _pixel_floor()
    print("8-bit encoding floor: max %.2f LSB, mean %.2f LSB (what a correct render must land inside)"
          % (floor_worst, floor_mean))

    parsed = parse_profile(profile)
    is_p3, colorant_dev, curve_dev = profile_is_display_p3(parsed)
    print("PASS profile-is-display-p3 colorant dev %.5f, curve dev %.6f, sha %s"
          % (colorant_dev, curve_dev, hashlib.sha256(profile).hexdigest()[:16]))
    if not is_p3:
        print("FAIL profile-is-display-p3 colorant dev %.5f curve dev %.6f"
              % (colorant_dev, curve_dev))
        ok = False
    srgb_is_p3, srgb_colorant, _ = profile_is_display_p3(parse_profile(srgb_profile))
    if srgb_is_p3:
        print("FAIL profile-rejects-srgb the sRGB profile was accepted as Display P3")
        ok = False
    else:
        print("PASS profile-rejects-srgb the sRGB control is not Display P3 (colorant dev %.3f)"
              % srgb_colorant)

    with tempfile.TemporaryDirectory(prefix="gradient-probe-") as folder:
        gallery = Path(folder)

        # 1. the probe itself
        image, _, reference = write_probe(gallery)
        report = grade(image, reference)
        print("")
        print(format_report(report))
        if report["verdict"] != "ok":
            print("FAIL probe-roundtrip expected ok, got %s" % report["verdict"])
            ok = False
        else:
            print("PASS probe-roundtrip verdict ok")
        worst = max(report["deltas_lsb"][k]["max_abs"] for k in "RGB")
        if worst > floor_worst + 1.0:
            print("FAIL probe-roundtrip max delta %.2f exceeds the encoding floor %.2f"
                  % (worst, floor_worst))
            ok = False
        else:
            print("PASS probe-roundtrip deltas inside the floor (max %.2f LSB)" % worst)
        if reference["columns"]["p3_8bit"] != p3_values:
            print("FAIL probe-roundtrip the reference JSON does not describe the pixels written")
            ok = False
        else:
            print("PASS probe-roundtrip reference JSON matches the pixels written")
        if read_png(image)["icc"] != profile:
            print("FAIL probe-roundtrip the iCCP chunk did not round-trip")
            ok = False
        else:
            print("PASS probe-roundtrip the profile survives write and read (%d bytes)"
                  % len(profile))

        # 2. the acceptance case: P3 tag, sRGB bytes
        wrong = _plant(gallery, "tagged-p3-srgb-bytes.png", values=srgb_values, tag=profile)
        report_wrong = grade(wrong, reference)
        print("")
        print(format_report(report_wrong))
        if report_wrong["verdict"] != "profile":
            print("FAIL tagged-p3-srgb-bytes expected profile, got %s" % report_wrong["verdict"])
            ok = False
        elif report_wrong["tests"]["banding"]:
            print("FAIL tagged-p3-srgb-bytes was also called banded: the defects are conflated")
            ok = False
        else:
            print("PASS tagged-p3-srgb-bytes verdict profile, not banding")
        wrong_delta = max(report_wrong["deltas_lsb"][k]["max_abs"] for k in "RGB")
        if wrong_delta < 20.0:
            print("FAIL tagged-p3-srgb-bytes delta %.2f is too small to be a profile error"
                  % wrong_delta)
            ok = False

        # 3. the reverse: P3 bytes behind an sRGB tag
        reverse = _plant(gallery, "tagged-srgb-p3-bytes.png", values=p3_values, tag=srgb_profile)
        report_reverse = grade(reverse, reference)
        if report_reverse["verdict"] != "profile":
            print("FAIL tagged-srgb-p3-bytes expected profile, got %s"
                  % report_reverse["verdict"])
            ok = False
        else:
            print("PASS tagged-srgb-p3-bytes verdict profile (tag %s)"
                  % report_reverse.get("profile", {}).get("description", "?"))

        # 4. banding: the right colour at 6 bits per channel
        banded = [[(v >> 2) << 2 for v in triple] for triple in p3_values]
        report_banded = grade(_plant(gallery, "banded-6bit.png", values=banded, tag=profile),
                              reference)
        print("")
        print(format_report(report_banded))
        if report_banded["verdict"] != "banding":
            print("FAIL banded-6bit expected banding, got %s" % report_banded["verdict"])
            ok = False
        else:
            print("PASS banded-6bit verdict banding, not profile")

        # 5. dithering: codes oscillate around the ideal, so the mean stays right
        dithered = [[min(255, max(0, v + (1 if x % 2 == 0 else -1))) for v in triple]
                    for x, triple in enumerate(p3_values)]
        report_dither = grade(_plant(gallery, "dithered.png", values=dithered, tag=profile),
                              reference)
        if report_dither["verdict"] != "dither":
            print("FAIL dithered expected dither, got %s" % report_dither["verdict"])
            ok = False
        else:
            print("PASS dithered verdict dither (%s reversals)"
                  % ", ".join(str(report_dither["structure"][k]["reversals"]) for k in "RGB"))

        # 6. no profile at all
        report_untagged = grade(_plant(gallery, "untagged.png", values=p3_values, tag=None),
                                reference)
        if report_untagged["verdict"] != "profile":
            print("FAIL untagged expected profile, got %s" % report_untagged["verdict"])
            ok = False
        else:
            print("PASS untagged verdict profile (no iCCP chunk)")

        # 7. a second CMS, and a foreign encoder's PNGs
        ok = _independent_cms(profile, columns, image, gallery) and ok

        # 8. --apply writes the two files --check reads
        applied_image, applied_json, _ = write_probe(gallery / "gallery")
        if applied_image.is_file() and applied_json.is_file():
            print("PASS apply-writes-two-files %s + %s (%d bytes of JSON)"
                  % (applied_image.name, applied_json.name, applied_json.stat().st_size))
        else:
            print("FAIL apply-writes-two-files")
            ok = False

    print("")
    print("PASS all checks" if ok else "FAILED")
    return 0 if ok else 1


def _independent_cms(profile, columns, image_path, gallery):
    """A second CMS is a second opinion on our own maths; it is announced when it is not there."""
    try:
        import io
        from PIL import Image, ImageCms
    except Exception as exc:                       # noqa: BLE001 - announced, not swallowed
        print("SKIP independent-cms (Pillow not importable: %s)" % exc)
        return True
    try:
        source = ImageCms.getOpenProfile(io.BytesIO(profile))
        target = ImageCms.createProfile("sRGB")
        transform = ImageCms.buildTransformFromOpenProfiles(
            source, target, "RGB", "RGB", renderingIntent=1)
        image = Image.new("RGB", (WIDTH, 1))
        image.putdata([tuple(c["p3"]) for c in columns])
        converted = ImageCms.applyTransform(image, transform)
        on_disk = Image.open(image_path)
        if on_disk.size != (WIDTH, HEIGHT) or on_disk.mode != "RGB":
            print("FAIL independent-cms the written file is %s %s, not RGB %dx%d"
                  % (on_disk.mode, on_disk.size, WIDTH, HEIGHT))
            return False
        if not on_disk.info.get("icc_profile"):
            print("FAIL independent-cms the written file carries no iCCP chunk")
            return False
        disk_profile = ImageCms.getOpenProfile(io.BytesIO(on_disk.info["icc_profile"]))
        disk_transform = ImageCms.buildTransformFromOpenProfiles(
            disk_profile, target, "RGB", "RGB", renderingIntent=1)
        disk_converted = ImageCms.applyTransform(on_disk, disk_transform)
    except Exception as exc:                      # noqa: BLE001
        print("FAIL independent-cms Pillow rejected the profile: %s" % exc)
        return False
    worst = 0.0
    worst_disk = 0.0
    for x, column in enumerate(columns):
        ours = decode_device_codes(column["p3"], P3_TO_XYZ_D50, [srgb_decode] * 3)
        theirs = converted.getpixel((x, 0))
        disk = disk_converted.getpixel((x, 0))
        worst = max(worst, max(abs(ours[k] - theirs[k]) for k in range(3)))
        worst_disk = max(worst_disk, max(abs(ours[k] - disk[k]) for k in range(3)))
    if worst_disk > 1.0:
        print("FAIL independent-cms the file on disk reads %.2f LSB from this decoder under Pillow"
              % worst_disk)
        return False
    if worst > 1.0:
        print("FAIL independent-cms Pillow and this decoder disagree by %.2f LSB" % worst)
        return False
    print("PASS independent-cms Pillow/ImageCms agrees within %.2f LSB over %d columns, and the "
          "file on disk within %.2f" % (worst, WIDTH, worst_disk))

    # A second *encoder* is a second test of the decoder: Pillow filters its rows adaptively, so a
    # file it writes exercises Sub, Up and Paeth on our side, and RGBA proves the 4-byte stride.
    foreign_ok = True
    for mode in ("RGB", "RGBA"):
        path = Path(gallery) / ("pillow-%s.png" % mode.lower())
        picture = Image.new(mode, (WIDTH, HEIGHT))
        if mode == "RGB":
            picture.putdata([tuple(c["p3"]) for c in columns] * HEIGHT)
        else:
            picture.putdata([tuple(c["p3"]) + (255,) for c in columns] * HEIGHT)
        picture.save(path, icc_profile=profile)
        foreign = grade(path)
        if foreign["verdict"] != "ok":
            print("FAIL foreign-encoder-%s a Pillow-written %s PNG grades %s"
                  % (mode.lower(), mode, foreign["verdict"]))
            foreign_ok = False
        else:
            print("PASS foreign-encoder-%s a Pillow-written %s PNG grades ok (chunks %s, deltas "
                  "%s)" % (mode.lower(), mode,
                           ",".join(sorted(set(foreign["chunks"]))),
                           " ".join("%.2f" % foreign["deltas_lsb"][k]["max_abs"] for k in "RGB")))
    return foreign_ok


# ---------------------------------------------------------------- CLI
def main(argv):
    parser = argparse.ArgumentParser(
        description="Render, decode and compare a Display-P3 gradient, so banding and a wrong "
                    "profile are a red test.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--selftest", action="store_true",
                       help="plant each defect and assert the verdict; exits 0 when all pass")
    group.add_argument("--apply", metavar="GALLERY",
                       help="write the probe image and its reference JSON into GALLERY")
    group.add_argument("--check", metavar="IMAGE",
                       help="grade IMAGE against the probe reference")
    parser.add_argument("--ref", metavar="JSON",
                        help="the reference JSON to compare against (optional; the probe's own "
                             "reference is regenerated when omitted)")
    parser.add_argument("--json", dest="json_out", metavar="PATH",
                        help="write the full report as JSON")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    try:
        return _run(args)
    except (PngError, ValueError) as exc:
        print("REFUSED %s" % exc)
        return 2
    except OSError as exc:
        print("ERROR %s" % exc)
        return 2


def _run(args):
    if args.apply:
        image, reference_path, reference = write_probe(args.apply)
        report = grade(image, reference)
        print("%s + %s" % (image, reference_path))
        print(format_report(report))
        if args.json_out:
            Path(args.json_out).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        return 0 if report["verdict"] == "ok" else 1

    reference = None
    if args.ref:
        reference = json.loads(Path(args.ref).read_text(encoding="utf-8"))
    report = grade(args.check, reference)
    print(format_report(report))
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return 0 if report["verdict"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
