"""Who builds an address in a PS1 RAM dump: lui+addiu/lw/sw.. pairs in one register (lui within 12 insns) and
aligned pointer words. ADDR hex, or an ASCII string (its NUL-terminated copy's address is used).
    python -X utf8 tools/ramxref.py RAM.bin 0x8001093C '\\DATY\\COMP\\COMP.MFP' ..
Pointer hits in gp data (e.g. 0x800E32F4 = gp+0xCC) then need `ramgrep.py RAM '0xcc\\(\\$gp\\)'`. Next to
callers.py / ramgrep.py / disram.py (docs/re/debug.md)."""
import struct
import sys


def main():
    ram = open(sys.argv[1], 'rb').read()
    words = struct.unpack_from(f'<{len(ram) // 4}I', ram)
    for s in sys.argv[2:]:
        if s.startswith('0x'):
            t = int(s, 16)
        else:
            i = ram.find(s.encode() + b'\x00')
            if i < 0:
                print(s, 'not found')
                continue
            t = 0x80000000 + i
        lo = t & 0xffff
        hi = ((t >> 16) + (1 if lo >= 0x8000 else 0)) & 0xffff
        print(f"{s} = {t:08X}")
        for i, w in enumerate(words):
            if w >> 26 in (8, 9, 0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2b) and w & 0xffff == lo:
                rs = (w >> 21) & 31
                for k in range(1, 13):
                    p = words[i - k]
                    if p >> 26 == 0xF and (p >> 16) & 31 == rs and p & 0xffff == hi:
                        print(f"  {0x80000000 + 4 * i:08X} (lui at -{k})")
                        break
            if w == t:
                print(f"  ptr at {0x80000000 + 4 * i:08X}")


if __name__ == "__main__":
    main()
