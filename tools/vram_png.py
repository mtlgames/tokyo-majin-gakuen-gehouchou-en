"""PS1 VRAM dump (tools/lua/vram_at.lua, 1024x512 15-bit) -> PNG, as 15-bit colour; 4-bit textures show as
garbled colour bars, so also look at --gray (raw 16-bit words as 4 nibble pixels each, 4096x512).
    python -X utf8 tools/vram_png.py DUMP.vram.bin OUT.png [--gray]"""
import struct
import sys

from PIL import Image


def main():
    src, out = sys.argv[1], sys.argv[2]
    d = open(src, "rb").read()
    w = struct.unpack_from("<524288H", d)
    if "--gray" in sys.argv:
        im = Image.new("L", (4096, 512))
        im.putdata([((v >> s) & 15) * 17 for v in w for s in (0, 4, 8, 12)])
    else:
        im = Image.new("RGB", (1024, 512))
        im.putdata([((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3) for v in w])
    im.save(out)


if __name__ == "__main__":
    main()
