"""Refit item.28 description lines (28-byte fields) to the 22-letter box (docs/boxes.tsv item.28: stat icons from
letter 23). A description = consecutive item.28 fields 0x1D apart in one file; its segments end at a line whose
English ends a sentence (shikigami: effect, then lore), and each segment keeps its own line count.

    python -X utf8 tools/desc28.py jobs        work/tl/d28.tsv: descriptions that need condensing (key, layout, JP, EN)
                                               + work/tl/d28.auto.tsv: those a plain rewrap fits
    python -X utf8 tools/desc28.py apply BNNN  d28.auto.tsv + d28*.out.tsv -> work/tl/BNNN.tsv/.out.tsv, every copy;
                                               then: batches.py merge BNNN --overwrite --single
Job / output rows: key<TAB>lines, segments joined " // ", lines " / " (output: same layout, each line <= 22 letters).
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batches  # noqa: E402

W = 22
TL = batches.TL


def descriptions():
    """[(ids, jp lines, en lines)] for every item.28 description."""
    by_id, _ = batches.index()
    byfile = defaultdict(list)
    for u in by_id.values():
        if u["group"] == "item.28":
            f, off = u["id"].split("@")
            byfile[f].append((int(off, 16), u))
    out = []
    for lst in byfile.values():
        lst.sort(key=lambda x: x[0])
        cur = []
        for off, u in lst:
            if cur and off - cur[-1][0] != 0x1D:
                out.append(cur)
                cur = []
            cur.append((off, u))
        out.append(cur)
    return [([u["id"] for _, u in d], [u["view"] for _, u in d], [batches.current(u) for _, u in d]) for d in out]


def segments(en):
    """Line counts of the segments: a segment ends at a line ending a sentence."""
    out, n = [], 0
    for k, line in enumerate(en):
        n += 1
        if re.search(r"[.!?:]\W*$", line) or k == len(en) - 1:
            out.append(n)
            n = 0
    return [3, 3] if out == [6] else out  # shikigami record: 3 effect lines, 3 lore lines


def fill(text, w):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > w:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    return lines + [cur] if cur else lines


def rewrap(text, n):
    """text -> exactly n lines of <= W letters, widest fit first; None if it can't."""
    for w in range(W, 0, -1):
        lines = fill(text, w)
        if len(lines) == n and all(len(x) <= W for x in lines):
            return lines
        if len(lines) > n:
            return None
    return None


def split_en(en, segs):
    out, k = [], 0
    for n in segs:
        out.append(en[k:k + n])
        k += n
    return out


def layout(parts):
    return " // ".join(" / ".join(p) for p in parts)


def jobs():
    seen, auto, todo = {}, [], []
    for ids, jp, en in descriptions():
        if all(batches.cells(x) <= W for x in en):
            continue
        key = layout([jp]) + "\t" + layout([en])
        if key in seen:
            continue
        seen[key] = k = f"d{len(seen):04d}"
        segs = segments(en)
        parts = split_en(en, segs)
        fit = [rewrap(" ".join(p), len(p)) for p in parts]
        if all(fit):
            auto.append(f"{k}\t{layout(fit)}")
        else:
            todo.append(f"{k}\t{layout(split_en(jp, segs))}\t{layout(parts)}")
    (TL / "d28.auto.tsv").write_text("\n".join(auto) + "\n", encoding="utf-8", newline="\n")
    (TL / "d28.tsv").write_text("\n".join(todo) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(seen)} descriptions over {W}: {len(auto)} rewrapped (d28.auto.tsv), {len(todo)} to condense (d28.tsv)")


def apply(batch):
    keys = {}
    for ids, jp, en in descriptions():
        keys.setdefault(layout([jp]) + "\t" + layout([en]), []).append((ids, jp))
    order = list(keys)  # same numbering as jobs(): only descriptions over W got a key
    order = [k for k in order if any(batches.cells(x) > W for x in k.split("\t")[1].replace(" // ", " / ").split(" / "))]
    num = {f"d{n:04d}": k for n, k in enumerate(order)}
    new = {}
    for path in [TL / "d28.auto.tsv", *sorted(TL.glob("d28_*.out.tsv"))]:
        for row in batches.read_tsv(path):
            new[row[0]] = row[1]
    missing = sorted(set(num) - set(new))
    if missing:
        sys.exit(f"no English for {len(missing)} descriptions, e.g. {missing[:5]}")
    tsv, out = [], []
    for k, text in sorted(new.items()):
        lines = [x.strip() for x in text.replace(" // ", " / ").split(" / ")]
        for ids, jp in keys[num[k]]:
            if len(lines) != len(ids):
                sys.exit(f"{k}: {len(lines)} lines for {len(ids)} fields")
            for i, j, line in zip(ids, jp, lines):
                tsv.append(f"{i}\t\tdata\t{W}\t{j}")
                out.append(f"{i}\t{line}")
    (TL / f"{batch}.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8", newline="\n")
    (TL / f"{batch}.out.tsv").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"{batch}: {len(out)} fields from {len(new)} descriptions")


if __name__ == "__main__":
    if sys.argv[1:2] == ["jobs"]:
        jobs()
    elif sys.argv[1:2] == ["apply"] and len(sys.argv) == 3:
        apply(sys.argv[2])
    else:
        sys.exit(__doc__)
