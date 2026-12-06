"""Release: build, gate, patch, verify, zip. Stops at the first failure. Never publishes.

    python -X utf8 tools/release.py [--version 1.0] [--force] [--skip-smoke]

Steps: build.py (plain: no --marker / --qa) -> tools/check.py (tests, lint, boxes gate) -> smoke every disc ->
jp_left.py on every patched file (Japanese left must be listed in docs/jp_known.tsv) -> qa_gate.py check on every
work/qa/**/manifest.tsv -> textcover (tools/cover.py --report-only) -> inkbox gate -> docs/polish.md fully ticked ->
no template placeholder in README.md -> xdelta3 per .bin -> re-apply to the original, compare SHA-1 -> zip (patches +
README.txt, stored) in release/<version>/. The debug tool is Lua only (tools/debug/warp.lua): nothing of it is in the
build. Refuses to overwrite release/<version> without --force.
"""
import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from skill import SKILL  # noqa: E402
from build import sums  # noqa: E402

SKILL = Path(SKILL)
PY = [sys.executable, "-X", "utf8"]
TAG = "TMGG_EN"


def step(name, cmd, **kw):
    print(f"== {name}", flush=True)
    r = subprocess.run([str(c) for c in cmd], cwd=ROOT, **kw)
    if r.returncode:
        sys.exit(f"release stopped: {name} failed (exit {r.returncode})")


def hashes(p):
    data = Path(p).read_bytes()
    return {"size": len(data), "crc32": f"{zlib.crc32(data):08x}", "md5": hashlib.md5(data).hexdigest(),
            "sha1": hashlib.sha1(data).hexdigest()}


def known():
    """docs/jp_known.tsv: file -> hex offsets (or '*' = whole file) of Japanese the release keeps."""
    out = {}
    for row in (ROOT / "docs/jp_known.tsv").read_text("utf-8").splitlines():
        if row.strip() and not row.startswith("#"):
            f, off, _ = row.split("\t", 2)
            out.setdefault(f, []).append(off)
    return out


def jp_left():
    """Every file the build patched vs its original (disc 1's tree; data files are the same on every disc)."""
    k, bad = known(), []
    tmp = Path(tempfile.mkdtemp())
    for p in sorted(x for x in (ROOT / "work/patch").rglob("*") if x.is_file()):
        rel = p.relative_to(ROOT / "work/patch").as_posix()
        if "*" in k.get(rel, []):
            continue
        cmd = PY + [SKILL / "scripts/jp_left.py", p, "--orig", ROOT / "work/disc1/tree" / rel, "--sjis", "--limit", "0"]
        if rel in k:
            kf = tmp / "known.txt"
            kf.write_text("\n".join(k[rel]) + "\n", "utf-8")
            cmd += ["--known", kf]
        r = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        bad += [f"{rel} {ln.strip()}" for ln in r.stdout.splitlines() if re.match(r"\s*0x[0-9a-fA-F]+", ln)]
    if bad:
        sys.exit("release stopped: Japanese left that docs/jp_known.tsv does not list:\n  " + "\n  ".join(bad))
    print("== jp_left ok", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", default="1.0")
    ap.add_argument("--force", action="store_true", help="overwrite an existing release/<version>")
    ap.add_argument("--skip-smoke", action="store_true", help="(dry runs only) skip the emulator boots")
    a = ap.parse_args()
    out = ROOT / "release" / a.version
    if out.exists() and not a.force:
        sys.exit(f"{out} exists: pass --force to overwrite")
    roms = sums()

    step("build", PY + ["build.py"])
    step("check", PY + ["tools/check.py"])
    if not a.skip_smoke:
        for n in roms:
            step(f"smoke disc {n}", PY + [SKILL / "scripts/emu.py", f"build/tmgg_en_disc{n}.cue", "--out",
                                          f"work/qa/release_smoke{n}", "--route", "tools/routes/boot.txt",
                                          "--script", "tools/lua/redux_getlocl.lua", "--smoke"])
    jp_left()
    for m in sorted((ROOT / "work/qa").rglob("manifest.tsv")):
        step(f"qa_gate {m.relative_to(ROOT).as_posix()}", PY + [SKILL / "scripts/qa_gate.py", "check", m,
                                                                m.parent / "verdicts"])
    step("textcover", PY + ["tools/cover.py", "--report-only"])
    step("inkbox", PY + ["tools/inkbox_gate.py"])
    left = [ln for ln in (ROOT / "docs/polish.md").read_text("utf-8").splitlines() if ln.startswith("- [ ]")]
    if left:
        sys.exit(f"release stopped: docs/polish.md has {len(left)} unticked lines")
    readme = (ROOT / "README.md").read_text("utf-8")
    if re.search(r"<(Game title|platform|publisher|year|repo|file|size|sha1|game|ext|[A-Z][a-z]+ / [a-z])", readme):
        sys.exit("release stopped: README.md still has template placeholders")

    out.mkdir(parents=True, exist_ok=True)
    patches, info = [], {}
    for n, (_want, orig) in roms.items():
        built = ROOT / f"build/tmgg_en_disc{n}.bin"
        patch = out / f"{TAG}_v{a.version}_Disc{n}.xdelta"
        patch.unlink(missing_ok=True)
        step(f"xdelta disc {n}", ["xdelta3", "-e", "-9", "-B", orig.stat().st_size, "-s", orig, built, patch])
        check = out / f"check{n}.bin"
        step(f"re-apply disc {n}", ["xdelta3", "-d", "-f", "-s", orig, patch, check])
        info[n] = (hashes(orig), hashes(built))
        if hashes(check)["sha1"] != info[n][1]["sha1"]:
            sys.exit(f"release stopped: disc {n} patch does not reproduce the build")
        check.unlink()
        patches.append(patch)

    text = (ROOT / "docs/release-readme.txt").read_text("utf-8").replace("{version}", a.version)
    for n, (o, b) in info.items():
        for k in o:
            text = text.replace(f"{{orig{n}_{k}}}", str(o[k])).replace(f"{{built{n}_{k}}}", str(b[k]))
    assert not re.search(r"\{(orig|built)\d_", text), "unfilled hash field in docs/release-readme.txt"
    (out / "README.txt").write_text(text, "utf-8", newline="\r\n")
    z = out / f"{TAG}_v{a.version}.zip"
    files = patches + [out / "README.txt"]
    guide = sorted((ROOT / "guide").rglob("*.md"))  # player guide (D35), zipped as guide/...
    names = [p.name for p in files] + [p.relative_to(ROOT).as_posix() for p in guide]
    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
        for p in files:
            zf.write(p, p.name)
        for p in guide:
            zf.write(p, p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(z) as zf:
        assert sorted(zf.namelist()) == sorted(names), zf.namelist()
    for n, (o, b) in info.items():
        print(f"disc {n}: built sha1 {b['sha1']} crc32 {b['crc32']}")
    print(f"release ok: {z} ({z.stat().st_size:,} bytes). Not published.")


if __name__ == "__main__":
    main()
