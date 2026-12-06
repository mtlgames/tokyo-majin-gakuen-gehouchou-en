"""check.py: the repo's one-command check (tests + lint). The pre-commit hook runs it; exit code gates the commit."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.call([sys.executable, "-X", "utf8", *args], cwd=ROOT)


if __name__ == "__main__":
    # --full: also the slow whole-disc tests (~75 s); the pre-commit hook leaves them out (skill: hook under ~60 s)
    rc = run("-m", "pytest", "-q", str(ROOT / "tests"), *([] if "--full" in sys.argv else ["-m", "not slow"]))
    rc |= run(str(ROOT / "tools/batches.py"), "--selftest")
    rc |= run(str(ROOT / "tools/rename.py"), "--selftest")
    rc |= run(str(ROOT / "tools/batches.py"), "check")  # every shipped English line passes the batch rules
    # box gate (tools/boxes.py, copied from the skill): every group has a measured box and every line fits it
    text = ROOT / "work/text.tsv"
    text.parent.mkdir(exist_ok=True)
    rc |= run(str(ROOT / "tools/groups.py"), str(text)) or run(str(ROOT / "tools/boxes.py"), str(text),
                                                                 str(ROOT / "docs/boxes.tsv"), "--root", str(ROOT))
    sys.exit(rc)
