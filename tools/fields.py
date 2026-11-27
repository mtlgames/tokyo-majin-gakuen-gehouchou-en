"""Find string fields in a table of records: for every container entry (or fixed-size record), list where
Shift-JIS strings start and how long they get, aggregated by offset.

    python -X utf8 tools/fields.py FILE [--path 0/1] [--stride N]   (FILE under work/disc1/tree)

--path picks a nested entry (MFP/MTP index path); --stride splits a flat blob into N-byte records.
Prints: offset, records with a string there, max bytes (to NUL), field gap to the next string offset, samples."""
import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textscan  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--path", default="")
    ap.add_argument("--stride", type=int)
    ap.add_argument("--min", type=int, default=1)
    a = ap.parse_args()
    data = open(os.path.join(textscan.ROOT, a.file), "rb").read()
    for k in filter(None, a.path.split("/")):
        data = textscan.children(data)[int(k)]
    if a.stride:
        recs = [data[i:i + a.stride] for i in range(0, len(data), a.stride)]
    else:
        recs = textscan.children(data) or [data]
    sizes = collections.Counter(len(r) for r in recs)
    print(f"{len(recs)} records, sizes {sizes.most_common(4)}")
    at = collections.defaultdict(list)
    for n, r in enumerate(recs):
        for off, t in textscan.runs(r, a.min):
            end = r.find(b"\0", off)
            at[off].append((n, (end if end >= 0 else len(r)) - off, t))
    offs = sorted(at)
    for i, off in enumerate(offs):
        v = at[off]
        if len(v) < max(2, len(recs) // 20):
            continue
        gap = offs[i + 1] - off if i + 1 < len(offs) else None
        print(f"{off:#06x}\t{len(v)}\tmax {max(x[1] for x in v)}\tgap {gap}\t" + " | ".join(t[:16] for _, _, t in v[:4]))


if __name__ == "__main__":
    main()
