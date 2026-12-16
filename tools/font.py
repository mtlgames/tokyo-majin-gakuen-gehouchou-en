"""FPK glyph packs and the English digraph font (docs/re/font.md).

FPK: u32 count, u16 Shift-JIS code x count (sorted), 64-byte glyphs (16x16, 2 bpp, MSB pixel first, 3 = background).
English: the renderer draws 16x16 cells at a fixed pitch, so each cell holds two letters, each centred in 8 px
(PT Sans Narrow 14, the item-description font, D41). A letter pair gets a Shift-JIS code from a pool of kanji codes
no Japanese text uses.

    python -X utf8 tools/font.py OUT.png "text"   render text with the digraph font (preview)
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..")
INK, BG = 0, 3  # 2bpp values: 0 brightest ink, 3 transparent
CHARSET = "".join(map(chr, range(0x20, 0x7F))) + "…—éè"


def fpk_parse(b):
    """FPK bytes -> {code: 64-byte glyph}."""
    n = struct.unpack_from("<I", b, 0)[0]
    codes = struct.unpack_from(f"<{n}H", b, 4)
    base = 4 + 2 * n
    return {c: b[base + 64 * i: base + 64 * (i + 1)] for i, c in enumerate(codes)}


def fpk_build(glyphs):
    codes = sorted(glyphs)
    return struct.pack(f"<I{len(codes)}H", len(codes), *codes) + b"".join(glyphs[c] for c in codes)


def _ink_cols(c):
    """A letter of the proportional font (prop_letters) as its inked columns, each 16 2bpp values; [] for space."""
    px = prop_letters()[c][0]
    cols = [[px[y][x] for y in range(16)] for x in range(16)]
    ink = [x for x, col in enumerate(cols) if any(v != BG for v in col)]
    return cols[ink[0]:ink[-1] + 1] if ink else []


def cell(text, rot=False):
    """1-3 letters in the item-description font (PT Sans Narrow 14, D41) -> one 64-byte glyph. One or two letters
    sit centred in the 8-px halves (a steady rhythm across cells); a pair that won't fit that way, or three letters,
    is packed with 1-px gaps (widest letter loses middle columns until it fits). rot: turned 90 degrees clockwise
    (vertical location captions stack cells top to bottom, so the English reads down like a book spine)."""
    # an em dash fills its whole 8-px half, so dashes join across cells: its 7 px read as a hyphen ("wilds-with",
    # "--!!" for ——————!!)
    cols = [[_ink_cols(c)[1]] * 8 if c == "—" else _ink_cols(c) for c in text]
    flat = None
    if len(cols) <= 2:
        # a letter over 8 px beside a space (" W", "W ") stays on its own side, clamped into the cell: centring it
        # whole ate the space ("Heh.What", "AlluringW oman")
        xs = [min(max(8 * i + (8 - len(c)) // 2, 0), 16 - len(c)) for i, c in enumerate(cols)]
        if (all(len(c) <= 8 for c in cols) or len(cols) == 2 and not all(cols)) and (len(cols) < 2 or not cols[0] or not cols[1]
                                                or xs[0] + len(cols[0]) < xs[1] + ("—" in text)):
            flat = [[BG] * 16 for _ in range(16)]
            for x0, c in zip(xs, cols):
                flat[x0:x0 + len(c)] = c
    if flat is None:
        cols = [c for c in cols if c]
        while sum(map(len, cols)) + len(cols) - 1 > 16:
            w = max(cols, key=len)
            del w[len(w) // 2]
        flat = [col for c in cols for col in c + [[BG] * 16]][:-1]
        # "xy " (pairs: odd run before a name) keeps its space as the cell's right side
        pad = min(1, 16 - len(flat)) if len(text) == 3 and text[2] == " " else (16 - len(flat)) // 2
        flat = [[BG] * 16] * pad + flat + [[BG] * 16] * (16 - pad - len(flat))
    px = [[flat[x][y] for x in range(16)] for y in range(16)]  # px[y][x]
    if rot:  # cell (x, y) = upright pixel (column y, row 15 - x)
        px = [[px[15 - x][y] for x in range(16)] for y in range(16)]
    out = bytearray()
    for r in px:
        v = 0
        for p in r:
            v = (v << 2) | p
        out += v.to_bytes(4, "big")
    return bytes(out)


def digraph(*letters):
    """Two (or three, see pairs) letters -> one 64-byte glyph."""
    return cell("".join(letters))


def digraph_rot(*letters):
    """Two (or three) letters turned 90 degrees clockwise -> one glyph (vertical location captions)."""
    return cell("".join(letters), rot=True)


def word_rot(text, cells=2, size=14):
    """A short tab label (skill list Arts / Form, D34) turned 90 degrees clockwise, drawn whole in PT Sans Narrow
    Bold (no antialias) centred across `cells` stacked 16x16 cells: the Spleen digraphs overhang the tab."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(REPO, "fonts", "PTSansNarrow-Bold.ttf"), size)
    img = Image.new("1", (64, 32), 0)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    d.text((2, 2), text, font=f, fill=1)
    img = img.crop(img.getbbox()).rotate(-90, expand=True)
    assert img.width <= 16 and img.height <= 16 * cells - 4, (text, img.size)
    canvas = Image.new("1", (16, 16 * cells), 0)
    canvas.paste(img, ((16 - img.width) // 2, (16 * cells - img.height) // 2))
    px = canvas.load()
    out = []
    for c in range(cells):
        g = bytearray()
        for y in range(16 * c, 16 * c + 16):
            v = 0
            for x in range(16):
                v = (v << 2) | (INK if px[x, y] else BG)
            g += v.to_bytes(4, "big")
        out.append(bytes(g))
    return out


# DATS/SYSTEM/EXTFONT.MFP: entry k = a TIM, 256x256 4bpp sheet of the 256 codes with lead byte EXT_LEADS[k] (EXE
# table 0x80011008), cell = low byte (x low nibble, y high nibble); EXE 0x80034244 copies a cell back to 2bpp (the
# nibble's low 2 bits) for the player name and the staff roll. Nibbles hold 0-3 only.
EXT_LEADS = bytes.fromhex("8182838487" "88898A8B8C8D8E8F909192939495969798999A9B9C9D9E9F" "E0E1E2E3E4E5E6E7E8E9EA")


def ext_cell(tim, code):
    """(pixel-data offset in the TIM, [(row offset, 8 bytes)]) of `code`'s cell."""
    px = 8 + int.from_bytes(tim[8:12], "little") + 12  # header, CLUT block, image block header
    return [px + ((code & 0xF0) + r) * 128 + (code & 15) * 8 for r in range(16)]


def ext_put(tim, code, glyph):
    """Write a 64-byte FPK glyph into the EXTFONT sheet `tim` (bytearray) at `code`."""
    for r, at in enumerate(ext_cell(tim, code)):
        bits = int.from_bytes(glyph[4 * r:4 * r + 4], "big")
        tim[at:at + 8] = bytes(((bits >> (30 - 4 * x)) & 3) | ((bits >> (28 - 4 * x)) & 3) << 4 for x in range(8))


def ext_get(tim, code):
    """Inverse of ext_put: the cell as a 64-byte FPK glyph."""
    out = bytearray()
    for at in ext_cell(tim, code):
        v = 0
        for byte in tim[at:at + 8]:
            v = (v << 4) | (byte & 3) << 2 | (byte >> 4) & 3
        out += v.to_bytes(4, "big")
    return bytes(out)


def pairs(text):
    """English text -> letter pairs (odd length padded with a space). An odd run ending in a space (text before an
    inserted name) ends in one 3-letter cell "xy " instead: the pad made a double space ("Hey,  Hiyu")."""
    if len(text) % 2 and len(text) >= 3 and text[-1] == " " and " " not in text[-3:-1]:
        return pairs(text[:-3]) + [text[-3:]]
    if len(text) % 2:
        text += " "
    return [text[i:i + 2] for i in range(0, len(text), 2)]


def fit(text, cells, end=False):
    """English text -> `cells` cells of 2 or 3 letters (a name longer than its field's 2 letters a cell: deploy-card
    "Akakage" in 3 cells, playtest B1); the 3-letter cells go where the letters squeeze least. end: a tie goes to
    the last cells (a plate's first 3-letter cell met 【 and lost the K's stem: 【Kud|ou】, D47 means 【Ku|dou】)."""
    from itertools import combinations
    extra = len(text) - 2 * cells
    if extra <= 0:
        return pairs(text)
    assert extra <= cells, f"{text!r} does not fit {cells} cells"

    def split(threes):
        out, i = [], 0
        for k in range(cells):
            n = 3 if k in threes else 2
            out.append(text[i:i + n])
            i += n
        return out

    def squeeze(cut):  # a space in a 3-letter cell shrinks to the 1-px gap ("TeahouseGirl"): last resort
        return sum(max(0, sum(len(_ink_cols(c)) + 1 for c in s) - 17) + 100 * (" " in s) for s in cut if len(s) == 3)
    order = list(combinations(range(cells), extra))
    return min((split(set(t)) for t in (order[::-1] if end else order)), key=squeeze)


def sjis_ok(code):
    try:
        return len(bytes([code >> 8, code & 0xFF]).decode("cp932")) == 1
    except UnicodeDecodeError:
        return False


def pool(used):
    """Kanji codes free for digraphs: valid cp932, not in `used` (codes the Japanese text still needs)."""
    return [c for c in range(0x889F, 0xEAA5) if (c & 0xFF) >= 0x40 and (c & 0xFF) != 0x7F and sjis_ok(c)
            and c not in used]


# Kana drawn as romaji (D38): the name picker types kana, the save keeps kana codes (in every glyph pack), and
# each kana glyph shows its Hepburn syllable. Hiragana lower case, katakana capitalised (the name's first syllable).
# Small kana read as their full size (きゃ = "kiya"); っ = "tsu".
ROMAJI = dict(zip(
    "ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽ"
    "まみむめもゃやゅゆょよらりるれろゎわゐゑをんゔ",
    "a a i i u u e e o o ka ga ki gi ku gu ke ge ko go sa za shi ji su zu se ze so zo ta da chi ji tsu tsu zu te de "
    "to do na ni nu ne no ha ba pa hi bi pi fu bu pu he be pe ho bo po ma mi mu me mo ya ya yu yu yo yo ra ri ru re "
    "ro wa wa i e o n vu".split()))


def kana_romaji():
    """{Shift-JIS code: syllable} for every hiragana and katakana (ヵ ヶ = ka ke)."""
    out = {}
    for k, r in ROMAJI.items():
        for ch, s in ((k, r), (chr(ord(k) + 0x60), r.capitalize())):
            if ch != "ゔ":  # no Shift-JIS code (ヴ has one)
                out[int.from_bytes(ch.encode("cp932"), "big")] = s
    out.update({0x8395: "Ka", 0x8396: "Ke"})
    # ゑ is in no picker grid (NAME.MFP rows skip ゐ ゑ ゎ), so its cell carries the default surname's "yuu":
    # ヒゑ = Hiyuu in 2 cells (ヒゆう drew "Hiyu u": a lone vowel centred in its 16-px cell)
    out[0x82EF] = "yuu"
    return out


def romaji(text, rot=False):
    """A 1-3 letter syllable -> one 64-byte glyph (font.cell). rot: turned 90 degrees clockwise, as digraph_rot."""
    return cell(text, rot)


# Proportional text (VWF): item descriptions (box 176 px, 28-byte fields), one letter per glyph, left-aligned in its
# 16x16 cell. PROP_SINGLE letters are one byte each, 0xA0 + index (the half-width kana bytes, which the renderer
# skipped): drawn as glyph code 0xFA00 | byte, x advanced by the letter's width (insert.VWF_CODE, table
# prop_table()). Any other letter is a 2-byte code from PROP_RARE (0x8740.., which the game already advances by 8:
# no JIS text uses them, only FONT1 holds glyphs there). PT Sans Narrow (OFL, docs/fonts.md): thin and
# anti-aliased like the game's own full-width Latin (FONT1), which is ~8 px a letter (22-23 letters a line).
PROP_TTF = os.path.join(REPO, "fonts", "PTSansNarrow-Regular.ttf")
PROP_SIZE = 14
PROP_BOX = 176  # px: description lines start at x 86, the stat icons at 262 (docs/boxes.tsv item.28)
PROP_SINGLE = "abcdefghijklmnopqrstuvwxyzSABCHTFKDPRIGNMOWELY0123456789 .,'-\":;"  # by use in descriptions
PROP_RARE = 0x8740  # .. 0x8784
_prop = None
assert len(PROP_SINGLE) == 64 == len(set(PROP_SINGLE))


def prop_letters():
    """{char: (16 rows of 16 2bpp values, advance px)} for CHARSET, one shared baseline that fits the 16 rows."""
    global _prop
    if _prop is None:
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(PROP_TTF, PROP_SIZE)
        boxes = [f.getbbox(c) for c in CHARSET if c.strip()]
        top, bottom = min(b[1] for b in boxes), max(b[3] for b in boxes)
        assert bottom - top <= 16, (top, bottom)
        dy = -top
        _prop = {}
        for c in CHARSET:
            im = Image.new("L", (16, 16), 0)
            ImageDraw.Draw(im).text((0, dy), c, font=f, fill=255)
            px = [[INK if v >= 190 else 1 if v >= 120 else 2 if v >= 50 else BG
                   for v in (im.getpixel((x, y)) for x in range(16))] for y in range(16)]
            _prop[c] = (px, max(1, round(f.getlength(c))))
        for c in ",;":  # the 1-px tail rendered too faint: the comma read as a full stop in game
            px = _prop[c][0]
            px[11][1], px[12][0] = INK, 1
        px = _prop['"'][0]  # its two strokes merged into one blob: read as ' (playtest "mixed quotes")
        for y, row in ((1, (INK, BG, INK)), (2, (INK, BG, INK)), (3, (1, BG, 1))):
            px[y][:4] = [*row, BG]
    return _prop


def prop_code(c):
    """Letter -> its glyph code: 0xFA00 | byte (one byte in the text) or a PROP_RARE code (two bytes)."""
    if c in PROP_SINGLE:
        return 0xFA00 | 0xA0 + PROP_SINGLE.index(c)
    return PROP_RARE + [x for x in CHARSET if x not in PROP_SINGLE].index(c)


def prop_bytes(code):
    return bytes([code & 0xFF]) if code >> 8 == 0xFA else code.to_bytes(2, "big")


def text_px(b):
    """Drawn width of encoded table text (routine 0x8003557C + insert.VWF): a proportional letter byte 0xA0-0xDF
    its advance, a PROP_RARE code 8 px, any other 2-byte code 16 (a digraph cell, a kanji), other bytes nothing."""
    px, i = 0, 0
    while i < len(b):
        if 0xA0 <= b[i] <= 0xDF:
            px += prop_adv(PROP_SINGLE[b[i] - 0xA0])
            i += 1
        elif b[i] >= 0x81 and i + 1 < len(b):
            px += 8 if PROP_RARE <= (b[i] << 8 | b[i + 1]) <= 0x8784 else 16
            i += 2
        else:
            i += 1
    return px


def prop_adv(c):
    """x advance in px: the letter's width (4-bit table), or 8 for a PROP_RARE code (the game's half-width step)."""
    return min(15, prop_letters()[c][1]) if c in PROP_SINGLE else 8


def prop_table():
    """The advance table insert writes after VWF_CODE: 64 nibbles, index byte & 0x3F, low nibble first."""
    w = [0] * 64
    for i, c in enumerate(PROP_SINGLE):
        w[(0xA0 + i) & 0x3F] = prop_adv(c)
    return bytes(w[i] | w[i + 1] << 4 for i in range(0, 64, 2))


def prop_glyph(c):
    """One letter -> a 64-byte glyph, left-aligned. A rare letter steps a fixed 8 px (prop_adv): an opening bracket
    sits at the right of its 8 px, a closing one / ! ? at the left, others centred ("[ Broadsheet", playtest A2)."""
    if c in PROP_SINGLE:
        return prop_run(c)
    w = prop_letters()[c][1]
    return prop_run(c, max(0, 8 - w) if c in "([{" else 0 if c in ")]}!?" else max(0, (8 - w) // 2))


def prop_run(text, x=0):
    """Letters at their own advances from x, cut at 16 px -> one 64-byte glyph (credits: a rare letter's cell).
    Letters over 16 px wide close up 1 px a gap until they fit, gaps beside a space last ("ArtsVision")."""
    px = [[BG] * 16 for _ in range(16)]
    over = sum(prop_letters()[c][1] for c in text) - 16
    tight = sorted(range(len(text) - 1), key=lambda n: " " in text[n:n + 2])[:max(over, 0)]
    for n, c in enumerate(text):
        g, adv = prop_letters()[c]
        for y in range(16):
            for dx in range(16 - x):
                if g[y][dx] != BG:
                    px[y][x + dx] = g[y][dx]
        x += adv - (n in tight)
    out = bytearray()
    for r in px:
        v = 0
        for p in r:
            v = (v << 2) | p
        out += v.to_bytes(4, "big")
    return bytes(out)


def prop_window(text, i, back):
    """Credits (D44): the 16-px cell for the rare letter text[i] (no 1-byte code): letters text[a:b] drawn at their
    own advances, a = i - k for k in `back` (letters before it the cell may take), the window that fills 16 px best
    (closing up at most 1 px a gap, prop_run) -> (a, b)."""
    w = lambda s: sum(prop_letters()[c][1] for c in s)  # noqa: E731
    fits = [(abs(16 - w(s)), k, b) for k in back for b in range(i + 1, len(text) + 1)
            if w(s := text[i - k:b]) <= 16 + len(s) - 1]
    _, k, b = min(fits) if fits else (0, back[0], i + 1)
    return i - k, b


def prop_px(text):
    return sum(map(prop_adv, text))


def prop_len(text):
    """Bytes the text takes in proportional letters."""
    return sum(1 if c in PROP_SINGLE else 2 for c in text)


def to_png(glyphs, path, scale=3):
    """Glyph list (64-byte cells) -> one row PNG, white ink on dark grey."""
    from PIL import Image
    img = Image.new("L", (16 * len(glyphs), 16), 40)
    shade = {0: 255, 1: 190, 2: 120, 3: 40}
    for i, g in enumerate(glyphs):
        for r in range(16):
            v = int.from_bytes(g[r * 4:r * 4 + 4], "big")
            for x in range(16):
                img.putpixel((16 * i + x, r), shade[(v >> (30 - 2 * x)) & 3])
    img.resize((img.width * scale, img.height * scale), Image.NEAREST).save(path)


if __name__ == "__main__":
    to_png([digraph(*p) for p in pairs(sys.argv[2])], sys.argv[1])
