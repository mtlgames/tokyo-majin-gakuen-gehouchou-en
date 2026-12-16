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
    for a in font.CHARSET:  # every pair fits the cell, letters kept apart
        for b in font.CHARSET:
            assert len(font.digraph(a, b)) == 64
    g = font.digraph("A", " ")
    assert len(g) == 64 and g[4 * 15:] == b"\xff" * 4
    assert font.pairs("abc") == ["ab", "c "]
    assert font.pairs("Hey, ") == ["He", "y, "] and font.pairs("a b ") == ["a ", "b "] and font.pairs(" ") == ["  "]
    w = font.digraph(" ", "W")  # the wide W stays right of its space, the space of "y, " stays on the right
    assert all(r & 0xFFF00000 == 0xFFF00000 for r in (int.from_bytes(w[i:i + 4], "big") for i in range(0, 64, 4)))
    assert font.fit("Momoka", 3) == ["Mo", "mo", "ka"] and "".join(font.fit("Akakage", 3)) == "Akakage"
    assert sorted(map(len, font.fit("Mikazuchi", 3))) == [3, 3, 3] and len(font.fit("Kyougo", 2)) == 2
    assert font.fit("Kudou", 2, end=True) == ["Ku", "dou"]  # plate: the 3-letter cell last, not against 【
    t = font.digraph("y", ",", " ")
    assert all(r & 0x3FFF == 0x3FFF for r in (int.from_bytes(t[i:i + 4], "big") for i in range(0, 64, 4)))
    glyphs = {0x8140: g, 0x889F: font.digraph("h", "i")}
    assert font.fpk_parse(font.fpk_build(glyphs)) == glyphs


@need_disc
@need_disc
def test_extfont_sheets_match_font1_and_take_digraphs():
    f = (TREE / "DATS/SYSTEM/EXTFONT.MFP").read_bytes()
    ents = mfp.parse(f)[1]
    assert len(ents) == len(font.EXT_LEADS)
    full = font.fpk_parse((TREE / "DATS/ADV/FONT1.FPK").read_bytes())
    _, o, s = ents[font.EXT_LEADS.index(0x88)]
    tim = bytearray(f[o:o + s])
    assert font.ext_get(tim, 0x88BA) == full[0x88BA]  # 絢: the kanji the name entry drew for a digraph
    g = font.digraph("T", "a")
    font.ext_put(tim, 0x88BA, g)
    assert font.ext_get(tim, 0x88BA) == g and font.ext_get(tim, 0x88BB) == full[0x88BB]


@need_disc
def test_cn2_roundtrips_and_relocates():
    import struct
    import cn2
    from insert import Encoder, jp_used
    block = cn2.original()
    forms = {e["off"]: e["jp"] for e in json.load(open(cn2.JSON, encoding="utf-8"))["entries"]}
    enc = Encoder(jp_used())
    assert cn2.build(block, {o: enc.page(t, False, set()) for o, t in forms.items()}) == block
    longer = cn2.build(block, {o: enc.page(t, False, set()) + b"\x81\x40" * 3 for o, t in forms.items()})
    assert sorted(t.rstrip("　") for t in cn2.strings(longer).values()) == sorted(forms.values())
    assert struct.unpack_from("<3I", longer, 8) != struct.unpack_from("<3I", block, 8)


def test_vwf_item_names():
    """D41: item names above a description, with or without a (reading) line, are proportional."""
    from batches import desc_lines, name_lines
    ids = name_lines()
    assert "DAT/ITEM/ACCESARY.MTP@383" in ids  # Cassowary Wing: no reading line
    assert not ids & desc_lines()


def test_vwf_encoding():
    """Proportional letters (insert.VWF): one byte 0xA0-0xDF each (glyph 0xFA00|byte), others a 0x87xx code;
    the advance table the EXE reads (index byte & 0x3F) holds each one-byte letter's width."""
    import font
    from insert import Encoder
    enc = Encoder(set())
    enc.plan([], (), ["Ax, Q."])
    drawn = set()
    b = enc.run("Ax, Q.", True, drawn, "vwf")
    assert len(b) == 7 and all(0xA0 <= c < 0xE0 for c in b[:4] + b[6:]) and b[4] == 0x87
    assert drawn == {font.prop_code(c) for c in "Ax, Q."} and 0xFA00 | b[0] in enc.vwf
    t = font.prop_table()
    for c in "Ax, .":
        byte = font.prop_code(c) & 0xFF
        assert (t[(byte & 0x3F) >> 1] >> 4 * (byte & 1)) & 15 == font.prop_adv(c)


