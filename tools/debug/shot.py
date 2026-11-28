"""Warp one scene-list entry on a build and shoot the pages after landing (marker/QA runs; regen.py is the gate).

    python -X utf8 tools/debug/shot.py NAME [--cue build/tmgg_en_disc1.cue] [--out work/qa/m5/NAME]
                                       [--pages 6] [--every 150] [--mash r1] [--frames N]

Lands with warp.lua, then presses --mash every --every frames and shoots just before each press; contact sheet
OUT/sheet.png. Shots don't wait for "warp: ok": check OUT/log.txt."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "debug"))
from skill import SKILL  # noqa: E402
from regen import derive_card, pick_cue, SCENES  # noqa: E402

LAND = {"adv": 4400, "save": 2500, "mode": 4400}  # frames a cold-boot warp needs, from regen logs (rough)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("name")
    ap.add_argument("--cue")
    ap.add_argument("--out")
    ap.add_argument("--pages", type=int, default=6)
    ap.add_argument("--every", type=int, default=150)
    ap.add_argument("--mash", default="r1")
    ap.add_argument("--land", type=int, help="frame of the first shot (default by kind)")
    ap.add_argument("--mash-every", type=int, help="press --mash this often (default --every)")
    ap.add_argument("--scenes", type=Path, default=SCENES, help="another scene list (probes)")
    a = ap.parse_args()
    scenes = a.scenes
    entry = next(line.split() for line in scenes.read_text(encoding="utf-8").splitlines()
                 if line.split()[:1] == [a.name])
    kind, args = entry[1], entry[2:]
    opt = dict(x.split("=", 1) for x in args if "=" in x and not x.startswith("0x"))
    cue = pick_cue(a.cue, int(opt.get("disc", 1)))
    out = Path(a.out or ROOT / "work/qa/m5" / a.name)
    land = a.land or LAND.get(kind, 4400)
    shots = [land + k * a.every for k in range(a.pages)]
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), str(cue), "--out", str(out),
           "--script", str(ROOT / "tools/lua/redux_getlocl.lua"), "--script", str(ROOT / "tools/debug/warp.lua"),
           "--var", f"SCENE='{a.name}'", "--var", f"SCENES=[[{scenes.resolve().as_posix()}]]",
           "--frames", str(shots[-1]), "--shots", ",".join(map(str, shots)), "--sheet"]
    if a.mash:
        cmd += ["--mash", str(a.mash_every or a.every), "--mash-key", a.mash]
    if kind == "save":
        cmd += ["--sav", str(derive_card(opt.get("card", ""), a.name))]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
