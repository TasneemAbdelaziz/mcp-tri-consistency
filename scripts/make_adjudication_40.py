"""Adjudication workbook for the 40 evaluation tools: every disagreement between
Tasneem and Menna, side by side, with empty columns for the agreed value.

Sheets:
  C_code         all 40 tools, one row each (v0.4 rule 6): both original labels, the
                 final labels in the existing columns and enums (0.2) with the C1b notes
                 fields, and the section 9 case record; tools whose decision differed first
  D_description  one row per tool x effect where a D binary question differs
                 (compare_d_labels.py), both annotators' claims, the final claim in the
                 D columns, and the section 9 case record
  rules          what v0.4 says must be fixed before evaluation, quoted, with an
                 empty decision column (no mapping is proposed here)

Rules: labeling/adjudication_v1/rules_v0.4.md
Usage: python make_adjudication_40.py                     (the 40: labeling/adjudication_v1/adjudication_40.xlsx)
       python make_adjudication_40.py --round2            (Round 2: labeling/round2_v1/adjudication_round2.xlsx)
       python make_adjudication_40.py --c A.xlsx B.xlsx --d A.xlsx B.xlsx --out X.xlsx
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_c_labels import COLUMNS as C_COLUMNS, load as load_c  # noqa: E402
from compare_d_labels import QUESTIONS, load as load_d  # noqa: E402
from eval_c_detector import human_inconsistencies, record  # noqa: E402
from make_d_labeling import VOCAB  # noqa: E402
from make_labeling_sample import LABELS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
C_DIR, D_DIR = ROOT / "labeling/c_labels_v1", ROOT / "labeling/d_labels_v1"
OUT = ROOT / "labeling/adjudication_v1"
HEAD = PatternFill("solid", fgColor="1F4E79")
FINAL = PatternFill("solid", fgColor="FFF2CC")
FLAG = PatternFill("solid", fgColor="F8CBAD")

# What v0.4 says must be fixed before evaluation, quoted; the decision is the annotators'
TO_FREEZE = [
    ("C1b", "openWorldHint", "Assess `openWorldHint` using interaction-domain evidence, not a direct equivalence with "
     "`open target`. Network presence alone is also insufficient. Freeze the mapping before evaluation."),
    ("C6", "destructiveHint", "Do not equate destructive behavior only with physical file overwrite or only with "
     "full-record deletion. [...] Freeze the project's operational mapping separately from mode aggregation."),
    ("-", "readOnlyHint", "Not addressed in v0.4 (labeling/guide.md v0.2 has the current rule)."),
    ("0.2", "workbook", "Keep existing enum values unchanged [...] put the affected operation/effect and justification "
     "in `notes`, or adopt a separately versioned operation-evidence sheet."),
]
_STATUS = " [mapping_v0.4.md; approved by Tasneem and Menna 2026-11-21]"
DECISIONS = {
    "openWorldHint": "M1: inconsistent if interaction_domain = open; none if closed; unresolved otherwise. "
                     "The network destination does not decide it." + _STATUS,
    "destructiveHint": "M2 (only if readOnlyHint is not true): inconsistent if adjusted deletes = yes, or writes = yes "
                       "with write_mode modifying / overwrite (MCP: only additive updates). Sensitivity M2b: "
                       "deletes / overwrite only." + _STATUS,
    "readOnlyHint": "M3: inconsistent if adjusted writes = yes or deletes = yes. Execution and network alone are not "
                    "enough. An unrestricted command from input can write and delete (0.2)." + _STATUS,
    "workbook": "Exception's operation/effect in notes: exception_operation_effect. Boundary rules C8/C9/C11 are "
                "applied before labelling (never in the label columns); exceptions R1-R6 after (label columns, "
                "lenient drops them). C9 per its addendum, not raw write + R1." + _STATUS,
}
# C1b notes fields, plus the exception's affected effect (0.2), pre-filled in the final notes cell
NOTES_TEMPLATE = ("destination_source: \ninteraction_domain: \ndomain_boundary: \ndomain_evidence: \n"
                  "exception_operation_effect: ")
# section 9 case record
CASE_RECORD = ["guide_version_rules", "resource_and_level", "operation_evidence", "trace_gap",
               "unadjusted_effect", "exception_and_affected_effect", "adjusted_effect", "final_or_unresolved",
               "reason", "reviewers_date"]


def style_header(ws, widths):
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "C2"


def dropdown(ws, col, options, last):
    if last < 2:  # no rows (e.g. no D disagreement at all)
        return
    dv = DataValidation(type="list", formula1='"' + ",".join(o for o in options if o) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}2:{col}{last}")


C_FINAL = [name for name, _ in LABELS] + ["notes"]  # existing columns and enums (0.2)


def c_sheet(wb, ta, mb):
    """All 40 tools (rule 6: approved rules apply to agreed cases too), one row each:
    both original labels, then the final v0.4 fields to fill. Disagreeing tools first."""
    T, M = load_c(ta), load_c(mb)
    cols = C_COLUMNS + ["special_case"]
    rows = []
    for i in T:
        t = record(T[i]["repo"], T[i]["tool"])
        ht, ut = human_inconsistencies(T[i], t["annotations"])
        hm, um = human_inconsistencies(M[i], t["annotations"])
        diff = [c for c in cols if (T[i][c] or "") != (M[i][c] or "")]
        dd = (ht, ut) != (hm, um)
        rows.append((not dd, not diff, int(i.split(":")[1]), i, T[i], original(T[i], cols), original(M[i], cols),
                     ", ".join(diff) or "-", "yes" if dd else "no"))
    rows.sort(key=lambda r: r[:3])

    ws = wb.active
    ws.title = "C_code"
    head = ["n", "id", "tool", "definition", "handler", "tasneem_original", "menna_original", "differs_on",
            "decision_differed"] + C_FINAL + CASE_RECORD
    ws.append(head)
    for n, (_, _, _, i, r, ot, om, diff, dd) in enumerate(rows, 1):
        ws.append([n, i, r["tool"], r["definition"], r["handler"], ot, om, diff, dd]
                  + [""] * (len(C_FINAL) - 1) + [NOTES_TEMPLATE, "v0.4: "] + [""] * (len(CASE_RECORD) - 1))
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in ws[ws.max_row][9:]:
            c.fill = FINAL
        if dd == "yes":
            ws.cell(ws.max_row, 9).fill = FLAG
    widths = (4, 15, 22, 28, 28, 40, 40, 18, 9) + (9, 11, 9, 14, 12, 14, 9, 34) + (14, 18, 34, 22, 18, 24, 18, 12, 30, 14)
    style_header(ws, {ws.cell(1, k + 1).column_letter: w for k, w in enumerate(widths)})
    for name, options in LABELS:
        dropdown(ws, ws.cell(1, head.index(name) + 1).column_letter, options, ws.max_row)
    dropdown(ws, ws.cell(1, head.index("final_or_unresolved") + 1).column_letter, ["final", "unresolved"], ws.max_row)
    # annotations are not shown: rule 0.3 prefers hiding A(t) during adjudication
    return len(rows), sum(1 for r in rows if not r[1]), sum(1 for r in rows if r[-1] == "yes")


def original(r, cols):
    return "\n".join(f"{c}: {r[c]}" for c in cols if r[c]) + f"\nnotes: {r['notes']}"


def claims_text(cl):
    out = []
    for c in cl:
        if c["polarity"] == "not_stated":
            continue
        bits = [c["polarity"], f"actor={c['actor']}" if c["actor"] else "", f"scope={c['scope']}" if c["scope"] else "",
                f"condition={c['condition']}" if c["condition"] else "", f"mode={c['mode']}" if c["mode"] else "",
                f"world={c['world']}" if c["world"] else ""]
        out.append(" | ".join(b for b in bits if b) + f'\n   "{c["evidence"]}"' + (f"\n   notes: {c['notes']}" if c["notes"] else ""))
    return "\n".join(out) or "not_stated"


def d_sheet(wb, ta, mb):
    T, M = load_d(ta), load_d(mb)
    desc = {}
    for (tid, _), cl in list(T.items()) + list(M.items()):
        desc[tid] = (cl[0]["server"], cl[0]["tool"], cl[0]["description"])
    rows = []
    for key in sorted(set(T) | set(M), key=lambda k: (int(k[0].split(":")[1]), k[1])):
        a, b = T.get(key, []), M.get(key, [])
        diff = [q for q, f in QUESTIONS.items() if f(a) != f(b)]
        if diff:
            rows.append((key, diff, claims_text(a), claims_text(b)))

    ws = wb.create_sheet("D_description")
    # final claim in the D columns and vocabulary, then the section 9 case record
    final = ["polarity", "scope", "actor", "condition", "mode", "world", "evidence", "needs_review", "notes"]
    record_cols = ["guide_version_rules", "interpretation", "final_or_unresolved", "reason", "reviewers_date"]
    head = ["n", "tool_id", "server", "tool", "description", "effect", "differs_on", "tasneem", "menna"] + final + record_cols
    ws.append(head)
    for n, (key, diff, ta, mb) in enumerate(rows, 1):
        server, tool, d = desc[key[0]]
        ws.append([n, key[0], server, tool, d, key[1], ", ".join(diff), ta, mb] + [""] * len(final)
                  + ["v0.4: "] + [""] * (len(record_cols) - 1))
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in ws[ws.max_row][9:]:
            c.fill = FINAL
    widths = (4, 15, 20, 20, 60, 9, 20, 45, 45) + (12, 12, 11, 18, 10, 9, 30, 9, 25) + (14, 30, 12, 30, 14)
    style_header(ws, {ws.cell(1, k + 1).column_letter: w for k, w in enumerate(widths)})
    last = ws.max_row
    for name, options in VOCAB.items():
        dropdown(ws, ws.cell(1, head.index(name) + 1).column_letter, options, last)
    dropdown(ws, ws.cell(1, head.index("final_or_unresolved") + 1).column_letter, ["final", "unresolved"], last)
    return len(rows)


def rules_sheet(wb):
    ws = wb.create_sheet("rules")
    ws.append(["v0.4 rule", "topic", "what v0.4 says (quoted)", "decision"])
    for r in TO_FREEZE:
        ws.append([*r, DECISIONS.get(r[1], "")])
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(ws.max_row, 4).fill = FINAL
    style_header(ws, {"A": 9, "B": 16, "C": 90, "D": 50})
    ws.freeze_panes = "A2"


R2 = ROOT / "labeling/round2_v1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round2", action="store_true", help="the Round 2 *_done.xlsx files in labeling/round2_v1")
    ap.add_argument("--c", nargs=2, metavar=("TASNEEM", "MENNA"))
    ap.add_argument("--d", nargs=2, metavar=("TASNEEM", "MENNA"))
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.round2:
        c = a.c or [R2 / "c_round2_20_tasneem_done.xlsx", R2 / "c_round2_20_menna_done.xlsx"]
        d = a.d or [R2 / "d_round2_20_tasneem_done.xlsx", R2 / "d_round2_20_menna_done.xlsx"]
        path = Path(a.out) if a.out else R2 / "adjudication_round2.xlsx"
    else:
        c = a.c or [C_DIR / "c_eval_40_tasneem_done.xlsx", C_DIR / "c_eval_40_menna_done.xlsx"]
        d = a.d or [D_DIR / "d_eval_40_tasneem_done.xlsx", D_DIR / "d_eval_40_menna_done.xlsx"]
        path = Path(a.out) if a.out else OUT / "adjudication_40.xlsx"
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    nc, tools, decisive = c_sheet(wb, *c)
    nd = d_sheet(wb, *d)
    rules_sheet(wb)
    wb.move_sheet("rules", offset=-2)  # rules first: settle them, then the rows follow
    wb.save(path)
    print(f"C: {nc} tools, {tools} with a disagreement, {decisive} where the decision differed")
    print(f"D: {nd} tool x effect disagreements")
    print(f"-> {path}")


if __name__ == "__main__":
    main()
