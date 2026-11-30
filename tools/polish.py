"""Phase 9 polish pass with the review agent (D20): the unticked docs/polish.md Minors and the orphan pages, one
read-only review per story chapter (work/qa/story/chapters/<ch>.txt; run tools/chapters.py first).

    python -X utf8 tools/polish.py plan                                   # lines / orphans per group
    python -X utf8 tools/polish.py run [GROUP ..] [--jobs 4] [--spec claude]   # groups with no report yet
    python -X utf8 tools/polish.py apply [GROUP ..]                       # merge fixes, tick polish.md lines

A Minor goes to the chapter of the first row id it cites (SC_S/11/38/0, 11/38/0, or 38/0 inside its batch's scene),
else to the chapter of its batch's rows, else group `data`. Reports: work/qa/polish/<group>.md, with a ```fixes block
(id<TAB>EN, applied like story_review.py merge, batch names pl_<group>) and a ```dispositions block
(`N<TAB>fixed<TAB>id,id` or `N<TAB>waived: reason`; N = polish.md line number). `apply` ticks a fixed line only when
every id it names landed; a waived line gets its reason.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_batches import FIX_RULE, SKILL, TL  # noqa: E402
import story_review  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
POLISH = ROOT / "docs/polish.md"
CH = ROOT / "work/qa/story/chapters"
REP = ROOT / "work/qa/polish"
LINE = re.compile(r"- \[ \] (\S+?): (.*)")
TOK = re.compile(r"(?:SC_[SYI]/)?\d+/\d+(?:/\d+)?|[A-Z][A-Z_0-9]*(?:/[A-Z_0-9.]+)+@[0-9A-F]+")
ORPHAN_LINE = "Orphan pages game-wide"


def chapter_rows():
    """id -> chapter, chapter -> [(id, header line, EN line)] in file order."""
    where, rows = {}, defaultdict(list)
    for f in sorted(CH.glob("*.txt")):
        ls = f.read_text("utf-8").splitlines()
        for i, l in enumerate(ls):
            if l.startswith(">> "):
                rid = l[3:].split(" | ")[0]
                where.setdefault(rid, f.stem)
                rows[f.stem].append((rid, l, ls[i + 1] if i + 1 < len(ls) else ""))
    return where, rows


def batch_ids(src):
    p = TL / f"{src}.tsv"
    return [l.split("\t")[0] for l in p.read_text("utf-8").splitlines()] if p.exists() else []


def resolve(src, text, where):
    """Row ids a Minor cites, known to some chapter (or a batch row)."""
    scene = next((m.groups() for i in batch_ids(src) if (m := re.match(r"(SC_[SYI])/(\d+)/", i))), None)
    out = []
    for x in TOK.findall(text):
        cands = [x]
        if not x.startswith("SC_") and "@" not in x:
            n = x.count("/")
            if n == 2:
                cands += [f"{scene[0]}/{x}"] if scene else []
                cands += [f"{b}/{x}" for b in ("SC_S", "SC_Y", "SC_I")]
            elif n == 1 and scene:
                cands.append(f"{scene[0]}/{scene[1]}/{x}")
        hit = next((c for c in cands if c in where), None)
        if hit and hit not in out:
            out.append(hit)
    return out


def plan():
    """group -> {"lines": [(lineno, src, text, ids)], "orphans": [(id, pages, jp_pages)]}."""
    where, rows = chapter_rows()
    groups = defaultdict(lambda: {"lines": [], "orphans": []})
    for n, l in enumerate(POLISH.read_text("utf-8").splitlines(), 1):
        m = LINE.match(l)
        if not m or ORPHAN_LINE in l:
            continue
        src, text = m.groups()
        ids = resolve(src, text, where)
        if ids:
            g = where[ids[0]]
        elif (CH / f"{src}.txt").exists():
            g = src
        else:
            g = next((where[i] for i in batch_ids(src) if i in where), f"d_{src}")
        groups[g]["lines"].append((n, src, text, ids))
    from orphans import orphans, BREAK  # noqa: E402
    from insert import load_docs  # noqa: E402
    jp_pages = {e["id"]: e["jp"].count(BREAK) for d in load_docs("scenes/*/*.json") for e in d["entries"]}
    for oid, ps in orphans():
        if oid in where:
            groups[where[oid]]["orphans"].append((oid, ps, max(1, jp_pages.get(oid, 1))))
    data = [g for g in groups if g.startswith("d_")]
    if data:
        import batches  # noqa: E402
        by_id = batches.index()[0]
    for g in data:  # data batch: its rows with the current English
        for l in (TL / f"{g[2:]}.tsv").read_text("utf-8").splitlines():
            f = l.split("\t")
            if len(f) >= 5 and f[0] in by_id:
                rows[g].append((f[0], f">> {f[0]} | {f[2]} | {f[3]} | {f[4]}", batches.current(by_id[f[0]])))
    out = {}
    for g, item in groups.items():  # parts of at most PART items, so one reply stays short enough to be careful
        items = [("l", x) for x in item["lines"]] + [("o", x) for x in item["orphans"]]
        parts = [items[i:i + PART] for i in range(0, len(items), PART)] or [[]]
        for k, part in enumerate(parts, 1):
            out[g if len(parts) == 1 else f"{g}.{k}"] = {"lines": [x for t, x in part if t == "l"],
                                                         "orphans": [x for t, x in part if t == "o"]}
    return out, rows


PART = 60


def base(g):
    return g.split(".")[0]


BRIEF = """You are the polish editor of an English fan translation of Tokyo Majin Gakuen: Gehouchou (PS1). The story is
finished and reviewed; this pass settles the reviewers' Minor notes and tightens orphan pages in one chapter. You are
read-only: you may Read/Grep files in the working directory (glossary.md: read it in parts with offset/limit, or Grep
it for a term; the chapter file named below holds every row of the chapter as `>> id | speaker | JP` then the EN as
the game shows it, ` / ` = line break, 【Name】 inside EN = the continuation-page plate the renderer adds: never copy
it into a fix).

