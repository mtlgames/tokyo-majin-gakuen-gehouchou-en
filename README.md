# Tokyo Majin Gakuen: Gehouchou English translation

Unofficial English fan translation of **Tokyo Majin Gakuen: Gehouchou** (PlayStation, 3 discs, Asmik Ace, Japan
only): the source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Screenshots

<p>
  <img src="docs/screenshots/01-dialogue.png" alt="Dialogue" width="49%">
  <img src="docs/screenshots/02-menu.png" alt="Menu" width="49%">
  <img src="docs/screenshots/03-battle.png" alt="Battle" width="49%">
  <img src="docs/screenshots/04-town-map.png" alt="Town map" width="49%">
</p>

## Translation status

| Part | Status |
|---|---|
| Story dialogue, choices, detours | Translated |
| Menus, battle, items, skills, shiki, system messages | Translated |
| Chapter cards, signs, newspaper, menus drawn as graphics | Translated (redrawn) |
| Name entry | Prompts translated; the character picker keeps the game's own kana / kanji / Latin pages |
| Staff roll | Translated |
| Voices, songs, text burned into the videos | Left in Japanese |

Known issues: see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md` | Rulings with their reasons; current progress and open bugs. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.claude/agents/` | Subagent types (translator, reviewer, visual QA, playtester) with only the tools each needs. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/tokyo-majin-gakuen-gehouchou-en
cd tokyo-majin-gakuen-gehouchou-en
# copy your Redump BIN/CUE dumps of the three discs to rom/ (names and SHA-1 in rom.sha1):
#   Tokyo Majin Gakuen - Gehouchou (Japan) (Disc 1) (You) (Genteiban).bin  671110272 bytes
#   Tokyo Majin Gakuen - Gehouchou (Japan) (Disc 2) (In) (Genteiban).bin   671110272 bytes
#   Tokyo Majin Gakuen - Gehouchou (Japan) (Disc 3) (Ja) (Genteiban).bin   663583872 bytes
python -X utf8 build.py                                # -> build/tmgg_en_disc{1,2,3}.cue/.bin
python -X utf8 tools/check.py                          # tests + text lint
python -X utf8 tools/release.py                        # gates + xdelta patches + zip in release/
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Asmik Ace's and is included only so
the translation can be checked against it. Tokyo Majin Gakuen: Gehouchou is (c) Asmik Ace and its rights holders; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
