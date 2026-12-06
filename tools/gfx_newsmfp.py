"""Group newsmfp: the Gotenyama broadsheet page (DATY/SHOP/NEWS.MFP, 8 tiles) -> English PNGs.

    python -X utf8 tools/gfx_newsmfp.py      writes gfx/newsmfp.tsv, gfx/out/newsmfp/*.png and
                                             work/gfx/tmp_newsmfp/page_{jp,en}.png (stitched stored page, for checking)

Stored page 480 x 1024 (the game shows it turned 90 deg CW, 1024 x 480, like NEWS_D; method: gfx/news/README.txt):
    left column  x   0..239 : TIM 3, 2, 1, 0 (y 0, 256, 512, 768)
    right column x 240..479 : TIM 7, 6, 5, 4
Blocks below are written in the DISPLAY (turned) view, "@kind X,Y,W,H [clear=X,Y,W,H;..] [align=..]" then English
lines, and converted to stored rects for the gfx_news typesetter (same kinds, fonts, wrapping, turning rule).
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx  # noqa: E402
import gfx_news as gn  # noqa: E402

REL = "DATY/SHOP/NEWS.MFP"
OUT = os.path.join(gfx.GFX, "out", "newsmfp")
TMP = os.path.join(os.path.dirname(gfx.GFX), "work", "gfx", "tmp_newsmfp")
GRID = ((3, 7), (2, 6), (1, 5), (0, 4))  # (left, right) tile of each 256-row of the stored page
PW, PH = 480, 1024

BLOCKS = """
# top date strip 慶応弐年 四月拾日
@rot 326,4,364,17 clear=320,3,376,21
Keiou 2 (1866) - April 10

# masthead 綺傳讀賣
@mast 930,38,72,278 clear=929,37,74,280
Tales of Wonder

# contents list (right to left): 御殿山桜見処 / 御殿山由来之段 / 綺譚桜之花
@list 977,346,20,114 clear=975,344,24,118
Gotenyama Blossom Viewing
@list 956,346,19,114 clear=954,344,21,118
Origin of Gotenyama
@list 934,346,20,114 clear=932,344,21,118
Tale of the Cherry Blossoms

# ad boxes 如月骨董品店 (元禄創業) / 久寿屋 (そば処) / 弁天堂 (江戸之華 大輪花火); the small side texts are dropped
@label 557,73,24,98 clear=554,47,31,119;557,166,24,5;560,171,21,2 raw=1
Kisaragi Antiques
@label 557,195,24,110 clear=554,189,31,120 raw=1
Kusuya
@label 557,336,24,110 clear=554,331,31,118 raw=1
Bentendou

# article 1: 風光明媚也御殿山 (江戸品川)
@head 861,271,39,181 clear=860,270,41,183
Shinagawa, Edo|Gotenyama's Scenic Beauty
@list 834,280,20,170 clear=832,278,24,174
Keiou 2, April 10 - Gotenyama
@body 603,280,225,170 clear=601,278,229,174
Since early April the Yoshino cherries of Gotenyama have been opening, and now they bloom riotously, with Mt. Fuji spread far across the view. This place is Edo's very paradise. Some visitors have even come all the way from Kamigata to see the blossoms. Teahouses at the foot of Gotenyama and merchants and peddlers in great numbers gather, and the place bustles.

# article 2: 御殿山由来之段
@head 499,67,29,153 clear=498,66,31,155
Origin of Gotenyama
@body 43,52,444,187 clear=41,50,448,191
Gotenyama's origins reach back to the days of the third shogun. It is the site of Doukan Oota's mansion, a place of scenic beauty where Yoshino cherries, brought over from Mt. Yoshino itself, bloom riotously. It came to be called Gotenyama, the Palace Hill, because the third shogun, Iemitsu, had a lodge built here to rest in during his falconry outings. When he visited, it served as the tea gathering ground of Kobori Enshu, the priest Takuan and others, and it still keeps that air. Since the Kyouhou era it has been known across the land as a cherry blossom spot, and it has become a famous sight of Edo. Teahouses line the foot of the hill, and the whole place bustles.

