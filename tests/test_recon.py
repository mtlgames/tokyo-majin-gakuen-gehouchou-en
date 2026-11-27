"""Recon facts as tests: container parsing and the scenario-script grammar over the unpacked disc.
Skips when work/disc1/tree is absent (fresh clone without the dump)."""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import mfp  # noqa: E402
import scene  # noqa: E402

TREE = Path(__file__).resolve().parents[1] / "work" / "disc1" / "tree"
pytestmark = pytest.mark.skipif(not TREE.is_dir(), reason="disc not unpacked")


def test_every_mfp_parses_to_file_end():
    n = 0
    for dp, _, fs in os.walk(TREE):
        for f in fs:
            d = open(os.path.join(dp, f), "rb").read()
            if d[:1] != b"M" or not f.endswith(".MFP"):
                continue
            _, ents = mfp.parse(d)
            end = ents[-1][1] + ents[-1][2]
            assert len(d) - 0x800 < end <= len(d), f
            n += 1
    assert n > 120


def test_script_segments_tokenize_and_rejoin():
    nseg = 0
    for bank in scene.BANKS:
        for sid, subs in scene.scenes(bank).items():
            segs = scene.segments(subs[1])
            table = subs[1][:len(subs[1]) - sum(map(len, segs))]
            assert table + b"".join(segs) == subs[1]
            for seg in segs:
                assert b"".join(v for _, v in scene.tokens(seg)) == seg
                nseg += 1
    assert nseg == 14827


def test_mfp_stride_flags():
    import struct
    # flag 0x82: u32 stride, u32 used sizes, sector-aligned slots
    data = b"M\x82" + struct.pack("<HIII", 2, 0x800, 5, 7)
    data += b"/" * (0x800 - len(data)) + b"A" * 0x1000
    assert mfp.parse(data)[1] == [(None, 0x800, 5), (None, 0x1000, 7)]
    # flag 0x83: u32 stride only, every slot full
    data = b"M\x83" + struct.pack("<HI", 2, 0x800)
    data += b"/" * (0x800 - len(data)) + b"A" * 0x1000
    assert mfp.parse(data)[1] == [(None, 0x800, 0x800), (None, 0x1000, 0x800)]
