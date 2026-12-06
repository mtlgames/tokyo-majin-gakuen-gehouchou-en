"""Player guide sources (D35): mirror the Japanese fan guide, turn it into text, list the patch's own names.

    python -X utf8 tools/guide.py fetch    mirror linkclub.or.jp/~mary/tmg/gehou (PS1 Gehouchou) -> work/guide/src
    python -X utf8 tools/guide.py text     work/guide/src/*.html -> work/guide/txt/*.txt (tables as ' | ' rows)
    python -X utf8 tools/guide.py terms    work/guide/terms.tsv: jp -> en of every short data string (items,
                                           weapons, shikigami, skills) + episode titles, for the guide translators

English guide: guide/*.md (shipped in the release zip). Sources and credits: guide/README.md.
"""
import csv
import glob
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WORK = os.path.join(ROOT, "work", "guide")
BASE = "http://www.linkclub.or.jp/~mary/tmg/gehou/"
START = ["g_chart%02d.html" % i for i in range(1, 34)] + ["g_chart33a.html", "kawara.html", "memo.html",
                                                          "bukiall.html", "soubiall.html"] + \
        ["shiki%d.html" % i for i in range(1, 5)]


def fetch():
    out = os.path.join(WORK, "src")
    os.makedirs(out, exist_ok=True)
    for rel in START:
        b = urllib.request.urlopen(urllib.request.Request(BASE + rel, headers={"User-Agent": "Mozilla/5.0"}),
                                   timeout=30).read()
        open(os.path.join(out, rel), "w", encoding="utf-8").write(b.decode("shift_jis", "replace"))
        time.sleep(1)  # one request a second: a small personal site


def text():
    src, out = os.path.join(WORK, "src"), os.path.join(WORK, "txt")
    os.makedirs(out, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(src, "*.html"))):
        t = open(p, encoding="utf-8").read()
        t = re.sub(r"<(script|style)\b.*?</\1>", "", t, flags=re.S | re.I)
        t = re.sub(r"</t[dh]>", " | ", t, flags=re.I)
        t = re.sub(r"<br\s*/?>|</(tr|p|div|li|h\d|table)>", "\n", t, flags=re.I)
        t = html.unescape(re.sub(r"<[^>]+>", "", t))
        t = "\n".join(ln.strip(" |") for ln in re.sub(r"[ \t　]+", " ", t).splitlines())
        open(os.path.join(out, os.path.basename(p)[:-5] + ".txt"), "w", encoding="utf-8").write(
            re.sub(r"\n{2,}", "\n", t).strip() + "\n")


def terms():
    pairs = {}
    for p in glob.glob(os.path.join(ROOT, "script", "data", "*.json")):
        for e in json.load(open(p, encoding="utf-8"))["entries"]:
            jp, en = e.get("jp", "").strip("　 "), (e.get("en") or "").strip()
            if en and jp and len(jp) <= 12 and "[" not in jp and e.get("kind") != "noise":
                pairs.setdefault(jp, set()).add(en)
    with open(os.path.join(ROOT, "gfx", "episodes.tsv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            m = re.match(r"第N話 (.+)", r["note"])
            if m and r["en"]:
                pairs.setdefault(m[1], set()).add(r["en"].split(": ", 1)[-1])
    os.makedirs(WORK, exist_ok=True)
    with open(os.path.join(WORK, "terms.tsv"), "w", encoding="utf-8", newline="") as f:
        f.writelines(f"{jp}\t{' | '.join(sorted(en))}\n" for jp, en in sorted(pairs.items()))
    print(len(pairs), "terms")


if __name__ == "__main__":
    {"fetch": fetch, "text": text, "terms": terms}[sys.argv[1]]()
