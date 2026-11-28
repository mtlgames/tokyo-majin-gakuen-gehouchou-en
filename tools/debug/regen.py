"""Warp to every scene-list entry from a cold boot, in parallel: assert the RAM check, save a state and a shot.

    python -X utf8 tools/debug/regen.py [NAME|GLOB ..] [--cue CUE] [-j 8] [--frames 12000]

Per entry: work/qa/regen/<name>/warp.png (the proof shot), work/states/<name>.sstate, and a line in
work/qa/regen/summary.tsv; then contact sheets work/qa/regen/sheet*.png of every proof shot. Exit 1 if any entry
fails (warp.lua logs "warp: ok" only once the mode / scene fields match). Kind `save` boots with --sav <card>
(card=BASE[+epN][+OFF=VAL]..: a copy edited with save.py goes to work/saves/derived/). disc=N picks the disc:
build/tmgg_en_disc<N>.cue when built, else the original; --cue overrides both.
"""
import argparse
import fnmatch
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

sys.path.insert(0, str(ROOT / "tools" / "debug"))
import mcd  # noqa: E402
import save  # noqa: E402

SCENES = ROOT / "tools" / "debug" / "scenes.txt"


def entries(path=SCENES):
    """[(name, kind, args)] from the scene list, comments and blank lines skipped."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        w = line.split()
        if w and not w[0].startswith("#"):
            out.append((w[0], w[1], w[2:]))
    return out


def derive_card(spec, name):
    """card=BASE[+epN][+OFF=VAL][+items=A-B[:b2[:b3]]].. -> path of BASE, or of a copy edited by save.py (work/saves/derived/<name>.mcd)."""
    base, *edits = spec.split("+")
    src = ROOT / base
    if not edits or not src.is_file():
        return src
    card = bytearray(src.read_bytes())
    off = save.block_off(card, 1)
    blk = bytearray(card[off:off + mcd.BLOCK])
    for e in edits:
        if e.startswith("ep"):
            save.set_episode(blk, int(e[2:]))
        elif e.startswith("items="):  # items=A-B[:b2[:b3]]: shared-pool item records b1 = A..B (save_layout.txt)
            rng, *rest = e[6:].split(":")
            lo, hi = (int(x, 0) for x in rng.split("-"))
            b2, b3 = (int(x, 0) for x in (rest + ["0", "0"])[:2])
            n = struct.unpack_from("<H", blk, 0x1BE0)[0]
            for b1 in range(lo, hi + 1):
                blk[0x140F + 4 * n:0x140F + 4 * n + 4] = bytes((0x1A, b1, b2, b3))
                n += 1
            assert n <= 500, "item records: the loader keeps 500"
            struct.pack_into("<H", blk, 0x1BE0, n)
        else:
            k, v = e.split("=")
            struct.pack_into("<H", blk, int(k, 0), int(v, 0))
    save.fix(blk)
    card[off:off + mcd.BLOCK] = blk
    out = ROOT / "work" / "saves" / "derived" / f"{name}.mcd"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(card)
    return out


def pick_cue(cue, disc):
    """--cue wins; else build/tmgg_en_disc<N>.cue if built, else the original disc N."""
    if cue:
        return cue
    built = ROOT / "build" / f"tmgg_en_disc{disc}.cue"
    return built if built.is_file() else next((ROOT / "rom").glob(f"*(Disc {disc})*.cue"))


def run(entry, cue, frames, outroot, scenes=SCENES):
    name, kind, args = entry
    opt = dict(a.split("=", 1) for a in args if "=" in a and not a.startswith("0x"))
    cue = pick_cue(cue, int(opt.get("disc", 1)))
    out = outroot / name
    state = ROOT / "work" / "states" / f"{name}.sstate"
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), str(cue), "--out", str(out),
           "--script", str(ROOT / "tools/lua/redux_getlocl.lua"), "--script", str(ROOT / "tools/debug/warp.lua"),
           "--var", f"SCENE='{name}'", "--var", f"SCENES=[[{scenes.resolve().as_posix()}]]", "--var", "QUIT=1",
           "--var", f"STATE=[[{state.as_posix()}]]", "--frames", str(frames)]
    if kind == "save":
        card = derive_card(opt.get("card", ""), name)
        if not card.is_file():
            return name, "FAIL", f"missing card {opt.get('card')} (docs/re/debug.md: how to regenerate)"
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
    ap.add_argument("--scenes", type=Path, default=SCENES, help="another scene list (probes)")
    a = ap.parse_args()
    cue = a.cue
    todo = [e for e in entries(a.scenes) if not a.names or any(fnmatch.fnmatch(e[0], g) for g in a.names)]
    if not todo:
        sys.exit("no scene-list entry matches")
    outroot = ROOT / "work" / "qa" / "regen"
    outroot.mkdir(parents=True, exist_ok=True)
    print(f"{len(todo)} entries on {cue.name if cue else pick_cue(None, 1).parent.name + ' discs'}, {a.j} at a time")
    with ThreadPoolExecutor(a.j) as ex:
        res = list(ex.map(lambda e: run(e, cue, a.frames, outroot, a.scenes), todo))
    with open(outroot / "summary.tsv", "w", encoding="utf-8", newline="\n") as f:
        for r in res:
            f.write("\t".join(r) + "\n")
    bad = [r for r in res if r[1] != "ok"]
    for r in bad:
        print("FAIL", r[0], r[2])
    shots = [str(outroot / r[0] / "warp.png") for r in res if r[1] == "ok"]
    for k in range(0, len(shots), 64):  # chunks: a Windows command line holds ~32k chars
        subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "sheet.py"), *shots[k:k + 64],
                        "--out", str(outroot / f"sheet{k // 64:02d}.png")], capture_output=True)
    print(f"{len(res) - len(bad)}/{len(res)} ok; sheets: {outroot / 'sheet*.png'} (64 shots each, paged)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
