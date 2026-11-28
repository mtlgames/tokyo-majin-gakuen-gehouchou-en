"""Address-form table "CN2" (scene sub-entry 4, the same 1344 bytes in all 277 scenes): how each character calls
the player. `{prNN}` in dialogue draws character NN's form; forms mix name commands ({pn} given, {pm} surname,
{pa}, {pn1} first letter, {y1} reading) with text (`{pn}さん`, `リーダー`). docs/re/text.md §CN2.

Layout: "CN2\\0", then 50 records of 20 bytes (id u32, three form offsets u32 into this block, two u16 thresholds),
then the NUL-terminated string pool from 1004. Extracted by tools/extract.py into script/cn2.json.
"""
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402
from extract import TBL  # noqa: E402

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
JSON = os.path.join(REPO, "script", "cn2.json")
RECS = range(4, 1004, 20)
NAME = re.compile(rb"p[amn]1?|y1")


def original():
    return scene.scenes("SC_S")[11][4]


def strings(block):
    """{pool offset: jp text with {cmd} tokens} for every offset a record points at."""
    out = {}
    for r in RECS:
        for off in struct.unpack_from("<3I", block, r + 4):
            out[off] = decode(block[off:block.index(b"\0", off)])
    return dict(sorted(out.items()))


def decode(raw):
    def text(b):
        return TBL.decode(b, length=len(b))[0]
    out, pos = [], 0
    for m in NAME.finditer(raw):
        out.append(text(raw[pos:m.start()]) + "{%s}" % m[0].decode())
        pos = m.end()
    return "".join(out) + text(raw[pos:])


def build(block, encoded):
    """encoded: {old pool offset: new string bytes (no NUL)} -> a new block with the pool rebuilt and offsets moved."""
    pool, where = bytearray(), {}
    for off, b in encoded.items():
        where[off] = 1004 + len(pool)
        pool += b + b"\0"
    out = bytearray(block[:1004]) + pool
    for r in RECS:
        offs = struct.unpack_from("<3I", block, r + 4)
        struct.pack_into("<3I", out, r + 4, *(where[o] for o in offs))
    return bytes(out + b"\0" * (-len(out) % 4))
