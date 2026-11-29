"""QA tour: from each scene's regen state (work/states/<name>.sstate, tools/debug/regen.py), run on and shoot a
contact sheet for the visual-QA gate (qa_gate.py, docs: skill references/emulator-qa.md §Visual QA).

    python -X utf8 tools/tour.py [NAME|GLOB ..] [-j 8] [--adv-frames 6000] [--menu-frames 600]

adv scenes mash R1 (text advance) and shoot every 150 frames; save/mode scenes (menus) shoot every 150 frames with
no input. Per scene: work/qa/tour/<name>/sheet*.png. Then:
    python -X utf8 $SKILL/scripts/qa_gate.py init work/qa/tour/manifest.tsv work/qa/tour --glob "*sheet*.png" \
        --build build/tmgg_en_disc1.bin
Exit 1 if any scene has no state or the run fails.
"""
import argparse
import fnmatch
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "debug"))
from regen import ROOT, SKILL, entries, pick_cue  # noqa: E402


def run(entry, cue, a):
    name, kind, args = entry
    opt = dict(x.split("=", 1) for x in args if "=" in x and not x.startswith("0x"))
    state = ROOT / "work" / "states" / f"{name}.sstate"
    if not state.is_file():
        return name, "FAIL", "no state: run tools/debug/regen.py first"
    out = ROOT / "work" / "qa" / "tour" / name
    for old in out.glob("*.png"):  # a sheet from an older build must never pass for this one
        old.unlink()
    adv = kind == "adv"
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"),
           str(pick_cue(cue, int(opt.get("disc", 1)))), "--out", str(out), "--state-in", str(state),
           "--script", str(ROOT / "tools/lua/redux_getlocl.lua"),
           "--frames", str(a.adv_frames if adv else a.menu_frames), "--shot-every", "150", "--sheet"]
    if adv:
        cmd += ["--mash", "40", "--mash-key", "r1"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = p.returncode == 0 and any(out.glob("*sheet*.png"))
    return name, "ok" if ok else "FAIL", "" if ok else (p.stdout + p.stderr).strip().splitlines()[-1:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="scene names or globs (default: all)")
    ap.add_argument("--cue", default=str(ROOT / "build" / "tmgg_en_disc1.cue"))
    ap.add_argument("-j", type=int, default=8)
    ap.add_argument("--adv-frames", type=int, default=6000)
    ap.add_argument("--menu-frames", type=int, default=600)
    a = ap.parse_args()
    todo = [e for e in entries() if not a.names or any(fnmatch.fnmatch(e[0], g) for g in a.names)]
    print(f"{len(todo)} scenes, {a.j} at a time", flush=True)
    with ThreadPoolExecutor(a.j) as ex:
        res = list(ex.map(lambda e: run(e, a.cue, a), todo))
    bad = [r for r in res if r[1] != "ok"]
    for r in bad:
        print("FAIL", r[0], r[2])
    print(f"{len(res) - len(bad)}/{len(res)} ok")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
