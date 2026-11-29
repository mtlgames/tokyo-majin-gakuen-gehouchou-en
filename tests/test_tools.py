"""Fast unit tests for repo tools (no ROM needed). ROM-dependent tests skip when rom/ is absent."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import mfp  # noqa: E402
import tim  # noqa: E402


def test_tim_selftest():
    tim._selftest()


def test_mfp_variable_entries():
    # flag 0x01: u32 sizes, 4-byte alignment
    body = b"ABC" + b"\0" + b"DEFGH"
    data = b"M\x01" + struct.pack("<H", 2) + struct.pack("<II", 3, 5) + body
    flag, entries = mfp.parse(data)
    assert flag == 1
    assert entries == [(None, 12, 3), (None, 16, 5)]


def test_writecheck_in_place():
    """An in-place file passes a write inside a string slot, fails one byte flipped outside it or a size change."""
    import writecheck
    old = bytes(64)
    inside, outside = bytearray(old), bytearray(old)
    inside[10] = outside[4] = 0x41
    sl = [(8, 16)]
    assert writecheck.check_file("X.BIN", old, bytes(inside), sl) == []
    assert writecheck.check_file("X.BIN", old, bytes(outside), sl)
    assert writecheck.check_file("X.BIN", old, old + b"\0", sl)
