"""Grep a PS1 RAM dump's disassembly for an operand pattern (who reads/writes a struct field).
    python -X utf8 tools/ramgrep.py RAM.bin REGEX [--lo 80010000] [--hi 80120000] [-C 0]
RAM.bin = a 2 MB main-RAM dump (ramdump.lua probe). Prints address + instruction per hit, e.g.
REGEX '0x1af6\\(' finds every load/store of field +0x1AF6 in the EXE and whatever overlays are loaded."""
import argparse
import re

import capstone


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ram")
    ap.add_argument("regex")
    ap.add_argument("--lo", default="80010000")
    ap.add_argument("--hi", default="80120000")
    ap.add_argument("-C", type=int, default=0, help="instructions of context before each hit")
    a = ap.parse_args()
    lo, hi = int(a.lo, 16), int(a.hi, 16)
    ram = open(a.ram, "rb").read()
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN)
    pat = re.compile(a.regex)
    lines = []
    for addr in range(lo, hi, 4):  # one word at a time: data words that don't decode are skipped
        code = ram[addr & 0x1FFFFF: (addr & 0x1FFFFF) + 4]
        ins = next(md.disasm(code, addr), None)
        lines.append(f"{addr:08X} {ins.mnemonic} {ins.op_str}" if ins else f"{addr:08X} .word {code.hex()}")
    for k, line in enumerate(lines):
        if pat.search(line):
            print("\n".join(lines[max(0, k - a.C):k + 1]) + ("\n--" if a.C else ""))


if __name__ == "__main__":
    main()
