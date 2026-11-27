"""Marker tag -> string: which id, width group and Japanese a `#NNNNN` seen in a marker shot stands for.

    python -X utf8 tools/tag.py 42048 56981 ...      (needs work/marker_ids.tsv from a marker build, work/text.tsv)
    python -X utf8 tools/tag.py --group battle.6     the group's tags (first 20) with JP, to pick what to shoot
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(argv):
    ids = dict(line.rstrip("\n").split("\t") for line in open(ROOT / "work/marker_ids.tsv", encoding="utf-8"))
    text = {}
    for line in open(ROOT / "work/text.tsv", encoding="utf-8"):
        i, g, jp, _ = line.rstrip("\n").split("\t")
        text.setdefault(i, (g, jp))
    if argv[:1] == ["--group"]:
        rows = [(t, i) for t, i in ids.items() if text.get(i, ("",))[0] == argv[1]]
        print(len(rows), "tags")
        for t, i in rows[:20]:
            print(t, i, text[i][1][:40])
        return
    for t in argv:
        i = ids.get("#" + t.lstrip("#").zfill(5), "?")
        print(t, i, *text.get(i, ("?", "")))


if __name__ == "__main__":
    main(sys.argv[1:])
