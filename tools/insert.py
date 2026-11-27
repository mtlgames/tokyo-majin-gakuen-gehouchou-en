"""Insert script/ text into the game files (docs/re/font.md).

    python -X utf8 tools/insert.py OUTDIR [--marker] [--qa ID=TEXT]..

Writes each changed file to OUTDIR/<disc path> and returns the list (build.py points mkpsxiso at them).
A page's `en` wins; an empty `en` keeps the Japanese, or with --marker becomes `<id> filler` at the Japanese
width (2 letters per original glyph, same line breaks). English runs: letters pair into digraph glyphs, any
non-ASCII char (【 】 Ψ ...) keeps its Shift-JIS code, `[xx]` is a raw byte.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import font  # noqa: E402
import mfp  # noqa: E402
import scene  # noqa: E402
from extract import CMD_TOKEN, TBL, script_encode  # noqa: E402

REPO = os.path.join(HERE, "..")
TREE = os.path.join(REPO, "work", "disc1", "tree")
# guess: largest originals (script SC_S 71, subset SC_S 333, whole scene). Real RAM buffers unmeasured (docs/re/font.md).
SUBSET_MAX = 1447
SCRIPT_MAX = 0x2CBB4
SCENE_MAX = 0x45CA6
FILLER = "The quick brown fox jumps over the lazy dog. "
RAW = re.compile(r"\[([0-9A-Fa-f]{2})\]")
RUBY = re.compile(r"\{l\}(.*?)\{\(\}.*?\{\)\}")
KEEP = re.compile(r"【[^】]*】|[Ψσ]|\[[0-9A-Fa-f]{2}\]")  # speaker tags, choice markers, raw bytes stay


def code_of(ch):
    b = ch.encode("cp932")
    return (b[0] << 8) | b[1] if len(b) == 2 else None


def marker(e):
    """Japanese page -> marker page: commands kept, ruby dropped, text replaced at the same width."""
    jp = e["jp"]
    head, tail = (jp.split("{_}", 1) + [None])[:2]
    head = RUBY.sub(r"\1", head)
    tag = "<" + e["id"].replace("SC_", "") + ">"
    out, first, pos = [], True, 0
    for m in list(CMD_TOKEN.finditer(head)) + [None]:
        run = head[pos:m.start() if m else len(head)]
        q = 0
        for k in list(KEEP.finditer(run)) + [None]:
            plain = run[q:k.start() if k else len(run)]
            if plain:
                width = 2 * len(plain)
                fill = (tag + " " if first else "") + FILLER * (width // len(FILLER) + 1)
                out.append(fill[:max(width, len(tag) if first else 0)])
                first = False
            if k:
                out.append(k[0])
                q = k.end()
        if m:
            out.append(m[0])
            pos = m.end()
    return "".join(out) + ("{_}" + tail if tail is not None else "")


class Encoder:
    """Text -> bytes. Japanese pages go through jp.tbl; English pages through the digraph map."""

    def __init__(self, used):
        self.free = iter(font.pool(used))
        self.map = {"  ": 0x8140}

    def plan(self, texts):
        """Fix the pair -> code map from every English text, sorted (stable across builds)."""
        need = set()
        for t in texts:
            for chunk in (c for run in CMD_TOKEN.split(t)[::2] for c in self.chunks(run)):
                if isinstance(chunk, str):
                    need.update(font.pairs(chunk))
        for p in sorted(need - set(self.map)):
            self.map[p] = next(self.free)
        self.glyph = {c: font.digraph(*p) for p, c in self.map.items()}

    @staticmethod
    def chunks(run):
        """English run -> [ascii str | ('jp', str) | ('raw', int)]."""
        out, buf = [], ""
        for m in re.finditer(r"\[([0-9A-Fa-f]{2})\]|(.)", run, re.S):
            if m[1]:
                out += [buf, ("raw", int(m[1], 16))] if buf else [("raw", int(m[1], 16))]
                buf = ""
            elif m[2] in font.CHARSET:
                buf += m[2]
            else:
                if buf:
                    out.append(buf)
                    buf = ""
                out.append(("jp", m[2]))
        return out + ([buf] if buf else [])

    def run(self, text, english, drawn):
        """One text run -> bytes; adds the codes it draws to `drawn`."""
        if not english:
            drawn.update(c for c in map(code_of, RAW.sub("", text)) if c)
            return TBL.encode(text)
        out = bytearray()
        for c in self.chunks(text):
            if isinstance(c, str):
                for p in font.pairs(c):
                    out += self.map[p].to_bytes(2, "big")
                    drawn.add(self.map[p])
            elif c[0] == "raw":
                out.append(c[1])
            else:
                out += TBL.encode(c[1])
                drawn.add(code_of(c[1]))
        return bytes(out)

    def page(self, text, english, drawn):
        """Page text with {cmd} tokens -> bytes; codes drawn in the main font go to `drawn` (not ruby readings,
        which use the RPK subset, nor the lists after {_})."""
        out, pos, quiet = bytearray(), 0, False
        for m in list(CMD_TOKEN.finditer(text)) + [None]:
            out += self.run(text[pos:m.start() if m else len(text)], english, set() if quiet else drawn)
            if m:
                out += m[1].encode("ascii")
                pos = m.end()
                quiet = m[1] in ("(", "_") or (quiet and m[1] != ")")
        drawn.discard(None)
        return bytes(out)


def load_docs(pattern):
    return [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(REPO, "script", pattern)))]


KANA = re.compile("[ぁ-んァ-ヶ]")


def jp_used():
    """Codes the Japanese text draws. Table fields without kana are skipped: most are binary read as SJIS
    (with them, 6,642 codes and only 4 left for digraphs)."""
    used = set()
    for p in glob.glob(os.path.join(REPO, "script", "**", "*.json"), recursive=True):
        for e in json.load(open(p, encoding="utf-8"))["entries"]:
            text = RAW.sub("", CMD_TOKEN.sub("", e["jp"]))
            if e.get("kind") == "noise" or (e.get("kind") == "field" and not KANA.search(text)):
                continue
            used.update(c for c in map(code_of, text) if c)
    return used


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--marker", nargs="*", metavar="PREFIX",
                    help="untranslated pages become <id> filler (only ids starting with a PREFIX, if given: bisecting)")
    ap.add_argument("--qa", action="append", default=[], help="ID=TEXT: override one page's English")
    args = ap.parse_args(argv)
    qa = dict(x.split("=", 1) for x in args.qa)

    full = font.fpk_parse(open(os.path.join(TREE, "DATS/ADV/FONT1.FPK"), "rb").read())
    full.update(font.fpk_parse(open(os.path.join(TREE, "DATS/ADV/FONT2.FPK"), "rb").read()))
    banks = {b: {d["scene"]: d for d in load_docs(f"scenes/{b}/*.json")} for b in scene.BANKS}

    pages = {}  # id -> (text, english)
    for docs in banks.values():
        for d in docs.values():
            for e in d["entries"]:
                en = qa.get(e["id"]) or e["en"]
                mark = args.marker is not None and (not args.marker or e["id"].startswith(tuple(args.marker)))
                pages[e["id"]] = (en, True) if en else ((marker(e), True) if mark else (e["jp"], False))
    enc = Encoder(jp_used())
    enc.plan(t for t, english in pages.values() if english)

    written = []
    # ADVSYS.MFP entries 5-7 are copies of the SC_S / SC_Y / SC_I headers: the game seeks scenes through them
    advsys = bytearray(open(os.path.join(TREE, "DATS/ADV/ADVSYS.MFP"), "rb").read())
    for bank, docs in banks.items():
        path = os.path.join(TREE, "DATS", "ADV", bank + ".MFP")
        data = open(path, "rb").read()
        flag, entries = mfp.parse(data)
        new = {}
        for k, (sid, off, size) in enumerate(entries):
            d = docs[sid]
            if not any(pages[e["id"]][1] for e in d["entries"]):
                continue
            inner = data[off:off + size]
            subs = [inner[o:o + s] for _, o, s in mfp.parse(inner)[1]]
            old = font.fpk_parse(subs[2])
            orig_drawn, drawn, segs = set(), set(), {}
            for e in d["entries"]:
                text, english = pages[e["id"]]
                enc.page(e["jp"], False, orig_drawn)
                segs.setdefault(int(e["id"].split("/")[2]), []).append(enc.page(text, english, drawn))
            keep = set(old) - orig_drawn  # glyphs other code draws in this scene (emotion menu, names...)
            glyphs = {c: old[c] for c in keep}
            for c in drawn:
                glyphs[c] = enc.glyph.get(c) or old.get(c) or full[c]
            blob = []
            for i in range(d["segments"]):
                b = b"".join(segs[i])
                pad = d["pads"].get(str(i))
                blob.append(b + b"\0" * ((-len(b)) % 4 if pad is None else pad))
            script = script_encode(blob, d.get("table"))
            assert len(glyphs) <= SUBSET_MAX, f"{bank} {sid}: {len(glyphs)} glyphs > {SUBSET_MAX}"
            assert len(script) <= SCRIPT_MAX, f"{bank} {sid}: script {len(script):#x} > {SCRIPT_MAX:#x}"
            new[k] = mfp.rebuild(inner, {1: script, 2: font.fpk_build(glyphs)})
            assert len(new[k]) <= SCENE_MAX, f"{bank} {sid}: scene {len(new[k]):#x} > {SCENE_MAX:#x}"
        if new:
            rel = f"DATS/ADV/{bank}.MFP"
            dst = os.path.join(args.out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            out = mfp.rebuild(data, new)
            open(dst, "wb").write(out)
            written.append(rel)
            hlen = 4 + 8 * len(entries)
            at = advsys.find(data[:hlen])
            assert at > 0 and advsys.find(data[:hlen], at + 1) < 0, f"{bank} header copy in ADVSYS.MFP"
            advsys[at:at + hlen] = out[:hlen]
    if written:
        rel = "DATS/ADV/ADVSYS.MFP"
        open(os.path.join(args.out, rel), "wb").write(advsys)
        written.append(rel)
    print(f"{len(enc.map)} digraphs; wrote {', '.join(written) or 'nothing'}")
    return written


if __name__ == "__main__":
    main()
