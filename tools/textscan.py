"""Find Shift-JIS text in the unpacked disc, walking MFP/MTP containers (TIM and font entries skipped).

    python -X utf8 tools/textscan.py [--min 2] [--samples 3] [PATH..]   (paths under work/disc1/tree; default all)

Prints one line per container entry holding text: file, entry path, run count, chars, sample runs.
A run = 2+ consecutive SJIS chars, at least one kana or kanji (filters TIM/code noise)."""
import argparse
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mfp  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "disc1", "tree")
SJIS = re.compile(rb"(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc])+")
KANA_KANJI = re.compile(r"[ぁ-ヿ一-鿿]")


def children(data):
    """Entries of an MFP ('M') or MTP ('T') container, else None."""
    ents = entries(data)
    return ents and [data[o:o + s] for o, s in ents]


def entries(data):
    """[(offset, size)] of an MFP ('M') or MTP ('T') container's entries, else None."""
    if len(data) < 8 or data[0] not in (0x4D, 0x54) or data[1] & 0x70:
        return None
    try:
        if data[0] == 0x54:  # MTP: 'T', 0, u16 count, u32 size x count, records 4-aligned (docs/re/formats.md)
            n = struct.unpack_from("<H", data, 2)[0]
            sizes = struct.unpack_from(f"<{n}I", data, 4)
            pos, ents = 4 + 4 * n, []
            for s in sizes:
                pos = (pos + 3) & -4
                ents.append((None, pos, s))
                pos += s
        else:
            flag, ents = mfp.parse(data)
    except (struct.error, ValueError):
        return None
    if not ents or ents[-1][1] + ents[-1][2] > len(data) or ents[-1][1] + ents[-1][2] < len(data) - 0x800:
        return None
    return [(o, s) for _, o, s in ents]


def is_tim(d):
    return len(d) > 8 and d[:4] == b"\x10\0\0\0" and d[4] in (0, 1, 2, 3, 8, 9)


def is_fpk(d):
    if len(d) < 6:
        return False
    n = struct.unpack_from("<I", d, 0)[0]  # glyphs 64 bytes (16x16), 16 in NAME.MFP entry 5's kana set
    return 0 < n < 8000 and any(len(d) == 4 + 2 * n + g * n for g in (16, 32, 64))


def font_chars():
    """Every char in the game's main fonts: real text uses only these, image noise rarely does."""
    out = set()
    for f in ("DATS/ADV/FONT1.FPK", "DATS/ADV/FONT2.FPK"):
        d = open(os.path.join(ROOT, f), "rb").read()
        n = struct.unpack_from("<I", d, 0)[0]
        out |= {struct.pack(">H", c).decode("cp932", "replace") for c in struct.unpack_from(f"<{n}H", d, 4)}
    return out


FONT = None


def runs(d, minc, pos=0, endpos=None, realign=True):
    global FONT
    FONT = FONT or font_chars()
    for m in SJIS.finditer(d, pos, len(d) if endpos is None else endpos):
        try:
            t = m.group().decode("cp932")
        except UnicodeDecodeError:
            t = None
        # a record byte in the SJIS lead range (ACCESARY.MFP: 03 9B + name) shifts the pairs by one: when the
        # run is read one byte later too when its first two chars aren't both font chars (a clean run of font
        # chars, e.g. full-width Latin MSCD lines in EFCSLG, is real text); keep that reading when it finds more
        if realign and (t is None or any(ch not in FONT for ch in t[:2])):
            alt = list(runs(d, minc, m.start() + 1, min(len(d), m.end() + 1), False))
            if t is None or sum(len(p) for _, p in alt) > sum(len(p) for _, p in _parts(t, m.start(), minc)):
                yield from alt
                continue
        if t is not None:
            yield from _parts(t, m.start(), minc)


def _parts(t, base, minc):
    """Split a decoded run at chars outside the game's fonts; keep the stretches made only of font chars."""
    start, out = 0, []
    for i, ch in enumerate(t + "\0"):
        if ch in FONT or ch in "゛゜":  # separate dakuten (814A/814B) in furigana readings: ひ゛ゃっこ = びゃっこ
            continue
        part = t[start:i]
        if len(part) >= minc and KANA_KANJI.search(part):
            out.append((base + start * 2, part))
        start = i + 1
    return out


def walk(data, path, depth=0):
    for p, _, d in walk_at(data, path, 0, depth):
        yield p, d


def walk_at(data, path, base=0, depth=0):
    """Yield (path, offset in the outermost file, bytes) for every non-TIM, non-font leaf.
    MTP record lists stay whole: their size tables don't give the record stride (docs/re/formats.md)."""
    kids = entries(data) if depth < 4 and data[:1] != b"T" else None
    if kids:
        for i, (o, s) in enumerate(kids):
            yield from walk_at(data[o:o + s], f"{path}/{i}", base + o, depth + 1)
    elif not is_tim(data) and not is_fpk(data):
        yield path, base, data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--min", type=int, default=2)
    ap.add_argument("--samples", type=int, default=3)
    a = ap.parse_args()
    files = []
    for p in a.paths or [""]:
        full = os.path.join(ROOT, p)
        if os.path.isdir(full):
            for dp, _, fs in os.walk(full):
                files += [os.path.join(dp, f) for f in fs]
        else:
            files.append(full)
    for f in sorted(files):
        rel = os.path.relpath(f, ROOT).replace("\\", "/")
        if rel.endswith((".STR", ".XA")) or "/XA" in rel or rel.startswith("XA"):
            continue
        for path, d in walk(open(f, "rb").read(), rel):
            r = list(runs(d, a.min))
            if r:
                chars = sum(len(t) for _, t in r)
                ex = " | ".join(f"{o:#x}:{t[:24]}" for o, t in r[:a.samples])
                print(f"{path}\t{len(r)}\t{chars}\t{ex}")


if __name__ == "__main__":
    main()
