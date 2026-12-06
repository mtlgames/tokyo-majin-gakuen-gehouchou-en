"""Phase 3 identity build: unpack + repack with no edits gives byte-identical discs. Skips without the dump."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(not list((ROOT / "rom").glob("*.bin")) or not (ROOT / "tools/mkpsxiso").is_dir(),
                    reason="needs rom/ and tools/mkpsxiso/")
@pytest.mark.slow
def test_identity_build():
    r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "build.py"), "--identity"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.count("identical") == 3, r.stdout
