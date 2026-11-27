"""build.py: original discs -> build/tmgg_en_disc{1,2,3}.cue/.bin.

Unpacks each disc once with dumpsxiso into work/disc<N>/ (tree + layout.xml), repacks it with mkpsxiso.
--identity repacks with no edits into work/identity/, checks each image's SHA-1 against rom.sha1, then
deletes the images (phase 3 test; tests/test_identity.py runs it).
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402

MKPSXISO = ROOT / "tools/mkpsxiso/mkpsxiso-2.30-win64"
DISCS = (1, 2, 3)


def sums():
    """rom.sha1 as {disc number: (sha1, bin path)}, in disc order."""
    out = {}
    for line in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            want, name = line.split(None, 1)
            out[len(out) + 1] = (want.lower(), ROOT / name.strip().lstrip("*"))
    assert sorted(out) == list(DISCS), out
    return out


def unpack(n, bin_path):
    d = ROOT / f"work/disc{n}"
    if (d / "layout.xml").is_file() and (d / "tree").is_dir():
        return d
    d.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(MKPSXISO / "dumpsxiso.exe"), "-x", "tree", "-s", "layout.xml", str(bin_path.with_suffix(".cue"))],
                   cwd=d, check=True, stdout=subprocess.DEVNULL)
    return d


def repack(d, out_bin):
    out_bin.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(MKPSXISO / "mkpsxiso.exe"), "-y", "-q", "-o", str(out_bin), "-c", str(out_bin.with_suffix(".cue")),
                    "layout.xml"], cwd=d, check=True)


def sha1(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--identity", action="store_true", help="repack unedited, compare with rom.sha1, delete images")
    args = ap.parse_args()
    check_rom.check()
    bad = 0
    for n, (want, bin_path) in sums().items():
        d = unpack(n, bin_path)
        # shortcut: no edits yet, so the pristine tree is packed directly; edits will need a staging copy (phase 5)
        out = ROOT / (f"work/identity/disc{n}.bin" if args.identity else f"build/tmgg_en_disc{n}.bin")
        repack(d, out)
        if args.identity:
            got = sha1(out)
            ok = got == want
            bad += not ok
            print(f"disc {n}: {'identical' if ok else f'DIFFERS {got} != {want}'}")
            out.unlink()
            out.with_suffix(".cue").unlink()
        else:
            print(f"disc {n}: {out.relative_to(ROOT)} sha1 {sha1(out)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
