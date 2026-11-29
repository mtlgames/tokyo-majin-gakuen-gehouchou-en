"""Walk the EXE heap in a RAM dump (docs/re/font.md §Heap).

    python -X utf8 tools/heap.py RAM.bin [RAM.bin..]

Heap = one block list (malloc 0x8001470C(size, tag) -> 0x80014C64, first fit). Sentinel node at 0x800E3E40;
node: +0 next, +4 prev, +8 = bit31 used | tag << 24 | size (24 bits, header included? printed as stored); data at +0xC.
The heap runs from *(0x800118F0) to 0x801FA620. Prints every block and the largest free one.
"""
import struct
import sys

SENTINEL = 0x800E3E40
HEAP_END = 0x801FA620


def walk(ram):
    def u32(a):
        return struct.unpack_from("<I", ram, a & 0x1FFFFF)[0]
    out, a = [], u32(SENTINEL)
    while a != SENTINEL and len(out) < 10000:
        w = u32(a + 8)
        out.append((a, w & 0xFFFFFF, bool(w >> 31), (w >> 24) & 0x3F))
        a = u32(a)
    return out


def main():
    for path in sys.argv[1:]:
        ram = open(path, "rb").read()
        blocks = walk(ram)
        print(path)
        for a, size, used, tag in blocks:
            print(f"  {a:08X} {size:06X} {'used' if used else 'FREE'} tag={tag}")
        free = [s for _, s, u, _ in blocks if not u]
        print(f"  {len(blocks)} blocks, largest free {max(free, default=0):#x}, free total {sum(free):#x}")


if __name__ == "__main__":
    main()
