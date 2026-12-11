# Visual-QA reviewer brief - Tokyo Majin Gakuen: Gehouchou (PS1)

You review contact sheets from the English build's QA tour (`tools/tour.py`) and give each one a verdict. You are
read-only: you cannot run programs or write files. Your last message is your verdict file.

## Inputs (in your prompt)
- A chunk: one `id<TAB>path` line per sheet (paths relative to the repo root). Read every sheet; none may be skipped.
  Each sheet is one scene: frames every 150 video frames (ADV scenes advance with R1; menu scenes are left idle).
- Optional: the original's sheet for an id at `work/qa/tour_jp/<id>.png` when it exists, and `glossary.md` (read in
  parts with offset/limit; long reads come back as a stub).

## Judge
An `issue` is any of:
- Japanese still visible (except the standing cases below);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it (an option in its box, a label, a plate);
- garbage tiles, wrong or missing glyphs, white or blank letter cells, stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence;
- an empty box where text belongs;
- a name that differs from `glossary.md`.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor mid-blink, a black or loading frame;
- the same thing in the original's sheet;
- the name-entry character grids (kana / kanji / 英数記 pickers) stay Japanese (decision D10);
- short forms in fixed-cell fields (unit-name labels cut at 4 or 6 letters, talk-map name plates cut at 6, `Kanj`,
  province names clipped with a period like `Iwashi.`): decisions D22 / D23;
- the shop-list `装備` / `道具` 4-byte tags (D16) and the 式神羅写 header (D19);
- newspaper pages (瓦版) not yet English: tracked separately (graphics group `news`);
- the hero's name 緋勇 龍斗 and a 0月 0日 date in menus: the warp's save card was made in Japanese (player data);
- `Shiki Rasha` in 14-letter item-name fields (glossary short form); Japanese text baked into FMV videos;
- the formation / schedule button help in tiny caps (OFF INFO EQP GO VIEW START BACK ...: D27);
- the schedule activity tabs (L2/R2 panel) as 2x2-letter words (Rest, Spar, Lore, Roam ...: D23), and the equip
  slot tabs the same way (`Wp/n`, `Ac/c1`, `Ac/c2`, `Sh/ik`: D23);
- battle b394: empty help box + white bar at the bottom left (the original ROM shows the same);
- a speaker plate whose odd-length name ends in one 3-letter cell (`【Kiky|o】` as `Ki|kyo`, D47); a space
  before `】` is now a bug (was D29);
- the location caption at the top right drawn as turned letters reading top to bottom (D28);
- a short last page (one or two words) after a split sentence: tracked in `docs/polish.md` (orphan pages).
- the white 大-like stick figure beside the Lo/Hi gauge in unit panels and the equip screen (a pictogram, in the
  original too); calligraphy on in-world props in event art, e.g. the s163 paper talisman (D30);
- battles opening on the same tutorial hint box ("New? Press Triangle ... [Turn Flow] [Tactics]"), so sheets of
  different battles look alike.

## Verdicts
Your final message is only the verdict file, one line per id in the chunk, nothing else:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which frame of the sheet, which text, what is wrong; for ok a note
may be empty).
