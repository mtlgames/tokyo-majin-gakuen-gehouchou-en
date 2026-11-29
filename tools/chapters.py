"""Story-pass chapter files: work/qa/story/chapters/<chapter>.txt, `>> id | speaker | JP` / `EN` in file order.

    python -X utf8 tools/chapters.py

Chapters = episodes: SC_S scene // 10 (11-13 = s01), SC_Y/SC_I scene // 100 (side events of that episode).
Regenerate after every script edit, then `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters`.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

from groups import DEAD, scene_rows

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work/qa/story/chapters"
MAX = 160_000  # bytes per file (~50k tokens): a scene bigger than this stays whole


def plain(s: str) -> str:
    s = re.sub(r"\{\(\}(.*?)\{\)\}", r"(\1)", s)  # furigana reading: the reviewer needs ruby like 毒(サマエル)
    s = re.sub(r"\{r\}", " / ", s)
    return re.sub(r"\{(?!p[a-z]?\d*\})[^}]*\}", "", s).strip(" /")  # keep name codes {pn} {pm} {pr01}..


def split(s: str):
    m = re.match(r"【([^】]*)】(.*)", s)
    return (m.group(1), m.group(2).strip(" /")) if m else ("", s)


def main():
    chapters = defaultdict(list)  # name -> [scene text, ..]
    for p in sorted((ROOT / "script/scenes").glob("*/*.json"), key=lambda p: (p.parent.name, int(p.stem))):
        g, n = p.parent.name, int(p.stem)
        name = f"S{n // 10:02d}" if g == "SC_S" else f"{g[-1]}{n // 100:02d}"
        rows = []
        for e in json.loads(p.read_text("utf-8"))["entries"]:
            spk, jp = split(plain(e["jp"]))
            _, en = split(plain(e.get("en") or ""))
            sr = scene_rows(e)
            if not en and (jp in ("Ψ", "σ", "Ψσ") or sr and all(g in DEAD for g, _ in sr)):
                continue  # D12 dead copies (cast lists, epilogue scroll, stubs): stay Japanese, never shown
            if jp:
                rows.append(f">> {e['id']} | {spk} | {jp}\n{en or '(untranslated)'}")
        chapters[name].append("\n".join(rows) + "\n")
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.txt"):
        old.unlink()
    n = 0
    for name, scenes in chapters.items():
        parts = [""]
        for s in scenes:  # whole scene files, split into reviewer-sized parts
            if parts[-1] and len((parts[-1] + s).encode()) > MAX:
                parts.append("")
            parts[-1] += s
        for i, t in enumerate(parts):
            (OUT / (f"{name}-{i + 1}.txt" if len(parts) > 1 else f"{name}.txt")).write_text(t, "utf-8")
        n += len(parts)
    print(f"{len(chapters)} chapters, {n} files")


assert plain("【A】{r}紅{(}あか{)}く{pr01}{w}{c}") == "【A】 / 紅(あか)く{pr01}" and split("【A】 / x") == ("A", "x")

if __name__ == "__main__":
    main()
