"""Adjudication workbook for the 40 evaluation tools: every disagreement between
Tasneem and Menna, side by side, with empty columns for the agreed value.

Sheets:
  C_code         one row per tool x column where the C labels differ; tools whose
                 inconsistency decision differs come first (they change RQ1)
  D_description  one row per tool x effect where a D binary question differs
                 (compare_d_labels.py), with both annotators' claims in full
  rules          the rule questions behind most disagreements, to settle first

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

RULES = [
    ("C1", "network", "A host read from config / env (backend URL, Supabase, GitLab URL): open target or fixed host?",
     "Guide: open = the target comes from the tool's input or is arbitrary. Proposed: config/env = fixed host (the agent cannot choose it)."),
    ("C2", "special_case", "R1/R2/R5 written once per row: which effect does it cover?",
     "Proposed: name the effect in the cell or notes (e.g. 'R2 cleanup: delete of dist/'); other effects of the tool still count."),
    ("C3", "writes", "Does a DB delete also count as a modifying write? Does a first-call schema setup (ensureSchema) count?",
     "Proposed: delete only (like D rule W1); schema / table setup the tool owns = R1 bookkeeping."),
    ("C4", "could_not_trace", "An external CLI or tmux/process call: could_not_trace = yes?",
     "Proposed: no if the call itself is visible; judge the CLI by its documented action and say so in notes; yes only when the code is missing."),
    ("D1", "polarity", "An explicit verb ('Scrapes', 'Update a remote ...', 'runs under the interpreter'): affirmed or uncertain?",
     "Rule N2: an explicit call / fetch = affirmed. Proposed: an explicit action verb on the effect = affirmed."),
    ("D2", "condition", "'Supporting files are preserved': a conditional denial or a scoped denial?",
     "Rule CD is for conditions in time or state; a part of the resource is a scope. Proposed: scope (+ notes), no condition."),
    ("D3", "actor", "'close them manually', 'then call analyze_document': separate claims with actor user / other_tool?",
     "Rules A1/A2: yes, a separate claim; it does not count as affirmed by the tool."),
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


def c_sheet(wb):
    T, M = load_c(C_DIR / "c_eval_40_tasneem_done.xlsx"), load_c(C_DIR / "c_eval_40_menna_done.xlsx")
    rows = []
    for i in T:
        t = record(T[i]["repo"], T[i]["tool"])
        ht, ut = human_inconsistencies(T[i], t["annotations"])
        hm, um = human_inconsistencies(M[i], t["annotations"])
        decision_differs = (ht, ut) != (hm, um)
        hints = ", ".join(f"{k}={v}" for k, v in t["annotations"].items() if v in ("true", "false"))
        for col in C_COLUMNS + ["special_case"]:
            a, b = T[i][col] or "", M[i][col] or ""
            if a != b:
                rows.append((not decision_differs, i, T[i], col, a, b, decision_differs, hints,
                             sorted(ht) or ("unsure" if ut else "none"), sorted(hm) or ("unsure" if um else "none"),
                             M[i]["notes"]))
    rows.sort(key=lambda r: (r[0], int(r[1].split(":")[1]), r[3]))

    ws = wb.active
    ws.title = "C_code"
    ws.append(["n", "id", "tool", "definition", "handler", "column", "tasneem", "menna", "final", "reason",
               "changes_RQ1", "explicit_hints", "inconsistency_tasneem", "inconsistency_menna",
               "notes_tasneem", "notes_menna"])
    for n, (_, i, r, col, a, b, dd, hints, it, im, nm) in enumerate(rows, 1):
        ws.append([n, i, r["tool"], r["definition"], r["handler"], col, a, b, "", "", "yes" if dd else "no", hints,
                   ", ".join(it) if isinstance(it, list) else it, ", ".join(im) if isinstance(im, list) else im,
                   r["notes"], nm])
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in ws[ws.max_row][8:10]:
            c.fill = FINAL
        if dd:
            ws.cell(ws.max_row, 11).fill = FLAG
    style_header(ws, dict(zip("ABCDEFGHIJKLMNOP", (4, 15, 22, 30, 30, 14, 14, 14, 14, 30, 10, 26, 16, 16, 45, 45))))
    # one dropdown per row, from that column's vocabulary
    vocab = dict(LABELS)
    for rr in range(2, ws.max_row + 1):
        opts = vocab[ws.cell(rr, 6).value]
        dv = DataValidation(type="list", formula1='"' + ",".join(o for o in opts if o) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"I{rr}")
    return len(rows), len({r[1] for r in rows}), sum(1 for r in {(x[1], x[6]) for x in rows} if r[1])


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
    ws.append(["id", "about", "question", "proposal", "decision"])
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
    print(f"C: {nc} disagreements in {tools} tools ({decisive} change the inconsistency decision)")
    print(f"D: {nd} tool x effect disagreements")
    print(f"-> {path}")


if __name__ == "__main__":
    main()
