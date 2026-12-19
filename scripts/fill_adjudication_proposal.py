"""Write model-proposed adjudications into a copy of adjudication_40.xlsx.

The proposals (C: one JSON array per batch; D: one JSON array) were made by
Claude under rules v0.4, from the pinned code (C) or the description only (D),
without the tools' annotations or detector output. They are proposals for the
two annotators to review, not human decisions: every row's reviewers_date says so.

Usage: python fill_adjudication_proposal.py C_OUT_DIR D_FINAL.json
Output: labeling/adjudication_v1/adjudication_40_proposed.xlsx
"""
import json
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "labeling/adjudication_v1/adjudication_40.xlsx"
OUT = ROOT / "labeling/adjudication_v1/adjudication_40_proposed.xlsx"
BY = "proposed by Claude (model), 2026-11-21; to review: Tasneem, Menna"
NOTES_KEYS = ["destination_source", "interaction_domain", "domain_boundary", "domain_evidence", "exception_operation_effect"]


def main():
    c_dir, d_file = Path(sys.argv[1]), Path(sys.argv[2])
    c = {x["id"]: x for p in sorted(c_dir.glob("c_out_*.json")) for x in json.load(open(p, encoding="utf-8"))}
    d = {x["n"]: x for x in json.load(open(d_file, encoding="utf-8"))}
    wb = openpyxl.load_workbook(SRC)

    ws = wb["C_code"]
    head = [x.value for x in ws[1]]
    col = {h: head.index(h) for h in head}
    missing = []
    for row in ws.iter_rows(min_row=2):
        p = c.get(row[col["id"]].value)
        if p is None:
            missing.append(row[col["id"]].value)
            continue
        for k in ("writes", "write_mode", "deletes", "executes", "network", "special_case", "could_not_trace"):
            row[col[k]].value = p[k] or None
        row[col["notes"]].value = "\n".join(f"{k}: {p[k]}" for k in NOTES_KEYS)
        row[col["guide_version_rules"]].value = "v0.4"
        for k in ("resource_and_level", "operation_evidence", "trace_gap", "unadjusted_effect",
                  "exception_and_affected_effect", "adjusted_effect", "final_or_unresolved", "reason"):
            row[col[k]].value = p[k] or None
        row[col["reviewers_date"]].value = BY
    if missing:
        raise SystemExit(f"no C proposal for {missing}")

    ws = wb["D_description"]
    head = [x.value for x in ws[1]]
    col = {h: head.index(h) for h in head}
    for row in ws.iter_rows(min_row=2):
        p = d[row[col["n"]].value]
        for k in ("polarity", "scope", "actor", "condition", "mode", "world", "evidence", "needs_review", "notes"):
            row[col[k]].value = p[k] or None
        row[col["guide_version_rules"]].value = p["rules"]
        row[col["interpretation"]].value = p["interpretation"]
        row[col["final_or_unresolved"]].value = p["status"]
        row[col["reason"]].value = p["reason"]
        row[col["reviewers_date"]].value = BY
    wb.save(OUT)
    print(f"C: {len(c)} tools, D: {len(d)} rows -> {OUT}")


if __name__ == "__main__":
    main()
