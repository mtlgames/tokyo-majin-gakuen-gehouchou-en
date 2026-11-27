# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| emulator.md | PCSX-Redux boot hang (GetlocL) and its QA shim | verified |
| formats.md | MFP (all flags) / FPK / RPK / MTP / MSCD / TIM containers | MFP, FPK verified; MTP stride verified; RPK, MSCD guessed |
| text.md | encoding, script grammar, every text site, pointer formats, overlays, free space | script grammar verified by test; tables by reading; MSCD jumps open |
| graphics.md | graphics-text survey (static TIM sweep, codex-reviewed) | see file |
| extract.md | `script/` JSON format, string kinds, noise rules, coverage gate, known gaps | verified by test |
| font.md | digraph font decision, scene inserter, ADVSYS scene index copy, buffer guesses, box sizes | spike verified in-game |
| debug.md | leftover debug menus (scene select etc.) for phase 2 | guess |

Tools: `scene.py` (scripts), `textscan.py` (SJIS census, font-filtered), `fields.py` (string fields per record),
`peek.py` (show bytes as text), `mips.py` (lui/lo16 refs, overlay base), `gfx_sweep.py` + `gfx_review.py` (graphics),
`font.py` (FPK + digraph font), `insert.py` (text -> files, marker build), `debug/shot.py` (warp + page shots).
