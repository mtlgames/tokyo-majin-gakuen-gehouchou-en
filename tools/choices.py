"""Choice menus: option strings in scene sub-entry 0 of SC_S / SC_I / SC_Y (docs/re/text.md §Choices).

    python -X utf8 tools/choices.py        # count + selftest

A record is `<p> <c> u16` + p prefix bytes + up to max(c>>4, c&15) slots of 34 bytes (SJIS text, NUL padded):
c = 0x22 two options, 0x33 three... (0x23/0x24/0x25: fewer filled slots). Every SJIS run of 2+ chars in sub-entry 0
is such a slot (1383 of 1392; the 9 others are noise in SC_S 172 / 313). Written in place, NUL padded.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene  # noqa: E402
from tbl import Table  # noqa: E402

SLOT = 0x22
JSON = os.path.join(HERE, "..", "script", "choices.json")
TBL = Table.load(os.path.join(HERE, "..", "tbl", "jp.tbl"))


FULLWIDTH = re.compile(rb"(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc])+")  # double-byte chars only


def _sjis(b):
    try:
        b.decode("cp932")
    except UnicodeDecodeError:
        return False
    return bool(FULLWIDTH.fullmatch(b))


def _slot_ok(s):
    text, _, rest = s.partition(b"\0")
    return len(s) == SLOT and text[:1] >= b"\x81" and _sjis(text) and not rest.strip(b"\0")


def slots(e0):
    """Offsets of the option slots in one scene's sub-entry 0."""
    got = set()
    for h in range(len(e0) - 4):
        p, c = e0[h], e0[h + 1]
        n = max(c >> 4, c & 15)
        if n < 1 or p % 2 or p > 0x20:
            continue
        t, k = h + 4 + p, 0
        while k < n and _slot_ok(e0[t + SLOT * k:t + SLOT * (k + 1)]):
            k += 1
        if k and (k == n or k >= 2):
            got.update(t + SLOT * j for j in range(k))
    return sorted(got)


def strings():
    """[{id, bank, scene, off, jp, en}] for every option of the original scenes."""
    out = []
    for bank in scene.BANKS:
        for sid, ents in sorted(scene.scenes(bank).items()):
            for o in slots(ents[0]):
                n = ents[0].index(b"\0", o) - o
                out.append({"id": f"{bank}/{sid}@{o:X}", "bank": bank, "scene": sid, "off": o,
                            "jp": TBL.decode(ents[0], o, n)[0], "en": ""})
    return out


def load():
    """{(bank, scene): [entry..]} from script/choices.json."""
    out = {}
    for e in json.load(open(JSON, encoding="utf-8"))["entries"]:
        out.setdefault((e["bank"], e["scene"]), []).append(e)
    return out


def apply(e0, new):
    """Sub-entry 0 with {off: encoded option bytes} written into their slots (<= 33 bytes, NUL padded)."""
    b = bytearray(e0)
    for o, s in new.items():
        assert len(s) < SLOT and b"\0" not in s, f"option @{o:X}: {len(s)} bytes > {SLOT - 1}"
        assert _slot_ok(bytes(b[o:o + SLOT])), f"option @{o:X}: not a choice slot"
        b[o:o + SLOT] = s.ljust(SLOT, b"\0")
    return bytes(b)


def _selftest():
    rec = b"\x00\x22\x00\x00" + "行く".encode("cp932").ljust(SLOT, b"\0") + "残る".encode("cp932").ljust(SLOT, b"\0")
    blob = b"\x07\x00" + rec + b"\x01\x02"
    assert slots(blob) == [6, 6 + SLOT], slots(blob)
    assert apply(blob, {6: b"\x82\xa0"})[6:6 + SLOT] == b"\x82\xa0".ljust(SLOT, b"\0")
    assert not slots(b"\x00\x22\x00\x00" + b"\x82\xa0\x01" + bytes(SLOT))  # junk after the text: no slot


if __name__ == "__main__":
    _selftest()
    s = strings()
    print(f"{len(s)} options, {len({e['jp'] for e in s})} distinct; selftest ok")
