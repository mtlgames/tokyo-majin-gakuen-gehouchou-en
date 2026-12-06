"""Group news: 瓦版 pages (DATY/SHOP/NEWS_D.MFP, 23 issues x 8 TIMs) -> English PNGs.

    python -X utf8 tools/gfx_news.py [N ..]   issues to build (default: every gfx/news/NN.txt); writes
                                              gfx/news.tsv, gfx/out/news/*.png, and for each issue
                                              work/gfx/tmp_news/pageNN_{jp,en}.png (stitched, for checking)

Page layout (issue N, base b = 8*(N-1); TIMs b+0 and b+4 are blank paper, unused): the page is stored 360 x 768;
the game shows it turned 90 deg CW (768 x 360, vertical Japanese columns), so wide blocks are set turned (see
turned()) and narrow strips read top to bottom:
    x 0..239   : TIM b+3 (y 0..255), b+2 (256..511), b+1 (512..767)     full 240 x 256 tiles
    x 240..359 : TIM b+7 (y 0..255), b+6 (256..511), b+5 (512..767)     left 120 columns of the tile (rest is blank)
Data file gfx/news/NN.txt: blocks "@kind x,y,w,h [clear=x,y,w,h;..]" + English lines (format: gfx/news/README.txt).
The rect of a block is cleared (old ink inpainted with paper grain taken from the same rect) and the English is
set inside it; nothing outside the clear rects changes.
"""
import glob
import os
import random
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx  # noqa: E402

REL = "DATY/SHOP/NEWS_D.MFP"
DATA = os.path.join(gfx.GFX, "news")
OUT = os.path.join(gfx.GFX, "out", "news")
TMP = os.path.join(os.path.dirname(gfx.GFX), "work", "gfx", "tmp_news")
PW, PH = 360, 768
COLS = ((0, 240, (3, 2, 1)), (240, 120, (7, 6, 5)))  # x, width, tiles top -> bottom
INK = (12, 12, 8, 255)
# kind -> (font file, size, wraps, default align, line pitch (0 = 1.2 x size))
KINDS = {
    "mast": ("KaushanScript-Regular.ttf", 30, False, "c", 0),   # masthead brush title (shrinks to fit)
    "head": ("PTSansNarrow-Bold.ttf", 12, True, "c", 12),       # article headline (1-2 lines)
    "body": ("PTSansNarrow-Regular.ttf", 12, True, "l", 13),    # article text
    "label": ("PTSansNarrow-Bold.ttf", 12, True, "c", 12),      # boxed names, caption, No. box, signature
    "list": ("PTSansNarrow-Bold.ttf", 11, False, "l", 0),       # front-page headline list (squeezed to fit)
    "rot": ("PTSansNarrow-Bold.ttf", 11, False, "c", 0),        # date strip, rotated CCW (reads bottom to top)
}


def stitch(n):
    """Page RGBA of issue n from the original game tiles."""
    b = 8 * (n - 1)
    page = Image.new("RGBA", (PW, PH))
    for x, w, tl in COLS:
        for i, t in enumerate(tl):
            page.paste(gfx.original(REL, b + t).crop((0, 0, w, 256)), (x, i * 256))
    return page


def tile_box(n, t):
    """(x0, y0, w) of TIM t of issue n on the page."""
    k = t - 8 * (n - 1)
    for x0, w, tl in COLS:
        if k in tl:
            return x0, tl.index(k) * 256, w
    raise KeyError(t)


def split(n, page):
    """-> {tim: new tile image} for the tiles whose pixels differ from the original."""
    out = {}
    for x, w, tl in COLS:
        for i, k in enumerate(tl):
            t = 8 * (n - 1) + k
            o = gfx.original(REL, t)
            im = o.copy()
            im.paste(page.crop((x, i * 256, x + w, i * 256 + 256)), (0, 0))
            if im.tobytes() != o.tobytes():
                out[t] = im
    return out


