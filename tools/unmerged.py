"""Batch rows that were translated but never reached script/ (a merge that failed its check and was skipped).

    python -X utf8 tools/unmerged.py          # batch: count of translated rows whose unit and copies have no English
Held batches (status.md) show up here too; that is expected.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from batches import TL, current, dup_key, index  # noqa: E402

by, dups = index()
for out in sorted(TL.glob("b*.out.tsv")):
    rows = [l.split("\t", 1) for l in out.read_text("utf-8").splitlines() if "\t" in l]
    miss = [i for i, en in rows if en.strip() and i in by and not any(current(x) for x in dups[dup_key(by[i])])]
    if miss:
        print(f"{out.name[:-8]}\t{len(miss)}\t{' '.join(miss[:3])}")
