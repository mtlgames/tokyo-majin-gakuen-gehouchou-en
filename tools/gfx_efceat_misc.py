"""Group efceat_misc: EFCEAT.MFP help/status labels, battle prompt and command buttons, thanks card, banners,
lanterns, speech stills, effect captions.

    python -X utf8 tools/gfx_efceat_misc.py     writes gfx/efceat_misc.tsv and gfx/out/efceat_misc/*.png

Reuses the scan cache and helpers of tools/gfx_bgpic.py (load, grow, nearest, text_layer, font)."""
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gfx  # noqa: E402
import gfx_bgpic as bp  # noqa: E402

OUT = os.path.join(gfx.GFX, "out", "efceat_misc")
EF = bp.EF
WHITE = (248, 248, 248, 255)
DARK = (24, 24, 24, 255)

_spleen = None


def spleen():
    """{char: 16 row ints, bit 7 = leftmost pixel} of fonts/spleen-8x16.bdf (the game's English font)."""
    global _spleen
    if _spleen is None:
        _spleen = {}
        txt = open(os.path.join(gfx.FONTS, "spleen-8x16.bdf"), encoding="ascii").read()
        for m in re.finditer(r"ENCODING (\d+)\n.*?BITMAP\n(.*?)ENDCHAR", txt, re.S):
            rows = [int(x, 16) for x in m[2].split()]
            if len(rows) == 16:
                _spleen[chr(int(m[1]))] = rows
    return _spleen


def pixel_width(text):
    return 8 * len(text)


def pixel_text(lay, x, y, text, fill=WHITE):
    """Draw text in Spleen 8x16 with its top-left at (x, y)."""
    G, px = spleen(), lay.load()
    for i, ch in enumerate(text):
        for r, bits in enumerate(G[ch]):
            for c in range(8):
                if bits & (0x80 >> c) and 0 <= x + 8 * i + c < lay.width and 0 <= y + r < lay.height:
                    px[x + 8 * i + c, y + r] = fill


def whiten(a, rect, min_ch=150):
    """Mask of near-white pixels inside rect (the old lettering), grown by one pixel."""
    x, y, w, h = rect
    m = np.zeros(a.shape[:2], bool)
    m[y:y + h, x:x + w] = a[y:y + h, x:x + w].min(axis=2) >= min_ch
    return bp.grow(m, 1)


def flat_clear(a, rect):
    """Mask of every non-background pixel in rect (black sheets)."""
    x, y, w, h = rect
    m = np.zeros(a.shape[:2], bool)
    m[y:y + h, x:x + w] = a[y:y + h, x:x + w].sum(axis=2) > 0
    return bp.grow(m, 1)


def prepare(orig, mask):
    """Remove the masked old lettering: black sheets -> background colour, textured ones -> blurred neighbours."""
    a = np.array(orig.convert("RGB")).astype(int)
    src = (a.sum(axis=2) > 0) & ~mask
    # background of a black sheet is colour 0 / black: fill straight with the most common colour around the mask
    return bp.nearest(orig, mask, src) if src.any() else orig


def label_sheet(orig, pal, edits, textured=False, min_ch=150):
    """edits: [dict(rect, kind='px'|'sans', text, x, cy/y, size, outline)] -> image."""
    a = np.array(orig.convert("RGB")).astype(int)
    mask = np.zeros(a.shape[:2], bool)
    for e in edits:
        mask |= whiten(a, e["rect"], e.get("min", min_ch)) if textured else flat_clear(a, e["rect"])
    if textured:
        base = bp.nearest(orig, mask, ~mask)
    else:
        base = orig.copy()
        px = base.load()
        bg = orig.getpixel((orig.width - 1, orig.height - 1))
        for y, x in zip(*np.nonzero(mask)):
            px[int(x), int(y)] = bg
    lay = Image.new("RGBA", orig.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for e in edits:
        if e["kind"] == "px":
            if e.get("outline"):
                for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 0), (0, -1)):
                    pixel_text(lay, e["x"] + dx, e["y"] + dy, e["text"], e["outline"])
            pixel_text(lay, e["x"], e["y"], e["text"], e.get("fill", WHITE))
        else:
            f = bp.font("PTSansNarrow-Bold.ttf", e["size"])
            anc = e.get("anchor", "lm")
            d.text((e["x"], e["cy"]), e["text"], font=f, fill=e.get("fill", WHITE), anchor=anc,
                   stroke_width=1 if e.get("outline") else 0, stroke_fill=e.get("outline"))
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def width_of(text, size):
    f = bp.font("PTSansNarrow-Bold.ttf", size)
    return ImageDraw.Draw(Image.new("L", (4, 4))).textlength(text, font=f)


