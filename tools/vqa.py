"""Visual QA of the tour sheets by the review agent (docs/decisions.md D20; harness setting: claude), one chunk per run.

    python -X utf8 tools/vqa.py [--spec claude] [-j 4] [--size 20]

Runs `qa_gate.py todo` on work/qa/tour/manifest.tsv, sends each chunk with docs/visual-qa-brief.md to
`review_agent.py`, keeps only well-formed lines for ids of that chunk and writes work/qa/tour/verdicts/<chunk>.tsv.
A chunk whose reply misses ids is reported and left for the next run. Then: qa_gate.py check (exit code).
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

TOUR = ROOT / "work" / "qa" / "tour"
MANIFEST, VERDICTS, CHUNKS = TOUR / "manifest.tsv", TOUR / "verdicts", TOUR / "chunks"
GATE = Path(SKILL) / "scripts" / "qa_gate.py"


def parse(reply, ids):
    """Verdict lines for the chunk's ids only; last line per id wins."""
    got = {}
    bare = {i.split("/")[0]: i for i in ids if i.endswith("/sheet")}  # replies sometimes drop "/sheet"
    for line in reply.splitlines():
        c = line.strip().strip("`").split("\t")
        if c and c[0] not in ids and c[0] in bare:
            c[0] = bare[c[0]]
        if len(c) >= 2 and c[0] in ids and c[1] in ("ok", "issue"):
            got[c[0]] = (c[1], c[2] if len(c) > 2 else "")
    return got


def review(chunk, spec):
    rows = [l.split("\t") for l in chunk.read_text(encoding="utf-8").splitlines() if "\t" in l]
    ids = {r[0] for r in rows}
    brief = (ROOT / "docs" / "visual-qa-brief.md").read_text(encoding="utf-8")
    prompt = (f"{brief}\n\nRepo root: {ROOT.as_posix()}\n\n## Your chunk ({len(rows)} sheets)\n"
              + "\n".join("\t".join(r) for r in rows) + "\n")
    if any(len(r) > 2 for r in rows):
        prompt += ("\nThese sheets had an `issue` verdict. The third column is the lead's note on it (a fix, a ruling, "
                   "or why the lead thinks it is not a bug). Check the sheet yourself: the note is a claim, not a "
                   "verdict; say `issue` if the sheet still shows the problem.\n")
    out = CHUNKS / f"{chunk.stem}.reply.txt"
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "review_agent.py"), spec, "--out", str(out)]
    for _, p, *_note in rows:
        cmd += ["--image", str(ROOT / p)]
    subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    got = parse(out.read_text(encoding="utf-8", errors="replace") if out.is_file() else "", ids)
    if got:
        VERDICTS.mkdir(parents=True, exist_ok=True)
        (VERDICTS / f"{chunk.stem}.tsv").write_text(
            "".join(f"{i}\t{v}\t{n}\n" for i, (v, n) in sorted(got.items())), encoding="utf-8")
    return chunk.stem, len(rows), len(got), sorted((i, n) for i, (v, n) in got.items() if v == "issue")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", default="claude")
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--size", type=int, default=20)
    ap.add_argument("--limit", type=int, default=0, help="review only the first N chunks (a trial run)")
    ap.add_argument("--recheck", type=Path, help="TSV id<TAB>verdict<TAB>lead note: re-review these sheets "
                    "(latest verdict `issue`) with the note, after a fix or a ruling; skips the todo chunks")
    a = ap.parse_args()
    for old in CHUNKS.glob("chunk_*.txt"):
        old.unlink()
    if a.recheck:
        paths = dict(l.split("\t")[:2] for l in MANIFEST.read_text(encoding="utf-8").splitlines() if "\t" in l)
        notes = [l.split("\t") for l in a.recheck.read_text(encoding="utf-8").splitlines() if "\t" in l]
        rows = [f"{c[0]}\t{paths[c[0]]}\t{c[-1]}" for c in notes]
        for k in range(0, len(rows), a.size):
            (CHUNKS / f"chunk_recheck_{k // a.size:03d}.txt").write_text("\n".join(rows[k:k + a.size]) + "\n",
                                                                         encoding="utf-8")
    else:
        subprocess.run([sys.executable, "-X", "utf8", str(GATE), "todo", str(MANIFEST), str(VERDICTS), "--size",
                        str(a.size), "--out-dir", str(CHUNKS)], check=True, capture_output=True)
    chunks = sorted(CHUNKS.glob("chunk_*.txt"))[:a.limit or None]
    print(f"{len(chunks)} chunks", flush=True)
    with ThreadPoolExecutor(a.j) as ex:
        for name, n, got, issues in ex.map(lambda c: review(c, a.spec), chunks):
            print(f"{name}: {got}/{n} verdicts, {len(issues)} issues", flush=True)
            for i, note in issues:
                print(f"  ISSUE {i}: {note}")
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(GATE), "check", str(MANIFEST), str(VERDICTS)]).returncode)


if __name__ == "__main__":
    assert parse("a\tok\t\nb\tissue\tJP left\nzz\tok\n`c\tbad`", {"a", "b", "c"}) == {
        "a": ("ok", ""), "b": ("issue", "JP left")}
    main()
