"""List the width-gate groups still UNMEASURED in docs/boxes.tsv: string count, JP max cells, source files, samples.
    python -X utf8 tools/gate_todo.py [GROUP..]
Reads work/text.tsv (tools/groups.py) and work/marker_ids.tsv (insert.py --marker) for the tags to look for."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cells(s):
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def main():
    want = set(sys.argv[1:])
    todo = {line.split("\t")[0] for line in (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines()
            if "UNMEASURED" in line and not line.startswith("#")}
    tags = {}
    mk = ROOT / "work/marker_ids.tsv"
    if mk.is_file():
        for line in mk.read_text(encoding="utf-8").splitlines():
            c = line.split("\t")
            if len(c) >= 2:
                tags[c[1]] = c[0]
    rows = defaultdict(list)
    for line in (ROOT / "work/text.tsv").read_text(encoding="utf-8").splitlines():
        c = line.split("\t")
        if len(c) >= 3 and c[1] in todo and (not want or c[1] in want):
            rows[c[1]].append((c[0], c[2]))
    for g in sorted(rows):
        r = rows[g]
        files = Counter(i.split("@")[0] for i, _ in r)
        jmax = max(cells(j) for _, j in r)
        print(f"{g}: {len(r)} strings, JP max {jmax}; " + ", ".join(f"{f} {n}" for f, n in files.most_common(4)))
        for i, j in r[:3]:
            print(f"    {tags.get(i, '?')} {i} {j[:24]}")


if __name__ == "__main__":
    main()
