"""Graphics text: English images in, TIM pixels out (docs/re/graphics.md, skill references/graphics.md).

    python -X utf8 tools/gfx.py orig FILE TIM [--out PNG]      original TIM #TIM of FILE (sweep index) as RGBA PNG
    python -X utf8 tools/gfx.py render GROUP                   gfx/GROUP.tsv -> gfx/out/GROUP/*.png (+ diff check)
    python -X utf8 tools/gfx.py list                           every image the build will import

gfx/<group>.tsv columns: file, tim, class, en, rects ("x,y,w,h;.." areas the English may change; empty = whole
image), note. An image is gfx/out/<group>/<file with / -> _>_<tim>.png, RGBA, the TIM's size, drawn only in the
colours of the TIM's CLUT 0 (alpha 0 = the transparent entry). The build (insert.main -> apply) writes its pixels
in place: same TIM, same size, same palette, so no file moves; writecheck gets the pixel ranges from slots().
A pixel the same colour as the original keeps its original index (CLUTs repeat colours)."""
import argparse
import csv
import glob
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tim  # noqa: E402

REPO = os.path.normpath(os.path.join(HERE, ".."))
TREE = os.path.join(REPO, "work", "disc1", "tree")
GFX = os.path.join(REPO, "gfx")
FONTS = os.path.join(REPO, "fonts")


_OFFS = {}


def offsets(data):
    """TIM start offsets in tim.scan order, without decoding pixels (cached per content)."""
    h = hash(bytes(data))
    if h not in _OFFS:
        out, off = [], 0
        while off + 8 <= len(data):
            if _header_end(data, off):
                out.append(off)
                off = (_header_end(data, off) + 3) & ~3
            else:
                off += 4
        _OFFS[h] = out
    return _OFFS[h]


def _header_end(data, off):
    """End offset of a well-formed TIM at off (same rules as tim.parse), else 0."""
    if off + 8 > len(data) or struct.unpack_from("<I", data, off)[0] != 0x10:
        return 0
    flags = struct.unpack_from("<I", data, off + 4)[0]
    if flags & ~0xB or (flags & 7) > 3:
        return 0
    p = off + 8
    if flags & 8:
        if p + 12 > len(data):
            return 0
        blen, _, _, cw, ch = struct.unpack_from("<IHHHH", data, p)
        if blen != 12 + cw * ch * 2 or cw == 0 or ch == 0 or cw > 1024 or ch > 512 or p + blen > len(data):
            return 0
        p += blen
    elif (flags & 7) < 2:
        return 0
    if p + 12 > len(data):
        return 0
    blen, _, _, w16, h = struct.unpack_from("<IHHHH", data, p)
    if blen != 12 + w16 * h * 2 or w16 == 0 or h == 0 or w16 > 1024 or h > 512 or p + blen > len(data):
        return 0
    return p + blen


def find(data, k):
    """-> (info, image, clut [u16], pix_off, w16) of TIM #k in a 4-aligned scan of data (tim.scan order)."""
    offs = offsets(data)
    if k >= len(offs):
        raise KeyError(f"no TIM #{k}")
    _, info, img = tim.parse(data, offs[k])
    o = info["off"]
    flags = struct.unpack_from("<I", data, o + 4)[0]
    p, clut = o + 8, []
    if flags & 8:
        blen, _, _, cw, ch = struct.unpack_from("<IHHHH", data, p)
        clut = list(struct.unpack_from(f"<{cw * ch}H", data, p + 12))
        p += blen
    w16 = struct.unpack_from("<H", data, p + 8)[0]
    return info, img, clut, p + 12, w16


def key(rel, k):
    return f"{rel.replace('/', '_')}_{int(k):02d}"


