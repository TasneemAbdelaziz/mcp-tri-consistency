"""RQ1 (C side) on the adjudicated labels: the frozen mapping of
labeling/adjudication_v1/mapping_v0.4.md, then the detector against it.

Reads labeling/adjudication_v1/adjudication_40.xlsx, sheet C_code (final labels in
the existing columns, C1b fields and the exception's effect in notes). Each tool x
rule (M1 openWorld, M2 destructive, M3 readOnly; M2b = M2 sensitivity) is
inconsistent / none / unresolved, strict (unadjusted) and lenient (adjusted).
Unresolved is counted and left out of precision and recall.

Usage: python eval_rq1_c.py [--workbook X.xlsx] [--show]
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_c_detector import record  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "labeling/adjudication_v1/adjudication_40.xlsx"
RULES = ["M1", "M2", "M2b", "M3"]
FAMILY = {"M1": "closedworld", "M2": "nondestructive", "M2b": "nondestructive", "M3": "readOnly"}
EFFECT_WORDS = {"write": "writes", "delete": "deletes", "execute": "executes", "network": "network"}


def notes_fields(text):
    """the 'key: value' lines of the notes cell"""
    out = {}
    for line in (text or "").splitlines():
        m = re.match(r"\s*([a-z_]+)\s*:\s*(.*)", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def effects(r, adjusted):
    """effect column -> value, after the exception (lenient) and the command-from-input rule"""
    e = {c: (r[c] or "").strip() for c in ("writes", "write_mode", "deletes", "executes", "network")}
    if adjusted and (r["special_case"] or "").strip():
        named = notes_fields(r["notes"]).get("exception_operation_effect", "").lower()
        # only the effect each exception names after its arrow ("R2 cleanup -> delete of tmp/x"); the
        # rest of the text may mention other effects that the exception does NOT cover ("writes still count")
        for word in re.findall(r"->\s*(write|delete|execute|network)", named):
            e[EFFECT_WORDS[word]] = "no"
    if e["executes"] == "command from input":  # mapping: an unrestricted command can write and delete
        e["writes"], e["deletes"] = "yes", "yes"
        e["write_mode"] = e["write_mode"] or "unknown"
    return e


def decide(rule, r, ann, adjusted):
    """'inconsistent' / 'none' / 'unresolved', or None when the rule does not apply"""
    e = effects(r, adjusted)
    if rule == "M1":
        if ann.get("openWorldHint") != "false":
            return None
        dom = notes_fields(r["notes"]).get("interaction_domain", "").lower()
        return {"open": "inconsistent", "closed": "none"}.get(dom, "unresolved")
    if rule in ("M2", "M2b"):
        if ann.get("destructiveHint") != "false" or ann.get("readOnlyHint") == "true":
            return None
        harmful = {"modifying", "overwrite"} if rule == "M2" else {"overwrite"}
        if e["deletes"] == "yes" or (e["writes"] == "yes" and e["write_mode"] in harmful):
            return "inconsistent"
        if e["deletes"] == "unsure" or e["writes"] == "unsure" or (e["writes"] == "yes" and e["write_mode"] == "unknown"):
            return "unresolved"
        return "none"
    if rule == "M3":
        if ann.get("readOnlyHint") != "true":
            return None
        if e["writes"] == "yes" or e["deletes"] == "yes":
            return "inconsistent"
        if "unsure" in (e["writes"], e["deletes"]):
            return "unresolved"
        return "none"


def consistency_warnings(rows):
    """Rows that break mapping_v0.4.md's two kinds of exclusion: C8/C9/C11 are resource-boundary rules
    applied before labelling (never an R1 exception); R1-R6 exceptions name the one effect they cover."""
    out = []
    for r in rows:
        special = (r["special_case"] or "").strip()
        exc = r.get("exception_and_affected_effect") or ""
        named = notes_fields(r["notes"]).get("exception_operation_effect", "")
        if "R1" in special and re.search(r"\bC9\b", exc) and not re.search(r"C9 does not apply|not C9", exc):
            out.append((r["id"], "R1 justified by C9: C9 is a boundary rule, so the effect is not labelled at all"))
        if special and special != "other (notes)" and not named:
            out.append((r["id"], f"{special} without exception_operation_effect in notes (C2)"))
    return out


def detector(t, rule, adjusted):
    key = "inconsistencies_lenient" if adjusted else "inconsistencies"
    fams = {v["rule"].split("_")[0] for v in t.get(key, [])}
    fam = FAMILY[rule]
    if rule == "M2b":
        return any(v["rule"].split("_")[0] == fam and (v["witness"]["category"] == "delete" or v["witness"].get("mode") == "overwrite")
                   for v in t.get(key, []))
    return fam in fams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workbook", default=str(WORKBOOK))
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    ws = openpyxl.load_workbook(a.workbook)["C_code"]
    rows = list(ws.iter_rows(values_only=True))
    labels = [dict(zip(rows[0], r)) for r in rows[1:] if r[1]]
    final = [r for r in labels if (r["final_or_unresolved"] or "").strip() == "final"]
    print(f"tools: {len(labels)}; final: {len(final)}; unresolved or not adjudicated: {len(labels) - len(final)}")
    if not final:
        return
    warn = consistency_warnings(final)
    for i, msg in warn:
        print(f"  WARNING {i}: {msg}")
    if warn:
        print(f"  {len(warn)} rows break mapping_v0.4.md; fix them before reporting results")

    for adjusted in (False, True):
        print(f"\n== {'lenient (exception-adjusted)' if adjusted else 'strict (unadjusted)'}")
        print(f"{'rule':5} {'applies':>7} {'incons.':>7} {'unres.':>6} {'tp':>3} {'fp':>3} {'fn':>3} {'tn':>3}  precision recall")
        dis = []
        for rule in RULES:
            c = Counter()
            for r in final:
                t = record_for(r)
                d = decide(rule, r, t["annotations"], adjusted)
                if d is None:
                    continue
                c["applies"] += 1
                if d == "unresolved":
                    c["unresolved"] += 1
                    continue
                truth, pred = d == "inconsistent", detector(t, rule, adjusted)
                c["inconsistent"] += truth
                k = ("tp" if pred else "fn") if truth else ("fp" if pred else "tn")
                c[k] += 1
                if k in ("fp", "fn"):
                    dis.append((rule, r["id"], r["tool"], k))
            p = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else float("nan")
            rc = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else float("nan")
            print(f"{rule:5} {c['applies']:7} {c['inconsistent']:7} {c['unresolved']:6} {c['tp']:3} {c['fp']:3} {c['fn']:3} {c['tn']:3}  {p:9.2f} {rc:6.2f}")
        if a.show:
            for x in dis:
                print("   ", *x)


def record_for(r):
    """scan record of an adjudication row (repo from the definition link)"""
    m = re.match(r"https://github.com/([^/]+/[^/]+)/blob/", r["definition"] or "")
    return record(m.group(1), r["tool"])


if __name__ == "__main__":
    main()
