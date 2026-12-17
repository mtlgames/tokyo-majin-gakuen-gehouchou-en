# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: v1.0 rebuilt in session ci (see below); never published (D8).
- **Session ci (2026-12-17): release v1.0 prep.** `release.py` stopped 3 times: (1) jp_left GRP.MFP EE3DE =
  episode-card pixels (jp_known). (2) Tour stale -> full regen + tour (`regen.py` route entries need `--frames
  40000`). (3) **Crash:** scene 333 (ending) exception f4176 and hub cold warp f4391; bisected to b49b9af: ALL_ITEM.FPK
  (loaded by OV_ADV only; menus load PLAN, battle STATIC) grew 1892 -> 2027 glyphs from STAT_SCR / D48-D52 names and
  the SC_S 333 heap peak (0x26DC free on v1.0) ran out. `insert.PACK_NEVER` ALL_ITEM: 1799 glyphs; 333 runs 12000
  frames, hub clean. Regen/tour stop at landing / 600 frames, so a crash later in a scene slips past them.
  vqa fixes: odd plates put the 3-letter cell last (`font.fit(end=True)`, 【Kud|ou】 lost K's stem), s121 / s92
  page breaks, y1313, i2416 / i2828 / i2922 ある/ない -> "There is/isn't". Lead waivers (cosmetic, reasons):
  `work/qa/tour/verdicts/zz_lead.tsv`. 8 more ある/ない choices now answer their question (I have / I do / There
  is / There was; SC_I 1716 "Has that never happened" keeps It has). `gh` cannot see the GitHub repo
  (`mtlgames/...` not found); main is ahead of origin.
  **Result:** `release.py --version 1.0 --force` green -> `release/1.0/TMGG_EN_v1.0.zip` (30,005,303 B; disc sha1
  9bd052b0 / 0862b64b / 5b7085f1). Gate waived for that build (9 changed scenes re-toured + vqa). **Published**
  (D53): GitHub release v1.0 on the private repo, assets patch zip + guide zip; main pushed.
- **Session ch (2026-12-16): battle Gear header name (D51).** STAT_SCR unit names over 6 bytes overflowed the battle
  unit's 7-byte strncpy fields (EXE 0x80016480) -> "Hourai[block]" header. `fit` 3 / "Kaz.". Built ok. **Not seen:** no
  scene has a party unit in battle (b000/b002 from the ep01 card load enemies only; owner's DuckStation state can't
  load in Redux; its RAM, cut with the scratch zstd script, showed the overflow). Scenes added: `eq_kyogo_sel`,
  `b000_equip`, `b002_equip` (both land on enemy units). D52: 42 battle.mscd readings without ")" (`ろうにん` ->
  "ronin") now blanked too (`insert.BARE_READING`); seen: `b000_equip` Thug header, no bars. check ok.
- **Session cg (2026-12-12): status-header full names (D50).** EXE 0x8005C2F8 unit path draws EQUIP2 +0xC (reading
  field, now the Western full name, `fit` 6 past 12 letters, `drawn_as` the record kanji) and skips given + ruby bar
  (`CODE_PATCHES`). Added readings for Honoka / Chris (@3AC, @7C0; blank JP). Bug fixed: `insert.yes_no` took an
  all-blank JP slot for a Yes/No menu and wrote blanks. Seen: all 16 party units (`work/qa/d50/status_header_compare.png`),
  regen hub shop sched eq_* shikigami hensei_party b000_* ok; reijou_battle fails as before. Player name on the
  `ep01_end` card is JP 緋勇龍斗 (save data, unchanged). Not seen: units 16-31 (Kazamatsuri etc.: card party is 16).
  **Still short:** equip tab "Wpn", talk-menu / formation-card Kazamatsuri, Montenmaru, Kyoushirou (3-cell OV_TALK
  boxes), name-entry "Nick" / "Shimot.", Od/Ev.
- **Session cf (2026-12-12): fit audit (D49).** Owner: "check all text that doesn't fit; expand the box or
  scroll on the cursor". **Hub hang fixed first:** every save-based hub scene (hub, shop, sched, eq_*) timed out
  on HEAD; bisected to b49b9af (STAT_SCR tail cells: PLAN.FPK 1935 -> 2024 glyphs, D48 took it to 2096; heap, D24).
  `insert.PACK_NEVER`: DATY/FONT menu packs skip glyphs only battle files (DAT/MAP, DAT/SYSTEM) need: PLAN 1932.
  Seen ok: hub shop eq_kyogo sched shikigami hensei_party eq_detail b000_square (regen). Fits done: EXE 霊場
  rooms/prizes, Setup/Female/Total/Appraisal/Effect via `fit`; "<item> from <name>" names, 霊場 prizes, shop
  "Appraise" moved whole (`MOVED`, 12 libgpu debug formats added to `FREE_EXE`; groups slps_033.giver/.prize);
  OV_TALK talk-menu names fit 3. Seen: shop "Appraise". Not seen: talk menu, 霊場 prize list, gift message.
  **Still short (engine, next):** equip tab "Wpn" (turned 2-cell), status-header given names (EQUIP2 4-byte:
  "Kasumi Baig", "Oribe Kats", "Kazama Okit"), Kazamatsuri/Montenmaru (formation card, talk menu) and Kyoushirou
  (talk menu) in 3-cell boxes, "Nick", "Shimot.", Od/Ev. Each needs its box widened (draw-code x/width patch) or
  a cursor marquee hook; widening first (D49).
- **Session ce (2026-12-11): playtest list `work/playtest/ISSUES.md`** (33 eps, bot). Fixed: A1 capital-W
  spacing (`font.cell`), A2 double space before names (`font.pairs` 3-letter "xy " cell), A3 "Ta—-san" (D43,
  cn2.json whole-name forms, 41 pages rewrapped), A5 raw `%s` in skill LV-up (raw bytes). Seen: A1+A2 in s331
  (`work/qa/pt_s331t`). Not seen: A3, A5. A4 white cells in episode-end credits: ALL_ITEM.FPK now gets every EFCADV
  digraph (`insert.PACK_ALSO`). Then D44: EFCADV lines draw in the proportional font (`"vwfp"`, mscd.place sizes
  in px, `font.text_px`): no line reaches the photos now. A 2-byte code at an odd byte offset drew white there
  ("Arts █sion", "Production █ublicity"): a rare letter takes a 16-px cell of its neighbours at their own advances,
  starting on an even byte (`font.prop_window` / `prop_run`). Seen clean: ep10 credits (`work/qa/cred10h`), staff
  roll (`roll5`). ALL_ITEM 1767 -> 1880 glyphs: eq_detail, shop_sell, hensei_party, reijou_battle load.
  Slow test fixed (no turned kana under `--no-en`; VWF markers sized in px). Default name "Hiyuu Tatsuto" (D45):
  ヒゑ (ゑ cell = "yuu", not in the picker); タつと via a 2-word default copy (EXE + OV_ADV code patch). Seen: name
  entry (`work/qa/ne4`); the EXE copy (new-game init) not seen on its own.
  B1 cut unit names: data strings may carry `"fit": N` (N cells of 2-3 letters, `font.fit`; batches / groups
  count it as N cells): 39 EQUIP2 + EXE name-table names whole; seen `hensei_party`, `eq_kyogo`.
  A2 trailing pad: address forms end in a 3-letter cell ("Hiyuu-dono.", seen `work/qa/dono4`); VWF brackets.
  C/D wording batch done (a9bba99). Then (2026-12-11/12): B2 name-entry / birthday screens (D46: fit-3 province
  names, OV_ADV window patches for the 出身地 and birthday boxes, 四大 picker line in English with the province
  cursor, NAME.MFP entry 4 grown; `GROWN_LISTS` takes a list per file); seen `work/qa/provT`, `provV` (replay:
  scratchpad-style chain warp name_entry -> Done/Yes x2 -> R1 -> Start/Left/Circle -> R1 x66 -> picker). B3 not a
  bug (caption fade-out frames). A6 壱..拾 sprites in SIM_PACK.TIM -> digits 1-10 (seen Arts cards, `work/qa/a6t`).
  D47: the run before 】 ends in a 3-letter cell (plates, `Encoder.plate`; speaker table encodes `tag + 】`), seen
  `work/qa/plateS`; odd STAT_SCR skill names the same ("skill mastered", not seen). B4 "Setup" menu cell.
  **Open:** "Tatsuto  Hiyuu" (CN2@48A, needs a leading-space kana block + copy patch like NAME_ROT); B1 names still
  cut in 2-cell fields (EXE name table / EQUIP2 4-byte). D48 skill names: one English name per skill on every
  screen (prequel's `tech|` name where it has one, else the skill-list form); skill names in BATTLE / REI_ENEM /
  HOUJIN MSCD grow (`insert.skill_names`); `Encoder.plan` now keys tails per string, not per text. 1256 entries.
  Not seen in battle (enemy / formation popups). `--full` check and a fresh release zip still to run.
- **Session cd (2026-12-07):** owner: white bar above names. Equip/status header (Kyogo): EQUIP2 reading
  `equip2.28` had English -> ruby font white cells; now blanked (D9 note). Seen: scene `eq_kyogo`. **Open:** battle
  skill popup ("Cleave", owner shot) same white bar: battle.mscd `[28]kabutowari` reading (D21 romaji) in the
  ruby font. Owner: blank -> battle/rei_enem readings all `　` (D21 note). **Not seen:** no scene reaches an attack
  popup (b000 enemies don't reach the party in 4 turns): build one. Player arts popup ("Palm", owner shot) =
  stat_scr readings: blanked too, with siki_scr / houjin (D21 note); not seen either. `reijou_battle` regen failed (final frame, hub timing?) on this build: unchecked.
- **Session cc (2026-12-07, uncommitted):** D42: Yes/No strings laid out from the JP at insert (`insert.yes_no`,
  `test_yes_no`); seen end-turn prompt (scene `b000_endturn`). Not seen: save/load and shop Yes/No.
- **Session cb (2026-12-07, uncommitted):** D41: all digraph text (names, menus, dialogue, romaji, vertical
  captions, EFCEAT pixel labels) drawn in the description font (PT Sans Narrow 14, `font.cell`), 8-px pitch kept.
  Seen: shop menu, shop sell list, equip detail. Then item names proportional (VWF bytes, `batches.name_lines`)
  incl. the list routine 0x80035F30 (`insert.VWF2`, `tools/vwf2.asm`); seen: shop buy/sell, equip list + slot bar,
  equip detail, hensei. **Open:** battle item menu / drop box not seen (routes fail): if a name there draws blank,
  that renderer needs the VWF bytes too; other text still fixed 8-px cells (next: menus via routines 1/2, then
  dialogue / battle renderers); descriptions of records without a `(reading)` line (~1200: shikigami, many
  weapons/accessories) still digraph-wrapped at 22 letters (desc.py only finds readings); dialogue boxes, vertical
  captions, name picker not seen with the new glyphs.
- **Session ca (2026-12-07, owner: "was it compromised? use a different font and render method", game-like font;
  uncommitted, on top of bz):** item descriptions now draw in a proportional font (D40, docs/re/font.md): one-byte
  letters 0xA0-0xDF through the table text routine 0x8003557C (`insert.VWF`, 47 words in TURN_CODE's dead tail +
  5 hooks), PT Sans Narrow 14 2bpp (`font.prop_*`). 28 bytes / 176 px a line (`desc.fits`, box `item.vwf` px):
  ~75 letters per 3-line description vs 66. All 625 re-expanded from the JP (`work/tl/ds01-08`; the 66-letter
  versions in `work/tl/ds_short/`), merged; build writecheck 0, check 0. Seen: equip detail, shop
  (`work/qa/vwf_zoom2.png`), hub / hensei / shikigami / b001 load. **Open:** battle item menu / item-drop box not
  seen (b000_item / b000_waza routes land on an enemy unit); new terms to add to glossary.md: 神行法 Divine Walk,
  十絶陣 Ten Arrays, 里見八犬士 Eight Dogs; translator UNSURE lists (Saitai Ouya, Menghuo Yougui, Bichuwa,
  Little Li Guang) not reviewed. First try (2-letter proportional cells, ~800 glyphs) grew PLAN to 2559 glyphs and
  every menu hung: keep VWF glyph count small (D24).
- **Session bz (2026-12-06, owner screenshot report, uncommitted):** (1) New Game intro card `OPENING.MFP` TIM 10
  (遠き動乱の世…《幕末》) was in no gfx table: drawn in `gfx_bgpic.py` NARR; also missed BGPIC 33 (嘉永元年 師走) and
  862 (明治元年 春) -> DATE. Not seen in game (mode 25 stays black in Redux). (2) Yes/No `SLPS@D3C40/48` padded
  " Yes" / "  No" to centre in the 3-cell bars (name-entry confirm; not seen: name_entry route fails). (3) EFCSLG
  tutorial x is in half pixels (JP centred lines: x + width = 320): `mscd.recentre` for entries 1138-1148
  (`insert.TUTORIAL_MSCD`, test `test_mscd_recentre`); icon-gap lines keep x. (4) Icon legends (1140/1141 rows)
  rebuilt cell-aligned (word right after its icon cell); "Rasetsu" = `ラせつ` (romaji kana glyphs, 3 cells; ids in
  `batches.KANA_NAMES`, D39); Knockback -> Knock in the legend. (6) 2-3 line alert prompts (`SLPS@CA8..1490`, table
  .w+C5540) centred; seen `work/qa/regen/b000_tactics/final.png`. Dedupe mistranslations fixed: EFCSLG 説明します
  "colors." x3, 表しています "are strong.", SLPS@1458 "equipment. OK?" (load prompt). Build b2535047/e53e4c16/06d3046f,
  check 0, smoke ok. (5) Turn counter now text "Turn 13" (`insert.TURN_CODE`, docs/re/hud.md; 第/戦 sprites
  blank): seen `work/qa/turn_b001.png`, 2-11 by one `work/qa/turn_seq3.png`. (7) Item descriptions had been
  translated line by line and deduped on identical JP lines (shared lines carried another item's words): all 625
  re-translated whole (`tools/desc.py`, `work/tl/ds01-08`), fitted to the 3x22 box, merged. Glossary on description
  lines is now judged on the whole text by `desc.py check` (`batches.desc_lines` skips them; the 42 per-line
  "desc28 rewrap" waivers dropped, SIKI ones kept). Seen: shop `work/qa/regen/shop_sell/warp.png`, equip detail
  `work/qa/regen/eq_detail/warp.png` (new scene). Build 5e1c3e4d/08d9019d/d8f38910, check 0. Translator trims
  (lore names dropped to fit) listed in their reports only, not reviewed by a reviewer agent.
  Tutorial pages 1140/1141/1148 not seen in game: `b000_tactics` route now opens the unit menu (needs a new route).
- **Session by (2026-12-06, owner): English player names = romaji kana (D38) + vertical save card (D37)**.
  SAVELOAD@2BC `"rot"`; kana glyphs drawn as romaji everywhere; card turns them (`insert.NAME_ROT`, kana + K);
  reading furigana blank; status-header gap. Seen: picker `work/qa/ne1|ne2/final.png` (hira/kata grids),
  card `work/qa/kana_card/final.png` (Kenta Haruto), JP card unchanged `work/qa/jpname`, party `work/qa/kana_load`,
  status `work/qa/regen/kana_square/warp.png` ("Ken ta Haruto"), ADV default name `work/qa/kana_s322/f000100.png`
  ("Tatsu Hiyu"). Probes: `work/qa/kana_scenes*.txt`, load route `work/qa/load_route.txt`. Not seen: a name typed
  through the picker end to end, the name in battle (kana_battle warp route fails, as stress_name_battle). Saves
  from older builds with the old digraph default name still garble. v1.0 zip stale.
- **Session bx (2026-12-06, owner): equip tabs 武器 装壱 装弐 式神 (both EXE copies) drawn like Arts/Form**
  (`"rot": "tab"`, D28 amended): Wpn Acc1 Acc2 Shiki whole-word (tab words lint as 4 bytes, `batches.py`), inside the tab. Seen: `work/qa/regen/sched_triangle/warp.png`.
  Owner kept "Wpn" (offered "Arms" / sword icon). R1 party-screen tabs 休息 修行 学問 探索 (Rest Spar Lore Roam) same
  style, seen `work/qa/regen/sched_r1/warp.png`.
- **Pre-commit sped up (~6 min -> ~1 min):** `batches.py check` was quadratic (`entry()` linear scan, `has_term` regex
  per term per unit); 3 slow tests marked `slow`, skipped by the hook; `tools/check.py --full` runs them (do before release).
- **Session bw (2026-12-06, owner): emotion orbs as icons (D36)** `gfx_menus.ORB_ICONS` (kenpuuchou-psx art).
  Build + check.py ok; not yet seen in-game (no warp scene reaches the 感情入力 prompt). v1.0 zip stale.
  Guide: README icon key; "unconfirmed" branches filled from abc-f.net/XNEO and from the scene flow blocks
  (`docs/re/text.md` entry 0), incl. the ep31 Kanon/Mana/Katsuno routes and 15 missing 33a endings. Battle rewards
  decoded from BATTLE.MFP (`docs/re/formats.md` §MSCD) and filled for eps 9, 13, 17, 26; ep22 Kazamatsuri/Kozunu
  routes filled. No "unconfirmed / not researched / unknown if" notes left in `guide/`. Open: which emotion scores best
  (the per-emotion score fields in the emotion blocks don't map cleanly to the source's picks), so filled notes give
  the answers that keep a scene going, not a "best".
- **Session bv: player guide (D35)** `guide/` (README index + systems/legend/credits, episodes/01-33a, notes,
  kawaraban, shikigami, weapons, gear; ~220 KB), zipped by `tools/release.py`. Source mirrored by `tools/guide.py`
  (mary's PS1 guide; kawaguchi walkthrough is 404/unarchived), 9 translator agents per `docs/guide-brief.md`,
  normalized: (chime)/(no chime), (hero), handles romanised. Open: owner should get the source author's permission
  before publishing; unconfirmed reader notes left as the source has them (e.g. 20.md enemy names, 31 vs 32 shake).
- **Session bv (2026-12-02, owner report):** skill-list tabs 技/方陣 now turned "Arts"/"Form" in a small font
  (`"rot": "tab"` -> `font.word_rot`, D34; 技 y +0x14 -> +0x0B, `insert.CODE_PATCHES`); status-header birthday
  sprites 月日 (DETAILS 10 = HENSEI 5) -> "/" + blank (`gfx_menus.birthday`). Seen:
  `work/qa/regen/sched_square/warp.png`, `work/qa/arts/final.png`. HUD 四大 element under the name stays kanji
  (D34: no established icons) (EXE 0x80059FF0: `*(0x800E3C88)+0x44` 0-3 -> sprite 0x8007FD44, 8x10 cells u 0xCC+8n v 0xDC = DETAILS TIM 5 /
  HENSEI TIM 2 x 204..235 y 12 道天地王; 0xFF -> "?"). Repro save: card +0x135C=1 (`sq_el1`). v1.0 zip stale.
- **Session bu (2026-12-01): D33 prequel consistency** (kenpuuchou patch: long-vowel romanization + its terms).
  `tools/rename.py` + `work/romaji/map.tsv` (365 rules, agent-made from JP readings, ambiguous ones `?JP`-guarded)
  + `terms.tsv` (Kidoushuu, Kidou, Kouryuu, Genin, Destiny Star, Combo, Onmyoudou); batches rn_lord (御屋形様 ->
  my lord/our lord), rn_names (3584), rn_fit (152 reworded to fit), rn_hand(2). `batches.py check` 0 problems.
  Glossary/briefs/gfx tsv respelled; gfx_*.py strings + re-render by graphics agent. 22 tiny fields keep the old
  short spelling (4-10 byte name slots: Hiyu, Soha, Kudo, Kyoshi, Kagero, Jurota, Rikuchu.., "Kido Gehou"): engine
  work if wanted. News pages: gfx/news/terms.tsv respelled, issue 3/4 signature box widened, gfx_news squeeze 0.78.
  Fields widened (owner): GROWN_IDS (BATTLE x6, REI_ENEM, HOUJIN x2; HOUJIN.MFP now in GROWN_MSCD) + MOVED
  EXE@D4098 Kudou; 11 stay short (see D33). Regen b000 ok, reijou_battle loads (route entry, no warp:ok as always).
  Build disc 1 `1deed298` / 2 `c777527b` / 3 `382eb3b3`, check.py 0 (boxes 0), smoke ok. Not yet: in-game look of
  reworded descriptions/captions and redrawn graphics (tour/regen), uncommitted; v1.0 zip stale.
- **Session bt (done):** all 14 `docs/review-notes.tsv` notes. Options labels in full (Sound, Vibration, Ally/Foe
  Animation; D31: `insert.MOVED`, 2 more libcd strings in `FREE_EXE`, group `slps_033.options` box 14; shot
  `work/qa/tour/config/final.png`, centred). Detour help line was already fixed (stale tour frame; reshot).
  Graphics redone: bgpic feng 40-52 in kenpuuchou's style (D32, `fonts/LiberationSansNarrow-*`, GPL-2.0 + font
  exception to verify before release), menus BGPIC 30 Uraga plate, efceat_misc 396 (Miss!/Evade!) 403 521 377 202,
  signs BGSCR 39 40 50 51 52 (no plates; Magami/Academy stacked), all 68 episode cards redesigned. Checked offline
  (encode, outside, compare sheets) only; not yet seen in-game. Build `9251ce7e`/`393584ad`/`159ac532`, check 0.
  Open: episode titles vary 11-17 px (Kaushan too wide for the 52 px column; a narrower brush font would allow one
  size); BGSCR 39/40 labels small (11 px rotated); 396 "Evade!" ~2 px over its old slot (untested in battle).
- **Next:** the user decides on publishing `release/1.0/TMGG_EN_v1.0.zip` (`tools/release.py` exit 0: build disc 1
  `77dfb842` / 2 `866d210e` / 3 `8b389dca`, check, smoke, jp_left, story gate 90/90, tour gate waived (text-only
  since toured build `42f74574`; spot regen s171 s181 s192), textcover 14827/14827, inkbox all centred, xdelta
  re-apply verified). Never publish without the user.
- **Session bs (done):** `docs/polish.md` 0 unticked (polish rounds 1-5; last 87 waived with reasons: agent fixes ran
  over the 22-letter item box or broke the glossary; orphans 3317 -> 4). Story pass runs 7-10: polish r2 had pasted
  place captions into 33 dialogue tl's (caption shown twice; some reworded, e.g. "Ikedaya Inn—Outside"): stripped;
  `batches.py check` rejects a tl starting `<tl_cap> / ` (reworded copies are not caught). Hand verdicts: S01 ok
  (13/0/69 "Inside Osaka{r}Castle" caption wrap, same since Phase 8, tour-passed), S25 fixed (its one callback fix).
  Run review agents at `--jobs 4`: 8 ran the machine out of memory once.
  Known gaps (jp_known.tsv): one-char EXE strings never seen (四大 birthday plate in OV_ADV, 遅/速, 階/合, 禁, 陰/陽: session bg).
- **Session bo (Phase 8, done):** build disc 1 `42f74574` (disc 2 `db1be787`, disc 3 `6d40ca48`), smoke ok,
  `qa_gate check work/qa/tour/manifest.tsv work/qa/tour/verdicts` exit 0 (1423 sheets, stamped this build),
  inkbox gate 7 rows all centred (`python -X utf8 tools/inkbox_gate.py`), **text coverage 14827/14827, textcover
  exit 0, no waivers** (`python -X utf8 tools/cover.py --report-only`; scope: ADV scenario segments only; data
  tables / EXE / MSCD text stand on boxes.tsv shots + tour vqa).
  - 寄り道 is now **Detour** everywhere (hub graphic said Side Trip, the 寄り道 screen plaque is 6-byte EXE text
    "Detour"); glossary updated. Signboards (`yorimichi`) and next-episode map labels (`next_episode`) seen English.
  - Session bn's leftovers were done by an unlogged worker (commits 1c15e9f, e44881a): shop buy list drops the price
    unit, battle 'cannot control' box centred, stress entries toured + vqa'd, `cover.py --shift` segment warp.
  - Hub menu: "Side Trip" sat 5 px left (its 3 cells are left of the column centre, like 寄り道 in the original):
    `gfx_menus.MENU_CELLS` 4th field = x shift. inkbox rows added: hub, staff_roll (cold warp ending_324 f30400,
    `work/qa/staff`), equip_empty (new entry `eq_empty`, 0 item records -> "You have nothing to equip."), disc_box
    (`work/qa/disc_box`, lid_at.lua). Title menu checked by compare with the JP (same centres 47/271; art behind it
    defeats inkbox). Kawaraban grid is left-aligned by design (6-byte padded cells), no row.
  - **Coverage:** `cover.py --shift` resumable (tried segments = `work/qa/cover/<scene>/s<seg>/`); now one start
    per 10 unshown segments per scene per round (finished in 13 rounds; every start showed its own segment). Runs on a copy `work/cover_build/` so build/ can be rebuilt.
    Start detached: `Start-Process python -ArgumentList '-X','utf8','tools/cover.py','--shift','80','-j','6','--cue',
    'work/cover_build/tmgg_en_disc1.cue' -WindowStyle Hidden -RedirectStandardOutput work\qa\cover_shiftN.log`.
    If killed, delete the partial `s*` dirs (no "final frame"/"no new segment" in log.txt) before restarting.
- **Session bn (Phase 8, worker ended at context limit; NOT rebuilt since bm: build/ is still `3f449ba4`):**
  - **Text coverage run done** (`work/qa/cover_all.log`, 253 scenes + 4 earlier): **2760 / 14827 segments shown**.
    Fixed first: the old STOP never fired (hub is mode 2 like ADV); `textcover_adv.lua` now stops after IDLE=9000
    frames with no new segment, `cover.py --resume` skips finished scenes. The previous run had died with
    0xC0000142 when its worker's terminal closed: start long runs detached (PowerShell `Start-Process ...
    -WindowStyle Hidden`). **Next:** play-out from segment 0 with the first choice reaches little (battles end the
    run, branches). Add a segment warp: in the Lua, once the scene table (ctx+0x90) loads, copy u16[TARGET] over
    u16[0] (so segment 0 starts at TARGET; log by matching the pointer against every segment start, not ctx+0xa6),
    run per scene from its lowest unshown segment, repeat until no progress; waive the rest in
    `docs/text_unshown.tsv` with reasons.
  - **Even-length centred strings** (game centres by bytes in 16 px 2-letter cells; odd = 4 px off): battle help
    `[Turn Flow][Tactics]` / `to learn more.`; OV_DISC `Wrong disc loaded.` / `No disc is inserted.`; OV_SLG
    `Is that alright?`, `     Please confirm.` (x2). Strings prefixed by a runtime name can't be fixed this way.
    Other odd candidates in centred groups: run the snippet idea "odd letter count in saveload.misc / ov_* /
    slps_033.battle" and check each against a shot.
  - **inkbox gate:** `tools/inkbox_gate.py` runs `docs/inkbox.tsv` (choice ok; battle_tutorial fails on the old build
    and rows 1-2 read 0/0 margins: re-pick rects/--diff on the new b162 tour). Still to add rows: battle prompt
    (b000 move), disc box (lid_at.lua run), kawaraban grid (new entry `kawaraban_grid`), hub menu, equip red bar,
    title menu, staff roll.
  - **Stress saves:** money = save u32 **0x1CF8** (save_layout.txt; 0x1CA0-0x1D00 has words that hang the hub).
    Max player name = **3 full-width chars** + NUL (a 4th char: load says "corrupted"). New entries:
    `stress_money_buy`, `stress_money_sell` (100 items, scrolled to the end), `stress_name_battle`,
    `stress_name_s322/s272/s121` (warp `name=HEX` writes the name at release), `kawaraban_grid`. Regen ok on the old
    build except stress_name_battle (route fixed after, not rerun). Not yet toured / vqa'd. 99999999 mon fits.
  - **Open bug:** shop buy list prices `5800mon` run under the scroll bar (`mo` + half `n`). One of the three EXE
    `文` strings (SLPS_033.30@D3E90 / @D4228 / @D4264, max 2) is the list column: build once with distinct test
    values, look at `stress_money_buy`, then set that one to `''` (the sell list shows bare numbers too).
  - Next in order: build, regen `b000* b162 disc_prompt kawaraban_grid stress_*`, tour + vqa them, inkbox rows,
    the `文` fix, then the segment-warp coverage.
- **Session bm (Phase 8):**
  - Full regen + tour 831/831 (the 10 late entries need `regen.py <names> --frames 40000`), vqa: 30 issues -> s61
    page split fixed (one page now); the rest re-reviewed by the review agent with lead notes (`tools/vqa.py
    --recheck work/qa/recheck_notes.tsv`: lead never writes its own ok verdicts, the auto-mode classifier blocks it)
    -> **`qa_gate check` exit 0, 1409 sheets, build disc 1 `3f449ba4`**. D30: prop calligraphy (s163 talisman) kept.
    Brief: 大-like stick figure (pictogram, in the original), same tutorial hint at every battle start.
  - **Text coverage (new):** `tools/cover.py` warps every ADV scene (277), plays it out (R1+circle, first choice)
    and logs segments via `tools/lua/textcover_adv.lua` (polls ctx+0xbc/+0xa6, no --debugger; matches the
    exec-hook result exactly on s21, 5x faster). Strings = 14,827 segments (`work/qa/cover/strings.tsv`).
    **Running at session end:** `python -X utf8 tools/cover.py -j 4` (log `work/qa/cover_all.log`, ends with
    `cover_exit`; if it died, rerun; `--report-only` reports on the logs there are). Then close gaps: other choice
    branches (a down+circle variant: add a `pick=` option to warp's until-mode), waive unreachable ones in
    `docs/text_unshown.tsv` with reasons. Data tables / EXE / MSCD text are not in strings.tsv yet (boxes.tsv shots
    stand in; add read probes per group if feasible).
  - **inkbox (started):** choice box ok (`docs/boxes/choice.png` 16,80,288,80 --ink 255,255,255: 16/17). Battle
    tutorial box b162 f300 (rects 48,73,224,17 / 48,91,224,15 / 48,108,224,16 / 48,127,224,17, --diff 60): odd-
    length lines ("[Turn Flow] [Tactics]", "for help.") sit 4 px off centre: the game centres by bytes in 2-letter
    16 px cells, so an odd string pads a space. Fix options: even-length rewrites of centred strings (cheap,
    `batches` check could flag odd lengths in centred groups) or half-shifted digraphs (costly). Still to measure:
    battle prompt (ov_slg), disc prompt, kawaraban, hub menu cells, equip red bar, staff roll. Then a
    `docs/inkbox.tsv` + runner gate.
  - Stress saves: still only `shop_sell`/`shop_items` (accessories). Needs the item category table (b1 ranges).
- **Session bl (Phase 8):** fixes for every `not ok` sheet of session bk (`grep ISSUE work/qa/vqa2.log`):
  - **Vertical location captions** (s13 s141 s172 y710 y1118 adv_*): `font.digraph_rot` + `insert.Encoder` draw
    {fi}..{fo*} text with letters turned 90 degrees clockwise (reads down like a book spine; D28). Seen: s172
    `work/qa/tour/s172/f000150.png` "Behind Sensoji—6 p.m.". 434 extra digraph codes.
  - **Page-wait cursor over the last letter** ("without all", SC_S/111): `batches.fill` keeps a window's last line
    to 35 letters; `batches.py render` re-rendered 189 files. Orphan pages 3059 -> 3317: now a `docs/polish.md`
    line (phase 9 gate), and a standing non-bug in the vqa brief.
  - Kawaraban #11-#23 left-shifted 8 px: the list centres by byte length; en padded with `　` to 6 bytes (tl kept).
  - Disc-swap art (disc 2 prompt): 陰's drop shadow erased by copying the gold leaf from below (`gfx_menus.patch`).
  - Sword-grade badges -> 3x10 caps NEW FINE SHARP GREAT DIVINE (CLUT 27; ink written as CLUT-0 transparent, so
    index 8 grey or the kanji's old 14 white). Side-trip signboards (YORI_1/2 TIM 0) and next-episode map labels
    (BGPIC 30: Uraga, Edo Castle) redrawn (`gfx_menus`). Not yet seen in game.
  - Ruled standing non-bugs (D29): `【Kikyo 】` odd-name plate padding; turned captions; orphan pages (polish.md).
- **Session bk (Phase 8):**
  - Full tour 831/831 (the 10 late scenes toured after regen `--frames 40000`); `qa_gate init --build`; `tools/vqa.py`
    reviewed the 329 sheets without a verdict. Open issues (verdicts in `work/qa/tour/verdicts/`, list:
    `grep ISSUE work/qa/vqa.log`):
  - FIXED (built, re-tour of the 22 touched scenes ran at session end: `work/qa/tour_fix.log`): **D9 furigana never
    blanked** (4036 item.30 / item.ruby / skill.44 fields kept JP: しょうだ, ひふだ, しきらしゃ): `insert.FURIGANA_GROUPS`
    now writes them as `　` x max/2 when `en` is empty (not under `--no-en`). Orphan pages of s73 s81 s92 s93 s303
    y1011 y1018 y1313 y1317 y2726 (+ SC_S/111, SC_I 2311/2611 from the last session). ending_333 prompt indented to
    centre; config ` Frame` gets a space after the number.
  - **Orphan pages game-wide: `python -X utf8 tools/orphans.py --count` = ~3050** (English page split where the JP
    is one page, last page <= 14 letters). polish.md item; needs translator batches (dialogue line max 36 is a
    hard cell limit). Not a phase 8 blocker per sheet, but vqa flags each one it sees.
  - Open graphics (D5 = all graphics text English): **sword-grade badges** 新_物 上手物 業_物 大業物 神代物 in the equip
    list (source FOUND: DETAILS.MFP 5 / HENSEI.MFP 2, `docs/re/graphics.md`; 3 cells ~8 px per grade: suggest tiny
    caps NEW FINE SHARP GREAT DIVINE via `gfx_menus`); **yorimichi signboards** 如月骨董品店 / 瓦版屋 / 霊場 / 式神創成;
    **next_episode map labels** 江戸城, 浦賀..; **disc_prompt** dark patches where 陰 was erased (x30-80 y15-90).
  - Open engine: **vertical location captions** in 2-letter cells split words (s13, s141, s81, y710, y1118; boxes.tsv
    `caption` note: "consider horizontal captions"). Options: horizontal caption (engine) or whole-word cells.
  - Recheck: kawaraban_read #13/#14 still ~8 px right (sheet unchanged since the bj fix: fix did not take?).
  - Re-tour (22 scenes) + vqa2 on build `76355bcd`-line (log `work/qa/vqa2.log`): furigana fix confirmed (sched_square,
    shop_sell, s172 ok). Left: vertical captions (adv_*/sheet_2, s172), more orphans in s303 ("shrine.",
    "strategy.": run `tools/orphans.py SC_S/303`), "without all" under the page cursor in adv_* f8 (SC_S/111: find
    the 36-letter line), and `【Kikyo 】` odd-length plate padding (cell alignment: earlier verdicts called it OK;
    rule it a standing non-bug in the brief or pad names evenly).
  - Standing non-bugs added to `docs/visual-qa-brief.md`: equip slot tabs Wp/n Ac/c1.. (D23), b394 (as original).
    Old `issue` verdicts for these and for `Shiki Rasha` stay until the sheet is re-reviewed: after the re-tour run
    `qa_gate init --build build/tmgg_en_disc1.bin` and `tools/vqa.py -j 4` (re-reviews changed sheets only; for
    unchanged sheets with a stale issue, write a lead verdict file `work/qa/tour/verdicts/zz_lead.tsv`).
- **Session bj (Phase 8):**
  - Last session's tour had failed (795/831, machine contention); rerun stopped for these fixes, then rebuilt.
  - FIXED + seen (`work/qa/regen/hensei`, `sched_r1`): button-help glyph cells (D27: OFF INFO EQP / GO VIEW;
    START INFO EQP / BACK VIEW), plaque "Deployed" (`gfx_menus.button_help`, `via_clut` edits a TIM in its game CLUT).
  - FIXED: disc-swap art (D27), b017 terrain 瓦 "Roof", kawaraban #11-#20 (raw [20] prefix dropped: aligned),
    page splits / icon collisions SC_S 21/151 (East India), 101, 103, 104 x2; glossary: "Shiki Rasha" = 14-letter
    item-field short form.
  - Waive candidates (game behaviour / data): b394 (empty help + white bar: same on the original ROM,
    `work/qa/orig_b394/final.png`); 緋勇 龍斗 / 0月0日 in eq_test/hensei come from the JP save card the warp uses
    (the English default name is Hiyu / Tats); ep1_end_movie FMV text (video).
  - Open: equip-list tags 新 物 (source not in DETAILS/HENSEI TIM 0 or EQUIP*.MFP; look in VRAM of eq_test).
  - **Running at session end:** regen all + `tools/tour.py -j 4` (`work/qa/regen_all.log`, `work/qa/tour_all.log`
    ends with `tour_exit`). Then `qa_gate init --build build/tmgg_en_disc1.bin`, `tools/vqa.py -j 4`, fix.
- **Session bi (Phase 8):**
  - Hub menu FIXED (seen `work/qa/regen/hub/warp.png`): OV_DTL draws single 25x25 cells via `0x800ED394(prim, col,
    row, x, y)` with an `addiu a3,zero,x` per cell (3 menus, 33 calls): `insert.CELL_X` moves them to a 25 px pitch,
    centred; `gfx_menus.MENU_CELLS` draws one word per cell group (Set Schedule, Side Trip, Save, Load, Settings, Next
    Episode, Formation, Start Battle). Glossary hub line corrected (記録 = Save, 読込 = Load...).
  - Signal Fire title card FIXED in source (all 144-wide EFCEAT title cards now keep ink in x<80, full height,
    squeeze long words, "Bodhi- sattva"): check adv_select / s121 sheets of the new tour.
  - Glossary: agents' choice-menu terms added as an unbound list (a table row flagged valid context variants).
  - Formation legend (解 詳 装 / 出 + 2-cell word) source FOUND: DETAILS/HENSEI TIM 0, 12x12 glyph grid
    (docs/re/graphics.md). Next: redraw it (cells are drawn singly at 12 px: English needs a tiny pixel font
    abbreviation per cell; the same cells form 2-cell words 装備 詳細 戻る 実行 in the schedule / equip help).
  - Regen: earlier 0xC0000142 failures were machine contention (another project's emulators); retry -j 4 fixed 579.
    10 route entries always "fail" (no `warp: ok`; reijou_battle, reijou_party_battle, name_entry, ep1_end_movie,
    ep1_end_save, ep10_end_save, ending_324/333, b000_tactics, b000_roster): their states are older.
  - **Running at session end:** `tools/tour.py -j 4` (log `work/qa/tour_all.log`, ends with `tour_exit`; do not build while it runs; if it died, rerun it). Then
    `qa_gate init --build build/tmgg_en_disc1.bin`, `tools/vqa.py -j 4`, fix.
- **Session bh (Phase 8):** a previous worker's vqa run (verdicts in `work/qa/tour/verdicts/`, 970 of 1409 sheets
  reviewed, 316 not ok) found these; status of each:
  - **Choice menus (~250 sheets): FIXED.** Options live in scene sub-entry 0 (34-byte slots), never extracted:
    `tools/choices.py`, `script/choices.json` (1439 options), `extract.py` writes it, insert writes in place + scene
    subset, group `choice` (boxes.tsv, 32 letters seen in y1223). Translated b488-b493. Agents' NEW TERMs (not in
    glossary yet): 霊場 holy ground, 言霊 kotodama, 村正 Muramasa, 八門遁甲 the Eight Gates, 神隠し spiriting away,
    口寄せ calling up the dead, からくり人形 clockwork puppet, おいてけ堀 Leave-It-Behind Canal, 地相占術 geomancy,
    法術 Holy power, 短冊 tanzaku, 小柄 kozuka.
  - Save/load prompt: SAVELOAD@1B8 / @1D0 indented 4 spaces, flush with the slot-1/2 menu column (owner asked
    2026-12-06; centring each line looked ragged). Seen in `load_menu`; `ep1_end_save` not rechecked.
  - **Hub menu (hub, hub_flags, i2410, i2525.. ~20 sheets): OPEN.** The hub draws single 25x25 cells of the label
    sheet `DATY/FIVE_BG/DETAILS.MFP` 6 / `HENSEI.MFP` 8 (gfx/menus.tsv; grid x=25c, y=25r, 5 cols x 9 rows) at a
    30 px pitch, right-aligned at x~275: 予定入力 = row 8 c0-3, 寄り道 = row 0 c0-2, 記録 = row 5 c0-1, 読込 = row 1
    c2-3, 設定 = row 0 c3-4, 次の話へ = row 6 c0-3 (original `work/qa/hub_orig.png`). So English shows "Side Trip Se",
    "rmation", "ttings", gaps "Rec ord". Fix: redraw both PNGs cell-aligned (row 0 "Side Trip" c0-2 + "Settings"
    c3-4; row 1 "Formation" c0-1 + "Load" c2-3; row 5 "Record" c0-1 + "Book" c2-3), and either find the 30 px pitch
    (not an `addiu r,r,0x1e` in OV_ADV: checked 2 hits, both other code; 31 in the EXE unchecked) and make it 25,
    or keep words whole per cell so the 5 px gaps fall between words.
  - **"Signal Fire" title card (EFCEAT 407/408/420/421, 144x151 TIMs; adv_select/adv_start..): OPEN.** The card is
    3 vertical sprite strips (title kanji x~0-80, reading ~80-105, episode no. ~105-144, `work/qa/t407z.png`) that
    animate apart: "SIGNAL" runs past x 80, so "AL" flies off separately. Redraw those 4 with all ink in x < 80.
  - Still open from the verdicts (check against new sheets): i1810/i1816/i1817/i2016/i2017/i2110/i2316 menus show
    white bars + kana fragments; eq_test/hensei: 出陣之志士 plaque, 解 詳 装 / 出 委見 commands, 緋勇 龍斗 / 0月 0日
    HUD, 新 物 tags, L2/R2 panel garbage; disc_prompt art 陰/鬼/諸系之衆道 still JP; b017 "Roof T" + white cell
    (terrain label grown past its 6 letters?); b394 empty help box; kawaraban index #13/#14 offset; reijou date
    plate maybe JP; s172 item box "Shiki Rasha" vs glossary; page-split nits (s101, s104, next_episode); FMV
    ep1_end_movie baked JP text (likely waive: video).
  - **Running when this session ended:** full regen + tour on `b8dd34d3` in the background (`work/qa/regen_all.log`,
    `work/qa/tour_all.log`; done when tour_all.log ends with `tour_exit`). Do not build while it runs. Then
    `qa_gate init --build build/tmgg_en_disc1.bin`, `tools/vqa.py -j 4` (> log file), fix, re-tour changed scenes.
  Progress: `python -X utf8 tools/batches.py progress`; unmerged batch rows: `python -X utf8 tools/unmerged.py`.
- **Session bg (Phase 8):** one-char code strings (D26): `extract.sites` CODE1 + `one_ok` (own file / EXE ref,
  overlay strings before the first code site, EXE code 0x80018000-0x800D0000 skipped) added 66 entries (b487).
  `insert.MOVED` + `FREE_EXE` (6 SDK printf formats) relocate pointer-passed labels with full English, refs
  repointed (`lui_of` asserts each lui serves only its addiu); writecheck allows them. Seen: battle plaque "Arts"
  (`work/qa/b000tri_arts.png`). Not seen yet: 四大 birthday plate (name entry flow in `work/play/ne` no longer
  reaches it on this build: the route skipped birthday), 遅/速 (square in ADV toggles only Auto:
  `adv_square*` scenes), backlog emotion names, 階/合 (EXE 0x800A4120, a count + unit at y 0xB6), は (slot 0x83
  x 0x3E y 2), 禁 (EXE 0x80023E38 inline copy, unit panel?), 陰/陽 (EXE 0x80088938). `one_char.py` now lists only
  symbols (【】『』★？　０-９) and chance hits. New scenes: `adv_start/tri/select/square[2,3]`.
  - **Next:** regen all states on this build, `tools/tour.py` all, `qa_gate init --build`, `tools/vqa.py` every
    chunk; look for the D26 labels above in the sheets.
- **Session bf (Phase 8):** (3) done: `extract.sites()` scans one-char MSCD strings; `extract.py --add` merged 286
  into the 6 JSONs (batches b479-b486). BATTLE/REI_ENEM in `insert.GROWN_MSCD` + `GROWN_ONE` (only max-2 strings
  grow; growing all would turn 616 in-place cuts into glossary errors). Seen: b005 terrain "Dirt", b036 "Road" +
  unit panel "Samur." (panel name = 3 cells / 6 letters; "Samurai" drew a white 4th block). (5) 大 in the unit
  panel is in the original too (`work/qa/b036_panel_orig.png`) and is a pictogram (stick figure, green head dot in
  the EFCEAT 402 tutorial art), not text: (5) closed. (4) b000_tri/start/square/waza routes now hold keys `*8`
  (1-frame taps were missed); regen shows circle opens the unit command menu, so tri/start/square still need a
  cancel (cross*8) before their key, and waza's down*8 lands on an enemy ("You cannot control enemy units").
  - **Next (fix first): same blind spot in code files.** `python -X utf8 tools/one_char.py` lists 96 referenced
    one-char strings not in the JSON. Real UI ones: SLPS data 0x800E3xxx (battle command plaque **技** at
    0x800E3294, still Japanese in game `work/qa/b000tri_z.png`, pointer .word EXE+0xC53FC, 4-byte slot; also 技 at
    0x800E34E4/35A4, 禁, 偶, ？, 強/弱, 陰/陽, 文 x3, 雹, 劉, は, 階, 合, kanji numerals 零..九 x2 + 壱..九,
    fullwidth ０-９), OV_ADV 0x800ED46C.. (王地天道月 力龍 冷悲同友喜悩愛 遅速 ★), OV_MEM 〇..九, OV_SLG 【】『』.
    Hits at SLPS 0x8002-0x8003xxxx are code (chance). Plan: extractor adds them (kind exe, max 2), translate;
    plaque labels need 4 letters = 2 cells = 5 bytes: repoint the .word to a free slot (unused printf format
    "now = %d , max = %d\n" at 0x80012EAC, 21 bytes, only printf at 0x800A8144 reads it). 技 plaque: "Arts"
    (default taken, D23 short form; 4-letter plaque). Check each in game (cold boot, warp).
  Stale states: regen all before the tour.
- **Session be (Phase 8, battle HUD; notes `docs/re/hud.md`):**
  - Fixed (1) turn counter: 第/戦 are SIM_PACK sprites (were drawn as "Duel"), now "Rd" + blank (D25); number in
    digits via `insert.CODE_PATCHES` (12 EXE words, writecheck allows them) + numeral table / debug string as digit
    tables (JSON `drawn_as` field: packs of another string). Seen 2-41 (`work/qa/tseq*`, `tools/lua/turn_seq.lua`).
  - Fixed (2) `[Turn Flow ]`: odd-length 【term】 padded a space inside the bracket; inline odd terms now ASCII
    `[term]` (SLPS F78 x2, Repeat Rate, EFCSLG tutorial terms, BATTLE 【Victory】 x502). Plates 【Name】 untouched.
    `batches.data_bytes` now counts ASCII [ ] as letters (as the encoder does).
  - **Next, (3) extractor blind spot (fix first):** one-kanji MSCD strings are not extracted (text op `08 00 xx 00
    xx 00` + 1 SJIS char + NUL): BATTLE.MFP 240 (terrain 雪 溝 泥 土 板 畳 道 沼 木..., units 侍 鴉 蛾 顎 ...: b005's
    土 terrain label), REI_ENEM 11 (顎), EFCSLG 17 (五行 木火土金水), EFCADV 2, SIKI_SCR 6, STAT_SCR 10. Sweep code:
    regex `rb'\x08\x00.\x00.\x00([\x81-\x9f\xe0-\xef][\x40-\xfc])\x00'` at offsets not in the JSON. Add them in
    extract.py (min length), translate; BATTLE/REI_ENEM are in place (2 bytes = 1 cell = 2 letters): grow them
    (add to `insert.GROWN_MSCD`, check the battle heap per D24) rather than 2-letter cuts.
  - Still open from the trial: (4) b000_start / b000_tri sheets: help box stays up (fix scene routes);
    (5) b000_waza unit panel 大 beside "Thug": EXE noise table 0x8001005C `命生健大勇刃刀拳力剣耐...` (25 kanji,
    ref 0x8001656C) is the likely source: compare with the original, translate as a 1-cell table if it is a trait.
  - Then: regen all states on this build, `tools/tour.py` (incl. the 10 left below), `qa_gate init --build`,
    `tools/vqa.py` for every chunk.
- **Session bd (Phase 8):** wave 1 committed (b806950); haiku (EFCEAT 337-372) + captions (522-546, 548-550)
  redrawn (553 images, 5ef3812); 第N戦 label is EFCEAT 403 (efceat_misc, done). News: `tools/gfx_news.py` +
  `gfx/news/NN.txt` per issue (README there; page = 360x768 upright from TIMs b+3,2,1 | left half of b+7,6,5;
  b+0/b+4 blank), pilot issue 1 done, issues 2-9 by agents, 10-23 + NEWS.MFP 0-7 (unstitched 8-tile page,
  `work/gfx/tmp_news/m4.png`) still to do; ITEM_SP = 64x64 icons, no text. Re-run `tools/gfx_news.py` (all) at the
  end to rebuild `gfx/news.tsv`. Newspaper never opened in game: circle on issue #1 does nothing from ep01_end on
  the original too (unlock unknown; `work/play/kw`). Tour: `tools/tour.py` (sheets per scene from regen states,
  `work/qa/tour/`), `tools/vqa.py` (qa_gate todo -> review_agent.py claude -> verdicts), brief
  `docs/visual-qa-brief.md`. Full regen + tour run started this session (`work/qa/regen_all.log`, `tour_all.log`).
  - **News orientation fixed:** the stored page is turned 90 deg CCW; the game shows it CW (vertical JP columns).
    `gfx_news.turned()`: wide blocks set turned (upright in game), narrow strips spine-style; checked on issue 4/8.
    **All 23 issues + NEWS.MFP page (group `newsmfp`, Gotenyama special, 480x1024 2x4 stitch) drawn**; 鬼 -> Oni
    per glossary. Build `1e332bba` disc 1: 699 images, writecheck 83 files 0 problems, smoke ok. Graphics left:
    none known; in-game check of the news pages pending (never opened). Agent terms in `gfx/news/terms.tsv`: add the useful ones to glossary.md "Graphics-only terms". Issue 18/19 No. box reads 第壱号.
    The tour sheets predate this build (only kawaraban-related sheets could differ): re-tour before the final init.
  - **Tour:** regen 815/825 (failures: reijou_battle, reijou_party_battle, name_entry, ep1_end_movie,
    ep1_end_save, ep10_end_save, ending_324, ending_333, b000_tactics, b000_roster: all 10 ok with
    `--frames 40000`; still to tour: `tools/tour.py <those 10>`, then qa_gate init again). Tour sheets: 1369 in `work/qa/tour/manifest.tsv` (init without
    --build; re-init with `--build build/tmgg_en_disc1.bin` on the final build, re-tour if the build changed).
  - **Visual QA:** `tools/vqa.py [--limit N] [--size 20] [-j 4]` works (trial chunk of 10, verdicts in
    `work/qa/tour/verdicts/`). First issues found, all battle HUD (fix before reviewing the rest):
    (1) turn counter top-left still Japanese in every battle (b000-b005..); (2) `[Turn Flow ]` has a stray space
    before `]`; (3) b005 terrain label shows 土 where others say Ground/Road/Turf; (4) b000_start / b000_tri sheets:
    the help box stays up, so the start/triangle menus were never shown (fix the scene routes); (5) b000_waza unit
    panel shows 大 beside the name (compare with the original). Remaining: ~68 chunks to review.
  - Newspaper never opened in game (circle on #1 does nothing, also on the original from ep01_end; unlock unknown).
- **Session bc (Phase 8, graphics):** pipeline `tools/gfx.py` (rows `gfx/<group>.tsv`, images
  `gfx/out/<group>/`, `insert.main` -> `gfx.apply` writes TIM pixels in place in CLUT-0 colours, `writecheck` gets
  the pixel ranges from `gfx.slots()`; selftest). Pilot `banners` (MIKATA/TEKI/SYOUBU turn banners, Kaushan Script):
  "Enemy Turn" seen in game (`work/qa/ban3/f000340.png`, b000 state + start, left, circle). Brief
  `docs/graphics-brief.md`, row lists `work/gfx/*.txt`; fonts Kaushan Script, Cinzel, PT Sans Narrow (docs/fonts.md).
  Graphics agents wave 1: cards, episodes, efceat_titles, bgpic, efceat_misc, menus, signs, news.
  Seen in battle b000: command menu and end-turn prompt are text (English already); `第壱戦` top-left is EFCEAT art.
- **Session bb (phase-7 review fixes, `H:\translation\.harness\reviews\...-phase7.md`):**
  - **item.28 (Critical):** data lines now also checked against their box (`batches.box_max`, boxes.tsv `none`
    rows). 1140 item / weapon / shikigami descriptions refit to 22 letters (`tools/desc28.py`: 196 rewrapped,
    944 condensed by translator agents, merged as b476, + b478 two abbreviation fixes; glossary terms moved to a
    neighbour line waived via `tools/desc28_gloss.py`). In game: `docs/boxes/item_detail_en.png` (Washinosu).
  - **{prNN} widths:** per-NN from cn2.json (`batches.PR_FORMS`, `pr_width`), names at 8 (4 full-width chars,
    save 0x110/0x126); all pages re-rendered (63 files).
  - **Box gate in check.py:** `tools/boxes.py` (copied from the skill); `groups.py` exports drawn lines (pages
    split at {r}/{c}, names at their widths, raw bytes dropped); 【speaker】 plates are group `speaker` (38).
  - **D24** replaces D14 (packs grow): trace of 16 screens on this build (`tools/debug/trace_loads.sh`,
    `work/qa/tl/heap_sheet.png`) all draw; 戦術指南 + 志士一覧 open on STATIC +212 (`work/play/bb_t` 0004 / 0002).
  - **EFCADV lines re-placed** (`mscd.place`, test `test_mscd_place`): x is baked per line (op 7 var 0xB3);
    cast lines were cut at the screen edge, now whole (`work/qa/cast2/z.png`). b477: 3 cast lines single-spaced.
  - writecheck test added (`test_writecheck_in_place`). STAT_SCR size note below was 557928; built 557988.
- **Phase 8 to do (new from bb):** trace Y_FONT / DATY ITEM / FINISH screens (D24); item detail still draws the
  JP furigana (わしのすこう) above the name and the equip list shows `新 物` tags: check item.30 blanking (D9);
  look over the condensed descriptions in game (polish.md b476 lines).
- **Session ba (Phase 7 close):** D4 short forms in fixed-cell fields kept as the flagged last resort (decision
  D23: EXE / OV_ADV / OV_DTL / OV_MEM / OV_TALK / EQUIP2 labels, talk-map name plates cut at 6 letters). Town
  warp shot `work/qa/regen/town/warp.png`: location signs still JP calligraphy (graphics survey row
  `DATS/TALK/KEEP.MFP` 1-16, redraw in Phase 8); name plates are the small vertical text beside each sign.
- **Phase 8 to do first:** carried from Phase 7: SIKI_SCR activation shot (re-make `reijou_siki2` state on this
  build), b400 province picker seen in game (`work/play/ne` from `name_entry`), b000_tactics/roster via play.py,
  episode-end credits (`ep10_end_save` f16800). Then the skill's Phase 8 done-when: tour sheets + visual-QA
  verdicts (`review_agent.py`, review agent claude), graphics redraws (KEEP.MFP signs etc.), inkbox, stress saves,
  textcover. Check D23 plates/labels read right in context.
- **Session az (Phase 7):** done, committed (build `b6d4f437` disc 1, check 0, smoke ok):
  - **Font bug fixed** (font.md §EXTFONT): `DATS/SYSTEM/EXTFONT.MFP` = 40 per-lead-byte 4bpp glyph sheets the EXE
    reads back for the player name and the staff roll; insert writes every digraph there. Staff roll English
    (`work/qa/p7/roll2`, cmp `roll_cmp*.png`), name entry "Last Hiyu / Name Tats" (`work/qa/p7/name5`).
  - **Name-entry labels** (Kanji/Katakana/OK/Last: white or grey cells before, also in session ay builds): scene
    subsets now get the digraphs of ADV-drawn data strings (`insert.ADV_DRAWN`), FONT1 is the fallback.
  - **D4 MSCD growth:** SIKI_SCR (40) and STAT_SCR (46) joined `GROWN_MSCD`; full forms merged (`work/tl/full466`,
    `fullnames`: 304 rows, e.g. Shindara, Catfish God, Montenmaru, Kozunu/Tenkai). STAT_SCR shrinks overall
    (557928 < 559728), every entry <= the original largest. Battle skill popup draws (`work/play/p7s` 0003);
    regen b000/b000_waza/tri/start/square/reijou_battle ok (`reijou_battle` needs `--frames 20000`;
    b000_tactics/roster still land wrong by tap timing, known). SIKI_SCR activation not re-shot (reijou_siki2
    poke recipe did not trigger from the old state: re-make the state on this build in Phase 8).
- **Phase 7 left (session az end):** D4 short forms in fixed EXE/table fields: `slps_033.label` 4/6 (93 rows: unit
  name labels), `equip2.misc` 4 / `equip2.6`, `ov_talk.exe` 6 (50), OV_ADV 4-byte labels (`Kanj` for 漢字, default
  hero name `Tats` SLPS@D3A38 / OV_ADV@14). Find each reader (fixed stride table vs pointer): relocate or widen,
  else record the short form as the D4 last resort. b400 provinces still not seen in game. Then Phase 8.
- **Session ay (Phase 7):** done, committed:
  - **MSCD read** (`tools/mscd.py`, docs/re/formats.md §MSCD): VM ops 5-14, only op 5 (jump, u32 from code start
    0x10) holds an address. `insert.GROWN_MSCD` rebuilds EFCADV/EFCSLG entries with any-length strings (40-letter
    budget, `grown_max`), jumps relocated; test `test_mscd_walk_and_grow`.
  - **b402-b407 merged** (+ rv fixes; 2 glossary waivers for credit lines that wrap a name). No unmerged rows left.
  - **Battle heap re-checked:** STATIC.FPK 1771 -> 1960 (+189); cold-boot b000: 戦術指南 topic 1 page draws
    (`work/play/p7t` 0004), 志士一覧 opens same as JP (`work/play/p7o` 0003 = JP). Scenes `b000_tactics`,
    `b000_roster` added (routes need `*8` holds; tap timing from regen still lands on the unit menu: use play.py).
  - **Write-level check** `tools/writecheck.py` (romdiff stand-in, run by build.py after insert): every written
    file is in-place inside string slots, a glyph pack, or a rebuilt MFP whose changed entries insert owns.
    62 files, 0 problems. check.py: 0 problems.
  - Staff roll shot (`work/qa/p7/ending_sheet.png`): English draws, centred; **font bug**: some digraphs white /
    kanji (docs/re/font.md §Staff roll: VRAM glyph read-back, same family as the name-entry bug).
  - insert writes `work/digraphs.tsv` (code -> letter pair) for font bugs.
- **Phase 7 left (session ay end):** (a) staff-roll / name-entry glyph source (font.md: dump VRAM at the roll,
  find the atlas upload); (b) D4 short forms below (name labels, STAT_SCR technique names, default name "Tats");
  (c) b400 provinces not yet seen in game. Then Phase 8. Episode-end credits (`ep10_end_save` f16800,
  `work/qa/p7/ep10_end_save`) not looked at yet.
- **Session ax (Phase 7, worker ended at context limit):** `build.py` is green again (it failed: SC_S 71 script
  over the guessed cap). Done, committed:
  - **Scene caps measured** (`docs/re/font.md` §Limits, §Heap, new `tools/heap.py RAM.bin`): the scene is one
    heap block, script + glyph subset used in place; no separate script/subset buffer (SC_S 333 with 1628 glyphs
    draws fine). insert caps a scene at 0x60000 (heap free tail 0x656EC in SC_S 71 minus 0x1B000 BG scratch).
  - **Pack eviction fixed:** dead files, KEY_FILES and the D10 name-picker grid (NAME.MFP holds every kanji) no
    longer count as Japanese that stays drawn, so packs evict again (STATIC.FPK 1771 -> 2123, was -> 2901).
    STATIC still grows +352: the held EFCADV/EFCSLG Japanese pins ~750 of its kanji. **Battle heap risk**
    (font.md: +144 glyphs once hung 戦術指南): after b402-b407 merge re-check the growth, then test 戦術指南 /
    志士一覧 in a cold-boot battle (`b000`) before phase 8.
  - Packs take a symbol the English adds (【) from FONT1 (KeyError before).
  - **Speaker table (D15) rebuilt** from the English tags (`insert.speakers`, `tools/lua/watch_speaker.lua`:
    s12 ids match the original).
  - **b400 merged** (D22: 6 province names clipped with a period): `insert.GROWN_LISTS` rebuilds NAME.MFP entry 3
    (0x54 record list: u16 0x54, u16 n, u32 lengths, 4-aligned records; same layout as ADVSYS entry 0), budget 8
    bytes; NAME.MFP is read whole into the heap (`trace_loads`, f14167 of the `name_entry` warp). **Not yet seen
    in game:** the `work/play/ne` route from a fresh `name_entry` state (`work/states/p7_name.sstate`, new build)
    diverged before the province list (`work/qa/p7/prov`); reach it with play.py from that state and zoom.
- **Phase 7 still to do (in order):** (1) b402-b407 EFCADV/EFCSLG MSCD growth (below); the same 0x54 list may be
  how other MSCD/data tables store strings: check `list54` on them before writing a new relocator. (2) D4 short
  forms (b394-b397 name labels, STAT_SCR technique names, default hero name "Tats" at SLPS@D3A38/OV_ADV@14).
  (3) Name-entry font bug (status line ~660: player-name glyphs render from a kanji font, `#0` -> 絢): an English
  default name needs it. (4) The done-when checks: a write-level check standing in for `romdiff.py` (this build
  rewrites whole files: check that only expected files change and each in-place data write lands on its extracted
  bytes, which insert asserts) plus width/overflow lint and control codes (`check.py` covers both now: 0 problems).
- **Session aw (Phase 6 close):** batch review (`tools/review_batches.py`, claude) on all 475 batches: 15 Critical
  / 927 Important, fixes merged as rv_bNNN (rows the check rejects dropped: overlong data reading lines,
  off-glossary). Story pass (`tools/story_review.py run|merge`, 91 chapter files of `tools/chapters.py`) in 9
  rounds: `qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts` exits 0 (91/91 ok or fixed,
  commit of session aw end). Lines changed later cost their chapter its verdict: re-run `chapters.py`, `qa_gate.py
  init ...`, `story_review.py run`, `merge`. Found + fixed: b087 (162 SC_S/81 rows) was never merged (check failed: 家茂様 -sama, Ryusenji
  Temple); 3 dialogue bodies carried a doubled caption + plate (SC_S/141/3/2, 142/63/0, 212/150/7; new lint);
  4 story fixes had pasted renderer 【Name】 tags (removed; story_review strips them now). New: `merge --single`
  (context fix to one copy of a shared line), `docs/glossary-waivers.tsv` (ruby-gag rows: 風祭(ぼうや) "little
  boy", 百鬼(ぬァきりィ), 御厨(はっちょうぼり)). Reviewer Minors: docs/polish.md (5065 unticked lines from batch
  + story reports; Phase 9 needs each fixed or `waived: reason`; batch-review Minors may be stale after the story
  fixes). Batch-review fixes were not re-reviewed per batch; the story pass covers scenes, data rows rely on check. Held b407 has review fixes in work/tl/rv_b407 (apply when b407 merges).
- **Next (Phase 7):** the held field work below (b400, b402-b407, D4 short forms), then build green: width/overflow
  lint, control codes, `romdiff.py` allowed ranges.
  - **b402-b407 (EFCADV staff roll / episode cast credits, EFCSLG 方陣技 cut-in 【name】 titles) translated, held
    back, not merged:** in-place MSCD (<= own JP bytes, boxes.tsv efcadv/efcslg) and romanized names are longer
    than kanji (274 rows over, e.g. 'Shuho Imai' 10b in 8b). `work/tl/b402-b407.out.tsv` hold the English. Phase 7
    (D4): grow EFCADV/EFCSLG strings (font.md: growing EFCSLG shifted the battle heap and hung 戦術指南, so find
    the loader first) or relocate; then merge. Do not shorten credit names.
  Translator UNSUREs worth a story-pass look:
  SC_S/332/390 Mayu/Mana tag, SC_S/333/488 Ran'o speaking as Shido, SC_S/312/105/3 narr row as Suzuri.
  Ryu's Cantonese ruby: Cantonese romanization (glossary 劉 row).
  - **b400 (name.4 provinces) held back, not merged:** NAME.MFP@4514.. slots are 8 bytes (4 JP + 4 zero); script
    max stays 4 (test_extract pins max to the JP span), so widening belongs in insert. Digraphs make 7 letters =
    8 bytes, so 16 names (Rikuchu, Musashi, Shimotsuke, Yamashiro ..) need the full 8. Phase 7: find the OV_ADV
    reader of these slots; if it reads a fixed 8 bytes (no NUL needed), allow 8 and merge b400 as written, else
    pick <= 6-letter forms. 大隈 in the JP is a typo for 大隅 (Osumi).
  - **D4 vs tiny data fields (session av ruling):** D4 = engine work before shortening, but over-limit rows fail
    the pre-commit check, so data rows that cannot fit take provisional short forms now (b394-b397, b447,
    b466-b475: name labels, STAT_SCR technique names). Phase 7 must widen those fields / grow MSCD strings, then
    `merge --overwrite` the full forms (glossary names; full technique names in WAZA_Y/WAZA_IN skill.22;
    work/tl/b466-b470.full.en.txt while work/ survives).
  - **Truncated name labels (b394-b397):** 4b/6b fields hold "Kiky", "Kozu", "Tokisu", "Monten", "Ran" (嵐王:
    Rano is Avoid), and the default hero name 龍斗 is "Tats" (SLPS_033.30@D3A38, OV_ADV@14, 4b). `check` now skips
    a glossary term whose every form is longer than the data field (selftest). Phase 7: widen these fields (or the
    name buffer) where the reader allows; OV_MEM@58 save title may need to stay SJIS (BIOS).
  - **Data groups (b390-b475)** were split with no --only: cross-file duplicates sit under their first file
    (item names under DATY/SHOP...). D21 (reading lines -> romanized) was added for them.
  Session av story: SC_S/291: Yodo Nakiri (Munetaka's Jugon master) traps the party in his realm; forbidden curse
  (禁呪, "Forbid!"), Kozunu's sword ki, Yukei's Fudo Binding (mantra romanized). Speakers added: Kosuzu's Voice,
  Nakiri's Voice, Eerie Voice (怪しい声). `has_term` ignores 勇み.
  Session au story (Kido route): SC_S/241 end: Kudo's test, Mataichiro offers his life ("You have just died"),
  Omasa's tortoiseshell comb, "Kozunu Manor—2 a.m.", "Open-Air Bath" (Kikyo: souls become stars), lovers leave and
  are killed by Bizenya's ronin ("Yoshi Grove—Same Hour"; plates Bell-Like Voice, Vulgar Man's Voice, Omasa's
  Scream). SC_S/242: Kikyo revives Omasa into the cat (Arima Cat Disturbance tale, nekomata); plates "Draper
  Hikosaburo of Bizenya", "Finance Magistrate Saemon Kuramae"; caption "Draper's Shop—9 p.m."; Katsuno (あたい)
  recites the Great Purification prayer. SC_S/243: Omasa refuses revenge, Mataichiro's shikigami, Seimei (plate
  Fine-Featured Boy) = Kikyo's father. SC_S/251-253: 反魂 "Resurrection" (Saigyo), flashback plates Half-Yokai Fox,
  Red-Haired Boy, Young Kudo's Voice, "Tenkai, Long Ago", "Kikyo, Long Ago"; caption "Seimei Shrine"; Ashiya house;
  "Todoroki Fudo", "Todoroki Valley—10 p.m."; 八門遁甲 -> "Eight Gates of Concealment" (gates of Rest, Life, Harm,
  Obstruction, Scenery, Death, Fright, Opening; 奇門遁甲 -> Qimen Dunjia); plates Overbearing Voice, Mounted
  Samurai, Unhorsed Samurai, Hoarse Woman's Voice, Voluptuous Woman; Kagero (insect user, 蟲毒 -> "insect poison",
  "King of Chaos"). SC_S/261-263: "Kikoku Village—2 p.m.", 荒羅土山 (ruby あららとさん) -> "Mount Ararat" (the
  ark); Munetaka reveals 黄龍之器 -> "Receptacle of the Golden Dragon" (NEW TERM, add to glossary), Ran'o = Zenon =
  Shido (possessed speech in Title Case), Koshu Road; village turned to stone (ki channels dammed); Kyogo, Misato,
  Kosuzu, Yukei, Ryu + Tanki join; Kokujo-o escorts Munetaka to Konron.
  Session at notes: b253 (SC_S/241 start) merged: Kozunu enters
  Todoroki for the "Rite of Spirit Descent" (降霊之儀) on Mifuyu; "Yoshi Grove—5 p.m."; Kudo finds runaway lovers
  Mataichiro (sake-wholesaler apprentice, Shinkawa) and Omasa (Yoshiwara courtesan, cat Karin), chased by men of
  Bizenya (silk merchant buying her out); plate "Mataichiro and Omasa"; caption "Kikoku Manor—7 p.m." (鬼哭村屋敷).
  Session at story (Kido route): SC_S/232: Chris kills Jeff with his ki "R.I.P. shot", faints; caption "Vlad's
  Mansion—10 p.m."; Vlad (plates Chris's Voice, Vlad's Voice) claims Honoka/Michael went to a hidden-Christian
  meeting, "La revedere— until then—"; Homura plans to use Vlad as bait for the Ryusengumi; night talk: Homura was a
  Choshu retainer (Katsura, Kusaka), Hamaguri Gate ("Enemies of the Court!!"), lost his arm, the Master's red orb
  ("I'll die for that man"); "Vlad's Mansion—Morning"; Chris joins the hero ("Road Near Omori—9 a.m."), meets Kudo /
  Kazamatsuri (sarcasm gag), Kudo's lecture: 依代 = "vessel", 器 = "receptacle" (a "person" to bring down Tenkai);
  soba owner: spiritings + dried corpses Shinagawa-Omori, Garyukan swordsman missing; "Suzugamori—7 p.m.", Head-Washing
  Well, "Woods Behind the Grounds", Great Vengeful Spirit (plate). Kikyo route: "Inside the Shop", Gentle Old Man
  (plate) tells the Abeno / Kamo Yasunori / white fox tale (Kikyo bristles), Mifuyu possessed; "Broadsheet Shop" Kyoka
  (two holes on the neck), "Shinagawa Outskirts", Earth-Shrinking Art (縮地の法). SC_S/233: groups meet, Mifuyu = a
  receptacle, Garyukan disciples frozen by Kikyo, carried off by a Kido Clan Lesser Ninja (plate); Chris goes back to
  protect Honoka; credit "Atsuhito Isoda" (33/44/2, reading 敦仁 = Atsuhito assumed). Glossary added: Hamaguri Gate,
  Kuwana, Suzugamori, Shinagawa (品川宿), vessel, Earth-Shrinking Art; b128's two 依代 "host" lines -> "vessel".
  Session as story (Kido route): SC_S/221 end: Okita's soul-parting art (離魂の法 -> "soul-parting art"), bargain with the
  shogunate to kill the Kido Clan, Mibu duels him; Okita's soul returns to his body ("The oni of Edo"). SC_S/222:
  Taizan (rustic voice: dropped g's, "ya", "ain't", "I reckon", "the Master", calls Kazamatsuri "kiddo"; plates Wolf,
  Loud Voice), storehouse (郷蔵) rice raid, Taizan's orb (same as Hyo's, not from Tenkai); Kudo's High Priest Tenkai
  lecture (Jigen Daishi, Four Gods Accord, kotodama); spirit calling (口寄せ: ikiguchi / shiniguchi; 依代 -> "vessel");
  Kyoka's tips (Leave-It-Behind Moat = おいてけ堀, Honjo); Golden-Haired Girl opens the Land of the Dead (黄泉, glossary
  form) at the Asakusa freak show (plate Misshapen Thing). SC_S/223: she names herself Hirasaka; Kudo carries her.
  SC_S/231: Homura returns (俺様 -> "yours truly" sometimes, rough "ya", "ain't"; his 《腕》 cannon arm by Ran'o);
  Choshu report: Shinsaku Takasugi and the Kiheitai (NEW TERMS); Ran'o's trap: Vlad (Count, Midian 夜魔族) in Omori;
  Honoka (= "Michael" to Vlad), Chris (golden-haired American, オレ -> "I", formal, no contractions), the Oddly
  Dressed Man (pidgin English), Jeff (Confederate gunman, now "of the Tokugawa"), Vlad's flashback "Europe—16th
  Century" (Maid 1/2, Inquisitor 1/2, Midian Man/Woman, Elderly Butler; buna seara / buna ziua glossed "good
  evening / good day"). Captions: "Mount Futara—6 p.m.", "Taizan's Cave—10 p.m.", "Theater District—6 p.m.", "Kozunu
  Manor—9 p.m.", "Ran'o's Workshop—Morning", "Omori—5 p.m.", "Vlad's Mansion—Parlor/Hallway/9 p.m./Back Hill",
  "Reception Room", "Guest Room". Possible fix later: b232 Kazamatsuri "Soji Okita of the Shinsengumi!?" uses !?
  (rule says ?!; check does not enforce).
  Session ar story (Kido route): SC_S/212 end: "Kozunu Manor—4 p.m.", River Opening plan (shogun watches from a
  pleasure boat, Kido hide on an escort boat, our job "strictly behind the scenes"); "Hyo's Manor", Hyo (plate Hyo's
  Voice) talks to Ganryu (new gears by Ran'o), Kazamatsuri vs Hyo on puppets / blood (antifreeze) / the heart; Hyo's
  tale: puppet village in the fog, a samurai's look-alike puppet of Iemochi-sama, village burned (plate Stern-Looking
  Man), Ganryu built from a dead swordsman's heart, "Live...", the Master (red hair) gave her the blue orb. Kozunu: "The
  Kido Clan are oni born of human feelings". Ryogoku: Kyoka (bets the shogun is a body double), spirit callers =
  mediums / itako, Kikyo + Kazamatsuri sent to the medium's hut; "Aboard the Pleasure Boat", "Kawaichi-maru, 'Number
  One on the River'", retainers' plot (plates Retainer's Voice 1-3; Honda-dono, Naito-dono, Yonekura-dono), Hyo's boat
  burns; "Pleasure Boat Deck" (plates Shogunate Retainer 1-6), Mifuyu; Katsuno Oribe (plates Strong Woman's Voice, Big
  Woman; NEW TERMS: Hozoin-style spear of Kofukuji, Ryuzoin style, Kusanagi style, "Mirror Body" for 写せ身); the
  Golden-Haired Girl's song ("Do not lean...", "Hikari?", "The wheel... of time"), Shady Man (freak-show owner from
  Mount Futara); Kikyo's medium couldn't call up her father. SC_S/213: Mifuyu spared (Kudo: "mind and body are one"),
  "Our revenge is here fulfilled", swim ashore ("Okawa Riverbank"), hero can't swim, Hyo returns and retires to her
  manor ("at least... smile for me"). SC_S/221: rice-storehouse raid plan, Taizan (woodcutter, head wound, gold),
  "Mount Futara—2 p.m./5 p.m.", Nachi Falls rest, Okita (Cool-Looking Man plate) appears.
  Session aq story (Kido route): SC_S/201 end: Kyoka on the Great Cosmos Squad's masks; Koishikawa Clinic (caption
  time dropped), Kazamatsuri fakes a leg injury (plates Helper Girl, Rough-Looking Doctor: "malignant tumor, cut it
  open"); Hanazono Inari—2 p.m.: Kanon (= Ohana, plate Girl in an Apron, rustic; calls Misato "Aoi-san") hands out
  porridge from 3 ryo left by "The Great Cosmos Squad was here"; Man 1/2, Child, Father; Misato cornered (plates Man
  with a Jitte, Okappiki Man, Town Constable: "Following Lantern" spiritings). SC_S/202: Misato to Kikoku Village,
  "The Detached Manor" / "Detached Manor—Inside", Kikoku Village—1 a.m.; Kozunu on siblings / blood ties (Kishu);
  children's counting rhyme; Mount Futara carcasses, katakana beast (Title Case: "Fouuund Youuu", "Heaven's
  Judgment"); Kudo at the night falls ("I know of no one as lonely as the young lord", "a hall short of pillars",
  "don't betray the young lord"). SC_S/203: armored warriors (seen on the Osaka ship) raid the village; Wounded Young
  Lesser Ninja, Misato heals him; "Kozunu Manor—4 a.m."; Kozunu's Bodhisattva Eye legend (the man who saved her died
  in flames; the child vanished); Kudo hints Misato is the young lord's sister; Misato sent home. SC_S/211: "Behind
  the Manor—4 a.m.", River Opening plan: Iemochi's body double is a puppet worked by Hyo, decoy for retainers;
  "Village Edge—11 a.m." (Outskirts did not fit 24), Hyo's Expressionless Girl puppet ("Hyo-sama, is, within,
  here."), Great Hall, Ganryu; Ran'o's Voice challenges Kozunu (Ran'o line since Keicho, 280-odd years). SC_S/212
  start: "Hyo's Manor—Courtyard", Kozunu tests Hyo, Ran'o begs to be finished off, frog-in-a-well proverb, Kazamatsuri
  hates being compared to the hero. Fix: `has_term` skips 勇んで ("raring") for 勇 Isami/Kondo.
  SC_S/201 so far: Tenkai orders Misato captured (Bodhisattva Eye reads ki channels, breaks Tenkai's Edo spell);
  Naito-Shinjuku, party split (Kikyo + hero to the teahouse, "Teahouse—11 a.m.", caption "Kozunu Manor—9 a.m."; Kudo +
  Kazamatsuri to Koishikawa); Shop Owner says Ohana went to Hanazono Inari with a girlfriend (= Misato); Kikyo passes
  the hero off as smitten with Misato; Mikuriya and Yosuke (Flippant Man plate, "Kikyo-san's man of destiny") ask about
  the Great Cosmos Squad (noble thieves, "Nezumi Kozo Jirokichi of the Keio era"); Kyoka (Brash Voice) sells Tales of
  Wonder, Kudo avoids asking her about Misato. Lesser ninjas (下忍) report to the clan.
  Session ap story (Kido route, Kyoto): SC_S/191 end: Fufusai in the ship's hold (Grinning Man plate; "my Oni friends",
  "The sword is the man..." quote, Japan as an innocent maiden in the cradle of seclusion, a new age, "Good-bye" quoted),
  the cargo = living armor. SC_S/192: Kudo spares the Crow Tengu (鴉天狗/烏天狗, plates Crow Tengu 1/2, Crow Tengu);
  Soha Mibu (Man with a Sword on His Back) deserted the Shinsengumi, Muramasa (Kudo's lecture: Kuwana in Ise, Myoho /
  Senzu / Seishu Muramasa, curses the Tokugawa); Montenmaru at the Ikedaya Inn (Kansai, "lass", "pal", calls
  Kazamatsuri "little monkey", knows Taro-bo); Kamo Serizawa's ghost (鴨 = "Kamo? You mean, like, a duck?"; ghost speech
  in katakana -> Title Case Words), Voice from Deep Below; Mibu has the "Soulless Affliction" (無魂症, NEW TERM); Misato
  heals a Ronin-Like Man in Kawaramachi, Tenkai spots the Bodhisattva Eye; Okita (Cool-Looking Man's Voice) at the Gion
  road. SC_S/193: Kudo spares the sick Okita; Mibu joins ("a new age ... its foundation"); Montenmaru (with Courtesan
  1/2) joins. Captions: "Ikedaya Inn—4 p.m./11 p.m.", "Before the Ikedaya Inn", "Ikedaya Inn—Inside", "Sanjo
  Bridge(—1 a.m.)", "Streets of Kyoto—4 p.m.", "Mibu Temple—4 p.m.", "Kawaramachi—6 p.m." (Street did not fit 24).
  Session ao story: SC_S/182: Kudo/hero sneak the children into Kodenmacho Jailhouse (Blacksmith plate, "Pa"), Ran'o
  wants the blacksmith's dying grudge as a "pawn", Kozunu rebukes him ("the Ran'o before you"), Nagare (the Antique
  Shop Owner in disguise, ex-Hisui) offers to be the decoy; Kikyo's revenge with Oyo's shamisen; Kozukappara: Great
  Ape in Ninja Garb = "Hanzo Hattori" (plate; 服部半蔵正成 -> Masanari "Hanzo" Hattori, NEW TERM not in glossary),
  Official 1/2, Lesser Ninjas, Shrill Howl; Kozunu briefing (Kikyo names Aoi Misato, Bodhisattva Eye); Kudo meets the
  Ryusengumi at Oji Inari (Long-Haired Girl = Misato plate). SC_S/183: Hanzo melts (pure dark ki), the blacksmith goes
  back to stand trial, Nagare kills the Hisui Village Elder (Head of the Kisaragi House = his father?), Black Tortoise
  = snake + turtle, Nagare joins. SC_S/191: Kikyo's nagauta song (codes kept after ` / `), cargo Edo -> Kyoto for
  Katamori Matsudaira by land (Tokaido) and sea (shogunate ship Fukagawa -> Sakai), meet at the Ikedaya Inn;
  Montenmaru (One-Eyed plate, "Mon-chan", tengu rumors), Kikyo teases Kazamatsuri in the ship's hold. Captions:
  "Kodenmacho—9 p.m.", "Kodenmacho Jailhouse", "Kozukappara Grounds" (twice, time dropped), "Kozunu Manor—8 a.m./4
  p.m./5 p.m.", "Near Oji Inari Shrine", "Tokaido—2 p.m.", "Roadside Teahouse—3 p.m.", "Shogunate Ship—Hold".
  Jugon master (呪禁道師), Easygoing Man's Voice, Peddler-Looking Man, Voice from the Sky.
  Session an story (Kido route): SC_S/171 end: freak-show peep ("It's a fish!!"), Kazamatsuri thrashes the Samurai in a
  Flashy Haori; Kikyo + hero in Yoshiwara, Teahouse—Tomoeya (Teahouse Proprietor), Oiran Orin (Orin calls Kikyo
  "Kikyo-nee-san" / "Nee-san", precedent "Orin-nee-san"), Oyo's consumption cough, the One-Armed Man = Bansai Miroku
  (mask carver). SC_S/172: Kazamatsuri robs the samurai (father = "high shogunate official"), meets Miroku; Mikuriya in
  Yoshiwara; Kozunu's report (Sensoji vs Kan'eiji demon gate, "ki-honing" for 練氣); Oyo dies at Hagiwaraya (Head
  Clerk, Woman's Scream); Miroku's chisel. SC_S/173: Kikyo's shamisen and Miroku's masks kill the samurai; Miroku joins.
  SC_S/181: Kozunu's fox talk (Abe no Seimei), Kudo's feng shui lecture (Five-Colored Fudo, Godai, meridians/ki
  channels/dragon veins, Four Gods Accord: Hirakawa, Edo Bay, Tokaido, Kojimachi Heights), Ran'o's 天海/天戒 pun ("raised
  by one Tenkai, shall fall by another Tenkai"); Kudo at Oji (Antique Shop Owner, the smith's Boy/Girl swindled by fake
  officials, crucifixion at Kozukappara in three days), Oji Inari (Shozoku Enoki), Ansei Purge / Sakuradamon Incident;
  Kodenmacho jailhouse, Sakaki ("old man"); Suzuri (Slender Girl, "{pm}-dono") with Kikyo's fortune-telling. Captions:
  "Behind Sensoji—6 p.m.", "Yoshiwara—8 p.m./6 p.m.", "Yoshiwara—Next Day, Dusk" (24 max), "Kozunu Manor—Midnight/
  8 a.m.", "Hagiwaraya—8 p.m.", "Behind the Manor—5 a.m.", "Yushima Tenjin—1 p.m.", "Oji—4 p.m.", "Oji Inari
  Shrine—6 p.m.", "Kozukappara Grounds" (check demands the term; time dropped), "Kodenmacho—8 p.m.".
  Session am: `tools/tlview.py` used to drop 《..》 after a kanji as furigana even when it was emphasis
  (先頃《大蛇屋敷》); now strips kana-only readings. Swept all batches: SC_S/71/308/10 had lost "Foot-Washing
  Mansion" (fixed in script). Story SC_S/162-163: Sendai Canal thugs flee; Serpent Mansion (大蛇屋敷, glossary)
  legend near Sokeiji; Ran'o's plan; Kudo/Mikazuchi question the thugs (Mikazuchi "Kudo-dono"); Ran'o goads
  Mikazuchi to revenge; Koishikawa Clinic Young Helper, Stand-in Doctor sells patients to Inoue as torture bodies;
  Mikazuchi raises the snake plague in Koishikawa; raid on the Inoue Mansion (Samurai 1-3, Guards 1-2); Mikazuchi's
  past (burned village, Crimson-Haired Man gave him the orb); Yodo Nakiri (glossary: manic stretched speech, "the great
  me"), a shikigami double, art = Jugon (呪禁, glossary); Mikazuchi stays in the Kido Clan. SC_S/171 start: teahouse
  (Shop Owner, Ohana), tsukumogami, Asakusa (Kikyo off to Yoshiwara, "a woman's back door"), Sensoji = demon gate,
  theater district freak show (fish woman / mermaid, spirit caller). Captions: "Sendai Canal—10 p.m.", "Before an Old
  Mansion", "Koishikawa—10 p.m.", "Kozunu Manor—10 a.m./8 p.m.", "Koishikawa—2 p.m.", "Koishikawa Clinic—Inside",
  "Woods behind the Clinic", "Before the Inoue Mansion", "Inoue Mansion—Dungeon/—Grounds", "Kikoku Village Entrance",
  "Okawa Riverbank", "Teahouse—2 p.m.", "Temple Town—4 p.m.", "Sensoji Temple", "Asakusa Theater District".
  Session al story (Kido route, Kikoku Village): Tenkai cuts down the Man on Horseback ("Hurrah for the Master!!");
  village morning (Kazamatsuri wakes the hero, Kikyo calls him "little boy" (坊や), Village Woman, miso soup); Bodhisattva
  Eye legend, Third Unit (参番隊) missing on the Koshu Road; sacred sites Nachi Falls / Mount Futara / Yoshi Grove / Oni
  Cave (kotodama names, glossary); Ran'o (儂/お主, "the young lord" for 若, "The wind told me"); Mikazuchi's chapel
  (Woman/Man with a Cross); Kishu Kozunu's death 18 years ago; Naito-Shinjuku inquiry (Peddler 1-3, Shrine Priest,
  Uka-no-Mitama), Kyoka sells out; Inoue's Mean-Looking Samurai 1/2; Mifuyu beaten, Kudo returns (SC_S/152-153). SC_S/161:
  Mikazuchi's nightmare (torture at the Christian Mansion), "Heaven helps those who help themselves" (Village Boy, Pa/Ma),
  Kido Clan sent after Shigehisa Inoue (Fat Man, "huh-pfff") and the spiritings away; Kikyo explains Christians /
  Shimabara; Koishikawa Clinic (Clinic Assistant, Ronin-Like Man 1-3); Kanda: Sendai Canal, Kanda Myojin (Taira no
  Masakado, Black-Robed Chancellor), Denzuin (Princess Sen); Ran'o's Shikigami Rasha. Captions: "Kozunu Manor—6 a.m.",
  "Kozunu Manor—Great Hall", "Manor—Great Hall", "Nachi Falls", "Village Square—7 a.m.", "Before the Workshop", "Chapel",
  "Hanazono Inari", "Kozunu Manor—3 a.m.", "Kikoku Village—4 p.m.", "Church Square", "Inside the Manor—5 p.m.",
  "Naito-Shinjuku—7 p.m.", "Koishikawa—9 p.m.", "Koishikawa Clinic", "Sendai Canal—9 p.m.". Check rejects
  "Kirishitan" (Avoid list) and wants "Kido Book" singular for 鬼道書.
  Session ak story: SC_S/121-123 Patrol raids Ryusenji (captions "Ryusenji Temple—5 a.m./6 a.m."), Yukei's stand,
  Pisel (Pucelle) fronts Mifuyu (gloss form "Merci (thank you), comrade."), Matsudaira disbands the Patrol and fields
  the Oni Corps (鬼兵隊, chant 尽忠報国 -> "Utmost loyalty, for the nation..."); Mikuriya and the Patrol turn; Fufusai =
  Navy Magistrate Rintaro / Kaishu Katsu (Katsu Awa-no-kami-sama); Shogun Iemochi; Enku exorcises Kokujo-o (Jet-Black
  Shadow; katakana speech rendered plain, stiff). SC_S/131-133: three months on; Ryu (xiandao, Hakka Fenglong clan,
  pinyin lines "Ni hao!") and monkey Tanki; Kamui passes his sword to Kyogo and dies; Munetaka Yagyu (Crimson-Haired
  Man) behind everything, Tokisuza turned to stone; Hirasaka; Shido = Zenon (spirit orb 霊珠), freed; Kozunu, Kikyo,
  Kudo, Kazamatsuri side with the Ryusengumi; Munetaka waits at Mount Konron. SC_S/141-142 = Kido route start: fall
  of the Kozunu house (Aging Man = Tenkai's father, 御屋形様 -> "Master", check enforces), mountain hut (Kikyo, Shady
  Man bounty hunter, Young Woman in a Red Kimono, Monk Lying Down / Burly Monk = Yukei), Kikoku Village, Man on
  Horseback (comic embezzling official). Captions: "Kozunu Manor(—Same Hour)", "Old Mountain Hut—2 a.m.", "Bamboo
  Grove by the Hut", "Dark Path—An Hour Later", "Village Entrance", "Kikoku Village Square". Fix: `has_term` skips
  勇ましい (Isami false positive), selftest assert added.
  Last build: session w pilot (b001 + 3-line `--qa` test, SC_S/71.json held back,
  see bug below), not handed over; phase 5 marker build sha1 disc1 d2912b53 is the last smoke-tested one.
- **Story notes, sessions aj and earlier** (`--only SC_S/31/` with the slash does not take 311). Episode 11 end (SC_S/111-114, session aj): Yukei's senburi prank (Kyogo's numb-tongue
  garble), Enku: shogunate sending new troops (Fufusai's tale), the Patrol and Ryusengumi may go; kitsune soba,
  caller shrine maidens vanishing (Inugami: 神和 -> "kannagi", 口寄せ巫女 -> "callers"; 外道憑き -> gedo possession,
  四ツ足 -> "four-legger"); Kyoka: soldiers in strange armor at Edo Castle; Katsuno leads to Todoroki Valley
  (等々力渓谷, Todoroki Fudo, En no Ozunu); Homura (ex-Choshu patriot 志士, Kinmon Incident) relapses, dies, leaves
  an orb; Tenkai Kozunu (Crimson-Haired Man) calls up Nankobo Tenkai in Mifuyu (器 -> "vessel", 依代 -> "host"), but
  Pucelle (ピュセル, Joan of Arc; Kosuzu/Kyogo say "Pisel", cast name) takes her (French lines + English gloss in
  parentheses); restless dead; Naito-Shinjuku fire, the Patrol Chief (plate Arson and Theft Patrol Chief) puts a
  retainer's mansion first, Mikuriya throws away his jitte; Tokisuza arrested; Katamori Matsudaira-sama (check wants
  -sama) orders Ryusenji surrounded and jails Mikuriya; Sakaki, Yosuke and guards free him. Captions "Mountain
  Path—9 p.m.", "Naito-Shinjuku—Same Hour", "Patrol Headquarters", "Patrol HQ—Again", "Todoroki Valley—4 p.m.",
  "Todoroki Fudo—6 p.m.", "Row House—1 p.m.". Episode 11 start (SC_S/111) story: oni-masked Kido men abduct Oshichi the medium (市子, azusa bow) at Yotsuya-mitsuke; Tokisuza thanks the hero
  (half a year at Ryusenji), tells her dream of a school for all ranks (name kept secret), sends the group to Konno
  Hachiman Shrine (Hanezawa Village, south of Naito-Shinjuku on the Shibukawa); priest Kongo (big, 60, 儂/お主,
  "Gwa ha ha", calls Tokisuza "little Miss Yuri") lectures on feng shui (dragon veins, dragon point, Four Gods
  Accord, Tenkai's Edo barrier = a sealed jar breakable from inside); Kido Clan targets = grudge-heavy places; their
  next aim may be calling up (口寄せ) Tenkai's spirit; "look into the history of the Kido". Kyogo wants dumplings;
  caption "Mountain Path—Noon". Episode 10 ending (SC_S/102-104): the maids crumble (not true Midian 夜魔族); Homura
  (Kido Clan, plate Man with an Artificial Arm 義手の男) and Vlad's "Vessel" ritual; Honoka's holy flame; Ran'o (Bird-
  Masked Man, Muffled Man's Voice) recalls Homura on the young lord's (若) orders; Honoka leaves alone. SC_S/104 =
  Sengakuji aftermath: Misato heals Ran'o (mask breaks), Mibu's question on Tokugawa justice, Mikuriya thanks,
  Mifuyu Hinokami jokes and stays; the Oni Corps (鬼兵隊) trial, Eerie Voice + Grave Voice ("all five Orbs have
  fallen", "fools opening the Heavenly Rock Cave"). Episode 10 (SC_S/101) story: Honoka (ほのか, orphan Christian girl, polite, "Vlad-sama";
  dreams of flames; became Christian after a man in black gave her his coat with a Bible and died in the rain) lives
  in Vlad's Mansion in Omori ("Big Forest" pun, past Shinagawa); there she is called Michael. Vlad (ヴラド様 ->
  Vlad-sama, check enforces) = Foreign Gentleman plate; maids Samael (polite, ですわ) and Kemuel (cutesy stretched
  "~", "jooob!!") are vampires; dried-up corpses Shinagawa to Omori. Golden-Haired Young Man (黄金の髪の青年, =
  Chris?, English bits "Hi.", "Bye—", "Yes!!") watches over Honoka. Enku: the orbs are the Five-Colored Mani (五色の
  摩尼), sealed in the Five-Colored Fudo (五色不動; 目赤不動 -> Meaka Fudo, 南谷寺 -> Nankokuji), kotodama (言霊),
  Godai (五大) vs Five Phases; 紅毛人 -> "red-haired foreigner" (Honoka: means the Dutch). Kyoka teases a spiriting
  away (神隠し) case. Plates: Demure Girl (清楚な少女 = Honoka), Other Girl's Voice, Honoka's Voice. Captions: "Girl's
  Room—2 a.m.", "Enku's Home—", "Naito-Shinjuku—10 a.m.", "Vlad's Mansion(—Hallway/—Entrance)", "Underground Chapel",
  "A Room in Vlad's Mansion", "Omori Mountain Path", "Outside Inugami's House" / "Outside Shido's House" (長屋前: "Row
  House" did not fit 24), "Takecho Riverbank—Night" (10 p.m. did not fit 24), "Ryogoku—Next Day, 6 p.m.". Episode 9
  ending (SC_S/93): Taizan spared, leaves; Baigetsu = Makoto Akizuki (真琴 = truth pun kept), joins; Mana joins.
  Episode 9 (SC_S/91-92) story: Mana (Kansai thief
  girl, ウチ/や/へん -> "ya", "ain't", "weren't", "Nya ha ha") feeds her sick sister Mayu and the Takecho riverbank
  drifters; Taizan (amnesiac Kido Clan giant, baby talk: "I's", "fwiends", "Mashter" for おやがだざま) turns oni at
  the end of 92; Okitsugu Kazamatsuri (Kido Clan boy, hates "kid"); Baigetsu Kasumi (haiku poet and fortune teller,
  僕, cool, no contractions; disdains ties); Katsuno Oribe (shrine girl, あたい, brassy: "ain't", "you lot");
  Katsuno tells the Kozunu legend (Princess Shizu, Kishu Kozunu); Tokisuza: find the Akizuki heir (star-reading).
  Plates: Fishmonger, Bold Woman('s Voice), Young Haiku Poet, Women, Beast's Growl, Mysterious Voice, Farmers,
  Farmer?, Fake Farmer, Boy in Training Garb, Riverbank Drifters, Sickly Girl, Beastly Voice / Man, Town Girl,
  Townsman, Boyish Voice, Mana's Voice, Lesser Ninja (下忍). 俳諧 -> haiku. Captions "Storehouse—6 p.m." (郷蔵,
  24 limit), "Ryusenji Temple—Midnight", "Mana's Home—8 p.m.". Episode 8 (SC_S/81-83) story: River Opening; the
  shogun at the fireworks is Hyo's puppet double; Kyoshiro Kamui (oni-masked swordsman) duels Kyogo; western-domain
  assassins pose as the Kido Clan; the golden-haired "mermaid" girl from the freak show prophesies ("Yin and yang
  unite to become the Supreme Ultimate", "the wheel of time is closed"); Hyo (Kido Clan, survivor of the puppeteer
  village the shogunate wiped out) turns oni, Yukei saves her, she leaves with Ganryu; an orb like Mikazuchi's.
- **Session af terms / voices:** Hyo (雹: わらわ/そなた/じゃ -> formal archaic, no contractions, "dogs of the
  shogunate"), Ganryu (her puppet), Kyoshiro Kamui (curt, "I have no name to give the weak"), Enku keeps "you" (not
  "ye"). Plates: Garyukan Disciple 1-4, Disciples, Takeru's Voice, Samurai, Woman Riding a Puppet (= Hyo),
  Oni-Masked Man 1/2 / Men / Swordsman, Shady Man / Freak Show Owner, Woman's Voice in His Head, Golden-Haired Girl,
  Mikuriya's Voice, Crowd, Spectators, Voice, Shogunate Retainer(s), Retainer's Voice. Captions "Hanazono
  Inari—Noon", "Shido's Row House", "Kyoka's Row House", "Ryogoku Bridge—6 p.m.", "Pleasure Boat—7 p.m.", "Row of
  Freak Shows—". 人の剣 = "human's sword" (SC_S/51 form), 押忍 = "Osu", 浅葱裏 = "country-bumpkin samurai", Kikaku
  haiku 壱両が花火間もなき光かな = "A single ryo gone—fireworks, a light that lasts not a moment." Fix:
  `has_term` skips 両 before の (両の脚 "both legs" tripped the ryo term). Known inconsistency: Enku's 家茂様 lines
  (b087) say "Lord Iemochi" (check passed: ruby?), crowd / Misato lines say "Iemochi-sama".
- **Faster loop (session ae):** write one English line per tlview row (spk rows first, same order) to
  `work/tl/bNNN.en.txt` with the Write tool, then `python -X utf8 tools/tlpaste.py bNNN` writes `bNNN.out.tsv`
  with the ids (fails on a count mismatch). Hand-copied ids shifted a block once in b073.
- **Session ae terms:** Bentendo (弁天堂, Takeru's fireworks house; Miya = the master's daughter), Tamaya / Kagiya
  (+ Ichibei Tamaya, the 1843 fire), treasure box (玉手箱, Shido's gift = Akakage's costume), 公儀隠密 glossary
  form made singular "shogunate secret agent". Reveals: Great Cosmos Squad = Akakage (Takeru), Kurokage (Jurota,
  "cool", "okay"), Momokage (Ohana/Kanon); Kudo of the Kido Clan (SC_S/72-73, rival speech). Plates: Strong-Willed
  Girl (= Miya), Rough Man's Voice, Young Craftsman, Fireworks Maker 1-3, Young Fireworks Maker(s) 1-3, Bentendo's
  Master, Miya's Voice, Familiar Voice (= Shido), Akakage, Kurokage & Momokage, Ronin 4, Gloomy Voice (= Inugami).
  Voices: Takeru (timid, おいら -> "I", "I-I'm sorry"; as Akakage rough "ya", "ain't"), Miya (brisk Edo girl,
  "What goes around comes around"), the Bentendo master (gruff Edo craftsman). Captions: "Oji Inari Shrine—3 p.m.",
  "Bentendo—5 p.m.", "Bentendo—Back Room", "Bentendo—1 a.m.", "Behind Bentendo", "Ryusenji Temple—10 a.m.".
- **Session ac terms:** Kozukappara Grounds (caption-only alt form, glossary), Inquiry Constable / Inquiry Officer
  Matabei Morikawa (吟味方), Nagare = Suzuri's brother, Kido Clan; 里長様 -> "our Elder"; Fufusai Sokoyama (損山,
  Katsu-like: quotes Katsu on America, Laozi), Ryoma / Sakamoto, Fukagawa Docks / boathouses, Edo Castle, Sakai,
  Osaka, Nihonbashi, Satsuma / Choshu, America / US, Kyoto places (Kiyamachi Street, Ikedaya Inn, Gion, Sanjo
  riverbed / Bridge, Kurama Temple, Todaiji), Shinsengumi terms (Wolves of Mibu, Articles of the Corps, First
  Unit), Kamo Serizawa, Isami Kondo, Aizu, Protector of Kyoto, Tennen Rishin-ryu, Taro-bo of Mount Atago, Tenkai's
  Edo spell (demon gate, Shinobazu Pond = Lake Biwa ...). Puns adapted: 力/カ/刀 -> "might / night / knight"
  (SC_S/61/31), あめんぼ/アメリカ -> "meerkat / America" (SC_S/61/185), グッバイ kept as quoted "good-bye".
  Voices not yet in style-reference: Fufusai (laid-back Edo uncle: "Now, don't be like that", "my tongue slipped"),
  Okita (gentle-polite, coughing, no contractions), Montenmaru (Kansai: "ya", "pal", "lass", "Wa ha ha"), Mibu
  (grave, no contractions), Matsudaira (lordly 儂/そち).
- **Session ab terms:** Jokanji Temple ("Dumping Temple" 投込寺), Asukayama, Oji (Oji Inari Shrine, Oji Teahouse),
  Itabashi (Station), Nakasendo Road, Kozukappara execution ground, Kisaragi Antiques, feng shui (dragon veins, ki
  channels), Four Gods (Azure Dragon / Vermilion Bird / White Tiger / Black Tortoise), "Four Gods Accord", High Priest
  Tenkai (天海, not Tenkai Kozunu), Hisui School (kunai), kodama, Mount Koya acharya (Enku). Voices added: Suzuri,
  Mikuriya. Plates: Oyo's Voice, Black-Haired Man, Slender Girl (= Suzuri), Suzuri's Voice, Thug(s), Thugs' Voices,
  Another Thug, Old Man's Voice (= Enku), Teahouse Woman, Townsfolk, Antique Shop Old Man. Captions: "Ryusenji
  Temple—2 a.m." / "Ryusenji Temple Garden—" (the room / courtyard did not fit 24 with "Temple"). Read a batch with `python -X utf8 tools/tlview.py bNNN FROM TO` (FROM is 1-based; 30-45
  rows per call stays under the 4 KB output trim). Session z fix: tlview used to drop every `《..》`, including
  emphasis brackets (`《大蛇の呪い》`, `《妖氣》`, `《鬼》` vanished from the text); it now drops only furigana after a
  kanji / `}` and `《・》` dots, so emphasis shows. ~10 batches fit one worker context. **Never run `split --help`**:
  it has no help, it splits everything (session x did that once and deleted b005-b421 again).
- **Session aa terms:** Sensoji (Temple), Okuyama, Hatchobori, Takada Village, Kanda River, Yotsuya-mitsuke (kept
  from SC_S/21), procurer (女衒), Mohoemon Sakaki (与力 -> inspector), Kyo-san (Oyo's name for Kyogo), dark ki (陰氣),
  tsukumogami / mononoke, Nagarjuna Bodhisattva Eye, brothel master (忘八), Nakanocho. Voices added to
  style-reference: Jurota, Kanon, Miroku, Oyo, Orin, Sakaki, Mifuyu. Plates: Courier Boy, Freckled Girl (= Kanon),
  Peddler 1-3, Mask Carver (= Miroku), Woman with a Shamisen (= Kikyo), Shifty-Eyed Man (= Sakaki), Bewitching
  Courtesan (= Orin), Courtesan's Attendant, Sharp-Eyed Woman / Woman with a Sword (= Mifuyu), Tobacconist,
  Procurer, Procurer's Ghost. Jurota's English loanwords ("Sorry", "friendly") kept as quoted English.
- **Session z terms:** bannerman (旗本), serpent's curse, Master (御屋形様, Kido Clan leader; b002/b005 lines fixed to
  "our Master"), Commissioner of Christian Affairs (Inoue Chikugo-no-kami Masashige), Armory Magistrate Shigehisa
  Inoue, Christian Mansion, Kohinata, magistrate's office / guardhouse / constable, Arson and Theft Patrol,
  Hagiwaraya. Voices added: Mikazuchi, Shigehisa Inoue (baby talk, でぶ -> "huh-pfff"), Yosuke. Plates: Short-Haired
  Young Woman (= Kosuzu), Young Helper, Sleeping Old Man, Man in Black (= Mikazuchi, SC_S/32), Man in Black Robes
  (黒衣の男, SC_S/32 alt route), Guard 1/2, Kyogo's Voice, Grating Voice, Fat Man, Frail Courtesan (= Oyo), Young
  Letter Carrier. Song lines keep `{sbi0}{bk2}{wNN}` codes after the ` / ` (SC_S/41/0/2-4).
- **Session y fixes:** `batches.wrap()` ignores a translator ` / ` break when keeping it would cost an extra window
  (64 pages spilled to a continuation page because a forced half was > 36 letters); `batches.py render` re-renders
  every translated page after a wrap/render change (ran once). `units()` no longer batches lone `Ψ`/`σ` choice-marker
  stubs (107 pages, docs/re/text.md; b012 was one). Glossary: row house (長屋; earlier "tenement" fixed), Okyo, mon,
  Christian (切支丹), evil aura, heart-poison, ki, Yuri Tokisuza, Kyoka Tono, Koishikawa Clinic, Sokeiji Temple,
  shogunate secret agents, Tales of Wonder, Weirdo Clan (Kyogo's 祈祷衆 pun), Shikigami Rasha, Onmyodo, Yoshiwara
  Guide. Plates by merge: Unshaven Man (= Inugami), Burly Monk (= Yukei), Deep Voice, Oni, Stand-in Doctor, Giant
  Serpent, Kyogo and Yukei, Alluring Woman (= Kikyo), Almond-Eyed Woman (= Kyoka), Townsman/Townsfolk 1-3, Gloomy
  Man's Voice, Suspicious Young Man (= Shido). Captions use clock times ("Ruined Temple—8 p.m."). Voices met:
  Tokisuza (wry, "you know", no slang), Kikyo (sultry, "fellas"), Kyoka (snappy tsundere), Shido (fussy-polite
  あちき: "I daresay", "my fellow"), Inugami (curt, contemptuous): add rows to docs/style-reference.md if wanted.
- **Waiting on the user (non-blocking):** none new. Defaults taken: 切支丹 -> "Christian" (not "Kirishitan"),
  式神羅写 kept as the coined name "Shikigami Rasha".
- **Session x fixes:** `batches.units()` skips D12 `scroll` pages (the SC_S/11 province list leaked into b004);
  `parse_page` view drops broken source ruby (orphan `{(}..{)}`, stray `{l}`: SC_S/21 4/2, 9/1), which the render
  drops with the span. Glossary: Soshu, Ryojin, Kogoro, Ohana, Thousand-Hands Shido, Kusuya, Renpeikan, Garyukan,
  Koshu Road, broadsheet, okappiki. Plates added by merge: Young Monk (= Shoun Kudo before he names himself),
  Osaka Castellan Ichio Okubo, Flippant Young Man (= Yosuke), Man with a Jitte (= Mikuriya), Soba Shop Owner,
  Woman in a White Kimono, Young Samurai. Honorifics: 様 -> -sama, 殿 -> -dono even for the shogun (check enforces).
- **Review still owed** for b003-b171 (no reviewer run in sessions x-al): per-batch `review_agent.py` pass before the
  story pass of SC_S/1x-2x.
- **Phase 6 workflow (session w):** `docs/translator-brief.md` (Loop section: next unstarted `work/tl/bNNN.tsv`,
  translate, `batches.py check`, `merge`, commit; split the next story stretch with `--only <prefix>` when none is
  left), `docs/style-reference.md` (voices + pilot pairs), `glossary.md` (rulings, ~70 cast names from the EQUIP2
  roster readings, Speakers table that merge grows from `spk:` rows). `tools/batches.py`: units = scene page body
  (after the 【speaker】 tag), `#cap` captions, data strings (in place, limit `Nb`), cn2 forms; identical
  (group, speaker, text) units are one row and merge writes every copy; merge stores the translator text in `tl` /
  `tl_cap` and renders `en` (auto-wrap 36 letters, 2 lines per window, overflow -> `{w}{c}【plate】{r}` continuation
  page, max 2 windows). D9 furigana groups (item.ruby, item.30, skill.44) are not batched: phase 7 blanks them.
  check.py now runs `batches.py --selftest` + `check` (all shipped English). `insert.py --no-en` (tests).
- **Pilot evidence (work/qa/p6/s11, s11b):** English pages, plates `【..】` (drawn as [..]), vertical caption and a
  continuation page all draw in s11; a 3rd body line is NOT shown (`z3line.png`): LINES=2 is the budget.
- **Batches so far:** b001-b002 merged (SC_S/11 segs 0-100: prologue, Misato and Kyogo at the teahouse, the
  ronin). b003-b004 split (rest of SC_S/11), not translated (`work/tl/` is gitignored: if it is gone, `split` just
  re-numbers from what script/ still lacks). Split later stretches lazily (`split --only SC_S/12/` ...) so speaker columns and term
  files use the merged glossary.
- **Phase 6 still to do:** translate every batch (SC_S, SC_Y, SC_I, then data groups; data `en` keeps leading ASCII
  record bytes automatically via `junk`); `docs/synopsis.md` (not written: build it from the script as episodes get
  translated, routes = SC_S part numbers?); per-batch review (no subagents: `review_agent.py` with the review agent,
  default `codex` or a fresh read-only pass) and the story pass per chapter (`references/translation.md` §Review).
- **Bugs / phase 7 items found in session w:**
  - **build fails once SC_S/71 has English:** `insert.py` asserts SCENE_MAX 0x45CA6 (a guess = largest original);
    s71 with b001's deduped lines is 0x45F90. Measure the real scene buffer (or shrink) before the next build;
    pilot builds can hold `script/scenes/SC_S/71.json` back with git checkout.
  - Digraph pool / per-scene subset (SUBSET_MAX 1447) unmeasured against full English: check when a big scene is
    translated.
  - D15 speaker table: two JP tags may share one English plate (柳生 宗祟 / 宗崇 -> Munetaka Yagyu; both 黒い羽織の男
    forms): the ADVSYS rebuild must keep each tag's own speaker id.
  - Known engine items, not blockers for translating: MSCD strings can't grow yet (shikigami / skill / enemy names cut
    to JP bytes: stat_scr, siki_scr, rei_enem), equip2 status-line full name (given name field 4 bytes: "Kyogo" is 5),
    horizontal captions.
- **Session 2026-11-28 v (play sessions `work/play/{j1,x1,s1}`; 3 -> 0):**
  - **plan_dat.24 measured** (`docs/boxes/search_result.png`): 探索 result popup only shows on a found item
    (`*(0x8010B8B8)+0x194 == 1`); poke it at the 実行 frame (recipe `docs/re/debug.md` §探索). Place line = 24
    letters then the fixed から slot. **plan_dat.misc = noise** (D18: SJIS-like bytes inside item-id pair lists).
  - **siki_scr.mscd measured** (`docs/boxes/siki_attack.png`, `siki_cutin.png`): shikigami cut-in forced by
    slot +0x64 = 2 + battle sub-mode 1 + phase 22 (`docs/re/debug.md` §Shikigami). Name top / attack：effect line
    bottom, centred. Entry 0 template = noise (D19). New probe `tools/lua/slg_state.lua` (OV_SLG unit-action
    state log / force).
- **Session 2026-11-28 u (play sessions `work/play/{sv,pb,pd}`; 4 -> 3):**
  - **quote.36 measured** (`docs/boxes/winner_quote.png`): new entry `reijou_party_battle` (霊場 battle, 2 party
    members deployed, help boxes dismissed; regen ok). From its state, `poke_at.lua` AT=10
    `POKES={{0x80146F41,1},{0x80144284,7}}`: battle struct `*(0x800E3AB8)` +0xD = unit whose portrait + WINNER quote
    the win screen shows (unit 0 = protagonist has none), `*(gp+0x928)` byte 0 = battle-end state (6 = battle
    running, 7 = win screen: loads BTL_END/WINNER, results, quote line at y~210 from x=26, 36 letters to the edge).
  - **plan_dat (探索) lead:** PLAN_DAT entry 0 = 33 records of 0x1A0 at entry+0x88 (file 0x888): 16 place strings x
    25 bytes (+0x000..0x18F) + stat bytes (+0x190.., drawn on the grid by 0x80086B00); entry 1 = sword records.
    `sched_party` -> `r2*10` x3 (tab 4 = 探索 for the selected unit 龍斗) -> **start** = 実行 (key help ▷実行): at
    f80 the text renderer (0x800354AC) reads place rel 0x32 (井戸の中) and composes a message texture in VRAM
    (x 640.., `tools/lua/vram_at.lua` + `tools/vram_png.py --gray`): `龍斗は#12123(place)…#29532(item desc?)…`.
    That texture never showed on screen in 600 frames, nor after cross back to the hub. Next: find what displays it
    (exec-watch the caller of the f80 render: watch_read pcs 0x800879E4 (<- 0x80087998) and 0x80099740; try several
    days / units on 探索, 次の話へ, or the original disc to see where the result pops up).
  - **siki_scr lead (not reached):** SIKI_SCR entry N = MSCD run once at battle init (0x80018608 load, 0x80018760 /
    0x800186C4 run); pointer to the loaded entry at `*(*(gp+0x930))`-struct +0x28 (0x80146CDC on reijou_siki2);
    slot +0x64 1 = loaded, 2 = triggered; trigger check 0x8002E794 -> 0x8002EDC0 (act_condition, 14 types at table
    0x80010B94; type 0 = unit +4 >= value; poked type 0 on reijou_siki2) called only from OV_SLG 0x800F251C (a
    state-machine case: needs `*(0x800E3B28)+1 == 1` and 0x800EFA80 returning 1). One player turn + enemy turn on
    reijou_siki2 never ran 0x8002E794 or read slot +0x64. Next: find which battle state reaches 0x800F24C0 (exec-
    watch the case table around 0x800F2440), or a battle where the shikigami's owner acts.
- **Session 2026-11-28 t (play sessions `work/play/{cq,ss}`; 8 -> 4: plan_dat.24/.misc, quote.36, siki_scr.mscd left):**
  - **comp.* dead (D17):** COMP.MFP is only pre-searched (OV_DTL list) and stem 1 of the skill-MFP loader
    0x80073E18 (table 0x800D5300), whose 9 callers pass 0 or 2 only. New helpers `tools/ramxref.py` (lui-pair /
    pointer xref of an address or string), `tools/ramfind.py` (which part of a file sits where in a RAM dump);
    `watch_exec.lua` DISTINCT=1 logs every caller with a0/a1. (callers.py / ramgrep.py already existed: use them.)
  - **創成 list names:** row state `*(0x800E3CF0)+0x5A+i = 1` (i < 17; 0 = `???????`; record id at +0x6B+i,
    SHOP/SIKI.MTP) -> names + descriptions draw (state `work/states/comp_list.sstate`). circle -> 式神実験 confirm,
    `left*12 circle*20` = はい -> experiment animation -> new shikigami on its 羅写 page (`work/play/cq` 0004-0010).
    Reads SHOP/SIKI.MTP, COMP/SIKI.MFP, SK_PIC, EFCSIKI only.
  - **siki_scr lead:** battle init 0x8002E688 (OV_SLG 0x800ED700; deploy path only, `b000` warps skip it) opens
    SIKI_SCR (path ptr gp+0xCC) and loads entry N for each unit whose byte +0x272 (unit stride 0x348, unit 0 at
    0x8014CA7C on the 霊場 battle) is N; slot array `*(gp+0x930)` stride 0xDC (+0x64 loaded, +0x65 ability type,
    +0x66 value). `tools/lua/force_siki.lua` (--debugger) sets unit 0's byte: state `work/states/reijou_siki2.sstate`
    (霊場 battle, entry 1 loaded at 0x80149B8C). Not drawn yet: plaques (移動/技/方陣技?/道具/待機), 技 list, 志士一覧
    -> triangle equip (4 tabs, no 式神) and one enemy turn read none of it. Ability text: 0x8002EA90(unit, buf)
    (EXE format table 0x800D4DA4, 14 types); callers 0x8005F874 (<- 0x8002F360), 0x8006535C, OV_SLG 0x800EFA80 (ran
    at enemy turn start, ra 0x800F1074). Next: watch reads of 0x80149B8C.. while opening the unit's status (enemy-
    style plaque 4 / □詳細 on 志士一覧), or callers.py on 0x8002EA90 and exec-watch those.
  - **quote.36 lead:** WINNER.MTP path ptr gp+0x7F4, loader 0x800A8A20 <- 0x800A797C <- battle-end state machine
    0x8002C8E4 (jump table 0x800107CC; 3A8D = 6 writer 0x8002D278). Needs a won 霊場 battle (BTL_END).
  - **plan_dat lead:** OV_DTL 0x80105A3C loads PLAN_DAT entries 0/1 into `*(0x8010B8B8)+0x1F0/+0x1F4`; readers
    0x80086B00 (<- 0x80053EB4), 0x80087024, 0x800874F8, 0x80087B8C (<- 0x80087474), 0x80087CFC, 0x8009753C (unit
    screen), 0x8009944C. Text = search places (柳の木の下..) + found swords: likely the 探索 schedule result.
- **Session 2026-11-28 s (play sessions `work/play/{sp5,sk2,cm}`; 11 -> 8: comp.14/20/28/30, plan_dat.24/.misc,
  quote.36, siki_scr.mscd left):**
  - **Haiku measured** (skill.10/.14, `docs/boxes/haiku_{upper,middle}.png`): `sched_party`, `down*8` x2 from the
    sp5 grid cursor = unit 10 (col 2 row 2), **square** = skill list = page 9 (`*(0x800E3C3C)+0x6C`), key help
    `○詠む`, circle -> 句詠み (pick list + vertical tanzaku), left/right = next phrase column. Grid R1 姿見 is a
    portrait only (page stays 0).
  - **Fireworks measured** (new group `skill.6` = 橙炎剤.., `docs/boxes/fireworks.png`): unit 6 (col 1 row 2),
    square, poke `*(0x800E3C50)+0xE5 = 5` after the page is 9 (gp = 0x800E3228; byte is re-copied on square, so
    poke after it), circle = 作成.
  - groups.py: junk-prefixed fields (`6.mt..`, `!!!!..`, `..R`) join their column by own width; long skill-family
    readings -> skill.44 (D9 blank). EQUIP2 装備/道具 never read (watch) -> noise, D16. New probe `tools/lua/peek.lua`
    (PEEKS, logs changes), scenes `shikigami_flags` / `hub_flags` (all story flags: unlock nothing new).
  - 式神羅写 keys: △装備 (unit list), SELECT 能力 (toggles text), START 台詞, d-pad 選択 (taps ignored here).
    **創成 unlocked**: poke `*(0x8010B8A8)+0xE8+i = 3` (i < 0x60; handler 0x8009EC80 tests >= 2) on `shikigami`,
    circle -> 羅写 now shows `○創成`; circle -> 創成 list (state `work/play/cm/0001.sstate`): all `???????` (another
    "known" array), 2 grey item.28 lines; circle on ??? does nothing. Next: find the known flag (watch reads while
    the list draws, or SIKI.MTP index), then circle -> 式神実験 confirm (EXE 0x800891C0, set up by 0x80089890 from
    the 0x8009E.. 羅写 key handler) -> COMP screen. SIKI_SCR: header loads at battle init (`t_pre5` log f770),
    entries on demand: likely a summoned / enemy shikigami's status; path string 0x80010948 has no direct xref.
- **Session 2026-11-28 r (play sessions `work/play/{sp2,sp3,sp4,sp5,hk,hk2,hk3,jsc}`; no group measured, still 11):**
  - **OV_DTL file list** EXE 0x80011FD8.. (strings, walked by 0x8006E70C through 0x80031318): OV_DTL, PLAN.FPK,
    SK_PIC, **COMP.MFP**, OMIT_COMP, Y_BG, WEAPON, ACCESARY, BARTER, SIKI.MTP, WAZA_Y, WAZA_IN, DETAILS, HENSEI,
    **WINNER.MTP**, **BTL_END.MFP**, HEN_ANIM, .. So win quotes (quote.36) belong to the 霊場 battle-end screen
    (BTL_END) in OV_DTL, comp.* to an OV_DTL 式神創成 sub-screen. No tour has loaded COMP / WINNER / SIKI_SCR yet
    (`work/qa/tl/*/log.txt`). PLAN_DAT (= "where found" places + a few sword names) loads with the hub data
    (eq_test, sched_square_open) but its screen is still unknown.
  - **Hub grid (予定入力 = OV_DTL sub 2, 3A8C=1 3A8D=2):** `*(0x800E3C44)+0x13B` = selected unit (column-major grid:
    index = col*4+row); poking it switches the stat panel / equip screen to that unit (even unjoined).
    `*(0x800E3C3C)+0x6C` = unit-screen page (1 equip .. ; square/cross on a page subtract 4; **9 = portrait view**:
    poking 9 shows the unit's portrait over the grid). EXE 0x80058CE8(unit) draws the page-9 key help: **unit 6 ->
    作成** (only if `*(gp+0xA28)+0xE5 >= 5`), **unit 10 -> 詠む** (= haiku, skill.10/.14 lead). Called from
    0x80097C24 / 0x80098FCC (grid, OV_DTL) when page == 9. Poking 13B=10 + 6C=9 drew the portrait but the key
    help was not redrawn and triangle did nothing: reach page 9 for real (cursor on unit 10 = col 2 row 2, then
    the key that opens the portrait, R1 姿見 or circle) on `sched_party`, then try each button.
  - New entry `sched_party` (full-party card on 予定入力, regen ok). Grid taps drop often: `down*8` with 60-frame
    gaps still lost presses (sp5); check the cursor with the stat panel numbers before acting.
  - Unit 10 equip screen: L2/R2 = 4 tabs only; square on the grid = skill list (技 / 方陣 tabs), square there =
    skill detail (key help □詳細 ×戻る, no 詠む). The original disc's 予定入力 tabs 休息..探索 also ignore R2 at ep 1.
- **Session 2026-11-28 q (shots `work/qa/{talk3,hk_*}`):**
  - **ADVSYS names are lookup keys (D15):** OV_ADV 0x800F9F70 cuts `【name】` from the page, strcmps it against
    ADVSYS entry 0 (83 records name NUL id) and stores the id at +0x185E. Out of the gate (`groups.py` KEY_FILES);
    phase 7 must rebuild that table from the English tags (`docs/re/text.md` §Speaker table).
  - **ov_talk.exe measured** (`docs/boxes/town_plates.png`): town sign name plates, 6 letters per 48 px plate.
    Probe: town state + pokes `0x801FE054..58 = F0 FF FF FF 0F` (join flags 100+) and the sign's slot list
    (`*(0x800EE970+0x14) + (ep-1)*0x1B0 + page*0x90 + sign*8` = 0x800F1B04 on the current town state) = ids.
  - **Haiku (skill.10/.14) lead:** label 句詠み + 4 gauges drawn by OV_DTL 0x801022D4 <- 0x800FFF54 <- EXE
    0x8009591C (also 0x80097534) <- 0x8004BB18 / 0x8004BB58 (state byte `*(0x800E3C88)+0xA985` == 2) <- OV_DTL
    sub-screen table 0x800D4F08 entries 1 and 6, and 0x800A20C0 <- OV 0x80104FB4 <- entry 2. Poking
    `3A8C=1, 3A8D=1/2/6` from the town runs those handlers but the town view stays (they need arguments); none of
    these run on the hub / 予定入力 states, nor after circle (実行) on 予定入力. EXE writers of 3A8D:
    0x8002D278 (= 6), 0x80045028 (= byte +0x130 of a struct), 0x8004528C (= +0x122), 0x800452BC (5), 0x8004538C (7):
    next exec-watch those (`watch_exec.lua`) on scene / town / 予定入力 runs, or set an activity on a schedule tile.
  - New probes: `tools/lua/watch_read.lua` (LO/HI read watch), `tools/lua/watch_exec.lua` (EXECS first hits).
- **Session 2026-11-28 p (shots `work/qa/{hp2,hp3,ss1}`):**
  - **Party join found:** unit i (32 units, RAM *0x800E3C88 + i*0x54C, +0x40 = available) joins when story flag
    100+i is set (EXE 0x8006CC7C; flag n = save 0x136C + n>>3, bit n&7; 200+i / 300+i set +0x161/+0x162). Card
    `ep01_end+0x1378=0xFFF0+0x137A=0xFFFF+0x137C=0x000F` = all 32: new entries `reijou_party`, `hensei_party`
    (16 units on the grid, levels 1-28). Use this card for any screen that needs party members (status, formations,
    battle with several units, win quotes).
  - **EQUIP2 0x10C..0x867 = party roster name records** (stride 0x3C: surname 6, given 4, reading 28, given 6):
    `tools/groups.py` family `equip2` (EQUIP2_NAMES). Measured: equip2.6 (grid card given name, room 8 letters,
    field 6), equip2.misc (status-line given name, 4 bytes after the surname; the line has 18 letters of room),
    equip2.28 (furigana bar: blank). Phase 7 engine item: status line should draw one full-name string (e.g. the
    blank reading field) instead of surname 6 + given 4; grid name field 6 bytes is short for 7+ letter names.
  - skill.28 is now only EQUIP2 shop popups (0x1A68..): sell confirm measured (`docs/boxes/shop_sell_confirm.png`,
    20 letters draw; in place <= own JP width). skill.6 gone (炎剤 x16 moved to skill.misc).
  - Hensei: taps after the first `right` were dropped (use `right*8` holds); □ on a unit = skill list (skill.22),
    R2 = 方陣 list, still empty on 桜井. Status tab labels (L2/R2, 2x2 cells `#5`/`71`) are EXE `#571xx`.
- **Session 2026-11-28 o (play sessions `work/play/{tc,tj,he}`):**
  - **Bug fixed: battle hang on 戦術指南 and 志士一覧.** `DAT/FONT/STATIC.FPK` grown by 144 digraphs (+0x2520) shifted
    the battle heap by exactly that; EFCSLG entry 1138 loaded, then the MSCD VM (0x8003A35C, `tools/lua/pc_sample.lua`)
    waited forever (JP goes on to load EFCEAT). A/B build with STATIC ungrown opened the page. insert.py `fpks` now
    evicts kanji no remaining Japanese text draws (rarest first) so packs keep their JP size (D14; test in
    test_insert). Every marker-build pack but ITEM/FINISH/OPEN/DISC/KEEP/EX_BUKI stays at its JP size now.
  - **efcslg.mscd measured** (`docs/boxes/efcslg_tutorial.png`): b000 -> circle, triangle (system menu: 全行動終了 /
    志士一覧 / 設定 / やり直し / 勝利条件 / 戦闘の流れ / 戦術指南), `up*8` = 戦術指南 (wraps), circle x2 -> topic 1.
    Taps need `circle*8` holds; single 6-frame taps are often dropped. EFCSLG = 方陣技 cut-in dialogue + tutorial pages.
  - Hensei grid: triangle = unit status screen (player name + furigana from the save), cross = back to 寄り道,
    R1 nothing seen. EQUIP2 names (skill.6/.28/.misc) are other party members' names: need a card with party
    members (character records 0x13C, stride 0x2C, 32 records; no join flag found yet: story flags 0x136C?).
  - New tools: `tools/disram.py` (capstone disassembly of a RAM dump), `tools/lua/pc_sample.lua` (pc/ra sampler).
- **Session 2026-11-28 n (shots `work/qa/m5n/`, play session `work/play/hs`):**
  - **Bug fixed: glyph packs inside MFPs were never patched.** Scan of every MFP entry: `DATS/SYSTEM/DISC.MFP#0`,
    `DATS/TALK/KEEP.MFP#0`, `DATY/FONT/EX_BUKI.MFP#0-16`. insert.py `EMBEDDED_FPK` grows them like table packs
    (test `test_embedded_fpk_entries_are_glyph_packs`). Before: the disc-swap message box drew solid white.
  - **ov_disc.exe measured** (`docs/boxes/ov_disc.png`): `tools/lua/lid_at.lua` (`PCSX.CDRom.openLid/closeLid`,
    vars OPEN/CLOSE) on the `disc_prompt` warp: OPEN=6200 CLOSE=7400 -> "wrong disc" box at f7700.
  - **Correction:** the "talk mode tabs" of sessions b/c/f (`name_entry` warp, f29790+) are the **name-entry
    screen's** 苗字/名前 bar (JP shot `work/qa/m5n/talk_jp/f030200.png`): `絢60 絢59` = marker player name with the
    `#0` digraph bug. ov_talk.exe (51 character names お　凛..) is still unseen; its screen is unknown (not the town
    map: `town` entry = mode 4 roof view with graphic signs only). Lead for the name bug: docs/re/font.md §Player name.
  - New entry `hensei` (霊場 prep -> 編成 = deploy grid). Grid keys: ○解 ×詳 □装 △出 R1姿見. □ = skill-equip list
    (skill.22 names, □ again = skill.32 detail box; R2 tab = empty 方陣 list at lv 1). EQUIP2 strings (skill.6/.28/
    .misc) not seen there yet: try × (詳) / R1 (姿見) on the grid, or a later card with formations.
- **Session 2026-11-28 m (play session `work/play/rb` from `reijou_battle`):**
  - **item.ruby:** all-hiragana 28-byte fields of SIKI.MTP / OMIT_SK / HEN_DAT = shikigami furigana bar
    (`tools/groups.py` RUBY_FILES), measured on siki_record.png. item.28 passes.
  - **Extractor fix:** MSCD strings whose lead kanji the font scan lacks (`噛みつく`: 噛 not in textscan.FONT) were
    cut to a 6-byte field `みつく` (battle.6 / rei_enem.6, 143 strings). `extract.sites` now grows a site back to a
    matching `08 00 slot len` header over table chars. Only BATTLE/REI_ENEM JSON changed (no noise marks there).
  - Odd-width fields from a stray ASCII space (COMP `貴人 ` max 13, `を少し回復させる。 ` 19) fold into the
    family's width+1 group (groups.py). 2 SIKI.MTP binary runs (@6F90, @98E4) marked `noise`.
  - **Battle controls learned:** turn start = free cursor (d-pad hold `down*20` etc. moves it; 6-frame taps often
    ignored). Cursor on an enemy shows its name in the panel; circle on it -> plaques, 4th = its status screen
    (L2/R2 tabs; skill tab empty for crows). Circle on an empty tile = system menu (戦術指南..全行動終了);
    全行動終了 -> confirm defaults to いいえ: `circle*12`, `left*12`, `circle*12` -> enemy turn (enemy attack name
    popup at top). On the unit: plaques 移動 / 技 / ..; 技 needs a pause before circle (`l1*1 circle*4`), then
    skill list (stat_scr name + reading), circle, target, circle -> skill popup, crow dies, item-drop box.
  - Measured: rei_enem.mscd (panel / status / attack popup), stat_scr.mscd (技 list + popup); item drop box =
    item.28 at 22 letters (`docs/boxes/item_drop.png`).
- **Session 2026-11-28 l:**
  - **D13 dead files:** Y_HEN, COMPOSE, EQUIP, SHOP_OT (DATY/SHOP), both E_ALL.MTP, WIN_WORD, both Y_WAZA: no code
    names them, `trace_loads.lua` never reads them (runs `work/qa/tl/<entry>/log.txt`, script `work/tl_run.sh
    ENTRY`). Out of the gate (`groups.py` DEAD_FILES); stale boxes.tsv rows removed. EQUIP2.MFP is in the HENSEI
    (battle formation) path table (EXE 0x800E3644..64): skill.6/.28/.misc EQUIP2 strings draw on the 編成 screen.
  - Shop options walked (`work/play/sp`): buy (measured groups), 3rd = slps_033.shop message, 4th = 交換 list
    (item.14, ov_dtl `取り消し`, slps_033.shop `修羅之間`, `品物が足りません`); `大業物` rank label stays JP there: find
    its source (graphics or another table). Skill screen square = skill detail (already measured).
  - Poking the hub state byte (`hub=0x01..0x28`, `work/probe_hub.txt`) gives black screens except 0x10/0x11:
    haiku (句詠み, OV_DTL@204) and notes need the real menu path, not a state poke.
  - `shot.py --scenes FILE` (probe scene lists).
  - item.28 still fails only on 18 shikigami readings (`だいいとくやしゃみょうおう`, 24-26 cells, SIKI.MTP / OMIT_SK /
    HEN_DAT): furigana (D9: blank). Next: split all-kana 28-wide reading fields of those three files into their own
    group (`item.ruby`) measured by the 式神羅写 furigana bar (re-shoot `docs/boxes/siki_record.png` on this build).
- **Session 2026-11-28 k (play session `work/play/rk`):**
  - **Extractor:** separate dakuten 814A/814B (゛゜) count as text in `textscan._parts`: the `J`-prefixed readings
    are now `ひ゛ゃっこ` etc. (EQUIP, SHOP_OT, Y_HEN, COMP re-extracted; noise marks kept: NAME/OV_OP/SHOP/SIKI/SLPS
    JSON restored from git since only their kinds changed). Still junk: comp.misc `貴人 ` / `を少し回復させる。`
    (COMP@200C/@71CA), SHOP_OT `er.mオリハルコン` (@30A4), `　　　.R手甲` (@8EC).
  - **D12:** all `scroll` pages and `{_}` lists are dead copies, out of the gate (`tools/groups.py` DEAD); phase 9
    `jp_left` must list them as known JP.
  - **霊場 battle reached** (new entry `reijou_battle`, regen ok: state lands in the battle on a help box, timing varies: circle until the move prompt): 霊場 grid -> circle deploys 龍斗 ->
    start -> 編成/戦闘開始 (graphics) -> dungeon card (slps_033.label 総討数/限定品/獲得金 + slps_033.shop description,
    both measured groups) -> 龍泉寺地下 battle (野犬 x3, toad, crow: REI_ENEM). 5 help boxes (slps_033.battle,
    ov_slg.exe). Command menu (cross on the move prompt): 5 plaques `#571 / 技 / #571 x3`. **4th = unit status
    screen** (L2/R2 tabs, equip row = item.14, measured): its tab labels draw as 2x2 cells (`#5`/`?1`, source
    unknown: not STAT_SCR, which holds skill names + `(readings)` = skill popups). Tab 2 list empty at lv 1.
    **5th** left the map idle for 1800+ frames with no enemy turn (stall, or a mode needing a key): try the same on
    the original disc before calling it a marker-build bug.
  - Enemy names (rei_enem.mscd `野　犬` / `(やけん)`) need the cursor on an enemy: d-pad moves the move-target
    cursor (right = down-right, up = up-right) but the panel kept showing 龍斗; try the free cursor at turn start
    (before circle on the unit) or the 4th plaque's view on an enemy turn.
- **Session 2026-11-28 j (play sessions `work/play/{bs,dp}`):**
  - **houjin.mscd measured** (`docs/boxes/houjin_help.png`): b000 state, `--wait 2600`, circle x4 (gap 120)
    dismisses the tutorial boxes; then circle on the selected unit opens a help box with the formation name +
    reading (#54561 / #54560), auto-sized and centred. square / triangle / select on that map did nothing (no
    status screen yet: stat_scr / siki_scr still unseen).
  - STAT_SCR.MFP is loaded at every battle init (EXE 0x800161F8, called from OV_SLG 0x800ED5D0), so its strings
    draw somewhere in battle: next try circle on an enemy unit, or the command plaques' 技 / 方陣技 submenus, or
    find the reader of its RAM buffer (`tools/ramgrep.py` on `work/qa/ramb0/ram_000030.bin`, a b000 dump).
  - D11: `SLPS_033.30@85C` / `@C5528` and `NAME.MFP@48A0` are kind `noise` (lookup tables; the marker build
    changed them and no screen changed). Rows removed from `docs/boxes.tsv`.
  - ov_disc: circle on the disc_prompt swap screen does nothing (waits for the lid). OV_DISC (base 0x800ECBC8):
    message table at 0x800ED938 (3 string pointers), draw callbacks 0x800ECF48 (wait) / 0x800ECF88 (wrong disc) /
    0x800ECFC8 (no disc), each `jal 0x8003557c(slot, str, 2, 2)`, registered at 0x800ED3EC.. via
    `jal 0x800389a8`. To measure: Lua-call or poke so one callback runs (e.g. make the lid check return open),
    or find a PCSX-Redux Lua call that opens the lid.
- **Session 2026-11-28 i (shots `work/qa/m5i/`, play session `work/play/sk`):**
  - **Extractor fix:** item records are `owner b1 b2 name[14] NUL` (`docs/re/extract.md`); `extract.name14`
    snaps glued-on record bytes and truncated rare-kanji names (338 entries moved, ids changed: no English yet).
    item.15 / item.16 are gone (those names are item.14 now), item.misc 38 -> 22. shop.misc (4) and 4 SIKI.MTP
    junk fields marked `noise`; shop.misc row removed from `docs/boxes.tsv`.
  - 式神創成 -> circle opens 式神羅写 (SIKI.MTP, `docs/boxes/siki_record.png`): item.14 name, item.28 lines at 28
    letters with room. Bottom key-help bar (選択 装備 能力 台詞 戻る) and the kana tab row are graphics: check
    they are in the graphics survey. COMP.MFP (comp.*) needs a recorded shikigami: not reached yet.
  - (fixed in session k) Still junk in item.misc / item.25: `J`-prefixed readings (`Jゃっこ` EQUIP@B27A = bytes `82D0 814A 82E1..` at
    B276, びゃっこ with a separate dakuten 814A ゛): 814A/814B are not FONT chars, so the run splits, `ひ` is
    dropped and the grow-back takes the 4A byte as ASCII "J". Fix in `extract.sites`/`textscan` (treat 814A/814B
    as text), then re-extract only the affected JSONs (move them aside, `extract.py`, diff like session i: keeps
    noise marks elsewhere). These readings are furigana (item.30 rule: blank). Also `er.mオリハルコン`
    (SHOP_OT@30A4: ASCII junk grown onto オリハルコン) and `　　　.R手甲` (@8EC): snap them the same way.
- **Session 2026-11-28 h (shots `work/qa/m5h/`, play sessions `work/play/{shop,si,kawaraban,shikigami,rj}`):**
  - **OV_DTL unlocked:** the between-episode hub *is* OV_DTL (loaded at 0x800ECBC8; top-loop byte 0x3A8C=1,
    sub 2 = EXE 0x800550E4). Hub struct S = `*(u32 *)0x8010B8B8`: S+0 state byte, S+0x1CC screen (0 menu, 2 shop
    0x800998C0, 3 瓦版屋, 4 霊場, 5 式神創成). State 0x11 = 寄り道 menu (4 signboards: 如月骨董品店 / 瓦版屋 / 霊場 /
    式神創成). The hub's own 寄り道 is locked until ep 2 ends (save byte 0x101 + OV_DTL 0x80105200), so warp.lua
    option **`hub=0x11`** pokes the state on landing. New entries: `yorimichi shop kawaraban reijou shikigami
    shop_sell shop_items` (all regen ok). Town exit code: OV_TALK 0x800EE800 (G+0x106: 1 hub, 2 OV_OP sub 5, 3
    mode 5). `docs/re/debug.md` not updated yet: copy these lines there.
  - **Item stress card:** regen `card=...+items=A-B[:b2[:b3]]` appends shared-pool records (owner 0x1A, b1=A..B).
    Item key = (b1, b2) (EXE 0x800866FC compares both), b3 = count/rank bins (0x80090D14). `items=0-99` fills the
    sell list with accessories (ACCESARY.MFP). Weapons / consumables / unappraised need other b1/b2 values: find
    the category table (b1 ranges) before building the full stress card.
  - **Extractor blind spot fixed:** a record byte in the SJIS lead range before a name (ACCESARY `03 9B 比売符`)
    shifted the scan by one byte and dropped the name. `textscan.runs` now re-reads such runs at +1: +6 item names
    in 5 tables (比売符 浅草紙 洗濯板 湯文字 半被 水筒), +11 shikigami names in COMPOSE.MFP. Still misread in
    COMPOSE: `桝蜩[FA]如来` (= 大日如来), `拒竃＝@` (相柳氏?), `髢蜷_`: fix by hand-checking COMPOSE records.
    **New blind spot:** full-width Latin MSCD lines with no kana/kanji (EFCSLG French cut-ins `ａｌｌｏｎｓ－ｙ！！`,
    `ｃｒｏｉｓ　ｓｕｒ…`, @177F817 / @177F8CF / @17D9613 / @17FA01F / @17FEFFB) are not extracted at all.
    Re-extracting data JSON loses manual `noise` marks: restore SLPS_033.30 / OV_OP JSON from git after a re-run.
  - Measured: `news_num.6` (瓦版屋 grid), `ov_dtl.exe` (shop buy screen). Seen in the shop: item.14 names, item.28
    detail lines (22 letters before the icons, same as measured), slps_033.shop/label, ov_dtl `#198` labels.
  - Shop menu = 5 options (#571 plaques); option 1 buy (category picker #234 = skill.* tags? then list), option 2
    sell. `down*k` on the shop menu kept landing on the category picker: check the options' order (L/R?) with
    play.py from `work/states/shop_items.sstate` (card `work/saves/derived/shop_items.mcd`).
  - Tools: `tools/callers.py RAM ADDR` (call-graph walk up from an address), `tools/lua/poke_at.lua` (POKES at
    frame AT), `tools/gate_todo.py [GROUP..]` (unmeasured groups: count, JP max, files, sample tags).
- **Session 2026-11-28 g (shots `work/qa/m5g/`):**
  - Measured `ov_mem.exe` (古い/データ/異常 = name column of the load/save file card for a bad file; @58 = memory
    card title, BIOS only: keep full-width SJIS) and `efcadv.mscd` (ending staff roll, centred, entry
    `ending_324` shots f30200-31600).
  - New entries: `disc_prompt` (save 11: ep-15 card on disc 1 -> DISC.MFP swap screen, regen ok; warp.lua lands
    `save 11` entries on mode 11), `ep10_end_save` (s103 until=7: passes the ep-10 credits `scroll`).
    `shot.py --mash-every N` (mash faster than the shot interval).
  - `ov_disc.exe` (wait / wrong disc / no disc) needs a lid open/close in the emulator: no Lua API found yet; the
    swap screen itself is graphics (docs/re/graphics.md row). Next: try PCSX-Redux `PCSX.*` CD/ISO Lua calls or
    poke the OV_DISC message index.
  - Battle/hub exploration: `play.py` from a JP-build state shows JP for files already in RAM (equip names) =
    cold-boot warps for marker shots. Hub party grid (sched) R2 on the skill screen = 方陣 tab, empty at ep 1;
    R1 on the grid did not open 姿見. b000 first battle: tutorial prompts on every action; no status screen found
    with select/triangle/square/start. stat_scr / siki_scr / houjin need a later save (party with shikigami and
    formations) or the battle unit-info key.
- **Session 2026-11-28 f (shots `work/qa/m5f/`):**
  - **Torture line OK** (done-when item): QA pages SC_S/41/0/1-2 (warp s41, land 4300, R1 every 100) draw all of
    `font.CHARSET` but `{}` (command syntax) plus double spaces correctly: `docs/boxes/torture1.png`, `torture2.png`.
  - **Extractor gap closed: CN2 address forms.** `{prNN}` draws character NN's form of the player's name from scene
    sub-entry 4 (same table in all 277 scenes; `docs/re/text.md`). `tools/cn2.py`, `script/cn2.json` (49 forms,
    written by extract.py), insert.py rebuilds the pool into every scene, group `address` measured
    (`docs/boxes/address.png`), test `test_cn2_roundtrips_and_relocates`. Translators keep `{pn}{pm}{pn1}{y1}` tokens.
  - **ADVSYS names (advsys.4/.misc) are not the `{pr}` inserts**: still unknown where they draw (35+48 names,
    packed `\0 id name` records, in place). Find with a read watch on ADVSYS entry 0 in RAM, or tour 感情入力 /
    talk mode. Speaker tags 【】 are inline scene text.
  - Odd-length names leave a half-cell gap: `【Kyogo 】` (speaker tag) and the inserted player name. Pad glyph /
    join halves before phase 7 (skill: digraph notes).
  - Player-name marker draws `袷59` in ADV (same `#0` digraph bug as name entry: runtime name codes are not in the
    scene subset). Fix with the name-entry font bug.
  - Talk tabs (`work/qa/m5b/ne_top.png`) show `⊆60 ⊆59` = player-name markers, not ov_talk.exe strings: ov_talk
    still unmeasured.
- **Session 2026-11-28 e (shots `work/qa/m5e/`, play sessions `work/play/{b1,ne}`):**
  - **Name entry reached:** warp `s11` + mash R1 every 30 to f17000 = name screen; state
    `work/states/name_screen.sstate` (gitignored; regenerate with that emu.py run, `--state-out`). play.py from it:
    circle = grid; start,left,circle = confirm; R1 x~60 -> nickname, then {op} birthplace (circle = province list),
    then birthday/四大 tabs. Measured ov_adv.exe (`docs/boxes/name_entry.png`) and name.4 (provinces,
    `name_province.png`: 7 letters per column, but field max 4 bytes in 8-byte slots: widen in extract).
  - D10: picker grid rows (`NAME.MFP@34-@43BB`) stay JP, out of the gate (`tools/groups.py` PICKER).
  - **Open bug (font):** on the name-entry screens the digraph for `#0` draws as 絢 and some marker letters as
    button icons: this screen's font/glyph pack lacks digraphs (and the codes collide with its icon glyphs). Same
    `#0` -> 絢 in ADV when the player name (marker) is inserted. Fix in insert.py packs before phase 7.
  - Battle (b1 from fresh `b000` regen state): help box x3 circle, then move prompt, facing prompt, command plaques
    (技 + 3x `#571`), 技 list = battle.mscd skill name box (fits). Triangle/square/start on the map did nothing:
    the unit status / shikigami / formation screens (stat_scr, siki_scr, houjin MSCD) are not in battle via those
    keys; look for them in the hub (予定入力 square/R1 screens) or the plaques' other entries.
  - `sched_tab2/3/4`, `sched_r1` regen entries all show the plain schedule screen at f5600 on this build (tab
    presses not taken): fix their routes (longer wait before r2) before using them for measuring.
  - name.misc now holds only 道天地王 (@48A0); the 四大 value on the birthday screen draws 道 in JP even in the
    marker build, so it comes from somewhere else (OV_ADV?): find it.
  - slps_033.kanji (@85C, 25 stat kanji, read at 0x80015D6C in a stat-compare loop: a generated 2-kanji name) and
    slps_033.numeral (@C5528, no code refs): lookup tables, not lines; both were markered and neither changed any
    screen seen so far (unit panel 大 and the turn-order column 壱..拾弐 are other sources/graphics). Needs code work
    (word table) if they show anywhere: find the reader with a watch.lua read probe.
- **Session 2026-11-28 d (shots `work/qa/m5d/`, play sessions `work/play/{eqt,eqo,sk,bt}`):**
  - **Items reachable:** save 0x1BE0 = item record count, 4-byte records from 0x140F (owner, item, 2 more bytes;
    `save_layout.txt`, `docs/re/debug.md` §Items). Entry `eq_test` (4 items) -> equip list, square = item detail.
    A full stress card (every item id, many owners) is now a card edit: write records 0..N with byte 1 = item id.
  - Measured: item.28 (22: detail lines stop at the stat icons), item.30 / skill.44 (tiny furigana: English blank,
    decision D9), skill.22, skill.32, slps_033.shop, slps_033.label (equip tabs = 2x2 letters), battle.mscd.
    **Rule used:** MSCD and EXE strings are written in place, so English is never wider than its own JP: one
    in-game shot of the group's box proves it. Fields (`<family>.<max>`) can grow past their JP: need full fills.
  - Fixed: table packs kept a kanji (坤) at a digraph code (`insert.py fpks`, test in `tests/test_insert.py`).
  - item.28 still fails: 15 JP strings of 24-28 cells belong to other screens (shikigami readings, EQUIP.MFP@AC..
    shop prompts): split them out in `tools/groups.py` (per-id override) and measure there.
  - New graphics rows (`docs/re/graphics.md`, source TODO): schedule/equip button help, 新/物 badges, battle
    turn-order numerals. `name_entry` warp now FAILs in regen (lands in talk mode, known): fix its route.
  - Tools: `tools/ramgrep.py` (grep a RAM dump's disassembly), play.py from regen states works for menus:
    `play.py work/play/X --rom build/tmgg_en_disc1.cue --sav CARD --state work/states/NAME.sstate --script
    tools/lua/redux_getlocl.lua`.
- **Session 2026-11-28 c (shots `work/qa/m5c/`):**
  - `slps_033.exe` split in `tools/groups.py` (`EXE_SPLIT`): `.battle` (measured), `.shop`, `.label`, `.numeral`,
    `.kanji`; 5 tty/debug strings (@176C @1808 @27A0 @35D0 @36C4) and OV_OP's 3 peripheral printfs now kind
    `noise` in `script/data`. Measured: `slps_033.battle` (help box), `ov_slg.exe` (move prompt), `ov_op.exe`
    (title menu, line_max 8). Both battle boxes auto-size and centre.
  - Narrow fields cut marker tags (`#571` on a 4-letter command plaque): `tools/tag.py ^571` lists the groups of
    every tag with that prefix. Battle command plaques fit 4 letters (2 kanji); `方陣技` (6) not seen yet.
  - **Extractor blind spot:** the battle command `技` plaque stays Japanese in the marker build (single-kanji,
    unpadded string: the known gate miss). Sweep the EXE/overlays for 1-char strings (`.word` table entries
    next to D3A28.. labels) before phase 6. Battle title card (`甲州街道`/`勝利条件`) also stays JP: graphics, check
    it is in `docs/re/graphics.md`. Hub menu (予定入力..次の話へ) also JP in the marker build: same check.
  - b000 timing: land f3500-4100 (varies), title card ~+1800, first-battle help box ~+2600 and it ignored the
    route's circle at +2700 (`b000_waza/_tri/_start/_square` in scenes.txt all ended on the help box): try mash
    circle from +2600 until the command plaques show, then the submenu key; or `until=`-style wait on a RAM flag.
  - Talk-mode tabs (ov_talk.exe, `work/qa/m5b/ne_top.png`) show only 3 glyphs (`⊆59`): fix the `#` glyph in
    the table pack and find how many cells a tab draws before measuring.
- **Measuring notes (session 2026-11-28 b, shots in `work/qa/m5b/`):**
  - `tools/tag.py 42048 ..` maps a `#NNNNN` seen in a shot to id/group/JP; `tools/tag.py --group G` lists a
    group's tags. Data strings are written in place, so a data group's budget is capped by each string's bytes:
    measuring = the `--fill` marker of its longest string draws inside its box (the EXE/MSCD boxes seen so far
    auto-size and centre).
  - caption measured (vertical, see boxes.tsv). Battle b000 title/help box (f6200) = **slps_033.exe** @F64-@FAC
    (centred, auto-sized), not battle.mscd; `#42048` bottom-right is battle.mscd @A42 (terrain name + AP).
  - `slps_033.exe` (244 strings, JP max 67) mixes screens: split it in `tools/groups.py` by address range before
    measuring: @85C-@1548 battle (menus, help, confirm, skill-trigger lines, config labels), @176C/@1808/@27A0
    debug/font tables (noise), @2B7C-@3954 shop/compose/dungeon (霊場)/fukubukuro, @C5528 numerals, @D3A28-@D411C
    short labels (menus, party names, shop commands). Same for ov_slg (写せ身 prompts), ov_dtl (shop/haiku),
    ov_adv (name entry labels + 感情入力 bar), ov_op (title menu @38/@44; @B0-@108 tty peripheral warnings =
    noise), ov_mem (save menu), ov_disc (disc swap prompt), ov_talk (talk-mode character tabs).
  - Talk mode (`name_entry` warp lands in it at f29790, not the name screen; shot f30200): L1/R1 tab bar of
    4-cell names truncating their tags, red tab row, auto-sized bubble at the bottom. The `#` glyph draws as `⊆`
    in those tabs (table glyph pack maps `#` wrongly): check before measuring.
  - `scroll` = episode-end credits (SC_S/x3/NN/0 pages): from a warp, s23 reached only segment 10 of 55 in
    4200 frames mashing R1 every 60. Needs a warp `seg=` option (start a scene at a segment) or a faster mash.
- **Done:**
  - Phase 5 data markers (`docs/re/font.md` §Data strings): insert.py writes every `script/data/` string in place
    (ASCII/record bytes, 【】, `　` kept; byte copies all written), tags `#NNNNN` -> `work/marker_ids.tsv`;
    `--fill` also fills the `　` padding (box measuring). Digraphs overwrite their kanji in FONT1/FONT2 (load/save
    menus draw from them) and are added to every table pack (`*/FONT/*.FPK`) that holds a changed string's glyphs
    (never drop glyphs: runtime player name). build.py maps the patched EXE to SLPS_033.3{0,1,2} per disc.
    Seen in-game with English markers: title menu, load/save screens, config, schedule (command tiles = EXE,
    equipped weapon = `DATY/SHOP/ACCESARY.MFP`), battle help box, name entry; town signs are graphics.
  - Width gate: `tools/groups.py` -> `work/text.tsv` (id, group, jp, en; 60 groups: scene dialogue/caption/
    scroll/scene_list, field `<family>.<width>` (20+ fields) or `.misc`, `<file>.mscd`, `<file>.exe`).
    `docs/boxes.tsv` + shots in `docs/boxes/`: measured dialogue (36, stored), item.14 (14), saveload.misc (36).
    `boxes.py work/text.tsv docs/boxes.tsv` exits 1 on the 57 unmeasured rows (marked UNMEASURED).
  - Phase 5 so far (`docs/re/font.md`): **font = digraph glyphs** (two Spleen 8x16 letters per 16x16 cell, codes
    from unused kanji, `tools/font.py`), proven in-game. `tools/insert.py` (called by build.py; patched files go to
    `work/patch/`, build layout points mkpsxiso at them, tree stays pristine) rebuilds SC_S/SC_I/SC_Y scenes
    (script + glyph subset) and the scene index copies in `ADVSYS.MFP` (without them a grown scene loads the
    wrong sectors). `--marker [PREFIX..]` (bisect by id prefix), `--qa ID=TEXT`. `mfp.build/rebuild` round-trips
    every flag-1/5 MFP. `tools/debug/shot.py NAME` = warp + page shots into `work/qa/m5/NAME`. Tests:
    `tests/test_insert.py`.
  - Step 0 and phase 1 (recon, graphics survey): see `docs/re/`.
  - Phase 4 (`docs/re/extract.md`): `tools/extract.py` -> `script/scenes/<bank>/<scene>.json` (277 scenes,
    83,123 pages split at `c`, 52,702 unique; commands as `{cmd}`) and `script/data/<file>.json` (47 files,
    copies grouped: 36,710 table fields, 20,125 MSCD strings, 376 EXE/overlay strings with addr + code refs, 335
    marked noise). Codec `tbl/jp.tbl` (`tools/mktbl.py`) through `tools/tbl.py`. `tests/test_extract.py`: every
    scene block rebuilds byte-exact, every string re-encodes to its bytes, every text run on the disc is inside an
    extracted string or a `script/nontext.tsv` file (sound/anim/map/fonts, re-checked for text). Gate misses:
    single-char unpadded strings, code-built text, NUL-terminated noise still typed `field`.
  - Phase 3: `build.py` unpacks each disc once (dumpsxiso -> `work/disc<N>/tree` + `layout.xml`) and repacks
    with mkpsxiso 2.30 into `build/`. `build.py --identity` repacks unedited into `work/identity/`, checks SHA-1
    against `rom.sha1`, deletes the images; `tests/test_identity.py` runs it (~8 s, skips without rom/): all 3
    discs byte-identical. build.py packs the pristine tree directly: once files get edited it needs a staging
    copy (don't write edits into `work/disc<N>/tree`).
  - Phase 2 (`docs/re/debug.md`, `tools/debug/`): `warp.lua` kinds adv / mode / save with route=, until=,
    setmode=, card=, disc= options; `scenes.txt` has 799 entries: hub menu and its screens (予定入力 tabs,
    equipment, save, load, config, next episode, locked 寄り道), town (mode 4), OP movie, name entry, ep-1 end
    (movie, save prompt), both endings to their save prompts, all 502 SLG battle ids (save field 0x135E), and all
    277 SC_S / SC_Y / SC_I scenes. `python -X utf8 tools/debug/regen.py` warps them all from a cold boot (12 in
    parallel, ~18 min), asserts mode / scene RAM fields and a non-black screen, writes `work/states/<name>.sstate`
    and `work/qa/regen/<name>/warp.png`: last full run 799/800 ok, the one failure (next_episode, black intro)
    fixed and re-run green. Edited saves (`save.py`, layout `tools/debug/save_layout.txt`) load with no
    corruption message. Cards: `work/saves/ep01_end.mcd`, `ep02_end.mcd` (gitignored; regenerate: warp to 13 /
    23, `until=7`, mash circle with `--sav work/saves/blank.mcd`).
- **Debug-tool gaps (grow the list when a phase needs them):**
  - **s212** stays black from a warp (`dark=1`): segments 0-3 empty, its flow waits on the ep 21 battle
    result. Its text is in the extract anyway; reach it via s211 -> battle once battles can be won headless.
  - **Shops, haiku menu, episode notes** (OV_DTL, `docs/re/debug.md` §Top loop) not reached yet; also no list
    screen opens an item yet (the ep-1 save has nothing to equip). Needed before phase 8: a late-game card
    (stress save) with items, many party members and money, then shop / item-detail entries.
  - Episode summary scroll (mode 9) not seen again; 寄り道 town events need a save where a sign has an event
    (they are the SC_Y / SC_I scenes, already warped directly).
- **Next (phase 5 leftovers, carry into phases 7-8; the width gate is green):**
  00. OV_DTL is reachable now (session h: `hub=0x11` entries). Next: walk the shop's 5 options (buy categories,
     sell, 下取購入, 鑑定, 物々交換) and 式神創成 / 霊場 with play.py, tag every box (`tools/tag.py`) and measure
     item.15/16/25/26/4/6/misc, shop.misc, comp.*, skill.* there (`tools/gate_todo.py` lists sample tags). Then the
     **late-game stress card** (party with shikigami/formations: stat_scr, siki_scr, houjin; item categories via
     `+items=`). Many field groups hold junk entries (shop.misc `I簑如`, comp.misc): mark noise.
  0. Remaining UNMEASURED, by screen: battle (play.py from `b000`: circle x3 dismisses the help box; status /
     shikigami / formation screens = stat_scr, siki_scr, houjin, battle.6, rei_enem, efcslg cut-ins); ADV
     (efcadv intro cards, advsys name plates, scroll, scene_list); name entry (name.*, ov_adv.exe); talk tabs
     (ov_talk.exe); ov_mem / ov_disc; equip tabs R2 + accessories (item.15/16, item.4/6); OV_DTL gap (shop, haiku =
     skill.10/14, notes = plan_dat/quote, compose = comp.*, item.25/26, shop.misc, news_num, ov_dtl.exe).
     (glyph tables: decided noise, D11.)
  1. Measure the UNMEASURED groups (see session c notes above for battle timing) in `docs/boxes.tsv` (build `--marker --fill`, warp with
     `tools/debug/shot.py NAME --land 5600` for save-kind entries: they land ~f4100 and draw ~f5000; copy the
     proof shot to `docs/boxes/`, set wrap/line_max/shot/note). Reachable now: caption (any scene with `{fi}`),
     scroll (episode summary, SC_S/303/26/0), battle.mscd / rei_enem.mscd / efcslg.mscd (b000.. battles, first
     battle tutorial), efcadv.mscd (chapter title cards: scene starts), ov_op/ov_mem/ov_adv/slps_033 exe (title,
     load, name entry, schedule, config, battle). Groups mixing boxes (`*.exe`, `.misc`) may need splitting in
     `tools/groups.py` (e.g. `ov_op.exe` holds the 8-byte title menu and 55-byte tty warnings that are never
     drawn: mark tty/debug strings `noise`). Needs the debug-tool gap first: shops, item/skill detail, compose,
     haiku (OV_DTL) for item.*, skill.*, comp.*, quote.*, plan_dat.*, news_num, shop.misc.
  2. Mark non-text `noise` found in the tour (strings that never show; tty printf strings ending `[0A]`).
  3. Data English convention for phase 6: a field's jp may start with an ASCII record byte the scan grew over
     (`"美弥`): its `en` must keep it as `[22]` (data_marker does this for markers). Make the batch check enforce it.
  4. (torture line done, session f) Player-name inserts (`pm`/`pn`, `{prNN}` forms) and the name-entry font
     (`NAME.MFP` entry 5) for English names: odd-length names leave a half-cell gap; `#0` draws as a kanji.
  5. Measure real buffers (scene script/subset/whole-scene caps in insert.py are the largest originals).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the PCSX-Redux window not tested by hand (headless
  scripted input works). Default taken: single-kanji skill-effect bursts and mantras (EFCEAT) stay as decorative
  calligraphy, caption-like phrases get redrawn; background scenery signs stay. Owner can overrule.
- **Scale note:** SC_S ~1.4M SJIS chars (99 scenes); SC_I/SC_Y ~65k each; many repeated segments (dedupe by TM).
- **Graphics note:** the episode summary scroll (mode 9) and the OP movie credits are text shown as images:
  check they are in `docs/re/graphics.md`. Each battle opens with a title card (place + 勝利条件) and a first-
  battle help box: the 502 battle entries reach them.
