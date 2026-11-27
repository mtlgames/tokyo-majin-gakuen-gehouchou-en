"""Read-only review of graphics-sweep sheets by `codex exec` (independent eyes, keeps images out of the main agent).

    python -X utf8 tools/gfx_review.py work/gfx/sweep [--chunk 6] [--jobs 4] [--only PATTERN]

Splits the sheets into chunks, runs one read-only codex per chunk with the sheets attached, and writes
work/gfx/review/<chunk>.tsv (sheet, tile, japanese, english_gloss, kind). Chunks with an existing .tsv are skipped,
so a rerun only does the missing ones. Prints a line per chunk and the failures."""
import argparse
import concurrent.futures as cf
import os
import shutil
import subprocess
import sys

BRIEF = """You review contact sheets from a PS1 game's graphics sweep for a fan translation (Japanese to English).
Each attached sheet packs many images; each image has a small yellow index number at its top-left.
Task: list EVERY image that shows Japanese writing (kana or kanji; also Japanese-styled numerals like 壱 弐),
anywhere: menu labels, buttons, banners, titles, cards, signs or calligraphy in backgrounds, newspaper art.
Ignore images with no Japanese writing (icons, portraits, Latin-only text, digits, noise-like garbage).
If an image looks like garbled pixels it is fine to skip it. Be exhaustive for real text.
Do not run any commands. Reply ONLY with TSV lines, no header, no prose, one per image:
<sheet file name>\t<index>\t<the Japanese text as best you can read it>\t<short English gloss>\t<kind>
kind is one of: menu, label, banner, title, card, sign, newspaper, logo, calligraphy, other.
If a sheet has no Japanese at all, output one line: <sheet file name>\t-\tnone\t-\t-
The sheets in this batch are: {names}"""


def run(chunk, out):
    names = ", ".join(os.path.basename(p) for p in chunk)
    cmd = [shutil.which("codex"), "exec", "-s", "read-only", "--skip-git-repo-check", "-o", out]
    for p in chunk:
        cmd += ["-i", os.path.abspath(p)]
    cmd += ["-"]  # prompt on stdin: a .cmd shim mangles long multi-line arguments
    r = subprocess.run(cmd, input=BRIEF.format(names=names), capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=1800)
    return r.returncode, (r.stderr or "")[-300:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheets")
    ap.add_argument("--out", default="work/gfx/review")
    ap.add_argument("--chunk", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = sorted(os.path.join(a.sheets, f) for f in os.listdir(a.sheets) if f.endswith(".png") and a.only in f)
    chunks = [files[i:i + a.chunk] for i in range(0, len(files), a.chunk)]
    todo = []
    for n, c in enumerate(chunks):
        out = os.path.abspath(os.path.join(a.out, f"{a.only or 'all'}_{n:03d}.tsv"))
        if not os.path.exists(out):
            todo.append((n, c, out))
    print(f"{len(files)} sheets, {len(chunks)} chunks, {len(todo)} to run")
    fails = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = {ex.submit(run, c, out): (n, out) for n, c, out in todo}
        for f in cf.as_completed(futs):
            n, out = futs[f]
            rc, err = f.result()
            ok = rc == 0 and os.path.exists(out)
            print(f"chunk {n}: {'ok' if ok else 'FAIL rc=%d %s' % (rc, err)}", flush=True)
            if not ok:
                fails.append(n)
    print("failed chunks:", fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
