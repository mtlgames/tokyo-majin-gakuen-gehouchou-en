"""D38: kana glyphs drawn as romaji (player names)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import font  # noqa: E402


def test_kana_romaji():
    k = font.kana_romaji()
    assert len(k) == 169 and min(k) == 0x829F and max(k) == 0x8396  # card routine's kana range
    assert k[0x82A9] == "ka" and k[0x834A] == "Ka" and k[0x82B5] == "shi" and k[0x82F1] == "n"


def test_romaji_glyphs():
    assert font.romaji("Hi") == font.digraph("H", "i")
    assert font.romaji("Hi", rot=True) == font.digraph_rot("H", "i")
    assert font.romaji("n") == font.digraph("n", " ")
    g = font.romaji("tsu")  # three letters squeezed into the cell
    assert len(g) == 64 and g != font.romaji("ts")
