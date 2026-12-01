"""Group episodes: episode cards (GRP.MFP TIM 0-65) and save-slot cards (SAVELOAD.MFP TIM 67, 68) -> English PNGs.

    python -X utf8 tools/gfx_episodes.py        writes gfx/episodes.tsv and gfx/out/episodes/*.png

Also the one place the English episode titles live (EN, used by gfx_efceat_titles.py), so both groups agree.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx  # noqa: E402

GRP = "DATS/MEM/GRP.MFP"
SAVE = "DATS/MEM/SAVELOAD.MFP"
OUT = os.path.join(gfx.GFX, "out", "episodes")

# Japanese title -> English (identical on every card / title card)
EN = {
    "縁": "Bonds", "妖變": "Uncanny Change", "白蛇抄": "The White Serpent", "付喪": "Tsukumo", "刺客": "Assassin",
    "妖洛行": "Demon Parade", "夜祭": "Night Festival", "月嘯": "Howling Moon", "蛍": "Firefly", "紅絢": "Crimson",
    "燧火": "Signal Fire", "螺旋": "Spiral", "因果": "Cause and Effect", "外法": "Forbidden Arts", "異端": "Heresy",
    "情歌": "Love Song", "血契": "Blood Pact", "群狼": "Wolf Pack", "菩薩眼": "Bodhisattva Eye", "傀儡": "Puppet",
    "残照": "Afterglow", "魔教": "Demon Cult", "慟哭": "Lament", "虚空": "The Void", "無双": "Peerless",
    "剣客": "Swordsman", "呪禁": "Curse Seal", "蟲姫": "Insect Princess", "前夜": "The Eve", "黄龍": "Golden Dragon",
    "真神": "Magami", "幻燈": "Magic Lantern", "遠雷": "Distant Thunder",
}
# GRP card j (0-32): (Japanese title, part)
ORDER = ["縁", "妖變", "白蛇抄", "付喪", "刺客", "妖洛行", "夜祭", "月嘯", "蛍", "紅絢", "燧火", "燧火", "螺旋", "因果",
         "外法", "異端", "情歌", "血契", "群狼", "菩薩眼", "傀儡", "残照", "魔教", "慟哭", "慟哭", "虚空", "無双",
         "剣客", "呪禁", "蟲姫", "前夜", "黄龍", "真神"]
PART = {10: 1, 11: 2, 23: 1, 24: 2}
JPLEN = {"縁": 1, "白蛇抄": 3, "妖洛行": 3, "菩薩眼": 3, "蛍": 1}
INK = (24, 24, 24)
RED = (248, 0, 0)


def card_info(k):
    """-> (episode number or None for the final one, index j into ORDER)."""
    if k <= 31:
        return k + 1, k
    if k == 32 or k == 65:
        return None, 32
    j = k - 33
    if k <= 45:
        return k - 19, j
    if k <= 58:
        return k - 45, j
    return k - 32, j


def dilate(m, n=1):
    for _ in range(n):
        o = m.copy()
        o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
        m = o
    return m


def inpaint(a, mask, iters=80, skip=None):
    """Fill mask pixels of float RGB array a by diffusing the surrounding colours in (skip pixels are not sources)."""
    known = ~mask if skip is None else ~mask & ~skip
    cur = a.copy()
    cur[mask] = 0
    for _ in range(iters):
        wsum = np.zeros(mask.shape)
        acc = np.zeros(a.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(cur, (dy, dx), (0, 1)) * k[..., None]
            wsum += k
        fill = mask & ~known & (wsum > 0)
        cur[fill] = acc[fill] / wsum[fill][:, None]
        known = known | fill
    # relax to a smooth (harmonic) fill: the wavefront alone leaves streaks across big masks
    src = np.zeros(mask.shape, bool) if skip is None else skip & ~mask
    for _ in range(400):
        acc = np.zeros(a.shape)
        wsum = np.zeros(mask.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            w = ~np.roll(src, (dy, dx), (0, 1))
            acc += np.roll(cur, (dy, dx), (0, 1)) * w[..., None]
            wsum += w
        cur[mask] = (acc / np.maximum(wsum, 1)[..., None])[mask]
    return cur


def splits(text):
    w = text.split()
    out = [[text]]
    for i in range(1, len(w)):
        out.append([" ".join(w[:i]), " ".join(w[i:])])
    for i in range(1, len(w)):
        for j in range(i + 1, len(w)):
            out.append([" ".join(w[:i]), " ".join(w[i:j]), " ".join(w[j:])])
    return out


def fit(text, make, width, height, top, gap=1.1, floor=7):
    """Largest size (<= top) at which some line split of text fits width x height. -> (font, size, lines)."""
    for size in range(top, floor - 1, -1):
        f = make(size)
        best = None
        for lines in splits(text):
            if len(lines) * size * gap > height:
                continue
            w = max(f.getlength(t) for t in lines)
            if w <= width and (best is None or (len(lines), w) < best[0]):
                best = ((len(lines), w), lines)
        if best:
            return f, size, best[1]
    raise ValueError(f"{text!r} does not fit {width}x{height}")


def brush(size):
    return gfx.font("KaushanScript-Regular.ttf", size)


def sans(size):
    return gfx.font("PTSansNarrow-Bold.ttf", size)


def finish(orig, new, pal, name):
    img = gfx.snap(new, pal)
    a, b = np.array(orig), np.array(img)
    d = (a != b).any(2)
    ys, xs = np.where(d)
    r = (int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))
    assert gfx.outside(orig, img, [r]) == 0
    img.save(os.path.join(OUT, name))
    return r


def draw_text(layer, xy, text, f, fill, anchor, halo=None):
    d = ImageDraw.Draw(layer)
    if halo:
        d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=1, stroke_fill=halo)
    else:
        d.text(xy, text, font=f, fill=fill, anchor=anchor)


XS = 0.85  # horizontal condense of the brush title: Kaushan is wide for a 52 px column


def put(layer, x, y, text, f, fill, xs=1.0, spacing=0, center=False):
    """Draw text with its top at y, right edge (or centre) at x; xs condenses horizontally, spacing = extra px per letter."""
    w = int(sum(f.getlength(c) + spacing for c in text)) + 6
    m = Image.new("L", (w, int(f.size * 1.6)), 0)
    d = ImageDraw.Draw(m)
    if f.size <= 11:
        d.fontmode = "1"  # no antialias at small sizes
    cx = 2.0
    for c in text:
        d.text((int(round(cx)), 2), c, font=f, fill=255)
        cx += f.getlength(c) + spacing
    tw = (cx - spacing - 2) * xs
    if xs != 1.0:
        m = m.resize((max(1, int(round(w * xs))), m.height), Image.LANCZOS)
    x0 = x - tw / 2 if center else x - tw
    layer.paste(Image.new("RGBA", m.size, (*fill, 255)), (int(round(x0 - 2 * xs)), int(y) - 2), m)


def card(k):
    orig = gfx.original(GRP, k)
    pal = gfx.palette(GRP, k)
    a = np.array(orig).astype(float)
    ai = np.array(orig).astype(int)
    ep, j = card_info(k)
    jp = ORDER[j]
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    mx, mn = ai[..., :3].max(axis=2), ai[..., :3].min(axis=2)
    lum = ai[..., :3].sum(axis=2) / 3.0
    bg = lum.copy()
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            bg = np.maximum(bg, np.roll(lum, (dy, dx), (0, 1)))
    dark = (lum < bg - 9) & (mx - mn < 90)
    red = (ai[..., 0] > 230) & (ai[..., 1] < 60) & (ai[..., 2] < 60)
    zone = (xx >= 40) & (xx <= 95)
    top = zone & (yy <= 42) & (yy >= 6)
    cm = red & top
    cy, cx = np.where(cm)[0].mean(), np.where(cm)[1].mean()
    circ = (xx - cx) ** 2 + (yy - cy) ** 2 <= 6.0 ** 2
    n = JPLEN.get(jp, 2)
    tzone = (xx >= 58) & (xx <= 95) & (yy >= 43)  # left of x=58 is the figure, never text
    pzone = (xx >= 60) & (xx <= 92) & (yy >= 84) & (yy <= 112) & (ai[..., 0] > 200) & (ai[..., 1] < 100) & (ai[..., 2] < 100) \
        if j in PART else np.zeros_like(dark)
    # dark anti-aliased edges of the old part label: reddish/dark pixels within 3 px of its bright red
    pzone |= dilate(pzone, 3) & (yy >= 84) & (yy <= 112) & (xx >= 60) & ((ai[..., 0] - ai[..., 1] > 25) | (lum < 120))
    mask = ((dark & top & ~circ & (xx <= 94)) | (dark & tzone & (xx >= 44) & (xx <= 94) & (yy <= 44 + 23 * n + 12)) | pzone)
    # old digit inside the circle -> plain red
    inside = dark & circ
    mask = dilate(mask, 2) & (xx <= 94) & (yy >= 6)
    disc = (xx - cx) ** 2 + (yy - cy) ** 2 <= 8.5 ** 2  # old digit lives here: never a colour source
    a2 = inpaint(a[..., :3], mask & ~circ, skip=((ai[..., 0] - ai[..., 1] > 25) & (ai[..., 1] < 110) & (ai[..., 2] < 110) & (ai[..., 3] > 0)) | (yy < 6) | (xx >= 95) | disc)
    new = np.dstack([a2, np.where(mask, 255, a[..., 3])])  # black ink pixels are alpha 0 in the TIM
    new[(xx - cx) ** 2 + (yy - cy) ** 2 <= 7.4 ** 2] = (*RED, 255)
    layer = Image.fromarray(new.clip(0, 255).astype("uint8"))
    # English
    # red seal with white numeral, spaced label, red hairline, condensed brush title; all right-aligned at x=93
    if ep is None:
        put(layer, 93, 31, "FINAL EPISODE", sans(10), INK, 1, 0)  # nothing above y=13: the game prints play time there
    else:
        put(layer, 93, 31, "EPISODE", sans(10), INK, 1, 1)
        put(layer, int(round(cx)), int(round(cy)) - 6, str(ep), sans(11), (255, 255, 255), 1, 0, center=True)
    ImageDraw.Draw(layer).line([(51, 44), (93, 44)], fill=RED)
    title = EN[jp]
    f, size, lines = fit(title, brush, 52 / XS, 62, 17, floor=11)
    y = 48
    for t in lines:
        put(layer, 93, y, t, f, INK, XS)
        y += int(size * 1.2)
    if j in PART:
        put(layer, 93, y + 1, f"PART {PART[j]}", sans(9), RED, 1, 1)
    en = f"Episode {ep}: {title}" if ep else f"Final Episode: {title}"
    if j in PART:
        en += f", Part {PART[j]}"
    name = gfx.key(GRP, k) + ".png"
    r = finish(orig, layer, pal, name)
    return dict(file=GRP, tim=k, cls="card", en=en, rects="%d,%d,%d,%d" % r, note=f"第N話 {jp}")


def slot(k, en, jp):
    orig = gfx.original(SAVE, k)
    pal = gfx.palette(SAVE, k)
    a = np.array(orig).astype(float)
    ai = np.array(orig).astype(int)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    lum = ai[..., :3].sum(axis=2) / 3.0
    bg = lum.copy()
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            bg = np.maximum(bg, np.roll(lum, (dy, dx), (0, 1)))
    mask = dilate((lum < bg - 9) & (xx >= 60) & (xx <= 92) & (yy >= 42) & (yy <= 96), 3)
    a2 = inpaint(a[..., :3], mask)
    layer = Image.fromarray(np.dstack([a2, np.where(mask, 255, a[..., 3])]).clip(0, 255).astype("uint8"))
    f, size, lines = fit(en, brush, 70, 24, 19)
    draw_text(layer, (94, 58), lines[0], f, INK, "ra")
    name = gfx.key(SAVE, k) + ".png"
    r = finish(orig, layer, pal, name)
    return dict(file=SAVE, tim=k, cls="card", en=en, rects="%d,%d,%d,%d" % r, note=jp)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [card(k) for k in range(66)]
    rows += [slot(67, "Untitled", "無題"), slot(68, "Unusable", "不可")]
    with open(os.path.join(gfx.GFX, "episodes.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("file\ttim\tclass\ten\trects\tnote\n")
        for r in rows:
            f.write(f"{r['file']}\t{r['tim']}\t{r['cls']}\t{r['en']}\t{r['rects']}\t{r['note']}\n")
    print(len(rows), "images")


if __name__ == "__main__":
    main()
