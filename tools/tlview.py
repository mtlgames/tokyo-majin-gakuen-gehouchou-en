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
    # drop furigana (after a kanji or a {pr}/name code) and 《・》 dots; keep emphasis 《大蛇の呪い》 after kana/punctuation
    jp = re.sub(r"《・》|(?<=[一-鿿々}])《[ぁ-ゖァ-ヺー・　]*》", "", jp)  # kana only: 先頃《大蛇屋敷》 is emphasis
    print(n, rid.split("/", 2)[-1], spk or form, "|", jp)  # stays under the 4 KB trim
