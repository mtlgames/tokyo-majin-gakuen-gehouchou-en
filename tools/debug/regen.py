"""Warp to every scene-list entry from a cold boot, in parallel: assert the RAM check, save a state and a shot.

    python -X utf8 tools/debug/regen.py [NAME|GLOB ..] [--cue CUE] [-j 8] [--frames 12000]

Per entry: work/qa/regen/<name>/warp.png (the proof shot), work/states/<name>.sstate, and a line in
work/qa/regen/summary.tsv; then contact sheets work/qa/regen/sheet*.png of every proof shot. Exit 1 if any entry
fails (warp.lua logs "warp: ok" only once the mode / scene fields match). Kind `save` boots with --sav <card>.
"""
import argparse
import fnmatch
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

SCENES = ROOT / "tools" / "debug" / "scenes.txt"
ORIG = ROOT / "rom" / "Tokyo Majin Gakuen - Gehouchou (Japan) (Disc 1) (You) (Genteiban).cue"
BUILD = ROOT / "build" / "tmgg_en_disc1.cue"


def entries(path=SCENES):
    """[(name, kind, args)] from the scene list, comments and blank lines skipped."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        w = line.split()
        if w and not w[0].startswith("#"):
            out.append((w[0], w[1], w[2:]))
    return out


def run(entry, cue, frames, outroot):
    name, kind, args = entry
    out = outroot / name
    state = ROOT / "work" / "states" / f"{name}.sstate"
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), str(cue), "--out", str(out),
           "--script", str(ROOT / "tools/lua/redux_getlocl.lua"), "--script", str(ROOT / "tools/debug/warp.lua"),
           "--var", f"SCENE='{name}'", "--var", f"SCENES=[[{SCENES.as_posix()}]]", "--var", "QUIT=1",
           "--var", f"STATE=[[{state.as_posix()}]]", "--frames", str(frames)]
    if kind == "save":
        card = ROOT / args[0]
        if not card.is_file():
            return name, "FAIL", f"missing card {args[0]} (docs/re/debug.md: how to regenerate)"
        cmd += ["--sav", str(card)]
    for stale in ("warp.png", "lua_error.txt", "log.txt"):  # never pass on a previous run's proof
        (out / stale).unlink(missing_ok=True)
    state.unlink(missing_ok=True)
    p = subprocess.run(cmd,capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = (out / "log.txt").read_text(encoding="utf-8", errors="replace") if (out / "log.txt").is_file() else ""
    ok = p.returncode == 0 and "warp: ok" in log and (out / "warp.png").is_file()
    err = out / "lua_error.txt"
    why = (err.read_text(encoding="utf-8", errors="replace") if err.is_file() else p.stdout + p.stderr)
    why = why.strip().splitlines()[-1:] or ["no output"]
    return name, "ok" if ok else "FAIL", "" if ok else f"exit {p.returncode}: {why[0]}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="entry names or globs (default: all)")
    ap.add_argument("--cue", type=Path, help="default: build/tmgg_en_disc1.cue if built, else the original disc 1")
    ap.add_argument("-j", type=int, default=8)
    ap.add_argument("--frames", type=int, default=12000, help="frame budget per run (fails if not landed by then)")
    a = ap.parse_args()
    cue = a.cue or (BUILD if BUILD.is_file() else ORIG)
    todo = [e for e in entries() if not a.names or any(fnmatch.fnmatch(e[0], g) for g in a.names)]
    if not todo:
        sys.exit("no scene-list entry matches")
    outroot = ROOT / "work" / "qa" / "regen"
    outroot.mkdir(parents=True, exist_ok=True)
    print(f"{len(todo)} entries on {cue.name}, {a.j} at a time")
    with ThreadPoolExecutor(a.j) as ex:
        res = list(ex.map(lambda e: run(e, cue, a.frames, outroot), todo))
    with open(outroot / "summary.tsv", "w", encoding="utf-8", newline="\n") as f:
        for r in res:
            f.write("\t".join(r) + "\n")
    bad = [r for r in res if r[1] != "ok"]
    for r in bad:
        print("FAIL", r[0], r[2])
    shots = [str(outroot / r[0] / "warp.png") for r in res if r[1] == "ok"]
    if shots:
        subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "sheet.py"), *shots,
                        "--out", str(outroot / "sheet.png")], capture_output=True)
    print(f"{len(res) - len(bad)}/{len(res)} ok; sheets: {outroot / 'sheet.png'} (paged)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
