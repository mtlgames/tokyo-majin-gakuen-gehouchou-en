# Leftover debug features (for the phase 2 debug tool)

Guess, from data only: `DATS/DEBUG/` holds four FPK glyph subsets for debug menus whose code is still to find
(EXE or an overlay; the menus draw with the normal FPK font):

| file | glyphs (sample) | likely menu |
|---|---|---|
| `SCSEL.FPK` | 選択 話 始 新 更新 組 情報 版 画面 陰 陽 | scene select by episode (話) |
| `TALKSEL.FPK` | every party name (京梧 桔梗 …), 昼 夕 夜 | talk-scene select by character and time of day |
| `SHOWSEL.FPK` | 編 第 話 節 場 選択 続 終 交換 邪 陽 | show / episode-section select |
| `DATATEST.FPK` | kana + many kanji | data test (item / skill names?) |

No file names `SCSEL`/`DEBUG` appear in the EXE or any overlay (grep, 2026-11-28): the menu code is probably
stripped and these fonts are leftovers. Phase 2 plan: build the warp ourselves (Lua: set the scene id the ADV
overlay loads from `SC_*.MFP`, found by watching the read of the scene table), not rely on a hidden menu.
