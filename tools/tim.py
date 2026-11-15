"""PS1 TIM finder/decoder. `python tools/tim.py FILE.. --out DIR` writes every TIM found (4-aligned scan with a
strict header check) as DIR/<file>_<offset>.png and prints one line per image; used for the graphics-text sweep."""
import argparse
import os
import struct
import sys

from PIL import Image


def _c15(v, stp_black=True):
    r, g, b = (v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3
    a = 0 if v == 0 and stp_black else 255
    return (r, g, b, a)


def parse(data, off):
    """Return (end, info, image) for a TIM at off, or None if the bytes there are not a well-formed TIM."""
    if off + 8 > len(data) or struct.unpack_from("<I", data, off)[0] != 0x10:
        return None
    flags = struct.unpack_from("<I", data, off + 4)[0]
    if flags & ~0xB:
        return None
    pmode, has_clut = flags & 7, bool(flags & 8)
    if pmode > 3:
        return None
    p = off + 8
    clut = []
    if has_clut:
        if p + 12 > len(data):
            return None
        blen, _, _, cw, ch = struct.unpack_from("<IHHHH", data, p)
        if blen != 12 + cw * ch * 2 or cw == 0 or ch == 0 or cw > 1024 or ch > 512 or p + blen > len(data):
            return None
        clut = struct.unpack_from(f"<{cw * ch}H", data, p + 12)
        p += blen
    elif pmode < 2:
        return None
    if p + 12 > len(data):
        return None
    blen, _, _, w16, h = struct.unpack_from("<IHHHH", data, p)
    if blen != 12 + w16 * h * 2 or w16 == 0 or h == 0 or w16 > 1024 or h > 512 or p + blen > len(data):
        return None
    pix = data[p + 12:p + blen]
    w = {0: w16 * 4, 1: w16 * 2, 2: w16, 3: w16 * 2 // 3}[pmode]
    img = Image.new("RGBA", (w, h))
    px = img.load()
    pal = [_c15(c) for c in clut[:256]] if clut else []
    for y in range(h):
        row = pix[y * w16 * 2:(y + 1) * w16 * 2]
        for x in range(w):
            if pmode == 0:
                v = (row[x >> 1] >> ((x & 1) * 4)) & 15
                px[x, y] = pal[v] if v < len(pal) else (255, 0, 255, 255)
            elif pmode == 1:
                v = row[x]
                px[x, y] = pal[v] if v < len(pal) else (255, 0, 255, 255)
            elif pmode == 2:
                px[x, y] = _c15(struct.unpack_from("<H", row, x * 2)[0], False)
            else:
                px[x, y] = (row[x * 3], row[x * 3 + 1], row[x * 3 + 2], 255)
    info = dict(off=off, bpp=(4, 8, 16, 24)[pmode], w=w, h=h, cluts=len(clut) // (16 if pmode == 0 else 256) if clut else 0)
    return p + blen, info, img


def scan(data):
    off = 0
    while off + 8 <= len(data):
        r = parse(data, off)
        if r:
            end, info, img = r
            yield info, img
            off = (end + 3) & ~3
        else:
            off += 4


def _selftest():
    w16, h = 2, 2
    clut = struct.pack("<IHHHH", 12 + 32, 0, 0, 16, 1) + struct.pack("<16H", *([0x7FFF] + [0] * 15))
    img = struct.pack("<IHHHH", 12 + w16 * h * 2, 0, 0, w16, h) + bytes([0x10, 0x01] * 4)
    data = struct.pack("<II", 0x10, 8) + clut + img
    found = list(scan(b"\0" * 8 + data))
    assert len(found) == 1 and found[0][0]["off"] == 8 and found[0][0]["w"] == 8, found
    assert found[0][1].getpixel((0, 0))[:3] == (248, 248, 248)  # low nibble first
    assert found[0][1].getpixel((1, 0))[:3] == (0, 0, 0)
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        _selftest()
        sys.exit(0)
    for f in a.files:
        data = open(f, "rb").read()
        tag = f.replace("\\", "/").split("tree/")[-1].replace("/", "_")
        for info, img in scan(data):
            print(f"{tag} {info['off']:#x} {info['bpp']}bpp {info['w']}x{info['h']} cluts={info['cluts']}")
            if a.out:
                os.makedirs(a.out, exist_ok=True)
                img.save(os.path.join(a.out, f"{tag}_{info['off']:08x}.png"))
