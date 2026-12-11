"""Text groups for the width gate: every string with the box it lands in (`boxes.py`, references/pipeline.md).

    python -X utf8 tools/groups.py [OUT.tsv]      writes work/text.tsv: id, group, jp, en (lines joined by \\n)

Scenes: `dialogue` (the ADV window, stored {r} breaks), `caption` ({fi}..{fo} location captions), `scene_list`
(the [00]-separated lists after {_}), and the long pages that break by themselves (`scroll`: no {r} in 100+ chars).
Data: fields `<family>.<max>` (one record layout = one family; copies share it), MSCD `<file>.mscd`, EXE/overlay
strings `<file>.exe`.
"""
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from insert import load_docs, RAW  # noqa: E402
from extract import ITEM_FILES  # noqa: E402

REPO = os.path.join(HERE, "..")
RUBY = re.compile(r"\{\(\}.*?\{\)\}")
CAPTION = re.compile(r"\{fi\}(.*?)\{fo[^}]*\}")
CMD = re.compile(r"\{(?!r\})[^{}]*\}")
# record layouts shared by several files (docs/re/text.md families)
FAMILY = {
    "item": ITEM_FILES,
    "skill": ("DATY/FONT/", "DATY/FIVE_BG/SKILL", "DATY/SHOP/EQUIP2", "DATY/SHOP/Y_HEN"),
    "quote": ("DATY/FIVE_BG/WIN",),
}

# string offset >= lo -> screen (highest lo first); the tty/debug strings between are kind noise in script/data
EXE_SPLIT = {
    # options: 振動 音響, written out in full (D31)
    # giver: names in "<item> from <name>" (table 0x800D541C); prize: 霊場 prize names (table 0x800DAC04), D49
    "slps_033": ((0xD4210, "label"), (0xD41D8, "prize"), (0xD4124, "label"), (0xD403C, "giver"), (0xD3B48, "label"), (0xD3B3C, "options"), (0xD3A28, "label"), (0xC5528, "numeral"), (0x2B7C, "shop"), (0xA9C, "battle"), (0, "kanji")),
}
# character-picker pages, not lines (decision D10: they stay Japanese): name entry kana/kanji/英数 grid rows
PICKER = {"DATS/ADV/NAME.MFP": (0x34, 0x43BB)}
# decision D12: every `scroll` page and `{_}` list is a dead copy (cast lists = EFCADV credits, provinces = NAME.MFP,
# epilogue = EFCADV ending, lone `Ψ` stubs): marker tours drew the other file, never these. They stay Japanese.
# shortcut: drops the whole groups, re-split if a live scroll page ever turns up
DEAD = {"scroll", "scene_list"}
# decision D13: data files no code names (no path string, plain or as a `\DATY\%s.MFP` stem, on any disc) and that
# never loaded in trace_loads.lua runs of the hub, shop, equip, skill, 式神, 瓦版屋 and 霊場 screens. They stay Japanese.
DEAD_FILES = {"DATY/FIVE_BG/WIN_WORD.MFP", "DATY/FONT/SKILL/Y_WAZA.MFP", "DATY/FONT/Y_WAZA.MFP", "DATY/SHOP/COMPOSE.MFP",
              "DATY/SHOP/EQUIP.MFP", "DATY/SHOP/E_ALL.MTP", "DAT/ITEM/E_ALL.MTP", "DATY/SHOP/SHOP_OT.MFP",
              "DATY/SHOP/Y_HEN.MFP",
              # D17: named only as stem 1 of the skill-MFP loader 0x80073E18 (table 0x800D5300), whose 9 callers
              # all pass 0 or 2, and in the OV_DTL CdSearchFile pre-list; never read in any tour
              "DATY/COMP/COMP.MFP"}
# decision D15: lookup keys, never drawn. ADVSYS.MFP entry 0 = speaker-tag table (name NUL id): OV_ADV 0x800F9FD4 cuts
# the page's 【name】 and strcmps it against each name to set the speaker id (+0x185E). Phase 7 rebuilds it from the
# English tags (docs/re/text.md §Speaker table), so it has no box of its own.
KEY_FILES = {"DATS/ADV/ADVSYS.MFP"}
# shikigami records: the all-hiragana 28-byte field is the name's furigana bar (式神羅写, docs/boxes/siki_record.png)
RUBY_FILES = ("DATY/SHOP/SIKI.MTP", "DATY/COMP/OMIT_SK.MTP", "DATY/FIVE_BG/HEN_DAT.MFP")
HIRAGANA = re.compile(r"^[ぁ-ゖー゛゜]+$")
# party roster name records (stride 0x3C from 0x10C): surname 6 + given 4 = status-screen name line, reading 28 =
# its furigana bar, given 6 = 編成 grid card (docs/boxes/hensei_party.png); the 方陣 rows after stay skill.22/.44
EQUIP2_NAMES = ("DATY/SHOP/EQUIP2.MFP", 0x868)
# (family, width) pairs that are one box though under 20 fields: firework colours 橙炎剤.. (WAZA_Y/SKILL 6-byte, the
# 作成 list of unit 6, docs/boxes/fireworks.png)
SMALL_FIELDS = {("skill", 6)}
# ASCII record bytes a field scan grew over (`6.mt`, `!!!!`, `　R`): not drawn; the field's own width is max - their count
JUNK = re.compile(r"[\x20-\x7e]")


def picker(i):
    lo, hi = PICKER.get(i.split("@")[0], (1, 0))
    return lo <= int(i.split("@")[1].split("#")[0], 16) <= hi


