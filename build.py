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
import insert  # noqa: E402
import writecheck  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402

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


def layout(d, patched):
    """layout.xml with each patched file (disc path -> new file) pointed at its new source; returns the xml name."""
    if not patched:
        return "layout.xml"
    tree = ET.parse(d / "layout.xml")
    left = dict(patched)

    def walk(node, prefix):
        for child in node:
            if child.tag == "dir":
                walk(child, prefix + child.get("name") + "/")
            elif child.tag == "file" and prefix + child.get("name") in left:
                child.set("source", str(left.pop(prefix + child.get("name"))))
    walk(tree.getroot().find(".//directory_tree"), "")
    assert not left, f"not on the disc: {left}"
    tree.write(d / "layout_build.xml", encoding="utf-8", xml_declaration=True)
    return "layout_build.xml"


def repack(d, out_bin, xml="layout.xml"):
    out_bin.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(MKPSXISO / "mkpsxiso.exe"), "-y", "-q", "-o", str(out_bin), "-c", str(out_bin.with_suffix(".cue")),
                    xml], cwd=d, check=True)


def sha1(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--identity", action="store_true", help="repack unedited, compare with rom.sha1, delete images")
    ap.add_argument("--marker", nargs="*", metavar="PREFIX",
                    help="untranslated text becomes <id> markers (phase 5); PREFIXes limit it to those ids")
    ap.add_argument("--qa", action="append", default=[], help="ID=TEXT: override one page's English")
    ap.add_argument("--fill", action="store_true", help="with --marker: data markers fill whole fields (width gate)")
    args = ap.parse_args()
    check_rom.check()
    bad = 0
    patched = {}
    for n, (want, bin_path) in sums().items():
        d = unpack(n, bin_path)
        if n == 1 and not args.identity:  # data files are identical on all discs: insert once, from disc 1's tree
            out_dir = ROOT / "work/patch"
            argv = [str(out_dir)] + [f"--qa={q}" for q in args.qa] + (["--marker", *args.marker] if args.marker is not None else []) + (["--fill"] if args.fill else [])
            patched = {rel: out_dir / rel for rel in insert.main(argv)}
            if writecheck.main(str(out_dir), list(patched)):  # romdiff stand-in: no byte changed outside what insert may touch
                return 1
        # the unpacked tree stays pristine: patched files live in work/patch and the build layout points at them
        out = ROOT / (f"work/identity/disc{n}.bin" if args.identity else f"build/tmgg_en_disc{n}.bin")
        exe = f"SLPS_033.3{n - 1}"  # same EXE bytes on every disc, named per disc
        repack(d, out, layout(d, {exe if rel == "SLPS_033.30" else rel: p for rel, p in patched.items()}))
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
