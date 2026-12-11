# Tokyo Majin Gakuen: Gehouchou EN — playtest issue list

2026-12-11 · Playtester bot · all 33 episodes played on the current build (`build/tmgg_en_disc{1,2,3}`)

Source: 35 per-episode reports under `work/playtest/` (gitignored), ~300 raw lines, deduplicated here by likely root cause. Screenshot paths are relative to `work/playtest/`. Severity: **High** = engine/insertion bug visible in most episodes; **Med** = visible, limited scope; **Low** = script polish.

## Top 6 to fix first

| # | Issue | Sev | Seen in | Example |
|---|---|---|---|---|
| 1 | Capital **W** spacing: space before W dropped, or gap after W | High | ~25 of 33 eps | "Heh.What a fool." / "【AlluringW oman】" |
| 2 | Hero-name / item inserts padded with stray spaces | High | nearly all eps | "Hey,  Hiyu-dono ." / "Tatsu  Hiyu" |
| 3 | Address-form name token renders as **"Ta—-san"** | High | 4, 15–17, 19, 20, 22–25, 30 | "Ta—-san, Kyo-san. You came." |
| 4 | Episode-end credits: white blocks replace letters | High | every ep end | "Toshiaki K█ahara", "█rics: Shuho Imai" |
| 5 | Raw `%s` in skill level-up box | High | 1 (any level-up) | "『Overhead』 / 's Skill LV now %s!!" |
| 6 | Unit names clipped on deploy cards (~6 chars) | Med | 7, 9, 14, 16 | "Akakag", "Baiget", "Mikazu", "Kazama" |

## A. Engine / insertion bugs (systemic)

### A1. Capital W spacing (High) — FIXED 2026-12-11 (dialogue cells)
Fix: `font.cell` centred a >8-px letter (W 10 px, also @ %) over the whole cell when paired with a space; now it stays on its own side. Seen: s331 "Hey, Hiyu. We made it" (`work/qa/pt_s331t/f004200.png`). Item-name kerning ("Nyoi J izai", proportional font) not touched.
Every missing-space case in the reports is before a capital **W** (What/We/Why/Well/Where/Who/Wait): `.` `?` `!` `!!` `?!` `...` `,` and closing quote all lose the following space. Same glyph also gets a gap *after* it in plates. Points at the W glyph width or a space+W digraph, not at the script.
- Space lost: "Heh.What a fool." (tmgg-play1/0061.sheet1), "Hiyu!!We're goin'" (ep03/0032.digest1), "Swordsman,What is your name?" (ep08/0031.digest3), "not that Wild Beast" (ep08/0006.digest2), "Lu Shang-TaigongWang" (ep25/0026), "Woman in aWhite Kimono" (ep02c/0003.sheet2), credits "City of Wind andWater" (ep02c/0005.sheet7), "You heard him, "Seimei."We can't" (ep25/0005).
- Gap after W: "【AlluringW oman】" (ep03/0020, ep14/0004), "Tales of W onder" (ep03/0029.digest1), "the trueW ay." (ep12b/0016.digest1), "【Comely W oman】" (ep27c/0010, current build), "Bold/Teahouse/Strong/Midian/Hoarse/Voluptuous/Sharp-Eyed W oman" (eps 5, 9, 15, 23, 24, 25).
- Same kerning class in item names (proportional font): "Nyoi J izai" (ep25/0019), "Yasakan i  Jewe l" (ep29/0014).

