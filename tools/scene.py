"""Scenario scripts DATS/ADV/SC_{S,I,Y}.MFP (docs/re/text.md).

    python -X utf8 tools/scene.py SC_S [scene_id [seg]]   list scenes / dump one scene's segments as text
"""
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mfp  # noqa: E402

ADV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "disc1", "tree", "DATS", "ADV")
BANKS = ("SC_S", "SC_I", "SC_Y")


def scenes(bank):
    """{scene_id: [sub-entry bytes x6]} for one SC_* bank."""
    data = open(os.path.join(ADV, bank + ".MFP"), "rb").read()
    out = {}
    for ident, off, size in mfp.parse(data)[1]:
        inner = data[off:off + size]
        out[ident] = [inner[o:o + s] for _, o, s in mfp.parse(inner)[1]]
    return out


def segments(script):
    """Split a script block (sub-entry 1) into its segments (raw bytes, padding included)."""
    n = struct.unpack_from("<H", script, 0)[0] * 2  # table entries: first offset/4 * 4 bytes / 2 bytes each
    offs = [v * 4 for v in struct.unpack_from(f"<{n}H", script, 0)]
    while offs[-1] == 0:  # table padded to 4 bytes with a zero entry
        offs.pop()
    ends = offs[1:] + [len(script)]
    return [script[a:b] for a, b in zip(offs, ends)]


# ASCII script commands (docs/re/text.md). Numbers are variable-length decimal; the engine reads digits until a
# non-digit. Order matters: longer names first.
EF_PARAM = r"(?:[xywh][+-]\d+|s\d+|[bc][io]\d|[bc]n|ie|is)"
CMD = re.compile(rb"|".join(x.encode() for x in [
    r"ef\d+" + EF_PARAM + "*",
    r"escstop", r"escf\d+", r"esc\d+",
    r"focw\d+", r"foc", r"fo", r"fi", r"f[zyqxs]",
    r"ch\d+", r"bg\d+", r"xaw", r"xa\d+",
    r"sb[rio]\d+", r"s[io]\d+", r"se\d+", r"bk\d+",
    r"m[iuor]\d+", r"ig\d+n\d+",
    r"pr\d+", r"p[amn]", r"sn\d+", r"ed", r"o[nrpba]",
    r"w\d*", r"c", r"r", r"l", r"\(", r"\)", r"_",
]))


def tokens(seg):
    """Yield (kind, bytes): 'txt' = one SJIS char, 'cmd' = one ASCII command, 'pad' = trailing NULs.
    Raises ValueError on a byte run no rule covers."""
    i, n = 0, len(seg)
    while i < n:
        b = seg[i]
        if 0x81 <= b <= 0x9F or 0xE0 <= b <= 0xFC:
            yield "txt", seg[i:i + 2]
            i += 2
        elif b == 0:
            j = i
            while j < n and seg[j] == 0:
                j += 1
            yield "pad", seg[i:j]
            i = j
        else:
            m = CMD.match(seg, i)
            if not m:
                raise ValueError(f"unknown command at {i}: {seg[i:i + 16]!r}")
            yield "cmd", m.group()
            i = m.end()


def show(seg):
    """Segment bytes -> readable text: SJIS kept, ASCII kept, other bytes as {xx}."""
    out, i = [], 0
    while i < len(seg):
        b = seg[i]
        if (0x81 <= b <= 0x9F or 0xE0 <= b <= 0xFC) and i + 1 < len(seg):
            try:
                out.append(seg[i:i + 2].decode("cp932"))
                i += 2
                continue
            except UnicodeDecodeError:
                pass
        out.append(chr(b) if 0x20 <= b < 0x7F else f"{{{b:02x}}}")
        i += 1
    return "".join(out)


if __name__ == "__main__":
    sc = scenes(sys.argv[1])
    if len(sys.argv) == 2:
        for k, v in sc.items():
            print(k, [len(x) for x in v])
    else:
        segs = segments(sc[int(sys.argv[2])][1])
        pick = range(len(segs)) if len(sys.argv) < 4 else [int(sys.argv[3])]
        for k in pick:
            print(f"--- {k}: {show(segs[k])}")
