"""Translation batches (docs/translator-brief.md): split untranslated text, check translator output, merge it back.

    python -X utf8 tools/batches.py split [--size 3500] [--only PREFIX]  work/tl/bNNN.tsv + build/terms_bNNN.txt
    python -X utf8 tools/batches.py check [bNNN ...]   a batch's .out.tsv; with no batch, all shipped English (check.py)
    python -X utf8 tools/batches.py merge bNNN ... [--overwrite] [--single]   check, then write the English into script/
                                       (--single: only the named units, not their identical copies)
    python -X utf8 tools/batches.py speakers           speaker tags with no row in glossary.md ## Speakers
    python -X utf8 tools/batches.py progress           translated / total units and JP chars, per bank / group

Copied from the skill's assets/batches.py, adapter rewritten for this game. Units:
  scene page body  `SC_S/101/0/5`      the text between the speaker tag and the page end; English auto-wraps into
                                       36-letter lines, 2 per window, extra lines go on continuation pages
  scene caption    `SC_S/101/0/9#cap`  the {fi}..{fo} location caption (vertical, 24 letters)
  data string      `DAT/..@882`        written in place: English bytes <= the field's own (1 per letter, odd padded)
  address form     `CN2@3F5`           {prNN} forms ({pn}さん -> {pn}-san)
Identical units (same speaker + text, or same group + text) are one batch row; merge writes every copy.
Batch TSV: id, speaker, form, limit, JP. Output: work/tl/bNNN.out.tsv, id<TAB>English, every id once, same order.
"""
import functools
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
TL = ROOT / "work/tl"
SCRIPT = ROOT / "script"
GLOSSARY = ROOT / "glossary.md"
# id<TAB>JP term<TAB>reason: rows where the ruby, not the kanji, is what is said (風祭(ぼうや) -> "little boy")
WAIVERS = ROOT / "docs/glossary-waivers.tsv"
WAIVED = {tuple(l.split("\t")[:2]) for l in (WAIVERS.read_text("utf-8").splitlines() if WAIVERS.exists() else [])
          if l.count("\t") >= 2 and not l.startswith("#")}
MAX_ENTRIES = 150

# ---- ADAPTER: this game's text format ----
LINE = 36  # letters per window line (docs/boxes.tsv dialogue: 18 digraph cells)
LINES = 2  # window lines under the speaker plate
MAX_PAGES = 2  # an English page may spill onto one continuation page, no more
CAPTION_MAX = 24  # vertical caption letters (docs/boxes.tsv caption)
SPEAKER_MAX = 34  # speaker plate = the window's first line, 【】 take a cell
# display width of inline name commands at their longest: the name fields hold 4 full-width characters (save 0x110 /
# 0x126, 8 bytes each, docs/re/debug.md) = 8 letter widths; {pn1}/{pm1}/{y1} draw one full-width character
NAME_W = {"pm": 8, "pn": 8, "pa": 8, "pn1": 2, "pm1": 2, "y1": 2}
# {prNN} -> its record's three CN2 pool offsets (original table, tools/cn2.py RECS; same in every scene)
PR_FORMS = {1: (1004, 1007, 1010), 2: (1007, 1013, 1020), 3: (1007, 1027, 1032), 4: (1004, 1037, 1044),
            5: (1013, 1027, 1032), 6: (1051, 1013, 1020), 7: (1062, 1007, 1010), 8: (1071, 1080, 1085),
            9: (1090, 1004, 1007), 10: (1099, 1107, 1114), 11: (1121, 1130, 1135), 12: (1140, 1007, 1010),
            13: (1149, 1154, 1020), 14: (1130, 1032, 1162), 15: (1007, 1169, 1176), 16: (1183, 1007, 1010),
            17: (1188, 1007, 1010), 18: (1051, 1007, 1154), 19: (1192, 1007, 1032), 20: (1197, 1007, 1010),
            21: (1210, 1013, 1020), 22: (1154, 1007, 1010), 23: (1215, 1221, 1226), 24: (1188, 1007, 1010),
            25: (1231, 1237, 1244), 26: (1251, 1007, 1010), 27: (1257, 1262, 1269), 28: (1276, 1007, 1010),
            29: (1287, 1007, 1010), 30: (1007, 1013, 1020), 31: (1007, 1010, 1032), 32: (1004, 1007, 1226),
            33: (1007, 1007, 1010), 34: (1107, 1007, 1010), 35: (1004, 1013, 1020), 36: (1296, 1311, 1020),
            37: (1296, 1311, 1020), 38: (1296, 1311, 1020), 39: (1296, 1311, 1020), 40: (1004, 1013, 1020),
            41: (1296, 1311, 1020), 42: (1188, 1007, 1010), 43: (1007, 1007, 1154), 44: (1296, 1311, 1020),
            45: (1296, 1311, 1020), 46: (1007, 1154, 1010), 47: (1007, 1322, 1010), 48: (1007, 1007, 1010),
            49: (1328, 1007, 1010), 50: (1007, 1007, 1336)}
