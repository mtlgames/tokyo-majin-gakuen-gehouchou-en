"""Group bgpic: story stills with text (time cards, narration, route map, to-be-continued, CHR/EFCEAT cards).

    python -X utf8 tools/gfx_bgpic.py        writes gfx/bgpic.tsv and gfx/out/bgpic/*.png (one scan per file, ~1 min)

Drawing helpers (load, lines, compose, ...) are reused by tools/gfx_efceat_misc.py."""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gfx  # noqa: E402
import tim  # noqa: E402

OUT = os.path.join(gfx.GFX, "out", "bgpic")
BP = "DATS/ADV/BGPIC.MFP"
CHR = "DATS/ADV/CHR.MFP"
EF = "DATS/EFFECT/EFCEAT.MFP"


def load(rel, ks):
    """One scan of rel -> {k: (RGBA original, opaque CLUT-0 colours)}."""
    import pickle
    cp = os.path.join(gfx.REPO, "work", "gfx", "tmp_bgpic", "scan_" + rel.replace("/", "_") + ".pkl")
    if os.path.exists(cp):  # scratch cache of earlier scans (delete to force a rescan)
        c = pickle.load(open(cp, "rb"))
        if set(ks) <= set(c):
            return {k: c[k] for k in ks}
    else:
        c = {}
    out = _scan(rel, set(ks) - set(c))
    c.update(out)
    os.makedirs(os.path.dirname(cp), exist_ok=True)
    pickle.dump(c, open(cp, "wb"))
    return {k: c[k] for k in ks}


def _scan(rel, want):
    data = open(os.path.join(gfx.TREE, rel), "rb").read()
    out = {}
    for n, (info, img) in enumerate(tim.scan(data)):
        if n not in want:
            continue
        o = info["off"]
        flags = struct.unpack_from("<I", data, o + 4)[0]
        p = o + 8
        blen, _, _, cw, ch = struct.unpack_from("<IHHHH", data, p)
        clut = struct.unpack_from(f"<{cw * ch}H", data, p + 12)
        n_col = 16 if info["bpp"] == 4 else 256
        out[n] = (img, [c for c in (gfx.colour(v) for v in clut[:n_col]) if c[3]])
    return out


def centre(orig, thr=60):
    """Centre (x, y) of the original's bright ink box (luminance > thr)."""
    b = orig.convert("L").point(lambda v: 255 if v > thr else 0).getbbox()
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), b


def clear(img, box, colour):
    d = ImageDraw.Draw(img)
    d.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=colour)


def font(name, size, wght=None):
    f = gfx.font(name, size)
    if wght:
        f.set_variation_by_axes([wght])
    return f


def text_layer(size, items):
    """items: [(xy, text, font, fill, anchor, stroke, stroke_fill)] -> RGBA layer."""
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for xy, t, f, fill, anc, sw, sf in items:
        d.text(xy, t, font=f, fill=fill, anchor=anc, stroke_width=sw, stroke_fill=sf)
    return lay


def stack(lines, f, cx, cy, lh, fill, stroke=0, sfill=None):
    top = cy - lh * len(lines) / 2
    return [((cx, top + lh * (i + 0.5)), t, f, fill, "mm", stroke, sfill) for i, t in enumerate(lines)]


def widest(lines, f, stroke=0):
    d = ImageDraw.Draw(Image.new("L", (4, 4)))
    return max(d.textbbox((0, 0), t, font=f, stroke_width=stroke)[2] for t in lines)


def compose(orig, base, items, pal):
    lay = text_layer(orig.size, items)
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def bgcol(orig):
    return orig.getpixel((0, 0))


