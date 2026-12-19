"""Excel version of the reference review sheet (reads reference_review_sheet.csv)."""
import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

R = Path(__file__).resolve().parents[2] / "data/results/remote_poc"
rows = list(csv.DictReader(open(R / "reference_review_sheet.csv", encoding="utf-8-sig")))
F, B = "Arial", Font(name="Arial", bold=True)
HEAD = PatternFill("solid", fgColor="D9E1F2")
YEL = PatternFill("solid", fgColor="FFFF00")
FLAG = PatternFill("solid", fgColor="FCE4D6")
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
LABELS = "read,write_additive,write_non_additive,delete,execute,network_only,no reference"
COLS = [("op_id", 8), ("repo", 22), ("call", 45), ("draft_label", 18), ("provenance", 22), ("evidence_kind", 22),
        ("endpoint", 30), ("source", 40), ("quote", 60), ("note", 40), ("check_first", 40),
        ("author_confirm (Y/N)", 12), ("author_label_if_N", 18), ("author_initials", 10), ("author_comment", 30)]
SHEETS = {"A development": "Development (A)", "B holdout": "Holdout (B)"}

wb = Workbook()
rm = wb.active
rm.title = "Read me"
for name_part, title in SHEETS.items():
    ws = wb.create_sheet(title)
    for j, (c, w) in enumerate(COLS, 1):
        cell = ws.cell(1, j, c)
        cell.font, cell.fill, cell.border = B, (YEL if c.startswith("author") else HEAD), BOX
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[cell.column_letter].width = w
    sub = [r for r in rows if r["part"] == name_part]
    for i, r in enumerate(sub, 2):
        for j, (c, _) in enumerate(COLS, 1):
            cell = ws.cell(i, j, r.get(c, ""))
            cell.font, cell.border = Font(name=F, bold=(c == "draft_label")), BOX
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if c.startswith("author"):
                cell.fill = YEL
            elif c == "check_first" and r.get(c):
                cell.fill = FLAG
    n = len(sub) + 1
    dv1 = DataValidation(type="list", formula1='"Y,N"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1=f'"{LABELS}"', allow_blank=True)
    ws.add_data_validation(dv1)
    ws.add_data_validation(dv2)
    dv1.add(f"L2:L{n}")
    dv2.add(f"M2:M{n}")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:O{n}"

text = [
    ("Reference review sheet: remote-effect PoC", B),
    ("Every draft label is a Claude transcription of the quote next to it. None is ground truth.", None),
    ("Please confirm or correct each label before any holdout inference or scoring.", None),
    ("Evidence never comes from MCP tool descriptions or annotations.", None),
    ("", None),
    ("What to fill in (yellow columns, on both data sheets):", B),
    ("author_confirm (Y/N): Y if the quote supports the draft label; N otherwise.", None),
    ("author_label_if_N: the correct label (dropdown), or 'no reference' if the quote does not support any label.", None),
    ("author_initials: your initials. author_comment: optional.", None),
    ("Orange cells in check_first: rows to check first (wording not verified, weak link, or unclear label).", None),
    ("", None),
    ("Example (format only): author_confirm = N, author_label_if_N = write_additive, author_initials = MS, "
     "author_comment = message persists in the channel", None),
    ("", None),
    ("Labels: read, write_additive, write_non_additive, delete, execute, network_only, no reference.", None),
    ("Provenance classes: documentation/implementation-supported (quote exists, unconfirmed); "
     "author-confirmed (after your check); unresolved (no evidence; missing evidence is not evidence of no effect).", None),
    ("", None),
    ("Progress", B),
]
for i, (t, f) in enumerate(text, 1):
    c = rm.cell(i, 1, t)
    c.font = f or Font(name=F)
r0 = len(text) + 1
hdr = ["Sheet", "Operations", "With a quote", "Unresolved", "Reviewed", "Confirmed (Y)", "Corrected (N)"]
for j, h in enumerate(hdr, 1):
    c = rm.cell(r0, j, h)
    c.font, c.fill, c.border = B, HEAD, BOX
for k, title in enumerate(SHEETS.values(), 1):
    s = f"'{title}'"
    vals = [title, f"=COUNTA({s}!A2:A100)", f'=COUNTIF({s}!E2:E100,"documentation*")', f'=COUNTIF({s}!E2:E100,"unresolved")',
            f'=COUNTIF({s}!L2:L100,"Y")+COUNTIF({s}!L2:L100,"N")', f'=COUNTIF({s}!L2:L100,"Y")', f'=COUNTIF({s}!L2:L100,"N")']
    for j, v in enumerate(vals, 1):
        c = rm.cell(r0 + k, j, v)
        c.font, c.border = Font(name=F), BOX
rm.column_dimensions["A"].width = 18
for col in "BCDEFG":
    rm.column_dimensions[col].width = 14
wb.save(R / "reference_review_sheet.xlsx")
