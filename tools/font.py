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