# ---- rows: (file, tim, class, en lines joined by |, note) ------------------------------------------------------
CARD = [  # white report cards, Cinzel on black
    (BP, 53, "June 4, 9 p.m.|A fire breaks out at|a sake wholesaler's.", "六月四日、宵五ツ半刻。酒問屋ヨリ出火。"),
    (BP, 237, "The next day, June 5, midnight.|The fire is out.|24 lightly injured.|3 seriously injured.|No deaths.",
     "翌六月五日、夜九ツ刻。鎮火。軽傷二十四名。重傷三名。死者ナシ。"),
    (BP, 239, "June 5, 3 a.m.|Interrogation of Soushuu Mikuriya,|constable of the Arson|and Theft Patrol.",
     "六月五日、夜八ツ半刻。火附盗賊改同心 御厨惣洲ニ対スル吟味。"),
    (BP, 243, "June 5, 4 a.m.|Order to arrest|Yuri Tokisuza.", "六月五日、暁七ツ刻。時諏佐百合ニ対スル捕縛命令。"),
    (BP, 244, "June 5, 5 a.m.|The arrest is carried out.", "六月五日、暁七ツ半刻。同捕縛。"),
    (BP, 245, "June 5, the same hour.|Order to arrest|the Ryuusengumi.|Those who resist may be|killed or wounded if need be.",
     "六月五日、同刻。龍閃組ニ対シ捕縛命令。抵抗セシ者ハ殺傷モ止無シトスル。"),
    (BP, 769, "June 5, 4 a.m.|The arrest is carried out.", "六月五日、暁七ツ刻。同捕縛。"),
]
TITLE = [  # red brush captions, Kaushan
    (BP, 376, "Half a Year|Later", "半年後"),
    (BP, 518, "The Next|Day", "翌日"),
    (BP, 703, "Three Months|Later", "三月後"),
    (BP, 790, "Three Days|Later", "三日後"),
    (BP, 860, "And then...", "そして"),
    (BP, 617, "Awaken—", "目醒めよ―"),
]
DATE = [  # vertical dated headings -> two horizontal lines
    (BP, 375, "Keiou 2 (1866)|Spring", "慶応二年（一八六六年）春―"),
    (BP, 750, "Keiou 2 (1866)|September 5", "慶応二年（一八六六年）九月五日"),
    (BP, 802, "Keiou 2 (1866)|~", "慶応二年（一八六六年）～"),
    (BP, 838, "Kaei 6 (1853)|June 3, Evening", "嘉永六年（一八五三年）六月三日―夕刻"),
    (BP, 33, "Kaei 1 (1848)|December", "嘉永元年（一八四八年）師走"),
    (BP, 862, "Meiji 1 (1868)|Spring—", "明治元年 春―――。"),
]
NARR = [
    (BP, 859, "This event, known as|the Restoration of|Imperial Rule, brought down|the Tokugawa shogunate,|which had stood for|over two hundred years.",
     "《大政奉還》と呼ばれるこの出来事で二百余年続いた徳川幕府は崩壊する事となる。"),
    (BP, 861, "Less than a year later,|on a petition from the|Tosa and Aki domains,|the 15th Shogun,|Yoshinobu Tokugawa,|tendered his resignation.",
     "この時より、一年を待たずして、土佐藩と安芸藩の建白を受け、十五代将軍徳川慶喜が上表。"),
    ("DATY/FIVE_BG/OPENING.MFP", 10, "A distant age of upheaval—|later to be known as|the Bakumatsu.",
     "遠き動乱の世――後に、《幕末》と呼ばれる時代 (New Game intro card)"),
]
RED = (248, 0, 0, 255)
WHITE = (248, 248, 248, 255)

