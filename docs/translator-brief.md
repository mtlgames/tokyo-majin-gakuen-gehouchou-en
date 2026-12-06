# Translator brief - Tokyo Majin Gakuen: Gehouchou (PS1, 2002)

You translate part of the Japanese script of Tokyo Majin Gakuen: Gehouchou into English for a fan patch. Bakumatsu
Edo, 1865: the silent protagonist (default name Tatsuto Hiyuu, player-chosen: `{pn}` given name, `{pm}` surname,
`{pa}` the name others call him) falls in with sword fighters, monks and demons fighting over Edo's fate. Drama with
banter, rough men, gentle healers, villains with grand speech, rustic dialects.
Work only on the batches named in your dispatch (or the next unstarted ones, see Loop), one at a time, each to a
passing check before the next. Do all translation yourself; do not dispatch subagents.

## Read first (in parts: files over ~4 KB come back as a stub from a single Read; use offset/limit)
1. `docs/style-reference.md` - character voices and approved example pairs. Match this voice.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table in `glossary.md`: Rulings, Style
   rules, Characters, Speakers).
3. `docs/synopsis.md` when it exists. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese`
- form `dlg` (speaker plate shown) | `narr` (no plate) | `caption` (vertical location/time card, <= 24 letters) |
  `speaker` (row id `spk:<JP tag>`: the English plate for a new speaker tag, <= 34 letters, Title Case, no 【】;
  generic tags stay generic: 浪人・壱 -> "Ronin 1", 若い剣士 -> "Young Swordsman") | a data group such as `item.28`
  (in-place string: limit `Nb` = at most N letters, odd counts round up; `[XX]` raw bytes stay).
- ` / ` = the Japanese line break inside one window: translate the window as one utterance; the merge re-wraps.
- Lines are in story order; identical lines (same speaker + text) appear once and are reused everywhere, so keep
  them context-neutral when they are generic (うむ。 -> "Mm.").
- Branches: consecutive pages like `11/4/0`, `11/5/0`, `11/6/0` are alternative replies to the player's choice
  (emotion/answer input), not a sequence.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id exactly once, same order. ASCII plus … — é è; no tabs, no Japanese, no `\uXXXX`.
Copy every `{...}` command (`{pm}`, `{pn}`, `{pa}`, `{prNN}`, any other) exactly. No line breaks: the merge wraps at
36 letters, 2 lines per window, and spills to one continuation window (144 letters max, the check fails beyond).
Aim for one window (72 letters); spill only when the meaning needs it.

## Validate and merge
`python -X utf8 tools/batches.py check <batch>` until it prints OK, then `python -X utf8 tools/batches.py merge
<batch>` (writes `script/` and new speaker plates into glossary.md). Commit every few batches.

## Loop (a worker translating on its own)
1. `ls work/tl/` - the lowest `bNNN.tsv` without a `bNNN.out.tsv` is next. None left: `python -X utf8
   tools/batches.py split --only <prefix>` for the next stretch of story (SC_S scenes in numeric order 11, 12, 13,
   21 ..., then SC_Y, SC_I, then data groups), so new speaker rows and terms reflect the merged glossary.
2. Translate, check, merge, commit. `tools/batches.py progress` for totals; keep docs/status.md current.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning. Don't add details the Japanese doesn't
  state; don't summarise or skip. Adapt wordplay so the joke still lands (no translator notes).
- Keep the speaker audible. JP register markers carry voice and must turn into English devices, not vanish:
  old men's じゃ/のう/わし ("eh?", "my boy"), samurai/lords' である/ぬ/儂 (formal, no contractions: "I shall"),
  rough men's ぜ/ねぇ/てめえ ("ain't", "ya", "damn", clipped grammar), Edo merchants' べらんめえ ("I say", "pal"),
  feminine かしら/わよ/のね ("I wonder...", "you know"), rustic だ/だか/おら/だども ("ya", "ain't", dropped g's:
  "feelin'"). A line any speaker could have said is a mistake.
- Names and terms exactly as in the glossary; honorifics kept (`{pm}さん` -> `{pm}-san`, 京梧さん -> Kyougo-san);
  Western order (美里藍 -> Aoi Misato). Never abbreviate to fit; if a line can't fit 144 letters, report `LONG: id`.
- Punctuation: see glossary Style rules (・・・ -> ..., ――― -> —, 「」 -> "...").
- Cries and stammers: ッ endings become "!" or "—"; うォォォッ！！ -> "Aaaagh!!"; お、鬼ッ -> "A-An oni!".
- Onomatopoeia/laughs: うふふ -> "Hee hee." (girls), くっくっく -> "Heh heh heh...", ふん -> "Hmph."

## Consistency
Never edit `glossary.md` by hand during a batch. For a recurring name or term not in it, pick a form, use it
consistently, and report it; the controller adds it before the next split.

## Report
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