def family(i):
    path = i.split("@")[0]
    if path == EQUIP2_NAMES[0] and int(i.split("@")[1].split("#")[0], 16) < EQUIP2_NAMES[1]:
        return "equip2"
    for name, prefixes in FAMILY.items():
        if path.startswith(prefixes):
            return name
    return os.path.splitext(path.split("/")[-1])[0].lower()


def scene_rows(e):
    """One page -> [(group, jp lines)]."""
    head, _, tail = e["jp"].partition("{_}")
    head = RUBY.sub("", head)
    rows = [("caption", c) for c in CAPTION.findall(head)]
    text = CMD.sub("", CAPTION.sub("", head))
    if text.strip("{r}"):
        plain = text.replace("{r}", "")
        group = "scroll" if len(plain) >= 100 and "{r}" not in text else "dialogue"
        rows.append((group, "\\n".join(x for x in text.split("{r}") if x)))
    if tail:
        items = [x for x in RAW.sub("\n", CMD.sub("", tail)).split("\n") if x.strip("　")]
        if items:
            rows.append(("scene_list", "\\n".join(items)))
    return rows


def rows():
    from batches import desc_lines  # lazy: batches -> desc -> groups
    out = []
    for d in load_docs("scenes/*/*.json"):
        for e in d["entries"]:
            for k, (group, jp) in enumerate(scene_rows(e)):
                if group in DEAD:
                    continue
                out.append((e["id"] + (f"#{k}" if k else ""), group, jp, e["en"]))
    data = [e for d in load_docs("data/*.json") if not set(d["files"]) <= DEAD_FILES | KEY_FILES
            for e in d["entries"] if e["kind"] != "noise" and not picker(e["id"])]
    width = Counter((family(e["id"]), e["max"]) for e in data if e["kind"] == "field")
    for e in data:
        fam = family(e["id"])
        jp = e["jp"].rstrip("　")  # `　` padding is not drawn text
        if e["kind"] == "field":  # a width shared by 20+ fields is one box (a column); rarer widths share .misc
            mx = e["max"]
            if width[fam, mx] < 20 and width[fam, mx + 1] >= 20:  # a stray ASCII space made the run odd (COMP 貴人 )
                mx += 1
            core = JUNK.sub("", jp).rstrip("　")
            own = e["max"] - len(JUNK.findall(jp))
            if width[fam, mx] < 20 and core != jp and width[fam, own] >= 20:
                mx, jp = own, core  # junk-prefixed copy of a column field
            group = f"{fam}.{mx}" if width[fam, mx] >= 20 or (fam, mx) in SMALL_FIELDS else f"{fam}.misc"
            if e["max"] == 28 and e["id"].startswith(RUBY_FILES) and HIRAGANA.match(jp):
                group = f"{fam}.ruby"
            elif group == "skill.misc" and HIRAGANA.match(core):  # long 方陣 / 式神 readings: furigana bar (D9)
                group, jp = "skill.44", core
        elif fam in EXE_SPLIT:  # one EXE serves several screens: one group per screen's address range
            off = int(e["id"].split("@")[1], 16)
            group = f"{fam}.{next(name for lo, name in EXE_SPLIT[fam] if off >= lo)}"
        else:
            group = f"{fam}.{e['kind']}"
        if e["id"] in desc_lines():  # proportional letters (insert.VWF): measured in px by desc.fits, not cells
            group = "item.vwf"
        # "fit": N cells of up to 3 letters (font.fit, checked by batches.problems): the gate sees its 2N-letter width
        out.append((e["id"], group, jp, e["en"][:2 * e["fit"]] if e.get("fit") else e["en"]))
    for e in json.load(open(os.path.join(REPO, "script", "cn2.json"), encoding="utf-8"))["entries"]:
        out.append((e["id"], "address", e["jp"], e["en"]))  # {prNN} forms, inline in dialogue (tools/cn2.py)
    for e in json.load(open(os.path.join(REPO, "script", "choices.json"), encoding="utf-8"))["entries"]:
        out.append((e["id"], "choice", e["jp"], e["en"]))  # choice menu options, scene sub-entry 0 (tools/choices.py)
    return out


def drawn_en(group, en):
    """English as its box draws it (boxes.py): a scene row keeps only its own span (caption, or the window lines
    split at {r} / {c}), name commands count at their longest width, other commands and raw bytes draw nothing."""
    import batches
    if group == "caption":
        lines = CAPTION.findall(en)
    elif group == "dialogue":
        head = RUBY.sub("", CAPTION.sub("", en.partition("{_}")[0]))
        lines = [batches.drawn(x) for x in re.split(r"\{r\}|\{c\}", head)]
    else:
        lines = [en]
    return "\\n".join(x for x in (batches.RAWB.sub("", x) for x in lines) if x)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "work", "text.tsv")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for i, group, jp, en in rows():
            out = [(i, group, RAW.sub("", jp) if group not in ("dialogue", "caption") else jp, drawn_en(group, en))]
            if group == "dialogue":  # 【speaker】 plates: the window's top line, no wait cursor (own box)
                split = [[x for x in s.split("\\n") if x.startswith("【") == plate] for s in (jp, out[0][3])
                         for plate in (True, False)]
                out = [(i, group, "\\n".join(split[1]), "\\n".join(split[3]))]
                if split[0] or split[2]:
                    out.append((i + "#spk", "speaker", "\\n".join(split[0]), "\\n".join(split[2])))
            for r in out:
                assert not any("\t" in c or "\n" in c for c in r), r[0]
                f.write("\t".join(r) + "\n")
    print(path)


if __name__ == "__main__":
    main()