# Feng Shui page, centred line by line like the sister game's; True = a long rule (Japanese ――) follows the line
FENG = [
    ("Feng shui", True), ("An ancient Chinese art of divination.", False),
    ("Through yin and yang and the Five Phases", False), ("(Wood, Fire, Earth, Metal, Water),", False),
    ("it reads the land and its directions,", False), ("and judges fortune and misfortune", False),
    ("from how they generate and overcome each other.", False), ("Its source is the flow of ki", True),
    ("called the dragon veins. The place where", False), ("the veins' flow gathers is called a dragon point.", False),
    ("And so", True), ("it was said that one who mastered the dragon veins", False),
    ("would know the Supreme Ultimate, born of yin and yang,", False), ("and could govern all things in creation...", False),
]
RULE = 34
STATIONS = [  # (pill interior x,y,w,h holding the kanji, English)
    ((1, 75, 17, 80), "Kobotoke"), ((37, 70, 17, 78), "Komagino"), ((75, 95, 17, 75), "Yokoyama"),
    ((111, 118, 17, 77), "Hino"), ((148, 93, 17, 75), "Fuchu"), ((179, 78, 17, 74), "Fuda Gojuku"),
    ((210, 64, 19, 82), "Kami-Takaido"), ((244, 62, 17, 85), "Shimo-Takaido"), ((274, 64, 21, 84), "Naitou-Shinjuku"),
    ((19, 140, 19, 52), "Mt. Takao"),
]