_pr_w = {}
CMD = re.compile(r"\{[^{}]*\}")
RAWB = re.compile(r"\[[0-9A-Fa-f]{2}\]")
TOKEN = re.compile(r"\{[^{}]*\}|\[[0-9A-Fa-f]{2}\]")  # must survive translation
CAPTION = re.compile(r"\{fi\}(.*?)(\{fo[^}]*\})")
RUBY_VIEW = re.compile(r"\{l\}(.*?)\{\(\}(.*?)\{\)\}")
CHARSET = set(map(chr, range(0x20, 0x7F))) | set("…—éè")  # tools/font.py CHARSET: the digraph letters
KEEP_CHARS = set("【】Ψσ　")  # drawn from the Japanese font, 2 bytes each
# default player names: kana on purpose, the glyphs draw romaji (ヒゆ = Hiyu, D38)
KANA_NAMES = {f"DATS/OV/OV_ADV.BIN@{o}" for o in ("4", "C", "14", "1C", "83C", "844", "870", "878")} | {
    f"SLPS_033.30@{o}" for o in ("D3A28", "D3A30", "D3A38", "D3A40")} | {
    # tutorial icon legend: ラせつ draws "Rasetsu" in the 3 cells between two icons
    f"DATS/EFFECT/EFCSLG.MFP@{o}" for o in ("18C791E", "18D1E26")}
NO_TL_GROUPS = {"item.ruby", "item.30", "skill.44"}  # furigana bars: blank (D9), filled in phase 7
VARIABLE = r"\{p[mna]\}|\{pr\d+\}"
# D1 keeps honorifics: a glossary name followed by one of these needs the English suffix
HONORIFICS = {"さん": "-san", "殿": "-dono", "様": "-sama", "さま": "-sama", "くん": "-kun", "クン": "-kun",
              "君": "-kun", "ちゃん": "-chan", "先生": "-sensei", "どの": "-dono"}


def kind_of(char):
    if "぀" <= char <= "ゟ":
        return "hiragana"
    if "゠" <= char <= "ヿ":
        return "katakana"
    if "一" <= char <= "鿿" or char == "々":
        return "kanji"
    return "other"


def has_term(jp, term):
    """term occurs as a whole kana or kanji run: ミン isn't in タイミング, くも isn't in ぼくも."""
    jp = jp.replace(" / ", "")
    if term not in jp:  # fast path: check calls this ~43M times
        return False
    for m in re.finditer(re.escape(term), jp):
        a, b = m.start(), m.end()
        if term == "両" and re.match(r"(\(・\))?の", jp[b:]):  # 両の脚 / 両の眼 = "both", not the ryo coin
            continue
        if term == "勇" and jp[b:b + 1] in ("ま", "ん", "み"):  # 勇ましい "brave", 勇んで "raring", 勇み足 "jumping the gun", not Isami
            continue
        if (a == 0 or kind_of(jp[a - 1]) != kind_of(term[0])) and (b == len(jp) or kind_of(jp[b]) != kind_of(term[-1])):
            return True
    return False


def scene_files():
    for bank in ("SC_S", "SC_Y", "SC_I"):  # main story first, then the side events
        for p in sorted((SCRIPT / "scenes" / bank).glob("*.json"), key=lambda p: int(p.stem)):
            yield p


