"""Adjudication workbook for the 40 evaluation tools: every disagreement between
Tasneem and Menna, side by side, with empty columns for the agreed value.

Sheets:
  C_code         all 40 tools, one row each (rules v0.4, rule 6): both original labels
                 and the v0.4 fields to fill; tools whose decision differed come first
  D_description  one row per tool x effect where a D binary question differs
                 (compare_d_labels.py), with both annotators' claims in full
  rules          the label -> inconsistency mappings v0.4 leaves to freeze (C1b, C6)

Rules: labeling/adjudication_v1/rules_v0.4.md
Usage: python make_adjudication_40.py
Output: labeling/adjudication_v1/adjudication_40.xlsx
"""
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

RULES = [  # v0.4 leaves these mappings to be frozen before evaluation (C1b, C6); proposals to approve
    ("M1", "readOnlyHint=true", "Inconsistent when the exception-adjusted labels have writes = yes, deletes = yes, or executes = command from input (runtime state included, C7).",
     "Unchanged from guide v0.2, on the v0.4 resource boundary."),
    ("M2", "destructiveHint=false", "Checked only if readOnlyHint is not true. Inconsistent when the adjusted labels have deletes = yes, or writes = yes with write_mode modifying / overwrite.",
     "MCP: false = only additive updates. Modifying pre-existing state is not additive (C6 destructive mapping)."),
    ("M3", "openWorldHint=false", "Inconsistent when interaction_domain = open. unresolved goes to review. The network column (destination) is not used for this rule.",
     "C1b: assess openWorldHint from the interaction domain, not from open target."),
    ("M4", "unsure / unresolved", "A label that leaves the decision open is reported separately (not counted as consistent or inconsistent).",
     "Rule 0.7 / 0.8."),
    ("M5", "exceptions", "The adjusted view drops only the effect named in exception_effect; strict view = unadjusted labels.",
     "C2 / 0.1."),
]


def style_header(ws, widths):
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "C2"


def dropdown(ws, col, options, last):
    dv = DataValidation(type="list", formula1='"' + ",".join(o for o in options if o) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}2:{col}{last}")


C_FINAL = ["writes", "write_mode", "deletes", "executes", "network", "destination_source", "interaction_domain",
           "exception", "exception_effect", "could_not_trace", "evidence", "reason", "status"]
C_VOCAB = dict(LABELS) | {
    "destination_source": ["hardcoded", "deployer_config", "tool_input", "fetched_data", "mixed", "unresolved"],
    "interaction_domain": ["open", "closed", "unresolved"],
    "exception": dict(LABELS)["special_case"],
    "exception_effect": ["write", "delete", "execute", "network"],
    "status": ["final", "unresolved"],
}


def c_sheet(wb):
    """All 40 tools (rule 6: approved rules apply to agreed cases too), one row each:
    both original labels, then the final v0.4 fields to fill. Disagreeing tools first."""
    T, M = load_c(C_DIR / "c_eval_40_tasneem_done.xlsx"), load_c(C_DIR / "c_eval_40_menna_done.xlsx")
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
            "decision_differed"] + C_FINAL
    ws.append(head)
    for n, (_, _, _, i, r, ot, om, diff, dd) in enumerate(rows, 1):
        ws.append([n, i, r["tool"], r["definition"], r["handler"], ot, om, diff, dd] + [""] * len(C_FINAL))
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in ws[ws.max_row][9:]:
            c.fill = FINAL
        if dd == "yes":
            ws.cell(ws.max_row, 9).fill = FLAG
    widths = (4, 15, 22, 28, 28, 40, 40, 18, 9) + (9, 11, 9, 14, 12, 14, 12, 14, 10, 9, 35, 35, 10)
    style_header(ws, {ws.cell(1, k + 1).column_letter: w for k, w in enumerate(widths)})
    for name in C_FINAL:
        if name in C_VOCAB:
            dropdown(ws, ws.cell(1, head.index(name) + 1).column_letter, C_VOCAB[name], ws.max_row)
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


def d_sheet(wb):
    T, M = load_d(D_DIR / "d_eval_40_tasneem_done.xlsx"), load_d(D_DIR / "d_eval_40_menna_done.xlsx")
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
    ws.append(["n", "tool_id", "server", "tool", "description", "effect", "differs_on", "tasneem", "menna",
               "final_polarity", "final_actor", "final_scope", "final_condition", "final_evidence", "reason"])
    for n, (key, diff, ta, mb) in enumerate(rows, 1):
        server, tool, d = desc[key[0]]
        ws.append([n, key[0], server, tool, d, key[1], ", ".join(diff), ta, mb, "", "", "", "", "", ""])
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in ws[ws.max_row][9:15]:
            c.fill = FINAL
    style_header(ws, dict(zip("ABCDEFGHIJKLMNO", (4, 15, 20, 20, 60, 9, 20, 45, 45, 12, 11, 12, 18, 30, 30))))
    last = ws.max_row
    dropdown(ws, "J", VOCAB["polarity"], last)
    dropdown(ws, "K", VOCAB["actor"], last)
    dropdown(ws, "L", VOCAB["scope"], last)
    return len(rows)


def rules_sheet(wb):
    ws = wb.create_sheet("rules")
    ws.append(["id", "hint / topic", "proposed mapping (labels -> inconsistency)", "basis", "decision"])
    for r in RULES:
        ws.append([*r, ""])
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(ws.max_row, 5).fill = FINAL
    style_header(ws, {"A": 5, "B": 14, "C": 60, "D": 70, "E": 40})
    ws.freeze_panes = "A2"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    nc, tools, decisive = c_sheet(wb)
    nd = d_sheet(wb)
    rules_sheet(wb)
    wb.move_sheet("rules", offset=-2)  # rules first: settle them, then the rows follow
    path = OUT / "adjudication_40.xlsx"
    wb.save(path)
    print(f"C: {nc} tools, {tools} with a disagreement, {decisive} where the decision differed")
    print(f"D: {nd} tool x effect disagreements")
    print(f"-> {path}")


if __name__ == "__main__":
    main()