### A2. Name / item insert padding (High) — PARTLY FIXED 2026-12-11
Fixed: space *before* a name (odd text run ending in a space: last two letters + space now share one cell, `font.pairs`). Seen: "Hey, Hiyu." single space. Space *after*: odd address-form endings (-dono -sama -chan -sensei) end in one 3-letter cell (`page(tail=True)`, keys "tail" = `font.fit`); seen "Hiyuu-dono." (`work/qa/dono4`). "[ Broadsheet": VWF rare letters step 8 px; opening brackets now sit right in their 8 px, others centred (`font.prop_glyph`), not seen in game. Left: "Tatsuto  Hiyuu" (the space between two names is one 16-px cell; dropping it leaves 1-3 px = "TatsutoHiyuu"; needs a narrow space in the ADV renderer), "『Palm Hakkei 』" (odd digraph skill name padded) — FIXED 2026-12-11: the name is STAT_SCR.MFP's MSCD copy (traced in RAM, tmgg-play1/0116 state); odd STAT_SCR skill names (JP = a WAZA_IN name) end in a 3-letter cell (`insert` rot "tail"), not seen in game. "Tatsuto  Hiyuu" stays: the only full-name form is CN2@48A `{pn} {pm}`, and a narrower gap needs a leading-space kana glyph set + a runtime copy patch (as NAME_ROT, D37).
New finding (not playtest): 430 of 605 skill names read differently in the skill list (skill.22), status popups (stat_scr.mscd) and battle (battle.mscd), e.g. 掌底・発勁 "Palm Heel: Hakkei" / "Palm Hakkei" / "Palm Blast". Needs a translator pass on one short form per skill that fits the smallest field. FIXED 2026-12-12 (D48): one name per skill everywhere (prequel names where they match); battle / formation copies grow.
Inserted hero name, nickname and item names keep fixed-width padding: double space before, space before punctuation after.
- "Hee hee,  Hi-chan , then." (tmgg-play1/0027.sheet1), "You said your name was  Hiyu, right?" (tmgg-play1/0048), "Hiyu-dono ," / "Hiyu-dono ?" / "Hiyu-dono ." (eps 3, 5, 7–10, 12, 13, 16, 23–25, 27, 29), "Hiyu-sama —" (ep10/0009.digest2), "Tatsu  Hiyu" (eps 7, 9, 12, 14–16, 23, 25, 27).
- Items: "『Palm Hakkei 』 skill mastered!!" (tmgg-play1/0116), "[ Broadsheet No. 1]" (ep02, ep13b/0004, ep15/0019, ep19d/0013, ep25/0038).
- Note: status.md D29 rules `【Kikyo 】` *plate* padding a non-bug; these are dialogue-body inserts, a different case.

### A3. "Ta—-san" address form (High) — FIXED 2026-12-11 (not seen in game)
`{pn1}`/`{pm1}` (first character of the name) forms now use the whole name (D43): Oyou says "Tatsu-san". 41 pages rewrapped; 3 new 1-line continuation pages (Oyou "Kyo-san.", Hyou "that." / "roof.").
The short address form of the hero's name (glossary: Tatsuto-san) prints "Ta" + a dash glyph + "-san". Looks like a token that writes 2 letters then a placeholder. Eps 4, 15, 16, 17, 19, 20, 22, 23, 24, 25, 30.
- "Ta—-san, Kyo-san. You came." (ep04/0010.digest3), "Ta—-san'll leave you behind." (ep20/0001.sheet1), "If it isn't Ta—-san and Kudou." (ep24/0004.digest2), "You keep away too—  Ta—-san." (ep30/0008.digest2).

### A4. Episode-end credits glyphs (High) — FIXED 2026-12-11 (D44)
Cause: the credits (EFCADV) draw from ALL_ITEM.FPK + the scene subset; insert gave a pack a string's digraphs only when the pack held all its JP glyphs. Now ALL_ITEM gets every EFCADV digraph (`insert.PACK_ALSO`; 1767 -> 1840 glyphs, +12 vs before). Seen: ep10 credits "Golden-Haired", "Lyrics" (`work/qa/cred10b`). Smoke + eq_detail/shop_sell/b000_endturn/hub ok.
**Overlap fixed (D44):** EFCADV draws in the proportional font (`"vwfp"`), lines placed by px, none reach the photos. Rare letters share a 16-px cell starting on an even byte (odd offset drew white: "Arts █sion", "Production █ublicity"). Text unchanged. Seen clean: `work/qa/cred10h` (ep10), `work/qa/roll5` (staff roll).
White filled block replaces a letter pair in the cast/staff roll, every episode end. status.md lists staff-roll glyph source as still open (Phase 7).
- "Toshiaki K█ahara" (Kuwahara), "█rics: Shuho Imai" (Lyrics), "Golden█aired Young Man" (ep10/0037), "Shout! Desig█orks" (ep02c/0005.sheet9), "Ran ou" (ep21f/0030).
- Also clipped under the photo: "F▒▒▒gn Language Coach", "asunaga Minamishi" (ep02c/0005.sheet7–8).

