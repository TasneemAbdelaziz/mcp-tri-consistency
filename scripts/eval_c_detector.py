"""RQ1 (C side): the code detector against hand labels of the 40 evaluation tools.

Two levels:
  effects          per effect (write / delete / execute / network): does the
                   detector find it when the annotator says the code does it?
  inconsistencies  per tool and rule: the annotator's labels plus the tool's
                   explicit annotations give the true inconsistencies (guide
                   v0.2 rules, lenient: R1/R2/R5 effects, fixed programs and
                   read-like POSTs do not count); compared with the detector's
                   lenient inconsistencies.
"unsure" labels are left out of the counts and listed.

The 40 are enriched for rare effects (10 per stratum), so precision and recall
here are per-stratum estimates, not population rates.

Usage: python eval_c_detector.py LABELS.xlsx [--show]
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_labeling_sample import RESULTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DROPPED_CASES = ("R1", "R2", "R5")  # bookkeeping, own cleanup, diagnostic log: no inconsistency (guide)
LENIENT_DROP = {"bookkeeping", "cleanup", "temp", "execute_fixed", "post_read_like", "log"}
RULE_FAMILY = {"readOnly": "readOnly", "nondestructive": "nondestructive", "closedworld": "closedworld"}


def record(repo, tool):
    for line in open(RESULTS / f"{repo.replace('/', '__')}.jsonl", encoding="utf-8"):
        t = json.loads(line)
        if (t["tool"] or "") == tool and t.get("entry") and t.get("annotations_kind") not in ("none", "unresolved"):
            return t
    raise SystemExit(f"no scan record for {repo} {tool}")


def detector_effects(t):
    """effect -> True/False as the detector sees it (lenient kinds dropped)"""
    eff = [e for e in t.get("effects", []) if e.get("kind", "plain") not in LENIENT_DROP]
    cats = {e["category"] for e in eff}
    return {"write": "write" in cats, "delete": "delete" in cats, "execute": "execute" in cats,
            "network": "network" in cats}


def human_effects(r):
    """effect -> True/False/None (None = unsure), lenient: special cases R1/R2/R5 dropped"""
    dropped = any(c in (r["special_case"] or "") for c in DROPPED_CASES)
    def yn(v):
        return None if v == "unsure" else (v == "yes" and not dropped)
    ex = r["executes"]
    net = r["network"]
    return {"write": yn(r["writes"]), "delete": yn(r["deletes"]),
            "execute": None if ex == "unsure" else ex == "command from input",
            "network": None if net == "unsure" else net in ("open target", "fixed host")}


def human_inconsistencies(r, ann):
    """set of rule families the labels make inconsistent, or None if an unsure label decides it"""
    h = human_effects(r)
    out, unsure = set(), False
    if ann["readOnlyHint"] == "true":
        vals = [h["write"], h["delete"], h["execute"]]
        if any(vals):
            out.add("readOnly")
        elif None in vals:
            unsure = True
    elif ann["destructiveHint"] == "false":
        harmful_write = h["write"] and r["write_mode"] in ("modifying", "overwrite")
        if h["delete"] or harmful_write:
            out.add("nondestructive")
        elif h["delete"] is None or (h["write"] is None):
            unsure = True
    if ann["openWorldHint"] == "false":
        if r["network"] == "open target":
            out.add("closedworld")
        elif r["network"] == "unsure":
            unsure = True
    return out, unsure


def detector_inconsistencies(t):
    return {RULE_FAMILY[v["rule"].split("_")[0]] for v in t.get("inconsistencies_lenient", [])}


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    return p, r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels")
    ap.add_argument("--show", action="store_true", help="list every disagreement")
    a = ap.parse_args()
    ws = openpyxl.load_workbook(a.labels).active
    rows = list(ws.iter_rows(values_only=True))
    labels = [dict(zip(rows[0], r)) for r in rows[1:] if r[0]]
    strata = {r["tool_id"]: r["stratum"] for r in csv.DictReader(open(ROOT / "labeling/d_labels_v1/d_eval_40_key.csv", encoding="utf-8"))}

    eff = Counter()
    eff_dis, inc_dis, unsure = [], [], []
    inc = Counter()
    for r in labels:
        if r["could_not_trace"] == "yes":
            unsure.append((r["id"], r["tool"], "could_not_trace"))
            continue
        t = record(r["repo"], r["tool"])
        d, h = detector_effects(t), human_effects(r)
        for e in ("write", "delete", "execute", "network"):
            if h[e] is None:
                unsure.append((r["id"], r["tool"], e))
                continue
            key = ("tp" if d[e] else "fn") if h[e] else ("fp" if d[e] else "tn")
            eff[e, key] += 1
            if key in ("fp", "fn"):
                eff_dis.append((r["id"], r["tool"], e, key, r["notes"]))
        hi, hu = human_inconsistencies(r, t["annotations"])
        di = detector_inconsistencies(t)
        if hu and not hi:
            unsure.append((r["id"], r["tool"], "inconsistency"))
            continue
        for fam in ("readOnly", "nondestructive", "closedworld"):
            key = ("tp" if fam in di else "fn") if fam in hi else ("fp" if fam in di else "tn")
            if key == "tn":
                continue
            inc[fam, key] += 1
            inc[key] += 1
            if key in ("fp", "fn"):
                inc_dis.append((r["id"], r["tool"], strata.get(r["id"]), fam, key, r["notes"]))

    print(f"tools: {len(labels)}; strata: {dict(Counter(strata.values()))}")
    print("\nEffects (detector lenient kinds vs labels; network = any host)")
    print(f"{'effect':9} {'tp':>3} {'fp':>3} {'fn':>3} {'tn':>3}  precision  recall")
    for e in ("write", "delete", "execute", "network"):
        tp, fp, fn, tn = (eff[e, k] for k in ("tp", "fp", "fn", "tn"))
        p, rc = prf(tp, fp, fn)
        print(f"{e:9} {tp:3} {fp:3} {fn:3} {tn:3}  {p:9.2f}  {rc:6.2f}")
    print("\nInconsistencies (explicit hints, lenient)")
    for fam in ("readOnly", "nondestructive", "closedworld"):
        tp, fp, fn = (inc[fam, k] for k in ("tp", "fp", "fn"))
        p, rc = prf(tp, fp, fn)
        print(f"  {fam:15} tp {tp} fp {fp} fn {fn}  precision {p:.2f} recall {rc:.2f}")
    p, rc = prf(inc["tp"], inc["fp"], inc["fn"])
    print(f"  {'all':15} tp {inc['tp']} fp {inc['fp']} fn {inc['fn']}  precision {p:.2f} recall {rc:.2f}")
    print(f"\nleft out (unsure / could not trace): {len(unsure)}")
    if a.show:
        print("\nEffect disagreements:")
        for x in eff_dis:
            print("  ", *x[:4], "|", (x[4] or "")[:110])
        print("\nInconsistency disagreements:")
        for x in inc_dis:
            print("  ", *x[:5], "|", (x[5] or "")[:110])
        print("\nLeft out:", unsure)


if __name__ == "__main__":
    main()
