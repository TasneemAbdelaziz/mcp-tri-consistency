"""Build the 81-tool D(t) claim pilot outputs (model-generated, not human labels).

Inputs:  inputs_81.jsonl (census_v2:1..81, records 1-81 of data/raw/census_v2/tools_full.jsonl)
         claims_claude_run1.jsonl (original outputs for tools 1-8, copied unchanged)
         pilot81_decisions.py (decisions and explanations for tools 9-81)
Outputs: pilot_81_extraction.jsonl, pilot_81_review.xlsx, pilot_81_validation_report.md

Usage: python labeling/da_claims_v02/build_pilot81.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

import jsonschema
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import pilot81_decisions as P  # noqa: E402
from validate_da_claims import problems  # noqa: E402

inputs = [json.loads(x) for x in (HERE / "inputs_81.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
run1 = {json.loads(x)["tool_id"]: json.loads(x) for x in (HERE / "claims_claude_run1.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
schema = json.loads((HERE / "claims_schema_DA_v02.json").read_text(encoding="utf-8"))
validator = jsonschema.Draft202012Validator(schema)

records, expl = [], {}
for inp in inputs:
    n = int(inp["tool_id"].split(":")[1])
    if n <= 8:
        rec = run1[inp["tool_id"]]  # original model output, unchanged
        why, not_, reason = P.EXPL_1_8[n]
        expl[inp["tool_id"]] = {"why": why, "not": not_, "reason": reason, "origin": "run 1 (original, unchanged)"}
    else:
        d = P.D[n]
        rec = {"schema_version": "2.1", "tool_id": inp["tool_id"], "claims": d["claims"],
               "needs_review": d["review"], "notes": d["notes"]}
        expl[inp["tool_id"]] = {"why": d["why"], "not": d["not_"], "reason": d["reason"], "origin": "pilot continuation"}
    records.append(rec)

(HERE / "pilot_81_extraction.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")

# ---------------- validation ----------------
ids = [r["tool_id"] for r in records]
expected = [i["tool_id"] for i in inputs]
dup = [k for k, v in Counter(ids).items() if v > 1]
missing = sorted(set(expected) - set(ids), key=lambda x: int(x.split(":")[1]))
order_ok = ids == expected
schema_errs, evidence_errs, review_errs = [], [], []
for inp, rec in zip(inputs, records):
    for e in validator.iter_errors(rec):
        schema_errs.append((rec["tool_id"], e.message[:100]))
    for c in rec["claims"]:
        if c["evidence"] not in inp["description"]:
            evidence_errs.append((rec["tool_id"], c["evidence"]))
    for p in problems(inp, rec, validator):
        if p.startswith("needs_review"):
            review_errs.append((rec["tool_id"], p))
claims = [(r["tool_id"], c) for r in records for c in r["claims"]]
eff = Counter(c["effect"] for _, c in claims)
pol = Counter(c["polarity"] for _, c in claims)
eff_pol = Counter((c["effect"], c["polarity"]) for _, c in claims)
no_effect = [r["tool_id"] for r in records if not r["claims"]]
review = [r["tool_id"] for r in records if r["needs_review"]]
actors = Counter(c["actor"] for _, c in claims)
domains = Counter(c["interaction_domain"] for _, c in claims if c["effect"] == "network")
modes = Counter(c["mode"] for _, c in claims if c["effect"] == "write")

# ---------------- review workbook ----------------
wb = Workbook()
ws = wb.active
ws.title = "pilot_81"
head = ["tool_id", "origin", "description", "claims (effect / polarity / scope / actor / condition / mode / target / domain / execution)",
        "evidence", "decision explanation (prompt rule)", "effects not extracted and why", "needs_review", "review reason", "notes",
        "Human Decision", "Human Correction", "Reviewer Notes"]
ws.append(head)
for inp, rec in zip(inputs, records):
    e = expl[rec["tool_id"]]
    cl = "\n".join(f"{i + 1}. {c['effect']} / {c['polarity']} / {c['scope']} / {c['actor']} / {c['condition'] or '-'} / "
                   f"{c['mode'] or '-'} / {c['target'] or '-'} / {c['interaction_domain'] or '-'} / {c['execution_mode'] or '-'}"
                   for i, c in enumerate(rec["claims"])) or "(no claims: not_stated)"
    ev = "\n".join(f"{i + 1}. \"{c['evidence']}\"" for i, c in enumerate(rec["claims"])) or "-"
    ws.append([rec["tool_id"], e["origin"], inp["description"], cl, ev, e["why"], e["not"],
               "yes" if rec["needs_review"] else "no", e["reason"] or "-", "\n".join(rec["notes"]) or "-", "", "", ""])
widths = [13, 14, 60, 55, 45, 55, 45, 10, 35, 40, 16, 30, 30]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
for cell in ws[1]:
    cell.font = Font(bold=True)
    cell.fill = PatternFill("solid", fgColor="E8EEF4")
for row in ws.iter_rows(min_row=2):
    for cell in row:
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    if row[7].value == "yes":
        row[7].fill = PatternFill("solid", fgColor="FDE68A")
for col in (11, 12, 13):
    for r in range(1, ws.max_row + 1):
        ws.cell(r, col).fill = PatternFill("solid", fgColor="ECFDF5")
ws.freeze_panes = "C2"
ws.auto_filter.ref = ws.dimensions
info = wb.create_sheet("about")
for line in ["MODEL-GENERATED LABELS (Claude), NOT HUMAN REFERENCE LABELS.",
             "Pilot calibration of prompt_DA_v02.txt / schema 2.1, unchanged during the pilot.",
             "Tools 1-8 are the original run-1 outputs, copied unchanged; tools 9-81 continue the pilot.",
             "Input: census_v2:1..81 = records 1-81 of data/raw/census_v2/tools_full.jsonl (assumed pilot set).",
             "Fill the green columns: Human Decision (accept / correct / reject), Human Correction, Reviewer Notes.",
             "No D-A or C-D comparison was made."]:
    info.append([line])
info.column_dimensions["A"].width = 110
wb.save(HERE / "pilot_81_review.xlsx")

# ---------------- report ----------------
def tbl(counter, a, b):
    return [f"| {a} | {b} |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], str(kv[0])))]

ambiguous = [(r["tool_id"], expl[r["tool_id"]]["reason"]) for r in records if r["needs_review"]]
lines = [
    "# Pilot 81: D(t) claim extraction, validation report", "",
    "**Model-generated labels (Claude), not human reference labels.** Pilot calibration of `prompt_DA_v02.txt` and schema 2.1,",
    "both unchanged. No D–A or C–D comparison was made. The full set of 77,047 descriptions was not processed.", "",
    "## Inputs",
    "- `inputs_81.jsonl`: `census_v2:1..81`, records 1–81 of the census (`data/raw/census_v2/tools_full.jsonl`), 13 servers.",
    "  The 8 pilot inputs received earlier are records 1–8 in the same order, so the 81 are taken as records 1–81.",
    "  **Assumption to confirm:** if the intended 81 differ, the continuation must be redone on the intended set.",
    "- Tools 1–8: the original run-1 outputs (`claims_claude_run1.jsonl`), copied unchanged and not corrected.", "",
    "## Validation",
    f"- Tools processed: **{len(records)}** (expected {len(expected)}); order preserved: {'yes' if order_ok else 'NO'}.",
    f"- Missing tool IDs: {missing or 'none'}; duplicated tool IDs: {dup or 'none'}.",
    f"- Schema 2.1 validation: **{len(records) - len({t for t, _ in schema_errs})} of {len(records)} records pass**" + (f"; errors: {schema_errs}" if schema_errs else "."),
    f"- Exact-evidence validation: **{len(claims) - len(evidence_errs)} of {len(claims)} claims** quote an exact substring" + (f"; failures: {evidence_errs}" if evidence_errs else "."),
    f"- needs_review rule (rule 9): {'consistent for every record' if not review_errs else review_errs}.", "",
    "## Distributions",
    f"Claims: {len(claims)} in {len(records) - len(no_effect)} tools.", "",
    *tbl(eff, "effect", "claims"), "",
    *tbl(pol, "polarity", "claims"), "",
    "| effect × polarity | claims |", "|---|---|", *[f"| {e} / {p} | {v} |" for (e, p), v in sorted(eff_pol.items())], "",
    *tbl(actors, "actor", "claims"), "",
    *tbl(modes, "write mode", "claims"), "",
    *tbl(domains, "network interaction domain", "claims"), "",
    f"- Tools with no stated effect: **{len(no_effect)}** ({', '.join(no_effect)}).",
    f"- Tools requiring review: **{len(review)}** of {len(records)}.", "",
    "## Ambiguous cases and rule applications to check",
    *[f"- {t}: {why}" for t, why in ambiguous], "",
    "## Proposed improvements to the rules (not applied)",
    "The prompt and rules were not changed during the pilot. Weaknesses found:", "",
    "| issue | observed in | proposal |", "|---|---|---|",
    *[f"| {a} | {b} | {c} |" for a, b, c in P.PROPOSALS], "",
    "## Next step",
    "Human review of `pilot_81_review.xlsx` (green columns). Do not process the full dataset before the pilot is approved.",
]
(HERE / "pilot_81_validation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"records {len(records)} | schema errors {len(schema_errs)} | evidence errors {len(evidence_errs)} | review-rule errors {len(review_errs)} "
      f"| claims {len(claims)} | no-effect {len(no_effect)} | review {len(review)} | missing {missing} | dup {dup}")
