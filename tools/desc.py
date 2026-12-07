"""Item descriptions as whole texts (owner report 2026-12-06: lines were translated one by one and deduped on
identical JP lines, so a shared line such as 刀。 carried another item's words).

    python -X utf8 tools/desc.py split [--size 3000]   work/tl/dsNN.tsv + build/terms_dsNN.txt (one row per description)
    python -X utf8 tools/desc.py check dsNN ...         wraps each dsNN.out.tsv row into its lines (fits(): proportional font,
                                                        28 bytes and 176 px a line; insert.VWF off: 22 letters)
    python -X utf8 tools/desc.py merge dsNN ...         check, then write the lines into every copy in script/data

A description = the run of 28-byte field lines after an item's `(reading)` line, in every live data file (ITEM_E,
WEAPON/ACCESARY/ITEM_U MTP, the SHOP copies, HEN_DAT). Copies with the same JP lines get the same English.
Row: id `desc:<first line id>`, speaker column = the item's English name (context), form `desc`, limit `NxW`
(N lines of W letters), JP lines joined by ` / `. The English is one text; the merge balances it over the N lines.
"""
import functools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import font  # noqa: E402
import groups  # noqa: E402
import insert  # noqa: E402

TL = ROOT / "work/tl"
DATA = ROOT / "script/data"
WIDTH = 22  # item detail: the stat icons start at letter 23 (docs/boxes.tsv item.28); the fields hold 28
FIELD = 28  # byte size of a description line field
TERMS = functools.cache(lambda: batches.glossary()[0])
RAW_PREFIX = re.compile(r"^(?:\[[0-9A-Fa-f]{2}\])*")


def live_files():
    dead = {f.replace("/", "_") + ".json" for f in groups.DEAD_FILES}
    return [p for p in sorted(DATA.glob("*.json")) if p.name not in dead]


def descriptions():
    """-> {JP lines tuple: {"name": English item name, "copies": [(path, [entry ids])]}}"""
    out = {}
    for p in live_files():
        es = json.loads(p.read_text("utf-8"))["entries"]
        for i, e in enumerate(es):
            if not (e["max"] == 30 and e["jp"].startswith("(") and i > 0):
                continue
            run = []
            for f in es[i + 1:]:
                if f["max"] != FIELD or f.get("kind") != "field":
                    break
                run.append(f)
            if not run:
                continue
            key = tuple(f["jp"].rstrip("　") for f in run)
            d = out.setdefault(key, {"name": es[i - 1].get("en", ""), "copies": []})
            d["copies"].append((p, [f["id"] for f in run]))
    return out


def names():
    """The 14-byte item-name entry above every description run (with or without a `(reading)` line between),
    in every live file."""
    out = []
    for p in live_files():
        es = json.loads(p.read_text("utf-8"))["entries"]
        for i, e in enumerate(es[:-1]):
            n = es[i + 1]
            if n["max"] == 30 and n["jp"].startswith("(") and i + 2 < len(es):
                n = es[i + 2]
            if e["max"] == 14 and n["max"] == FIELD and n.get("kind") == "field":
                out.append(e)
    return out


def size(line, vwf=None):
    """A line's width: px of the proportional font (insert.VWF), else letters."""
    return font.prop_px(line) if (insert.VWF if vwf is None else vwf) else len(line)


def fits(line, vwf=None):
    """Proportional: <= FIELD bytes and <= the 176 px box; digraph cells: <= WIDTH letters."""
    if insert.VWF if vwf is None else vwf:
        return font.prop_len(line) <= FIELD and font.prop_px(line) <= font.PROP_BOX
    return len(line) <= WIDTH


