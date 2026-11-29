"""Group efceat_titles: full-screen episode title cards in DATS/EFFECT/EFCEAT.MFP -> English PNGs.

    python -X utf8 tools/gfx_efceat_titles.py     writes gfx/efceat_titles.tsv and gfx/out/efceat_titles/*.png

Each image: "Episode N" (or Side Story N / Final Episode) over the English title (same titles as gfx_episodes.EN),
white Cinzel Bold on transparent, inside the area the old title + number occupied.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx  # noqa: E402
from gfx_episodes import EN, fit  # noqa: E402

REL = "DATS/EFFECT/EFCEAT.MFP"
OUT = os.path.join(gfx.GFX, "out", "efceat_titles")

# TIM -> (number, Japanese title, part); number: int, "Final", or "Side n"
T = {172: (1, "縁"), 176: (1, "因果"), 387: (2, "妖變"), 388: (1, "縁"), 389: (3, "白蛇抄"), 390: (4, "付喪"), 391: (5, "刺客"),
     392: (6, "妖洛行"), 393: (7, "夜祭"), 394: (8, "月嘯"), 405: (9, "蛍"), 406: (10, "紅絢"), 407: (11, "燧火", 1),
     408: (12, "燧火", 2), 409: (13, "螺旋"), 410: (14, "縁"), 411: (15, "妖變"), 412: (16, "白蛇抄"), 413: (17, "付喪"),
     414: (18, "刺客"), 415: (19, "妖洛行"), 416: (20, "夜祭"), 417: (21, "月嘯"), 418: (22, "蛍"), 419: (23, "紅絢"),
     420: (24, "燧火", 1), 421: (25, "燧火", 2), 422: (26, "螺旋"), 423: (1, "因果"), 424: (2, "外法"), 425: (3, "異端"),
     426: (4, "情歌"), 427: (5, "血契"), 428: (6, "群狼"), 429: (7, "菩薩眼"), 430: (8, "傀儡"), 431: (9, "残照"),
     432: (10, "魔教"), 433: (11, "慟哭", 1), 434: (12, "慟哭", 2), 435: (13, "虚空"), 436: (14, "因果"), 437: (15, "外法"),
     438: (16, "異端"), 439: (17, "情歌"), 440: (18, "血契"), 441: (19, "群狼"), 442: (20, "菩薩眼"), 443: (21, "傀儡"),
     444: (22, "残照"), 445: (23, "魔教"), 446: (24, "慟哭", 1), 447: (25, "慟哭", 2), 448: (26, "虚空"), 449: (27, "無双"),
     450: (28, "剣客"), 451: (29, "呪禁"), 452: (30, "蟲姫"), 453: (31, "前夜"), 454: (32, "黄龍"), 455: ("Final", "真神"),
     456: (34, "前夜", 2), 457: (35, "黄龍"), 458: ("Side 1", "幻燈"), 459: ("Side 2", "遠雷"), 461: ("Final", "真神")}
WHITE = (248, 248, 248)


def cin(size):
    f = gfx.font("Cinzel.ttf", size)
    f.set_variation_by_axes([700])
    return f


def sans(size):
    return gfx.font("PTSansNarrow-Bold.ttf", size)


def head(num):
    if num == "Final":
        return "Final Episode"
    if isinstance(num, str):
        return "Side Story " + num.split()[1]
    return f"Episode {num}"


def make(k, spec):
    num, jp = spec[0], spec[1]
    part = spec[2] if len(spec) > 2 else None
    orig = gfx.original(REL, k)
    pal = gfx.palette(REL, k)
    a = np.array(orig)
    ys, xs = np.where(a[..., 3] > 0)
    wide = xs.max() > 200  # 172 / 176: the number sits far right as its own piece
    H = max(int(ys.max()) + 1, 87) if wide else orig.size[1]  # narrow cards: words stack down the title strip
    # the 144-wide cards are 3 sprite strips (title x<80, reading, number) that animate apart: all ink in x<80
    box_w = 122 if wide else 78
    x0 = 4 if wide else 1
    clear = (0, 0, 256, H) if wide else (0, 0, max(144, int(xs.max()) + 1), H)
    img = Image.new("L", orig.size, 0)
    d = ImageDraw.Draw(img)
    hf = sans(18)  # Cinzel's digits read as roman numerals (1 -> I), so the numbered line is a plain sans
    hs = head(num)
    while hf.getlength(hs) > box_w:
        hf = sans(hf.size - 1)
    d.text((x0, 1), hs, font=hf, fill=215)
    y = 1 + int(hf.size * 1.3)
    ph = 15 if part else 0
    # a long word in the narrow strip: draw it wider, then squeeze to the strip (down to 55%) rather than go tiny
    title = EN[jp] if wide else {"菩薩眼": "Bodhi- sattva Eye"}.get(jp, EN[jp])  # hyphenated for the strip
    sx = 1.0 if wide else min(1.0, max(0.55, fit(title, cin, box_w, H - y - ph - 2, 40, gap=1.15, floor=6)[1] / 24))
    f, size, lines = fit(title, cin, int(box_w / sx), H - y - ph - 2, 40, gap=1.15, floor=10)
    lay = Image.new("L", (int(box_w / sx) + 4, H), 0)
    for t in lines:
        ImageDraw.Draw(lay).text((0, y), t, font=f, fill=255)
        y += int(size * 1.15)
    sq = lay.resize((round(lay.width * sx), H), Image.LANCZOS)
    img.paste(sq, (x0, 0), sq)  # the title sits below the header: the mask keeps the header pixels
    if part:
        pf = sans(16)
        d.text((x0, y), f"Part {part}", font=pf, fill=230)
    cov = np.array(img).astype(float) / 255
    out = np.zeros(a.shape, np.uint8)
    v = (WHITE[0] * np.clip(cov * 1.1, 0, 1)).astype(np.uint8)
    on = cov > 0.3
    out[on] = np.dstack([v, v, v, np.full(v.shape, 255, np.uint8)])[on]
    # keep every pixel outside the cleared rect as it was
    full = a.copy()
    cx0, cy0, cx1, cy1 = clear[0], clear[1], clear[0] + clear[2], clear[1] + clear[3]
    full[cy0:cy1, cx0:cx1] = out[cy0:cy1, cx0:cx1]
    new = gfx.snap(Image.fromarray(full), pal)
    # pixels outside the clear rect are original palette colours; snap leaves them alone
    r = clear
    assert gfx.outside(orig, new, [r]) == 0
    new.save(os.path.join(OUT, gfx.key(REL, k) + ".png"))
    en = hs + ": " + EN[jp] + (f", Part {part}" if part else "")
    return dict(tim=k, en=en, rects="%d,%d,%d,%d" % r, note=f"第N話 {jp}")


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [make(k, s) for k, s in sorted(T.items())]
    with open(os.path.join(gfx.GFX, "efceat_titles.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("file\ttim\tclass\ten\trects\tnote\n")
        for r in rows:
            f.write(f"{REL}\t{r['tim']}\ttitle\t{r['en']}\t{r['rects']}\t{r['note']}\n")
    print(len(rows), "images")


if __name__ == "__main__":
    main()
