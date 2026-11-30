"""inkbox_gate.py: every centred box in docs/inkbox.tsv is centred in its shot (the skill's inkbox.py per row).

    python -X utf8 tools/inkbox_gate.py [--tsv docs/inkbox.tsv]

Row: name<TAB>shot (repo-relative PNG, usually a regen/tour frame of the current build)<TAB>rects (space-separated
x,y,w,h)<TAB>options for inkbox.py (e.g. --ink 255,255,255 --tol 2)<TAB>note. Exit 1 if any row fails or its shot
is missing; prints one line per row.
"""
import argparse
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def rows(path):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            name, shot, rects, opts, *_ = line.split("\t") + ["", ""]
            yield name, shot, rects.split(), shlex.split(opts)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tsv", default=str(ROOT / "docs" / "inkbox.tsv"))
    args = ap.parse_args()
    bad = 0
    for name, shot, rects, opts in rows(args.tsv):
        png = ROOT / shot
        if not png.is_file():
            print(f"MISSING {name}: {shot}")
            bad += 1
            continue
        r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "inkbox.py"), str(png),
                            *rects, *opts], capture_output=True, text=True)
        out = " | ".join(x.strip() for x in r.stdout.splitlines() if x.strip())
        print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {name}: {out}")
        bad += r.returncode != 0
    print(f"{bad} failing" if bad else "all centred")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
