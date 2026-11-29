"""Group signs: town-map destination signboards (KEEP.MFP), Koshu-kaido route map stations and the Magami
Academy gate sign (BGSCR.MFP). `python -X utf8 tools/gfx_signs.py` -> gfx/out/signs/*.png + gfx/signs.tsv.
Vertical Japanese becomes English rotated 90 degrees (reads downward) where the sign is too narrow for horizontal
lines (16 px strips, 20 px station pills); the gate sign gets horizontal lines."""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gfx  # noqa: E402
from gfx_menus import CZ, PB, bright, erase, finish, put  # noqa: E402

INK = (36, 22, 10, 255)

KEEP = {1: ("Ryusenji", "龍泉寺"), 2: ("Riverbed", "河原"), 3: ("Yoshiwara", "吉原"),
        4: ("Kisaragi Antiques", "如月骨董品店"), 5: ("Shop", "?屋 (illegible)"), 6: ("Soba Shop", "蕎麦屋"),
        7: ("Dojo", "道場"), 8: ("Oribe Shrine", "織部神社"), 9: ("Teahouse", "茶屋"), 10: ("Nachi Falls", "那智滝"),
        11: ("Naito-Shinjuku", "内藤新宿"), 12: ("Plaza", "広場"), 13: ("Lookout", "見張り櫓"),
        14: ("Yoshi Grove", "夜氏之杜"), 15: ("Mount Futara", "双羅山"), 16: ("Chapel", "礼拝堂")}


def vtext(img, text, box, size=12, font=PB, ink=INK, minx=0.55, **kw):
    """English reading downward inside box=(x,y,w,h) (rotated 90 degrees clockwise)."""
    x, y, w, h = box
    lay = Image.new("RGBA", (h, w), (0, 0, 0, 0))
    put(lay, text, (0, 0, h, w), font, size, fill=ink, minx=minx, **kw)
    img.alpha_composite(lay.rotate(-90, expand=True), (x, y))


def keep_sign(en):
    def fn(img):
        a = np.array(img).astype(float)
        lum = a[..., :3].sum(axis=2) / 3
        for y in range(img.height):
            row = lum[y]
            bg = a[y][row >= np.percentile(row, 70)].mean(axis=0)   # the sign's paper colour on this row
            ink = row < row.max() * 0.62
            a[y][ink] = bg
        out = Image.fromarray(a.clip(0, 255).astype("uint8"))
        vtext(out, en, (1, 2, img.width - 2, img.height - 4), size=13)
        return out
    return fn


# station pills: (text, (x, y, w, h) of the old lettering)
ST39 = [("Kami-Torisawa", (31, 64, 15, 62), "上鳥沢"), ("Shimo-Torisawa", (51, 58, 17, 66), "下鳥沢"),
        ("Inume", (83, 46, 14, 58), "犬目"), ("Nodajiri", (109, 42, 15, 68), "野田尻"),
        ("Tsurukawa", (135, 38, 16, 66), "鶴川"), ("Uenohara", (168, 52, 15, 66), "上野原"),
        ("Sekino", (203, 72, 15, 70), "関野"), ("Yoshino", (228, 76, 18, 70), "吉野"),
        ("Yose", (254, 72, 18, 72), "寄瀬"), ("Obara", (280, 76, 15, 66), "小原"),
        ("Kobotoke Pass", (260, 8, 17, 48), "小仏峠")]
ST40 = [("Kuronoda", (14, 80, 13, 64), "黒野田"), ("Amida", (47, 68, 17, 64), "阿弥陀"),
        ("Shirano", (76, 68, 15, 56), "白野"), ("Naka-Hatsukari", (107, 78, 17, 60), "中初狩"),
        ("Shimo-Hatsukari", (135, 80, 16, 66), "下初狩"), ("Kami-Hanasaki", (169, 100, 13, 60), "上花咲"),
        ("Shimo-Hanasaki", (200, 106, 16, 66), "下花咲"), ("Otsuki", (242, 128, 10, 40), "大月"),
        ("Komabashi", (272, 130, 10, 40), "駒橋"), ("Saruhashi", (305, 126, 12, 42), "猿橋"),
        ("Katsura River", (164, 18, 16, 36), "桂川"), ("Mount Fuji", (75, 166, 16, 44), "富士山")]


def stations(lst):
    def fn(img):
        for t, box, _ in lst:
            img = erase(img, box, "diffuse", lambda r: r[..., :3].sum(axis=2) / 3 < 120, grow=1)
        for t, box, _ in lst:
            vtext(img, t, box, size=11)
        return img
    return fn


def gate(line):
    def fn(img, box):
        img = erase(img, box, "diffuse", lambda r: r[..., :3].sum(axis=2) / 3 < 95, grow=4)
        put(img, line, (122, box[1] + 10, 84, 60), CZ, 26, wght=800, fill=(30, 18, 8, 255), minx=0.7)
        return img
    return lambda img: fn(img, GATE_BOX[line])


GATE_BOX = {"Magami": (121, 80, 86, 140), "Academy": (121, 4, 86, 130)}

SPECS = {}
for k, (en, jp) in KEEP.items():
    SPECS[("DATS/TALK/KEEP.MFP", k)] = (en, jp, keep_sign(en))
SPECS[("DATS/ADV/BGSCR.MFP", 39)] = ("; ".join(t for t, _, _ in ST39), " ".join(j for _, _, j in ST39), stations(ST39))
SPECS[("DATS/ADV/BGSCR.MFP", 40)] = ("; ".join(t for t, _, _ in ST40), " ".join(j for _, _, j in ST40), stations(ST40))
for k in (50, 51):
    SPECS[("DATS/ADV/BGSCR.MFP", k)] = ("Magami", "真神", gate("Magami"))
SPECS[("DATS/ADV/BGSCR.MFP", 52)] = ("Academy", "學舎", gate("Academy"))


def main():
    out_dir = os.path.join(gfx.GFX, "out", "signs")
    os.makedirs(out_dir, exist_ok=True)
    rows = ["file\ttim\tclass\ten\trects\tnote"]
    for (rel, k), (en, jp, fn) in SPECS.items():
        orig = gfx.original(rel, k)
        out, rects = finish(fn(orig.copy()), rel, k)
        out.save(os.path.join(out_dir, gfx.key(rel, k) + ".png"))
        rows.append(f"{rel}\t{k}\tsigns\t{en}\t{rects}\t{jp}")
    with open(os.path.join(gfx.GFX, "signs.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