For each numbered Minor: fix the row(s) if the note is right (use its suggestion when it is good), or waive it with a
short reason (the note is praise or a summary with nothing to change; it is wrong; it asks for something the
glossary or rulings settle otherwise; a speaker-plate or tooling note: plates come from glossary.md ## Speakers, say
so). Notes about data rows (item / skill / menu fields with byte budgets) and lines you cannot find: waive with the
reason. Keep glossary spellings exactly, honorifics (-san, -sama, -dono), the {pn} {pm} {pa} {prNN} name codes and
any {..} code the row has, the voice in docs/style-reference.md, and the ` / ` break style. A checker rejects a fix
whose English drops the glossary rendering of a glossary term in its JP (e.g. 瓦版 -> broadsheet must stay) or runs
a line past 36 letters (35 on a window's last line), so keep those.

Orphan pages: each listed row's English needs more game windows than the Japanese (the last window holds only a few
letters). Rewrite each one so the whole row fits in the window count given (a window = 2 lines of 36 letters, the
last line 35; words never split, so aim for at most the letter count given), keeping the meaning, voice and every
code. If it truly cannot be cut without losing meaning, leave it out of the fixes.

End your message with two fenced blocks. First ```fixes: one line per changed row, `id<TAB>full corrected EN for
that row` (the whole row text, plain, ` / ` only where you want a forced break; no 【plate】). Then ```dispositions:
one line per numbered Minor, `N<TAB>fixed<TAB>id,id` (the ids you changed for it) or `N<TAB>waived: reason`."""


def context(rows, ids, k=2):
    """The cited rows with k neighbours each, in chapter order."""
    pos = {r[0]: i for i, r in enumerate(rows)}
    keep = sorted({j for i in ids if i in pos for j in range(max(0, pos[i] - k), min(len(rows), pos[i] + k + 1))})
    out, last = [], None
    for j in keep:
        if last is not None and j != last + 1:
            out.append("...")
        out += [rows[j][1], rows[j][2]]
        last = j
    return "\n".join(out)


def prompt(g, item, rows):
    minors = "\n".join(f"{n}. [{src}] {text}" for n, src, text, _ in item["lines"]) or "(none)"
    orph = "\n".join(f"{oid}: fit in {jp} window(s), at most {jp * 66} letters; now: " + " | ".join(ps)
                     for oid, ps, jp in item["orphans"]) or "(none)"
    ids = [i for *_, ids in item["lines"] for i in ids] + [o[0] for o in item["orphans"]]
    data = g.startswith("d_")
    if data:
        ids = [r[0] for r in rows.get(base(g), [])]
    where = (f"Chapter file: work/qa/story/chapters/{base(g)}.txt (Grep it by id or by words)." if not data else
             f"Data batch {base(g)[2:]}: every row is below as `>> id | group | byte limit | JP` then the current "
             "English (ids like `@16F9` in a note are the end of a full id below). A fix must fit the row's byte "
             "limit (1 byte per letter); short forms in these fixed fields are allowed (D23).")
    return "\n\n".join([
        BRIEF, where,
        "# docs/style-reference.md\n" + (ROOT / "docs/style-reference.md").read_text("utf-8"),
        "# Minors (N = polish.md line)\n" + minors,
        "# Orphan pages\n" + orph,
        "# Cited rows with neighbours\n" + (context(rows.get(base(g), []), ids) or "(none)"),
    ])


def run_one(g, item, rows, spec):
    import subprocess
    out = REP / f"{g}.md"
    # the part as sent: `apply` reads this, since a re-plan after ticks numbers the parts differently
    (REP / f"{g}.json").write_text(json.dumps(item, ensure_ascii=False), "utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", str(SKILL / "scripts/review_agent.py"), spec, "--out", str(out)],
                       input=prompt(g, item, rows).encode("utf-8"), capture_output=True, cwd=ROOT)
    return f"{g}: {'ok' if r.returncode == 0 and out.exists() else 'FAILED ' + r.stderr.decode('utf-8', 'replace')[-300:]}"


def dispositions(text):
    m = re.search(r"```dispositions\n(.*?)```", text, re.S)
    out = {}
    for l in (m.group(1).splitlines() if m else []):
        f = [x.strip() for x in l.split("\t")] if "\t" in l else [x.strip() for x in l.split(" | ")]
        if f and f[0].strip(".").isdigit() and len(f) >= 2:
            out[int(f[0].strip("."))] = f[1:]
    return out


def apply(g, item):
    """Merge the group's fixes, then tick its lines. Returns (ticked, left)."""
    text = (REP / f"{g}.md").read_text("utf-8")
    res = story_review.merge(g, REP, "pl_")
    landed = set()
    if "FAIL" not in res:
        for name in (f"pl_{g}", f"pl_{g}_ctx"):
            p = TL / f"{name}.out.tsv"
            if p.exists():
                landed |= {l.split("\t")[0] for l in p.read_text("utf-8").splitlines() if l}
    disp = dispositions(text)
    ticks = {}
    for n, _src, _t, _ids in item["lines"]:
        d = disp.get(n)
        if not d:
            continue
        if d[0].lower().startswith("waived"):
            ticks[n] = d[0].split(":", 1)[1].strip() if ":" in d[0] else "reviewer: nothing to change"
            ticks[n] = "waived: " + ticks[n]
        elif d[0].lower() == "fixed":
            ids = [i.strip(" `") for i in (d[1] if len(d) > 1 else "").split(",") if i.strip(" `")]
            if ids and all(i in landed for i in ids):
                ticks[n] = "fixed"
    tick(ticks)
    return len(ticks), len(item["lines"]) - len(ticks), res


