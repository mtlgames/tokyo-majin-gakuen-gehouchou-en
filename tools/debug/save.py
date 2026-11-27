"""Save editor for Tokyo Majin Gakuen Gehouchou memory-card saves (docs/re/debug.md §Memory card save).

    python -X utf8 tools/debug/save.py show CARD.mcd [--slot 1]
    python -X utf8 tools/debug/save.py set  IN.mcd OUT.mcd [--slot 1] [--episode N] [--field OFF=VAL]..

Always start from a game-written card (work/saves/*.mcd). Layout in save_layout.txt; the checksum (XOR and SUM bytes
of save[0x100:0x1EBB], at 0x1EBB/0x1EBC) is fixed on every write. --episode sets the three episode words and the
title text the load screen shows.
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcd  # noqa: E402

CK_LO, CK_HI = 0x100, 0x1EBB
EPISODE = (0x102, 0x104, 0x108)  # next episode, episode - 1, next episode (u16; verified ep01_end vs ep02_end)
ZEN = "０１２３４５６７８９"


def checksum(blk):
    x = s = 0
    for c in blk[CK_LO:CK_HI]:
        x ^= c
        s += c
    return x, s & 0xFF


def fix(blk):
    blk[CK_HI], blk[CK_HI + 1] = checksum(blk)


def zen(n, width):
    return "".join(ZEN[int(c)] for c in str(n)).rjust(width, "　")


def show(blk):
    title = blk[4:68].decode("cp932", "replace").rstrip("\0 ")
    eps = [struct.unpack_from("<H", blk, o)[0] for o in EPISODE]
    names = [blk[o:o + 14].split(b"\0")[0].decode("cp932", "replace") for o in (0x110, 0x118, 0x126, 0x12E)]
    ok = checksum(blk) == (blk[CK_HI], blk[CK_HI + 1])
    return f"title: {title}\nepisode words {[hex(o) for o in EPISODE]}: {eps}\nnames: {names}\nchecksum ok: {ok}"


def set_episode(blk, n):
    for o, v in zip(EPISODE, (n, n - 1, n)):
        struct.pack_into("<H", blk, o, v)
    title = blk[4:68].decode("cp932", "replace")
    i, j = title.index("第"), title.index("話")
    new = (title[:i + 1] + zen(n, 2) + title[j:]).encode("cp932")
    blk[4:4 + len(new)] = new


def block_off(card, slot):
    ents = {e[0]: e for e in mcd.entries(card)}
    if slot not in ents:
        sys.exit(f"no save in directory slot {slot}")
    return mcd.blocks(card, slot)[0] * mcd.BLOCK


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["show", "set"])
    ap.add_argument("card")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--slot", type=int, default=1)
    ap.add_argument("--episode", type=int)
    ap.add_argument("--field", action="append", default=[], help="OFF=VAL (u16, hex or dec)")
    a = ap.parse_args()
    card = bytearray(open(a.card, "rb").read())
    off = block_off(card, a.slot)
    blk = bytearray(card[off:off + mcd.BLOCK])
    if a.cmd == "set":
        if a.episode:
            set_episode(blk, a.episode)
        for f in a.field:
            k, v = f.split("=")
            struct.pack_into("<H", blk, int(k, 0), int(v, 0))
        fix(blk)
        card[off:off + mcd.BLOCK] = blk
        open(a.out, "wb").write(card)
    print(show(blk))


if __name__ == "__main__":
    main()
