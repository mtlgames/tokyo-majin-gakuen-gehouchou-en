"""Group menus: redraw small menu / card / title graphics (gfx/menus.tsv). `python -X utf8 tools/gfx_menus.py`
regenerates gfx/out/menus/*.png from the table SPECS below (one entry per image; gfx/menus.tsv is written from it).
The drawing helpers (erase, put, tilt ...) are shared by tools/gfx_signs.py and tools/gfx_news.py."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gfx  # noqa: E402

REPO = gfx.REPO
FONTS = gfx.FONTS
KA, CZ, PN, PB = "KaushanScript-Regular.ttf", "Cinzel.ttf", "PTSansNarrow-Regular.ttf", "PTSansNarrow-Bold.ttf"
WHITE, BLACK = (255, 255, 255, 255), (0, 0, 0, 255)


def fnt(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if wght:
        f.set_variation_by_axes([wght])
    return f


def erase(img, box, how="clear", pred=None, grow=2, iters=120, fill=None):
    """Remove old lettering in box=(x,y,w,h). how: clear (transparent), fill (flat colour), diffuse (mask = pred(region
    float array HxWx4) grown by `grow`; surrounding colours diffused in; for lettering over artwork)."""
    x, y, w, h = box
    if how == "clear":
        img.paste((0, 0, 0, 0), (x, y, x + w, y + h))
        return img
    if how == "fill":
        img.paste(fill, (x, y, x + w, y + h))
        return img
    a = np.array(img).astype(float)
    reg = a[y:y + h, x:x + w]
    mask = pred(reg)
    for _ in range(grow):
        m = mask.copy()
        m[1:] |= mask[:-1]
        m[:-1] |= mask[1:]
        m[:, 1:] |= mask[:, :-1]
        m[:, :-1] |= mask[:, 1:]
        mask = m
    known, cur = ~mask, reg.copy()
    cur[mask] = 0
    for _ in range(iters):
        ws, acc = np.zeros(mask.shape), np.zeros(reg.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(cur, (dy, dx), (0, 1)) * k[..., None]
            ws += k
        f = mask & ~known & (ws > 0)
        cur[f] = acc[f] / ws[f][:, None]
        known |= f
    a[y:y + h, x:x + w] = cur
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def bright(t):
    return lambda r: (r[..., :3].min(axis=2) > t) & (r[..., 3] > 60)


def label(text, font, size, fill=WHITE, stroke=0, sfill=BLACK, shadow=None, xscale=1.0, wght=None, track=0, gap=1.0):
    """Render (possibly multi-line) text to a tight RGBA layer."""
    f = fnt(font, size, wght)
    lines = text.split("|")
    pad = stroke + 2 + (max(abs(shadow[0]), abs(shadow[1])) if shadow else 0)
    ws = []
    for t in lines:
        ws.append(sum(f.getlength(c) + track for c in t) if track else f.getlength(t))
    lh = int(size * 1.15 * gap)
    W, H = int(max(ws)) + 2 * pad + 2, lh * len(lines) + 2 * pad + 2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, t in enumerate(lines):
        x0 = pad + (max(ws) - ws[i]) / 2
        y0 = pad + i * lh
        passes = []
        if shadow:
            passes.append(((shadow[0], shadow[1]), shadow[2], 0))
        passes.append(((0, 0), fill, stroke))
        for (dx, dy), col, sw in passes:
            d = ImageDraw.Draw(lay)
            if track:
                x = x0
                for c in t:
                    d.text((x + dx, y0 + dy), c, font=f, fill=col, stroke_width=sw, stroke_fill=sfill)
                    x += f.getlength(c) + track
            else:
                d.text((x0 + dx, y0 + dy), t, font=f, fill=col, stroke_width=sw, stroke_fill=sfill)
    bb = lay.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    lay = lay.crop(bb)
    if xscale != 1.0:
        lay = lay.resize((max(1, round(lay.width * xscale)), lay.height), Image.LANCZOS)
    return lay


def put(img, text, box, font, size, align="c", valign="m", minx=0.7, min_size=6, **kw):
    """Draw text into box=(x,y,w,h): the largest size <= size that fits (condensing down to minx first)."""
    x, y, w, h = box
    # prefer no condensing (down to size 8 / min_size), then squeeze to minx
    for mx, lo in ((1.0, max(min_size, min(8, size))), (minx, min_size)):
        for s in range(size, lo - 1, -1):
            lay = label(text, font, s, **kw)
            if lay.height <= h and lay.width * mx <= w:
                break
        else:
            continue
        break
    else:
        raise ValueError(f"{text!r} does not fit {box}")
    if lay.width > w:
        lay = lay.resize((w, lay.height), Image.LANCZOS)
    px = x + {"l": 0, "c": (w - lay.width) // 2, "r": w - lay.width}[align]
    py = y + {"t": 0, "m": (h - lay.height) // 2, "b": h - lay.height}[valign]
    img.alpha_composite(lay, (px, py))
    return s, lay.size


def pix(img, text, x, y, col=WHITE, scale=1):
    """Tiny 3x5 caps pixel font (for 24 px orbs)."""
    d = ImageDraw.Draw(img)
    for ch in text:
        g = P35[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "#":
                    d.rectangle([x + c * scale, y + r * scale, x + (c + 1) * scale - 1, y + (r + 1) * scale - 1], fill=col)
        x += 4 * scale
    return img


def tilted(layer, deg):
    return layer.rotate(deg, resample=Image.BICUBIC, expand=True)


P35 = {
    "A": ["###", "# #", "###", "# #", "# #"], "B": ["## ", "# #", "## ", "# #", "## "],
    "C": ["###", "#  ", "#  ", "#  ", "###"], "D": ["## ", "# #", "# #", "# #", "## "],
    "E": ["###", "#  ", "## ", "#  ", "###"], "F": ["###", "#  ", "## ", "#  ", "#  "],
    "G": ["###", "#  ", "# #", "# #", "###"], "H": ["# #", "# #", "###", "# #", "# #"],
    "I": ["###", " # ", " # ", " # ", "###"], "J": ["  #", "  #", "  #", "# #", "###"],
    "K": ["# #", "# #", "## ", "# #", "# #"], "L": ["#  ", "#  ", "#  ", "#  ", "###"],
    "M": ["# #", "###", "###", "# #", "# #"], "N": ["###", "# #", "# #", "# #", "# #"],
    "O": ["###", "# #", "# #", "# #", "###"], "P": ["###", "# #", "###", "#  ", "#  "],
    "R": ["## ", "# #", "## ", "# #", "# #"], "S": ["###", "#  ", "###", "  #", "###"],
    "T": ["###", " # ", " # ", " # ", " # "], "U": ["# #", "# #", "# #", "# #", "###"],
    "V": ["# #", "# #", "# #", "# #", " # "], "W": ["# #", "# #", "###", "###", "# #"],
    "Y": ["# #", "# #", " # ", " # ", " # "], "Z": ["###", "  #", " # ", "#  ", "###"],
    "Q": ["###", "# #", "# #", "###", "  #"], "X": ["# #", "# #", " # ", "# #", "# #"],
}


def changed_rects(orig, out, grow=5):
    """Bounding boxes (x,y,w,h) of the changed pixels, nearby changes merged."""
    from scipy import ndimage
    a, b = np.array(orig), np.array(out)
    ch = (a != b).any(axis=2)
    lab, n = ndimage.label(ndimage.binary_dilation(ch, iterations=grow))
    rs = []
    for sl in ndimage.find_objects(lab):
        sub = ch[sl]
        ys, xs = np.where(sub)
        if len(ys):
            rs.append((sl[1].start + xs.min(), sl[0].start + ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
    return rs


def finish(img, rel, k, rect_list=None):
    """snap to the TIM palette; -> (image, rects string of the changed areas)."""
    out = gfx.snap(img, gfx.palette(rel, k))
    orig = gfx.original(rel, k)
    rs = changed_rects(orig, out)
    assert gfx.outside(orig, out, rs) == 0
    return out, ";".join(",".join(str(int(v)) for v in r) for r in rs)


# --- per-image drawing -----------------------------------------------------------------------------------------------

SPECS = {}   # (file, tim) -> (en, rects "x,y,w,h;..", note, drawing function(img) -> img)


def spec(file, tim, en, rects, note):
    def deco(fn):
        SPECS[(file, tim)] = (en, rects, note, fn)
        return fn
    return deco


def disc(img, chap, n):
    img = erase(img, (88, 16, 210, 54), "diffuse", bright(165), grow=3)
    kw = dict(fill=(240, 240, 232, 255), stroke=1, sfill=(40, 24, 8, 255), wght=700, minx=0.8)
    put(img, "Please insert the " + chap, (88, 17, 208, 25), CZ, 17, **kw)
    put(img, f"[ To DISC {n} ]", (150, 47, 146, 20), CZ, 14, align="r", **kw)
    return img


# cover calligraphy: the big 陰 / 邪 top left is the first letter of the prompt line (in the English line already);
# bottom right reads right to left 鬼道衆之系譜 / 志士達之系譜, "Lineage of the Kidoushuu / Shishi"
DISC_ART = (18, 14, 70, 74), (95, 132, 188, 78)


def ink(r):
    """White calligraphy or its near-black, grey drop shadow."""
    rgb = r[..., :3]
    return bright(170)(r) | ((rgb.max(axis=2) < 80) & (np.ptp(rgb, axis=2) < 30))


def patch(img, box, pred, dy, grow=2):
    """Replace pred pixels in box (grown) with the pixels dy rows below: keeps the gold-leaf texture."""
    x, y, w, h = box
    a = np.array(img)
    mask = pred(a[y:y + h, x:x + w].astype(float))
    for _ in range(grow):
        m = mask.copy()
        m[1:] |= mask[:-1]
        m[:-1] |= mask[1:]
        m[:, 1:] |= mask[:, :-1]
        m[:, :-1] |= mask[:, 1:]
        mask = m
    a[y:y + h, x:x + w][mask] = a[y + dy:y + dy + h, x:x + w][mask]
    return Image.fromarray(a)


def disc_art(img, who, gold):
    if gold:  # disc 2's 陰 and its drop shadow lie on gold leaf: the same texture from below
        img = patch(img, DISC_ART[0], ink, 106)
        img = erase(img, DISC_ART[1], "diffuse", ink, grow=2)
    else:  # disc 3: white glyphs on a dark sky and figures, no shadow to remove
        for b in DISC_ART:
            img = erase(img, b, "diffuse", bright(170), grow=2)
    kw = dict(fill=(248, 248, 240, 255), stroke=2, sfill=(24, 16, 8, 255), wght=700)
    put(img, "Lineage of the", (130, 156, 186, 18), CZ, 15, align="r", **kw)
    put(img, who, (110, 174, 206, 36), CZ, 34, align="r", minx=0.8, **kw)
    return img


@spec("DATS/SYSTEM/DISC.MFP", 1, "Please insert the Yin Chapter / [ To DISC 2 ] / Lineage of the Kidoushuu", "",
      "陰之章を入れて下さい【DISC 2へ】 鬼道衆之系譜")
def _d1(img):
    return disc_art(disc(img, "Yin Chapter", 2), "Kidoushuu", True)


@spec("DATS/SYSTEM/DISC.MFP", 2, "Please insert the Evil Chapter / [ To DISC 3 ] / Lineage of the Shishi", "",
      "邪之章を入れて下さい【DISC 3へ】 志士達之系譜")
def _d2(img):
    return disc_art(disc(img, "Evil Chapter", 3), "Shishi", False)


def mode(img, box):
    """Most common opaque colour in box (x,y,w,h): the flat background to refill."""
    x, y, w, h = box
    px = [p for p in img.crop((x, y, x + w, y + h)).getdata() if p[3]]
    return max(set(px), key=px.count) if px else (0, 0, 0, 0)


# opening keyword cards: two glyph slots (y 20-74, 116-169), white on transparent
CARDS = {0: "Supreme|Ultimate", 1: "Demonic|Change", 2: "Destiny|Star", 3: "Gehou|Arts", 4: "Kidou|Way",
         5: "Dragon|Veins", 6: "Shiki-|gami", 7: "Bodhi-|sattva", 8: "Eye"}
CARD_JP = ["太極", "妖變", "宿星", "外法", "鬼道", "龍脈", "式神", "菩薩", "眼"]
CARD_EN = ["Supreme Ultimate", "Demonic Change", "Destiny Star", "Gehou Arts", "Kidou Way", "Dragon Veins",
           "Shikigami", "Bodhisattva", "Eye"]


def card(k):
    def fn(img):
        img = erase(img, (0, 0, 96, 192), "clear")
        slots = [(0, 18, 96, 58), (0, 114, 96, 58)]
        for i, t in enumerate(CARDS[k].split("|")):
            sl = slots[i] if k != 8 else (0, 18, 96, 58)
            put(img, t, sl, CZ, 22, wght=800, fill=(246, 246, 246, 255), shadow=(1, 1, (112, 112, 104, 255)), minx=0.8,
                min_size=22)
        return img
    return fn


for _k in range(9):
    SPECS[("DATY/FIVE_BG/OPENING.MFP", _k)] = (CARD_EN[_k], "0,0,96,192", CARD_JP[_k], card(_k))

MENU_EN = ["Detour / Setup","Formation / Load", "Check Battlefield", "Story So Far", "Choose Branch",
           "Save / Book", "Next Episode", "Start Battle", "Set Schedule"]
MENU_JP = ["寄り道設定", "編成読込", "戦場確認", "あらすじ", "分岐選択", "記録辞書", "次の話へ", "戦闘開始", "予定入力"]
MENU_Y = [(4, 21), (29, 46), (54, 71), (80, 95), (104, 121), (130, 147), (155, 171), (180, 197), (205, 221)]
MENU_RECTS = ";".join(f"0,{a - 2},126,{b - a + 6}" for a, b in MENU_Y)


# The hub / pre-battle menus draw single 25x25 cells of this sheet (insert.CELL_X), so a word must lie in the cells
# its kanji held: row -> [(first cell, cells, word)]. 寄り道|設定, 編成|読込, 記録|辞書 are separate buttons.
# Optional 4th field: x shift inside the cells (the hub draws 寄り道's 3 cells 5 px left of the column centre).
# 設定: "Settings" shrank to 13 pt in its 2 cells (playtest B4)
MENU_CELLS = {0: [(0, 3, "Detour", 5), (3, 2, "Setup")], 1: [(0, 2, "Formation"), (2, 2, "Load")],
              5: [(0, 2, "Save"), (2, 2, "Book")], 6: [(0, 4, "Next Episode")], 7: [(0, 4, "Start Battle")],
              8: [(0, 4, "Set Schedule")]}


def menu_sheet(img):
    kw = dict(fill=(240, 248, 232, 255), stroke=1, sfill=(32, 32, 40, 255), shadow=(1, 1, (16, 16, 8, 255)))
    for r, ((a, b), t) in enumerate(zip(MENU_Y, MENU_EN)):
        img = erase(img, (0, a - 2, 126, b - a + 6), "clear")
        if r not in MENU_CELLS:  # rows no menu draws cell by cell
            put(img, t, (2, a - 1, 122, 20), PB, 17, align="l", minx=0.8, **kw)
        for c, n, word, *dx in MENU_CELLS.get(r, []):
            dx = dx[0] if dx else 0
            put(img, word, (25 * c + 1 + dx, a - 1, 25 * n - 2, 20), PB, 17, minx=0.6, min_size=13, **kw)
    return img


for _f, _k in (("DATY/FIVE_BG/DETAILS.MFP", 6), ("DATY/FIVE_BG/HENSEI.MFP", 8)):
    SPECS[(_f, _k)] = ("; ".join(MENU_EN), MENU_RECTS, " ".join(MENU_JP), menu_sheet)


def order_cards(img):
    """出陣 / 強制 / 待機 cards: 3x5 pixel words, vertical, on each card."""
    words = [("GO", (232, 240, 255, 255), (24, 40, 160, 255)), ("MOVE", (232, 240, 255, 255), (24, 40, 160, 255)),
             ("WAIT", (24, 40, 200, 255), (232, 240, 255, 255))]
    for i, (w, ink, bg) in enumerate(words):
        cx = 16 + 32 * i
        img = erase(img, (cx - 7, 6, 14, 21), "diffuse", (lambda r: r[..., 0] > 120) if i < 2 else (lambda r: r[..., 0] < 150),
                    grow=0)
        lay = Image.new("RGBA", (4 * len(w), 5), (0, 0, 0, 0))
        pix(lay, w, 0, 0, ink)
        lay = lay.rotate(-90, expand=True).crop((0, 0, 5, 4 * len(w) - 1))
        img.alpha_composite(lay, (cx - 2, 17 - lay.height // 2))
    return img


SPECS[("DATY/FIVE_BG/DETAILS.MFP", 12)] = ("Go / Move / Wait", "4,4,86,24", "出陣 強制 待機", order_cards)
SPECS[("DATY/FIVE_BG/HENSEI.MFP", 7)] = ("Go / Move / Wait", "4,4,86,24", "出陣 強制 待機", order_cards)


def name_plate(first, last):
    def fn(img):
        img = erase(img, (0, 0, 49, 186), "clear")
        kw = dict(font=PB, fill=(240, 0, 0, 255), minx=0.85)
        put(img, first, (0, 8, 49, 84), size=22, **kw)
        put(img, last, (0, 100, 49, 70), size=22, **kw)
        return img
    return fn


SPECS[("DATY/FIVE_BG/NAME.MFP", 0)] = ("Kyougo|Houraiji", "0,0,49,186", "蓬莱寺 京梧", name_plate("Kyougo", "Houraiji"))
SPECS[("DATY/FIVE_BG/NAME.MFP", 1)] = ("Aoi|Misato", "0,0,49,186", "美里 藍", name_plate("Aoi", "Misato"))
SPECS[("DATY/FIVE_BG/CHNAME7.MFP", 1)] = ("Aoi|Misato", "0,0,49,186", "美里 藍", name_plate("Aoi", "Misato"))


TITLE = dict(fill=(246, 244, 240, 255), stroke=2, sfill=(24, 16, 16, 255), wght=700)


def title_fn(erases, puts, thr=205):
    """erases: [(x,y,w,h)]; puts: [(text, box, size, align)] (Cinzel white, dark outline)."""
    def fn(img):
        for b in erases:
            img = erase(img, b[:4], "diffuse", bright(b[4] if len(b) > 4 else thr), grow=3)
        for t, box, size, al in puts:
            put(img, t, box, CZ, size, align=al, minx=0.8, **TITLE)
        return img
    return fn


_hall = title_fn([(138, 16, 44, 122)], [("Hall of|Clashing|Swords", (96, 16, 128, 84), 24, "c")])
for _f, _k in (("DATY/FIVE_BG/DETAILS.MFP", 15), ("DATY/FIVE_BG/HENSEI.MFP", 9), ("DATY/SHOP/Y_BG.MFP", 38)):
    SPECS[(_f, _k)] = ("Hall of Clashing Swords", "138,16,44,122", "剣戟之間", _hall)
_RT = "276,10,44,134"
SPECS[("DATY/SHOP/Y_BG.MFP", 39)] = ("Ryuusenji Temple Basement", _RT, "龍泉寺地下", title_fn(
    [(274, 8, 46, 138, 170)], [("Ryuusenji Temple|Basement", (110, 14, 200, 56), 24, "r")]))
SPECS[("DATY/SHOP/Y_BG.MFP", 40)] = ("Oni Cave", _RT, "鬼岩窟", title_fn(
    [(274, 8, 46, 100, 170)], [("Oni Cave", (110, 14, 200, 30), 28, "r")]))
SPECS[("DATY/SHOP/Y_BG.MFP", 41)] = ("Mount Konron", _RT, "崑崙山", title_fn(
    [(274, 8, 46, 90)], [("Mount Konron", (110, 14, 200, 30), 28, "r")], thr=225))
SPECS[("DATY/SHOP/Y_BG.MFP", 53)] = ("Ramen Den / Fight!!", "12,10,100,112;240,10,76,130", "闘将!! 拉麺洞", title_fn(
    [(14, 12, 92, 116, 236), (242, 10, 74, 138, 236)],
    [("Ramen|Den", (8, 14, 104, 100), 30, "c"), ("Fight!!", (180, 14, 134, 40), 30, "r")], thr=215))
_H = [("Ryuusenji|Temple|Basement", "龍泉寺地下"), ("Oni|Cave", "鬼岩窟"), ("Mount|Konron", "崑崙山"), ("Ramen Den|Fight!!", "闘将!! 拉麺洞")]
for _k, (_t, _jp) in enumerate(_H):
    SPECS[("DATY/SHOP/HOLYLAND.MFP", _k)] = (_t.replace("|", " "), "56,2,45,148;4,2,94,60", _jp, title_fn(
        [(58, 2, 42, 146, {2: 225, 3: 236}.get(_k, 170))], [(_t, (4, 4, 94, 60), 16, "r")], thr=215))

SIKI_ANG = 21.4
SIKI_C = [(23.5, 14.5), (56, 28.5), (89, 41.5), (125, 53.5), (156, 66.5), (188, 79)]


def siki_elements(img):
    bg = (240, 240, 232, 255)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            p = px[x, y]
            if p[3] and p[0] < 215 and any(abs(x - cx) < 13 and abs(y - cy) < 12 for cx, cy in SIKI_C):
                px[x, y] = bg
    for (cx, cy), t in zip(SIKI_C, ["Wood", "Fire", "Earth", "Metal", "Water", "None"]):
        lay = label(t, PB, 11, fill=(16, 16, 8, 255)).rotate(-SIKI_ANG, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(lay, (round(cx - lay.width / 2), round(cy - lay.height / 2) + 1))
    return img


SPECS[("DATY/COMP/SIKI.MFP", 4)] = ("Wood Fire Earth Metal Water None", "0,0,220,93", "木火土金水無", siki_elements)


def siki_rei(img):
    # the yellow band carries one 8x8 glyph at about (22..30, 17..24): refill with the band's colour, write SPIRIT
    img = erase(img, (19, 14, 14, 14), "diffuse", lambda r: r[..., :3].max(axis=2) < 70, grow=1)
    lay = Image.new("RGBA", (23, 5), (0, 0, 0, 0))
    pix(lay, "SPIRIT"[:6], 0, 0, (24, 16, 0, 255))
    img.alpha_composite(lay.rotate(-14, resample=Image.BICUBIC, expand=True), (19, 14))
    return img


# SIKI 15 (one ~8 px glyph on a gold ruler) is left as is: nothing legible fits.


def siki_four(img):
    img = erase(img, (0, 0, 256, 64), "clear")
    for i, t in enumerate(["Curse", "Mind", "Charm", "Tag"]):
        halo = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        put(halo, t, (2, 14, 60, 36), KA, 24, fill=(214, 214, 214, 255), stroke=3, sfill=(40, 40, 40, 255), minx=0.8)
        img.alpha_composite(halo, (64 * i, 0))
    return img


SPECS[("DATY/COMP/SIKI.MFP", 20)] = ("Curse Mind Charm Tag", "0,0,256,64", "呪 念 符 札", siki_four)


# Emotion orbs (D36): 12x11 icons, the same art as the kenpuuchou-psx port's emotion row (its tools/emotions.py, D28)
ORB_ICONS = {
    "LOVE": (
        "............",
        ".###...###..",
        "#####.#####.",
        "###########.",
        "###########.",
        ".#########..",
        "..#######...",
        "...#####....",
        "....###.....",
        ".....#......",
        "............",
    ),
    "WORRY": (
        "..######....",
        ".#......#...",
        "#..####..#..",
        "#.#....#..#.",
        "#.#.##.#..#.",
        "#.#..#.#..#.",
        "#..##..#..#.",
        "#.....#..#..",
        ".#####..#...",
        ".......#....",
        "............",
    ),
    "JOY": (
        "...#####....",
        "..#.....#...",
        ".#.......#..",
        "#..#...#..#.",
        "#.........#.",
        "#.#.....#.#.",
        "#..#...#..#.",
        ".#..###..#..",
        "..#.....#...",
        "...#####....",
        "............",
    ),
    "PAL": (
        "..##....##..",
        ".####..####.",
        ".####..####.",
        "..##....##..",
        "............",
        ".####..####.",
        "######.#####",
        "######.#####",
        ".####..####.",
        ".#..#..#..#.",
        ".#..#..#..#.",
    ),
    "PITY": (
        "............",
        "..###..###..",
        ".#...##...#.",
        "#...#..#...#",
        "#...#..#...#",
        "#...#..#...#",
        "#...#..#...#",
        ".#...##...#.",
        "..###..###..",
        "............",
        "............",
    ),
    "SAD": (
        ".....#......",
        ".....#......",
        "....###.....",
        "....###.....",
        "...#####....",
        "..#######...",
        ".##.######..",
        ".##.######..",
        ".#########..",
        "..#######...",
        "...#####....",
    ),
    "COLD": (
        ".....#......",
        "...#.#.#....",
        "....###.....",
        "#.#..#..#.#.",
        ".##..#..##..",
        "###########.",
        ".##..#..##..",
        "#.#..#..#.#.",
        "....###.....",
        "...#.#.#....",
        ".....#......",
    ),
    "ANGER": (
        ".....#......",
        ".....##.....",
        "....###..#..",
        ".#..####.#..",
        ".##.#####...",
        ".#######.##.",
        "######.####.",
        "#####...###.",
        ".####...###.",
        "..###..###..",
        "...######...",
    ),
}
assert all(len(v) == 11 and all(len(r) == 12 for r in v) for v in ORB_ICONS.values())


ORB_GREEN, ORB_RED = (7, 9, 10, 11), (8, 12, 13, 14)


def blank_orb(k):
    """The orb with no kanji: a smooth 2D polynomial fitted to the shading of the same-colour orbs (ink and its
    anti-aliased edge left out, outliers dropped); the outer outline ring kept from the orb itself."""
    yy, xx = np.mgrid[0:24, 0:24]
    r2 = (yy - 11.5) ** 2 + (xx - 11.5) ** 2
    u, v = (xx - 11.5) / 11.5, (yy - 11.5) / 11.5
    terms = np.stack([u ** i * v ** j for i in range(4) for j in range(4 - i)], axis=-1)
    rows, vals = [], []
    for j in ORB_GREEN if k in ORB_GREEN else ORB_RED:
        a = np.array(gfx.original("DATS/ADV/ADVSYS.MFP", j).convert("RGBA")).astype(float)
        ink = a[..., :3].max(axis=2) <= 16  # the two darkest palette entries
        for _ in range(2):
            g = ink.copy()
            g[1:] |= ink[:-1]
            g[:-1] |= ink[1:]
            g[:, 1:] |= ink[:, :-1]
            g[:, :-1] |= ink[:, 1:]
            ink = g
        ok = ~ink & (r2 < 10.5 ** 2)
        rows.append(terms[ok])
        vals.append(a[ok][:, :3])
    A, B = np.concatenate(rows), np.concatenate(vals)
    keep = np.ones(len(A), bool)
    for _ in range(3):
        coef = np.linalg.lstsq(A[keep], B[keep], rcond=None)[0]
        res = np.abs(A @ coef - B).sum(axis=1)
        keep = res < 2.5 * np.median(res[keep]) + 1
    own = np.array(gfx.original("DATS/ADV/ADVSYS.MFP", k).convert("RGBA"))
    out = own.copy()
    body = r2 < 11 ** 2
    out[body, :3] = (terms[body] @ coef).clip(0, 255).astype("uint8")
    out[body, 3] = 255
    return Image.fromarray(out)


def orb(word, k):
    def fn(img):
        # as the original kanji: dark ink straight on a kanji-free orb
        img = blank_orb(k)
        for y, row in enumerate(ORB_ICONS[word]):
            for x, v in enumerate(row):
                if v == "#":
                    img.putpixel((6 + x, 6 + y), (16, 16, 16, 255))
        return img
    return fn


for _i, (_w, _jp) in enumerate([("LOVE", "愛"), ("WORRY", "悩"), ("JOY", "喜"), ("PAL", "友"), ("PITY", "同"),
                                ("SAD", "悲"), ("COLD", "冷"), ("ANGER", "怒")]):
    SPECS[("DATS/ADV/ADVSYS.MFP", 7 + _i)] = (_w.capitalize(), "3,5,18,14", _jp, orb(_w, 7 + _i))


def sim_pack(img):
    # (box to refill, new text, size, colour of the glyph) - the old glyph pixels are replaced by the plate's background
    # 188/200: not 熱戦 but the 第 and 戦 the battle HUD draws around the turn number (第壱戦, EXE 0x80024A08):
    # both blank: "Turn 13" is all text now (insert.TURN_CODE, owner 2026-12-06; was "Rd", D25)
    items = [((188, 5, 11, 15), "", 0), ((200, 7, 13, 13), "", 0), ((190, 23, 34, 34), "BAN", 13),
             ((224, 120, 26, 11), "Evade", 9), ((227, 133, 20, 11), "Miss", 9), ((224, 188, 28, 12), "Tiles", 9)]
    for box, t, s in items:
        x, y, w, h = box
        sub = img.crop((x, y, x + w, y + h))
        px = sorted([p for p in sub.getdata() if p[3]], key=lambda p: sum(p[:3]))
        bg = max(set(px), key=px.count)
        light = px[-1]
        mid = px[len(px) * 2 // 3]
        img = erase(img, box, "fill", fill=bg)
        if t:
            put(img, t, box, PB, s, fill=light, stroke=0, shadow=(1, 1, (60, 36, 12, 255)), minx=0.8)
    # 7x7 kanji numerals 壱..伍 / 六..拾 at (7k, 124 / 131): the Arts card numbers and the terrain panel's card slots
    # (playtest A6) -> pixel digits 1..10 in the glyphs' ink (index 7 at 2,125) on the clear index (0,124)
    ink, clear = img.getpixel((2, 125)), img.getpixel((0, 124))
    for k in range(10):
        x0, y0, s = 7 * (k % 5), 124 + 7 * (k // 5), str(k + 1)
        for y in range(7):
            for x in range(7):
                img.putpixel((x0 + x, y0 + y), clear)
        left = x0 + (7 - (4 * len(s) - 1)) // 2
        for i, ch in enumerate(s):
            for gy, row in enumerate(DIGITS35[ch]):
                for gx, v in enumerate(row):
                    if v == "#":
                        img.putpixel((left + 4 * i + gx, y0 + 1 + gy), ink)
    return img


DIGITS35 = {"0": ["###", "# #", "# #", "# #", "###"], "1": [" # ", "## ", " # ", " # ", "###"],
            "2": ["###", "  #", "###", "#  ", "###"], "3": ["###", "  #", " ##", "  #", "###"],
            "4": ["# #", "# #", "###", "  #", "  #"], "5": ["###", "#  ", "###", "  #", "###"],
            "6": ["###", "#  ", "###", "# #", "###"], "7": ["###", "  #", "  #", " # ", " # "],
            "8": ["###", "# #", "###", "# #", "###"], "9": ["###", "# #", "###", "  #", "###"]}
SPECS[("DAT/TIM/SIM_PACK.TIM", 0)] = ("(blank: turn text); Ban; Evade; Miss; Tiles; numerals 1-10",
                                      "188,5,11,15;200,7,13,13;190,23,34,34;224,120,26,11;227,133,20,11;224,188,28,12;"
                                      "0,124,35,14",
                                      "第 戦 (turn counter frame) 禁 見切り ミス マスく 壱弐参四伍六七八九拾", sim_pack)


# Button help glyphs (DETAILS / HENSEI TIM 0, docs/re/graphics.md): a 12x12 cell grid at x 144, y 191 drawn with
# CLUT 15 (index 15 clear, 9 white, 0 dark). Schedule draws 2-cell words, formation single cells 解 詳 装 出, so those
# first cells hold a whole short word. (row, first cell, cells, word); letters 3x5 caps stretched to 3x10.
HELP_WORDS = [(0, 0, 2, "OK"), (0, 2, 2, "INPUT"), (0, 4, 2, "VIEW"), (0, 6, 1, "INFO"), (0, 7, 1, ""),
              (1, 0, 2, "BACK"), (1, 2, 2, "START"), (1, 4, 2, "PREV"), (1, 6, 2, "NEXT"),
              (2, 0, 1, "EQP"), (2, 1, 1, ""), (2, 2, 1, "OFF"), (2, 3, 1, ""), (2, 4, 1, "GO"), (2, 5, 1, ""),
              (2, 6, 2, "SELECT")]
NARROW = {"I": ["#"] * 5, "F": ["##", "# ", "##", "# ", "# "]}  # INFO has to fit one 12 px cell


def button_help(img):
    rel = "DATY/FIVE_BG/DETAILS.MFP"
    clut = gfx.find(open(os.path.join(gfx.TREE, rel), "rb").read(), 0)[2]
    clear, white = gfx.colour(clut[15]), gfx.colour(clut[9])
    dark = (0, 0, 0, 0)  # index 0 (CLUT-0 transparent) is the dark outline in CLUT 15
    px = img.load()
    for r, c, n, word in HELP_WORDS:
        x0, y0, w = 144 + 12 * c, 191 + 12 * r, 12 * n
        glyphs = [NARROW[ch] if word == "INFO" and ch in NARROW else P35[ch] for ch in word]
        tw = sum(len(g[0]) for g in glyphs) + len(glyphs) - 1
        assert tw <= w, word
        ink = set()
        x = x0 + (w - tw) // 2
        for g in glyphs:
            for gy, row in enumerate(g):
                for gx, v in enumerate(row):
                    if v == "#":
                        ink |= {(x + gx, y0 + 1 + 2 * gy), (x + gx, y0 + 2 + 2 * gy)}
            x += len(g[0]) + 1
        for yy in range(y0, y0 + 12):
            for xx in range(x0, x0 + w):
                near = any((xx + a, yy + b) in ink for a in (-1, 0, 1) for b in (-1, 0, 1))
                px[xx, yy] = white if (xx, yy) in ink else dark if near else clear
    return img


# Sword-grade badges (DETAILS 5 = HENSEI 2): 15 cells of 8 px at x 84, y 12-23, shown with CLUT 27 (grey ramp: index
# 0 clear, 1 near-black, 8-15 grey to white), 3 cells per grade beside the item name: 新_物 上手物 業_物 大業物 神代物.
# CLUT 0 has 8-15 all transparent, so ink is drawn transparent: gfx.encode keeps the old index (the kanji strokes
# were 14, white) or writes 8 (grey 152).
GRADES = ["NEW", "FINE", "SHARP", "GREAT", "DIVINE"]


def sword_grades(img, rel, k):
    c0 = [gfx.colour(v) for v in gfx.find(open(os.path.join(gfx.TREE, rel), "rb").read(), k)[2][:16]]
    white, dark, clear = (0, 0, 0, 0), c0[1], c0[0]
    assert c0.count(dark) == c0.count(clear) == 1 and c0[8] == white
    px = img.load()
    for n, word in enumerate(GRADES):
        x0, y0, w = 84 + 24 * n, 12, 24
        ink, x = set(), x0 + (w - (4 * len(word) - 1)) // 2
        for ch in word:
            for gy, row in enumerate(P35[ch]):
                ink |= {(x + gx, y0 + 1 + 2 * gy + d) for gx, v in enumerate(row) if v == "#" for d in (0, 1)}
            x += 4
        for yy in range(y0, y0 + 12):
            for xx in range(x0, x0 + w):
                near = any((xx + a, yy + b) in ink for a in (-1, 0, 1) for b in (-1, 0, 1))
                px[xx, yy] = white if (xx, yy) in ink else dark if near else clear
    return img


# The 四大 element sprites beside the grades (x 204-235, y 12: 道 天 地 王, 8x10) stay kanji (D34: no established icons).
for _f, _k in (("DATY/FIVE_BG/DETAILS.MFP", 5), ("DATY/FIVE_BG/HENSEI.MFP", 2)):
    SPECS[(_f, _k)] = ("sword grades: " + " ".join(GRADES), "", "新_物 上手物 業_物 大業物 神代物",
                       lambda img, _f=_f, _k=_k: sword_grades(img, _f, _k))


# Side-trip (寄り道) hanging signboards: red brush names on wood, written top to bottom, a kana reading beside them.
# English turned 90 degrees clockwise (reads down, as the location captions: D28). (ink box, reading box, text box, en)
BOARDS = {("DATY/SHOP/YORI_1.MFP", 0): [((18, 8, 32, 146), (54, 45, 20, 90), (8, 8, 64, 150), "Kisaragi|Antiques"),
                                        ((90, 10, 50, 130), (136, 85, 16, 50), (84, 10, 64, 136), "Broadsheet|Seller"),
                                        ((162, 15, 52, 115), (205, 95, 20, 45), (158, 12, 64, 132), "Holy|Ground")],
          ("DATY/SHOP/YORI_2.MFP", 0): [((8, 10, 48, 150), (56, 75, 18, 80), (6, 10, 66, 150), "Shikigami|Creation")]}


def boards(img, rows):
    for ink_box, kana_box, (x, y, w, h), en in rows:
        img = erase(img, ink_box, "diffuse", lambda r: r[..., 0] - r[..., 1] > 100, grow=2)
        img = erase(img, kana_box, "diffuse", lambda r: r[..., :3].max(axis=2) < 100, grow=1)
        lay = Image.new("RGBA", (h, w), (0, 0, 0, 0))
        put(lay, en, (0, 0, h, w), KA, 30, fill=(208, 32, 24, 255), stroke=1, sfill=(48, 16, 8, 255), gap=0.9)
        img.alpha_composite(lay.rotate(-90, expand=True), (x, y))
    return img


for (_f, _k), _rows in BOARDS.items():
    SPECS[(_f, _k)] = ("signboards: " + "; ".join(r[3].replace("|", " ") for r in _rows), "",
                       "如月骨董品店 瓦版屋 霊場" if _k == 0 and "YORI_1" in _f else "式神創成",
                       lambda img, _rows=_rows: boards(img, _rows))


def edo_map(img):
    """BGPIC 30, the period map behind the next-episode narration (Perry at Uraga): the two big labels only; the
    tiny place names are map art (illegible at 1x)."""
    reds = [p for p in img.crop((74, 98, 94, 142)).getdata() if p[0] > p[1] + 60]
    # plate interior is x74-93, y98-141 between black borders (top y95-97, bottom y142-143): erase and draw inside only
    img = erase(img, (74, 98, 20, 44), "fill", fill=max(set(reds), key=reds.count))  # 浦賀 on its red plate
    lay = Image.new("RGBA", (42, 20), (0, 0, 0, 0))
    put(lay, "Uraga", (0, 0, 42, 20), PB, 16, fill=(16, 8, 8, 255))
    img.alpha_composite(lay.rotate(-90, expand=True), (74, 99))
    img = erase(img, (132, 82, 30, 50), "diffuse", lambda r: r[..., :3].max(axis=2) < 100, grow=1)  # 江戸城
    put(img, "Edo|Castle", (122, 88, 50, 38), PB, 16, fill=(16, 8, 8, 255), stroke=1, sfill=(200, 170, 110, 255))
    return img


SPECS[("DATS/ADV/BGPIC.MFP", 30)] = ("map labels: Uraga; Edo Castle", "", "浦賀 江戸城", edo_map)


def via_clut(img, rel, k, n, box, fn):
    """Edit box of a CLUT-0 image as the game shows it with CLUT n: fn(RGBA crop) -> crop, mapped back to indices."""
    clut = gfx.find(open(os.path.join(gfx.TREE, rel), "rb").read(), k)[2]
    c0 = [gfx.colour(v) for v in clut[:16]]
    cn = [gfx.colour(v)[:3] + (255,) for v in clut[16 * n:16 * n + 16]]
    x, y, w, h = box
    crop = img.crop((x, y, x + w, y + h))
    lut = {c: i for i, c in reversed(list(enumerate(c0)))}
    shown = Image.new("RGBA", crop.size)
    shown.putdata([cn[0 if p[3] == 0 else lut[p]] for p in crop.getdata()])
    edited = fn(shown)
    near = lambda p: min(range(16), key=lambda i: sum((a - b) ** 2 for a, b in zip(cn[i][:3], p[:3])))
    # unchanged pixels keep their index (CLUT n may repeat colours)
    crop.putdata([o if e == s else c0[near(e)]
                  for o, s, e in zip(crop.getdata(), shown.getdata(), edited.convert("RGBA").getdata())])
    img.paste(crop, (x, y))
    return img


PLAQUE_AT = (66, 190, 74, 38)  # the deployed-count plaque in TIM 0 (formation), shown with CLUT 12
PLAQUE = (12, 3, 60, 13)  # 出陣之志士, relative to PLAQUE_AT


def plaque(shown):
    dark = sorted(shown.getdata(), key=sum)[0]
    x, y, w, h = PLAQUE
    shown = erase(shown, (x, y, w, h + 3), "diffuse", lambda r: r[..., :3].max(axis=2) < 120, grow=1)
    put(shown, "Deployed", (x, y + 1, w, h), PB, 13, fill=dark, minx=0.8)
    return shown


def tim0(img, rel):
    return via_clut(button_help(img), rel, 0, 12, PLAQUE_AT, plaque)


for _f in ("DATY/FIVE_BG/DETAILS.MFP", "DATY/FIVE_BG/HENSEI.MFP"):
    SPECS[(_f, 0)] = ("Deployed; button help: " + " ".join(w for *_, w in HELP_WORDS if w), "",
                      "出陣之志士; 決定 入力 参見 詳細 / 戻る 実行 前へ 次へ / 装備 解除 出陣 選択",
                      lambda img, _f=_f: tim0(img, _f))


# Status-header sprites (DETAILS 10 = HENSEI 5, 156x10): birthday 月 (x 97-102) and 日 (x 105-109) after the digit
# sprites, rows 0-6 on a white field. 月 -> "/", 日 -> blank: "1/24" as the name-entry plate (D26).
def birthday(img):
    px = img.load()
    white, ink = px[104, 0], px[98, 0]
    for y in range(7):
        for x in range(96, 112):
            px[x, y] = white
        px[102 - (5 * y + 3) // 6, y] = ink
    return img


for _f, _k in (("DATY/FIVE_BG/DETAILS.MFP", 10), ("DATY/FIVE_BG/HENSEI.MFP", 5)):
    SPECS[(_f, _k)] = ("status header birthday: /", "", "月 日", birthday)


def main(only=None):
    out_dir = os.path.join(gfx.GFX, "out", "menus")
    os.makedirs(out_dir, exist_ok=True)
    rows = ["file\ttim\tclass\ten\trects\tnote"]
    for (rel, k), (en, rects, note, fn) in SPECS.items():
        if only and only not in rel:
            continue
        orig = gfx.original(rel, k)
        img = fn(orig.copy())
        out, rects = finish(img, rel, k)
        out.save(os.path.join(out_dir, gfx.key(rel, k) + ".png"))
        rows.append(f"{rel}\t{k}\tmenus\t{en}\t{rects}\t{note}")
    if not only:
        with open(os.path.join(gfx.GFX, "menus.tsv"), "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
