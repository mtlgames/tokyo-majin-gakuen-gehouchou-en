"""Disassemble a range of a PS1 RAM dump (capstone): python -X utf8 tools/disram.py RAM.bin ADDR [COUNT=40] [BEFORE=0]
ADDR hex (0x8003AB6C or 8003AB6C); BEFORE = instructions to show above ADDR. Recon helper next to ramgrep/callers."""
import struct
import sys

import capstone


def main():
    ram = open(sys.argv[1], "rb").read()
    addr = int(sys.argv[2], 16)
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    before = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    start = addr - 4 * before
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN)
    o = start & 0x1FFFFF
    for ins in md.disasm(ram[o:o + 4 * count], start):
        print(f"{ins.address:08X}{'>' if ins.address == addr else ' '} {ins.mnemonic} {ins.op_str}")


if __name__ == "__main__":
    main()
