"""Build data/results/scan_v3: detector v3 differs from v2 only in the Python analysis (methods of
same-module classes are now followed; found by mutation testing). So scan_v3 = scan_v2, with every
repository that has Python tools replaced by its v3 rescan at the same pinned commit
(data/results/scan_v3_py, from rescan_pinned.py on data/results/scan_v3_py_repos.txt).
Repositories whose v3 rescan failed or that are gone keep their v2 records (listed in the output).

Usage: python scripts/merge_v3.py
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V2, PY, V3 = (ROOT / "data/results" / n for n in ("scan_v2", "scan_v3_py", "scan_v3"))
shutil.rmtree(V3, ignore_errors=True)
shutil.copytree(V2, V3)
replaced = 0
for p in PY.glob("*.jsonl"):
    shutil.copy(p, V3 / p.name)
    replaced += 1
want = {l.strip().replace("/", "__") for l in open(ROOT / "data/results/scan_v3_py_repos.txt") if l.strip()}
kept = sorted(want - {p.stem for p in PY.glob("*.jsonl")})
print(f"scan_v3: {len(list(V3.glob('*.jsonl')))} repos; {replaced} replaced by the v3 rescan; kept v2 for {len(kept)}: {kept}")