def test_credits_rare_letter_cells():
    """Credits ("vwfp", D45): a rare letter's 16-px cell keeps every letter in order and starts on an even byte
    (the credits drew a 2-byte code at an odd offset white: "Arts █sion")."""
    from insert import Encoder
    for t in ("Arts Vision", "Production & Publicity", "Vlad  Akimitsu Takase", "(C)", "Shout! Designworks"):
        keys, off = Encoder.keys(t, "vwfp"), 0
        assert "".join(k[1] for k in keys) == t
        for k in keys:
            assert k[0] == "v" or off % 2 == 0, (t, k)
            off += 1 if k[0] == "v" else 2


def test_mfp_rebuild_roundtrips():
    n = 0
    for p in glob.glob(str(TREE / "**" / "*.MFP"), recursive=True):
        data = open(p, "rb").read()
        if data[1] & 0x0F in (1, 5):
            assert mfp.rebuild(data, {}) == data, p
            n += 1
    assert n > 70


@need_disc
def test_mscd_walk_and_grow():
    """Every EFCADV/EFCSLG MSCD entry walks to its end and rebuilds identically; a grown string shifts the code
    after it and every jump still lands on the same instruction."""
    import mscd
    for rel in ("DATS/EFFECT/EFCADV.MFP", "DATS/EFFECT/EFCSLG.MFP"):
        data = open(TREE / rel, "rb").read()
        for _, o, s in mfp.parse(data)[1]:
            m = data[o:o + s]
            if m[:4] == b"MSCD":
                assert mscd.rebuild(m, {}) == m, (rel, o)
    data = open(TREE / "DATS/EFFECT/EFCADV.MFP", "rb").read()
    _, o, s = mfp.parse(data)[1][12]
    m = data[o:o + s]
    ins = mscd.walk(m)
    text = next(p for p, op, _ in ins if op == 8)
    new = mscd.rebuild(m, {text: b"A" * 61})
    after = mscd.walk(new)
    assert [op for _, op, _ in after] == [op for _, op, _ in ins]
    pos = dict(zip((p for p, _, _ in ins), (p for p, _, _ in after)))
    pos[int.from_bytes(m[8:12], "little")] = len(new) - (len(m) - int.from_bytes(m[8:12], "little"))
    for (p, op, _), (q, _, _) in zip(ins, after):
        if op == 5:
            assert mscd.target(new, q) == pos[mscd.target(m, p)]
    assert new[text + 6:text + 6 + 62] == b"A" * 61 + b"\0"


def test_mscd_place():
    """Cast lines (left at x 64) shift left together when one is too long; a centred staff line stays centred."""
    import mscd
    data = open(TREE / "DATS/EFFECT/EFCADV.MFP", "rb").read()
    _, o, s = next(e for e in mfp.parse(data)[1] if e[1] <= 0x3EBC8 < e[1] + e[2])
    m = data[o:o + s]
    xs = lambda b: {p: int.from_bytes(b[p + 8:p + 12], "little") for p, op, _ in mscd.walk(b)
                    if op == 7 and b[p + 2:p + 6] == b"\xb3\0\0\0"}
    assert mscd.place(m, {}) == m  # JP widths: nothing moves
    cast, staff = 0x3EBC8 - o, 0x3F2D8 - o  # 松平容保..清水敏孝 at 64; 作・編曲：新田高史 centred at 88
    cell = b"\x88\x9f"  # one 16-px digraph cell: 2 letters (font.text_px)
    new = mscd.place(m, {cast: cell * 19, staff: cell * 17})
    assert font.text_px(b"\xa0\xa1" + cell + b"\x87\x40") == font.prop_adv("a") + font.prop_adv("b") + 16 + 8
    before, after = xs(m), xs(new)
    moved = {p: (before[p], after[p]) for p in before if before[p] != after[p]}
    x_of = lambda t: after[max(p for p in after if p < t)]  # the last `var 0xB3 = x` before the text
    assert x_of(cast) == 320 - 8 - 8 * 38  # the long cast line ends 8 px from the edge
    assert all(a == x_of(cast) for b, a in moved.values() if b == 64)  # its column moved as one
    assert x_of(staff) == (88 * 2 + 144 - 272) // 2  # re-centred


def test_yes_no():
    """Yes / No centred in the slots of はい / いいえ (where the cursor bar is), JP spaces kept."""
    from insert import yes_no
    assert yes_no("はい　　いいえ", "Yes    No") == " Yes　　  No  "
    assert yes_no("は　い　　いいえ", "x") == "  Yes 　　  No  "
    assert yes_no("いいえ", "No") == "  No  "
    assert yes_no("いいえ、良い", "No, fine") == "No, fine"  # dialogue untouched
    assert yes_no("はい", "") == ""  # untranslated stays JP


