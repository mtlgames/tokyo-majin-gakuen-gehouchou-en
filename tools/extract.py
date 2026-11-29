"""Extract all game text to script/ JSON (docs/re/text.md, docs/re/extract.md).

    python -X utf8 tools/extract.py [--force]

script/scenes/<bank>/<scene>.json  scenario scripts: one entry per page (a segment split after each {c})
script/data/<file>.json            strings in data tables, MSCD bytecode, the EXE and overlays
script/nontext.tsv                 files with no text (noise runs only), with the reason: the coverage test reads it

Never overwrites an existing JSON file unless --force (that would drop its English)."""
import argparse
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mfp  # noqa: E402
import scene  # noqa: E402
import textscan  # noqa: E402
from tbl import Table  # noqa: E402

REPO = os.path.join(HERE, "..")
SCRIPT = os.path.join(REPO, "script")
TBL = Table.load(os.path.join(REPO, "tbl", "jp.tbl"))
CMD_TOKEN = re.compile(r"\{([^{}]*)\}")


# ---------------------------------------------------------------- scenario scripts

def seg_decode(seg):
    """Segment bytes -> (pages, pad). Commands become {cmd}, inner NULs [00]; pages split after each {c}.
    pad = trailing NUL count when it isn't the minimal 4-byte alignment, else None."""
    body = seg.rstrip(b"\0")
    pad = len(seg) - len(body)
    pages, cur = [], []
    for kind, tok in scene.tokens(body):
        if kind == "txt":
            cur.append(TBL.decode(tok, 0, 2)[0])
        elif kind == "pad":
            cur.append("[00]" * len(tok))
        else:
            cur.append("{" + tok.decode("ascii") + "}")
            if tok == b"c":
                pages.append("".join(cur))
                cur = []
    if cur or not pages:
        pages.append("".join(cur))
    return pages, (pad if pad != (-len(body)) % 4 else None)


def seg_encode(pages, pad=None):
    out = bytearray()
    for text in pages:
        pos = 0
        for m in CMD_TOKEN.finditer(text):
            out += TBL.encode(text[pos:m.start()]) + m[1].encode("ascii")
            pos = m.end()
        out += TBL.encode(text[pos:])
    return bytes(out) + b"\0" * ((-len(out)) % 4 if pad is None else pad)


