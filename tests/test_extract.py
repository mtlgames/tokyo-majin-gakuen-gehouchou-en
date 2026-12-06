"""Phase 4 gate: script/ JSON roundtrips to the original bytes and covers every text run on the disc.
Skips when work/disc1/tree is absent (fresh clone without the dump)."""
import bisect
import glob
import json
import re
import struct
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import extract  # noqa: E402
import scene  # noqa: E402
import textscan  # noqa: E402

TREE = REPO / "work" / "disc1" / "tree"
pytestmark = pytest.mark.skipif(not TREE.is_dir(), reason="disc not unpacked")


def load(path):
    return json.load(open(path, encoding="utf-8"))


def test_segment_codec_selftest():
    seg = b"ch01001" + "【京梧】".encode("cp932") + b"r" + "あ".encode("cp932") + b"wc_\0\0\0"
    pages, pad = extract.seg_decode(seg)
    assert pages == ["{ch01001}【京梧】{r}あ{w}{c}", "{_}"] and pad is None
    assert extract.seg_encode(pages, pad) == seg
    assert extract.script_encode([b"ab_\0", b"c_\0\0"]) == struct.pack("<2H", 1, 2) + b"ab_\0c_\0\0"


def test_every_scene_roundtrips():
    n = 0
    for bank in scene.BANKS:
        for sid, ents in scene.scenes(bank).items():
            doc = load(REPO / "script" / "scenes" / bank / f"{sid}.json")
            assert extract.scene_rebuild(doc) == ents[1], (bank, sid)
            ids = [e["id"] for e in doc["entries"]]
            assert len(ids) == len(set(ids)), (bank, sid)
            n += 1
    assert n == 277
    assert len(glob.glob(str(REPO / "script" / "scenes" / "*" / "*.json"))) == n


def test_data_files_match_disc():
    """Every disc file with text is in exactly one data JSON (byte-identical copies share one) or nontext.tsv."""
    want = {tuple(g) for g in extract.data_files()}
    have = {tuple(load(f)["files"]) for f in glob.glob(str(REPO / "script" / "data" / "*.json"))}
    assert have == want
    for rel in extract.nontext():
        assert (TREE / rel).is_file(), rel


def test_data_strings_roundtrip_and_cover():
    textscan.FONT = textscan.FONT or textscan.font_chars()
    for f in glob.glob(str(REPO / "script" / "data" / "*.json")):
        doc = load(f)
        data = open(TREE / doc["files"][0], "rb").read()
        for rel in doc["files"][1:]:
            assert open(TREE / rel, "rb").read() == data, rel
        spans = []
        for e in doc["entries"]:
            o, m = e["off"], e["max"]
            assert extract.TBL.encode(e["jp"]) == data[o:o + m], e["id"]
            term = e.get("term", "00")
            assert term == "eof" or data[o + m] == int(term, 16), e["id"]
            if e["kind"] == "mscd":
                assert data[o - 6:o - 4] == b"\x08\x00" and struct.unpack_from("<HH", data, o - 4) == (e["slot"], m + 1)
            spans.append((o, o + m))
        spans.sort()
        starts = [s for s, _ in spans]
        for path, base, leaf in textscan.walk_at(data, doc["files"][0]):
            for off, run in textscan.runs(leaf, 2):
                a = base + off
                k = bisect.bisect_right(starts, a) - 1
                if k + 1 < len(starts) and starts[k + 1] - a <= 2 and doc["files"][0].startswith(extract.ITEM_FILES):
                    k += 1  # the run starts on an item record's b1/b2 bytes before its name (extract.name14)
                assert k >= 0 and a + len(run.encode("cp932")) <= spans[k][1], f"{path}@{a:X} {run} not extracted"


@pytest.mark.slow
def test_noise_waivers_hold_no_text():
    """nontext.tsv files: no run of 4+ chars with 2+ hiragana that ends at a NUL (the census evidence)."""
    textscan.FONT = textscan.FONT or textscan.font_chars()
    for rel in extract.nontext():
        data = open(TREE / rel, "rb").read()
        for path, _, leaf in textscan.walk_at(data, rel):
            for off, run in textscan.runs(leaf, 4):
                end = off + len(run.encode("cp932"))
                ok = end >= len(leaf) or leaf[end] != 0 or len(re.findall("[ぁ-ゖ]", run)) < 2
                assert ok, f"{path}@{off:X} {run}: looks like text in a nontext file"
