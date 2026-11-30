"""Story pass with the review agent (D20): one read-only review per chapter file from tools/chapters.py.

    python -X utf8 tools/chapters.py && python -X utf8 $SKILL/scripts/qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob "*.txt"
    python -X utf8 tools/story_review.py run [CHAPTER ..] [--jobs 4] [--spec claude]  # chapters with no current verdict
    python -X utf8 tools/story_review.py apply [CHAPTER ..]  # ```fixes -> work/tl/rv_<chapter>; then batches.py merge --overwrite
        # rows that are copies of a shared line -> work/tl/rv_<chapter>_ctx: batches.py merge --overwrite --single
    python -X utf8 tools/story_review.py merge CHAPTER ..    # apply + merge both, dropping rows the check rejects
    python -X utf8 tools/story_review.py polish            # Minors of every batch + story report -> docs/polish.md (new ids)

Reports: work/qa/story/reports/<chapter>.md. `run` writes the verdict from each report's Assessment into
work/qa/story/verdicts/<chapter>-<time>.tsv: `ok`/`issue`; an `ok` on a chapter that had a verdict before = `fixed`.
"""
import argparse
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_batches import FIX_RULE, OUT as BATCH_OUT, SKILL, TL, fixes  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STORY = ROOT / "work/qa/story"
REP, VER, CH = STORY / "reports", STORY / "verdicts", STORY / "chapters"


def prompt(ch: str) -> str:
    brief = (SKILL / "assets/story-reviewer-brief.md").read_text("utf-8")
    brief = brief.replace("<Game title>", "Tokyo Majin Gakuen: Gehouchou (PS1)").replace("<target language>", "English")
    return "\n\n".join([
        brief,
        "There is no docs/synopsis.md; the style reference below names the cast. You may Read glossary.md in the "
        "working directory (in parts: offset/limit). The chapter is inlined below, one episode's scene files in file "
        "order; side events (files I*/Y*) and route branches can sit next to each other, so a jump between scenes "
        "is not a continuity break by itself. ` / ` in EN is a line break the translator chose; keep that style and "
        "each row's length about the same as now (boxes are fixed width). {pn} {pm} {pa} {prNN} are the hero's name "
        "forms the game fills in (keep each one the JP row has, in both JP and EN); 字(よみ) is a ruby reading.",
        FIX_RULE,
        "# docs/style-reference.md\n" + (ROOT / "docs/style-reference.md").read_text("utf-8"),
        f"# Chapter {ch}\n" + (CH / f"{ch}.txt").read_text("utf-8"),
    ])


def assessment(text: str) -> str:
    m = re.search(r"#+\s*Assessment\s*\n+\s*[`*]*(ok|issue)\b", text, re.I)
    return m.group(1).lower() if m else ""


def run_one(ch: str, spec: str) -> str:
    out = REP / f"{ch}.md"
    r = subprocess.run([sys.executable, "-X", "utf8", str(SKILL / "scripts/review_agent.py"), spec, "--out", str(out)],
                       input=prompt(ch).encode("utf-8"), capture_output=True, cwd=ROOT)
    if r.returncode or not out.exists():
        return f"{ch}: FAILED {r.stderr.decode('utf-8', 'replace')[-300:]}"
    text = out.read_text("utf-8")
    word = assessment(text)
    if not word:
        return f"{ch}: no Assessment word"
    if word == "ok" and any(VER.glob(f"{ch}-*.tsv")):
        word = "fixed"
    note = re.sub(r"\s+", " ", text.split("Assessment", 1)[1])[:200].strip(" #`*")
    (VER / f"{ch}-{time.strftime('%Y%m%d%H%M%S')}.tsv").write_text(f"{ch}\t{word}\t{note}\n", "utf-8")
    return f"{ch}: {word}"


def todo() -> list:
    r = subprocess.run([sys.executable, "-X", "utf8", str(SKILL / "scripts/qa_gate.py"), "todo",
                        str(STORY / "manifest.tsv"), str(VER), "--size", "1000"], capture_output=True, text=True)
    return [l.split("\t")[0].strip() for l in r.stdout.splitlines() if (CH / f"{l.split(chr(9))[0].strip()}.txt").exists()]