def rows():
    """-> [(group, row dict)] from every gfx/*.tsv."""
    out = []
    for p in sorted(glob.glob(os.path.join(GFX, "*.tsv"))):
        g = os.path.splitext(os.path.basename(p))[0]
        with open(p, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["file"] and not r["file"].startswith("#"):
                    out.append((g, r))
    return out


def images():
    """-> [(rel, tim, png path)] for every row whose PNG exists."""
    out = []
    for g, r in rows():
        p = os.path.join(GFX, "out", g, key(r["file"], r["tim"]) + ".png")
        if os.path.exists(p):
            out.append((r["file"], int(r["tim"]), p))
    return out


def colour(c16):
    return tim._c15(c16)


def encode(png, data, k):
    """-> (pix_off, new pixel bytes) for TIM #k of data drawn as png."""
    info, orig, clut, po, w16 = find(data, k)
    img = Image.open(png).convert("RGBA")
    assert img.size == (info["w"], info["h"]), f"{png}: {img.size} != TIM {info['w']}x{info['h']}"
    bpp, w, h = info["bpp"], info["w"], info["h"]
    old = data[po:po + w16 * 2 * h]
    if bpp == 16:
        out = bytearray()
        for y in range(h):
            for x in range(w):
                r, g, b, a = img.getpixel((x, y))
                if (r, g, b, a) == orig.getpixel((x, y)):
                    out += old[(y * w + x) * 2:(y * w + x) * 2 + 2]
                else:
                    v = 0 if a < 128 else ((r >> 3) | (g >> 3) << 5 | (b >> 3) << 10) or 0x8000
                    out += struct.pack("<H", v)
        return po, bytes(out)
    n = 16 if bpp == 4 else 256
    pal = [colour(c) for c in clut[:n]]
    first = {}
    for i, c in enumerate(pal):
        first.setdefault(c if c[3] else (0, 0, 0, 0), i)
    idx = []
    bad = set()
    ipx, opx = img.load(), orig.load()
    for y in range(h):
        row = old[y * w16 * 2:(y + 1) * w16 * 2]
        for x in range(w):
            c = ipx[x, y]
            o = (row[x >> 1] >> ((x & 1) * 4)) & 15 if bpp == 4 else row[x]
            if c == opx[x, y]:
                idx.append(o)
                continue
            c = (0, 0, 0, 0) if c[3] == 0 else c
            if c not in first:
                bad.add(c)
                continue
            idx.append(first[c])
    assert not bad, f"{png}: {len(bad)} colours not in CLUT 0, e.g. {sorted(bad)[:4]}"
    if bpp == 8:
        return po, bytes(idx)
    return po, bytes(idx[i] | idx[i + 1] << 4 for i in range(0, len(idx), 2))


def apply(blob):
    """Build step (insert.main): write every gfx image into blob(rel). -> number of images."""
    n = 0
    for rel, k, png in images():
        b = blob(rel)
        po, pix = encode(png, bytes(b), k)
        b[po:po + len(pix)] = pix
        n += 1
    return n


def slots():
    """-> {rel: [(lo, hi)]} pixel-data ranges apply may change (offsets in the pristine file)."""
    out = {}
    for rel, k, _ in images():
        data = open(os.path.join(TREE, rel), "rb").read()
        info, _, _, po, w16 = find(data, k)
        out.setdefault(rel, []).append((po, po + w16 * 2 * info["h"]))
    return out


def original(rel, k):
    """-> RGBA image of TIM #k (CLUT 0)."""
    return find(open(os.path.join(TREE, rel), "rb").read(), k)[1]


def palette(rel, k):
    """-> opaque CLUT-0 colours of TIM #k."""
    info, _, clut, _, _ = find(open(os.path.join(TREE, rel), "rb").read(), k)
    return [c for c in (colour(v) for v in clut[:16 if info["bpp"] == 4 else 256]) if c[3]]


def snap(img, pal, cut=128):
    """Map an RGBA drawing onto the palette: alpha < cut -> transparent, else the nearest colour."""
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    src, dst = img.load(), out.load()
    cache = {}
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = src[x, y]
            if a < cut:
                continue
            c = cache.get((r, g, b))
            if c is None:
                c = cache[(r, g, b)] = min(pal, key=lambda p: (p[0] - r) ** 2 + (p[1] - g) ** 2 + (p[2] - b) ** 2)
            dst[x, y] = c
    return out


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def fit_lines(draw, lines, fnt_name, box_w, box_h, start, stroke, gap=0.9):
    """Largest size <= start at which every line fits box_w and the stack fits box_h."""
    for size in range(start, 6, -1):
        f = font(fnt_name, size)
        ws = [draw.textbbox((0, 0), t, font=f, stroke_width=stroke) for t in lines]
        if max(b[2] - b[0] for b in ws) <= box_w and size * gap * len(lines) <= box_h:
            return f, size
    raise ValueError(f"{lines} do not fit {box_w}x{box_h}")


def banner(row, orig, pal):
    """Brush lettering over a transparent sprite (battle turn banners): white fill, dark outline, centred on the
    original ink's box. `en` lines split at '|'."""
    box = orig.getchannel("A").getbbox() or (0, 0, orig.width, orig.height)
    img = Image.new("RGBA", orig.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lines = row["en"].split("|")
    bw, bh = orig.width - 16, box[3] - box[1]
    f, size = fit_lines(d, lines, "KaushanScript-Regular.ttf", bw, bh, 96, 4)
    lh = size * 0.95
    top = (box[1] + box[3]) / 2 - lh * len(lines) / 2
    for i, t in enumerate(lines):
        d.text((orig.width / 2, top + lh * (i + 0.5)), t, font=f, anchor="mm", fill=(255, 255, 255, 255),
               stroke_width=4, stroke_fill=(48, 48, 48, 255))
    return snap(img, pal)


CLASSES = {"banner": banner}


def rects(spec, size):
    if not spec:
        return [(0, 0) + size]
    return [tuple(int(v) for v in r.split(",")) for r in spec.split(";")]


def outside(a, b, rs):
    """Pixels that differ between a and b outside every rect."""
    pa, pb = a.load(), b.load()
    n = 0
    for y in range(a.height):
        for x in range(a.width):
            if pa[x, y] != pb[x, y] and not any(rx <= x < rx + rw and ry <= y < ry + rh for rx, ry, rw, rh in rs):
                n += 1
    return n


def render(group):
    out_dir = os.path.join(GFX, "out", group)
    os.makedirs(out_dir, exist_ok=True)
    bad = 0
    for g, r in rows():
        if g != group:
            continue
        orig = original(r["file"], int(r["tim"]))
        img = CLASSES[r["class"]](r, orig, palette(r["file"], int(r["tim"])))
        n = outside(orig, img, rects(r.get("rects", ""), orig.size))
        if n:
            print(f"  {r['file']}#{r['tim']}: {n} pixels changed outside the rects")
            bad += 1
        p = os.path.join(out_dir, key(r["file"], r["tim"]) + ".png")
        img.save(p)
        print(p)
    return 1 if bad else 0


def _selftest():
    import tempfile
    rel, k = "DAT/TIM/MIKATA.TIM", 0
    data = open(os.path.join(TREE, rel), "rb").read()
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "x.png")
        original(rel, k).save(p)
        po, pix = encode(p, data, k)  # the original image re-encodes to its own bytes
        assert data[po:po + len(pix)] == pix
    ads = open(os.path.join(TREE, "DATS/ADV/ADVSYS.MFP"), "rb").read()
    assert offsets(ads) == [i["off"] for i, _ in tim.scan(ads)]  # header walk = tim.scan numbering
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("orig")
    o.add_argument("file")
    o.add_argument("tim", type=int)
    o.add_argument("--out")
    sub.add_parser("render").add_argument("group")
    sub.add_parser("list")
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "orig":
        original(a.file, a.tim).save(a.out or key(a.file, a.tim) + ".png")
    elif a.cmd == "render":
        sys.exit(render(a.group))
    elif a.cmd == "list":
        for rel, k, p in images():
            print(rel, k, p)
    else:
        _selftest()
