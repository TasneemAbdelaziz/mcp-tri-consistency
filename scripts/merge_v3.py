"""Build data/results/scan_v3 from scan_v2 and the v3 rescan.

Detector v3 changes (all found by mutation testing):
  * Python: methods of classes defined in the handler's own module are followed (x = C(); x.m());
  * Python: functions inside module-level if / try / with blocks are indexed (conditional registration);
  * TS/JS: a registration wrapper's handler parameter is replaced by each call's argument.
The Python changes can affect any Python repository; the TS change only tools whose handler was not
resolved. The rescan (rescan_pinned.py on data/results/scan_v3_repos.txt, same pinned commits) covers
every repository with Python tools and every repository with an unresolved TS handler. All other
repositories cannot change, so they keep their v2 records, as do repositories whose rescan failed.

Usage: python scripts/merge_v3.py
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V2, NEW, V3 = (ROOT / "data/results" / n for n in ("scan_v2", "scan_v3_rescan", "scan_v3"))
shutil.rmtree(V3, ignore_errors=True)
shutil.copytree(V2, V3)
done = {p.stem for p in NEW.glob("*.jsonl")}
for p in NEW.glob("*.jsonl"):
    shutil.copy(p, V3 / p.name)
want = {l.strip().replace("/", "__") for l in open(ROOT / "data/results/scan_v3_repos.txt") if l.strip()}
kept = sorted(want - done)
print(f"scan_v3: {len(list(V3.glob('*.jsonl')))} repos; {len(done)} from the v3 rescan; "
      f"kept v2 for {len(kept)} of the {len(want)} to rescan: {kept}")