def apply(ch: str, rep: Path = REP, tag: str = "rv_") -> int:
    """Fixes of one story report -> batch work/tl/rv_<ch> with only those rows (source rows from the b*.tsv)."""
    # 【Name】 inside a row is the continuation-page speaker tag the renderer adds; reviewers copy it into fixes
    fx = {k: re.sub(r"\s*【[^】]*】\s*", " ", v).strip() for k, v in fixes((rep / f"{ch}.md").read_text("utf-8")).items()}
    src = {}
    for p in sorted(TL.glob("b*.tsv")):
        if not p.name.endswith(".out.tsv"):
            for l in p.read_text("utf-8").splitlines():
                if l.split("\t")[0] in fx:
                    src.setdefault(l.split("\t")[0], l)
    # ids that are no batch row are copies of a shared line: rv_<ch>_ctx, merged with --single
    ctx = [k for k in fx if k not in src]
    for name, rows in ((f"{tag}{ch}", list(src)), (f"{tag}{ch}_ctx", ctx)):
        for suf in ("" if rows else ".tsv", "" if rows else ".out.tsv"):  # no stale batch from an older report
            if suf:
                (TL / f"{name}{suf}").unlink(missing_ok=True)
        if rows:
            (TL / f"{name}.tsv").write_text("".join((src.get(k, k)) + "\n" for k in rows), "utf-8", newline="\n")
            (TL / f"{name}.out.tsv").write_text("".join(f"{k}\t{fx[k]}\n" for k in rows), "utf-8", newline="\n")
    return len(fx)


def merge(ch: str, rep: Path = REP, tag: str = "rv_") -> str:
    """apply, then merge rv_<ch> (--overwrite) and rv_<ch>_ctx (--single), dropping rows batches.py check rejects
    (over a field's bytes, off-glossary, control codes) so the rest still lands."""
    apply(ch, rep, tag)
    done = []
    for name, extra in ((f"{tag}{ch}", []), (f"{tag}{ch}_ctx", ["--single"])):
        if not (TL / f"{name}.tsv").exists():
            continue
        bt = [sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py")]
        out = subprocess.run(bt + ["check", name], capture_output=True, text=True, encoding="utf-8", cwd=ROOT).stdout
        bad = set(re.findall(r"^\s+(\S+?): ", out, re.M))
        from batches import index  # noqa: E402  (units that exist; a fix to a non-unit id is dropped)
        known = set(index()[0])
        for suf in (".tsv", ".out.tsv"):
            p = TL / f"{name}{suf}"
            keep = [l for l in p.read_text("utf-8").splitlines() if l.split("\t")[0] not in bad
                    and l.split("\t")[0] in known]
            p.write_text("".join(x + "\n" for x in keep), "utf-8", newline="\n")
        if keep:
            r = subprocess.run(bt + ["merge", name, "--overwrite"] + extra, capture_output=True, text=True,
                               encoding="utf-8", cwd=ROOT)
            done.append(f"{name} {'ok' if r.returncode == 0 else 'FAIL ' + r.stdout[-200:]} {len(keep)} rows"
                        + (f", dropped {sorted(bad)}" if bad else ""))
    return "; ".join(done) or f"{ch}: no fixes"


def minors(text: str) -> list:
    """Issue lines under the Minor heading of one report."""
    out, on = [], False
    for l in text.splitlines():
        if re.match(r"#+\s*", l):
            on = bool(re.match(r"#+\s*Minor", l))
        elif on and re.match(r"\s*[-*\d]", l) and not re.search(r"^\W*none\b", l, re.I):
            out.append(re.sub(r"^\s*(?:[-*]|\d+[.)])\s*", "", l).strip())
    return out


def polish():
    p = ROOT / "docs/polish.md"
    old = p.read_text("utf-8") if p.exists() else (
        "# Polish pass\n\nReviewer Minors, one per line: tick `[x]` when fixed or `waived: reason`. The release script "
        "refuses to run while any line is unticked.\n")
    new = [f"- [ ] {src.stem}: {m}" for d in (BATCH_OUT, REP) for src in sorted(d.glob("*.md"))
           for m in minors(src.read_text("utf-8")) if m and m not in old]
    p.write_text(old.rstrip("\n") + "\n" + "".join(x + "\n" for x in new), "utf-8", newline="\n")
    print(f"polish.md: {len(new)} new lines")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "apply", "merge", "polish", "selftest"])
    ap.add_argument("chapters", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--spec", default="claude")
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        assert assessment("### Assessment\n`ok` - fine") == "ok" and assessment("### Assessment\n**issue** - x") == "issue"
        assert minors("#### Minor\n- a - b\n- None\n### Assessment\n- q") == ["a - b"]
        return print("selftest ok")
    if a.cmd == "polish":
        return polish()
    REP.mkdir(parents=True, exist_ok=True)
    VER.mkdir(parents=True, exist_ok=True)
    if a.cmd == "apply":
        for ch in a.chapters or sorted(p.stem for p in REP.glob("*.md")):
            if (n := apply(ch)):
                print(f"rv_{ch}: {n} rows")
        return
    if a.cmd == "merge":
        for ch in a.chapters:
            print(merge(ch), flush=True)
        return
    with ThreadPoolExecutor(a.jobs) as ex:
        for line in ex.map(lambda c: run_one(c, a.spec), a.chapters or todo()):
            print(line, flush=True)
    print("STORYDONE")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
