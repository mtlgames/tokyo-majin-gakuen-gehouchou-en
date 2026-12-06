# Guide brief (player guide, D35)

You translate pages of a Japanese fan guide to the PS1 game into English Markdown for the patch's players. This is
NOT script work: no TSV batches, no window limits, no `batches.py`; ignore docs/translator-brief.md's loop.

## Inputs
- Your pages: `work/guide/txt/<name>.txt` (plain text from the HTML; tables are ` | ` rows; ┣ ┃ ┗ ━ draw the choice
  tree). Original HTML, if a table is unclear: `work/guide/src/<name>.html`.
- Names: the guide must use the patch's own words so players can match what they see.
  1. `glossary.md` (characters, places, items, terms, romanisation and honorific rulings) — binding.
  2. `work/guide/terms.tsv` (`jp<TAB>en | en2`): every short in-game string (items, weapons, armour, shikigami,
     skills, places, episode titles). Grep it: `grep -P "^天津甕星之玉\t" work/guide/terms.tsv`. Several English forms:
     pick the one that fits (an item name, not a caption).
  3. `gfx/episodes.tsv` (episode titles: `Episode 1: Bonds`), `script/` (`grep -rl` a phrase to see how a line was
     translated).
  4. Not found anywhere: translate it yourself (Hepburn with long vowels written out, D33: Kyouichi, Ryuu) and add
     a line `NEW TERM: jp = en (file)` to your report.
- Emotion inputs (感情入力) use the game's orb labels (gfx/menus.tsv ADVSYS 7-14): 愛 Love, 喜 Joy, 友 Pal,
  同 Pity, 悲 Sad, 冷 Cold, 怒 Anger, 悩 Worry. Yes/No answers 肯定 / 否定 = "Yes" / "No".

## Output
- One Markdown file per source page at the path your dispatch gives. Start with `# <title>` (episode files:
  `# Episode N (Yang) / Episode M (Yin): <English title>`; the Evil chapter: `# Episode N (Evil): <title>`).
- Translate everything the page says, in order, nothing added or dropped: choices, conditions, rewards
  (報奨品 "Rewards", with the 戟 turn ranges as "turns 1-5"), recruit conditions, affection (好感度 "affection").
  Keep the author's notes and uncertainty ("unconfirmed", "?").
- Choice trees -> nested Markdown lists (indent 2 spaces per level); `→` stays. Section markers ■ □ -> `##` / `###`
  headings. Tables -> Markdown tables. Japanese-only formatting (colour legends that no longer apply) -> a short note.
- Plain, clear English for players; Edo-period words as the glossary has them. Western name order (glossary).
- Keep Japanese only where the player must match on-screen kana/kanji that the patch leaves Japanese (rare; say so).
- Leave out the site's own chrome (navigation, "contributions welcome", counters), not the content.

## Report (your final message, short)
Files written; NEW TERM lines; anything you could not read or were unsure of (file + line).
