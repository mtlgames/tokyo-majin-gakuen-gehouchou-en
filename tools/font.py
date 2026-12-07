"""FPK glyph packs and the English digraph font (docs/re/font.md).

FPK: u32 count, u16 Shift-JIS code x count (sorted), 64-byte glyphs (16x16, 2 bpp, MSB pixel first, 3 = background).
English: the renderer draws 16x16 cells at a fixed pitch, so each cell holds two 8-px letters (Spleen 8x16, BSD-2,
fonts/spleen-LICENSE). A letter pair gets a Shift-JIS code from a pool of kanji codes no Japanese text uses.

    python -X utf8 tools/font.py OUT.png "text"   render text with the digraph font (preview)
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..")
BDF = os.path.join(REPO, "fonts", "spleen-8x16.bdf")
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


_letters = None


def letters():
    """{char: 16 row bytes (bit 7 = leftmost pixel)} from the BDF."""
    global _letters
    if _letters is None:
        _letters = {}
        for m in re.finditer(r"ENCODING (\d+)\n.*?BITMAP\n(.*?)ENDCHAR", open(BDF, encoding="ascii").read(), re.S):
            rows = [int(x, 16) for x in m[2].split()]
            assert len(rows) == 16, m[1]
            _letters[chr(int(m[1]))] = rows
        for c in "T*":  # keep column 7 blank: it is the gap to the next letter
            _letters[c] = [r & 0xFE for r in _letters[c]]
        _letters["…"] = [0] * 12 + [0x92] + [0] * 3  # three dots in 8 px
        _letters["—"] = [0] * 8 + [0xFF] + [0] * 7  # the only letter that joins its neighbours
        missing = set(CHARSET) - set(_letters)
        assert not missing, missing
    return _letters


def digraph(a, b):
    """Two letters -> one 64-byte glyph (a in pixels 0-7, b in 8-15)."""
    L = letters()
    out = bytearray()
    for r in range(16):
        bits = (L[a][r] << 8) | L[b][r]
        v = 0
        for x in range(16):
            v = (v << 2) | (INK if bits & (0x8000 >> x) else BG)
        out += v.to_bytes(4, "big")
    return bytes(out)


def digraph_rot(a, b):
    """Two letters turned 90 degrees clockwise -> one glyph (a in rows 0-7, b in 8-15): the vertical location
    caption stacks cells top to bottom, so the English reads down like a book spine."""
    L = letters()
    out = bytearray()
    for y in range(16):
        rows = L[a if y < 8 else b]
        v = 0
        for x in range(16):  # cell (x, y) = letter pixel (column y % 8, row 15 - x)
            v = (v << 2) | (INK if rows[15 - x] & (0x80 >> (y % 8)) else BG)
        out += v.to_bytes(4, "big")
    return bytes(out)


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
    """English text -> letter pairs (odd length padded with a space)."""
    if len(text) % 2:
        text += " "
    return [text[i:i + 2] for i in range(0, len(text), 2)]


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
    return out


def romaji(text, rot=False):
    """A 1-3 letter syllable -> one 64-byte glyph, left-aligned so the next cell follows on. Three letters are
    cropped to their ink and squeezed (a middle column of the widest dropped) to fit 16 px. rot: turned 90 degrees
    clockwise, as digraph_rot."""
    L = letters()
    if len(text) < 3:
        rows = [(L[text[0]][r] << 8) | L[(text + " ")[1]][r] for r in range(16)]
    else:
        cols = []  # per letter: column bitmasks (bit r = row r inked)
        for ch in text:
            c = [sum(1 << r for r in range(16) if L[ch][r] & (0x80 >> x)) for x in range(8)]
            ink = [x for x in range(8) if c[x]]
            cols.append(c[ink[0]:ink[-1] + 1])
        while sum(map(len, cols)) + len(cols) > 16:  # 1 px gap after each letter
            w = max(cols, key=len)
            del w[len(w) // 2]
        flat = [0] + [x for c in cols for x in c + [0]]
        rows = [sum(0x8000 >> x for x, col in enumerate(flat[:16]) if col >> r & 1) for r in range(16)]
    if rot:  # cell (x, y) = upright pixel (column y, row 15 - x)
        rows = [sum(0x8000 >> x for x in range(16) if rows[15 - x] & (0x8000 >> y)) for y in range(16)]
    out = bytearray()
    for bits in rows:
        v = 0
        for x in range(16):
            v = (v << 2) | (INK if bits & (0x8000 >> x) else BG)
        out += v.to_bytes(4, "big")
    return bytes(out)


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
    return _prop


def prop_code(c):
    """Letter -> its glyph code: 0xFA00 | byte (one byte in the text) or a PROP_RARE code (two bytes)."""
    if c in PROP_SINGLE:
        return 0xFA00 | 0xA0 + PROP_SINGLE.index(c)
    return PROP_RARE + [x for x in CHARSET if x not in PROP_SINGLE].index(c)


def prop_bytes(code):
    return bytes([code & 0xFF]) if code >> 8 == 0xFA else code.to_bytes(2, "big")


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
    """One letter -> a 64-byte glyph, left-aligned."""
    out = bytearray()
    for r in prop_letters()[c][0]:
        v = 0
        for p in r:
            v = (v << 2) | p
        out += v.to_bytes(4, "big")
    return bytes(out)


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