def fit_size(items, top):
    """Largest size <= top at which every (text, max_width) fits."""
    for s in range(top, 7, -1):
        if all(width_of(t, s) <= w for t, w in items):
            return s
    raise ValueError(items)


# ---- label tables -------------------------------------------------------------------------------------------------
STAT398 = [  # (y, h, JP right edge, English)
    (51, 15, 80, "Level"), (75, 18, 120, "Shikigami Weakness"), (99, 18, 84, "Experience"), (122, 19, 84, "Attack"),
    (146, 18, 84, "Defense"), (171, 17, 84, "Spirit"), (194, 16, 84, "AP"), (217, 19, 85, "HP"),
    (241, 15, 98, "Five Phases"),
]
STAT399 = [
    (49, 15, 72, "Skill No."), (65, 15, 96, "Five Phases"), (80, 16, 52, "Skill Form"), (97, 14, 94, "Skill Level"),
    (112, 15, 72, "Effect Power"), (130, 12, 95, "AP Cost"), (145, 15, 48, "Range"), (161, 15, 48, "Element"),
    (176, 15, 48, "Class"), (192, 16, 90, "Target Area"),
]
PX400 = [(4, 16, "Disabled"), (27, 16, "Support/Heal"), (52, 15, "Class")]
PX401 = [  # (y, h, keep_x (first x cleared), English, x of English)
    (107, 16, 0, "D-Pad", 3), (132, 16, 26, "Button", 28), (157, 14, 32, "Button", 34), (180, 15, 26, "Button", 28),
    (205, 15, 26, "Button", 28), (225, 12, 64, "Button", 70), (241, 12, 56, "Button", 62),
]
ELEMENTS = ["Wood", "Fire", "Earth", "Metal", "Water"]


def draw_397(orig, pal):
    size = 11
    edits = []
    for i, name in enumerate(ELEMENTS):
        ty = 48 * i
        edits.append(dict(rect=(14, ty + 4, 44, 14), kind="sans", text=name, x=16, cy=ty + 11, size=size,
                          outline=DARK, min=190))
    return label_sheet(orig, pal, edits, textured=True)


def draw_398(orig, pal):
    size = fit_size([(t, r + 4) for _, _, r, t in STAT398], 15)
    edits = [dict(rect=(17, 1, 32, 13), kind="sans", text="Hiyuu", x=19, cy=7, size=9, outline=DARK, min=190)]
    base = label_sheet(orig, pal, edits, textured=True)
    edits = [dict(rect=(0, y, 124, h), kind="sans", text=t, x=2, cy=y + h / 2, size=size) for y, h, r, t in STAT398]
    return label_sheet(base, pal, edits)


def draw_399(orig, pal):
    size = fit_size([(t, r + 4) for _, _, r, t in STAT399], 15)
    edits = [dict(rect=(17, 1, 32, 13), kind="sans", text="Ronin", x=19, cy=7, size=9, outline=DARK, min=190)]
    base = label_sheet(orig, pal, edits, textured=True)
    edits = [dict(rect=(0, y, 96, h), kind="sans", text=t, x=2, cy=y + h / 2, size=size) for y, h, r, t in STAT399]
    return label_sheet(base, pal, edits)


