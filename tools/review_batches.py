"""Per-batch reviewer pass with the review agent (D20), for Orca workers without subagents.

    python -X utf8 tools/review_batches.py run [bNNN ..] [--jobs 4] [--spec claude]   # missing reports only
    python -X utf8 tools/review_batches.py summary                                     # Critical/Important per batch
    python -X utf8 tools/review_batches.py apply [bNNN ..]   # ```fixes block -> work/tl/rv_bNNN; then merge rv_.. --overwrite

Reports: work/qa/review/bNNN.md (review_agent.py output). Prompt = skill reviewer brief + style reference +
glossary + the batch's terms + every row as `>> id | speaker | JP` / `EN` in batch order (that order is the context).
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TL = ROOT / "work/tl"
OUT = ROOT / "work/qa/review"
SKILL = Path(subprocess.run([sys.executable, str(ROOT / "tools/skill.py")], capture_output=True,
                            text=True).stdout.strip())


def pairs(b: str) -> str:
    en = dict(l.split("\t", 1) for l in (TL / f"{b}.out.tsv").read_text("utf-8").splitlines() if "\t" in l)
    rows = []
    for l in (TL / f"{b}.tsv").read_text("utf-8").splitlines():
        f = l.split("\t")
        if len(f) >= 5 and not f[0].startswith("spk:"):
            rows.append(f">> {f[0]} | {f[1]} | {f[3]} | {f[4]}\n{en.get(f[0], '(missing)')}")
    return "\n".join(rows)


FIX_RULE = ("After the Assessment, end your message with a fenced block opened by ```fixes and holding one line per "
            "Critical or Important issue: `id<TAB>full corrected EN for that row` (the whole row, same ` / ` break "
            "style, within its budget). No fixes -> an empty ```fixes block.")

def fixes(text: str) -> dict:
    """id -> EN from the report's ```fixes block (tab or ' | ' separated)."""
    m = re.search(r"```fixes\n(.*?)```", text, re.S)
    out = {}
    for l in (m.group(1).splitlines() if m else []):
        k, sep, v = l.partition("\t") if "\t" in l else l.partition(" | ")
        if sep and k.strip() and v.strip():
            out[k.strip().strip("`*")] = v.strip()
    return out

def apply(b: str) -> int:
    """Write the report's fixes as batch work/tl/rv_bNNN(.tsv, .out.tsv) holding only the fixed rows, so
    `batches.py merge rv_bNNN --overwrite` leaves every other row's current script English alone. Returns rows."""
    fx = fixes((OUT / f"{b}.md").read_text("utf-8"))
    src = [l for l in (TL / f"{b}.tsv").read_text("utf-8").splitlines() if l.split("\t")[0] in fx]
    if not src:
        return 0
    for suffix, lines in ((".tsv", src), (".out.tsv", [f"{l.split(chr(9))[0]}\t{fx[l.split(chr(9))[0]]}" for l in src])):
        (TL / f"rv_{b}{suffix}").write_text("".join(x + "\n" for x in lines), "utf-8", newline="\n")
    return len(src)

def prompt(b: str) -> str:
    terms = ROOT / f"build/terms_{b}.txt"
    brief = (SKILL / "assets/reviewer-brief.md").read_text("utf-8")
    brief = brief.replace("<Game title>", "Tokyo Majin Gakuen: Gehouchou (PS1)").replace("<target language>", "English")
    return "\n\n".join([
        brief,
        "The pairs, terms, glossary and style reference are inlined below; you may also Read glossary.md and "
        "docs/style-reference.md in the working directory. There is no translator report. Data rows (item, skill, "
        "menu names) have hard byte limits: short forms there are allowed by the glossary rulings, do not flag them. "
        "Row header: `>> id | speaker | budget | JP` (budget = chars x lines for dialogue, bytes for data; ` / ` in "
        "EN is a translator line break, keep the style).",
        FIX_RULE,
        "# docs/style-reference.md\n" + (ROOT / "docs/style-reference.md").read_text("utf-8"),
        "# Binding terms for this batch (JP<TAB>EN)\n" + (terms.read_text("utf-8") if terms.exists() else "(none)"),
        f"# Pairs file {b}\n" + pairs(b),
    ])


def run_one(b: str, spec: str) -> str:
    out = OUT / f"{b}.md"
    r = subprocess.run([sys.executable, "-X", "utf8", str(SKILL / "scripts/review_agent.py"), spec, "--out", str(out)],
                       input=prompt(b).encode("utf-8"), capture_output=True, cwd=ROOT)
    return f"{b}: {'ok' if r.returncode == 0 and out.exists() else 'FAILED ' + r.stderr.decode('utf-8', 'replace')[-300:]}"


def counts(text: str) -> dict:
    """Issue lines under each severity heading of one report."""
    c, sev = {"Critical": 0, "Important": 0, "Minor": 0}, None
    for l in text.splitlines():
        m = re.match(r"#+\s*(Critical|Important|Minor)", l)
        if m:
            sev = m.group(1)
        elif l.startswith("#"):
            sev = None
        elif sev and re.match(r"\s*[-*\d]", l) and not re.search(r"\bnone\b", l, re.I):
            c[sev] += 1
    return c


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "summary", "apply", "selftest"])
    ap.add_argument("batches", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--spec", default="claude")
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        assert counts("### Critical\n- none\n#### Important\n- x - a\n- y - b\n#### Minor\n1. z\n### Assessment\n- q") \
            == {"Critical": 0, "Important": 2, "Minor": 1}
        assert fixes("x\n```fixes\nSC_S/1/2/3\tHi. / There.\n`A@1` | Sword\n```\n") \
            == {"SC_S/1/2/3": "Hi. / There.", "A@1": "Sword"} and fixes("none") == {}
        return print("selftest ok")
    OUT.mkdir(parents=True, exist_ok=True)
    all_b = sorted(p.name.split(".")[0] for p in TL.glob("b*.out.tsv"))
    if a.cmd == "apply":  # then: batches.py merge rv_<batches> --overwrite
        for b in a.batches or all_b:
            if (OUT / f"{b}.md").exists() and (n := apply(b)):
                print(f"rv_{b}: {n} rows")
        return
    if a.cmd == "summary":
        for b in all_b:
            p = OUT / f"{b}.md"
            if not p.exists():
                print(f"{b}: no report")
                continue
            c = counts(p.read_text("utf-8"))
            if c["Critical"] or c["Important"]:
                print(f"{b}: {c['Critical']} critical, {c['Important']} important, {c['Minor']} minor")
        return
    todo = [b for b in (a.batches or all_b) if not (OUT / f"{b}.md").exists()]
    with ThreadPoolExecutor(a.jobs) as ex:
        for line in ex.map(lambda b: run_one(b, a.spec), todo):
            print(line, flush=True)
    print("REVIEWDONE")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