def test_mscd_recentre():
    """Tutorial page (EFCSLG 1148): centred lines (x half px, x + width = 320) re-centre; an icon-gap line keeps x."""
    import mscd
    data = open(TREE / "DATS/EFFECT/EFCSLG.MFP", "rb").read()
    _, o, s = mfp.parse(data)[1][1148]
    m = data[o:o + s]
    xs = lambda b: {p: int.from_bytes(b[p + 8:p + 12], "little") for p, op, _ in mscd.walk(b)
                    if op == 7 and b[p + 2:p + 6] == b"\xb3\0\0\0"}
    x_of = lambda b, t: xs(b)[max(p for p in xs(b) if p < t)]
    first, second, icon = 15352, 15516, 16528  # まず、基本となる (192) / ユニットの移動の…(64) / 　ボタンを押すと (192)
    assert (x_of(m, first), x_of(m, second), x_of(m, icon)) == (192, 64, 192)
    new = mscd.recentre(m, {first: b"F" * 16, second: b"S" * 18, icon: b"and"})
    assert (x_of(new, first), x_of(new, second), x_of(new, icon)) == (320 - 128, 320 - 144, 192)


@need_disc
def test_embedded_fpk_entries_are_glyph_packs():
    """insert.EMBEDDED_FPK names MFP entries that are FPKs (the disc-swap box drew white without its pack)."""
    from insert import EMBEDDED_FPK
    for rel, ents in EMBEDDED_FPK.items():
        data = (TREE / rel).read_bytes()
        _, entries = mfp.parse(data)
        for k in ents:
            _, off, size = entries[k]
            b = font.fpk_build(font.fpk_parse(data[off:off + size]))
            assert len(b) <= size and data[off:off + len(b)] == b, (rel, k)


@need_disc
@pytest.mark.slow
def test_insert_identity_and_marker(tmp_path):
    import insert
    page = json.load(open(ROOT / "script/scenes/SC_S/21.json", encoding="utf-8"))["entries"][2]
    # a Japanese page given as "English" re-encodes to the original bytes, glyph subset included
    # (insert writes only files that differ from the tree)
    assert insert.main([str(tmp_path / "id"), "--no-en", f"--qa={page['id']}={page['jp']}"]) == []
    m = insert.marker(page)
    assert m.startswith("{r}<S/21/0/2> The quick") and "{l}" not in m
    # data markers keep every byte position: ASCII / record bytes, 【】, 　 padding stay, SJIS runs become letters
    e = {"jp": "(ほのお)　【場所】"}
    assert insert.data_marker(e, "#00001") == "[28]#00001[29]　【The 】"
    # the full marker build stays inside the (guessed) buffers and the data fields: insert asserts them
    written = insert.main([str(tmp_path / "m"), "--no-en", "--marker", "--fill"])  # --fill: every field at full width
    assert {"DATS/ADV/SC_S.MFP", "DATS/ADV/ADVSYS.MFP", "SLPS_033.30", "DAT/FONT/ALL_ITEM.FPK"} <= set(written)
    # a pack that already had a kanji at a digraph code draws the digraph (坤 0x8DA3 in SK_FONT showed as kanji)
    old = font.fpk_parse((TREE / "DATY/FONT/SK_FONT.FPK").read_bytes())
    new = font.fpk_parse((tmp_path / "m/DATY/FONT/SK_FONT.FPK").read_bytes())
    # digraph codes = the full-font codes insert overwrote (which codes collide depends on the digraph plan)
    full = {}
    for f in ("DATS/ADV/FONT1.FPK", "DATS/ADV/FONT2.FPK"):
        if not (tmp_path / "m" / f).exists():  # unchanged: no digraph code is in this font
            continue
        o, n =font.fpk_parse((TREE / f).read_bytes()), font.fpk_parse((tmp_path / "m" / f).read_bytes())
        full.update({c: n[c] for c in o if n[c] != o[c]})
    # every glyph the pack gained or changed at a digraph code is that digraph (codes it draws replace its kanji)
    changed = [c for c in new.keys() & full.keys() if c not in old or new[c] != old[c]]
    assert changed and all(new[c] == full[c] for c in changed), "digraph codes kept the pack's kanji glyphs"
    # the battle pack keeps its Japanese size (grown, it ran the battle heap out: 戦術指南 hung), kana stay
    old = font.fpk_parse((TREE / "DAT/FONT/STATIC.FPK").read_bytes())
    new = font.fpk_parse((tmp_path / "m/DAT/FONT/STATIC.FPK").read_bytes())
    assert len(new) == len(old) and {c for c in old if c < 0x889F} <= new.keys()
