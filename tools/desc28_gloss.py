"""Glossary hits in a desc28 batch: a term the rewrap moved to another line of the same description is fine (written
to docs/glossary-waivers.tsv with --waive); a term missing from the whole description is printed to fix.

    python -X utf8 tools/desc28_gloss.py BNNN [--waive]
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batches  # noqa: E402
import desc28  # noqa: E402

batch, waive = sys.argv[1], "--waive" in sys.argv
by_id, _ = batches.index()
gl = batches.glossary()
new = dict(r[:2] for r in batches.read_tsv(batches.TL / f"{batch}.out.tsv"))
desc_of = {}
for ids, _, _ in desc28.descriptions():
    for i in ids:
        desc_of[i] = ids
moved, missing = [], {}
for i, en in new.items():
    for p in batches.problems(by_id[i], en, gl):
        m = re.match(r"glossary: (\S+) -> (.+)$", p)
        if not m:
            missing[i] = p
            continue
        whole = " ".join(new.get(j, batches.current(by_id[j])) for j in desc_of[i]).lower()
        whole = " ".join(whole.split())
        terms = next(ens for jps, ens, _ in gl[0] if jps[0] == m[1])
        if any(" ".join(e.split()).lower() in whole for e in terms):
            moved.append(f"{i}\t{m[1]}\tdesc28 rewrap: the term is on another line of the same description")
        else:
            missing.setdefault(" ".join(new[j] for j in desc_of[i] if j in new), p)
for k, p in missing.items():
    print(f"{p}: {k}")
print(f"{len(moved)} moved, {len(missing)} to fix")
if waive and moved:
    with open(batches.WAIVERS, "a", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(moved) + "\n")