### A5. Raw `%s` in skill level-up (High) — FIXED 2026-12-11 (not seen in game)
The `%s` was paired into a digraph glyph so sprintf never saw it; now raw bytes `[25][73]`, text "Skill LV up to %s!!" (OV_SLG@244).
"『Overhead』 / 's Skill LV now %s!!" (tmgg-play1/0210). Format arg not substituted, and line 2 starts with a dangling "'s".

### A6. Japanese left in battle UI (Med, verify) — FIXED 2026-12-11
壱..拾 are 7x7 sprites in `DAT/TIM/SIM_PACK.TIM` image 0 (x 0-34, y 124-137): redrawn as pixel digits 1-10 (`gfx_menus.sim_pack`). Arts cards read "1" / "2" (`work/qa/a6t`). 大 is the unit/target icon, not text; the HUD 四大 sprites stay kanji (owner, D34).
壱 / 弐 on the terrain panel next to "Road 3AP" and as Arts card headers (tmgg-play1/0073, 0078; ep11/0051). "大" badge probably a range icon. Check whether these plates were meant to be redrawn.

## B. Layout and clipping

### B1. Deploy-card unit names cut at ~6 letters (Med) — FIXED 2026-12-11 (most)
Name fields (EQUIP2 4/6-byte fields, EXE name table SLPS@D3E74/D403C-D411C) were truncated to 2 letters a cell. New per-string `"fit": N` packs the full name into N cells of 2-3 letters (`font.fit`, squeezed 3-letter cells). 39 names. Seen: formation grid `hensei_party` (Momokage, Akakage, Kurokage, Baigetsu, Katsuno, Mifuyu), status header "Houraiji Kyougo" (`eq_kyogo`). Still cut (over 3 letters a cell): Kazamatsuri, Montenmaru (3 cells); Tatsuto, Baigetsu, Katsuno, Okitsugu, Momokage, Kurokage, Akakage in the 2-cell fields (EXE table / EQUIP2 4-byte). Battle deploy card itself not re-seen.
2026-12-12 (D49): gift-message names (EXE table 0x800D541C) moved and whole; talk-menu names fit 3 (Mikuriya .. Juurouta); left: Kazamatsuri / Montenmaru / Kyoushirou (3-cell boxes), status-header given names (EQUIP2 4-byte).
"Momoka" "Akakag" "Kuroka" (ep07b/0010), "18 Baiget" (ep09/0038), "Kazama" (ep14/0060), "Tats", "Mikazu" (ep16/0012).

### B2. Name-entry / birthday screens (Med) — FIXED 2026-12-11 (D46)
Full province names in squeezed cells (only Shimotsuke stays "Shimot."), 出身地 box widened (Origin Kouzuke), birthday box shows "Born Earth", tabs Kanji / Sign, 四大 picker "Way Heaven Earth King". Seen `work/qa/provT`, `provV`.
Province picker 4th column cut by scroll bar ("Rikuze", "Shimos", "Shinan") and "Origin Musa" (tmgg-play1/0033); "Born Wa" clipped, "Elem" tab (tmgg-play1/0038, ep14/0017); "Kanj" tab (ep14/0005).

