"""One-char strings in the EXE / overlays that code points at but extract.py misses (seeds need 2 chars).

    python -X utf8 tools/one_char.py        # FILE  offset  address  char  refs

A hit = 1 SJIS char + NUL, after a NUL, at an address with a lui/lo or .word reference, not already in the JSON.
Hits at 0x8002xxxx-0x8003xxxx in SLPS are inside code (chance matches); the data-region ones (0x800E3xxx: battle
command 技 at 0x800E3294 via .word EXE+0xC53FC, 禁, 強/弱, 陰/陽, numerals) are real UI labels.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract  # noqa: E402
import textscan  # noqa: E402


def hits():
    refs = extract.code_refs()
    names = [extract.EXE] + sorted(os.path.relpath(os.path.join(dp, f), textscan.ROOT).replace("\\", "/")
                                   for dp, _, fs in os.walk(textscan.ROOT) for f in fs if f.endswith(".BIN"))
    for rel in names:
        d = open(os.path.join(textscan.ROOT, rel), "rb").read()
        p = os.path.join(extract.SCRIPT, "data", extract.data_name(rel))
        known = {e["off"] for e in json.load(open(p, encoding="utf-8"))["entries"]} if os.path.exists(p) else set()
        for o in range(0, len(d) - 3, 2):
            if d[o + 2] == 0 and (o == 0 or d[o - 1] == 0) and extract._sjis(d[o:o + 2]) and o not in known:
                a = extract.addr(rel, o)
                if a is not None and refs.get(a):
                    yield rel, o, a, d[o:o + 2].decode("cp932"), refs[a][:3]


if __name__ == "__main__":
    for rel, o, a, ch, r in hits():
        print(f"{rel}\t{o:X}\t{a:08X}\t{ch}\t{' '.join(r)}")
