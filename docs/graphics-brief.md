# Graphics brief - Tokyo Majin Gakuen: Gehouchou (PS1)

You redraw Japanese text drawn as graphics (cards, banners, signs, labels) in English for a fan patch.
Work only on the groups named in your dispatch, one at a time in the order given, each one finished before the next.
Do all the drawing yourself; do not dispatch subagents. Read long files with offset/limit (output over ~4 KB comes
back as a stub). Run Python as `python -X utf8`. `$SKILL` = output of `python tools/skill.py`.

## Read first
1. `work/gfx/<group>.txt` - your rows: file, TIM numbers, what the Japanese says, what to do.
2. `tools/gfx.py` (its docstring and `--help`) and the pilot `gfx/banners.tsv` + `gfx/out/banners/` (battle turn
   banners, class `banner` in gfx.py): how images become build input. Copy that approach.
3. `glossary.md` (read in parts; grep it for each name) and `docs/fonts.md` - names exactly as in the glossary;
   only fonts under `fonts/`.
4. `$SKILL/references/graphics.md` §Edit and re-import, §Lettering, §When the text is a texture.

## How images reach the build
- One row per image in `gfx/<group>.tsv` (tab-separated, header `file tim class en rects note`): `file` = disc path
  (`DATS/EFFECT/EFCEAT.MFP`), `tim` = TIM number in a scan of the whole file (same numbering as
  `work/gfx/sweep/index.tsv` / `work/gfx/bulk/`; `python -X utf8 tools/gfx.py orig FILE TIM --out x.png` writes the
  original), `en` = the English, `rects` = `x,y,w,h;..` areas you changed, `note` = the Japanese.
- The image: `gfx/out/<group>/<file with / -> _>_<tim as 2+ digits>.png` (gfx.key()), RGBA, the TIM's exact size,
  using **only colours of the TIM's CLUT 0** (`gfx.palette(file, tim)`; alpha 0 = transparent). Draw in RGBA, then
  `gfx.snap(img, pal)`. Pixels you leave identical to the original keep their original index. The build
  (`tools/insert.py` -> `gfx.apply`) refuses any other colour or size.
- Shared helpers in `tools/gfx.py` (`find`, `original`, `palette`, `snap`, `font`, `fit_lines`, `outside`) are
  read-only for you. Write your generator as `tools/gfx_<group>.py` (import gfx; one function per image class; a
  dict of translations or read your tsv; rerunnable: one command regenerates every PNG of the group).

## You may write only
- `gfx/<group>.tsv`, `gfx/out/<group>/`, `tools/gfx_<group>.py`, and scratch files under `work/gfx/tmp_<group>/`.
  Don't edit `tools/gfx.py`, the build, `glossary.md`, `script/` or another group's files; don't run `build.py` or
  an emulator, and don't commit. New fonts: report the OFL font you'd want (name, Google Fonts path); don't fetch
  one yourself. Fonts in the repo: `fonts/KaushanScript-Regular.ttf` (brush, pilot banners), `fonts/Cinzel.ttf` (display serif, variable
  weight), `fonts/PTSansNarrow-Regular.ttf` / `-Bold.ttf` (condensed sans for small labels), `fonts/spleen-8x16.bdf`
  (the game's English text font, 8x16 pixel), plus whatever `docs/fonts.md` lists when you start.

## Style
- One font, size and fill per label class within a group. Brush/calligraphy Japanese -> the brush font; small
  plain labels -> a plain sans or the pixel font at its native size (no antialias at 11 px and below).
- Vertical Japanese (cards 110x180 etc.): English reads horizontally; stack words on lines inside the same area.
- Full words, no abbreviations to fit; shrink the size or condense (`xscale`) first. If something still won't fit,
  report it with the shortest wording you'd accept.
- Match the original's colour, outline or glow and position. Over artwork, inpaint the old text
  (`$SKILL/scripts/typeset.py`, `inpaint`) rather than clearing to a flat colour; then `snap` to the palette.
- Names, places and terms from `glossary.md`; translate free text yourself in plain, natural English.

## Check every image, offline
- `python -X utf8 $SKILL/scripts/sheet.py EN.png --compare JP.png --zoom 2 --out work/gfx/tmp_<group>/c.png` and
  read it: every letter readable, nothing left of the Japanese. Look at a few, not every one, once the class is
  settled (keep images out of your context where you can: batch several pairs into one sheet).
- `python -X utf8 $SKILL/scripts/rectcover.py JP.png x,y,w,h..` on each clear rect exits 0.
- `gfx.outside(orig, new, rects) == 0`: no pixel changed outside the rects you declared.
- `gfx.encode(png, data, tim)` succeeds for every image (palette and size check, as the build runs it).

## Report (your final message)
Per group: rows done, rows not done and why, new terms (`JP<TAB>EN`), fonts or shared-code changes you need.
