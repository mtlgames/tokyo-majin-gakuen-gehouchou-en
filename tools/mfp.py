"""MFP container reader (see docs/re/formats.md). `python tools/mfp.py FILE` lists entries."""
import struct
import sys

# low nibble of the flag byte -> entry alignment, found by matching file sizes across the disc
ALIGN = {1: 4, 4: 0x800, 5: 0x800}


def parse(data):
    """Return (flag, [(id_or_None, offset, size)])."""
    if data[0] != 0x4D:
        raise ValueError("not MFP")
    flag = data[1]
    count = struct.unpack_from("<H", data, 2)[0]
    low = flag & 0x0F
    a = 0x800 if flag & 0x80 else ALIGN.get(low, 4)  # 0x80 = sector-aligned entries (0x81 seen: BATTLE, HEN_DAT)
    if low == 4:  # fixed-size entries: u32 size, then u16 ids
        size = struct.unpack_from("<I", data, 4)[0]
        ids = struct.unpack_from(f"<{count}H", data, 8)
        pos = 8 + 2 * count
        sizes = [(i, size) for i in ids]
    elif low in (2, 3):  # u32 slot stride, then (2) u32 used size per entry or (3) nothing: every slot full
        stride = struct.unpack_from("<I", data, 4)[0]
        used = struct.unpack_from(f"<{count}I", data, 8) if low == 2 else [stride] * count
        start = 8 + (4 * count if low == 2 else 0)
        start = (start + a - 1) & -a
        return flag, [(None, start + k * stride, used[k]) for k in range(count)]
    elif low == 5:  # u32 size, u32 id
        sizes = [struct.unpack_from("<II", data, 4 + i * 8) for i in range(count)]
        sizes = [(ident, size) for size, ident in sizes]
        pos = 4 + 8 * count
    else:
        sizes = [(None, struct.unpack_from("<I", data, 4 + i * 4)[0]) for i in range(count)]
        pos = 4 + 4 * count
    out = []
    for ident, size in sizes:
        pos = (pos + a - 1) & -a
        out.append((ident, pos, size))
        pos += size
    return flag, out


def build(flag, blobs, ids=None, tail=b""):
    """Inverse of parse for the packed layouts (low nibble 1 and 5): entries zero-padded to the alignment.
    `tail` = bytes after the last entry (original files may end padded)."""
    low = flag & 0x0F
    a = 0x800 if flag & 0x80 else ALIGN.get(low, 4)
    n = len(blobs)
    if low == 5:
        head = struct.pack("<BBH", 0x4D, flag, n) + b"".join(struct.pack("<II", len(b), i) for b, i in zip(blobs, ids))
    elif low == 1:
        head = struct.pack("<BBH", 0x4D, flag, n) + b"".join(struct.pack("<I", len(b)) for b in blobs)
    else:
        raise ValueError(f"build: flag {flag:#x} not supported")
    out = bytearray(head)
    if a == 0x800:
        out += b"/" * ((-len(out)) % a)  # sector-aligned files pad the header with '/', entries with NUL
    for b in blobs:
        out += b"\0" * ((-len(out)) % a) + b
    return bytes(out) + tail


def rebuild(data, replace):
    """data with entries replaced ({index: bytes}); keeps the original tail padding."""
    flag, entries = parse(data)
    blobs = [replace.get(k, data[o:o + s]) for k, (_, o, s) in enumerate(entries)]
    out = build(flag, blobs, [i for i, _, _ in entries])
    if flag & 0x80:  # sector-aligned files end NUL-padded to a whole sector
        return out + b"\0" * ((-len(out)) % 0x800)
    end = entries[-1][1] + entries[-1][2]
    return out + data[end:]


if __name__ == "__main__":
    data = open(sys.argv[1], "rb").read()
    flag, entries = parse(data)
    end = entries[-1][1] + entries[-1][2] if entries else 4
    print(f"flag={flag:#x} n={len(entries)} end={end:#x} file={len(data):#x}")
    for i, (ident, off, size) in enumerate(entries):
        print(i, ident, hex(off), hex(size), data[off:off + 16].hex(" "))
