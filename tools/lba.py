"""List every file on a raw PS1 disc image (.bin, 2352-byte Mode 2 sectors) with its LBA and size, so sector
numbers seen in an emulator trace (tools/lua/trace_loads.lua) map back to files.

    python -X utf8 tools/lba.py rom/<disc>.bin [LBA]   all files, or the file holding LBA
"""
import struct
import sys


def sector(f, lba):
    f.seek(lba * 2352 + 24)  # Mode 2 Form 1: 12 sync + 4 header + 8 subheader
    return f.read(2048)


def walk(f, lba, size, path=""):
    data = b"".join(sector(f, lba + i) for i in range((size + 2047) // 2048))
    o = 0
    while o < len(data):
        n = data[o]
        if n == 0:
            o = (o // 2048 + 1) * 2048  # records never cross a sector
            continue
        ext, sz = struct.unpack_from("<I", data, o + 2)[0], struct.unpack_from("<I", data, o + 10)[0]
        flags, nl = data[o + 25], data[o + 32]
        name = data[o + 33:o + 33 + nl].decode("ascii", "replace").split(";")[0]
        if name not in ("\x00", "\x01"):
            if flags & 2:
                yield from walk(f, ext, sz, path + "/" + name)
            else:
                yield ext, sz, path + "/" + name
        o += n


def files(binpath):
    with open(binpath, "rb") as f:
        pvd = sector(f, 16)
        root = pvd[156:190]
        return sorted(walk(f, struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0]))


if __name__ == "__main__":
    fl = files(sys.argv[1])
    if len(sys.argv) > 2:
        x = int(sys.argv[2], 0)
        for lba, sz, p in fl:
            if lba <= x < lba + (sz + 2047) // 2048:
                print(f"{p} +{x - lba} sectors")
    else:
        for lba, sz, p in fl:
            print(f"{lba:7d} {sz:9d} {p}")
