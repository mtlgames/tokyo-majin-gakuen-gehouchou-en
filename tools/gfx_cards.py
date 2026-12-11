"""Group cards: DATS/SLG/CARD.MFP battle intro cards (230 TIMs, 110x180 8bpp). One command regenerates all:
    python -X utf8 tools/gfx_cards.py
Writes gfx/cards.tsv and gfx/out/cards/*.png. The white panel is flat (248,248,248): the old lettering is cleared to
white, English is drawn horizontally in ink (8,8,8) with antialiasing, then snapped to the TIM's CLUT 0.
Place cards: Kaushan Script brush (Cinzel is too wide for the 55 px panel), size fitted per card. Condition cards: small Cinzel header + rule + PT Sans Narrow Bold."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx  # noqa: E402

R = "DATS/SLG/CARD.MFP"
SS = 4  # supersample
WHITE = (248, 248, 248, 255)
INK = 8
MINX = 0.66  # narrowest condensing before the size shrinks

# JP place -> English lines ('|' = line break)
PLACE = {
    "龍泉寺地下": "Ryuusenji|Temple|Basement", "鬼岩窟": "Oni|Cave", "崑崙山": "Mount|Konron", "拉麺洞": "Ramen|Cave",
    "甲州街道": "Koushuu|Road", "双羅山": "Mount|Futara", "鬼哭村": "Kikoku|Village",
    "内藤新宿通り": "Naitou-|Shinjuku|Street", "龍泉寺境内": "Ryuusenji|Temple|Grounds", "旗本屋敷": "Bannerman|Mansion",
    "井上屋敷庭": "Inoue|Mansion|Garden", "荻原屋": "Hagiwaraya", "飛鳥山": "Asukayama",  # 荻原屋: the card's 荻 for 萩原屋
    "小塚原刑場": "Kozukappara|Grounds", "御用船船倉": "Official|Ship|Hold", "京都祇園": "Kyoto|Gion",
    "弁天堂裏手": "Behind|Bentendou", "民家屋根": "Townhouse|Roof", "屋形船船上": "Aboard the|Pleasure|Boat",
    "郷蔵": "Village|Storehouse", "大川河原": "Ookawa|Riverbank", "内藤新宿": "Naitou-|Shinjuku",
    "ヴラド邸": "Vlad|Mansion", "礼拝堂": "Chapel", "龍泉寺": "Ryuusenji|Temple", "等々力渓谷": "Todoroki|Valley",
    "等々力不動境内": "Todoroki|Fudou|Grounds", "善養寺": "Zenyoji|Temple", "竹林": "Bamboo|Grove",
    "内藤新宿路地裏": "Naitou-|Shinjuku|Back Alley", "小石川": "Koishikawa", "井上屋敷車屋": "Inoue|Mansion|Carriage|House",
    "吉原": "Yoshiwara", "小伝馬町": "Kodenmachou", "京都山中": "Kyoto|Mountains", "池田屋前": "Outside|Ikedaya|Inn",
    "花園稲荷裏手": "Behind|Hanazono|Inari", "鬼哭村広場": "Kikoku|Village|Square", "人形屋敷庭": "Doll|Mansion|Garden",
    "鈴ヶ森刑場": "Suzugamori|Grounds", "ヴラド邸裏山": "Behind|Vlad|Mansion", "品川宿外れ": "Edge of|Shinagawa",
    "呉服問屋前": "Outside|Dry Goods|Wholesaler", "晴明神社": "Seimei|Shrine", "荒羅土山": "Mount|Ararat",
    "洞窟内": "Inside|the Cave", "富士山中": "Mount|Fuji|Slopes", "富士山頂": "Mount|Fuji|Summit",
    "龍泉洞": "Ryuusen|Cave", "見世物小屋": "Sideshow|Tent", "内藤新宿長屋": "Naitou-|Shinjuku|Tenement",
    "小石川療養所": "Koishikawa|Clinic", "両国": "Ryougoku", "仙台堀": "Sendai|Canal", "浅草寺": "Sensouji|Temple",
    "那智滝": "Nachi|Falls", "夜氏之杜": "Yoshi|Grove",
}
# JP defeat target -> English object ('' = all foes)
FOE = {
    "全": "all foes", "ジェフ": "Jeff", "九桐": "Kudou", "九角": "Kozunu", "十兵衛": "Juubei", "半蔵": "Hanzou",
    "地縛霊": "the Haunt", "奈涸": "Nagare", "崑崙": "Konron", "嵐王": "Ran'ou", "御神槌": "Mikazuchi",
    "怪猫": "the Cat", "是怨": "Zenon", "晴明": "Seimei", "柳生": "Yagyuu", "桔梗": "Kikyou", "武蔵": "Musashi",
    "沖田": "Okita", "泰山": "Taizan", "火邑": "Homura", "百鬼": "Nakiri", "神夷": "Kamui", "美冬": "Mifuyu",
    "葛乃": "Katsuno", "蜉蝣": "Kagerou", "邪龍": "the Wyrm", "雹": "Hyou", "黒蠅翁": "Kokujou-ou",
}
# TIM -> JP, read off work/gfx/sweep/DATS_SLG_CARD.MFP_0*.png ("C:x" = condition card defeating x)
SHEET = """
0 C:全|1 龍泉寺地下|2 C:全|3 龍泉寺地下|4 C:全|5 龍泉寺地下|6 C:全|7 龍泉寺地下|8 C:全|9 鬼岩窟|10 C:全|11 鬼岩窟|12 C:全
13 鬼岩窟|14 C:全|15 鬼岩窟|16 C:全|17 崑崙山|18 C:全|19 崑崙山|20 C:全|21 崑崙山|22 C:全|23 崑崙山|24 C:全|25 拉麺洞
26 C:全|27 甲州街道|28 C:全|29 甲州街道|30 C:全|31 双羅山|32 C:九桐|33 甲州街道|34 C:全|35 鬼哭村|36 C:全
37 内藤新宿通り|38 C:全|39 龍泉寺境内|40 C:全|41 旗本屋敷|42 C:御神槌|43 井上屋敷庭|44 C:全|45 荻原屋|46 C:桔梗|47 荻原屋
48 C:全|49 飛鳥山|50 C:奈涸|51 小塚原刑場|52 C:全|53 御用船船倉|54 C:全|55 京都祇園|56 C:全|57 弁天堂裏手|58 C:九桐
59 民家屋根|60 C:雹|61 屋形船船上|62 C:全|63 郷蔵|64 C:全|65 大川河原|66 C:泰山|67 大川河原|68 C:全|69 郷蔵|70 C:全
71 内藤新宿|72 C:全|73 内藤新宿|74 C:全|75 ヴラド邸|76 C:全|77 礼拝堂|78 C:全|79 龍泉寺|80 C:火邑|81 等々力渓谷
82 C:九角|83 等々力不動境内|84 C:全|85 等々力不動境内|86 C:全|87 龍泉寺境内|88 C:全|89 龍泉寺境内|90 C:全|91 善養寺
92 C:全|93 竹林|94 C:是怨|95 竹林|96 C:全|97 内藤新宿路地裏|98 C:美冬|99 内藤新宿路地裏|100 C:全|101 小石川
102 C:百鬼|103 井上屋敷車屋|104 C:全|105 吉原|106 C:全|107 荻原屋|108 C:全|109 小伝馬町|110 C:半蔵|111 小塚原刑場
112 C:全|113 京都山中|114 C:全|115 御用船船倉|116 C:全|117 池田屋前|118 C:全|119 花園稲荷裏手|120 C:全|121 鬼哭村広場
122 C:雹|123 人形屋敷庭|124 C:美冬|125 屋形船船上|126 C:沖田|127 双羅山|128 C:全|129 鈴ヶ森刑場|130 C:ジェフ
131 ヴラド邸裏山|132 C:全|133 品川宿外れ|134 C:全|135 鈴ヶ森刑場|136 C:葛乃|137 呉服問屋前|138 C:怪猫|139 呉服問屋前
140 C:全|141 等々力渓谷|142 C:全|143 等々力渓谷|144 C:晴明|145 晴明神社|146 C:全|147 荒羅土山|148 C:是怨|149 甲州街道
150 C:武蔵|151 内藤新宿|152 C:十兵衛|153 内藤新宿|154 C:ジェフ|155 内藤新宿|156 C:百鬼|157 洞窟内|158 C:蜉蝣|159 洞窟内
160 C:崑崙|161 洞窟内|162 C:全|163 洞窟内|164 C:神夷|165 洞窟内|166 C:沖田|167 洞窟内|168 C:全|169 富士山中|170 C:全
171 富士山中|172 C:柳生|173 富士山頂|174 C:邪龍|175 富士山頂|176 C:全|177 内藤新宿|178 C:全|179 内藤新宿|180 C:全
181 内藤新宿|182 C:全|183 内藤新宿|184 C:黒蠅翁|185 龍泉洞|186 C:ジェフ|187 内藤新宿|188 C:全|189 見世物小屋|190 C:全
191 鈴ヶ森刑場|192 C:地縛霊|193 内藤新宿長屋|194 C:桔梗|195 荻原屋|196 C:全|197 小石川療養所|198 C:御神槌
199 井上屋敷庭|200 C:全|201 鬼哭村|202 C:全|203 両国|204 C:雹|205 屋形船船上|206 C:全|207 郷蔵|208 C:全|209 ヴラド邸
210 C:全|211 仙台堀|212 C:全|213 浅草寺|214 C:全|215 那智滝|216 C:嵐王|217 那智滝|218 C:全|219 鬼哭村広場|220 C:全
221 鬼哭村広場|222 C:火邑|223 等々力渓谷|224 C:是怨|225 竹林|226 C:全|227 夜氏之杜|228 C:是怨|229 甲州街道
"""


def cards():
    out = []
    for t in SHEET.replace("\n", "|").split("|"):
        if t.strip():
            k, jp = t.split(None, 1)
            out.append((int(k), jp))
    assert [k for k, _ in out] == list(range(230)), "sheet transcription out of order"
    return out


def interior(img):
    """Bounding box of the flat white panel (x, y, w, h)."""
    px = img.load()
    pts = [(x, y) for y in range(img.height) for x in range(img.width) if px[x, y] == WHITE]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1


def line(text, fname, size, maxw, var=None, stroke=0):
    """Antialiased ink mask (mode L) of one line, condensed horizontally to fit maxw. -> (mask, xscale)."""
    f = gfx.font(fname, size * SS)
    if var:
        f.set_variation_by_name(var)
    b = f.getbbox(text)
    m = Image.new("L", (b[2] - b[0] + 2, int(size * SS * 1.5)), 0)
    ImageDraw.Draw(m).text((1 - b[0], 0), text, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
    bb = m.getbbox()
    m = m.crop((0, bb[1], m.width, bb[3]))  # tight vertically
    return m


def fit(lines, fname, start, maxw, var=None, floor=MINX, stroke=0):
    """Largest size whose lines all fit maxw with xscale >= floor. -> (size, [(mask scaled to 1x, ...)])."""
    for size in range(start, 6, -1):
        ms = [line(t, fname, size, maxw, var, stroke) for t in lines]
        if all(m.width / SS * floor <= maxw for m in ms):
            out = []
            xs = min(1.0, min(maxw / (m.width / SS) for m in ms))  # one condensing per card
            for m in ms:
                w = m.width / SS
                out.append(m.resize((max(1, round(w * xs)), max(1, round(m.height / SS))), Image.LANCZOS))
            return size, out
    raise ValueError(f"{lines} do not fit {maxw}")


def blit(canvas, m, cx, top):
    ink = Image.new("RGBA", m.size, (INK, INK, INK, 255))
    canvas.paste(ink, (round(cx - m.width / 2), round(top)), m)


def stack(canvas, masks, size, cx, top, gap):
    y = top
    for m in masks:
        blit(canvas, m, cx, y)
        y += max(m.height, round(size * 0.72)) + gap
    return y - gap


def block_h(masks, size, gap):
    return sum(max(m.height, round(size * 0.72)) for m in masks) + gap * (len(masks) - 1)


def draw(jp, orig, pal):
    x, y, w, h = interior(orig)
    img = orig.copy()
    ImageDraw.Draw(img).rectangle((x, y, x + w - 1, y + h - 1), fill=WHITE)
    cx, maxw = x + w / 2, w - 6
    d = Image.new("RGBA", img.size, WHITE)  # panel-only canvas, composited back inside the rect
    if jp.startswith("C:"):
        hs, hm = fit(["Victory", "Condition"], "Cinzel.ttf", 12, maxw, "Bold")
        foe = "Defeat|" + FOE[jp[2:]] + "!"
        bs, bm = fit(foe.split("|"), "PTSansNarrow-Bold.ttf", 18, maxw)
        hh = block_h(hm, hs, 3)
        top = y + 9
        stack(d, hm, hs, cx, top, 3)
        ry = top + hh + 6
        ImageDraw.Draw(d).rectangle((round(cx - maxw / 2), ry, round(cx + maxw / 2) - 1, ry + 1), fill=(INK,) * 3 + (255,))
        bh = block_h(bm, bs, 5)
        free_top, free_bot = ry + 2, y + h - 6
        stack(d, bm, bs, cx, free_top + (free_bot - free_top - bh) / 2, 5)
        en = "Defeat " + FOE[jp[2:]] + "!"
    else:
        lines = PLACE[jp].split("|")
        s, ms = fit(lines, "KaushanScript-Regular.ttf", 18, maxw, floor=0.5, stroke=2)  # stroke 2/4 px thickens the thin brush
        bh = block_h(ms, s, 5)
        stack(d, ms, s, cx, y + (h - bh) / 2, 5)
        en = PLACE[jp]
    img.paste(d.crop((x, y, x + w, y + h)), (x, y))
    return gfx.snap(img, pal), (x, y, w, h), en


def main():
    out_dir = os.path.join(gfx.GFX, "out", "cards")
    os.makedirs(out_dir, exist_ok=True)
    rows = ["file\ttim\tclass\ten\trects\tnote"]
    only = {int(a) for a in sys.argv[1:]}  # optional TIM subset for a quick look (tsv is then not written)
    for k, jp in cards():
        if only and k not in only:
            continue
        orig = gfx.original(R, k)
        img, r, en = draw(jp, orig, gfx.palette(R, k))
        assert gfx.outside(orig, img, [r]) == 0, k
        img.save(os.path.join(out_dir, gfx.key(R, k) + ".png"))
        cls = "card_cond" if jp.startswith("C:") else "card_place"
        rows.append(f"{R}\t{k}\t{cls}\t{en}\t{r[0]},{r[1]},{r[2]},{r[3]}\t{jp.replace('C:', '勝利条件 ')}")
    if not only:
        open(os.path.join(gfx.GFX, "cards.tsv"), "w", encoding="utf-8", newline="").write("\n".join(rows) + "\n")
    print(len(rows) - 1, "cards")


if __name__ == "__main__":
    main()