# article 3: 綺譚桜之花
@head 499,287,29,134 clear=498,285,31,138
Tale of the Cherry Blossoms
@body 266,258,222,190 clear=264,256,226,200
A single cherry tree stands deep in Gotenyama. It is a tree that never blooms. A hundred years ago, Mitsu, a courtesan of Yoshiwara, hanged herself from this tree, and ever since it has been a cherry that does not bloom. For this reason it is also called the Hanging Cherry. No one may approach it. Should anyone draw near, Mitsu's ghost appears and drags them into the tree. Never go near the Hanging Cherry!

# signature 慶応弐年 四月拾日 / 綺傳讀賣 杏花 (the square seal stays)
@label 208,258,38,132 clear=206,256,40,136
Keiou 2, April 10|Tales of Wonder, Kyouka
"""


def to_stored(r):
    X, Y, W, H = r
    return (Y, PW * 0 + (PH - 1) - (X + W - 1), H, W)


def stored_blocks():
    """BLOCKS (display coords) -> gfx_news block dicts (stored coords)."""
    path = os.path.join(TMP, "blocks_stored.txt")
    os.makedirs(TMP, exist_ok=True)
    out = []
    for line in BLOCKS.splitlines():
        if line.startswith("@"):
            kind, rect, *opts = line.split()
            r = to_stored(tuple(map(int, rect.split(","))))
            o = []
            for p in opts:
                k, v = p.split("=")
                if k == "clear":
                    v = ";".join(",".join(map(str, to_stored(tuple(map(int, c.split(","))))))
                                 for c in v.split(";"))
                o.append(f"{k}={v}")
            line = f"{kind} {','.join(map(str, r))} {' '.join(o)}"
        out.append(line)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return gn.parse(path)


def stitch():
    page = Image.new("RGBA", (PW, PH))
    for i, (a, b) in enumerate(GRID):
        page.paste(gfx.original(REL, a), (0, i * 256))
        page.paste(gfx.original(REL, b), (240, i * 256))
    return page


def tile_box(t):
    for i, row in enumerate(GRID):
        if t in row:
            return row.index(t) * 240, i * 256


def build():
    blocks = stored_blocks()
    jp = stitch()
    cl = [r for b in blocks for r in b["clear"]]
    page = gn.clear(jp, cl, 1, [r for b in blocks if b["raw"] for r in b["clear"]])
    for b in blocks:
        gn.place(page, b)
    page = gfx.snap(page, gfx.palette(REL, 3))
    os.makedirs(OUT, exist_ok=True)
    jp.save(os.path.join(TMP, "page_jp.png"))
    page.save(os.path.join(TMP, "page_en.png"))
    rows = []
    for t in range(8):
        x0, y0 = tile_box(t)
        o = gfx.original(REL, t)
        im = o.copy()
        im.paste(page.crop((x0, y0, x0 + 240, y0 + 256)), (0, 0))
        if im.tobytes() == o.tobytes():
            continue
        rs = [(max(cx, x0) - x0, max(cy, y0) - y0, min(cx + cw, x0 + 240) - max(cx, x0),
               min(cy + ch, y0 + 256) - max(cy, y0)) for cx, cy, cw, ch in cl
              if max(cx, x0) < min(cx + cw, x0 + 240) and max(cy, y0) < min(cy + ch, y0 + 256)]
        assert gfx.outside(o, im, rs) == 0, f"TIM {t}: pixels changed outside the rects"
        im.save(os.path.join(OUT, gfx.key(REL, t) + ".png"))
        en = " / ".join(" ".join(b["text"])[:40] for b in blocks
                        if any(r[0] < x0 + 240 and x0 < r[0] + r[2] and r[1] < y0 + 256 and y0 < r[1] + r[3]
                               for r in b["clear"]))
        rows.append((t, en, rs))
    with open(os.path.join(gfx.GFX, "newsmfp.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("file\ttim\tclass\ten\trects\tnote\n")
        for t, en, rs in rows:
            f.write("\t".join([REL, str(t), "news", en, ";".join("%d,%d,%d,%d" % r for r in rs),
                               "Gotenyama broadsheet page tile"]) + "\n")
    print(len(rows), "images")


if __name__ == "__main__":
    build()
