"""Debug tool: memory card image helpers and the save checksum (tools/debug/mcd.py, save.py)."""
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "debug"))
import mcd  # noqa: E402
import save  # noqa: E402

GAME_SAVE = ROOT / "work" / "saves" / "ep01_end.mcd"


def test_blank_card_is_formatted_and_empty():
    c = mcd.blank()
    assert len(c) == mcd.SIZE and c[:2] == b"MC" and mcd.check(c) and mcd.entries(c) == []


def test_checksum_fix_roundtrip():
    blk = bytearray(range(256)) * 32
    save.fix(blk)
    assert save.checksum(blk) == (blk[save.CK_HI], blk[save.CK_HI + 1])
    blk[0x500] ^= 1
    assert save.checksum(blk) != (blk[save.CK_HI], blk[save.CK_HI + 1])


@pytest.mark.skipif(not GAME_SAVE.is_file(), reason="no game-written save in work/saves")
def test_game_save_checksum_matches_and_episode_edit_keeps_it():
    card = GAME_SAVE.read_bytes()
    off = save.block_off(card, 1)
    blk = bytearray(card[off:off + mcd.BLOCK])
    assert save.checksum(blk) == (blk[save.CK_HI], blk[save.CK_HI + 1])
    save.set_episode(blk, 12)
    save.fix(blk)
    assert "第１２話" in blk[4:68].decode("cp932") and save.checksum(blk) == (blk[save.CK_HI], blk[save.CK_HI + 1])
