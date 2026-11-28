"""Compact view of a batch for a translator reading in parts: python -X utf8 tools/tlview.py b006 [FROM] [TO]
Prints `n id speaker | text` with furigana readings and markup stripped from the speaker (rows FROM..TO, 1-based)."""
import re
import sys
from pathlib import Path

name, a, b = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1, int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
rows = Path(f"work/tl/{name}.tsv").read_text(encoding="utf-8").splitlines()
for n, line in enumerate(rows[a - 1:b], a):
    rid, spk, form, _limit, jp = line.split("\t")
    spk = re.sub(r"\{\(\}.*?\{\)\}|\{l\}", "", spk).split("・")[-1][:8]
    print(n, rid.split("/", 2)[-1], spk or form, "|", re.sub(r"《[^》]*》", "", jp))  # stays under the 4 KB trim