def inpaint_ink(img, boxes, thr=85, grow=1, iters=80):
    """Remove the dark strokes inside boxes (connected dark components under `small` px, so pill outlines and the
    road stay) by diffusing the surrounding paper colours into them."""
    from scipy import ndimage
    a = np.array(img.convert("RGB")).astype(float)
    dark = a.sum(axis=2) / 3 < thr
    lab, n = ndimage.label(dark, structure=np.ones((3, 3)))
    size = ndimage.sum(dark, lab, range(1, n + 1))
    big = lab == (1 + int(np.argmax(size)))  # outlines + road (+ vignette): strokes not touching it are the kanji
    mask = np.zeros(dark.shape, bool)
    for x, y, w, h in boxes:
        mask[y:y + h, x:x + w] |= (dark & ~big)[y:y + h, x:x + w]
        mask[y + 4:y + h - 8, x + 2:x + w - 2] |= dark[y + 4:y + h - 8, x + 2:x + w - 2]  # strokes touching an outline
    for _ in range(grow):
        m = mask.copy()
        m[1:] |= mask[:-1]; m[:-1] |= mask[1:]; m[:, 1:] |= mask[:, :-1]; m[:, :-1] |= mask[:, 1:]
        mask = m
    known = ~mask
    cur = a.copy()
    cur[mask] = 0
    for _ in range(iters):
        ws = np.zeros(mask.shape)
        acc = np.zeros(a.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(cur, (dy, dx), (0, 1)) * k[..., None]
            ws += k
        fill = mask & ~known & (ws > 0)
        cur[fill] = acc[fill] / ws[fill][:, None]
        known |= fill
    return Image.fromarray(cur.clip(0, 255).astype("uint8")).convert("RGBA")


def draw_card(orig, pal, en):
    (cx, cy), _ = centre(orig)
    lines = en.split("|")
    base = orig.copy()
    clear(base, (0, 0, orig.width, orig.height), bgcol(orig))
    f = font("Cinzel.ttf", CARD_SIZE, 600)
    return compose(orig, base, stack(lines, f, cx, cy, CARD_SIZE * 1.6, WHITE), pal)


def draw_title(orig, pal, en):
    (cx, cy), _ = centre(orig)
    lines = en.split("|")
    base = orig.copy()
    clear(base, (0, 0, orig.width, orig.height), bgcol(orig))
    f = font("KaushanScript-Regular.ttf", TITLE_SIZE)
    return compose(orig, base, stack(lines, f, cx, cy, TITLE_SIZE * 1.35, RED), pal)


def draw_date(orig, pal, en):
    (cx, cy), _ = centre(orig)
    lines = en.split("|")
    base = orig.copy()
    clear(base, (0, 0, orig.width, orig.height), bgcol(orig))
    f = font("KaushanScript-Regular.ttf", DATE_SIZE)
    return compose(orig, base, stack(lines, f, cx, cy, DATE_SIZE * 1.4, RED), pal)


def draw_narr(orig, pal, en):
    (cx, cy), _ = centre(orig)
    lines = en.split("|")
    base = orig.copy()
    clear(base, (0, 0, orig.width, orig.height), bgcol(orig))
    f = font("KaushanScript-Regular.ttf", NARR_SIZE)
    return compose(orig, base, stack(lines, f, 160, cy, NARR_SIZE * 1.45, RED), pal)


CARD_SIZE, TITLE_SIZE, DATE_SIZE, NARR_SIZE = 16, 26, 24, 21


def wrap(text, f, width):
    d = ImageDraw.Draw(Image.new("L", (4, 4)))
    out, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + [cur]


def feng_frames(frames):
    """frames: {tim: (orig, pal)} 40..52 -> {tim: image}. English revealed in proportion to the Japanese ink."""
    ink = {k: int((np.array(o.convert("RGB")).sum(axis=2) > 150).sum()) for k, (o, _) in frames.items()}
    lo, hi = ink[40], ink[52]
    meas = ImageDraw.Draw(Image.new("L", (4, 4)))
    for size in range(18, 10, -1):  # largest size whose widest line fits
        f = font("LiberationSansNarrow-Regular.ttf", size)
        if max(meas.textlength(t, font=f) + (RULE + 2 if r else 0) for t, r in FENG) <= 304:
            break
    LH = size + 2
    top = (224 - LH * len(FENG)) // 2
    total = sum(len(t) + (3 if r else 0) for t, r in FENG)
    out = {}
    for k, (orig, pal) in frames.items():
        base = orig.copy()
        clear(base, (0, 0, orig.width, orig.height), bgcol(orig))
        frac = 0 if k == 40 else max(0.0, (ink[k] - lo) / (hi - lo))
        left = round(frac * total)
        items, bars = [], []
        for i, (t, r) in enumerate(FENG):
            y = top + i * LH
            tw = meas.textlength(t, font=f)
            x = (320 - tw - (RULE + 2 if r else 0)) / 2
            if left > 0:
                items.append(((x, y), t[:left], f, RED, "la", 0, None))
            left -= len(t)
            if r and left > 0:
                bars.append((x + tw + 2, y + size * 0.62, min(RULE, RULE * left / 3)))
            left -= 3 if r else 0
        lay = text_layer(orig.size, items)
        d = ImageDraw.Draw(lay)
        for x, y, w in bars:
            d.rectangle((round(x), round(y), round(x + w) - 1, round(y) + 1), fill=RED)
        out[k] = gfx.snap(Image.alpha_composite(base, lay), pal)
    return out


def draw_map(orig, pal):
    img = inpaint_ink(orig, [b for b, _ in STATIONS])
    img.putalpha(orig.getchannel("A"))  # pixels drawn as colour 0 stay transparent
    ink = (36, 20, 12, 255)
    f = font("PTSansNarrow-Bold.ttf", 11)
    lay = Image.new("RGBA", orig.size, (0, 0, 0, 0))
    for (x, y, w, h), en in STATIONS:
        w_ = int(ImageDraw.Draw(Image.new("L", (4, 4))).textlength(en, font=f)) + 2
        t = Image.new("RGBA", (w_, 16), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((1, 8), en, font=f, fill=ink, anchor="lm")
        t = t.rotate(-90, expand=True)  # reads top to bottom
        lay.alpha_composite(t, (int(x + w / 2 - t.width / 2), int(y + h / 2 - t.height / 2)))
    return gfx.snap(Image.alpha_composite(img, lay), pal)


def draw_tsuzuku(orig, pal):
    (cx, cy), _ = centre(orig)
    base = orig.copy()
    clear(base, (0, 0, orig.width, orig.height), bgcol(orig))
    f = font("Cinzel.ttf", 13, 600)
    return compose(orig, base, [((cx, cy), "To be continued", f, WHITE, "mm", 0, None)], pal)


def nearest(img, mask, source):
    """Fill mask pixels with the colour of the nearest source pixel (keeps the original's texture, blocky)."""
    from scipy import ndimage
    a = np.array(img.convert("RGB")).astype(float)
    w = source.astype(float)
    num = np.stack([ndimage.gaussian_filter(a[..., c] * w, 3) for c in range(3)], axis=-1)
    den = ndimage.gaussian_filter(w, 3)[..., None]
    _, (iy, ix) = ndimage.distance_transform_edt(~source, return_indices=True)
    blur = np.where(den > 0.02, num / np.maximum(den, 1e-6), a[iy, ix])
    out = img.copy()
    px = out.load()
    for y, x in zip(*np.nonzero(mask)):
        px[int(x), int(y)] = tuple(int(v) for v in blur[y, x]) + (255,)
    return out


def diffuse(img, mask, source=None, iters=120):
    """Fill mask pixels of an RGBA image by diffusing neighbouring colours in (only from `source` pixels if given)."""
    a = np.array(img.convert("RGB")).astype(float)
    known = ~mask if source is None else (~mask & source)
    cur = a.copy()
    cur[~known] = 0
    todo = mask.copy()
    for _ in range(iters):
        ws = np.zeros(mask.shape)
        acc = np.zeros(a.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(cur, (dy, dx), (0, 1)) * k[..., None]
            ws += k
        fill = todo & ~known & (ws > 0)
        cur[fill] = acc[fill] / ws[fill][:, None]
        known |= fill
    a[mask] = cur[mask]
    out = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA")
    px, o = out.load(), img.load()
    for y in range(img.height):  # keep the original alpha
        for x in range(img.width):
            if mask[y, x]:
                px[x, y] = px[x, y][:3] + (o[x, y][3],)
    return out


def grow(mask, n):
    for _ in range(n):
        m = mask.copy()
        m[1:] |= mask[:-1]; m[:-1] |= mask[1:]; m[:, 1:] |= mask[:, :-1]; m[:, :-1] |= mask[:, 1:]
        mask = m
    return mask


def draw_ep1(orig, pal):
    """CHR 0: 第壱話 (strip) and 縁 (gold patch) in red with a dark shadow -> Episode 1 / Bonds."""
    a = np.array(orig.convert("RGB")).astype(int)
    red = (a[..., 0] >= 120) & (a[..., 1] < 70) & (a[..., 2] < 70)
    black = a.sum(axis=2) == 0
    mask = grow(red, 1)
    base = nearest(orig, mask, (a.sum(axis=2) > 60) & ~mask)
    red_c, shadow = (232, 0, 0, 255), (56, 32, 0, 255)
    fb = font("PTSansNarrow-Bold.ttf", 21)
    s = "Episode 1"
    w = int(ImageDraw.Draw(Image.new("L", (4, 4))).textlength(s, font=fb)) + 4
    t = Image.new("RGBA", (w, 30), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.text((3, 16), s, font=fb, fill=shadow, anchor="lm")
    td.text((2, 15), s, font=fb, fill=red_c, anchor="lm")
    t = t.rotate(-90, expand=True)
    lay = Image.new("RGBA", orig.size, (0, 0, 0, 0))
    lay.alpha_composite(t, (161 - t.width // 2, 76 - t.height // 2))
    fk = font("KaushanScript-Regular.ttf", 44)
    d = ImageDraw.Draw(lay)
    d.text((79, 153), "Bonds", font=fk, fill=shadow, anchor="mm")
    d.text((77, 151), "Bonds", font=fk, fill=red_c, anchor="mm")
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def draw_speech(orig, pal, lines, ys, x=12):
    """EFCEAT 160x96 stills: sepia caption (speaker line + speech) in the lower left, over the picture."""
    a = np.array(orig.convert("RGB")).astype(int)
    mask = np.zeros(a.shape[:2], bool)
    box = a[60:96, 8:118]
    mask[60:96, 8:118] = box.sum(axis=2) / 3 > 70
    mask = grow(mask, 1)
    base = diffuse(orig, mask, source=None)
    f = font("PTSansNarrow-Regular.ttf", 10)
    col = (200, 170, 130, 255)
    items = [((x, y), t, f, col, "la", 0, None) for t, y in zip(lines, ys)]
    return gfx.snap(Image.alpha_composite(base, text_layer(orig.size, items)), pal)


def draw_552(orig, pal):
    return draw_speech(orig, pal, ["[Ran'ou]", "That man... has he", "brought hope?"], [63, 73, 83])


def draw_kan(orig, pal):
    """CHR 353: red brush 完 bottom left -> The End."""
    (cx, cy), b = centre(orig)
    base = orig.copy()
    clear(base, (0, 0, orig.width, orig.height), bgcol(orig))
    f = font("KaushanScript-Regular.ttf", 22)
    return compose(orig, base, [((max(cx, 40), cy), "The End", f, RED, "mm", 0, None)], pal)  # keep clear of the left edge


def main():
    global CARD_SIZE
    os.makedirs(OUT, exist_ok=True)
    rows = []

    def save(rel, k, img, cls, en, rects, note):
        img.save(os.path.join(OUT, gfx.key(rel, k) + ".png"))
        rows.append((rel, k, cls, en, rects, note))

    bp = load(BP, [k for k in range(40, 54)] + [r[1] for r in CARD + TITLE + DATE + NARR if r[0] == BP] + [279, 636])
    bp.update({k: load(rel, [k])[k] for rel, k, _, _ in NARR if rel != BP})  # OPENING 10 (tim numbers don't collide)
    for rel, k, en, note in CARD:
        o, p = bp[k]
        save(rel, k, draw_card(o, p, en), "card", en.replace("|", " / "), "", note)
    for rel, k, en, note in TITLE:
        o, p = bp[k]
        save(rel, k, draw_title(o, p, en), "title", en.replace("|", " "), "", note)
    for rel, k, en, note in DATE:
        o, p = bp[k]
        save(rel, k, draw_date(o, p, en), "date", en.replace("|", " "), "", note)
    for rel, k, en, note in NARR:
        o, p = bp[k]
        save(rel, k, draw_narr(o, p, en), "narr", en.replace("|", " "), "", note)
    fr = feng_frames({k: bp[k] for k in range(40, 53)})
    for k, im in fr.items():
        save(BP, k, im, "feng", "Feng Shui (frame %d of 13; text revealed in step with the Japanese)" % (k - 39), "",
             "風水 narration, typewriter frame")
    o, p = bp[279]
    save(BP, 279, draw_tsuzuku(o, p), "tsuzuku", "To be continued", "", "つづく")
    o, p = bp[636]
    rects = ";".join("%d,%d,%d,%d" % (x - 3, y - 3, w + 6, h + 6) for (x, y, w, h), _ in STATIONS)  # + halo
    save(BP, 636, draw_map(o, p), "map", "; ".join(e for _, e in STATIONS), rects, "小仏 駒木野 横山 日野 府中 布田五宿 上高井戸 下高井戸 内藤新宿 高尾山")
    ch = load(CHR, [0, 353])
    o, p = ch[353]
    save(CHR, 353, draw_kan(o, p), "kan", "The End", "", "完")
    o, p = ch[0]
    save(CHR, 0, draw_ep1(o, p), "episode", "Episode 1 / Bonds", "", "第壱話 縁（えにし）")
    ef = load(EF, [552])
    o, p = ef[552]
    save(EF, 552, draw_552(o, p), "speech", "[Ran'ou] That man... has he brought hope?", "6,58,114,38",
         "【嵐王】あの男が、希望を連れて来たか・・・")
    with open(os.path.join(gfx.GFX, "bgpic.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("file\ttim\tclass\ten\trects\tnote\n")
        for r in rows:
            f.write("\t".join(str(v) for v in r) + "\n")
    print(len(rows), "images")


if __name__ == "__main__":
    main()