def parse_page(jp):
    """Page -> dict(head, tail, cap=(a, b, text) | None, span=(a, b) | None, speaker, view)."""
    head, sep, tail = jp.partition("{_}")
    caps = list(CAPTION.finditer(head))
    cap = (caps[0].start(1), caps[0].end(1), caps[0][1]) if caps else None
    toks = [(m.start(), m.end()) for m in re.finditer(r"[^{}]+(?![^{]*\})", head)
            if not (cap and cap[0] <= m.start() < cap[1])]
    out = {"head": head, "tail": sep + tail, "cap": cap, "span": None, "speaker": "", "view": ""}
    if not toks:
        return out
    a, b = toks[0][0], toks[-1][1]
    if head[b:].startswith("{)}"):
        b += 3
    if head[:a].endswith("{l}"):
        a -= 3
    body = head[a:b]
    m = re.match(r"【([^】]*)】(\{r\})?", body)
    if m:
        out["speaker"] = m[1]
        body = body[m.end():]
    view = RUBY_VIEW.sub(lambda r: f"{r[1]}《{r[2]}》", body)
    # the source also has broken ruby (SC_S/21 4/2 `{l}{)}`, 9/1 `{(}..{)}` with no `{l}`): drop it like ruby,
    # since the English replaces the whole span
    view = re.sub(r"\{\(\}(.*?)\{\)\}", r"《\1》", view).replace("{l}", "")
    view = re.sub(r"^(\{r\})+|(\{r\})+$", "", view).replace("{r}", " / ")
    out.update(span=(a, b), view=view)
    return out


def units():
    """Every translatable unit: dict(id, kind, group, speaker, view, limit, doc path, entry)."""
    import groups
    import insert
    out = []
    for path in scene_files():
        for e in json.loads(path.read_text(encoding="utf-8"))["entries"]:
            p = parse_page(e["jp"])
            if p["cap"] and p["cap"][2].strip():
                out.append(dict(id=e["id"] + "#cap", kind="caption", group="caption", speaker="",
                                view=p["cap"][2], limit=f"{CAPTION_MAX}", path=path, eid=e["id"], field="tl_cap"))
            # D12: `scroll` pages (province list, epilogue copy) are dead copies that stay Japanese
            # lone Ψ/σ choice-marker stubs (docs/re/text.md) stay as they are
            if re.sub(r"\[[0-9A-Fa-f]{2}\]|[ /Ψσ　]", "", p["view"]) and "scroll" not in {g for g, _ in groups.scene_rows(e)}:
                out.append(dict(id=e["id"], kind="dlg" if p["speaker"] else "narr", group="dialogue",
                                speaker=p["speaker"], view=p["view"], limit=f"{LINE}x{LINES}", path=path,
                                eid=e["id"], field="tl"))
    data_paths = {}
    for path in sorted((SCRIPT / "data").glob("*.json")):
        for e in json.loads(path.read_text(encoding="utf-8"))["entries"]:
            data_paths[e["id"]] = (path, e)
    for i, group, jp, _ in groups.rows():
        if group in ("dialogue", "caption", "scroll", "scene_list") or group in NO_TL_GROUPS:
            continue
        if group == "address":
            out.append(dict(id=i, kind="address", group=group, speaker="", view=jp, limit="", path=SCRIPT / "cn2.json",
                            eid=i, field="tl"))
            continue
        if group == "choice":  # 34-byte slot: 33 bytes + NUL (tools/choices.py)
            out.append(dict(id=i, kind="data", group=group, speaker="", view=jp, limit="33b",
                            path=SCRIPT / "choices.json", eid=i, field="tl", junk=""))
            continue
        path, e = data_paths[i]
        junk = re.match(r"[\x20-\x7e]*", e["jp"])[0]
        core = e["jp"][len(junk):].rstrip("　")
        if not core.strip("　"):
            continue
        mx = insert.grown_max(e) or insert.PADDED.get(i, e["max"])  # a record list insert rebuilds / zero pad
        out.append(dict(id=i, kind="data", group=group, speaker="", view=core, limit=f"{mx - len(junk)}b",
                        path=path, eid=i, field="tl", junk=junk, tab=e.get("rot") == "tab", fit=e.get("fit")))
    return out


def dup_key(u):
    return (u["group"], u["speaker"], u["view"])


def data_bytes(en):
    """In-place byte count of an English data string: ASCII runs pair into 2-byte digraphs, kept chars 2 bytes."""
    n = 0
    # as insert.Encoder.chunks: a raw [xx] byte first, else every CHARSET char (ASCII [ ] too) joins the letter run
    for m in re.finditer(r"\[[0-9A-Fa-f]{2}\]|(?:(?!\[[0-9A-Fa-f]{2}\])[ -~…—éè])+|.", en):
        s = m[0]
        n += 1 if RAWB.fullmatch(s) else 2 if s in KEEP_CHARS else len(s) + len(s) % 2
    return n


