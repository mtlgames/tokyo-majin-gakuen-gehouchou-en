"""Write work/tl/bNNN.out.tsv from work/tl/bNNN.en.txt: one English line per input row, in tlview order.

Saves copying ids by hand (a skipped id shifts every later line). Usage: python -X utf8 tools/tlpaste.py b074
"""
import sys
from pathlib import Path

TL = Path(__file__).resolve().parent.parent / "work" / "tl"


def main(batch):
    ids = [l.split("\t", 1)[0] for l in (TL / f"{batch}.tsv").read_text(encoding="utf-8").splitlines() if l.strip()]
    en = [l for l in (TL / f"{batch}.en.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    if len(ids) != len(en):
        sys.exit(f"{batch}: {len(ids)} rows but {len(en)} English lines")
    assert not any("\t" in e for e in en), "tab in English"
    (TL / f"{batch}.out.tsv").write_text("".join(f"{i}\t{e}\n" for i, e in zip(ids, en)), encoding="utf-8")
    print(f"{batch}: wrote {len(ids)} rows")


if __name__ == "__main__":
    main(sys.argv[1])
