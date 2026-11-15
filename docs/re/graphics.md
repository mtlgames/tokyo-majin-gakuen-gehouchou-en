# Graphics text survey

Method: static sweep of every TIM in the data files (`tools/gfx_sweep.py`, sheets + `index.tsv` in
`work/gfx/sweep/`), then the marker-build tour in phase 5 for anything drawn otherwise. `tools/tim.py` finds TIMs
by a strict header check (~5,560 candidates on disc 1; data files are the same on all discs).

## Found so far

| Screen / use | File | TIM # (sweep index) | Content | Plan |
|---|---|---|---|---|
| ADV emotion input (感情入力) | `DATS/ADV/ADVSYS.MFP` | 7-14 (24×24 4bpp orbs) | kanji 愛 悩 喜 友 同 悲 冷 怒 on orbs | redraw (English word or letter per orb; space is 24×24) |
| ADV button hints | `DATS/ADV/ADVSYS.MFP` | 17, 19 | L1 R1 L2 R2 labels (Latin already) | keep |
| Boot logo | `DATS/SYSTEM/LOGO.MFP` | 2 | 崑崙 魔人プロジェクト studio logo | company logo: keep unless an English version exists (D5) |
| Boot logos | `DATS/SYSTEM/LOGO.MFP` | 0, 1 | Asmik Ace, SHOUT! DESIGN WORKS (English) | keep |
| Title menu | title screen | ? | 始めから / 続きから drawn in the title art | find source (not in LOGO.MFP; look in OV_OP / OPENING.MFP / DISC.MFP) |
| Title | title screen | ? | 東京魔人學園外法帖 vertical red logo | no official English logo known: keep (D5) |

## Still to sweep (TIM count)

Rendered and not yet reviewed: `DAT/TIM/*` (6 single TIMs: GAMESHOW, LOADGAGE, MIKATA 味方, SIM_PACK, SYOUBU
勝負, TEKI 敵 - names suggest battle banners), `DATS/SYSTEM/SYSFONT.TIM`, `DATS/SYSTEM/DISC.MFP` (3).

Not rendered yet, UI-likely first: `DATS/MEM/SAVELOAD.MFP` (74), `DATS/MEM/GRP.MFP` (66), `DATS/SLG/CARD.MFP`
(258), `LEAF.MFP` (5), `DATS/TALK/BG.MFP` (6), `KEEP.MFP` (20), `DATS/SYSTEM/EXTFONT.MFP` (40), `EXTRUBY.MFP` (3),
`DATY/FIVE_BG/*` (BACK_BG 20, BTL_END 44, CHNAME7 2, CH_PIC 3, CH_PIC7 2, CURBTN 1, DETAILS 25, HAIKEI 9, HENSEI 12,
HEN_DAT 10, HOSI 24, NAME 2, OPENING 11), `DATY/COMP/SIKI.MFP` (35), `EXPERI.MFP` (2), `DATY/SHOP/*` (ITEM_SP 23,
NEWS 8, **NEWS_D 269 - newspapers, likely heavy text art**, Y_BG 80, SHOP*, YORI_*, HOLYLAND 4, ...),
`DAT/ITEM/*`, `DATY/ITEM/ITEM.MFP` (155), `W01-W27.MFP` (~600, item icons?), `DAT/MAP/MAP.MFP` (11),
`DATS/ADV/NAME.MFP` (1), `DATS/ADV/BGSCR.MFP` (53), `BGCRS.MFP` (168), `DATY/ANIMA/HEN_ANIM.MFP`, overlays.
Low-text-likelihood bulk (sample only): `DATS/ADV/BGPIC.MFP` (910 backgrounds), `CHR.MFP` (776 portraits),
`DATS/EFFECT/EFCEAT.MFP` (884), `DAT/ANIMA/C_ANIM.MFP` (420), `DATY/COMP/SK_PIC.MFP` (376).
No TIMs found (other image format, or none): `DAT/MAP/BATTLE.MFP`, `REI_ENEM.MFP`, `DATS/EFFECT/EFCSLG.MFP`,
`EFCADV.MFP` - check what they hold. FMV `GEHOU_*.STR` may carry text (opening): check in phase 8.