def pr_width(nn):
    """Longest English form of {prNN} (its three CN2 forms, names at NAME_W); an id past the table gets the widest."""
    if not _pr_w:
        en = {e["off"]: e["en"] or e["jp"] for e in json.loads((SCRIPT / "cn2.json").read_text("utf-8"))["entries"]}
        _pr_w.update({k: max(width(en[o]) for o in offs) for k, offs in PR_FORMS.items()})
    return _pr_w.get(nn, max(_pr_w.values()))


def drawn(text):
    """Text as drawn: name commands as x at their longest width, other commands dropped."""
    return CMD.sub(lambda m: "x" * (pr_width(int(m[0][3:-1])) if re.fullmatch(r"\{pr\d+\}", m[0])
                                    else NAME_W.get(m[0][1:-1], 0)), text)


def width(text):
    return len(drawn(text))


def wrap(en):
    """English body -> lines of <= LINE letters; ` / ` breaks the line unless that costs an extra window."""
    forced, free = fill(en.split(" / ")), fill([en.replace(" / ", " ")])
    return forced if -(-len(forced) // LINES) <= -(-len(free) // LINES) else free


def fill(parts):
    """Greedy fill; a window's last line keeps cell 18's right half free for the page-wait cursor (LINE - 1)."""
    lines = []
    for part in parts:
        cur = ""
        for word in part.split():
            if cur and width(cur + " " + word) > LINE - (len(lines) % LINES == LINES - 1):
                lines.append(cur)
                cur = word
            else:
                cur = f"{cur} {word}" if cur else word
        lines.append(cur)
    if width(lines[-1]) >= LINE and " " in lines[-1]:  # a page's lone last line also carries the cursor
        lines[-1:] = lines[-1].rsplit(" ", 1)
    return lines


def render_page(jp, tl, tl_cap, speakers):
    """Japanese page + English body/caption -> the English page (commands kept, ruby dropped)."""
    p = parse_page(jp)
    head = p["head"]
    edits = []
    if p["cap"] and tl_cap:
        edits.append((p["cap"][0], p["cap"][1], tl_cap))
    if p["span"] and tl:
        lines = wrap(tl)
        spk = f"【{speakers[p['speaker']]}】{{r}}" if p["speaker"] else ""
        pages = [spk + "{r}".join(lines[i:i + LINES]) for i in range(0, len(lines), LINES)]
        edits.append((*p["span"], "{w}{c}".join(pages)))
    for a, b, text in sorted(edits, reverse=True):
        head = head[:a] + text + head[b:]
    return head + p["tail"]


def encodable(char):
    return char in CHARSET
# ---- end of ADAPTER ----


def glossary():
    """(terms, speakers, names): terms = [(JP forms, EN forms, avoid)] from every | JP | EN | max | notes | Avoid |
    table except ## Speakers, which maps a JP speaker tag to its English plate; names = JP character names."""
    terms, speakers, names, section = [], {}, [], ""
    if not GLOSSARY.exists():
        return terms, speakers, names
    for line in GLOSSARY.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 2 or cells[0] in ("JP", "") or set(cells[0]) <= set("-: "):
            continue
        if section == "Speakers":
            speakers[cells[0]] = cells[1]
            continue
        jps = [x.strip() for x in cells[0].split("/") if x.strip()]
        avoid = [x.strip() for x in cells[4].split("/") if x.strip()] if len(cells) > 4 else []
        terms.append((jps, [x.strip() for x in cells[1].split("/")], avoid))
        if section == "Characters":
            names += jps
    return terms, speakers, names


@functools.cache
def desc_lines():
    """ids of every item-description line (tools/desc.py)"""
    import desc  # here, not at the top: desc imports this module
    return frozenset(i for d in desc.descriptions().values() for _, ids in d["copies"] for i in ids)


@functools.cache
def name_lines():
    """ids of every item name above a description whose English fits its field in proportional letters (D41)"""
    import desc
    import font
    return frozenset(e["id"] for e in desc.names() if font.prop_len(e.get("en", "")) <= e["max"])


def problems(u, en, gl):
    """Every rule, on one line of English."""
    terms, speakers, names = gl
    if not en.strip():
        return ["empty English"]
    if u.get("id") in KANA_NAMES:
        return []
    out = []
    if bad := sorted({c for c in TOKEN.sub("", en) if not encodable(c) and c not in KEEP_CHARS}):
        out.append(f"unencodable characters {bad}")
    if re.search(r"\\u[0-9a-fA-F]{4}|\\n", en) or "\t" in en:
        out.append("escape sequence or tab in the English")
    if u["kind"] == "dlg" and "【" in en:  # the renderer adds plates; one in the body shows as text (SC_S/142/63/0)
        out.append("【speaker】 plate inside a dialogue body")
    # {pn1}/{pm1} (first character) draw a broken half name with romaji kana (D38): English uses the whole name;
    # a printf %s must stay raw ASCII bytes, or it pairs into a digraph and prints as "%s"
    view = re.sub(r"\{p([nm])1\}", r"{p\1}", u["view"]).replace("%s", "[25][73]")
    want, have = Counter(TOKEN.findall(view)), Counter(TOKEN.findall(en))
    if want != have:
        out.append(f"control codes differ: JP {dict(want)} EN {dict(have)}")
    if re.search(f"({VARIABLE})(st|nd|rd|th)\\b", en):
        out.append('ordinal suffix after a variable')
    jp_plain = TOKEN.sub("", RUBY_VIEW.sub(r"\1", u["view"])).replace("《", "(").replace("》", ")")
    en_flat = " ".join(TOKEN.sub(" ", en).replace(" / ", " ").split()).lower()
    # a data field too short for every glossary form can only hold an abbreviation (b394-b397 name labels)
    room = int(u["limit"][:-1]) if u["kind"] == "data" else None
    # a description wraps one text over its lines, so a term can land on a neighbour line: desc.py check judges it
    for jps, ens, avoid in (() if u.get("id") in desc_lines() else terms):
        hit = [ens[k] for k, j in enumerate(jps) if has_term(jp_plain, j)] if len(ens) == len(jps) else ens
        if room is not None and all(data_bytes(e) > room for e in hit):  # 龍斗 alone needs Tatsuto, not Hiyu
            continue
        if (u.get("id"), jps[0]) in WAIVED:
            continue
        if any(has_term(jp_plain, j) for j in jps) and not any(" ".join(e.split()).lower() in en_flat for e in ens):
            out.append(f"glossary: {jps[0]} -> {ens[0]}")
        out += [f"glossary Avoid: {a}" for a in avoid if re.search(rf"\b{re.escape(a)}\b", en)]
    for name in names:
        for jp_form, en_form in HONORIFICS.items():
            if name + jp_form in jp_plain and en_form not in en:
                out.append(f"honorific {name}{jp_form} needs {en_form}")
    if u["kind"] in ("dlg", "narr"):
        if u["speaker"] and u["speaker"] not in speakers:
            out.append(f"speaker 【{u['speaker']}】 has no row in glossary.md ## Speakers")
        lines = wrap(en)
        if any(width(x) > LINE for x in lines):
            out.append(f"a word wider than {LINE} letters")
        if len(lines) > LINES * MAX_PAGES:
            out.append(f"{len(lines)} lines: over {MAX_PAGES} windows of {LINES}, tighten it")
    elif u["kind"] == "caption" and len(en) > CAPTION_MAX:
        out.append(f"caption over {CAPTION_MAX} letters")
    elif u["kind"] == "data" and u.get("id") in desc_lines():  # proportional letters (insert.VWF): desc.fits
        import desc
        if not desc.fits(desc.RAW_PREFIX.sub("", en)):
            out.append(f"over {desc.FIELD} bytes or the {desc.font.PROP_BOX} px box (proportional, desc.fits)")
    elif u["kind"] == "data":
        # a tab word is 2 turned cells (font.word_rot); "fit": N cells of up to 3 letters (font.fit)
        fit = u.get("fit")
        if fit and len(en) > 3 * fit:
            out.append(f"{len(en)} letters over {fit} cells of 3 (fit)")
        size = 4 if u.get("tab") else 2 * fit if fit and len(en) > 2 * fit else data_bytes(en)
        if size > int(u["limit"][:-1]):
            out.append(f"{size} bytes over the field's {u['limit']}")
        box = box_max().get(u["group"])
        if box and (2 * fit if fit else cells(en)) > box:  # the drawn box can be narrower than the field (item.28: stat icons at letter 23)
            out.append(f"{cells(en)} letters over the {u['group']} box's {box} (docs/boxes.tsv)")
    return out


_box_max = {}


def box_max():
    """group -> line_max of the one-line groups in docs/boxes.tsv."""
    if not _box_max:
        for line in (ROOT / "docs/boxes.tsv").read_text("utf-8").splitlines():
            c = line.split("\t")
            if not line.startswith("#") and len(c) > 2 and c[1] == "none":
                _box_max[c[0]] = int(c[2])
    return _box_max


def cells(en):
    """Drawn width in letters: raw bytes draw nothing here, kept full-width characters take two."""
    return sum(2 if c in KEEP_CHARS else 1 for c in RAWB.sub("", en))


def index():
    """id -> unit, and dup key -> [units]."""
    us = units()
    by_id = {}
    dups = defaultdict(list)
    for u in us:
        assert u["id"] not in by_id, f"duplicate unit id {u['id']}"
        by_id[u["id"]] = u
        dups[dup_key(u)].append(u)
    return by_id, dups


_docs = {}


def doc(path):
    if path not in _docs:
        _docs[path] = json.loads(path.read_text(encoding="utf-8"))
    return _docs[path]


_by_eid = {}


def entry(u):
    # id -> entry index per doc: a linear scan per unit made `check` quadratic (~4 min); docs are mutated in place, never reloaded
    if u["path"] not in _by_eid:
        _by_eid[u["path"]] = {e["id"]: e for e in doc(u["path"])["entries"]}
    return _by_eid[u["path"]][u["eid"]]


def current(u):
    return entry(u).get(u["field"], "")


def read_tsv(path):
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def existing():
    return sorted(TL.glob("b[0-9][0-9][0-9].tsv"))


def split(size, only):
    """Numbers on from the last batch and leaves out ids already batched, so a repeat run can't duplicate work."""
    by_id, dups = index()
    TL.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    taken = {r[0] for p in existing() for r in read_tsv(p)}
    taken_keys = {dup_key(by_id[i]) for i in taken if i in by_id}
    n = max((int(p.stem[1:]) for p in existing()), default=0)
    _, speakers, _ = glossary()
    terms = glossary()[0]
    todo = []
    for key, group in dups.items():
        u = group[0]
        if key in taken_keys or not u["id"].startswith(only) or all(current(x) for x in group):
            continue
        todo.append(u)
    batches, cur, chars = [], [], 0
    for u in todo:
        c = len(TOKEN.sub("", u["view"]))
        if cur and (chars + c > size or len(cur) >= MAX_ENTRIES or u["path"] != cur[-1]["path"] and chars > size * .7):
            batches.append(cur)
            cur, chars = [], 0
        cur.append(u)
        chars += c
    if cur:
        batches.append(cur)
    new_spk = set(speakers) | {i[4:] for i in taken if i.startswith("spk:")}
    for batch in batches:
        n += 1
        name = f"b{n:03d}"
        path = TL / f"{name}.tsv"
        if path.exists():
            sys.exit(f"{path} already exists")
        tags = list(dict.fromkeys(u["speaker"] for u in batch if u["speaker"] and u["speaker"] not in new_spk))
        new_spk.update(tags)
        rows = [f"spk:{t}\t\tspeaker\t{SPEAKER_MAX}\t{t}" for t in tags]
        rows += [f"{u['id']}\t{speakers.get(u['speaker'], u['speaker'])}\t{u['kind'] if u['kind'] != 'data' else u['group']}"
                f"\t{u['limit']}\t{u['view']}" for u in batch]
        path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        jps = " ".join(TOKEN.sub("", u["view"]) for u in batch)
        used = sorted({(j, ens[k] if len(ens) == len(jpl) else ens[0]) for jpl, ens, _ in terms
                       for k, j in enumerate(jpl) if has_term(jps, j)})
        (ROOT / f"build/terms_{name}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used)
                                                      or "(no glossary terms in this batch)\n", encoding="utf-8",
                                                      newline="\n")
    print(f"{len(batches)} new batches in {TL}, {len(taken)} ids already batched")


def check_batch(batch, by_id, gl):
    want = [r[0] for r in read_tsv(TL / f"{batch}.tsv")]
    rows = [(r[0], "\t".join(r[1:])) for r in read_tsv(TL / f"{batch}.out.tsv")]
    bad = []
    got = [r[0] for r in rows]
    if got != want:
        dup = sorted(i for i, c in Counter(got).items() if c > 1)
        bad.append(f"ids differ: missing {sorted(set(want) - set(got))[:8]} extra {sorted(set(got) - set(want))[:8]} "
                   f"duplicate {dup[:8]} (order must match too)")
    spk = dict(gl[1])
    for eid, en in rows:
        if eid.startswith("spk:"):
            spk[eid[4:]] = en
    gl = (gl[0], spk, gl[2])
    for eid, en in rows:
        if eid.startswith("spk:"):
            if not en.strip() or len(en) > SPEAKER_MAX or any(not encodable(c) for c in en) or "【" in en:
                bad.append(f"{eid}: speaker plate must be 1-{SPEAKER_MAX} plain letters, no 【】: {en!r}")
        elif eid in by_id:
            bad += [f"{eid}: {p}: {en!r}" for p in problems(by_id[eid], en, gl)]
            if by_id[eid]["field"] == "tl" and caption_copied(en, entry(by_id[eid]).get("tl_cap", "")):
                bad.append(f"{eid}: starts with the place caption (tl_cap renders it already): {en!r}")
    return bad, dict(rows)


def caption_copied(tl, cap):
    """Reviewers see caption + dialogue as one page and paste both into tl; the caption would then show twice."""
    return bool(cap) and tl.startswith(cap + " / ")


def add_speakers(new):
    """Append spk: rows to glossary.md ## Speakers (the merge is the only writer)."""
    text = GLOSSARY.read_text(encoding="utf-8")
    have = glossary()[1]
    rows = "".join(f"| {t} | {en} |\n" for t, en in new.items() if t not in have)
    if not rows:
        return
    head = text.index("\n## Speakers") + 1
    end = text.find("\n## ", head + 1)
    end = len(text) if end < 0 else end + 1
    block = text[head:end].rstrip("\n") + "\n" + rows + "\n"
    GLOSSARY.write_text(text[:head] + block + text[end:], encoding="utf-8", newline="\n")


def apply(u, en, speakers):
    """Write one unit's English into its entry (tl field) and re-render the entry's en."""
    e = entry(u)
    e[u["field"]] = en
    if u["kind"] in ("dlg", "narr", "caption"):
        e["en"] = render_page(e["jp"], e.get("tl", ""), e.get("tl_cap", ""), speakers)
    elif u["kind"] == "data":
        e["en"] = "".join(f"[{ord(c):02X}]" for c in u["junk"]) + en
    else:
        e["en"] = en


def merge(new, overwrite, by_id, dups, speakers, single=False):
    """Refuses to replace different English unless told to, before anything is written.
    single: write only the named unit, not its identical copies (a context fix to one copy of a shared line;
    re-merging the batch that owns the line with --overwrite would undo it)."""
    targets = [(x, en) for i, en in new.items() for x in ([by_id[i]] if single else dups[dup_key(by_id[i])])]
    if not overwrite:
        for u, en in targets:
            if current(u) and current(u) != en:
                sys.exit(f"{u['id']} would lose {current(u)!r}: pass --overwrite if that is meant")
    changed = set()
    for u, en in targets:
        if current(u) != en:
            apply(u, en, speakers)
            changed.add(u["path"])
    for path in changed:
        path.write_text(json.dumps(doc(path), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"merged: {len(targets)} units, {len(changed)} files changed")


def progress(by_id):
    tot, done = Counter(), Counter()
    for u in by_id.values():
        k = u["id"].split("/")[0] if u["group"] in ("dialogue", "caption") else u["group"]
        c = len(TOKEN.sub("", u["view"]))
        tot[k] += c
        done[k] += c if current(u) else 0
    for k in sorted(tot):
        print(f"{k:22} {done[k]:8} / {tot[k]:8} JP chars")
    print(f"{'total':22} {sum(done.values()):8} / {sum(tot.values()):8}")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    if cmd == "split":
        size = int(args[args.index("--size") + 1]) if "--size" in args else 3500
        return split(size, args[args.index("--only") + 1] if "--only" in args else "")
    by_id, dups = index()
    gl = glossary()
    if cmd == "progress":
        return progress(by_id)
    if cmd == "speakers":
        c = Counter(u["speaker"] for u in by_id.values() if u["speaker"] and u["speaker"] not in gl[1])
        for s, k in c.most_common():
            print(f"{s}\t{k}")
        return 0
    if cmd == "render":  # after a wrap/render change: re-render every translated page
        changed = set()
        for u in by_id.values():
            e = entry(u)
            if u["kind"] in ("dlg", "narr", "caption") and current(u):
                en = render_page(e["jp"], e.get("tl", ""), e.get("tl_cap", ""), gl[1])
                if en != e["en"]:
                    e["en"] = en
                    changed.add(u["path"])
        for path in changed:
            path.write_text(json.dumps(doc(path), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"render: {len(changed)} files changed")
        return 0
    overwrite = "--overwrite" in args
    single = "--single" in args
    names = [a for a in args if a not in ("--overwrite", "--single")]
    if cmd == "check" and not names:
        bad = [f"{u['id']}: {p}: {current(u)!r}" for u in by_id.values() if current(u)
               for p in problems(u, current(u), gl)]
        print(f"{len(by_id)} units, {sum(1 for u in by_id.values() if current(u))} translated, {len(bad)} problems")
        print("\n".join(bad[:200]))
        return 1 if bad else 0
    if cmd not in ("check", "merge") or not names:
        sys.exit(__doc__)
    failed = 0
    for batch in names:
        bad, rows = check_batch(batch, by_id, gl)
        failed += bool(bad)
        print(f"{batch}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if cmd == "merge" and not bad:
            add_speakers({i[4:]: en for i, en in rows.items() if i.startswith("spk:")})
            gl = glossary()
            merge({i: en for i, en in rows.items() if not i.startswith("spk:")}, overwrite, by_id, dups, gl[1], single)
    return 1 if failed else 0


def _selftest():
    sp = {"少女": "Girl"}
    jp = "{xa1}【少女】{r}{l}紅{(}あか{)}く揺らめく{r}輝き{w}{c}"
    p = parse_page(jp)
    assert p["speaker"] == "少女" and p["view"] == "紅《あか》く揺らめく / 輝き", p
    long = " ".join(["word"] * 20)  # 99 letters: 3 lines -> continuation page
    out = render_page(jp, long, "", sp)
    assert out.startswith("{xa1}【Girl】{r}word") and out.count("{w}{c}【Girl】{r}") == 1 and out.endswith("{w}{c}"), out
    assert all(len(x) <= LINE for x in CMD.sub("|", out).split("|") if "【" not in x)
    cap = "{fi}少女の部屋{focw30}【少女】{r}あッ{w}{c}"
    assert parse_page(cap)["cap"][2] == "少女の部屋"
    assert render_page(cap, "Ah-!", "Girl's room", sp) == "{fi}Girl's room{focw30}【Girl】{r}Ah-!{w}{c}"
    assert wrap("a / b") == ["a", "b"] and width("{pm}-san") == 12 and width("{pr20}") == 23  # {pn}{y1}n-{pn}{y1}n
    assert len(wrap("Not at all. Protecting Edo's peace and / its people's lives is our job.")) == 2
    assert data_bytes("Herb") == 4 and data_bytes("Herbs") == 6 and data_bytes("【Map】") == 8
    u = dict(kind="data", view="薬草", limit="4b", speaker="", group="item.14")
    assert problems(u, "Herb", ([], {}, [])) == [] and problems(u, "Herbs", ([], {}, []))
    assert problems(u, "Herb", ([(["薬草"], ["Medicinal Herb"], [])], {}, [])) == []  # glossary form can't fit 4b
    assert problems(u, "Leaf", ([(["薬草"], ["Herb"], [])], {}, []))  # it fits, so it is required
    u = dict(kind="dlg", view="京梧さん、{pm}だ", limit="", speaker="少女", group="dialogue")
    gl = ([(["京梧"], ["Kyogo"], [])], sp, ["京梧"])
    assert problems(u, "Kyogo-san, it's {pm}.", gl) == []
    assert "honorific 京梧さん needs -san" in problems(u, "Kyogo, it's {pm}.", gl)
    assert any("control codes" in x for x in problems(u, "Kyogo-san.", gl))
    assert caption_copied("Yoshiwara / Goodness.", "Yoshiwara") and not caption_copied("Yoshiwara... Goodness.", "Yoshiwara")
    assert not has_term("勇ましいだけ", "勇") and not has_term("勇み足は", "勇") and has_term("勇は", "勇")
    print("selftest ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--selftest"]:
        _selftest()
    else:
        sys.exit(main(sys.argv[1:]))
