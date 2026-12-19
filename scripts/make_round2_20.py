"""Round 2 (rules v0.4 section 8): 20 new tools that both annotators label
independently with the frozen rules (v0.4 + addenda C8-C11, mapping_v0.4).

Selection procedure (fixed before drawing, v0.4 8.1):
  * from the 400-tool sample, minus the 40 evaluation tools, minus every owner
    that appears in the 40 (so no repo or template family was seen before)
  * a description is required (the D sheet needs one)
  * 5 tools per stratum, strata from the CODE detector's effects as in
    make_d_eval_40.py: execute / delete / network / other
  * within a stratum, tools from the 100-tool set first (no description
    proposals were ever made for them); a stratum short of 5 is topped up from
    the other 300, whose Claude description proposals exist
    (d_rest_300_claude_proposals.xlsx) -- exposure is recorded per tool
  * one tool per owner; seed 2026
The set is for agreement (kappa) under the frozen rules, not prevalence.

Outputs in labeling/round2_v1/:
  d_round2_20_{tasneem,menna}.xlsx   description sheets (as d_eval_40)
  c_round2_20_{tasneem,menna}.xlsx   code sheets (as c_eval_40)
  round2_20_ids.txt, round2_20_key.csv (stratum, source, exposure; do not open while labelling)

Usage: python make_round2_20.py [--seed 2026]
"""
import argparse
import csv
import glob
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_adjudication_40 import NOTES_TEMPLATE  # noqa: E402
from make_d_eval_40 import STRATA, stratum  # noqa: E402
from make_d_labeling import write_sheet  # noqa: E402
from make_labeling_sample import RESULTS, annotator_row, write_xlsx  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "labeling/d_labels_v1"
OUT = ROOT / "labeling/round2_v1"
PER = 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2026)
    rng = random.Random(ap.parse_args().seed)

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

    picked, owners, meta = [], set(), {}
    for s in STRATA:
        got = []
        for src in ("eval", "rest"):
            pool = sorted(pools[s][src])
            rng.shuffle(pool)
            for t in pool:
                if len(got) == PER or owner(t) in owners:
                    continue
                got.append(t)
                owners.add(owner(t))
                meta[t] = (s, "eval_100" if src == "eval" else "other_300",
                           "none" if src == "eval" else "Claude D proposals exist (d_rest_300_claude_proposals.xlsx)")
        if len(got) < PER:
            raise SystemExit(f"stratum {s}: only {len(got)} tools")
        picked += got
    rng.shuffle(picked)

    OUT.mkdir(parents=True, exist_ok=True)
    tools = [(t, *desc[t]) for t in picked]
    rows = []
    for n, t in enumerate(picked, 1):
        row = annotator_row(n, recs[t])
        row["id"] = t
        row["notes"] = NOTES_TEMPLATE  # v0.4 C1b fields and the exception's effect (0.2); M1 needs interaction_domain
        rows.append(row)
    for who in ("tasneem", "menna"):
        write_sheet(OUT / f"d_round2_20_{who}.xlsx", tools)
        write_xlsx(OUT / f"c_round2_20_{who}.xlsx", rows, "c_round2_20")
    (OUT / "round2_20_ids.txt").write_text("\n".join(picked) + "\n", encoding="utf-8")
    with open(OUT / "round2_20_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tool_id", "repo", "tool", "stratum", "drawn_from", "prior_exposure"])
        for t in picked:
            w.writerow([t, key[t]["repo"], key[t]["tool"], *meta[t]])
    print(f"{len(picked)} tools, {len({key[t]['repo'] for t in picked})} repos")
    print("strata:", dict(Counter(meta[t][0] for t in picked)))
    print("drawn from:", dict(Counter(meta[t][1] for t in picked)))
    print("languages:", dict(Counter(key[t]["language"] for t in picked)))


if __name__ == "__main__":
    main()
