"""Is a disc file (or part of it) in a PS1 RAM dump, and where: 32-byte chunks every STEP bytes that occur once.
    python -X utf8 tools/ramfind.py RAM.bin work/patch/DATY/SHOP/SIKI.MTP [STEP=256]
Prints each run as file offset -> RAM address (base = where offset 0 would sit). 0 chunks = not loaded
(e.g. COMP.MFP on the 式神創成 screens, D17). Use the patched copy for a marker build."""
import sys


def main():
    ram = open(sys.argv[1], 'rb').read()
    f = open(sys.argv[2], 'rb').read()
    step = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0x100
    prev, n = None, 0
    for off in range(0, len(f) - 32, step):
        c = f[off:off + 32]
        if len(set(c)) < 6:  # padding / runs match everywhere
            continue
        i = ram.find(c)
        if i < 0 or ram.find(c, i + 1) >= 0:
            continue
        n += 1
        if i - off != prev:
            print(f"file {off:06X} -> ram {0x80000000 + i:08X} (base {(0x80000000 + i - off) & 0xffffffff:08X})")
            prev = i - off
    print(n, "chunks found of", len(f) // step)


if __name__ == "__main__":
    main()
