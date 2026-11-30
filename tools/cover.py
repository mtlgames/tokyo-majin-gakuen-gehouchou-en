"""Text coverage of the scenario scripts (skill references/emulator-qa.md §Text coverage): warp to every ADV scene
from a cold boot, play it out (R1 + circle every 30 frames: the first choice each time) and log each segment the VM
starts (tools/lua/textcover_adv.lua). Then the skill's textcover.py lists the segments no run reached.

    python -X utf8 tools/cover.py [SC_S/21 ..] [-j 4] [--frames 60000] [--report-only]

Writes work/qa/cover/strings.tsv (one "SC_x/scene/seg<TAB>hex key" per segment with text, key = bank << 24 |
scene << 12 | seg), work/qa/cover/scenes.txt (warp entries) and work/qa/cover/<bank>_<scene>/log.txt.
Waivers: docs/text_unshown.tsv. Exit = textcover.py's (1 while any segment is neither shown nor waived).
"""
import argparse
import fnmatch
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "debug"))
from regen import ROOT, SKILL, pick_cue  # noqa: E402

BANKS = {"SC_S": 0, "SC_Y": 1, "SC_I": 2}  # G+0x10c (docs/re/debug.md)
OUT = ROOT / "work" / "qa" / "cover"
IDLE = 9000


def segments():
    """{(bank name, scene, seg)} of every segment holding a page of text."""
    segs = set()
    for f in sorted((ROOT / "script" / "scenes").glob("*/*.json")):
        for p in json.loads(f.read_text(encoding="utf-8"))["entries"]:
            b, s, g, _ = p["id"].split("/")
            segs.add((b, int(s), int(g)))
    return segs


def key(b, s, g):
    return BANKS[b] << 24 | s << 12 | g


def shown():
    """Keys every log under OUT has logged."""
    return {int(k, 16) for f in OUT.rglob("log.txt")
            for k in re.findall(r"^TEXT ([0-9A-F]+)", f.read_text(encoding="utf-8", errors="replace"), re.M)}


def run(scene, cue, frames, scenes, shift=0):
    b, s = scene
    name = f"{b}_{s}"
    out = OUT / name / f"s{shift}" if shift else OUT / name
    (out / "log.txt").unlink(missing_ok=True)
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), str(pick_cue(cue, 1)),
           "--out", str(out), "--frames", str(frames),
           "--script", str(ROOT / "tools/lua/redux_getlocl.lua"), "--script", str(ROOT / "tools/debug/warp.lua"),
           "--script", str(ROOT / "tools/lua/textcover_adv.lua"), "--var", "STOP=1",
           "--var", f"SCENE='{name}'", "--var", f"SCENES=[[{scenes.as_posix()}]]", "--var", f"SHIFT={shift}", "--var", f"IDLE={IDLE}"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = (out / "log.txt").read_text(encoding="utf-8", errors="replace") if (out / "log.txt").is_file() else ""
    return f"{name}+{shift}", log.count("TEXT "), "cover: no new segment" in log, p.returncode


def done(b, s):
    """A finished earlier run of this scene (its log saw text and reached its end): --resume skips it."""
    log = OUT / f"{b}_{s}" / "log.txt"
    t = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    return "TEXT " in t and ("final frame" in t or "cover: no new segment" in t)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="SC_x/scene or globs (default: every scene)")
    ap.add_argument("--cue")
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--frames", type=int, default=60000)
    ap.add_argument("--report-only", action="store_true", help="skip the runs, report on the logs there are")
    ap.add_argument("--resume", action="store_true", help="skip scenes whose last run finished")
    ap.add_argument("--shift", type=int, default=0, metavar="ROUNDS",
                    help="segment warp: ROUNDS rounds, each one run per scene from its lowest unshown, untried segment")
    ap.add_argument("--idle", type=int, default=9000, help="frames with no new segment before a run stops")
    a = ap.parse_args()
    global IDLE
    IDLE = a.idle
    segs = segments()
    assert all(g < 0x1000 and s < 0x1000 for _, s, g in segs), "key fields overflow"
    OUT.mkdir(parents=True, exist_ok=True)
    strings = OUT / "strings.tsv"
    strings.write_text("".join(f"{b}/{s}/{g}\t{key(b, s, g):X}\n" for b, s, g in sorted(segs)), encoding="utf-8")
    scenes = OUT / "scenes.txt"
    allsc = sorted({(b, s) for b, s, _ in segs})
    scenes.write_text("".join(f"{b}_{s} adv {BANKS[b]} {s} until=99\n" for b, s in allsc), encoding="utf-8")
    picked = [x for x in allsc if not a.names or any(fnmatch.fnmatch(f"{x[0]}/{x[1]}", g) for g in a.names)]
    for r in range(a.shift if not a.report_only else 0):
        seen = shown()
        todo = []
        for b, s in picked:
            left = [g for bb, ss, g in sorted(segs) if (bb, ss) == (b, s) and g and key(b, s, g) not in seen
                    and not (OUT / f"{b}_{s}" / f"s{g}").is_dir()]
            # one start per 10 unshown segments, spaced out: a round lasts as long as its slowest run anyway, and the
            # tail is short branches (4-segment groups in SC_S/212) that one start per scene per round crawls through
            for i in range(0, len(left), 10):
                todo.append(((b, s), left[i]))
        print(f"shift round {r + 1}: {len(todo)} runs, {len(seen)} shown", flush=True)
        if not todo:
            break
        with ThreadPoolExecutor(a.j) as ex:
            for name, n, left, rc in ex.map(lambda x: run(x[0], a.cue, a.frames, scenes, x[1]), todo):
                print(f"{name}\t{n} segments\t{'end' if left else 'frames'}\texit {rc}", flush=True)
    if not a.report_only and not a.shift:
        todo = [x for x in picked if not (a.resume and done(*x))]
        print(f"{len(todo)} scenes, {a.j} at a time", flush=True)
        with ThreadPoolExecutor(a.j) as ex:
            for name, n, left, rc in ex.map(lambda x: run(x, a.cue, a.frames, scenes), todo):
                print(f"{name}\t{n} segments\t{'end' if left else 'frames'}\texit {rc}", flush=True)
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "textcover.py"), str(OUT), str(strings)]
    waive = ROOT / "docs" / "text_unshown.tsv"
    if waive.is_file():
        cmd += ["--waive", str(waive)]
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == "__main__":
    main()
