"""Orphan pages: dialogue entries whose English has more pages ({w}{c}) than the Japanese and whose last page holds
at most N letters (default 14), e.g. "...cooperate with us, the" / "Kido Clan." (docs/polish.md, orphan pages).

    python -X utf8 tools/orphans.py [--max 14] [--count] [SC_S/73 SC_Y/1317 ..]   (scene id prefixes; default all)

Prints id, then the English pages, one per line (speaker tags dropped)."""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insert import load_docs  # noqa: E402

BREAK = "{w}{c}"
TAG = re.compile(r"【[^】]*】|\{[a-z]+[^}]*\}")


def pages(en):
    return [TAG.sub(lambda m: " / " if m.group() == "{r}" else "", p).strip(" /") for p in en.split(BREAK) if p.strip()]


def orphans(prefixes=(), most=14):
    for d in load_docs("scenes/*/*.json"):
        for e in d["entries"]:
            if prefixes and not e["id"].startswith(tuple(p.rstrip("/") + "/" for p in prefixes)):
                continue
            en, jp = e.get("en") or "", e["jp"]
            if en.count(BREAK) > jp.count(BREAK):
                ps = pages(en)
                if ps and len(ps[-1]) <= most:
                    yield e["id"], ps


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefixes", nargs="*")
    ap.add_argument("--max", type=int, default=14)
    ap.add_argument("--count", action="store_true")
    a = ap.parse_args()
    hits = list(orphans(a.prefixes, a.max))
    if a.count:
        print(len(hits))
        return
    for i, ps in hits:
        print(i, *("  | " + p for p in ps), sep="\n")


if __name__ == "__main__":
    main()
