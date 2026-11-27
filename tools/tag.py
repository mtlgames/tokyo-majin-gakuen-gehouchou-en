"""Marker tag -> string: which id, width group and Japanese a `#NNNNN` seen in a marker shot stands for.

    python -X utf8 tools/tag.py 42048 56981 ...      (needs work/marker_ids.tsv from a marker build, work/text.tsv)
    python -X utf8 tools/tag.py ^571                 every tag starting #571 (a narrow field cut the tag short)
    python -X utf8 tools/tag.py --group battle.6    the group's tags (first 20) with JP, to pick what to shoot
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
        if t.startswith("^"):  # a tag cut short by a narrow field: every tag starting with these digits
            hits = [(k, i) for k, i in ids.items() if k.startswith("#" + t[1:])]
            groups = {}
            for k, i in hits:
                groups.setdefault(text.get(i, ("?",))[0], []).append((k, i))
            for g, v in groups.items():  # per group: count, first tag, its JP
                print(t, g, len(v), v[0][0], v[0][1], text.get(v[0][1], ("", ""))[1][:24])
            continue
        i = ids.get("#" + t.lstrip("#").zfill(5), "?")
        print(t, i, *text.get(i, ("?", "")))


if __name__ == "__main__":
    main(sys.argv[1:])