def parse(path):
    """-> [{kind, rect, clear[], align, text[]}] from a data file (# comments and blank lines skipped)."""
    blocks = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#") or not line.strip():
            continue
        if line.startswith("@"):
            m = re.match(r"@(\w+)\s+(\d+,\d+,\d+,\d+)\s*(.*)", line)
            kind, rect, opts = m.group(1), tuple(map(int, m.group(2).split(","))), m.group(3)
            assert kind in KINDS, f"{path}: unknown kind {kind}"
            o = dict(p.split("=") for p in opts.split())
            clear = [tuple(map(int, r.split(","))) for r in o["clear"].split(";")] if "clear" in o else [rect]
            blocks.append(dict(kind=kind, rect=rect, clear=clear, align=o.get("align"), raw=o.get("raw") == "1",
                               turn=o.get("turn"), text=[]))
        else:
            blocks[-1]["text"].append(line.strip())
    return blocks


def frames(lum, limit=50):
    """Mask of dark components (8-connected, lum < 110) at least `limit` px long or wide: box frames and rules.
    Glyphs (brush titles included) are shorter, so clear rects may overlap a frame without erasing it."""
    dark = lum < 125
    seen = np.zeros_like(dark)
    keep = np.zeros_like(dark)
    H, W = dark.shape
    for sy, sx in np.argwhere(dark):
        if seen[sy, sx]:
            continue
        comp, stack = [], [(sy, sx)]
        seen[sy, sx] = True
        while stack:
            y, x = stack.pop()
            comp.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and dark[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
        c = np.array(comp)
        bh, bw = np.ptp(c[:, 0]) + 1, np.ptp(c[:, 1]) + 1
        if max(bh, bw) >= limit and len(c) < 0.25 * bh * bw:  # long and thin: not a brush glyph
            keep[c[:, 0], c[:, 1]] = True
    pad = np.pad(keep, 1)  # frame edges are dithered: protect 1 px around them
    return sum(pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) > 0


def clear(page, rects, seed, raw=()):
    """Inpaint every dark pixel (ink + furigana, plus 1 px) in the rects with paper grain from nearby paper."""
    a = np.array(page)
    lum = a[..., :3].astype(int).sum(2) // 3
    keep = frames(lum)
    rng = random.Random(seed)
    for x, y, w, h in rects:
        ink = lum[y:y + h, x:x + w] < 160
        pad = np.pad(ink, 1)
        ink = sum(pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) > 0
        if (x, y, w, h) not in raw:  # raw=1 blocks: ink touching a frame is erased too (rect must clear the frame)
            ink &= ~keep[y:y + h, x:x + w]
        paper = np.argwhere(~ink)
        assert len(paper), f"nothing but ink in {x, y, w, h}"
        for py, px in np.argwhere(ink):
            near = paper[(abs(paper[:, 0] - py) < 9) & (abs(paper[:, 1] - px) < 9)]
            sy, sx = near[rng.randrange(len(near))] if len(near) else paper[rng.randrange(len(paper))]
            a[y + py, x + px] = a[y + sy, x + sx]
    return Image.fromarray(a)


def wrap(f, text, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def typeset(page, blk):
    kind = blk["kind"]
    fname, size, wrapping, align, pitch = KINDS[kind]
    align = blk["align"] or align
    x, y, w0, h0 = blk["rect"]
    w, h = (h0, w0) if turned(blk) else (w0, h0)  # laid out in the game's landscape view, then turned CCW
    text = " ".join(blk["text"])
    if kind == "mast":
        for size in range(size, 8, -1):
            if gfx.font(fname, size).getlength(text) <= w - 4 and size * 1.25 <= h:
                break
    f = gfx.font(fname, size)
    lines = [t for para in text.split("|") for t in (wrap(f, para.strip(), w - 2) if wrapping else [para.strip()])]
    bw = max(f.getlength(t) for t in lines)
    sq = 1.0
    if bw > w - 1:  # squeeze horizontally (mast / label / list / rot); body and head must wrap instead
        sq = (w - 1) / bw
        assert not wrapping and sq > 0.78, f"{text}: {bw:.0f}px does not fit {w}"
    pitch = pitch or int(size * 1.2)
    th = pitch * len(lines)
    assert th <= h + 1, f"{text[:30]}: {len(lines)} lines x {pitch} > {h}"
    W = int(max(bw, w)) + 4
    layer = Image.new("RGBA", (W, th + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, t in enumerate(lines):
        d.text((0 if align == "l" else (W - f.getlength(t)) / 2, i * pitch), t, font=f, fill=INK, anchor="la")
    if sq != 1.0:
        layer = layer.resize((int(W * sq), layer.height), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(layer, (0 if align == "l" else (w - layer.width) // 2,
                      (h - th) // 2 if kind != "body" else 0), layer)
    if turned(blk):
        out = out.rotate(90, expand=True)
    page.alpha_composite(out, (x, y))


def turned(blk):
    """The game shows the page turned 90 deg CW (landscape, vertical JP columns), so a block reads upright there when
    it is set CCW here. Narrow strips (landscape width < 40: headlines, list rows, captions, mast) stay set upright
    here and read top to bottom in the game, like a book spine. `turn=0|1` in the data file overrides."""
    if blk["turn"] is not None:
        return blk["turn"] == "1"
    if blk["kind"] in ("mast", "list"):
        return False
    return blk["kind"] == "rot" or blk["rect"][3] >= 40


def place(page, blk):
    """typeset, turned where turned() says; a block that only fits upright falls back to it (spine reading)."""
    if blk["turn"] is None and turned(blk) and blk["kind"] != "rot":
        try:
            return typeset(page, blk)
        except AssertionError:
            blk = dict(blk, turn="0")
    typeset(page, blk)


def build(n):
    blocks = parse(os.path.join(DATA, "%02d.txt" % n))
    jp = stitch(n)
    cl = [r for b in blocks for r in b["clear"]]
    page = clear(jp, cl, n, [r for b in blocks if b["raw"] for r in b["clear"]])
    for b in blocks:
        place(page, b)
    page = gfx.snap(page, gfx.palette(REL, 8 * (n - 1) + 1))
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    jp.save(os.path.join(TMP, "page%02d_jp.png" % n))
    page.save(os.path.join(TMP, "page%02d_en.png" % n))
    rows = []
    for t, im in sorted(split(n, page).items()):
        x0, y0, w = tile_box(n, t)
        rs = [(max(cx, x0) - x0, max(cy, y0) - y0, min(cx + cw, x0 + w) - max(cx, x0),
               min(cy + ch, y0 + 256) - max(cy, y0)) for cx, cy, cw, ch in cl
              if max(cx, x0) < min(cx + cw, x0 + w) and max(cy, y0) < min(cy + ch, y0 + 256)]
        assert gfx.outside(gfx.original(REL, t), im, rs) == 0, f"TIM {t}: pixels changed outside the rects"
        im.save(os.path.join(OUT, gfx.key(REL, t) + ".png"))
        en = " / ".join(" ".join(b["text"])[:40] for b in blocks
                        if any(r[0] < x0 + w and x0 < r[0] + r[2] and r[1] < y0 + 256 and y0 < r[1] + r[3]
                               for r in b["clear"]))
        rows.append((t, en, rs, n))
    return rows


def main():
    ns = [int(a) for a in sys.argv[1:]] or sorted(int(os.path.basename(p)[:2]) for p in
                                                  glob.glob(os.path.join(DATA, "[0-9][0-9].txt")))
    rows = []
    for n in ns:
        rows += build(n)
    p = os.path.join(gfx.GFX, "news.tsv")  # rows of issues not rebuilt this run are kept
    old = {}
    if os.path.exists(p):
        for line in open(p, encoding="utf-8").read().splitlines()[1:]:
            f = line.split("\t")
            if len(f) == 6:
                old[int(f[1])] = line
    for t, en, rs, n in rows:
        old[t] = "\t".join([REL, str(t), "news", en, ";".join("%d,%d,%d,%d" % r for r in rs),
                            "瓦版 issue %d page tile" % n])
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write("file\ttim\tclass\ten\trects\tnote\n")
        for t in sorted(old):
            f.write(old[t] + "\n")
    print(len(rows), "images")


if __name__ == "__main__":
    main()
