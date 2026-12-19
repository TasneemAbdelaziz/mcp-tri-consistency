"""Agreement between two C(t) label files (labeling/c_labels_v1 sheets).

Per column: raw agreement, Cohen's kappa and PABAK (kappa is unstable for rare
values; PABAK = 2 * agreement - 1 for the yes/no view). Then the decision the
labels feed: the inconsistency families per tool (eval_c_detector rules), and
the disagreeing tools.

Usage: python compare_c_labels.py A.xlsx B.xlsx [--show]
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_c_detector import human_inconsistencies, record  # noqa: E402
from eval_rq1_c import decide  # noqa: E402

COLUMNS = ["writes", "write_mode", "deletes", "executes", "network", "could_not_trace"]
# the yes/no view of each column, for PABAK
BINARY = {"writes": lambda v: v == "yes", "deletes": lambda v: v == "yes",
          "executes": lambda v: v not in ("no", None), "network": lambda v: v not in ("no", None),
          "could_not_trace": lambda v: v == "yes"}


def load(path):
    rows = list(openpyxl.load_workbook(path).active.iter_rows(values_only=True))
    return {r[0]: dict(zip(rows[0], r)) for r in rows[1:] if r[0]}


def kappa(pairs):
    n = len(pairs)
    if not n:
        return float("nan"), float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()
    A, B = load(args.a), load(args.b)
    ids = [i for i in A if i in B]
    print(f"{len(ids)} tools ({Path(args.a).name} vs {Path(args.b).name})\n")
    print(f"{'column':16} {'agree':>6} {'kappa':>6} {'yes/no kappa':>13} {'PABAK':>6}")
    for c in COLUMNS:
        pairs = [(A[i][c] or "", B[i][c] or "") for i in ids]
        if c == "write_mode":  # only where both say writes = yes
            pairs = [(A[i][c] or "", B[i][c] or "") for i in ids if A[i]["writes"] == B[i]["writes"] == "yes"]
        po, k = kappa(pairs)
        line = f"{c:16} {po:6.2f} {k:6.2f}"
        if c in BINARY:
            f = BINARY[c]
            bpo, bk = kappa([(f(a), f(b)) for a, b in pairs])
            line += f" {bk:13.2f} {2 * bpo - 1:6.2f}"
        print(line + (f"   (n={len(pairs)})" if c == "write_mode" else ""))

    print("\nInconsistency families per tool (from labels + the tool's explicit annotations)")
    agree, dis = 0, []
    for i in ids:
        t = record(A[i]["repo"], A[i]["tool"])
        ha, ua = human_inconsistencies(A[i], t["annotations"])
        hb, ub = human_inconsistencies(B[i], t["annotations"])
        if ha == hb and ua == ub:
            agree += 1
        else:
            dis.append((i, A[i]["tool"], sorted(ha) or ("unsure" if ua else "-"), sorted(hb) or ("unsure" if ub else "-")))
    print(f"  same decision: {agree}/{len(ids)}")
    for d in dis:
        print("  ", d[0], d[1], "A:", d[2], "B:", d[3])

    # the frozen mapping (mapping_v0.4.md), lenient: one decision per tool x applicable rule
    print("\nDecisions under mapping_v0.4 (lenient; inconsistent / none / unresolved)")
    for rule in ("M1", "M2", "M3"):
        pairs = []
        for i in ids:
            ann = record(A[i]["repo"], A[i]["tool"])["annotations"]
            da, db = decide(rule, A[i], ann, True), decide(rule, B[i], ann, True)
            if da is not None:
                pairs.append((da, db))
        if not pairs:
            print(f"  {rule}: no tool with this hint")
            continue
        po, k = kappa(pairs)
        print(f"  {rule}: n={len(pairs)} agreement {po:.2f} kappa {k:.2f}   "
              f"A {dict(Counter(a for a, _ in pairs))}  B {dict(Counter(b for _, b in pairs))}")
    if args.show:
        print("\nColumn disagreements:")
        for i in ids:
            diff = [c for c in COLUMNS + ["special_case"] if (A[i][c] or "") != (B[i][c] or "")]
            if diff:
                print(f"  {i} {A[i]['tool']}: " + "; ".join(f"{c} {A[i][c]} / {B[i][c]}" for c in diff))


if __name__ == "__main__":
    main()
