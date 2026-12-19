"""Manual check of the RQ3 blame classes (drift / born).

Blame gives a line's LAST change: a reformat or a rename can make a sink look
newer than it is and turn "born" into "drift". This draws tools from each class
(one per repo) with links to the annotation line, the sink line and both
commits, for a person to judge whether the class is right. The detector's class and gap
go to a separate key file, so the checker is not anchored on them.

Output: labeling/rq3_check_v1/rq3_check_30.xlsx and rq3_check_30_key.csv
Usage: python rq3_validation_sample.py [--per 15] [--seed 3]
"""
import argparse
import csv
import json
import random
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "labeling/rq3_check_v1"
COLUMNS = ["n", "repo", "tool", "hint", "annotation_line", "annotation_commit", "sink", "sink_line", "sink_commit",
           "true_class", "sink_change_kind", "notes"]
CHOICES = "true_class: drift / born / unclear. sink_change_kind (drift only): new_code / moved_or_reformatted / renamed / unclear"


def link(repo, sha, path, line):
    return f"https://github.com/{repo}/blob/{sha}/{path}#L{line}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=15)
    ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    rows = [json.loads(l) for p in sorted((ROOT / "data/results/rq3").glob("*.jsonl")) for l in open(p, encoding="utf-8")]
    picked = []
    for cls in ("drift", "born"):
        pool = [r for r in rows if r["class"] == cls]
        rng.shuffle(pool)
        seen = set()
        for r in pool:
            if r["repo"] not in seen and len(seen) < a.per:
                seen.add(r["repo"])
                picked.append(r)
    rng.shuffle(picked)  # classes mixed

    OUT.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "rq3_check"
    ws.append(COLUMNS)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDEBF7")
    for n, r in enumerate(picked, 1):
        s = max((x for x in r["sinks"] if x["time"]), key=lambda x: x["time"])
        ws.append([n, r["repo"], r["tool"], r["hint"],
                   link(r["repo"], r["sha"], r["file"], r["annotation_line"]),
                   f"https://github.com/{r['repo']}/commit/{r['annotation_commit']}",
                   s["sink"], link(r["repo"], r["sha"], s["file"], s["line"]),
                   f"https://github.com/{r['repo']}/commit/{s['commit']}",
                   "", "", ""])
    ws.append([])
    ws.append([CHOICES])
    for col, w in zip("ABCDEFGHIJKL", (4, 30, 24, 14, 40, 40, 22, 40, 40, 11, 20, 30)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "C2"
    path = OUT / f"rq3_check_{len(picked)}.xlsx"
    wb.save(path)
    with open(OUT / f"rq3_check_{len(picked)}_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "repo", "tool", "detector_class", "gap_days", "same_commit"])
        for n, r in enumerate(picked, 1):
            w.writerow([n, r["repo"], r["tool"], r["class"], r["gap_days"], r["same_commit"]])
    print(f"{len(picked)} tools -> {path}")


if __name__ == "__main__":
    main()
