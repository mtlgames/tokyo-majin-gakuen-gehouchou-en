"""Redraw the EFCEAT.MFP dialogue stills (TIM 522-546, 548-550) in English.

Each still is a 160x96 sepia picture with a speaker tag and two lines of dialogue at the bottom left, plus a
page-end orb at the right (kept). Old lettering is inpainted, new lettering is PT Sans Narrow, light fill, soft
shadow, then snapped to the TIM's CLUT 0. Rows: gfx/captions.tsv (rewritten by this script).

Run: python -X utf8 tools/gfx_captions.py   (rewrites gfx/captions.tsv and every PNG under gfx/out/captions/)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gfx  # noqa: E402

FILE = "DATS/EFFECT/EFCEAT.MFP"
RECT = (16, 63, 116, 32)       # x, y, w, h: tag + both lines; the page-end orb (x 136+) stays
LEFT, MAXW = 20, 110
SIZE = 9
BASE = (71, 82, 92)            # baselines: speaker tag, line 1, line 2

# tim: (speaker, line 1, line 2, Japanese)
T = {
    522: ("Kyougo", "Oh, there goes a chickadee.", "Now ain't that poetic.", "おッ、四十雀が飛んでらァな。風流だねェ。"),
    523: ("Misato", "What... this power of mine", "is for.", "私の・・・この《力》が何のためにあるのか。"),
    524: ("Yuukei", "If I can protect my dear friends and", "comrades, the fight has meaning.", "大切な友や大切な仲間たちを護れるのであれば、それは闘う意味がある。"),
    525: ("Kosuzu", "You're right. Gazing at the sea", "like this might be nice, too.", "そうだね、こうして海を見るってのもいいかもね。"),
    526: ("Suzuri", "We have a mission", "from the shogunate.", "私たちには、公儀の使命があるのです。"),
    527: ("Takeru", "How beautiful it would be if", "fireworks of all colors went up.", "いろんな色の花火が上がったら、どんなに綺麗だろう―――って。"),
    528: ("Juurouta", "Looks like you like", "my nickname.", "俺の仇名、気に入ってくれたようだな。"),
    529: ("Kanon", "We closed the pass teahouse and", "opened a shop in Naitou-Shinjuku.", "峠の茶屋を畳んで、今度、この内藤新宿に店出す事になっただ。"),
    530: ("Girl in a Shabby Kimono", "So, really,", "I'm countin' on ya!", "せやからホンマ、よろしゅう頼むでッ。"),
    531: ("Baigetsu", "For now, simply", "as this star guides me—", "今はただ、この星の導くままに―――。"),
    532: ("Honoka", "Thank you for picking", "up my kimono.", "着物、拾っていただいてありがとうございました。"),
    533: ("Katsuno", "I know about that scroll, too.", "If you'll have me, I'll tell ya.", "その巻物の事なら、あたいも知ってる。あたいでよけりゃ、話してやるよ。"),
    534: ("Suspicious Young Man", "...So that ratio was too high", "after all, I suppose.", "・・・やはり、あれでは割合が多すぎたんでしょうかねえ。"),
    535: ("Mifuyu", "What do you want with me?", "", "私に何の用だ？"),
    536: ("Pisel", "Be at ease. Mifuyu's soul is still", "within this body.", "御安心を。ミフユの魂は、この身体の中に、ちゃんと存在します。"),
    537: ("Boy with a Monkey", "The name's Ryuu.", "", "俺の名前は、劉。"),
    538: ("Kozunu", "At last we have met,", "Bodhisattva Eye—.", "ついに、巡り遭えたな、《菩薩眼》よ―――。"),
    539: ("Alluring Woman", "Honestly, it sure is pouring.", "", "まったく、良く降るものさね。"),
    540: ("Kudou", "Still—", "maybe this too is part of fate...", "それにしても―――、宿命のひとつかもしれんな・・・。"),
    541: ("Kazamatsuri", "Yeah, it just came to me,", "all of a sudden...", "ああ、ふと、思ったんだよ・・・。"),
    542: ("Mikazuchi", "An air that gently embraces", "those around him.", "周りの者を優しく包みこんでしまうような雰囲気を。"),
    543: ("Mask Carver", "......", "", "・・・・・・。"),
    544: ("Nagare", "I would have made the one I hold", "dear unhappy for life.", "俺は大切な者を、一生不幸にしてしまうところだった。"),
    545: ("Mibu", "I shall neither run nor hide.", "Or are you afraid to die?", "俺は、逃げも隠れもせん。それとも、死ぬのが怖いか？"),
    546: ("Montenmaru", "I said I'm goin' to Edo too!", "I'll lend you folks a hand.", "わいも江戸に行くいうてんねん。あんさんらに協力したるわ。"),
    548: ("Taizan", "So you're the one the little", "birds keep chatterin' about.", "小鳥だぢがよぐ話じでるのはおめの事だったがあ～。"),
    549: ("Homura", "You fight lookin' straight ahead,", "without any doubts.", "迷う事なく、前を見て闘ってるんだってな。"),
    550: ("Chris", "Yes, this is the wind.", "The wind speaks to me.", "Ｙｅｓ，これは風だ。オレに、風が語りかけてくる。"),
}


def erase(img, box):
    """Inpaint the old lettering: pixels clearly brighter than their 9x9 median surround, grown 2 px."""
    x0, y0, x1, y1 = box
    a = np.array(img.convert("RGBA")).astype(float)
    g = np.array(img.convert("L")).astype(float)
    bg = np.array(img.convert("L").filter(ImageFilter.MedianFilter(9))).astype(float)
    m = np.zeros(g.shape, bool)
    m[y0:y1, x0:x1] = ((g - bg > 22) & (g > 80))[y0:y1, x0:x1]
    for _ in range(2):
        n = m.copy()
        n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
        m = n
    box_m = np.zeros(m.shape, bool)
    box_m[y0:y1, x0:x1] = True
    m &= box_m
    known = ~m
    cur = a.copy()
    cur[m] = 0
    for _ in range(80):
        wsum = np.zeros(m.shape)
        acc = np.zeros(a.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(cur, (dy, dx), (0, 1)) * k[..., None]
            wsum += k
        fill = m & ~known & (wsum > 0)
        cur[fill] = acc[fill] / wsum[fill][:, None]
        known = known | fill
    return Image.fromarray(cur.clip(0, 255).astype("uint8"))


def draw_line(canvas_mask, x, base, text, f):
    ImageDraw.Draw(canvas_mask).text((x, base), text, font=f, fill=255, anchor="ls")


def caption(tim, orig, pal):
    who, l1, l2, _ = T[tim]
    x, y, w, h = RECT
    img = erase(orig, (x, y, x + w, y + h))
    f = gfx.font("PTSansNarrow-Regular.ttf", SIZE)
    m = Image.new("L", orig.size, 0)
    draw_line(m, LEFT + 2, BASE[0], f"[{who}]", f)
    for t, b in ((l1, BASE[1]), (l2, BASE[2])):
        if t:
            draw_line(m, LEFT, b, t, f)
    ink = np.array(m)
    if ink[:, x + w:].any() or ink[:, :x].any():
        raise ValueError(f"{tim}: lettering leaves the clear rect")
    ink = np.clip(ink.astype(float) * 1.35, 0, 255).astype("uint8")
    m = Image.fromarray(ink)
    a = np.array(img.convert("RGBA")).astype(float)
    sh = np.zeros_like(ink)
    sh[1:, 1:] = ink[:-1, :-1]
    s = (sh / 255.0 * 0.7)[..., None]
    a[..., :3] = a[..., :3] * (1 - s)
    k = (ink / 255.0)[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + np.array([240, 232, 216]) * k
    a[..., 3] = 255
    return gfx.snap(Image.fromarray(a.clip(0, 255).astype("uint8")), pal)


def main():
    out = os.path.join(gfx.GFX, "out", "captions")
    os.makedirs(out, exist_ok=True)
    rows = ["file\ttim\tclass\ten\trects\tnote"]
    spec = "%d,%d,%d,%d" % RECT
    for tim in T:
        orig = gfx.original(FILE, tim)
        pal = gfx.palette(FILE, tim)
        new = caption(tim, orig, pal)
        new.save(os.path.join(out, gfx.key(FILE, tim) + ".png"))
        who, l1, l2, jp = T[tim]
        rows.append("\t".join([FILE, str(tim), "caption", f"[{who}] {l1} {l2}".strip(), spec, jp]))
    with open(os.path.join(gfx.GFX, "captions.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