def wrap(text, n, vwf=None):
    """One English text -> exactly n lines that fit, as even as greedy wrapping allows; None if it can't
    (too long, or fewer words than lines: an empty line would count as untranslated)."""
    words = text.split()
    if len(words) < n or not all(fits(w, vwf) for w in words):
        return None
    top = font.PROP_BOX if (insert.VWF if vwf is None else vwf) else WIDTH
    for cap in range(max(1, -(-size(text, vwf) // n)), top + 1):
        lines, cur = [], ""
        for word in words:
            nxt = f"{cur} {word}".strip()
            if cur and (size(nxt, vwf) > cap or not fits(nxt, vwf)):
                lines.append(cur)
                cur = word
            else:
                cur = nxt
        lines.append(cur)
        if len(lines) <= n:
            while len(lines) < n:  # split the longest line that has a space at its middle-most space
                k = max((i for i, s in enumerate(lines) if " " in s), key=lambda i: size(lines[i], vwf))
                s = lines[k]
                at = min((m.start() for m in re.finditer(" ", s)), key=lambda p: abs(p - len(s) / 2))
                lines[k:k + 1] = [s[:at], s[at + 1:]]
            return lines
    return None


def split(size):
    TL.mkdir(parents=True, exist_ok=True)
    taken = {r[0] for p in TL.glob("ds[0-9][0-9].tsv") for r in batches.read_tsv(p)}
    n = max((int(p.stem[2:]) for p in TL.glob("ds[0-9][0-9].tsv")), default=0)
    terms = batches.glossary()[0]
    rows, cur, chars = [], [], 0
    for key, d in descriptions().items():
        rid = "desc:" + d["copies"][0][1][0]
        if rid in taken:
            continue
        c = sum(map(len, key))
        if cur and chars + c > size:
            rows.append(cur)
            cur, chars = [], 0
        cur.append(f"{rid}\t{d['name']}\tdesc\t{len(key)}x{WIDTH}\t{' / '.join(key)}")
        chars += c
    if cur:
        rows.append(cur)
    for batch in rows:
        n += 1
        name = f"ds{n:02d}"
        (TL / f"{name}.tsv").write_text("\n".join(batch) + "\n", encoding="utf-8", newline="\n")
        jps = " ".join(r.split("\t")[4] for r in batch)
        used = sorted({(j, ens[k] if len(ens) == len(jpl) else ens[0]) for jpl, ens, _ in terms
                       for k, j in enumerate(jpl) if batches.has_term(jps, j)})
        (ROOT / f"build/terms_{name}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used) or "(none)\n",
                                                     encoding="utf-8", newline="\n")
    print(f"{len(rows)} new batches, {len(taken)} descriptions already batched")


def check(batch):
    """-> (problems, {row id: lines})"""
    rows = batches.read_tsv(TL / f"{batch}.tsv")
    want = {r[0]: int(r[3].split("x")[0]) for r in rows}
    jp = {r[0]: r[4].replace(" / ", "") for r in rows}
    got = [(r[0], "\t".join(r[1:])) for r in batches.read_tsv(TL / f"{batch}.out.tsv")]
    bad, out = [], {}
    if [i for i, _ in got] != list(want):
        bad.append(f"{batch}: ids differ from the input (every id once, same order)")
    for rid, en in got:
        for jps, ens, _ in TERMS():  # the whole text: batches.py check skips description lines (desc_lines)
            if ((rid, jps[0]) not in batches.WAIVED and any(batches.has_term(jp.get(rid, ""), j) for j in jps)
                    and not any(e.lower() in en.lower() for e in ens)):
                bad.append(f"{rid}: glossary: {jps[0]} -> {ens[0]} (or a line in {batches.WAIVERS.name}): {en!r}")
        if bad_chars := sorted({c for c in en if not batches.encodable(c)}):
            bad.append(f"{rid}: unencodable {bad_chars}: {en!r}")
        lines = wrap(en, want.get(rid, 0))
        if lines is None:
            unit = f"{FIELD} bytes / {font.PROP_BOX} px" if insert.VWF else f"{WIDTH} letters"
            bad.append(f"{rid}: does not fit {want.get(rid)} lines of {unit} ({len(en)}): {en!r}")
        else:
            out[rid] = lines
    return bad, out


def merge(names):
    new = {}
    for b in names:
        bad, out = check(b)
        if bad:
            sys.exit("\n".join(bad))
        new.update(out)
    docs, changed = {}, set()
    for key, d in descriptions().items():
        lines = new.get("desc:" + d["copies"][0][1][0])
        if lines is None:
            continue
        for p, ids in d["copies"]:
            doc = docs.setdefault(p, json.loads(p.read_text("utf-8")))
            by_id = {e["id"]: e for e in doc["entries"]}
            for i, line in zip(ids, lines):
                e = by_id[i]
                en = RAW_PREFIX.match(e.get("en", ""))[0] + line
                if e.get("en") != en:
                    e["en"], e["tl"] = en, line
                    changed.add(p)
    for p in changed:
        p.write_text(json.dumps(docs[p], ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"merged {len(new)} descriptions, {len(changed)} files changed")


def _selftest():
    assert wrap("An uchigatana with a blade of about two shaku, maker and user unknown.", 3, True) == [
        "An uchigatana with a", "blade of about two shaku,", "maker and user unknown."]
    assert wrap("An uchigatana with a blade of about two", 3, False) == ["An uchigatana", "with a blade", "of about two"]
    for v in (True, False):
        assert wrap("Unknown.", 1, v) == ["Unknown."] and wrap("Origin unknown.", 2, v) == ["Origin", "unknown."]
        assert wrap("x" * 29, 3, v) is None and wrap("Unknown.", 2, v) is None
    assert wrap(" ".join(["abcdefghijklm"] * 7), 3, True) is None  # 41 bytes a line
    assert fits("Q" * 14, True) and not fits("Q" * 15, True)  # PROP_RARE letters take 2 bytes


if __name__ == "__main__":
    _selftest()
    a = sys.argv[1:]
    if a[:1] == ["split"]:
        split(int(a[a.index("--size") + 1]) if "--size" in a else 3000)
    elif a[:1] == ["check"]:
        probs = [p for b in a[1:] for p in check(b)[0]]
        print("\n".join(probs) or "OK")
        sys.exit(1 if probs else 0)
    elif a[:1] == ["merge"]:
        merge(a[1:])
    else:
        sys.exit(__doc__)