### B3. Vertical location captions show fragments (Med, partly by design) — NOT A BUG 2026-12-11
The fragments are the caption's fade-out frames: the same runs show the whole caption first ("Mount Fuji—Mountainside" ep31/0001, "A Room in Vlad's Mansion" ep10/0026). "Inside Osaka / Castle" is two columns ({r}, SC_S/13/0/69).
Turned captions are by design (D28), but several show only a clipped tail at the right edge: "rance", "ansion" (ep10/0010, 0014), "nside" (ep31/0001), "a.m." (ep32/0001, ep33), "0 a.m." (ep08/0002.digest3), "nce" (ep30/0020). ep10/0026: "ansion" stays on screen after the battle. Dialogue also runs into a caption: "…out here." touches "Edge of Naitou-Shinjuku" (tmgg-play1/0378.sheet3). "Inside Osaka" looks truncated (tmgg-play1/0218).

### B4. Fonts and overlaps (Low) — PARTLY FIXED 2026-12-11
Fixed: 設定 "Settings" (13 pt in 2 cells) -> "Setup" at 17 pt (`gfx_menus.MENU_CELLS`); odd speaker plates no longer pad before 】 (D47). As designed / same as JP: prize names use the item VWF font (D40); the 2bpp font has no outline (JP kanji are white on the same portrait); the long plates fit the 18-cell line (touch, don't clip); the page-wait cases were the old dash glyphs (fixed in C/D).
"Settings" smaller than the other pre-battle menu items (tmgg-play1/0064); prize "Tsukuyomi Orb" in a smaller font (ep02c/0001); prize name unreadable over a bright portrait (ep15/0040); text touching the page-wait icon (tmgg-play1/0059, 0060); long plates touch the box edge: "【Arson and Theft Patrol Constable】" (ep11d/0047), "【Navy Magistrate Rintarou Katsu】" (ep12b/0013), "[Finance Magistrate Saemon Kuramae ]" (ep24/0029).

## C. Names and glossary

### C1. Hero name forms (Med, decision) — FIXED 2026-12-11 (D45: default "Hiyuu Tatsuto")
Default name prints as "Hiyu" / "Tatsu" (glossary: Hiyuu Tatsuto), sometimes reversed "Hiyu  Tatsu" (ep11d/0008, ep21f/0004). Likely the 5-letter name-entry limit (D38). Decide the intended default and order.

### C2. Names that disagree with dialogue/glossary (Med) — DONE 2026-12-11
Fixed: card 荻原屋 -> "Hagiwaraya" (`gfx_cards.py`); 妖艶な女の声 one plate "Alluring Woman's Voice"; yokai -> youkai everywhere (`work/tl/rn_ce.map.tsv`, rename.py). Ruled out: "Kyougoku" is the turned caption "Ryougoku—9 a.m." misread; the title card is spelled "BODHI-SATTVA" (double-T serifs); "Shiki Rasha" / "Broadsheet 12" are the D23 short forms of 14-letter item fields.
- Battle card "Ogiwaraya" vs dialogue "Hagiwaraya" (ep04/0036).
- Caption "Kyougoku—9 a.m." vs dialogue "Ryougoku" (ep09/0000).
- Title card "Episode 7 BODHI-SATTIVA EYE" vs dialogue "Bodhisattva Eye" (ep20/0002.sheet1).
- Prize "Shiki Rasha" vs guide "Shikigami Rasha" (ep08/0039).
- Same speaker "Bewitching Woman's Voice" then "Alluring Woman's Voice" (ep14/0004.digest2).
- "Half-Yokai Fox" vs "half-youkai" (ep25/0004).
- Item title "Broadsheet 12" vs body "[ Broadsheet No. 12]" (all broadsheets).

### C3. Wrong name in a line (Low–Med, check JP) — DONE 2026-12-11
Fixed: Kudou "Don't forget my name, you two— / Houraiji, {pm}." Ruled out: Yuukei's line is JP `{pr03}` (addresses the hero); Honoka / 清楚な少女 plates alternate in the JP (SC_S/101); plate-over-portrait = addressee (E).
- Yuukei, scolding Kyougo, says "Hey, Hiyu-dono ." (ep09/0004.digest1).
- Kudou's parting line "Don't forget my name. / Houraiji, Hiyu." reads as if he names himself (tmgg-play1/0217).
- Plate "Kyougo" over Yuukei's portrait for a goodbye to Yuukei (ep03/0016).
- Same girl as "[Honoka]" then "[Demure Girl ]" (ep10/0006).

## D. Script wording (translator batch, Low) — DONE 2026-12-11
`work/tl/rv_ce` (463 units, 701 with copies) + `rv_ce2`: "—." / "—," -> "—" everywhere; choices "Don't give your name", "Pick up his things" (232), question "holds to his beliefs?"; "all these orbs", 4-dot ellipses, "Metal Oni...", secret agents / big-lug monk / vessel-dragon lines rewritten, "You were taking your time getting back.", "Je n'ai pas", rumors/color/realize, Kyougo's echo 'Your "lord"?'. Font: `"` drew as one blob (read as ' : the "mixed quotes"), now two ticks; the em dash (7 px) read as a hyphen ("wilds-with", "--!!"): now a full 8-px stroke that joins across cells. Ruled out: "Don't know Great Cosmos Squad" (32-letter choice box, glossary term); "Wh... What?!" is the JP stutter; "Sim!!" is Ryuu's Cantonese 閃; "mountain-ki oni" (adjective) vs "the mountain ki" (noun) is correct; "win.."/"Ah.." are "..." in monospace cells.

