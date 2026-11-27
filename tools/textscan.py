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
    if len(data) < 8 or data[0] not in (0x4D, 0x54) or data[1] & 0x70:
        return None
    try:
        if data[0] == 0x54:  # MTP: 'T', 0, u16 count, u32 size x count, records packed (docs/re/formats.md)
            n = struct.unpack_from("<H", data, 2)[0]
            sizes = struct.unpack_from(f"<{n}I", data, 4)
            pos, ents = 4 + 4 * n, []
            for s in sizes:
                ents.append((None, pos, s))
                pos += s
        else:
            flag, ents = mfp.parse(data)
    except (struct.error, ValueError):
        return None
    if not ents or ents[-1][1] + ents[-1][2] > len(data) or ents[-1][1] + ents[-1][2] < len(data) - 0x800:
        return None
    return [data[o:o + s] for _, o, s in ents]


def is_tim(d):
    return len(d) > 8 and d[:4] == b"\x10\0\0\0" and d[4] in (0, 1, 2, 3, 8, 9)


def is_fpk(d):
    if len(d) < 6:
        return False
    n = struct.unpack_from("<I", d, 0)[0]
    return 0 < n < 8000 and len(d) == 4 + 2 * n + 64 * n


def font_chars():
    """Every char in the game's main fonts: real text uses only these, image noise rarely does."""
    out = set()
    for f in ("DATS/ADV/FONT1.FPK", "DATS/ADV/FONT2.FPK"):
        d = open(os.path.join(ROOT, f), "rb").read()
        n = struct.unpack_from("<I", d, 0)[0]
        out |= {struct.pack(">H", c).decode("cp932", "replace") for c in struct.unpack_from(f"<{n}H", d, 4)}
    return out


FONT = None


def runs(d, minc):
    global FONT
    FONT = FONT or font_chars()
    for m in SJIS.finditer(d):
        try:
            t = m.group().decode("cp932")
        except UnicodeDecodeError:
            continue
        # split at chars outside the game's fonts; keep the stretches made only of font chars
        start = 0
        for i, ch in enumerate(t + "\0"):
            if ch in FONT:
                continue
            part = t[start:i]
            if len(part) >= minc and KANA_KANJI.search(part):
                yield m.start() + start * 2, part
            start = i + 1


def walk(data, path, depth=0):
    kids = children(data) if depth < 4 else None
    if kids:
        for i, k in enumerate(kids):
            yield from walk(k, f"{path}/{i}", depth + 1)
    elif not is_tim(data) and not is_fpk(data):
        yield path, data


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
