"""Walk up the call graph in a PS1 RAM dump: the function holding ADDR, then every jal / pointer to it, repeated.
    python -X utf8 tools/callers.py RAM.bin ADDR [--depth 4] [--lo 80010000] [--hi 80120000]
Function start = the nearest `addiu $sp, $sp, -N` at or above ADDR, moved up to just after the previous
`jr $ra` (prologue code before the stack adjust). Pointers = aligned words equal to the start
(jump / callback tables). Recon helper for finding which menu reaches a screen (docs/re/debug.md)."""
import argparse
import struct

import capstone


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ram")
    ap.add_argument("addr")
    ap.add_argument("--depth", type=int, default=4)
    ap.add_argument("--lo", default="80010000")
    ap.add_argument("--hi", default="80120000")
    a = ap.parse_args()
    ram = open(a.ram, "rb").read()
    lo, hi = int(a.lo, 16), int(a.hi, 16)
    word = lambda x: struct.unpack_from("<I", ram, x & 0x1FFFFF)[0]

    def start(x):
        for y in range(x & ~3, max(lo, x - 0x8000), -4):
            w = word(y)
            if w >> 16 == 0x27BD and w & 0x8000:  # addiu sp, sp, -N; code before it up to the last jr ra counts too
                z = y
                while word(z - 8) != 0x03E00008 and y - z < 0x40:
                    z -= 4
                return z if word(z - 8) == 0x03E00008 else y
        return None

    jals, ptrs = {}, {}
    for x in range(lo, hi, 4):
        w = word(x)
        if w >> 26 == 3:
            jals.setdefault(0x80000000 | (w & 0x3FFFFFF) << 2, []).append(x)
        if lo <= w < hi and not w & 3:
            ptrs.setdefault(w, []).append(x)

    seen = set()

    def walk(x, d):
        f = start(x)
        if f is None or f in seen:
            print("  " * d + f"{x:08X} (func ? / seen)")
            return
        seen.add(f)
        print("  " * d + f"{x:08X} in func {f:08X}" + (f"  ptr@ {' '.join(f'{p:08X}' for p in ptrs.get(f, []))}"
                                                       if f in ptrs else ""))
        if d < a.depth:
            for c in jals.get(f, []):
                walk(c, d + 1)

    walk(int(a.addr, 16), 0)


if __name__ == "__main__":
    main()
