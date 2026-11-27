"""PS1 memory card images (.mcd, raw 128 KB): make a blank formatted card, list saves, get/put a save's blocks.

    python -X utf8 tools/debug/mcd.py blank OUT.mcd
    python -X utf8 tools/debug/mcd.py list CARD.mcd

Layout: block 0 = header frame ('MC'), 15 directory frames (state, size, next block, filename; byte 0x7F = XOR of
bytes 0..0x7E), the rest unused. Blocks 1-15 hold save data (8 KB each). Each 128-byte frame of block 0 carries its
own XOR checksum; save data has no card-level checksum (the game may have its own: tools/debug/save.py).
"""
import struct
import sys

FRAME, BLOCK, SIZE = 128, 8192, 131072


def xor(b):
    x = 0
    for c in b[:127]:
        x ^= c
    return x


def frame(b):
    b = bytearray(b.ljust(127, b"\0")[:127])
    return bytes(b) + bytes([xor(b)])


def blank():
    card = bytearray(SIZE)
    card[0:FRAME] = frame(b"MC")
    for i in range(1, 16):  # free directory entries
        card[i * FRAME:(i + 1) * FRAME] = frame(struct.pack("<IIH", 0xA0, 0, 0xFFFF))
    for i in range(16, 36):  # broken-sector list: none
        card[i * FRAME:(i + 1) * FRAME] = frame(struct.pack("<IIH", 0xFFFFFFFF, 0, 0xFFFF))
    card[63 * FRAME:64 * FRAME] = frame(b"MC")  # write-test frame, a copy of the header on formatted cards
    return bytes(card)


def entries(card):
    """[(slot 1-15, state, size, next, filename)] for every used directory entry."""
    out = []
    for i in range(1, 16):
        f = card[i * FRAME:(i + 1) * FRAME]
        state, size, nxt = struct.unpack_from("<IIH", f)
        if state in (0x51, 0x52, 0x53):
            out.append((i, state, size, nxt, f[10:30].split(b"\0")[0].decode("ascii", "replace")))
    return out


def blocks(card, slot):
    """Data blocks of the save starting at directory slot (follows the next-block chain)."""
    out, i = [], slot
    while True:
        out.append(i)
        nxt = struct.unpack_from("<H", card, i * FRAME + 8)[0]
        if nxt == 0xFFFF:
            return out
        i = nxt + 1


def check(card):
    """Header and directory frames have valid XOR bytes."""
    return all(card[i * FRAME + 127] == xor(card[i * FRAME:(i + 1) * FRAME]) for i in range(16))


if __name__ == "__main__":
    if sys.argv[1] == "blank":
        c = blank()
        assert check(c) and not entries(c)
        open(sys.argv[2], "wb").write(c)
    elif sys.argv[1] == "list":
        c = open(sys.argv[2], "rb").read()
        print("frames ok" if check(c) else "BAD frame checksum")
        for e in entries(c):
            print(e, "blocks", blocks(c, e[0]))
