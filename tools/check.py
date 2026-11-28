"""check.py: the repo's one-command check (tests + lint). The pre-commit hook runs it; exit code gates the commit."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.call([sys.executable, "-X", "utf8", *args], cwd=ROOT)


if __name__ == "__main__":
    rc = run("-m", "pytest", "-q", str(ROOT / "tests"))
    rc |= run(str(ROOT / "tools/batches.py"), "--selftest")
    rc |= run(str(ROOT / "tools/batches.py"), "check")  # every shipped English line passes the batch rules
    sys.exit(rc)
