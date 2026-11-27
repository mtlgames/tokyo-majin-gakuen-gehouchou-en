"""MIPS RE helpers for the EXE and overlays (capstone-free: R3000 lui/addiu/ori/load-store decoding by hand).

    python tools/re.py refs FILE BASE ADDR..     code sites in FILE (loaded at BASE) that build ADDR via lui+lo16
    python tools/re.py base FILE [LO HI]          guess an overlay's load address: the base where most lui+lo16
                                                  pairs land inside the file itself
    python tools/re.py words FILE BASE ADDR..     .word occurrences of ADDR (pointer tables)

FILE is under work/disc1/tree. The EXE (PS-X EXE header, 0x800 bytes) loads at 0x80010000.
"""
import collections
import os
import struct
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "disc1", "tree")
EXE_BASE = 0x80010000


def load(name):
    d = open(os.path.join(ROOT, name), "rb").read()
    if d[:8] == b"PS-X EXE":
        return d[0x800:], struct.unpack_from("<I", d, 0x18)[0]
    return d, None


def pairs(code):
    """Yield (offset_of_lo_insn, value) for every lui rX,hi followed within 32 insns by addiu/ori/lw/sw.. rY,lo(rX)."""
    n = len(code) // 4
    words = struct.unpack_from(f"<{n}I", code)
    lui = {}  # reg -> (hi, index)
    for i, w in enumerate(words):
        op, rs, rt, imm = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
        if op == 0x0F:  # lui
            lui[rt] = (imm << 16, i)
            continue
        if rs in lui and i - lui[rs][1] <= 32 and op in (0x09, 0x0D, 0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B):
            hi = lui[rs][0]
            v = (hi | imm) if op == 0x0D else (hi + (imm - 0x10000 if imm & 0x8000 else imm)) & 0xFFFFFFFF
            yield i * 4, v
        if op not in (0x2B, 0x29, 0x28) and rt in lui and op != 0:  # rt overwritten (not for stores)
            lui.pop(rt, None)


def main():
    cmd, name = sys.argv[1], sys.argv[2]
    code, exe_base = load(name)
    if cmd == "base":
        lo, hi = (int(x, 0) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0x80000000, 0x80200000)
        score = collections.Counter()
        for _, v in pairs(code):
            if lo <= v < hi:
                score[(v - 0) & ~0x7FF] += 1
        # base candidates: values spread over [base, base+len); vote by 2 KB page then refine
        votes = collections.Counter()
        for page, c in score.items():
            for b in range(page - len(code), page + 1, 0x800):
                if lo <= b:
                    votes[b] += c
        for b, c in votes.most_common(5):
            print(f"{b:#010x} {c}")
        return
    base = exe_base or int(sys.argv[3], 0)
    targets = {int(x, 0) for x in sys.argv[3 + (exe_base is None):]}
    if cmd == "refs":
        for off, v in pairs(code):
            if v in targets:
                print(f"{v:#010x} built at {base + off:#010x} (file {off + (0x800 if exe_base else 0):#x})")
    elif cmd == "words":
        for t in targets:
            p = code.find(struct.pack("<I", t))
            while p >= 0:
                print(f"{t:#010x} .word at {base + p:#010x}")
                p = code.find(struct.pack("<I", t), p + 4)


if __name__ == "__main__":
    main()