def draw_400(orig, pal):
    edits = [dict(rect=(0, y, 100, h + 1), kind="px", text=t, x=2, y=y + (h - 16) // 2 + 0) for y, h, t in PX400]
    return label_sheet(orig, pal, edits)


def draw_401(orig, pal):
    edits = [dict(rect=(kx, y, 126 - kx, h), kind="px", text=t, x=x, y=y + (h - 16) // 2) for y, h, kx, t, x in PX401]
    return label_sheet(orig, pal, edits)


def draw_prompt(orig, pal):
    edits = [
        dict(rect=(24, 170, 116, 19), kind="px", text="End your party's", x=26, y=172),
        dict(rect=(88, 190, 118, 20), kind="px", text="turn?", x=26, y=192),
        dict(rect=(60, 212, 42, 17), kind="px", text="Yes", x=66, y=213),
        dict(rect=(124, 212, 52, 17), kind="px", text="No", x=142, y=213),
    ]
    return label_sheet(orig, pal, edits, textured=True, min_ch=150)


def nav(x_next, x_end, cy, y0, w=27):
    """次へ / 終了 beside the two button icons; only ~26 px between the icons, so the condensed face."""
    return [dict(rect=(x_next - 1, y0, w, 17), kind="sans", text="Next", x=x_next, cy=cy, size=15),
            dict(rect=(x_end - 1, y0, w, 17), kind="sans", text="End", x=x_end, cy=cy, size=15)]


NAVBTN = nav(12, 54, 249, 240)


def draw_465(orig, pal):
    cells = [("Move", 29, 139), ("Skill", 29, 158), ("Item", 29, 178), ("Equip", 29, 199), ("Wait", 29, 220),
             ("Skill", 92, 139), ("Item", 92, 158), ("Equip", 92, 178), ("Wait", 92, 199)]
    edits = [dict(rect=(cx - 25, cy - 10, 50, 20), kind="px", text=t, x=cx - 4 * len(t), y=cy - 8)
             for t, cx, cy in cells]
    return label_sheet(orig, pal, edits + NAVBTN, textured=True, min_ch=170)


KAUSHAN = "KaushanScript-Regular.ttf"
CREAM = (240, 245, 215, 255)
GLOW = (120, 124, 120, 255)


def black_fill(orig, rects):
    """Copy of orig with the rects painted in the sheet's background colour (bottom-right pixel)."""
    from collections import Counter
    img = orig.copy()
    bg = Counter(orig.getdata()).most_common(1)[0][0]
    for r in rects:
        bp.clear(img, (r[0], r[1], r[0] + r[2], r[1] + r[3]), bg)
    return img


def text_lines(img, lines, name, size, cx, cy, lh, fill, stroke=0, sfill=None, angle=0):
    """Return an RGBA layer with centred lines (optionally rotated about (cx, cy), clockwise degrees)."""
    items = bp.stack(lines, bp.font(name, size), cx, cy, lh, fill, stroke, sfill)
    lay = bp.text_layer(img.size, items)
    if angle:
        lay = lay.rotate(-angle, center=(cx, cy), resample=Image.BICUBIC)
    return lay


def draw_thanks(orig, pal):
    """521: big white brush message, 4 columns of vertical Japanese -> 4 horizontal lines, credit below."""
    base = black_fill(orig, [(0, 0, 256, 256)])
    lines = ["Thank you for", "spending so many", "hours with", "Gehouchou!"]
    f, size = gfx.fit_lines(ImageDraw.Draw(base), lines, KAUSHAN, 244, 200, 62, 0, gap=1.0)
    lay = text_lines(base, lines, KAUSHAN, size, 128, 102, size * 1.0, CREAM)
    credit = text_lines(base, ["- The Majin Staff -"], KAUSHAN, 20, 128, 235, 22, CREAM)
    return gfx.snap(Image.alpha_composite(Image.alpha_composite(base, lay), credit), pal)


def draw_awaken_banner(orig, pal):
    """183-186: 目醒めよ― glowing white across the bottom of the animal plates."""
    base = black_fill(orig, [(0, 176, 256, 64)])
    lay = text_lines(base, ["Awaken—"], KAUSHAN, 56, 128, 206, 60, WHITE, 3, GLOW)
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def draw_373(orig, pal):
    base = black_fill(orig, [(0, 0, 128, 224)])
    lay = text_lines(base, ["Awaken—"], KAUSHAN, 26, 63, 108, 30, (248, 0, 0, 255))
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def draw_374(orig, pal):
    """374: six frames of 目醒めよ dissolving (wave warp, then shredding); the dash at x>=190 is a separate piece."""
    rows = [2, 40, 79, 119, 159, 199]
    amp = [0, 2, 4, 6, 8, 11]
    base = black_fill(orig, [(0, y, 190, 40) for y in rows])
    out = base.copy()
    f = bp.font(KAUSHAN, 36)
    rng = np.random.RandomState(7)
    for i, y0 in enumerate(rows):
        row = Image.new("RGBA", (190, 40), (0, 0, 0, 255))
        ImageDraw.Draw(row).text((95, 20), "Awaken", font=f, fill=WHITE, anchor="mm")
        a = np.array(row)
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        sx = np.clip(xx + amp[i] * np.sin(yy / 5.0 + i), 0, w - 1).astype(int)
        sy = np.clip(yy + (amp[i] * 0.5) * np.sin(xx / 9.0 + 2 * i), 0, h - 1).astype(int)
        warped = a[sy, sx]
        if i >= 3:  # shredding: thin diagonal gaps
            gap = ((xx + 2 * yy + i * 3) % 11 < (i - 2)) & (rng.rand(h, w) < 0.6)
            warped[gap] = (0, 0, 0, 255)
        out.alpha_composite(Image.fromarray(warped), (0, y0))
    return gfx.snap(out, pal)


def draw_237(orig, pal):
    base = black_fill(orig, [(0, 0, 192, 122)])
    lines = ["Exquisite Sword", "Single Flash"]
    f, size = gfx.fit_lines(ImageDraw.Draw(base), lines, KAUSHAN, 190, 118, 60, 0, gap=1.0)
    lay = bp.text_layer(base.size, [((2, 2 + size * 1.1 * i), t, f, WHITE, "la", 0, None) for i, t in enumerate(lines)])
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def draw_88(orig, pal):
    """88: 勇気 / 友情 / 愛 in three glowing vertical words -> the English words turned 90 degrees, one column each."""
    cols = [("Courage", (11, 105, 58, 124)), ("Friendship", (87, 103, 64, 125)), ("Love", (172, 130, 58, 62))]
    base = black_fill(orig, [(c[0] - 2, c[1] - 2, c[2] + 4, c[3] + 4) for _, c in cols])
    f = bp.font(KAUSHAN, 28)
    dd = ImageDraw.Draw(Image.new("L", (4, 4)))
    size = 28
    while max(dd.textlength(w, font=bp.font(KAUSHAN, size)) for w, _ in cols) > 118:
        size -= 1
    f = bp.font(KAUSHAN, size)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    for word, (x, y, w, h) in cols:
        t = Image.new("RGBA", (int(dd.textlength(word, font=f)) + 12, size + 16), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((t.width / 2, t.height / 2), word, font=f, fill=CREAM, anchor="mm", stroke_width=2,
                               stroke_fill=GLOW)
        t = t.rotate(-90, expand=True)
        lay.alpha_composite(t, (int(x + w / 2 - t.width / 2), int(y + 4)))
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def draw_234(orig, pal):
    base = black_fill(orig, [(0, 0, 128, 178), (0, 178, 256, 78)])
    f, size = gfx.fit_lines(ImageDraw.Draw(base), ["Full of", "Energy!!"], KAUSHAN, 126, 170, 60, 0, gap=1.0)
    lay = text_lines(base, ["Full of", "Energy!!"], KAUSHAN, size, 64, 88, size * 1.15, WHITE)
    f2, s2 = gfx.fit_lines(ImageDraw.Draw(base), ["Full of Courage"], KAUSHAN, 250, 64, 60, 0, gap=1.0)
    red = text_lines(base, ["Full of Courage"], KAUSHAN, s2, 128, 222, s2, (248, 0, 0, 255), 0, None)
    return gfx.snap(Image.alpha_composite(Image.alpha_composite(base, lay), red), pal)


def draw_202(orig, pal):
    """202: plaque 大和神社 (dark brush on wood) and 封 (white) -> Yamato Shrine / Seal."""
    a = np.array(orig.convert("RGB")).astype(int)
    mask = np.zeros(a.shape[:2], bool)
    # board interior only (x 11-53, y 10-77): the dark frame around it stays; kanji are the near-black pixels
    inner = np.zeros(a.shape[:2], bool)
    inner[10:78, 11:54] = True
    mask = bp.grow(inner & (a.sum(axis=2) < 150), 1) & inner
    # refill with random samples of the board's own dithered grain, so the texture carries on under the lettering
    pool = a[inner & ~mask].astype(np.uint8)
    rng = np.random.RandomState(202)
    arr = np.array(orig.convert("RGBA"))
    arr[mask, :3] = pool[rng.randint(0, len(pool), mask.sum())]
    base = Image.fromarray(arr)
    base = black_fill(base, [(0, 86, 64, 66)])
    lines = ["Yamato", "Shrine"]
    _, size = gfx.fit_lines(ImageDraw.Draw(base), lines, KAUSHAN, 40, 60, 20, 0, gap=1.0)
    lay = text_lines(base, lines, KAUSHAN, size, 32, 44, size * 1.15, (32, 0, 0, 255))
    lay2 = text_lines(base, ["Seal"], KAUSHAN, 33, 31, 120, 34, WHITE)
    return gfx.snap(Image.alpha_composite(Image.alpha_composite(base, lay), lay2), pal)


def draw_377(orig, pal):
    """377: lantern 火盗 -> ARSON / THEFT stretched tall like the kanji."""
    a = np.array(orig.convert("RGB")).astype(int)
    mask = np.zeros(a.shape[:2], bool)
    mask[42:210, 24:104] = a[42:210, 24:104].sum(axis=2) < 430  # stop short of the lantern's shaded edges
    mask = bp.grow(mask, 2)
    # refill each row by interpolating across the mask from the clean paper on either side (keeps the paper's gradient)
    arr = np.array(orig.convert("RGBA"))
    for y in range(42, 210):
        bad = mask[y, 18:112]
        if bad.any():
            xs = np.arange(18, 112)
            for c in range(3):
                arr[y, 18:112, c][bad] = np.interp(xs[bad], xs[~bad], arr[y, 18:112, c][~bad].astype(float))
    base = Image.fromarray(arr)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    f = bp.font("Cinzel.ttf", 60, 900)
    for word, (x, y, w, h) in (("ARSON", (25, 54, 78, 64)), ("THEFT", (25, 126, 78, 74))):
        t = Image.new("RGBA", (400, 120), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((200, 60), word, font=f, fill=(24, 12, 0, 255), anchor="mm")
        t = t.crop(t.getbbox()).resize((w, h), Image.LANCZOS)
        lay.alpha_composite(t, (x, y))
    return gfx.snap(Image.alpha_composite(base, lay), pal)


def draw_470(orig, pal):
    """470: side of the lantern with slivers of 大盗; the lettering is cut off by the sheet edge, so just clean it."""
    a = np.array(orig.convert("RGB")).astype(int)
    mask = np.zeros(a.shape[:2], bool)
    mask[50:210, 0:40] = a[50:210, 0:40].sum(axis=2) < 200
    mask = bp.grow(mask, 1)
    return gfx.snap(bp.nearest(orig, mask, ~mask & (a.sum(axis=2) > 400)), pal)


def draw_547(orig, pal):
    return bp.draw_speech(orig, pal, ["[Dragon]", "I am the Dragon..."], [64, 75])


def draw_551(orig, pal):
    return bp.draw_speech(orig, pal, ["[Hirasaka]", "Darkness beckons..."], [64, 75])


def draw_396(orig, pal):
    # ミス! / 見切り! (hit-text sprites right after the digits), 9 px tall slots
    pop = [dict(rect=(83, 48, 18, 11), kind="sans", text="Miss!", x=84, cy=53, size=8, outline=DARK),
           dict(rect=(103, 48, 25, 11), kind="sans", text="Evade!", x=104, cy=53, size=8, outline=DARK)]
    return label_sheet(orig, pal, nav(43, 83, 129, 121, 26) + pop)


def battle_title(n, dx=0):
    size = fit_size([(f"Battle {n}", 42)], 14)
    return dict(rect=(6 + dx, 13, 44 + (dx and 4), 17), kind="sans", text=f"Battle {n}", x=8 + dx, cy=21, size=size,
                outline=DARK, min=140)


def draw_403(orig, pal):
    edits = [battle_title(2), battle_title(2, 184)]  # second copy of the title at the top right
    for i in range(12):
        cy = 35 + 10 * i
        dim = i == 7
        edits.append(dict(rect=(8, cy - 4, 15, 9), kind="sans", text=str(i + 1), x=15.5, cy=cy, size=9, anchor="mm",
                          fill=(150, 150, 150, 255) if dim else WHITE, min=70 if dim else 150))
    return label_sheet(orig, pal, edits + NAVBTN, textured=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []

    def save(rel, k, img, cls, en, rects, note):
        img.save(os.path.join(OUT, gfx.key(rel, k) + ".png"))
        rows.append((rel, k, cls, en, rects, note))

    ks = [88, 183, 184, 185, 186, 202, 234, 237, 373, 374, 377, 396, 397, 398, 399, 400, 401, 403, 464, 465, 470, 521,
          547, 551]
    ef = bp.load(EF, ks)
    for k, fn, en, note in [
        (397, draw_397, "Wood / Fire / Earth / Metal / Water", "木属性 火属性 土属性 金属性 水属性"),
        (398, draw_398, "Hiyuu; Level, Shikigami Weakness, Experience, Attack, Defense, Spirit, AP, HP, Five Phases",
         "緋勇 レベル 式神弱点 経験値 攻撃力 防御力 精神力 行動力 生命力 五行属性"),
        (399, draw_399, "Ronin; Skill No., Five Phases, Skill Form, Skill Level, Effect Power, AP Cost, Range, Element, "
                        "Class, Target Area", "浪人 技番号 五行属性 技型 技レベル 効果力 消費行動力 射程 属性 種別 攻撃個所"),
        (400, draw_400, "Disabled / Support/Heal / Class", "状態不能 支援回復 種別"),
        (401, draw_401, "D-Pad; <symbol> Button; SELECT Button; START Button", "方向キー ○ボタン ×ボタン □ボタン △ボタン SELECTボタン STARTボタン"),
        (396, draw_396, "Next / End (next to the button icons); Miss! / Evade! (after the digits); the rest of the sheet is sprites",
         "次へ 終了 ミス! 見切り!"),
        (403, draw_403, "Battle 2 (twice, top left and top right); tags 1-12; Next / End",
         "第弐戦 (x2) 壱弐参四伍六七八九拾 拾壱 拾弐 次へ 終了"),
        (464, draw_prompt, "End your party's turn? Yes No", "味方のターンを終了しますか？ はい いいえ"),
        (521, draw_thanks, "Thank you for spending so many hours with Gehouchou! - The Majin Staff -",
         "長い時間 外法帖を 遊んで頂き ありがとうございます ―魔人スタッフ一同―"),
        (183, draw_awaken_banner, "Awaken—", "目醒めよ―"), (184, draw_awaken_banner, "Awaken—", "目醒めよ―"),
        (185, draw_awaken_banner, "Awaken—", "目醒めよ―"), (186, draw_awaken_banner, "Awaken—", "目醒めよ―"),
        (373, draw_373, "Awaken—", "目醒めよ― (red, vertical)"),
        (374, draw_374, "Awaken (6 dissolve frames; the dash at x>=190 is untouched)", "目醒めよ"),
        (377, draw_377, "ARSON / THEFT", "火盗 (lantern)"),
        (470, draw_470, "(cleaned: slivers of the lantern lettering at the sheet edge)", "大盗 (partial)"),
        (237, draw_237, "Exquisite Sword / Single Flash", "絶妙剣 一閃"),
        (88, draw_88, "Courage / Friendship / Love", "勇気 友情 愛"),
        (234, draw_234, "Full of Energy!! / Full of Courage", "元気満々!! 勇気満円"),
        (202, draw_202, "Yamato Shrine plaque; Seal", "大和神社 封"),
        (547, draw_547, "[Dragon] I am the Dragon...", "【竜】わらわが竜じゃ・・・。"),
        (551, draw_551, "[Hirasaka] Darkness beckons...", "【比良坂】闇が誘う・・・・。"),
        (465, draw_465, "Move Skill Item Equip Wait Next End", "移動 技 道具 装備 待機 次へ 終了"),
    ]:
        o, p = ef[k]
        save(EF, k, fn(o, p), "label", en, "", note)
    with open(os.path.join(gfx.GFX, "efceat_misc.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("file\ttim\tclass\ten\trects\tnote\n")
        for r in rows:
            f.write("\t".join(str(v) for v in r) + "\n")
    print(len(rows), "images")


if __name__ == "__main__":
    main()
