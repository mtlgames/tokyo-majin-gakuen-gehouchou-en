"""Show a slice of a disc file (or a nested container entry) as text: SJIS kept, ASCII kept, other bytes {xx}.

    python -X utf8 tools/peek.py FILE [--path 0/3] [--off N] [--len N] [--width N]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402
import textscan  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--path", default="")
    ap.add_argument("--off", type=lambda s: int(s, 0), default=0)
    ap.add_argument("--len", type=lambda s: int(s, 0), default=512)
    ap.add_argument("--width", type=lambda s: int(s, 0), default=0, help="print one line per N bytes")
    a = ap.parse_args()
    data = open(os.path.join(textscan.ROOT, a.file), "rb").read()
    for k in filter(None, a.path.split("/")):
        kids = textscan.children(data)
        print(f"[{len(kids)} entries, sizes {[len(x) for x in kids[:8]]}...]")
        data = kids[int(k)]
    d = data[a.off:a.off + a.len]
    w = a.width or len(d)
    for i in range(0, len(d), w):
        print(f"{a.off + i:#07x} {scene.show(d[i:i + w])}")
