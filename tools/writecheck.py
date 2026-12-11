"""Write-level check of insert's output (stands in for romdiff.py: this build rewrites whole files on a file-system disc).

    python -X utf8 tools/writecheck.py [PATCH_DIR]      (default work/patch; build.py runs it after insert)

Every file insert wrote must be one of:
  - in place: every changed byte lies inside an extracted string slot (off .. off+max) of that file;
  - a glyph pack (*.FPK): FONT1/FONT2 keep their size and code list (digraphs over kanji), table packs stay packs;
  - EXTFONT.MFP: same size and header (digraphs over kanji cells);
  - a rebuilt MFP (scenes, ADVSYS speaker table, GROWN_LISTS / GROWN_MSCD files, embedded packs): same entry
    count, and each changed entry is one insert rebuilds (scene, speaker table, record list, MSCD with an extracted
    string, embedded pack).
Exit 1 on any other change. Insert itself asserts that each in-place write lands on the extracted Japanese bytes.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import font  # noqa: E402
import insert  # noqa: E402
import mfp  # noqa: E402

REPO = os.path.join(HERE, "..")
TREE = os.path.join(REPO, "work", "disc1", "tree")
SCENE_MFPS = {f"DATS/ADV/{b}.MFP" for b in ("SC_S", "SC_Y", "SC_I")}


def slots():
    """file -> [(lo, hi)] string slots from script/data."""
    out = {}
    for p in glob.glob(os.path.join(REPO, "script", "data", "*.json")):
        d = json.load(open(p, encoding="utf-8"))
        for e in d["entries"]:
            if e["kind"] != "noise":
                for rel in d["files"]:
                    out.setdefault(rel, []).append((e["off"], e["off"] + insert.PADDED.get(e["id"], e["max"])))
    for addr, _, _ in insert.CODE_PATCHES:  # single code words (turn-counter draws, tab y, name x)
        out.setdefault(insert.EXE, []).append((insert.exe_off(addr), insert.exe_off(addr) + 4))
    o = insert.exe_off(insert.TURN_AT)  # the turn-counter builder
    out.setdefault(insert.EXE, []).append((o, o + 4 * len(insert.TURN_CODE)))
    o = insert.exe_off(insert.VWF_AT)  # proportional text: routines + width table, and their hooks
    out.setdefault(insert.EXE, []).append((o, o + 4 * len(insert.VWF_CODE) + 32))
    for addr, _, _ in insert.VWF_HOOKS:
        out.setdefault(insert.EXE, []).append((insert.exe_off(addr), insert.exe_off(addr) + 4))
    for addr, words in [(a, new) for a, _, new in insert.VWF2] + [insert.VWF2_W]:  # list routine (D41)
        out.setdefault(insert.EXE, []).append((insert.exe_off(addr), insert.exe_off(addr) + 4 * len(words)))
    at, orig = insert.NAME_ROT  # card-name strcpy + its table, and the two jals to it
    out.setdefault(insert.EXE, []).append((insert.exe_off(at), insert.exe_off(at) + len(orig)))
    for addr in insert.NAME_JALS:
        out.setdefault(insert.OV_MEM, []).append((insert.ov_off(addr), insert.ov_off(addr) + 4))
    for addr, _, _ in insert.OV_ADV_PATCHES:  # default given name copy (D45)
        out.setdefault("DATS/OV/OV_ADV.BIN", []).append((insert.ov_off(addr), insert.ov_off(addr) + 4))
    for addr, _, _ in insert.CELL_X:  # hub label cell x immediates
        out.setdefault(insert.OV_DTL, []).append((insert.ov_off(addr), insert.ov_off(addr) + 2))
    for e, _, new, patches in insert.moves(insert.load_docs("data/*.json")):  # MOVED labels: new slot + repointed refs
        out.setdefault(insert.EXE, []).append((insert.exe_off(new), insert.exe_off(new) + insert.MOVED[e["id"]]))
        for rel, off, _ in patches:
            out.setdefault(rel, []).append((off, off + 4))
    import gfx  # TIM pixel data the English images replace
    for rel, r in gfx.slots().items():
        out.setdefault(rel, []).extend(r)
    return out


def check_file(rel, old, new, sl):
    """-> list of problems for one written file."""
    if rel.endswith((".FPK", ".RPK")):  # RPK: 8x8 ruby packs, same layout
        a, b = font.fpk_parse(old), font.fpk_parse(new)
        if rel.endswith(("FONT1.FPK", "FONT2.FPK")) and (len(old) != len(new) or sorted(a) != sorted(b)):
            return [f"{rel}: full font changed size or code list"]
        return []
    if rel in (insert.EXTFONT, insert.EXTRUBY):  # glyph sheets: cells redrawn, layout untouched
        eo, en = mfp.parse(old)[1], mfp.parse(new)[1]
        return [] if len(old) == len(new) and eo == en and old[:eo[0][1]] == new[:eo[0][1]] else [
            f"{rel}: sheet layout changed"]
    if rel.endswith(".MFP") and (rel in SCENE_MFPS or rel in insert.GROWN_MSCD or rel in insert.GROWN_LISTS
                                 or rel in insert.EMBEDDED_FPK or rel == "DATS/ADV/ADVSYS.MFP"):
        eo, en = mfp.parse(old)[1], mfp.parse(new)[1]
        if len(eo) != len(en):
            return [f"{rel}: {len(eo)} -> {len(en)} entries"]
        bad = []
        for k, ((_, o1, s1), (_, o2, s2)) in enumerate(zip(eo, en)):
            a, b = old[o1:o1 + s1], new[o2:o2 + s2]
            if a == b or rel in SCENE_MFPS:
                continue
            ok = ((rel == "DATS/ADV/ADVSYS.MFP" and (k == 0 or a[:4 + 8 * 2] != b[:4 + 8 * 2]))  # speakers, scene headers
                  or (rel in insert.GROWN_LISTS and k == insert.GROWN_LISTS[rel][0])
                  or (rel in insert.GROWN_MSCD and a[:4] == b"MSCD" and any(o1 <= lo < o1 + s1 for lo, _ in sl))
                  or k in insert.EMBEDDED_FPK.get(rel, [])
                  or (rel == insert.NAME_MFP and k == 5 and len(a) == len(b)))  # name-entry ruby kana blanked
            if not ok:
                # an in-place string write inside the entry is fine too
                diff = [o1 + i for i in range(min(len(a), len(b))) if a[i] != b[i]]
                ok = len(a) == len(b) and all(any(lo <= x < hi for lo, hi in sl) for x in diff)
            if not ok:
                bad.append(f"{rel}: entry {k} changed, not one insert rebuilds")
        return bad
    if len(old) != len(new):
        return [f"{rel}: size {len(old)} -> {len(new)} (in-place file)"]
    sl = sorted(sl)
    bad, j = [], 0
    for x in (i for i in range(len(old)) if old[i] != new[i]):
        while j < len(sl) and sl[j][1] <= x:
            j += 1
        if not any(lo <= x < hi for lo, hi in sl[max(0, j - 50):j + 50]):
            bad.append(f"{rel}@{x:X}: byte changed outside every string slot")
            if len(bad) > 5:
                break
    return bad


def main(patch=os.path.join(REPO, "work", "patch"), rels=None):
    """rels: the files this build wrote (build.py passes insert's list; the dir may hold stale files)."""
    sl = slots()
    bad, n = [], 0
    if rels is None:
        rels = [os.path.relpath(p, patch).replace(os.sep, "/")
                for p in glob.glob(os.path.join(patch, "**", "*"), recursive=True) if not os.path.isdir(p)]
    for rel in rels:
        path = os.path.join(patch, rel)
        n += 1
        bad += check_file(rel, open(os.path.join(TREE, rel), "rb").read(), open(path, "rb").read(), sl.get(rel, []))
    print(f"writecheck: {n} files, {len(bad)} problems")
    print("\n".join(bad[:50]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