def tick(ticks):
    ls = POLISH.read_text("utf-8").splitlines()
    for n, why in ticks.items():
        if ls[n - 1].startswith("- [x] "):  # a re-apply after a failed merge
            continue
        assert ls[n - 1].startswith("- [ ] "), ls[n - 1]
        ls[n - 1] = "- [x] " + ls[n - 1][6:] + f" ({why})"
    POLISH.write_text("".join(x + "\n" for x in ls), "utf-8", newline="\n")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "run", "apply", "selftest"])
    ap.add_argument("groups", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--spec", default="claude")
    ap.add_argument("--round", type=int, default=1, help="reports in work/qa/polish/rN (a new round re-plans)")
    a = ap.parse_args(argv)
    global REP
    REP = REP / f"r{a.round}"
    if a.cmd == "selftest":
        assert dispositions("x\n```dispositions\n5\tfixed\tSC_S/1/2/3\n7\twaived: praise\n```") == \
            {5: ["fixed", "SC_S/1/2/3"], 7: ["waived: praise"]}
        where = {"SC_S/11/100/4": "S01", "SC_S/12/0/20": "S01"}
        assert resolve("zz", "**12/0/20** and SC_S/11/100/4", where) == ["SC_S/12/0/20", "SC_S/11/100/4"]
        return print("selftest ok")
    if a.cmd == "apply":
        for p in [REP / f"{g}.json" for g in a.groups] or sorted(REP.glob("*.json")):
            if (REP / f"{p.stem}.md").exists() and not (REP / f"{p.stem}.applied").exists():
                t, left, res = apply(p.stem, json.loads(p.read_text("utf-8")))
                (REP / f"{p.stem}.applied").write_text(res, "utf-8")
                print(f"{p.stem}: ticked {t}, left {left}; {res}", flush=True)
        return
    groups, rows = plan()
    names = a.groups or sorted(groups)
    if a.cmd == "plan":
        for g in names:
            print(f"{g}\t{len(groups[g]['lines'])} lines\t{len(groups[g]['orphans'])} orphans")
        print(f"{len(names)} groups, {sum(len(groups[g]['lines']) for g in names)} lines, "
              f"{sum(len(groups[g]['orphans']) for g in names)} orphans")
        return
    REP.mkdir(parents=True, exist_ok=True)
    if a.cmd == "run":
        todo = [g for g in names if not (REP / f"{g}.md").exists()]
        with ThreadPoolExecutor(a.jobs) as ex:
            for line in ex.map(lambda g: run_one(g, groups[g], rows, a.spec), todo):
                print(line, flush=True)
        print("POLISHDONE")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
