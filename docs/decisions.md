# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-11-15 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). Owner's standing answer for one-shot runs. |
| D2 | 2026-11-15 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-11-15 | Credits | stay Japanese, translate | English. |
| D4 | 2026-11-15 | Abbreviations | engine work first (default), abbreviate | Default: full names and terms; engine work (VWF, wider boxes) before shortening. |
| D5 | 2026-11-15 | Graphics text left in Japanese | none (default), list | Translate all graphics text (titles, menus, banners, cards); keep the Japanese logo only if no official English version exists. |
| D6 | 2026-11-15 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through checkpoints, report at the end. |
| D7 | 2026-11-15 | Existing saves / memory cards | use user's, none | None provided; build the debug tool as usual. |
| D9 | 2026-11-28 | Furigana reading fields (item.30, skill.44: tiny bar above a name) | blank, romanized name | Default taken (pre-approved run): blank (all `　`): tiny digraphs are unreadable and the English name needs no reading. Full-size "(reading)" lines under names (battle/status MSCD) are the translator's call per screen. |
| D11 | 2026-11-28 | Glyph lookup tables `SLPS_033.30@85C` (命生健大勇.. 25 stat kanji), `@C5528` (壱..拾, no code refs), `NAME.MFP@48A0` (道　天　地　王) | translate (code work), mark noise | Default taken (pre-approved run): kind `noise`, out of the gate. All three were markered in the marker build and no screen changed: the battle turn-order column (壱..拾弐), the unit panel's big 大 and the name-entry 四大 value still draw JP, so they come from graphics or other copies (the 85C table is only compared in a stat loop, EXE +656C). If one ever shows English-needing text, revert to `exe`/`field`. Owner can overrule. |
| D12 | 2026-11-28 | Scene `scroll` pages and `{_}` lists (32 + 18 pages: per-episode 出演 cast lists, the province list in SC_S 11/141, the 終幕之儀 epilogue in SC_S 332/333, lone `Ψ` stubs) | translate, leave as dead copies | Default taken (pre-approved run): dead copies, stay Japanese, out of the gate (`tools/groups.py` DEAD). Marker tours drew these screens from the other files (ep-10 credits and ending epilogue from EFCADV.MFP, province picker from NAME.MFP); the scene copies' markers never showed. Phase 9 `jp_left` must list them as known. Owner can overrule. |
| D10 | 2026-11-28 | Name-entry character pickers (`NAME.MFP@34-@43BB`: kana, kanji and 英数記号 grid rows) | translate to a Latin picker (engine), keep | Default taken (pre-approved run): keep them as they are; they are character sets, not lines, and the game's 英数記号 page already types Latin letters. Labels, prompts and the province list get translated. Out of the width gate (`tools/groups.py` PICKER). Owner can overrule. |
| D8 | 2026-11-15 | Publishing | agent publishes, owner publishes | Never `gh release create`, never change repo visibility; run ends at a built and verified release zip. Push to main is allowed. |
