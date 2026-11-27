"""Insertion: MFP writer, digraph font, scene inserter (docs/re/font.md)."""
import glob
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import font  # noqa: E402
import mfp  # noqa: E402

TREE = ROOT / "work" / "disc1" / "tree"
need_disc = pytest.mark.skipif(not TREE.is_dir(), reason="disc not unpacked")


def test_digraph_font():
    L = font.letters()
    for c in font.CHARSET:
        if c != "—":
            assert not any(r & 1 for r in L[c]), f"{c!r} uses column 7, the gap to the next letter"
    g = font.digraph("A", " ")
    assert len(g) == 64 and g[4 * 15:] == b"\xff" * 4
    assert font.pairs("abc") == ["ab", "c "]
    glyphs = {0x8140: g, 0x889F: font.digraph("h", "i")}
    assert font.fpk_parse(font.fpk_build(glyphs)) == glyphs


@need_disc
def test_mfp_rebuild_roundtrips():
    n = 0
    for p in glob.glob(str(TREE / "**" / "*.MFP"), recursive=True):
        data = open(p, "rb").read()
        if data[1] & 0x0F in (1, 5):
            assert mfp.rebuild(data, {}) == data, p
            n += 1
    assert n > 70


@need_disc
def test_insert_identity_and_marker(tmp_path):
    import insert
    page = json.load(open(ROOT / "script/scenes/SC_S/21.json", encoding="utf-8"))["entries"][2]
    # a Japanese page given as "English" re-encodes to the original bytes, glyph subset included
    # (insert writes only files that differ from the tree)
    assert insert.main([str(tmp_path / "id"), f"--qa={page['id']}={page['jp']}"]) == []
    m = insert.marker(page)
    assert m.startswith("{r}<S/21/0/2> The quick") and "{l}" not in m
    # data markers keep every byte position: ASCII / record bytes, 【】, 　 padding stay, SJIS runs become letters
    e = {"jp": "(ほのお)　【場所】"}
    assert insert.data_marker(e, "#00001") == "[28]#00001[29]　【The 】"
    # the full marker build stays inside the (guessed) buffers and the data fields: insert asserts them
    written = insert.main([str(tmp_path / "m"), "--marker", "--fill"])  # --fill: every field at full width
    assert {"DATS/ADV/SC_S.MFP", "DATS/ADV/ADVSYS.MFP", "SLPS_033.30", "DAT/FONT/ALL_ITEM.FPK"} <= set(written)
    # a pack that already had a kanji at a digraph code draws the digraph (坤 0x8DA3 in SK_FONT showed as kanji)
    old = font.fpk_parse((TREE / "DATY/FONT/SK_FONT.FPK").read_bytes())
    new = font.fpk_parse((tmp_path / "m/DATY/FONT/SK_FONT.FPK").read_bytes())
    assert any(new[c] != old[c] for c in old), "digraph codes kept the pack's kanji glyphs"
