"""Reference review sheet for the authors, before any holdout inference or scoring (PROTOCOL_holdout.md, amendment 1).
Part A: the development semantic references (9 with a reference, 5 without). Part B: the 24 holdout semantic operations.
Every label is a Claude transcription of a quote; none is ground truth until an author confirms it.
Writes data/results/remote_poc/reference_review_sheet.{md,csv}."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "data/results/remote_poc"
DEV = [json.loads(x) for x in open(R / "references_semantic_DRAFT.jsonl", encoding="utf-8")]
HOLD = [json.loads(x) for x in open(R / "holdout/references_semantic_holdout_DRAFT.jsonl", encoding="utf-8")]
DEVKEY = {json.loads(x)["op_id"]: json.loads(x) for x in open(R / "ops_key.jsonl", encoding="utf-8")}
HKEY = {json.loads(x)["op_id"]: json.loads(x) for x in open(R / "holdout/ops_key_v2.jsonl", encoding="utf-8")}
# points the author should check first (from the retrieval notes and Claude's check)
CHECK = {
    "c21_0": "quote read through a summarizing fetch; recheck wording on the Meta page",
    "c26_0": "V passes it with a quote from a neighbouring DELETE call (known V weakness)",
    "h04": "token issuance read as additive state; docs do not say what is stored",
    "h10": "'enables the tag': additive or non-additive?",
    "h11": "provider chosen at run time; OpenAI docs cited; no store flag, so no storage by default",
    "h15": "RPC method chosen at run time (4 of 5 are reads); quote taken from search-result text (solana.com 429); recheck",
    "h16": "ElevenLabs keeps request history by default; execute vs write",
    "h22": "message persists in the chat; network_only vs write_additive",
    "h23": "message persists in the channel; network_only vs write_additive",
    "h28": "stops the server process; no vocabulary label fits; execute chosen",
    "h43": "SDK source read through a summarizing fetch; recheck wording",
    "h44": "no official API page; SDK JSDoc and POST call only; recheck wording",
    "h46": "weakest: endpoint header differs from the public doc; label rests on a data-usage page",
    "h48": "data-usage page does not name the endpoint path; linked through the calling function",
}


def effect_dev(r):
    if not r.get("category"):
        return "no reference"
    m = r.get("mode") or ""
    if r["category"] == "write":
        return "write_additive" if m == "additive" else "write_non_additive"
    return r["category"]


rows = []
for r in DEV:
    k = DEVKEY.get(r["op_id"], {})
    rows.append({"part": "A development", "op_id": r["op_id"], "repo": k.get("repo", ""),
                 "call": (k.get("call_expression") or k.get("code") or "")[:160].replace("\n", " "),
                 "draft_label": effect_dev(r), "draft_mode": r.get("mode") or "",
                 "provenance": "unresolved" if not r.get("category") else "documentation/implementation-supported (unconfirmed)",
                 "evidence_kind": r["evidence_kind"], "endpoint": "", "source": r["source"], "quote": r["quote"],
                 "note": "", "check_first": CHECK.get(r["op_id"], ""), "author_confirm (Y/N)": "", "author_label_if_N": "",
                 "author_initials": ""})
for r in HOLD:
    k = HKEY[r["op_id"]]
    rows.append({"part": "B holdout", "op_id": r["op_id"], "repo": k["repo"],
                 "call": (k.get("call_expression") or k["code"])[:160].replace("\n", " "),
                 "draft_label": r["reference_effect"], "draft_mode": "",
                 "provenance": "unresolved" if r["reference_effect"] == "no reference" else "documentation/implementation-supported (unconfirmed)",
                 "evidence_kind": r["evidence_kind"], "endpoint": r.get("endpoint_or_method", ""), "source": r["source"],
                 "quote": r["quote"], "note": r.get("note", ""), "check_first": CHECK.get(r["op_id"], ""),
                 "author_confirm (Y/N)": "", "author_label_if_N": "", "author_initials": ""})

with open(R / "reference_review_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


def cell(t):
    return str(t).replace("|", "/").replace("\n", " ")


md = ["# Reference review sheet (remote-effect PoC)", "",
      "Status: every label below is a Claude transcription of the quote next to it. None is ground truth.",
      "An author confirms or corrects each label before any holdout inference or scoring.",
      "Evidence never comes from MCP tool descriptions or annotations.", "",
      "Provenance classes: documentation/implementation-supported (quote exists, unconfirmed); author-confirmed "
      "(after your check); unresolved (no evidence; missing evidence is not evidence of no effect).", "",
      "Labels: read, write_additive, write_non_additive, delete, execute, network_only.", "",
      "Fill in the CSV columns `author_confirm (Y/N)`, `author_label_if_N`, `author_initials`.", ""]
for part in ("A development", "B holdout"):
    sub = [r for r in rows if r["part"] == part]
    n_ref = sum(r["provenance"] != "unresolved" for r in sub)
    md += [f"## Part {part} ({len(sub)} operations, {n_ref} with a quote, {len(sub) - n_ref} unresolved)", "",
           "| Op | Repo | Call | Draft label | Evidence | Source | Quote | Check first |", "|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['op_id']} | {cell(r['repo'])} | `{cell(r['call'][:90])}` | **{r['draft_label']}** | {cell(r['evidence_kind'])} | "
           f"{cell(r['source'])} | {cell(r['quote'][:220])} | {cell(r['check_first'])} |" for r in sub]
    md += [""]
(R / "reference_review_sheet.md").write_text("\n".join(md), encoding="utf-8")
print(len(rows))
