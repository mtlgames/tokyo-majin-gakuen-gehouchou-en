"""Respell names and terms across the shipped English (D33: the prequel patch's romanization and terms).

    python -X utf8 tools/rename.py plan  MAP.tsv ..   # counts per rule, sample changes; writes nothing
    python -X utf8 tools/rename.py batch MAP.tsv ..   # work/tl/rn_names.tsv + .out.tsv (then: batches.py merge rn_names --overwrite)
    python -X utf8 tools/rename.py files MAP.tsv ..   # same rules on glossary.md, gfx/*.tsv, gfx/news/*.txt|tsv, the briefs

MAP rows: old<TAB>new[<TAB>JP]; `#` lines and an `# UNSURE` section onward are skipped. A row whose third column
starts with `?` is conditional: it applies only to units whose Japanese contains the text after `?`
(`Golden Dragon<TAB>Kouryuu<TAB>?黄龍`). Matches are case-sensitive whole words; longer `old` first, so
`Kido Clan` -> `Kidoushuu` wins over `Kido` -> `Kidou`. Staff credits (EFCADV `role：name` lines) are left alone.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))


def load_maps(paths):
    rules = {}
    for p in paths:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.startswith("# UNSURE"):
                break
            if not line.strip() or line.startswith("#"):
                continue
            col = line.split("\t")
            if len(col) < 2:
                continue
            old, new = col[0].strip(), col[1].strip()
            # `?` JP column ("?鬼道 きどう"): its Japanese words guard the rule, so one spelling with two readings
            # (鬼道 Kidou / 木戸 Kido) changes only at the right sites; a unit with none is a "miss". No `?`: a note
            guard = len(col) > 2 and col[2].startswith("?")
            jp = re.sub(r"\(.*?\)|（.*?）", "", col[2][1:]) if guard else ""
            cond = tuple(w for w in re.split(r"[\s/,、;:]+", jp) if re.search(r"[぀-鿿]", w))
            if old and new and old != new:
                rules[(old, cond)] = new
    return sorted(((o, n, c) for (o, c), n in rules.items()), key=lambda r: -len(r[0]))


def compile_rules(rules):
    return [(re.compile(r"(?<![A-Za-z'])" + re.escape(o) + r"(?![A-Za-z])"), n, c, o) for o, n, c in rules]


def respell(text, jp, rules, hits=None, misses=None):
    for rx, new, cond, old in rules:
        if cond and not any(c in jp for c in cond):
            if misses is not None and rx.search(text):
                misses.setdefault(old, []).append(text)
            continue
        parts = re.split(r"(\{[^}]*\})", text)  # control codes ({ef01..s3bo3}) are never words
        k = 0
        for i in range(0, len(parts), 2):
            parts[i], n = rx.subn(new, parts[i])
            k += n
        text = "".join(parts)
        if k and hits is not None:
            hits[old] = hits.get(old, 0) + k
    return text


def is_credit(u):
    return u["group"] == "efcadv.mscd" and re.match(r"^[^　：]{1,16}：", u["view"]) is not None


def changes(rules, hits=None, misses=None):
    import batches
    by_id, dups = batches.index()
    seen, out = set(), []
    for u in by_id.values():
        en = batches.current(u)
        if not en or is_credit(u):
            continue
        k = batches.dup_key(u)
        if k in seen:
            continue
        seen.add(k)
        new = respell(en, u["view"], rules, hits, misses)
        if new != en:
            out.append((u, en, new))
    return out


def batch(rules):
    import batches
    gl = batches.glossary()
    rows, outs = [], []
    for u, _, new in changes(rules):
        kind = u["kind"] if u["kind"] != "data" else u["group"]
        rows.append(f"{u['id']}\t{gl[1].get(u['speaker'], u['speaker'])}\t{kind}\t{u['limit']}\t{u['view']}")
        outs.append(f"{u['id']}\t{new}")
    tl = ROOT / "work" / "tl"
    (tl / "rn_names.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    (tl / "rn_names.out.tsv").write_text("\n".join(outs) + "\n", encoding="utf-8", newline="\n")
    print(f"rn_names: {len(rows)} units")


FILES = ["glossary.md", "docs/style-reference.md", "docs/translator-brief.md", "docs/glossary-waivers.tsv"]


def files(rules):
    paths = [ROOT / f for f in FILES] + sorted((ROOT / "gfx").glob("*.tsv")) + sorted((ROOT / "gfx/news").glob("*.t*"))
    for p in paths:
        old = p.read_text(encoding="utf-8")
        lines = []
        for line in old.split("\n"):
            # a conditional rule needs its JP on the same row (glossary / gfx rows carry the JP)
            cells = line.split("|")
            if p.name == "glossary.md" and len(cells) > 6:  # the Avoid cell keeps the old spellings it bans
                lines.append("|".join([respell(c, line, rules) for c in cells[:5]] + cells[5:]))
            else:
                lines.append(respell(line, line, rules))
        new = "\n".join(lines)
        if new != old:
            p.write_text(new, encoding="utf-8", newline="")
            print(f"{p.relative_to(ROOT)}: {sum(a != b for a, b in zip(old.split(chr(10)), lines))} lines")


def _selftest():
    r = compile_rules(sorted([("Kido", "Kidou", ("鬼道",)), ("Kido Clan", "Kidoushuu", ("鬼道衆",)), ("Ryu", "Ryuu", ()),
                              ("Golden Dragon", "Kouryuu", ("黄龍",))], key=lambda x: -len(x[0])))
    assert respell("The Kido Clan's Kido.", "鬼道衆の鬼道", r) == "The Kidoushuu's Kidou."
    assert respell("Ryu, Ryuu, Ryusenji", "", r) == "Ryuu, Ryuu, Ryusenji"
    miss = {}
    assert respell("Yazaemon Kido", "木戸弥左衛門", r, misses=miss) == "Yazaemon Kido" and "Kido" in miss
    assert respell("Golden Dragon", "金龍", r) == "Golden Dragon" and respell("Golden Dragon", "黄龍", r) == "Kouryuu"
    assert respell("Kido", "鬼道", r) == respell(respell("Kido", "鬼道", r), "鬼道", r)  # idempotent
    assert respell("{s3Ryu3}Ryu", "", r) == "{s3Ryu3}Ryuu"
    print("selftest ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--selftest"]:
        _selftest()
        sys.exit(0)
    if len(sys.argv) < 3 or sys.argv[1] not in ("plan", "batch", "files"):
        sys.exit(__doc__)
    R = compile_rules(load_maps(sys.argv[2:]))
    if sys.argv[1] == "plan":
        hits, misses = {}, {}
        ch = changes(R, hits, misses)
        print(f"{len(ch)} units change")
        for o, k in sorted(hits.items(), key=lambda x: -x[1]):
            print(f"{k:6} {o}")
        print("# misses: the word is there but none of the rule's Japanese (fix by hand or widen the JP column)")
        for o, ts in sorted(misses.items(), key=lambda x: -len(x[1])):
            print(f"{len(ts):6} {o}\t" + " || ".join(t[:70] for t in ts[:3]))
    elif sys.argv[1] == "batch":
        batch(R)
    else:
        files(R)
