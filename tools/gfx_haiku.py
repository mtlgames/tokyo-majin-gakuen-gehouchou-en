"""Group haiku: 句詠み fragments, DATS/EFFECT/EFCEAT.MFP TIM 337-372 -> English PNGs.

    python -X utf8 tools/gfx_haiku.py     writes gfx/haiku.tsv and gfx/out/haiku/*.png

Each TIM holds a vertical text strip in x 0..31 (white, dark outline) above a texture tile (y 224, or y 160 from
TIM 361). English is Kaushan Script, white with a dark outline, set rotated 90 degrees clockwise (reads top to
bottom, like the vertical Japanese); a long fragment drops to two lines.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx  # noqa: E402

REL = "DATS/EFFECT/EFCEAT.MFP"
OUT = os.path.join(gfx.GFX, "out", "haiku")
W = 32
T = {337: ("月はやし", "The moon is swift"), 338: ("春の夢", "A spring dream"), 339: ("燭の火を", "The candle flame"),
     340: ("青雲や", "Blue clouds"), 341: ("人恋し", "Longing for people"), 342: ("藪影や", "Thicket shadows"),
     343: ("むつかしき", "So troublesome"), 344: ("時雨るるや", "The drizzling rain"), 345: ("うめ一輪", "One plum blossom"),
     346: ("肌のよき", "Fine, smooth skin"), 347: ("夢さって", "The dream is gone"), 348: ("一笊の", "A basketful of"),
     349: ("こずえは雨を", "Treetops in the rain"), 350: ("気の違わぬが", "Not yet out of my mind"),
     351: ("こずえは雨を", "Treetops in the rain"), 352: ("太虚に雪の", "Snow in the great void"),
     353: ("灯ともしごろを", "At the hour of lamplight"), 354: ("蝶と眠るも", "Sleeping with butterflies"),
     355: ("拍子も見えず", "No rhythm in sight"), 356: ("黒木つむ屋の", "A hut of stacked logs"),
     357: ("いちりんほどの", "No more than one bloom"), 358: ("石に眠らん", "To sleep on a stone"),
     359: ("又一匂い", "One more fragrance"), 360: ("塩やとけゆく", "Salt melts away"), 361: ("待ちながら", "While I wait"),
     362: ("恨めしい", "Bitter resentment"), 363: ("春の夕", "A spring evening"), 364: ("降のこり", "Lingering snow"),
     365: ("桜散る", "Cherry blossoms fall"), 366: ("他生の縁", "Bonds of past lives"), 367: ("里神楽", "Village kagura"),
     368: ("窓あかり", "Window light"), 369: ("あたたかさ", "Such warmth"), 370: ("花の山", "A mountain of flowers"),
     371: ("宵の梅", "Plum at dusk"), 372: ("夏百日", "A hundred summer days")}
FILL, EDGE = (248, 248, 248, 255), (8, 8, 8, 255)


def kau(size):
    return gfx.font("KaushanScript-Regular.ttf", size)


def layout(text, H):
    """(font, lines) with the biggest size whose rotated block fits W x H; one line first, then two."""
    f = kau(16)  # one size for the whole group; the longest fragment fits the 160 px strips at 16
    if f.getlength(text) + 6 > H:
        raise SystemExit("does not fit: " + text)
    return f, [text]


def make(k, jp, en):
    orig = gfx.original(REL, k)
    pal = gfx.palette(REL, k)
    a = np.array(orig)
    H = 224 if k < 361 else 160
    f, lines = layout(en, H)
    lh = int(f.size * 1.45)
    L = int(max(f.getlength(t) for t in lines)) + 8
    tmp = Image.new("RGBA", (L, lh * len(lines) + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    for i, t in enumerate(lines):
        d.text((4, 1 + i * lh), t, font=f, fill=FILL, stroke_width=1, stroke_fill=EDGE)
    tmp = tmp.rotate(-90, expand=True)  # clockwise
    t = np.array(tmp)
    t[..., 3] = np.where(t[..., 3] > 110, 255, 0)
    full = a.copy()
    full[0:H, 0:W] = 0
    x0 = max(0, (W - t.shape[1]) // 2)
    h = min(t.shape[0], H)
    w = min(t.shape[1], W)
    full[0:h, x0:x0 + w] = t[:h, :w]
    new = gfx.snap(Image.fromarray(full), pal)
    r = (0, 0, W, H)
    assert gfx.outside(orig, new, [r]) == 0
    new.save(os.path.join(OUT, gfx.key(REL, k) + ".png"))
    return dict(tim=k, en=" / ".join(lines), rects="%d,%d,%d,%d" % r, note=f"句詠み fragment {jp}")


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [make(k, *v) for k, v in sorted(T.items())]
    with open(os.path.join(gfx.GFX, "haiku.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("file\ttim\tclass\ten\trects\tnote\n")
        for r in rows:
            f.write(f"{REL}\t{r['tim']}\ttitle\t{r['en']}\t{r['rects']}\t{r['note']}\n")
    print(len(rows), "images")


if __name__ == "__main__":
    main()
