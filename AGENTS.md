# Tokyo Majin Gakuen: Gehouchou (PS1, 3 discs) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `~/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/SKILL.md`; `$SKILL` = that directory, `python tools/skill.py` prints it). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py` -> `build/tmgg_en_disc{1,2,3}.cue/.bin` (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py` (tests + lint, ~1 min; the pre-commit hook runs it; `git config core.hooksPath tools/hooks` once per clone). `--full` adds the 3 slow whole-disc tests (`@pytest.mark.slow`, ~75 s): run before a release.
- Smoke:    `python -X utf8 $SKILL/scripts/emu.py build/tmgg_en_disc1.cue --out work/qa/smoke --route tools/routes/boot.txt --script tools/lua/redux_getlocl.lua --smoke`
- Warp:     `python -X utf8 $SKILL/scripts/emu.py build/tmgg_en_disc1.cue --out work/qa/warp --script tools/lua/redux_getlocl.lua --script tools/debug/warp.lua --var "SCENE='<name>'" --var "SCENES=[[<abs repo>/tools/debug/scenes.txt]]" --frames 4500 --sheet` (scenes: `tools/debug/scenes.txt`; all or a glob, with RAM check + state + proof shot: `python -X utf8 tools/debug/regen.py [glob..]`; `save` entries need `--sav` (regen passes it); ADV text advances with R1 (`--mash-key r1`); saves: `tools/debug/save.py`; notes `docs/re/debug.md`; never ask the user to play to a scene)
- Release:  `python -X utf8 tools/release.py` (xdelta per .bin + verify; never publish without the user)
- Extract:  `python -X utf8 tools/extract.py` (writes missing `script/` JSON only; `--force` drops English; notes `docs/re/extract.md`)
- Review:   `python -X utf8 tools/review_app.py [PORT]` -> http://127.0.0.1:8765 (read-only: docs/work/script/tbl browser, JP/EN tables + search, original-vs-English graphics, tour frames + vqa verdicts, UI box shots). In Orca: `orca tab create --url http://127.0.0.1:8765 --split right --json`
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original discs: `rom/*.bin/.cue` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Unpacked trees: `work/disc{1,2,3}/tree` + `layout.xml` (dumpsxiso). Emulator: `tools/pcsx/` (PCSX-Redux dev build 760, distrib.app, via `fetch_emu.py pcsx`; gitignored). BIOS `tools/bios/scph5500.bin`. Disc tools `tools/mkpsxiso/` (2.30), `tools/armips/`. Savestates: `work/states/`.
- Text: `script/` (JSON). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the plugin types (`translate-retro-game:translator`, reviewer, visual-qa, playtester, graphics), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Owner change requests: `docs/review-notes.tsv` (date, ref, request; written by the review app's "note" buttons). Ref = script id, `FILE #TIM` (gfx/*.tsv row), `tour <scene> <frame>`, `inkbox <name>` or `box <group>`. Do each, then delete its line. Notes left with Orca's browser annotations arrive in chat when sent, or unsent: `orca tab annotations --json`; images carry the ref in `alt`, script rows in `data-ref`.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- **Every PCSX-Redux run needs `--script tools/lua/redux_getlocl.lua`**: without it boot hangs on black (GetlocL emulation gap, `docs/re/emulator.md`).
- Same EXE on all discs (`SLPS_033.30/.31/.32`, identical bytes): patch it once, write it to all three.
- Japanese game: confirm = circle (`--mash-key circle`).

## Status
`docs/status.md`: done, next, open bugs. Update it at the end of every session.
