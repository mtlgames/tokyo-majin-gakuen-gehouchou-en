# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- references/graphics.md: in an Orca/no-subagent run, `codex exec -s read-only -i SHEET.. -o OUT -` (prompt on stdin) works as the read-only sheet reviewer; on Windows call it via `shutil.which("codex")` (a `.cmd` shim: bare `"codex"` gives WinError 2, and long multi-line argv prompts get mangled). Repo tool: `tools/gfx_review.py`.
- references/pipeline.md §Recon: a font-membership filter (keep only SJIS runs whose chars are all in the game's own FPK font) cuts image-noise hits in a PS1 SJIS census by ~10x; plain "has kana/kanji" still lets TIM pixels through.
- references/graphics.md §Survey: a PS1 game kept most UI-as-graphics (battle command menu, episode title cards, haiku phrases) inside an "effects" archive (EFCEAT.MFP) the survey had marked low-likelihood bulk; sweep bulk archives fully, not by sample.
- references/emulator-qa.md §Hooks: PCSX-Redux runs LuaJIT: no `//` integer division (use math.floor); a RAM write from `L.on_frame` at frame 1 of a `--state-in` run is lost (the state loads after it): write from frame >= 10.
- references/emulator-qa.md §Debug tool: a PS1 game whose mode functions loop internally ignores a write to its mode word while a mode runs; overwrite the mode the game itself just switched to (wait for the change), and overwrite a scene id in the frames between the game's own write and the file read.
