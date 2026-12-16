"""Insert script/ text into the game files (docs/re/font.md).

    python -X utf8 tools/insert.py OUTDIR [--marker] [--qa ID=TEXT]..

Writes each changed file to OUTDIR/<disc path> and returns the list (build.py points mkpsxiso at them).
A page's `en` wins; an empty `en` keeps the Japanese, or with --marker becomes `<id> filler` at the Japanese
width (2 letters per original glyph, same line breaks). English runs: letters pair into digraph glyphs, any
non-ASCII char (【 】 Ψ ...) keeps its Shift-JIS code, `[xx]` is a raw byte.
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import choices  # noqa: E402
import cn2  # noqa: E402
import font  # noqa: E402
import mfp  # noqa: E402
import mscd  # noqa: E402
import scene  # noqa: E402
from extract import CMD_TOKEN, TBL, script_encode  # noqa: E402

REPO = os.path.join(HERE, "..")
TREE = os.path.join(REPO, "work", "disc1", "tree")
# Scene: one heap block, script and glyph subset used in place (SC_S 333 drew fine with 1628 > 1447 original glyphs);
# SC_S 71 leaves 0x656EC heap free and BG loads need 0x1B000 scratch: +0x1A35A over the largest original
# (docs/re/font.md §Heap). SUBSET_MAX is a sanity cap only.
SUBSET_MAX = 4096
SCENE_MAX = 0x60000
FILLER = "The quick brown fox jumps over the lazy dog. "
FURIGANA_GROUPS = {"item.30", "item.ruby", "skill.44"}  # tiny reading bars above names: blank (D9)
# equip2.28 (unit-name readings) is no longer a reading: the status header draws it as the full name (D50)
# battle "(reading)" lines under skill/enemy names: the attack popup draws them in the ruby font (white cells): blank
READING_GROUPS = {"battle.mscd", "rei_enem.mscd", "stat_scr.mscd", "siki_scr.mscd", "houjin.mscd"}
READING = re.compile(r"\(?[　ぁ-ヿ・ー]+\)")
# D52: a reading line with no ")" (`ろうにん` -> "ronin"): kana JP, lowercase romaji EN; capitalised ones are names ("Peck")
BARE_READING = re.compile(r"[　ぁ-ヿ・ー]+"), re.compile(r"[a-z' -]+")
RAW = re.compile(r"\[([0-9A-Fa-f]{2})\]")
# glyph packs stored as MFP entries: disc-swap messages (OV_DISC), talk mode (OV_TALK tabs), EX_BUKI weapon names
EMBEDDED_FPK = {"DATS/SYSTEM/DISC.MFP": [0], "DATS/TALK/KEEP.MFP": [0], "DATY/FONT/EX_BUKI.MFP": list(range(17))}
RUBY = re.compile(r"\{l\}(.*?)\{\(\}.*?\{\)\}")
KEEP = re.compile(r"【[^】]*】|[Ψσ]|\[[0-9A-Fa-f]{2}\]")  # speaker tags, choice markers, raw bytes stay


def code_of(ch):
    b = ch.encode("cp932")
    return (b[0] << 8) | b[1] if len(b) == 2 else None


def marker(e):
    """Japanese page -> marker page: commands kept, ruby dropped, text replaced at the same width."""
    jp = e["jp"]
    head, tail = (jp.split("{_}", 1) + [None])[:2]
    head = RUBY.sub(r"\1", head)
    tag = "<" + e["id"].replace("SC_", "") + ">"
    out, first, pos = [], True, 0
    for m in list(CMD_TOKEN.finditer(head)) + [None]:
        run = head[pos:m.start() if m else len(head)]
        q = 0
        for k in list(KEEP.finditer(run)) + [None]:
            plain = run[q:k.start() if k else len(run)]
            if plain:
                width = 2 * len(plain)
                fill = (tag + " " if first else "") + FILLER * (width // len(FILLER) + 1)
                out.append(fill[:max(width, len(tag) if first else 0)])
                first = False
            if k:
                out.append(k[0])
                q = k.end()
        if m:
            out.append(m[0])
            pos = m.end()
    return "".join(out) + ("{_}" + tail if tail is not None else "")


DATA_RUN = re.compile(r"【|】|[Ψσ　]|\[[0-9A-Fa-f]{2}\]|[\x20-\x7e]|[^\x20-\x7e【】Ψσ　\[]+")


def data_marker(e, tag, fill=False, vwf=False):
    """Japanese data string -> marker in place: every SJIS run becomes letters at its byte width, the first run
    starting with `tag`; 【】Ψσ, `　`, raw bytes and ASCII (often a record byte the scan grew over) stay as bytes.
    fill: `　` padding becomes letters too, so a shot shows whether the whole field fits its box (width gate).
    vwf: a proportional field (D40/D41), where a letter outside font.PROP_SINGLE (the tag's #) takes 2 bytes."""
    def cut(s, width):
        while vwf and sum(1 if c in font.PROP_SINGLE else 2 for c in s) > width:
            s = s[:-1]
        return s[:width]
    out, first = [], True
    jp = re.sub("　+", lambda m: "ﾛ" * (2 * len(m[0])), e["jp"]) if fill else e["jp"]  # 1-byte stand-ins
    for m in DATA_RUN.finditer(jp):
        s = m[0]
        if len(s) == 1 and " " <= s <= "~":
            out.append(f"[{ord(s):02X}]")
        elif s[0] in "【】Ψσ　[":
            out.append(s)
        else:
            width = len(TBL.encode(s))
            fill = (tag + " " if first else "") + FILLER * (width // len(FILLER) + 1)
            out.append(cut(fill, width))
            first = False
    return "".join(out)


def cn2_marker(jp, k):
    """Address form -> marker: name commands kept, each Japanese run becomes `%k` letters at its byte width."""
    return re.sub(r"[^{}]+(?![^{]*\})", lambda m: f"%{k:02d}{FILLER}"[:len(TBL.encode(m[0]))], jp)


class Encoder:
    """Text -> bytes. Japanese pages go through jp.tbl; English pages through the digraph map."""

    def __init__(self, used):
        self.free = iter(font.pool(used))
        self.map = {"  ": 0x8140}

    def plan(self, texts, tabs=(), vwf=(), fits=(), tails=()):
        """Fix the pair -> code map from every English text, sorted (stable across builds). tabs: "rot": "tab"
        labels (whole word in 2 turned cells, font.word_rot); vwf: proportional texts (item descriptions);
        fits: (text, ("fit", cells)) names packed into their field; tails: texts paged with page(tail=True)."""
        need = {k for t in tabs for k in self.keys(t, "tab")}
        need |= {k for t, f in fits for c in self.chunks(t) if isinstance(c, str) for k in self.keys(c, f)}
        need |= {k for t in vwf for c in self.chunks(t) if isinstance(c, str) for k in self.keys(c, "vwf")}
        # by position, not text: one name can be plain in one file and a tail in another (WAZA_IN / STAT_SCR)
        for t, tail in [*((t, False) for t in texts), *((t, True) for t in tails)]:
            runs = self.runs(t)
            for n, (run, rot) in enumerate(runs):
                cs = self.chunks(run)
                for i, chunk in enumerate(cs):
                    if isinstance(chunk, str):
                        need.update(self.keys(chunk, "tail" if tail and n == len(runs) - 1
                                              else self.plate(cs, i, rot)))
        for p in sorted(need - set(self.map), key=lambda p: (isinstance(p, tuple), p)):
            self.map[p] = font.prop_code(p[1]) if p[:1] == ("v",) else next(self.free)
        self.vwf = {c for p, c in self.map.items() if p[:1] == ("v",)}  # not written into FONT1 / EXTFONT
        self.glyph = {c: font.digraph(*p) if isinstance(p, str) else font.prop_glyph(p[1]) if p[0] == "v" else font.prop_run(p[1]) if p[0] == "p" else
                      font.word_rot(p[1])[p[2]] if p[0] == "t" else font.digraph_rot(*p[1])
                      for p, c in self.map.items()}

    @staticmethod
    def plate(chunks, i, rot):
        """A run right before 】 (a speaker plate's name, a [Turn Flow] term): an odd one ends in a 3-letter cell,
        not a pad half-cell (【Omasa 】, D29). speakers() encodes the table's names the same way (OV_ADV strcmp)."""
        return "tail" if not rot and i + 1 < len(chunks) and chunks[i + 1] == ("jp", "】") else rot

    @staticmethod
    def runs(text):
        """Page text -> [(text between {cmd} tokens, in the {fi}..{fo*} vertical location caption)]."""
        out, rot = [], False
        for i, s in enumerate(CMD_TOKEN.split(text)):
            if i % 2:
                rot = s == "fi" or (rot and not s.startswith("fo"))
            else:
                out.append((s, rot))
        return out

    @staticmethod
    def keys(chunk, rot):
        """Letter pairs -> map keys: ('r', pair) for turned caption glyphs (a blank pair is the same either way);
        ('t', word, cell) for a "tab" label; ('v', cell) for proportional text (rot "vwf", font.prop_cells)."""
        if rot == "tab":
            return [("t", chunk, i) for i in range(2)]
        if rot == "vwf":
            return [("v", c) for c in chunk]
        if rot == "vwfp":  # credits (D44): a rare letter goes in a 16-px cell with its neighbours, all drawn at
            out, i = [], 0  # their own advances (font.prop_window). The credits draw a 2-byte code white at an odd
            while i < len(chunk):  # byte offset ("Arts █sion"): the cell then takes an odd count of letters before it
                if chunk[i] in font.PROP_SINGLE:
                    out.append(("v", chunk[i]))
                    i += 1
                    continue
                odd = sum(1 if k[0] == "v" else 2 for k in out) % 2
                singles = len(out) - next((j + 1 for j in range(len(out) - 1, -1, -1) if out[j][0] != "v"), 0)
                a, b = font.prop_window(chunk, i, [k for k in (odd, odd + 2, odd + 4) if k <= singles] or [odd])
                out = out[:len(out) - (i - a)] + [("p", chunk[a:b])]
                i = b
            return out
        if isinstance(rot, tuple):  # ("fit", cells): a name packed into its field (font.fit)
            return font.fit(chunk, rot[1])
        if rot == "tail":  # an address form's end: the dialogue goes on after it, so an odd run takes one 3-letter
            return font.fit(chunk, len(chunk) // 2, end=True) if len(chunk) % 2 and len(chunk) > 2 else font.pairs(chunk)
            # cell where letters squeeze least, not a pad half-cell ("Hiyuu-dono ." playtest A2)
        return [("r", p) if rot and p != "  " else p for p in font.pairs(chunk)]

    @staticmethod
    def chunks(run):
        """English run -> [ascii str | ('jp', str) | ('raw', int)]."""
        out, buf = [], ""
        for m in re.finditer(r"\[([0-9A-Fa-f]{2})\]|(.)", run, re.S):
            if m[1]:
                out += [buf, ("raw", int(m[1], 16))] if buf else [("raw", int(m[1], 16))]
                buf = ""
            elif m[2] in font.CHARSET:
                buf += m[2]
            else:
                if buf:
                    out.append(buf)
                    buf = ""
                out.append(("jp", m[2]))
        return out + ([buf] if buf else [])

    def run(self, text, english, drawn, rot=False):
        """One text run -> bytes; adds the codes it draws to `drawn`. `rot`: caption text (turned glyphs)."""
        if not english:
            drawn.update(c for c in map(code_of, RAW.sub("", text)) if c)
            return TBL.encode(text)
        out = bytearray()
        cs = self.chunks(text)
        for i, c in enumerate(cs):
            if isinstance(c, str):
                for p in self.keys(c, self.plate(cs, i, rot)):
                    out += font.prop_bytes(self.map[p]) if p[:1] == ("v",) else self.map[p].to_bytes(2, "big")
                    drawn.add(self.map[p])
            elif c[0] == "raw":
                out.append(c[1])
            else:
                out += TBL.encode(c[1])
                drawn.add(code_of(c[1]))
        return bytes(out)

    def page(self, text, english, drawn, tail=False):
        """Page text with {cmd} tokens -> bytes; codes drawn in the main font go to `drawn` (not ruby readings,
        which use the RPK subset, nor the lists after {_}). tail: the last run ends mid-sentence (keys "tail")."""
        out, pos, quiet, rot = bytearray(), 0, False, False
        for m in list(CMD_TOKEN.finditer(text)) + [None]:
            out += self.run(text[pos:m.start() if m else len(text)], english, set() if quiet else drawn,
                            "tail" if tail and not m else rot)
            if m:
                out += m[1].encode("ascii")
                pos = m.end()
                quiet = m[1] in ("(", "_") or (quiet and m[1] != ")")
                rot = m[1] == "fi" or (rot and not m[1].startswith("fo"))
        drawn.discard(None)
        return bytes(out)


TAG = re.compile(r"【([^】]*)】")
# record lists (0x54 layout below) whose strings insert rebuilds instead of writing in place, so they can grow past
# the JP bytes: file -> [(entry index, entry offset, end, max English bytes)]. NAME.MFP is read whole into the heap.
# NAME.MFP entry 3 = 出身地 province picker, 7 letters per column (docs/boxes/name_province.png); entry 4 record 2 =
# 四大 picker line (道　天　地　王, 2 cells an item): 4 cells an item, OV_ADV_PATCHES give it the province cursor
GROWN_LISTS = {"DATS/ADV/NAME.MFP": [(3, 0x43E0, 0x4774, 8), (4, 0x4774, 0x48B0, 34)]}
# MSCD files whose text instructions insert rewrites at any length (tools/mscd.py relocates the jumps): staff roll /
# cast credits / chapter cards (EFCADV), battle tutorial and 方陣技 cut-ins (EFCSLG). Lines are centred or start
# left on the 320-px screen: 40 letters (docs/boxes.tsv efcadv/efcslg)
EXTFONT = "DATS/SYSTEM/EXTFONT.MFP"
EXTRUBY = "DATS/SYSTEM/EXTRUBY.MFP"
NAME_MFP = "DATS/ADV/NAME.MFP"
ADV_DRAWN = {"DATS/OV/OV_ADV.BIN", "DATS/ADV/NAME.MFP", "DATS/ADV/ADVSYS.MFP"}  # data drawn with the scene subset
# SIKI_SCR (shikigami names, 40-letter top line) and STAT_SCR (battle skill names, 46) too (D4: full names, no cuts)
GROWN_MSCD = {"DATS/EFFECT/EFCADV.MFP": 40, "DATS/EFFECT/EFCSLG.MFP": 40, "DAT/SYSTEM/SIKI_SCR.MFP": 40,
              "DAT/SYSTEM/STAT_SCR.MFP": 46,
              # battle map / 霊場 enemy scripts: no jumps; grown for the one-kanji names (土 terrain, 侍 units)
              "DAT/MAP/BATTLE.MFP": 40, "DAT/MAP/REI_ENEM.MFP": 26,
              "DAT/SYSTEM/HOUJIN.MFP": 40}  # battle help formation names (D33)
# only their one-kanji strings and GROWN_IDS grow; the rest stay in place
GROWN_ONE = {"DAT/MAP/BATTLE.MFP", "DAT/MAP/REI_ENEM.MFP", "DAT/SYSTEM/HOUJIN.MFP"}
# D33 long-vowel names past their JP bytes (Kudo -> Kudou), in GROWN_ONE files
GROWN_IDS = {"DAT/MAP/BATTLE.MFP@9B0E", "DAT/MAP/BATTLE.MFP@16B6A", "DAT/MAP/BATTLE.MFP@48112",
             "DAT/MAP/BATTLE.MFP@E0EAA", "DAT/MAP/BATTLE.MFP@104C26", "DAT/MAP/BATTLE.MFP@11E7AE",
             "DAT/MAP/REI_ENEM.MFP@5034A", "DAT/SYSTEM/HOUJIN.MFP@45F2", "DAT/SYSTEM/HOUJIN.MFP@78A2"}
# skill / formation names grow there too, so each skill has one English name everywhere (D48); JSONs of the lists
SKILL_LISTS = ("DATY_FONT_WAZA_IN.MFP", "DATY_FONT_SKILL_WAZA_Y.MFP", "DATY_FONT_HOUJIN.MTP")
_skill_names = None


def skill_names():
    """JP names in the skill / formation lists (trailing 　 dropped)."""
    global _skill_names
    if _skill_names is None:
        _skill_names = frozenset(e["jp"].rstrip("　") for f in SKILL_LISTS for e in json.load(
            open(os.path.join(REPO, "script", "data", f + ".json"), encoding="utf-8"))["entries"])
    return _skill_names
# MSCD files whose lines carry their own x (op 7 var 0xB3, set for the JP width): insert re-places them. Not
# EFCSLG: its tutorial pages set x per fragment beside figures (docs/boxes.tsv efcslg: English fits in place)
PLACED_MSCD = {"DATS/EFFECT/EFCADV.MFP"}
VWF_MSCD = "DATS/EFFECT/EFCADV.MFP"  # its lines draw in the proportional font (credits beside photos, D44)
# ...but its tutorial pages' lines centred on the screen (x in half pixels) are re-centred (mscd.recentre)
TUTORIAL_MSCD = ("DATS/EFFECT/EFCSLG.MFP", range(1138, 1149))
# Battle turn counter (第N戦 top-left, docs/re/hud.md): "Turn 13" as text. The 第/戦 sprites are blanked
# (gfx_menus.sim_pack); TURN_CODE replaces the numeral builder at 0x80024A08 and writes the number cells after
# "Tu" "rn" in TURN_BUF (entry SLPS_033.30@3CC4, an unused libcd printf): 1-9 one tens-table cell " n" (0x800D4D28),
# 10-99 tens " t" + units "u " (0x80012EC4; "0 " at 0x800D4D3C). Both draw calls read TURN_BUF, x 0x14 -> 8.
TURN_BUF = 0x800134C4
TURN_AT, TURN_ORIG = 0x80024A08, (0x310500FF, 0x2CA2000B)  # andi a1,t0,0xFF; sltiu v0,a1,11 (asserted)
TURN_CODE = [  # armips, 45 words; exits to 0x80024B84 with v1 = [gp+0x8F8], v0 = 0x14 + 0x10 * cells
    0x310500FF, 0x3C098001, 0x252934C4, 0x2CA20064, 0x14400002, 0x00000000, 0x34050063, 0x3402000A, 0x00A2001B,
    0x00005012, 0x00005810, 0x3C03800D, 0x11400016, 0x24634D26, 0x000A1040, 0x00431021, 0x90440000, 0x90460001,
    0xA1240004, 0xA1260005, 0x11600006, 0x3C028001, 0x000B2040, 0x00441021, 0x90442EC2, 0x10000003, 0x90462EC3,
    0x90640016, 0x90660017, 0xA1240006, 0xA1260007, 0xA1200008, 0x8F8308F8, 0x080092E1, 0x34020054, 0x00051040,
    0x00431021, 0x90440000, 0x90460001, 0xA1240004, 0xA1260005, 0xA1200006, 0x8F8308F8, 0x080092E1, 0x34020044]
# Proportional text (VWF, item descriptions, docs/re/font.md): the text-draw routine 0x8003557C (per code: glyph
# upload loop 0x80035460, sprite at x, x += 8 for codes 0x8740-0x8784 else 16) skipped bytes that lead no 2-byte
# code. VWF_CODE (armips, in TURN_CODE's dead tail: the old numeral builder, nothing jumps or branches into it):
# ADV (x += the 4-bit width table entry for codes 0xFAxx), DRAW / UPLOAD (a byte 0xA0-0xDF goes on as code
# 0xFA00|byte), CELLS (strlen for the slot's cell count, + 1 per such byte), then font.prop_table() at VWF_TABLE.
# VWF = False: descriptions in digraph cells again (desc.py WIDTH 22).
VWF = True
VWF_AT, VWF_ORIG, VWF_TABLE = 0x80024ABC, 0x3C02CCCC, 0x80024B58  # lui v0, 0xCCCC (old builder, asserted)
VWF_CODE = [
    0x3C098002, 0x00081A02, 0x2463FF06, 0x146043C8, 0x3102003F, 0x00021842, 0x01234821, 0x91294B58, 0x30420001,
    0x00021080, 0x00494806, 0x3129000F, 0x0800D688, 0x02E9B821, 0x2462FF60, 0x2C420040, 0x104043C8, 0x00601021,
    0x240300FA, 0x0800D5E2, 0x2694FFFF, 0x2622FF60, 0x2C420040, 0x10404289, 0x02201021, 0x241100FA, 0x0800D53B,
    0x2652FFFF, 0x00001021, 0x90830000, 0x24840001, 0x10600005, 0x24420001, 0x2463FF60, 0x2C630040, 0x1000FFF9,
    0x00431021, 0x03E00008, 0x2442FFFF]
VWF_HOOKS = [(0x800359E4, 0x8FA80034, 0x080092AF), (0x800359E8, 0x00000000, 0x8FA80034),  # j ADV; lw t0,0x34(sp)
             (0x8003577C, 0x104000A8, 0x1040BCDD), (0x800354E0, 0x10400017, 0x1040BD8B),  # beqz v0, DRAW / UPLOAD
             (0x80033F54, 0x0C03426C, 0x0C0092CB)]  # jal strlen -> jal CELLS
assert VWF_AT >= TURN_AT + 4 * len(TURN_CODE) and VWF_AT + 4 * len(VWF_CODE) == VWF_TABLE <= 0x80024B84 - 32
# D41: the same letters in the list text routine (upload 0x80035E14, draw 0x80035F30; 12-px cells: list rows, equip
# slots), patched in place (armips source tools/vwf2.asm): the byte tests take 0xA0-0xDF as code 0xFA00|byte, draw
# keeps the first byte at 0x2C(sp) (unused) and the advance calls VWF2_W at 0x8001339C (intr.c error strings after
# NAME_ROT_CODE + the DMA error's MADR format): 3/4 of the VWF_TABLE width, else 12. (address, original, new words)
VWF2 = [(0x80035E78, [0x00000000, 0x2622FF80, 0x2C420020, 0x14400005, 0x26520001, 0x2622FF20, 0x2C420020, 0x10400017,
                      0x00000000],
         [0x26520001, 0x2E220080, 0x1440001C, 0x2622FF60, 0x2C420040, 0x10400003, 0x00000000, 0x241100FA, 0x2652FFFF]),
        (0x800360F0, [0x00000000, 0x2462FF80, 0x2C420020, 0x14400005, 0x26730001, 0x2462FF20, 0x2C420020, 0x10400097,
                      0x00000000],
         [0x26730001, 0x2C620080, 0x1440009C, 0x2462FF60, 0x2C420040, 0x10400003, 0xAFA3002C, 0x240300FA, 0x2673FFFF]),
        (0x80036340, [0x3C02800E, 0x8442406E, 0x00000000, 0x14400006, 0x00000000, 0x97A90018, 0x00000000, 0x2529000C,
                      0x0800D8DB, 0xA7A90018, 0x27DE000C],
         [0x8FA8002C, 0x0C004CE7, 0x2503FF60, 0x3C03800E, 0x8463406E, 0x97A90018, 0x14600003, 0x01224821, 0x0800D8DB,
          0xA7A90018, 0x27DE000C])]
VWF2_W = (0x8001339C, [0x2C630040, 0x1060000C, 0x3102003F, 0x00021842, 0x3C0A8002, 0x01435021, 0x914A4B58, 0x30420001,
                       0x00021080, 0x004A5006, 0x314A000F, 0x000A1082, 0x03E00008, 0x01421023, 0x03E00008, 0x2402000C])
assert VWF_TABLE == 0x80024B58  # VWF2_W reads it (lui 0x8002 / 0x4B58)
# (address, original, new word)
CODE_PATCHES = [(0x80024B94, 0x24060014, 0x24060008), (0x80024BD0, 0x24060015, 0x24060009),  # turn text x
                (0x80024BA8, 0x8F8508F8, 0x3C058001), (0x80024BB0, 0x24A501EA, 0x24A534C4),  # a1 = TURN_BUF
                (0x80024BD8, 0x8F8508F8, 0x3C058001), (0x80024BE4, 0x24A501EA, 0x24A534C4),
                # skill-list tab 技 (one cell, y+0x14 to centre it) -> y+0x0B as 方陣: "Arts" is 2 turned cells (D28)
                (0x80053904, 0x24E70014, 0x24E7000B), (0x800638AC, 0x24E70014, 0x24E7000B),
                # status header, player: given name + its reading at x 0x63 = surname x + 3 cells, so a 3-syllable
                # romaji surname ran into it ("Ken taHaruto"); +8 px (D38)
                (0x8005C364, 0x24060063, 0x2406006B), (0x8005C3E8, 0x24060063, 0x2406006B),
                # status header, party unit (EQUIP2 record s0): surname +0 and given +7 (4 bytes: "Kasumi Baig") ->
                # one Western-order full name from the reading field +0xC; then j to the epilogue 0x8005C518 skips
                # the given name and the ruby reading bar (an empty string there hung the menus) (D50)
                (0x8005C470, 0x02002821, 0x2605000C), (0x8005C4A8, 0x26050007, 0x08017146),
                # default given name 龍斗 (D45): copied as 4 bytes + NUL (lwl/lwr + lb, swl/swr + sb) into an 8-byte
                # buffer (its reading follows), so "Tatsuto" (タつと) was cut. Now two words: lb -> lw, sb -> swl, and
                # the next reload of the same struct pointer -> swr. The source slot's zero pad gives the NULs (PADDED)
                (0x8001517C, 0x81690004, 0x8D690004), (0x80015188, 0xA069002A, 0xA869002D),
                (0x8001518C, 0x8F830888, 0xB869002A)]
OV_ADV_PATCHES = [(0x800ED784, 0x81270004, 0x8D270004), (0x800ED790, 0xA087005A, 0xA887005D),  # the same in OV_ADV
                  (0x800ED794, 0x8C643B04, 0xB887005A),
                  # 出身地 box (window 0 of the province screen): 76 px wide left the name 2 cells after the label at
                  # x 42 ("Origin Musa"); 108 px holds 4 (the underline already runs to 106), x moved to stay centred
                  (0x801002EC, 0x2405007A, 0x2405006A), (0x801002FC, 0x2405004C, 0x2405006C),
                  # birthday box: the 四大 word sat at x 136 of 154 px ("Born Wa"); after "Born" at 112, box 8 px
                  # wider for Heaven / Earth (3 cells), x moved to stay centred
                  (0x8010100C, 0x24060088, 0x24060070), (0x801010B8, 0x24050053, 0x2405004F),
                  (0x801010C8, 0x2405009A, 0x240500A2),
                  # 四大 picker (mode 3): its cursor took 2 cells an item; branch to the province picker's (64 px
                  # slots, x 2 + 64 col); window 7 in that mode 116 -> 260 px wide, centred (GROWN_LISTS line)
                  (0x800FC278, 0x86420024, 0x1000FFBB), (0x80100D4C, 0x24050066, 0x2405001E),
                  (0x80100D98, 0x24050074, 0x24050104),
                  # province names drawn at x 64 col + 16 + 2, 16 px right of their cursor slot: a 7-letter name ran
                  # under the next column's cursor; s7 16 -> 0 puts each name at its slot's left edge
                  (0x800FC0B0, 0x24170010, 0x24170000)]
PADDED = {"SLPS_033.30@D3A38": 6, "DATS/OV/OV_ADV.BIN@14": 6}  # entry -> bytes it may take of its zero-padded slot
EXE = "SLPS_033.30"
# Player names (D38): typed with the kana picker and saved as kana codes, which every glyph pack keeps; each kana
# glyph is redrawn as its romaji (font.romaji), so the name reads as English wherever it is drawn.
# Save/load card name column (vertical, one 16 px cell per row): OV_MEM copies the save's surname / given name
# into the card struct with strcpy (jal 0x800D0990 at 0x800ED4C8 / 0x800ED510). Both calls go to NAME_ROT_CODE
# instead, a strcpy that adds K to every code in 0x829F..0x8396 (the kana): a block of free pool codes holding the
# turned romaji (font.romaji rot), so the name reads down the column like "Level" (D37). Lives over intr.c's $Id
# string and three error-only TTY printf formats.
ROMAJI = font.kana_romaji()
NAME_ROT = (0x80013344, b"$Id: intr.c,v 1.75 1997/02/07 09:00:36 makoto Exp $\0unexpected interrupt(%04x)\n\0"
            b"intr timeout(%04x:%04x)\n\0" + bytes(7) + b"DMA bus error: code=%08x\n\0")
NAME_ROT_CODE = [  # armips: lbu/sltiu 0x81 (1 byte) or code = b0<<8|b1; in kana range: addiu t0,t0,K (word 12)
    0x90A80000, 0x00000000, 0x2D090081, 0x1520000D, 0x24A50001, 0x90AA0000, 0x00084200, 0x010A4025, 0x250B7D61,
    0x2D6B00F8, 0x11600002, 0x00000000, 0x25080000, 0x00084A02, 0xA0890000, 0x24840001, 0x24A50001, 0xA0880000,
    0x1500FFED, 0x24840001, 0x03E00008, 0x00000000]


def kana_rot_k(used, stays):
    """Offset K (whole lead bytes) that moves every kana code onto a kanji code no text left in the build draws
    (pool codes, or kanji only translated text used): the turned-romaji block. Fewest taken-from-JP codes wins."""
    free = set(font.pool(used)) | {c for c in used if 0x889F <= c < 0xEAA5 and font.sjis_ok(c)} - stays
    ks = [(lead - 0x82) << 8 for lead in range(0x88, 0xE9)]
    ks = [k for k in ks if all(c + k in free for c in ROMAJI)]
    assert ks, "no free code block for the turned kana"
    return min(ks, key=lambda k: (sum(c + k in used for c in ROMAJI), k))



OV_MEM = "DATS/OV/OV_MEM.BIN"
NAME_JALS = (0x800ED4C8, 0x800ED510)
# Hub / pre-battle menu labels: OV_DTL calls 0x800ED394(prim, col, row, x, y) draw single 25x25 cells of the label
# sheet (DETAILS 6 / HENSEI 8) at a 30 px pitch, which split English words. Each call's `addiu a3, zero, x` moves
# to a 25 px pitch, the word centred where it was (docs/re/graphics.md, hub menu). (address, original x, new x)
OV_DTL = "DATY/OV/OV_DTL.BIN"
CELL_X = [(0x800ED788, 210, 212), (0x800ED7AC, 240, 237), (0x800ED7C4, 210, 212), (0x800ED7E0, 240, 237),
          (0x800ED7F8, 210, 212), (0x800ED814, 240, 237), (0x800ED82C, 180, 187), (0x800ED848, 210, 212),
          (0x800ED860, 240, 237), (0x800ED878, 270, 262), (0x800EDE10, 180, 187), (0x800EDE2C, 210, 212),
          (0x800EDE44, 240, 237), (0x800EDE5C, 270, 262), (0x800EDE74, 190, 195), (0x800EDE90, 220, 220),
          (0x800EDEA8, 250, 245), (0x800EDEC0, 210, 212), (0x800EDEDC, 240, 237), (0x800EDEF4, 210, 212),
          (0x800EDF10, 240, 237), (0x800EDF28, 210, 212), (0x800EDF44, 240, 237), (0x800EDF5C, 180, 187),
          (0x800EDF78, 210, 212), (0x800EDF90, 240, 237), (0x800EDFA8, 270, 262), (0x800EE6F0, 210, 212),
          (0x800EE714, 240, 237), (0x800EE72C, 180, 187), (0x800EE748, 210, 212), (0x800EE760, 240, 237),
          (0x800EE778, 270, 262)]


def ov_off(addr):
    return addr - 0x800ECBC8  # overlay load address (extract.OVERLAY_BASE)


# One-cell code labels whose English needs more than the 2 JP bytes (技 -> Arts): written into free EXE space and
# every reference repointed (.word, or lui + addiu whose lui serves only that addiu). Only labels passed by pointer
# to a draw call (0x8003557C / 0x80035F30); inline 3-byte copies (禁 奇 偶) can't move. Entry id -> byte budget.
MOVED = {"SLPS_033.30@D3A94": 6, "SLPS_033.30@D3CE4": 6, "SLPS_033.30@D3DA4": 6,  # 技 plaque, equip tabs x2
         "SLPS_033.30@D3E90": 6, "SLPS_033.30@D4228": 6, "SLPS_033.30@D4264": 6,  # 文 mon
         "SLPS_033.30@D3F40": 6, "SLPS_033.30@D3F44": 6,  # 陽 陰
         "SLPS_033.30@D4064": 6, "SLPS_033.30@D40B0": 6, "SLPS_033.30@D3E68": 6,  # 雹 劉 (name lists)
         "DATS/OV/OV_ADV.BIN@B2C": 6, "DATS/OV/OV_ADV.BIN@B30": 6,  # 遅 速 text speed
         # 四大 on the birthday plate (王 地 天 道: King Earth Heaven Way), backlog emotion names (怒 .. 愛)
         **{f"DATS/OV/OV_ADV.BIN@{o:X}": 8 for o in (0x8A4, 0x8A8, 0x8AC, 0x8B0, *range(0xAE4, 0xB04, 4))},
         # options screen labels written out in full (owner 2026-12-01): Sound, Vibration, Ally/Foe Animation
         "SLPS_033.30@D3B44": 7, "SLPS_033.30@D3B3C": 11, "SLPS_033.30@14E0": 15, "SLPS_033.30@14D4": 15,
         # D33 long-vowel name 九桐 Kudou (pointer table 0x800E3878..). Not 緋勇 OV_ADV@4 / EXE@D3A28: the default
         # surname is copied as one word into the player's 4-byte name buffer (OV_ADV+B74, EXE+5934: lw, sw; NUL
         # at +4), so it stays 2 cells: ヒゑ "Hiyuu" (font.kana_romaji; EXE+A9788 is the $gp setup, not a ref). The
         # given name's copy is patched instead (CODE_PATCHES, D45)
         "SLPS_033.30@D4098": 8,
         # D49 full names where the box has room: "<item> from <name>" message (pointer table 0x800D541C), shop
         # menu 鑑定 (3 cells shown), 霊場 prize names (pointer table 0x800DAC04; JP fields run to 7 cells)
         "SLPS_033.30@D4090": 13, "SLPS_033.30@D4068": 11, "SLPS_033.30@D40C4": 9, "SLPS_033.30@D40D4": 9,
         "SLPS_033.30@D40E4": 9, "SLPS_033.30@D40EC": 9, "SLPS_033.30@D40F4": 9, "SLPS_033.30@D3ECC": 7,
         "SLPS_033.30@35E4": 15, "SLPS_033.30@3650": 15, "SLPS_033.30@3678": 15, "SLPS_033.30@D4208": 11,
         "SLPS_033.30@D4200": 9, "SLPS_033.30@D41F8": 13, "SLPS_033.30@D41F0": 15, "SLPS_033.30@D41E8": 13,
         "SLPS_033.30@D41E0": 11}
MOVED_REFS = {}  # entry id -> refs to use instead of the extracted ones
# SDK debug printf formats (libgpu / libcd: TTY only, never drawn): free for MOVED strings. (address, original)
FREE_EXE = [(0x80013AA4, b"GPU timeout:que=%d,stat=%08x,chcr=%08x,madr=%08x\n"),
            (0x80013930, b"SetGraphDebug:level:%d,type:%d reverse:%d\n"),
            (0x800134F4, b"CD_newmedia: Read error (PT:%08x)\n"), (0x8001354C, b"CD_newmedia: %d dir entries found\n"),
            (0x80013454, b"CdSearchFile: searching %s...\n"), (0x800135D0, b"CD_cachefile: %d files found\n"),
            (0x80013490, b"CD_newmedia: Read error in cd_read(PVD)\n"),  # 0x800134C4: TURN_BUF
            (0x800138FC, b"ResetGraph:jtb=%08x,env=%08x\n"), (0x80013970, b"DrawSyncCallback(%08x)...\n"),
            (0x80013A14, b"ClearOTag(%08x,%d)...\n"), (0x80013A2C, b"ClearOTagR(%08x,%d)...\n"),
            (0x80013A58, b"PutDrawEnv(%08x)...\n"), (0x80013A70, b"DrawOTagEnv(%08x,&08x)...\n"),
            (0x80013A8C, b"PutDispEnv(%08x)...\n"), (0x8001391C, b"ResetGraph(%d)...\n"),
            (0x8001395C, b"SetGrapQue(%d)...\n"), (0x8001398C, b"SetDispMask(%d)...\n"),
            (0x800139A0, b"DrawSync(%d)...\n"), (0x80013A44, b"DrawOTag(%08x)...\n")]


def exe_off(addr):
    return addr - 0x80010000 + 0x800


def lui_of(code, lo):
    """File offset of the lui that the lo16 instruction at `lo` pairs with; asserts no other instruction uses it."""
    w = int.from_bytes(code[lo:lo + 4], "little")
    rs = (w >> 21) & 31
    assert w >> 26 == 0x09, f"{lo:X}: not addiu"
    for i in range(lo - 4, lo - 33 * 4, -4):
        v = int.from_bytes(code[i:i + 4], "little")
        if v >> 26 == 0x0F and (v >> 16) & 31 == rs:
            break
        assert not ((v >> 26) in (0x08, 0x09, 0x0D, 0x0F, 0x20, 0x21, 0x23, 0x24, 0x25) and (v >> 16) & 31 == rs), \
            f"{lo:X}: base register rewritten before the lui"
    else:
        raise AssertionError(f"{lo:X}: no lui")
    for j in range(i + 4, i + 33 * 4, 4):  # other users of the lui value before the register is rewritten
        v = int.from_bytes(code[j:j + 4], "little")
        op = v >> 26
        if j != lo and op in (0x09, 0x0D, 0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B) and (v >> 21) & 31 == rs:
            raise AssertionError(f"lui at {i:X} also serves {j:X}")
        if j >= lo and op in (0x08, 0x09, 0x0D, 0x0F, 0x20, 0x21, 0x23, 0x24, 0x25) and (v >> 16) & 31 == rs:
            break
        if j >= lo and op == 0 and (v >> 11) & 31 == rs and v & 0x3F not in (0x08, 0x09):  # R-type writes rd
            break
    return i


def moves(docs):
    """[(entry, rel, new address, [(rel, file offset, new word)])] for the MOVED entries (packed into FREE_EXE)."""
    exe = open(os.path.join(TREE, EXE), "rb").read()
    assert all(exe[exe_off(a):exe_off(a) + len(s)] == s for a, s in FREE_EXE), "FREE_EXE: not the original bytes"
    free = [[a, a + len(s)] for a, s in FREE_EXE]
    out = []
    for d in docs:
        for e in d["entries"]:
            if e["id"] not in MOVED:
                continue
            n = MOVED[e["id"]]
            slot = next(f for f in free if f[1] - f[0] >= n)
            new, slot[0] = slot[0], slot[0] + n
            patches = []
            for r in MOVED_REFS.get(e["id"], e["refs"]):
                rel, off = r.split("+")
                off = int(off, 16)
                code = open(os.path.join(TREE, rel.replace(".w", "")), "rb").read()
                if rel.endswith(".w"):
                    patches.append((rel[:-2], off, new))
                    continue
                lui = int.from_bytes(code[lui_of(code, off):][:4], "little")
                lo = int.from_bytes(code[off:off + 4], "little")
                hi = (new + 0x8000) >> 16
                patches.append((rel, lui_of(code, off), (lui & 0xFFFF0000) | hi))
                patches.append((rel, off, (lo & 0xFFFF0000) | (new & 0xFFFF)))
            out.append((e, d["files"][0], new, patches))
    return out


def grown_max(e):
    """Byte budget of a data entry inside a GROWN_LISTS entry or a GROWN_MSCD file or MOVED, else None."""
    if e["id"] in MOVED:
        return MOVED[e["id"]] - 1  # NUL
    rel = e["files"][0] if "files" in e else e["id"].split("@")[0]
    if rel in GROWN_MSCD and e["kind"] == "mscd" and (rel not in GROWN_ONE or e["max"] == 2 or e["id"] in GROWN_IDS
                                                             or e["jp"] in skill_names()):
        return max(GROWN_MSCD[rel], e["max"])
    return next((mx for _, lo, hi, mx in GROWN_LISTS.get(rel, ()) if lo <= e["off"] < hi), None)


def list54(entry):
    """0x54 record list: u16 0x54, u16 n, n u32 record lengths, records each 4-aligned -> (pos, record) list."""
    n = int.from_bytes(entry[2:4], "little")
    pos, out = 4 + 4 * n, []
    for k in range(n):
        size = int.from_bytes(entry[4 + 4 * k:8 + 4 * k], "little")
        pos = (pos + 3) & -4
        out.append((pos, entry[pos:pos + size]))
        pos += size
    return out


def build54(head, recs):
    out = bytearray(head[:4] + b"".join(len(r).to_bytes(4, "little") for r in recs))
    for r in recs:
        out += b"\0" * ((-len(out)) % 4) + r
    return bytes(out + b"\0" * ((-len(out)) % 4))


def speakers(entry, tag_en, enc):
    """ADVSYS.MFP entry 0 (speaker table, D15, docs/re/text.md §Speaker table) with each JP tag's English form, so
    OV_ADV's strcmp of the page's 【name】 still finds the speaker id. Records: name NUL id, even length. A tag no
    English page uses keeps its Japanese bytes."""
    recs, ids = [], {}
    for _, r in list54(entry):
        name, rest = r.split(b"\0", 1)
        jp = TBL.decode(name, length=len(name))[0]
        en = tag_en.get(jp, set())
        assert len(en) <= 1, f"speaker 【{jp}】 has several English tags: {en}"
        # encoded as the page's plate (Encoder.plate: the run before 】 ends in a 3-letter cell), then 】 cut off
        new = enc.run(next(iter(en)) + "】", True, set())[:-2] if en else name
        assert ids.setdefault(new, rest[0]) == rest[0], f"speaker 【{jp}】: English tag already names id {ids[new]}"
        rec = new + b"\0" + rest[:1]
        recs.append(rec + b"\0" * (len(rec) % 2) if new != name else r)
    return build54(entry, recs)


YES_NO = re.compile(r"(?:は　?い|いいえ|　)+")


def yes_no(jp, en):
    """Yes/No menus: the cursor bar sits on each JP word's cells, so Yes / No is centred in the 8-px letter slots
    of はい / いいえ, JP spaces kept (same bytes). Applies to every translated string that is only those words."""
    if not en or not YES_NO.fullmatch(jp) or not jp.strip("　"):  # an all-blank JP slot is no menu
        return en

    def put(m):
        w, n = ("No" if m[0] == "いいえ" else "Yes"), 2 * len(m[0])
        k = (n - len(w) + 1) // 2
        return " " * k + w + " " * (n - len(w) - k)
    return re.sub(r"は　?い|いいえ", put, jp)


def load_docs(pattern):
    return [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(REPO, "script", pattern)))]


KANA = re.compile("[ぁ-んァ-ヶ]")


def codes(text):
    """Shift-JIS codes a text draws (commands and raw bytes dropped)."""
    return {c for c in map(code_of, RAW.sub("", CMD_TOKEN.sub("", text))) if c}


def jp_used():
    """Codes the Japanese text draws, with how many strings draw each (pack eviction keeps common kanji). Table
    fields without kana are skipped: most are binary read as SJIS (with them, 6,642 codes and only 4 left for
    digraphs)."""
    used = Counter()
    for p in glob.glob(os.path.join(REPO, "script", "**", "*.json"), recursive=True):
        for e in json.load(open(p, encoding="utf-8"))["entries"]:
            text = RAW.sub("", CMD_TOKEN.sub("", e["jp"]))
            if e.get("kind") == "noise" or (e.get("kind") == "field" and not KANA.search(text)):
                continue
            used.update(codes(text))
    return used


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--marker", nargs="*", metavar="PREFIX",
                    help="untranslated pages become <id> filler (only ids starting with a PREFIX, if given: bisecting)")
    ap.add_argument("--qa", action="append", default=[], help="ID=TEXT: override one page's English")
    ap.add_argument("--fill", action="store_true", help="data markers fill the whole field (box measuring)")
    ap.add_argument("--no-en", action="store_true", help="ignore script/ English (tests: identity and marker builds)")
    args = ap.parse_args(argv)
    qa = dict(x.split("=", 1) for x in args.qa)

    def en_of(e):
        return qa.get(e["id"]) or ("" if args.no_en else e["en"])

    full = font.fpk_parse(open(os.path.join(TREE, "DATS/ADV/FONT1.FPK"), "rb").read())
    font1 = set(full)
    full.update(font.fpk_parse(open(os.path.join(TREE, "DATS/ADV/FONT2.FPK"), "rb").read()))
    banks = {b: {d["scene"]: d for d in load_docs(f"scenes/{b}/*.json")} for b in scene.BANKS}

    def marked(i):
        return args.marker is not None and (not args.marker or i.startswith(tuple(args.marker)))

    pages = {}  # id -> (text, english)
    for docs in banks.values():
        for d in docs.values():
            for e in d["entries"]:
                en = en_of(e)
                pages[e["id"]] = (en, True) if en else ((marker(e), True) if marked(e["id"]) else (e["jp"], False))
    data_docs = load_docs("data/*.json")
    import groups  # noqa: E402 (imports this module)
    rows = list(groups.rows())
    furigana = {i for i, g, _, _ in rows if g in FURIGANA_GROUPS}
    reading_rows = {i for i, g, _, _ in rows if g in READING_GROUPS}
    from batches import desc_lines, name_lines  # lazy: batches imports insert
    vwf = desc_lines() | name_lines() if VWF else frozenset()  # item descriptions + names: proportional (D40, D41)
    # cast / staff credits, chapter cards: the MSCD text op draws through the same routine (D44)
    credits = {e["id"] for d in data_docs if VWF_MSCD in d["files"] for e in d["entries"]} if VWF else frozenset()
    vwf |= credits
    strings, tags = [], []  # (doc, entry, English text) for every data string that changes
    for d in data_docs:
        for e in d["entries"]:
            if e["kind"] == "noise":
                continue
            tag = f"#{len(tags):05d}"
            tags.append(f"{tag}\t{e['id']}\n")
            en = yes_no(e["jp"], en_of(e))
            reading = e["id"] in reading_rows and (READING.fullmatch(e["jp"]) or BARE_READING[0].fullmatch(e["jp"])
                                                   and BARE_READING[1].fullmatch(en or "X"))
            if not args.no_en and (e["id"] in furigana and not en or reading):  # D9/D21: blank
                en = "　" * (e["max"] // 2)  # an odd byte stays as the encoder pads it
            if en or marked(e["id"]):
                strings.append((d, e, en or data_marker(e, tag, args.fill, e["id"] in vwf)))
    # address forms ({prNN}): one table copied into every scene's sub-entry 4 (tools/cn2.py)
    cn2_doc = json.load(open(cn2.JSON, encoding="utf-8"))["entries"]
    forms = {e["off"]: (en_of(e) or (cn2_marker(e["jp"], k) if marked(e["id"]) else e["jp"]))
             for k, e in enumerate(cn2_doc)}
    forms_en = {e["off"] for e in cn2_doc if forms[e["off"]] != e["jp"]}
    opts = choices.load()  # choice menus, scene sub-entry 0 (tools/choices.py)
    opts_en = {k: {e["off"]: en_of(e) for e in v if en_of(e)} for k, v in opts.items()}
    used = jp_used()
    changed = {id(e) for _, e, _ in strings}
    from groups import DEAD_FILES, KEY_FILES, picker  # lazy: groups imports insert
    # dead files and keys are never drawn; the name picker draws from its own font (D10, D14)
    stays_jp = [e["jp"] for d in data_docs if not set(d["files"]) <= DEAD_FILES | KEY_FILES
                for e in d["entries"] if id(e) not in changed and e["kind"] != "noise" and not picker(e["id"])]
    stays_jp += [t for t, english in pages.values() if not english]
    stays_jp += [t for o, t in forms.items() if o not in forms_en]
    stays_jp += [e["jp"] for k, v in opts.items() for e in v if e["off"] not in opts_en.get(k, {})]
    stays = set().union(*map(codes, stays_jp))  # codes the Japanese left in the build still draws
    # no English: no romaji names, so no turned block (an all-JP build leaves no free lead-byte block for it)
    rot_k = 0 if args.no_en else kana_rot_k(used, stays)
    enc = Encoder(set(used) | {c + rot_k for c in ROMAJI})  # the turned-kana block stays out of the digraph pool
    # STAT_SCR skill names go into "『%s』 skill mastered!!" (OV_SLG@200): an odd one ends in a 3-letter cell, not
    # a pad half-cell before the bracket ("『Palm Hakkei 』", playtest A2; RAM copy traced to its MSCD)
    skill_jp = skill_names()
    rot_of = {id(e): "vwfp" if e["id"] in credits else "vwf" if e["id"] in vwf else ("fit", e["fit"]) if e.get("fit")
              else "tail" if "DAT/SYSTEM/STAT_SCR.MFP" in d["files"] and e["jp"] in skill_jp and len(t) % 2
              else e.get("rot", False) for d, e, t in strings}
    plain = lambda r: r not in ("tab", "vwf", "vwfp", "tail") and not isinstance(r, tuple)  # noqa: E731
    enc.plan([t for t, english in pages.values() if english]
             + [("{fi}" if rot_of[id(e)] else "") + t for _, e, t in strings if plain(rot_of[id(e)])]
             + [t for v in opts_en.values() for t in v.values()],
             [t for _, e, t in strings if rot_of[id(e)] == "tab"], [t for _, e, t in strings if rot_of[id(e)] == "vwf"],
             [(t, rot_of[id(e)]) for _, e, t in strings if isinstance(rot_of[id(e)], tuple) or rot_of[id(e)] == "vwfp"],
             [forms[o] for o in forms_en] + [t for _, e, t in strings if rot_of[id(e)] == "tail"])
    kana ={} if args.no_en else {c: font.romaji(r) for c, r in ROMAJI.items()}
    enc.glyph.update(kana)  # full fonts + EXTFONT get them below with the digraphs
    enc.glyph.update({c + rot_k: font.romaji(ROMAJI[c], rot=True) for c in kana})
    forms_drawn = set()
    open(os.path.join(REPO, "work", "digraphs.tsv"), "w", encoding="utf-8").writelines(
        f"{c:04X}\t{p}\n" for p, c in sorted(enc.map.items(), key=lambda x: x[1]))  # code -> pair, for font bugs
    orig4 = cn2.original()
    sub4 = cn2.build(orig4, {o: enc.page(t, o in forms_en, forms_drawn, tail=True) for o, t in forms.items()})

    blobs = {}  # disc path -> bytearray, loaded from the pristine tree on first use

    def blob(rel):
        if rel not in blobs:
            blobs[rel] = bytearray(open(os.path.join(TREE, rel), "rb").read())
        return blobs[rel]

    written = []
    # ADVSYS.MFP entries 5-7 are copies of the SC_S / SC_Y / SC_I headers: the game seeks scenes through them
    advsys = blob("DATS/ADV/ADVSYS.MFP")
    tag_en = {}  # JP speaker tag -> English tags it got in translated pages
    for docs in banks.values():
        for d in docs.values():
            for e in d["entries"]:
                text, english = pages[e["id"]]
                a, b = TAG.findall(e["jp"]), TAG.findall(text)
                if english and len(a) == len(b):
                    for j, k in zip(a, b):
                        tag_en.setdefault(j, set()).add(k)
    # ADV overlay / data strings (name-entry labels, provinces..) draw from the scene's glyph subset: a scene whose
    # kept glyphs (not drawn by its own text) prove such a screen gets the English digraphs of every such string its
    # old subset could draw (without them: white cells)
    adv_strings = []
    for doc, e, t in strings:
        if any(f in ADV_DRAWN for f in doc["files"]):
            jp = {c for c in map(code_of, RAW.sub("", e["jp"])) if c and c != 0x8140}
            en = set()
            if isinstance(rot_of[id(e)], tuple):  # fit names (provinces): their squeezed cells
                enc.run(t, True, en, rot_of[id(e)])
            else:
                enc.page(t, True, en)
            if jp:
                adv_strings.append((jp, en))
    _, ents = mfp.parse(advsys)
    advsys[:] = mfp.rebuild(bytes(advsys), {0: speakers(bytes(advsys[ents[0][1]:ents[0][1] + ents[0][2]]), tag_en, enc)})
    for bank, docs in banks.items():
        path = os.path.join(TREE, "DATS", "ADV", bank + ".MFP")
        data = open(path, "rb").read()
        flag, entries = mfp.parse(data)
        new = {}
        for k, (sid, off, size) in enumerate(entries):
            d = docs[sid]
            opt_en = opts_en.get((bank, sid), {})
            if not forms_en and not opt_en and not any(pages[e["id"]][1] for e in d["entries"]):
                continue
            inner = data[off:off + size]
            subs = [inner[o:o + s] for _, o, s in mfp.parse(inner)[1]]
            old = font.fpk_parse(subs[2])
            assert subs[4] == orig4,f"{bank} {sid}: sub-entry 4 is not the CN2 table"
            orig_drawn, drawn, segs = set(), set(forms_drawn if forms_en else ()), {}
            for e in d["entries"]:
                text, english = pages[e["id"]]
                enc.page(e["jp"], False, orig_drawn)
                segs.setdefault(int(e["id"].split("/")[2]), []).append(enc.page(text, english, drawn))
            for e in opts.get((bank, sid), []):  # the menu draws its options with the scene's glyphs too
                enc.page(e["jp"], False, orig_drawn if e["off"] in opt_en else drawn)
            sub0 = choices.apply(subs[0], {o: enc.run(t, True, drawn) for o, t in opt_en.items()})
            keep = set(old) - orig_drawn  # glyphs other code draws in this scene (emotion menu, names...)
            glyphs = {c: old[c] for c in keep}
            fits = [(jp, en) for jp, en in adv_strings if jp <= set(old) | font1]  # FONT1 in RAM: the fallback
            if any(jp & keep for jp, _ in fits):  # a glyph only these strings explain: their screen is drawn here
                for _, en in fits:
                    drawn |= en
            for c in drawn:
                glyphs[c] = enc.glyph.get(c) or old.get(c) or full[c]
            glyphs.update({c: kana[c] for c in glyphs.keys() & kana.keys()})  # runtime player name (D38)
            seg_bytes = []
            for i in range(d["segments"]):
                b = b"".join(segs[i])
                pad = d["pads"].get(str(i))
                seg_bytes.append(b + b"\0" * ((-len(b)) % 4 if pad is None else pad))
            script = script_encode(seg_bytes, d.get("table"))
            assert len(glyphs) <= SUBSET_MAX, f"{bank} {sid}: {len(glyphs)} glyphs > {SUBSET_MAX}"
            new[k] = mfp.rebuild(inner, {1: script, 2: font.fpk_build(glyphs), **({4: sub4} if forms_en else {}),
                                         **({0: sub0} if opt_en else {})})
            assert len(new[k]) <= SCENE_MAX, f"{bank} {sid}: scene {len(new[k]):#x} > {SCENE_MAX:#x}"
        if new:
            out = mfp.rebuild(data, new)
            blobs[f"DATS/ADV/{bank}.MFP"] = bytearray(out)
            hlen = 4 + 8 * len(entries)
            at = advsys.find(data[:hlen])
            assert at > 0 and advsys.find(data[:hlen], at + 1) < 0, f"{bank} header copy in ADVSYS.MFP"
            advsys[at:at + hlen] = out[:hlen]

    drawn_by = []  # (codes the Japanese drew, codes the new text draws) per changed data string
    grown = {}  # file -> {offset in file: new string bytes} for GROWN_LISTS records
    moved = {e["id"]: (new, patches) for e, _, new, patches in moves(data_docs)}
    for d, e, text in strings:
        jp = TBL.encode(e["jp"])
        new_drawn = set()
        b = enc.run(text, True, new_drawn, rot_of[id(e)])  # rot: a vertical label, glyphs turned (D28); "vwf"
        # drawn_as: the JP text whose packs draw this string (a slot reused for another screen: CODE_PATCHES)
        drawn_by.append(({c for c in map(code_of, RAW.sub("", e.get("drawn_as", e["jp"]))) if c} - {0x8140}, new_drawn,
                         d["files"]))
        if e["id"] in moved:  # written to FREE_EXE, references repointed, old slot zeroed
            new, patches = moved[e["id"]]
            assert len(b) <= grown_max(e) and b"\0" not in b, f"{e['id']}: {len(b)} bytes > moved max"
            f = blob(EXE)
            f[exe_off(new):exe_off(new) + MOVED[e["id"]]] = b.ljust(MOVED[e["id"]], b"\0")
            for rel in d["files"]:
                assert blob(rel)[e["off"]:e["off"] + len(jp)] == jp, f"{rel}@{e['off']:X}: not the extracted bytes"
                blob(rel)[e["off"]:e["off"] + e["max"]] = bytes(e["max"])
            for rel, off, word in patches:
                blob(rel)[off:off + 4] = word.to_bytes(4, "little")
            continue
        if (mx := grown_max(dict(e, files=d["files"]))) is not None:
            assert len(b) <= mx and b"\0" not in b, f"{e['id']}: {len(b)} bytes > grown max {mx}"
            if mx == 8:  # province picker centres each name in its slot: pad to 4 cells so names line up left
                b += b"\x81\x40" * ((8 - len(b)) // 2)
            for rel in d["files"]:
                grown.setdefault(rel, {})[e["off"]] = b
            continue
        mx = PADDED.get(e["id"], e["max"])
        assert len(b) <= mx, f"{e['id']}: {len(b)} bytes > max {mx}"
        pad = b"\x81\x40" if jp.endswith(b"\x81\x40") else b"\0\0"
        b += pad * ((e["max"] - len(b)) // 2) + b"\0" * ((e["max"] - len(b)) % 2)
        for rel in d["files"]:  # byte-identical copies
            f = blob(rel)
            assert f[e["off"]:e["off"] + len(jp)] == jp, f"{rel}@{e['off']:X}: not the extracted bytes"
            assert mx == e["max"] or not any(f[e["off"] + e["max"]:e["off"] + mx + 2]), f"{rel}: PADDED slot not 0"
            f[e["off"]:e["off"] + len(b)] = b
    if not args.no_en:
        f = blob(EXE)
        for addr, old, new in CODE_PATCHES:
            o = exe_off(addr)
            assert f[o:o + 4] == old.to_bytes(4, "little"), f"EXE {addr:08X}: not the original code"
            f[o:o + 4] = new.to_bytes(4, "little")
        o = exe_off(TURN_AT)
        assert f[o:o + 8] == b"".join(w.to_bytes(4, "little") for w in TURN_ORIG), "TURN_AT: not the original code"
        f[o:o + 4 * len(TURN_CODE)] = b"".join(w.to_bytes(4, "little") for w in TURN_CODE)
        if VWF:
            o = exe_off(VWF_AT)
            assert f[o:o + 4] == VWF_ORIG.to_bytes(4, "little"), "VWF_AT: not the original code"
            f[o:o + 4 * len(VWF_CODE) + 32] = b"".join(w.to_bytes(4, "little") for w in VWF_CODE) + font.prop_table()
            for addr, old, new in VWF_HOOKS:
                o = exe_off(addr)
                assert f[o:o + 4] == old.to_bytes(4, "little"), f"VWF hook {addr:08X}: not the original code"
                f[o:o + 4] = new.to_bytes(4, "little")
        at, orig = NAME_ROT
        assert f[exe_off(at):exe_off(at) + len(orig)] == orig, "NAME_ROT: not the original bytes"
        code = b"".join((w | rot_k if i == 12 else w).to_bytes(4, "little") for i, w in enumerate(NAME_ROT_CODE))
        f[exe_off(at):exe_off(at) + len(code)] = code
        if VWF:
            w_at, w = VWF2_W
            o = exe_off(w_at)
            assert w_at == at + len(code) and f[o + 0x34:o + 0x3C] == b"MADR[%d]", "VWF2_W: not the free bytes"
            f[o:o + 4 * len(w)] = b"".join(x.to_bytes(4, "little") for x in w)
            for addr, old, new in VWF2:
                o = exe_off(addr)
                assert f[o:o + 4 * len(old)] == b"".join(x.to_bytes(4, "little") for x in old), f"VWF2 {addr:08X}"
                f[o:o + 4 * len(new)] = b"".join(x.to_bytes(4, "little") for x in new)
        f = blob(OV_MEM)
        for addr in NAME_JALS:
            o = ov_off(addr)
            assert f[o:o + 4] == (0x0C000000 | 0x800D0990 >> 2 & 0x3FFFFFF).to_bytes(4, "little"), f"{OV_MEM} {addr:08X}"
            f[o:o + 4] = (0x0C000000 | at >> 2 & 0x3FFFFFF).to_bytes(4, "little")
        f = blob("DATS/OV/OV_ADV.BIN")
        for addr, old, new in OV_ADV_PATCHES:
            o = ov_off(addr)
            assert f[o:o + 4] == old.to_bytes(4, "little"), f"OV_ADV {addr:08X}: not the original code"
            f[o:o + 4] = new.to_bytes(4, "little")
        f = blob(OV_DTL)
        for addr, old, new in CELL_X:
            o = ov_off(addr)
            assert f[o:o + 4] == (0x24070000 | old).to_bytes(4, "little"), f"{OV_DTL} {addr:08X}: not addiu a3,{old}"
            f[o:o + 2] = new.to_bytes(2, "little")
    for rel, new in grown.items():  # after the in-place writes: a grown entry shifts the entries after it
        if rel in GROWN_MSCD:
            f = bytes(blob(rel))
            texts = {}  # MFP entry index -> {instruction offset in the entry: string bytes}
            for k, (_, lo, size) in enumerate(mfp.parse(f)[1]):
                for off in [o for o in new if lo <= o < lo + size]:
                    p = off - lo - 6
                    assert f[lo + p:lo + p + 2] == b"\x08\0", f"{rel}@{off:X}: no MSCD text instruction"
                    texts.setdefault(k, {})[p] = new.pop(off)
            assert not new, f"{rel}: strings outside the entries: {sorted(map(hex, new))}"
            ents = mfp.parse(f)[1]
            def entry(k, t):  # credits / tutorial lines: x redone for the English width (mscd.place)
                m = f[ents[k][1]:ents[k][1] + ents[k][2]]
                if rel in PLACED_MSCD:
                    m = mscd.place(m, t)
                elif rel == TUTORIAL_MSCD[0] and k in TUTORIAL_MSCD[1]:
                    m = mscd.recentre(m, t)
                return mscd.rebuild(m, t)
            blob(rel)[:] = mfp.rebuild(f, {k: entry(k, t) for k, t in texts.items()})
            continue
        f = bytes(blob(rel))
        _, ents = mfp.parse(f)
        rebuilt = {}
        for k, lo, hi, _ in GROWN_LISTS[rel]:
            assert ents[k][1:] == (lo, hi - lo), f"{rel} entry {k} moved"
            recs = [new.pop(lo + p, None) for p, _ in list54(f[lo:hi])]
            if any(recs):  # untouched records stay whole (the birthday month/day records hold several lines)
                rebuilt[k] = build54(f[lo:hi], [r if n is None else n + b"\0"
                                                 for (_, r), n in zip(list54(f[lo:hi]), recs)])
        assert not new, f"{rel}: strings that are no record start: {sorted(map(hex, new))}"
        blob(rel)[:] = mfp.rebuild(f, rebuilt)
    # full fonts (JIS level 1 / 2: every pool code is in one): menus such as the memory-card screen draw from
    # them by code, so each digraph overwrites its kanji in place (no Japanese text uses those codes)
    for rel in ("DATS/ADV/FONT1.FPK", "DATS/ADV/FONT2.FPK"):
        f = blob(rel)
        n = int.from_bytes(f[:4], "little")
        index = {int.from_bytes(f[4 + 2 * i:6 + 2 * i], "little"): 4 + 2 * n + 64 * i for i in range(n)}
        for c, g in enc.glyph.items():
            if c != 0x8140 and c in index and c not in enc.vwf:  # vwf: FONT1's own 0x87xx symbols stay
                f[index[c]:index[c] + 64] = g
    # EXTFONT.MFP sheets (font.EXT_LEADS): the player name and the staff roll draw from them
    f = blob(EXTFONT)
    ents = mfp.parse(bytes(f))[1]
    for c, g in enc.glyph.items():
        if c != 0x8140 and c >> 8 in font.EXT_LEADS and c not in enc.vwf:
            _, o, s = ents[font.EXT_LEADS.index(c >> 8)]
            tim = f[o:o + s]
            font.ext_put(tim, c, g)
            f[o:o + s] = tim
    if kana:  # EXTRUBY.MFP (8x8 ruby kana, entries = leads 81-83): the name's reading furigana drawn blank, as the
        f = blob(EXTRUBY)  # reading bars (D9): romaji does not fit 8 px and the romaji name needs no reading (D38)
        ents = mfp.parse(bytes(f))[1]
        px = [o + 8 + int.from_bytes(f[o + 8:o + 12], "little") + 12 for _, o, _ in ents]

        def cell(code):  # byte offsets of the 8 rows (4 bytes = 8 px at 4bpp) of a code's cell
            return [px[(code >> 8) - 0x81] + ((code & 0xF0) // 2 + r) * 64 + (code & 15) * 4 for r in range(8)]
        blank = [bytes(f[a:a + 4]) for a in cell(0x8140)]
        for c in ROMAJI:
            for a, row in zip(cell(c), blank):
                f[a:a + 4] = row
        # 8x8 ruby packs (FPK layout, 16-byte glyphs; status-screen readings) and NAME.MFP#5 (name-entry kana): same
        def ruby_blank(b):
            n = int.from_bytes(b[:4], "little")
            for i in range(n):
                if int.from_bytes(b[4 + 2 * i:6 + 2 * i], "little") in ROMAJI:
                    b[4 + 2 * n + 16 * i:4 + 2 * n + 16 * (i + 1)] = b"\xff" * 16  # 2bpp 3 = transparent
        for rel in glob.glob("**/*.RPK", root_dir=TREE, recursive=True):
            ruby_blank(blob(rel.replace(os.sep, "/")))
        f = blob(NAME_MFP)
        _, o, s = mfp.parse(bytes(f))[1][5]
        b = f[o:o + s]
        ruby_blank(b)
        f[o:o + s] = b
    if strings:
        fpks(blob, enc, drawn_by, stays, used, full)
        open(os.path.join(REPO, "work", "marker_ids.tsv"), "w", encoding="utf-8").writelines(tags)

    if not args.no_en:
        import gfx  # English images (gfx/*.tsv), pixels in place
        print(f"{gfx.apply(blob)} images")
    for rel, b in sorted(blobs.items()):
        if b != open(os.path.join(TREE, rel), "rb").read():
            dst = os.path.join(args.out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(b)
            written.append(rel)
    print(f"{len(enc.map)} digraphs; {len(strings)} data strings; wrote {len(written)} files: {', '.join(written)}")
    return written


# pack -> files whose strings it must draw though their JP also used other glyphs: the episode-end cast/staff
# credits (EFCADV) draw from ALL_ITEM.FPK + the scene subset; pairs in neither drew white ("█rics", playtest A4)
PACK_ALSO = {"DAT/FONT/ALL_ITEM.FPK": {"DATS/EFFECT/EFCADV.MFP"}}
# menu packs (DATY/FONT) never draw battle-only files: their skill / unit names (STAT_SCR tails, D48 battle copies)
# grew PLAN.FPK 1935 -> 2096 glyphs and the hub hung on load (heap, D24; bisected to b49b9af)
# ALL_ITEM.FPK loads in ADV only (OV_ADV; menus load PLAN, battle STATIC): battle / status / menu-only names grew it
# 1892 -> 2027 glyphs and the ending scene (SC_S 333, the largest script) ran the heap out (crash, bisected to b49b9af)
PACK_NEVER = {"DATY/FONT/": ("DAT/MAP/", "DAT/SYSTEM/"),
              "DAT/FONT/ALL_ITEM.FPK": ("DAT/MAP/", "DAT/SYSTEM/", "DATY/FIVE_BG/", "DATY/FONT/", "DATY/COMP/")}


def fpks(blob, enc, drawn_by, keep, freq, full):
    """Table glyph packs (every standalone FPK but the full fonts): a pack that holds every glyph a changed string
    drew gets the glyphs its new text draws. Each new glyph takes the slot of a kanji no Japanese text left in
    the build draws (`keep`), rarest in the script first (`freq`), so the pack keeps its size: a grown battle
    pack (STATIC.FPK +144 glyphs) ran the battle heap out and hung 戦術指南 / 志士一覧. Kana, symbols and common
    kanji stay for runtime text such as the player's name. A pack grows only when nothing is left to evict.
    docs/re/font.md."""
    def grow(name, data):
        old = font.fpk_parse(data)
        never = next((v for k, v in PACK_NEVER.items() if name.startswith(k)), ())
        add = set().union(set(), *(new for jp, new, files in drawn_by
                                   if (jp and jp <= old.keys() and not (never and all(f.startswith(never) for f in files)))
                                   or set(files) & PACK_ALSO.get(name, set())))
        kana = {c for c in old if c in ROMAJI and c in enc.glyph}  # romaji kana for the player name (D38)
        if not add and not kana:
            return None
        add |= kana
        glyphs = dict(old)
        evict = sorted((c for c in old if c >= 0x889F and c not in keep and c not in add), key=lambda c: (freq[c], c))
        for c in evict[:len(add - old.keys())]:
            del glyphs[c]
        for c in add:  # a digraph code wins over the pack's kanji there (pool skips kana-less fields: 坤 in SK_FONT)
            glyphs[c] = enc.glyph.get(c) or old.get(c) or full[c]  # full: a symbol (【) the English adds
        print(f"  {name}: {len(old)} -> {len(glyphs)} glyphs ({min(len(evict), len(add - old.keys()))} evicted)")
        return font.fpk_build(glyphs)

    for rel in sorted(glob.glob("**/*.FPK", root_dir=TREE, recursive=True)):
        rel = rel.replace(os.sep, "/")
        if rel.startswith("DATS/DEBUG/") or rel.endswith(("FONT1.FPK", "FONT2.FPK")):
            continue
        out = grow(rel, bytes(blob(rel)))
        if out:
            blob(rel)[:] = out
    for rel, ents in EMBEDDED_FPK.items():  # packs inside MFPs (found by a scan of every MFP entry)
        data = bytes(blob(rel))
        _, entries = mfp.parse(data)
        new = {k: out for k in ents if (out := grow(f"{rel}#{k}", data[entries[k][1]:entries[k][1] + entries[k][2]]))}
        if new:
            blob(rel)[:] = mfp.rebuild(data, new)


if __name__ == "__main__":
    main()