- Choice pairs: "Give your name" / "Don't give my name" (ep14/0045, ep15/0042); question "holds to his convictions?" vs choice "holds to his beliefs" (ep14/0054); "Pick up her things" when an old man dropped them (ep23/0068); "Don't know Great Cosmos Squad" missing article (ep07/0009).
- Dash + punctuation: "—." "—," (eps 11, 20–23, 29, 30), e.g. "Someday that wish will come true—."; hyphen as dash "in the wilds-with that cannon" (ep23/0038); "--!!" (ep06/0027, ep23/0052); "Tokugawa-That's a story" (ep09/0025).
- Typos/grammar: "all this orbs" (ep10/0001), "win.." (ep24/0007), "Ah.." (ep10/0009), "Ho ho ho...." (ep30/0004), "the shogunate secret agents" (ep12b/0014), "You Were Taking Your Time Returning." (ep25/0042), duplicated "Wh... What?!" (ep08/0001).
- Unclear lines: "a monk who was nothing but big" (ep04/0025), "Power its receptacle could not hold likely ran wild as the evil dragon." (ep32/0032).
- Mixed quote marks in one explanation (ep09/0010, ep23/0066); "mountain-ki oni" vs "mountain ki" (ep14/0048); "lord" echoed as "Master" (tmgg-play1/0119); British "rumours" (ep08/0032).
- French without accents / "Mon n'ai pas le choix" (should be Je) (ep11d/0019); "Sim!!" (ep13b/0008, check intent).

## E. Checked and ruled out

- **Ep14 ends on a black screen** with no save prompt: same on the original Japanese disc (ep14_jp). Not the patch.
- **Corrupted portraits, "Kudo"/"Kikyo"/"Kyogo" short names, thin font, "Kr Qub" garble, Ep19/Ep27 freezes** (ep11b, ep19b, ep19c, ep20b, ep27b): all from stale 11/30 warp states. Re-run on regenerated states: clean (ep19d, ep27c).
- Speaker plate over another character's portrait (ep20/0006, ep20c/0011): game shows the addressee; by design.
- Mid-sentence page splits (tmgg-play1/0030, 0054, 0055; ep02 intro): known orphan pages, tracked in polish.md.
- Icon-only Yes/No choice (ep03/0013): original design.

## F. Not covered

- Ep12 Pisel battle and Ep13 first battle skipped (cheat failed / deploy screen took no input from a warp start; neither confirmed as a game bug).
- Ep21, Ep31 took off-guide routes; Ep26 skipped scenes (warp starts lack story flags). Yin route, Chris (Ep23) and Aoi (Ep31) routes not played.
- Dialogue was sampled (text-box crops), not read line by line, in most episodes. Battle menus only partly checked.
- Battle-win cheat untested on scripted-loss / survive-N-turns / escort battles.
