"""Replacement candidates for the tri-consistency sample (Round 2 set), drawn as Round 2 was drawn.

Reproduces the pools and the seeded shuffle of make_round2_20.py (seed 2026, same strata, eval-100 pool
first, then the other 300) without writing any workbook. For each stratum it walks the same draw order
past the tools already picked and lists the next candidates whose owner is new:
  * not an owner of the development set (40) or the calibration set (30);
  * not an owner of any Round 2 tool or of the earlier replacements (341, 287, 71);
  * distinct from the other candidates proposed here.
A candidate also needs its repository at the pinned commit in the latest scan (scan_v3), with the
tool's handler resolved and readable annotations. Live availability is checked separately.

Usage: python scripts/round2_replacements.py --need delete=2 execute=1 network=1 [--show 5]
Output: data/results/round2_replacements.md
"""
import argparse
import csv
import glob
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_d_eval_40 import STRATA, stratum  # noqa: E402
from make_labeling_sample import RESULTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "labeling/d_labels_v1"
EARLIER = ["sample_400:341", "sample_400:287", "sample_400:71"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--need", nargs="+", default=["delete=2", "execute=1", "network=1"])
    ap.add_argument("--show", type=int, default=5)
    a = ap.parse_args()
    need = {k: int(v) for k, v in (x.split("=") for x in a.need)}
    rng = random.Random(2026)

    key = {f"sample_400:{r['id']}": r for r in csv.DictReader(open(ROOT / "labeling/sample_v1/sample_400_key.csv", encoding="utf-8"))}
    ev100 = set((D / "d_eval_100_ids.txt").read_text(encoding="utf-8").split())
    ev40 = set((D / "d_eval_40_ids.txt").read_text(encoding="utf-8").split())
    owner = lambda t: key[t]["repo"].split("/")[0].lower()
    seen_owners = {owner(t) for t in ev40}
    ws = openpyxl.load_workbook(D / "d_sample_400_menna.xlsx").active
    desc = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        desc.setdefault(r[1], (r[2], r[3], r[4] or ""))
    want = {(k["repo"], k["tool"]): tid for tid, k in key.items()}
    cats, recs = defaultdict(set), {}
    for p in glob.glob(str(RESULTS / "*.jsonl")):
        for line in open(p, encoding="utf-8"):
            t = json.loads(line)
            tid = want.get((t["repo"], t["tool"]))
            if tid:
                cats[tid] |= {e["category"] for e in t.get("effects", [])}
                if t.get("entry") and t.get("annotations_kind") not in ("none", "unresolved"):
                    recs.setdefault(tid, t)
    usable = [t for t in key if t not in ev40 and owner(t) not in seen_owners and t in recs
              and desc[t][2] and not desc[t][2].startswith("(no description")]
    pools = defaultdict(lambda: {"eval": [], "rest": []})
    for t in usable:
        pools[stratum(cats[t])]["eval" if t in ev100 else "rest"].append(t)

    # the same draw as make_round2_20.py: per stratum, eval pool then rest pool, seeded shuffle
    order = {}
    for s in STRATA:
        order[s] = []
        for src in ("eval", "rest"):
            pool = sorted(pools[s][src])
            rng.shuffle(pool)
            order[s] += [(t, src) for t in pool]

    round2 = [r["tool_id"] for r in csv.DictReader(open(ROOT / "labeling/round2_v1/round2_20_key.csv", encoding="utf-8"))]
    calib = {r["repo"].split("/")[0].lower() for r in csv.DictReader(open(ROOT / "labeling/sample_v1/calibration_30_key.csv", encoding="utf-8"))}
    taken = {owner(t) for t in round2 + EARLIER} | seen_owners | calib

    def latest(t):  # record of the tool in the latest scan (v3), with a resolved handler
        f = ROOT / "data/results/scan_v3" / (key[t]["repo"].replace("/", "__") + ".jsonl")
        if not f.exists():
            return None
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            if r.get("tool") == key[t]["tool"] and r.get("entry") and r.get("annotations_kind") not in ("none", "unresolved"):
                return r
        return None

    lines = ["# Replacement candidates for the tri-consistency sample", "",
             "Same pools and seeded draw as `scripts/make_round2_20.py` (seed 2026). Candidates are the next tools",
             "in that draw order whose owner is new (not development, calibration, Round 2 or earlier replacements)",
             "and whose tool is present with a resolved handler in the latest scan (scan_v3, pinned commits).", ""]
    proposed = []
    for s, n in need.items():
        lines += [f"## {s} (need {n})", "", "| Rank | tool_id | repo | tool | pool | v1 categories | v1 strict | pinned sha | proposed |",
                  "|---|---|---|---|---|---|---|---|---|"]
        shown = got = 0
        for t, src in order[s]:
            if t in round2 or t in EARLIER or owner(t) in taken:
                continue
            r = latest(t)
            if r is None:
                continue
            k = key[t]
            pick = got < n
            if pick:
                got += 1
                taken.add(owner(t))
                proposed.append(t)
            shown += 1
            lines.append(f"| {shown} | {t} | {k['repo']} | {k['tool']} | {'eval_100' if src == 'eval' else 'other_300'} | "
                         f"{', '.join(sorted(cats[t])) or '-'} | {k['detector_strict'] or '-'} | {k['sha'][:10]} | {'yes' if pick else 'reserve'} |")
            if shown >= max(a.show, n):
                break
        lines.append("")
    lines += ["Proposed: " + ", ".join(proposed), ""]
    (ROOT / "data/results/round2_replacements.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
