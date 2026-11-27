# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- references/graphics.md: in an Orca/no-subagent run, `codex exec -s read-only -i SHEET.. -o OUT -` (prompt on stdin) works as the read-only sheet reviewer; on Windows call it via `shutil.which("codex")` (a `.cmd` shim: bare `"codex"` gives WinError 2, and long multi-line argv prompts get mangled). Repo tool: `tools/gfx_review.py`.
- references/pipeline.md §Recon: a font-membership filter (keep only SJIS runs whose chars are all in the game's own FPK font) cuts image-noise hits in a PS1 SJIS census by ~10x; plain "has kana/kanji" still lets TIM pixels through.
- references/graphics.md §Survey: a PS1 game kept most UI-as-graphics (battle command menu, episode title cards, haiku phrases) inside an "effects" archive (EFCEAT.MFP) the survey had marked low-likelihood bulk; sweep bulk archives fully, not by sample.
- references/emulator-qa.md §Hooks: PCSX-Redux runs LuaJIT: no `//` integer division (use math.floor); a RAM write from `L.on_frame` at frame 1 of a `--state-in` run is lost (the state loads after it): write from frame >= 10.
- references/emulator-qa.md §Debug tool: a PS1 game whose mode functions loop internally ignores a write to its mode word while a mode runs; overwrite the mode the game itself just switched to (wait for the change), and overwrite a scene id in the frames between the game's own write and the file read.
- references/emulator-qa.md §Hooks (PCSX): `L.shot(name)` keeps a name without .png as-is (no PNG comes out): always pass `x.png`. `tostring(PCSX.GPU.takeScreenShot().data)` gives the raw framebuffer bytes: sampling them for any byte > 48 is a cheap "screen not black yet" wait, better than a fixed frame count for fade-ins.
- references/emulator-qa.md §Debug tool: a warp's "wait for a visible picture" step must fail when it times out, not fall through to the shot: one gave a green check on a scene that stays black.
- references/emulator-qa.md §Debug tool: on a multi-disc PS1 game a loaded save asks for the disc its episode needs (here ep 15-27 disc 2, 28-33 disc 3) and stays in the load mode: put a disc=N on such scene-list entries. Disc 3's title menu also differed (New Game route landed in Load).
- scripts/tbl.py: `{`, `}`, `[`, `]` in a table's values clash with its token syntax (`{ctrl}`, `[XX]`): a generated SJIS/ASCII table must leave them out so they decode as `[7B]` etc. cp932 NEC duplicates (`87 92` = ∫, re-encodes to `81 E7`) must be left out too or the roundtrip breaks.
- references/pipeline.md §Extract: a run-seeded string finder must accept any decodable SJIS pair when growing forward, not only table entries: a NEC-duplicate char stopped a string at length 0 and the coverage test caught it.