def script_encode(segs, table=None):
    """Segments (bytes, each 4-aligned) -> script block: u16 table of offset/4, zero-filled to `table` entries
    (default: padded to 4 bytes). Some scenes carry spare zero entries (SC_S 31: 372 entries, 292 segments)."""
    n = table or len(segs) + (len(segs) & 1)
    offs, pos = [], n * 2
    for s in segs:
        offs.append(pos // 4)
        pos += len(s)
    return struct.pack(f"<{n}H", *offs, *[0] * (n - len(segs))) + b"".join(segs)


def scene_json(bank, sid, script):
    entries, pads = [], {}
    for k, seg in enumerate(scene.segments(script)):
        pages, pad = seg_decode(seg)
        if pad is not None:
            pads[str(k)] = pad
        entries += [{"id": f"{bank}/{sid}/{k}/{p}", "jp": t, "en": ""} for p, t in enumerate(pages)]
    n = len(scene.segments(script))
    table = struct.unpack_from("<H", script, 0)[0] * 2
    doc = {"bank": bank, "scene": sid, "segments": n, "pads": pads, "entries": entries}
    if table != n + (n & 1):
        doc["table"] = table
    return doc


def scene_rebuild(doc):
    """Scene JSON -> script block bytes (jp text): the roundtrip test compares this with the original."""
    segs = {}
    for e in doc["entries"]:
        _, _, k, _ = e["id"].split("/")
        segs.setdefault(int(k), []).append(e["jp"])
    return script_encode([seg_encode(segs[k], doc["pads"].get(str(k))) for k in range(doc["segments"])],
                         doc.get("table"))


# ---------------------------------------------------------------- data strings

EXE = "SLPS_033.30"
OVERLAY_BASE = 0x800ECBC8  # verified for OV_ADV/OV_SLG/OV_DTL/OV_OP (docs/re/text.md); OV_TALK differs


def is_code(rel):
    return rel == EXE or rel.endswith(".BIN")


def addr(rel, off):
    if rel == EXE:
        return 0x80010000 + off - 0x800
    if rel.endswith(".BIN") and not rel.endswith("OV_TALK.BIN"):
        return OVERLAY_BASE + off
    return None


def _font_pair(d, i):
    return i >= 0 and TBL.dec.get(bytes(d[i:i + 2])) in textscan.FONT


def _sjis(pair):
    if not (0x81 <= pair[0] <= 0x9F or 0xE0 <= pair[0] <= 0xFC):
        return False
    try:
        bytes(pair).decode("cp932")
        return True
    except UnicodeDecodeError:
        return False


def _ascii(b):
    return 0x20 <= b < 0x7F and b not in b"{}[]"


KANA = re.compile(r"[ぁ-ヿ]")


def looks_binary(text):
    """For a run with no NUL after it: ASCII letters, digits or symbols mixed in, or no kana and no field padding
    (real full fields end in 　 or a reading's ')': PLAN_DAT, EQUIP)."""
    return (bool(re.search(r"[!-'*-~]|\[", text)) or len(text) < 4
            or not (KANA.search(text) or text.endswith(("　", ")"))))


def sites(d, rel):
    """Strings in one container leaf: [(start, end, kind, extra)], end = offset of the terminator byte.
    Seeded by textscan runs (2+ font chars, one kana/kanji), grown back over font chars / ASCII and forward to
    the first byte that isn't table text."""
    textscan.FONT = textscan.FONT or textscan.font_chars()
    out, done = [], 0
    for off, _ in textscan.runs(d, 2):
        if off < done:
            continue
        s = off
        while s > done:
            if s >= done + 2 and _font_pair(d, s - 2):
                s -= 2
            elif _ascii(d[s - 1]):
                s -= 1
            else:
                break
        e = off
        while e < len(d) and d[e]:
            if e + 1 < len(d) and _sjis(d[e:e + 2]):  # NEC duplicates (87 92 = ∫) decode as [87][92]
                e += 2
            elif _ascii(d[e]) or (d[e] == 0x0A and is_code(rel)):  # EXE strings use \n (OV_OP peripheral notes)
                e += 1
            else:
                break
        # an MSCD string whose first chars the font scan lacks (噛 in 噛みつく, REI_ENEM/BATTLE): grow back to its header
        for k in range(2, 13, 2):
            h = s - k
            if (h - 6 >= done and d[h - 6:h - 4] == b"\x08\x00" and struct.unpack_from("<H", d, h - 2)[0] == e - h + 1
                    and all(_sjis(d[i:i + 2]) and TBL.dec.get(bytes(d[i:i + 2])) for i in range(h, s, 2))):
                s = h
                break
        extra = {}
        if e < len(d) and d[e]:
            extra["term"] = f"{d[e]:02X}"  # a full fixed field runs into the next binary field with no NUL
        if e < len(d) and d[e] and looks_binary(TBL.decode(d, s, e - s)[0]):
            kind = "noise"  # binary that reads as SJIS
        elif is_code(rel):
            kind = "exe"
        elif s >= 6 and d[s - 6:s - 4] == b"\x08\x00" and struct.unpack_from("<H", d, s - 2)[0] == e - s + 1:
            kind = "mscd"  # 08 00 <u16 slot> <u16 len incl NUL> text NUL (docs/re/formats.md)
            extra["slot"] = struct.unpack_from("<H", d, s - 4)[0]
        else:
            kind = "field"
        if e >= len(d):
            extra["term"] = "eof"  # fills its container entry exactly, no NUL
        out.append((s, e, kind, extra))
        done = e
    spans = [(s, e) for s, e, _, _ in out]
    if not is_code(rel):  # one-char MSCD strings (土 terrain, 侍 units): too short for the 2-char seeds
        for m in MSCD1.finditer(d):
            s = m.start(1)
            if _sjis(d[s:s + 2]) and TBL.dec.get(bytes(d[s:s + 2])) and not any(a <= s <= b for a, b in spans):
                out.append((s, s + 2, "mscd", {"slot": struct.unpack_from("<H", d, s - 4)[0]}))
    else:  # one-kanji/kana code strings (技 plaque, numeral tables): data_json keeps those code points at
        for m in CODE1.finditer(d):
            s = m.start(1)
            if (s % 4 == 0 or (s % 2 == 0 and d[s - 1] == 0)) and KANJI1.match(TBL.dec.get(bytes(d[s:s + 2]), "")) and not any(a <= s < b for a, b in spans):
                out.append((s, s + 2, "exe", {"one": True}))
    out.sort()
    return out


MSCD1 = re.compile(rb"\x08\x00..\x03\x00(..)\x00", re.S)
CODE1 = re.compile(rb"(?=([\x81-\x9f\xe0-\xef][\x40-\xfc])\x00)")  # after a NUL or 4-aligned (怒 after a .word)
KANJI1 = re.compile(r"[ぁ-ヶ〇一-龥]$")


def one_ok(rel, a, refs):
    """A one-char code string is real when its own file or the resident EXE points at it, outside EXE code
    (0x80018000-0x800D0000 hits are instruction bytes; overlay strings sit before the overlay's first lui+lo16 site;
    overlays share one base, so another overlay's ref is chance)."""
    if rel == EXE and 0x80018000 <= a < 0x800D0000:
        return False
    if rel != EXE:
        if addr(rel, 0) is None:  # OV_TALK: base unknown
            return False
        sites_ = [int(s.split("+")[1], 16) for ss in code_refs().values() for s in ss if s.startswith(rel + "+")]
        if a - addr(rel, 0) >= min(sites_, default=0):
            return False
    return any(r.split("+")[0].split(".w")[0] in (rel, EXE) for r in refs)


_REFS = None


def code_refs():
    """{address: [site, ..]} for every lui+lo16 pair and 4-aligned .word in the EXE and the overlays.
    Site = 'FILE+offset' (pairs) or 'FILE.w+offset' (words). Pairs give absolute addresses, so OV_TALK's unknown
    base matters only for its own strings' addresses."""
    global _REFS
    if _REFS is None:
        import mips
        _REFS = {}
        names = [EXE] + sorted(os.path.relpath(os.path.join(dp, f), textscan.ROOT).replace("\\", "/")
                               for dp, _, fs in os.walk(textscan.ROOT) for f in fs if f.endswith(".BIN"))
        for name in names:
            code, _ = mips.load(name)
            hdr = 0x800 if name == EXE else 0
            for off, v in mips.pairs(code):
                _REFS.setdefault(v, []).append(f"{name}+{off + hdr:X}")
            for off in range(0, len(code) - 3, 4):
                v = struct.unpack_from("<I", code, off)[0]
                if 0x80010000 <= v < 0x80200000:
                    _REFS.setdefault(v, []).append(f"{name}.w+{off + hdr:X}")
    return _REFS


def leaves(rel):
    """[(path, file offset, bytes)] non-TIM, non-font leaves of one disc file (same walk as textscan)."""
    return list(textscan.walk_at(open(os.path.join(textscan.ROOT, rel), "rb").read(), rel))


ITEM_FILES = ("DAT/ITEM/", "DATY/SHOP/E_ALL", "DATY/SHOP/WEAPON", "DATY/SHOP/ACCESARY", "DATY/SHOP/EQUIP.",
              "DATY/FIVE_BG/HEN_DAT", "DATY/SHOP/COMPOSE", "DATY/SHOP/SHOP_OT", "DATY/SHOP/SIKI", "DATY/COMP/OMIT_SK")


def name14(d, s, e, kind, rel):
    """Item records are `owner b1 b2 name[14] NUL`: the scan glues b1/b2 onto the name when they read as text
    (15/16-byte fields) or drops a name's leading kanji outside the main fonts (桃園符 -> 符). Snap to the 14."""
    if kind != "field" or not rel.startswith(ITEM_FILES) or e >= len(d) or d[e] or e - s == 14 or e - s > 16:
        return s
    try:
        t = bytes(d[e - 14:e]).decode("cp932")
    except UnicodeDecodeError:
        return s
    if len(t) == 7 and (e - s > 14 or t.endswith(TBL.decode(d, s, e - s)[0])):
        return e - 14
    return s


def data_json(rels):
    """id = file@offset in the file (hex); path = container entry path (MFP/MTP indexes) holding it."""
    entries = []
    for path, base, d in leaves(rels[0]):
        for s, e, kind, extra in sites(d, rels[0]):
            s = name14(d, s, e, kind, rels[0])
            if extra.pop("one", None) and not one_ok(rels[0], addr(rels[0], base + s) or 0,
                                                     code_refs().get(addr(rels[0], base + s), [])):
                continue
            if kind == "exe" and addr(rels[0], base + s) is not None:
                a = addr(rels[0], base + s)
                extra["addr"] = f"{a:08X}"
                refs = code_refs().get(a, [])
                if refs:
                    extra["refs"] = refs[:8]
                elif len(TBL.decode(d, s, e - s)[0]) < 3 or looks_binary(TBL.decode(d, s, e - s)[0] + "　"):
                    kind = "noise"  # short or ASCII-mixed run in code that nothing points at
            entries.append({"id": f"{rels[0]}@{base + s:X}", "path": path[len(rels[0]) + 1:], "off": base + s,
                            "max": e - s, "kind": kind, **extra, "jp": TBL.decode(d, s, e - s)[0], "en": ""})
    return {"files": rels, "entries": entries}


def data_files():
    """Text files (not in script/nontext.tsv), byte-identical copies grouped: [[rel, copy..]]."""
    skip = nontext()
    groups = {}
    for dp, _, fs in os.walk(textscan.ROOT):
        for f in fs:
            rel = os.path.relpath(os.path.join(dp, f), textscan.ROOT).replace("\\", "/")
            if rel.startswith("DATS/ADV/SC_") or rel in skip or rel.endswith((".STR", ".XA")):
                continue
            data = open(os.path.join(dp, f), "rb").read()
            if any(next(textscan.runs(d, 2), None) for _, d in textscan.walk(data, rel)):
                groups.setdefault(data, []).append(rel)
    return sorted(sorted(g) for g in groups.values())


def nontext():
    out = {}
    for line in open(os.path.join(SCRIPT, "nontext.tsv"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            rel, reason = line.rstrip("\n").split("\t")
            out[rel] = reason
    return out


def data_name(rel):
    return rel.replace("/", "_") + ".json"


# ---------------------------------------------------------------- main

def write(path, doc, force):
    if os.path.exists(path) and not force:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true", help="overwrite existing JSON (drops English)")
    ap.add_argument("--add", action="store_true", help="add entries missing from existing data JSON (keeps English)")
    a = ap.parse_args()
    n = kept = 0
    for bank in scene.BANKS:
        for sid, ents in scene.scenes(bank).items():
            doc = scene_json(bank, sid, ents[1])
            assert scene_rebuild(doc) == ents[1], (bank, sid)
            ok = write(os.path.join(SCRIPT, "scenes", bank, f"{sid}.json"), doc, a.force)
            n, kept = n + ok, kept + (not ok)
    added = 0
    for rels in data_files():
        path, doc = os.path.join(SCRIPT, "data", data_name(rels[0])), data_json(rels)
        if a.add and os.path.exists(path):  # new extractor finds join an existing file, its English kept
            old = json.load(open(path, encoding="utf-8"))
            ids = {e["id"] for e in old["entries"]}
            new = [e for e in doc["entries"] if e["id"] not in ids]
            if new:
                old["entries"] = sorted(old["entries"] + new, key=lambda e: e["off"])
                write(path, old, True)
                added += len(new)
        ok = write(path, doc, a.force)
        n, kept = n + ok, kept + (not ok)
    if a.add:
        print(f"added {added} new data entries")
    import cn2  # address forms, scene sub-entry 4 (imports this module, so not at the top)
    forms = {"entries": [{"id": f"CN2@{o:X}", "off": o, "jp": jp, "en": ""} for o, jp in cn2.strings(cn2.original()).items()]}
    ok = write(cn2.JSON, forms, a.force)
    n, kept = n + ok, kept + (not ok)
    import choices  # choice menus, scene sub-entry 0 (tools/choices.py)
    ok = write(choices.JSON, {"entries": choices.strings()}, a.force)
    n, kept = n + ok, kept + (not ok)
    print(f"wrote {n} files, kept {kept} existing (use --force to overwrite)")


if __name__ == "__main__":
    main()
