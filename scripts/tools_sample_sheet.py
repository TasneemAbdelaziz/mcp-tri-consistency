"""A browsable sample of the tools behind each dataset of the study (for the authors; nothing new is computed).
Writes data/results/tools_sample_overview.xlsx. Random samples use seed 2041; small sets are shown whole."""
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/results/tools_sample_overview.xlsx"
SEED = 2041
F = "Arial"


def explicit(a):
    return {k: str(v).lower() for k, v in (a or {}).items() if str(v).lower() in ("true", "false")}


scan, by_key, by_repo_tool = [], {}, defaultdict(list)
for f in sorted((ROOT / "data/results/scan_v3").glob("*.jsonl")):
    for x in open(f, encoding="utf-8"):
        if x.strip():
            r = json.loads(x)
            scan.append(r)
            by_key[(r["repo"], r.get("file"), r.get("line"), r.get("tool"))] = r
            by_repo_tool[(r["repo"], r.get("tool"))].append(r)


def link(r):
    return f"https://github.com/{r['repo']}/blob/{r['sha']}/{r.get('file')}#L{r.get('line')}" if r.get("sha") else ""


def row(r, extra=None):
    a = explicit(r.get("annotations"))
    eff = sorted({e["category"] for e in r.get("effects", [])})
    flags = sorted({v["rule"] for v in r.get("inconsistencies_lenient", [])})
    base = {"repo": r["repo"], "tool": r.get("tool"), "language": r.get("lang"), "file:line": f"{r.get('file')}:{r.get('line')}",
            "description (first 300 chars)": (r.get("description") or "")[:300],
            "annotations (explicit)": ", ".join(f"{k}={v}" for k, v in a.items()),
            "code effects (v3)": ", ".join(eff) or "none found",
            "C-A inconsistencies (v3, lenient)": ", ".join(flags) or "none",
            "handler resolved": "no" if not r.get("entry") else "yes", "GitHub link": link(r)}
    return base | (extra or {})


def keyed(path, idf="tool_id"):
    return [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]


rng = random.Random(SEED)
sheets = {}
annotated = [r for r in scan if explicit(r.get("annotations"))]
sheets["RQ2 annotated (sample 50)"] = [row(r) for r in rng.sample(annotated, 50)]

for title, p in (("RQ4 500 A (sample 30)", "labeling/tri_sample500_v1/sample_key.jsonl"),
                 ("RQ4 500 B (sample 30)", "labeling/cd_v1/sample_b/sample_key.jsonl")):
    ks = keyed(ROOT / p)
    sheets[title] = [row(by_key[(k["repo"], k["file"], k["line"], k["tool"])], {"sample id": k["tool_id"]})
                     for k in rng.sample(ks, 30) if (k["repo"], k["file"], k["line"], k["tool"]) in by_key]

r3 = list(csv.DictReader(open(ROOT / "labeling/round3_v1/round3_key.csv", encoding="utf-8")))
sheets["Round 3 (sample 30)"] = [row(by_key[(k["repo"], k["file"], int(k["line"]), k["tool"])], {"sample id": k["tool_id"]})
                                 for k in rng.sample(r3, 30) if (k["repo"], k["file"], int(k["line"]), k["tool"]) in by_key]

ev = list(csv.DictReader(open(ROOT / "labeling/round2_v1/round2_20_key.csv", encoding="utf-8")))
rows = []
for k in ev:
    m = by_repo_tool.get((k["repo"], k["tool"]))
    rows.append(row(m[0], {"sample id": k["tool_id"], "stratum": k["stratum"]}) if m else
                {"repo": k["repo"], "tool": k["tool"], "sample id": k["tool_id"], "stratum": k["stratum"],
                 "description (first 300 chars)": "(repository not in the v3 scan; deleted or renamed)"})
sheets["RQ1 evaluation set (all 20)"] = rows

wb0 = openpyxl.load_workbook(ROOT / "labeling/adjudication_v1/adjudication_40.xlsx", read_only=True)
dev = list(wb0["C_code"].iter_rows(values_only=True))
hdr = dev[0]
sheets["RQ1 development set (all 40)"] = [{"sample id": d[hdr.index("id")], "tool": d[hdr.index("tool")],
                                           "definition (GitHub link)": d[hdr.index("definition")],
                                           "handler (GitHub link)": d[hdr.index("handler")],
                                           "final code label": d[hdr.index("final_or_unresolved")] or ""}
                                          for d in dev[1:] if d[hdr.index("id")]]

for title, p in (("Remote PoC dev (all 43)", "data/results/remote_poc/ops_key.jsonl"),
                 ("Remote holdout (all 57)", "data/results/remote_poc/holdout/ops_key_v2.jsonl")):
    inc = None
    if "holdout" in p:
        inc = {json.loads(x)["op_id"] for x in open(ROOT / "data/results/remote_poc/holdout/final_audit.jsonl", encoding="utf-8")
               if json.loads(x)["included"]}
    rs = []
    for k in keyed(ROOT / p):
        if inc is not None and k["op_id"] not in inc:
            continue
        rs.append({"op id": k["op_id"], "stratum / kind": k.get("stratum") or k.get("kind") or "", "repo": k.get("repo", ""),
                   "file:line": f"{k.get('file')}:{k.get('line')}", "call": (k.get("call_expression") or k.get("code") or "")[:200],
                   "GitHub link": f"https://github.com/{k['repo']}/blob/{k['sha']}/{k['file']}#L{k['line']}" if k.get("sha") else ""})
    sheets[title] = rs

bench = keyed(ROOT / "data/results/mismatch_bench/v3_tools.jsonl")
sheets["External benchmark (all 130)"] = [{"case": b["file"][:-3], "tool": b["tool"],
                                          "description (first 300 chars)": b["description"][:300],
                                          "annotations (explicit)": ", ".join(f"{k}={v}" for k, v in explicit(b.get("annotations")).items()),
                                          "code effects (v3)": ", ".join(sorted({e["category"] for e in b["effects"]})) or "none found"}
                                         for b in sorted(bench, key=lambda b: b["file"])]

overview = [
    ("RQ2 annotated (sample 50)", f"{len(annotated):,} tools with an explicit hint (v3 scan, 5,000-repository sample)", "RQ2 prevalence, RQ3 origin", "random 50"),
    ("RQ4 500 A (sample 30)", "500 tools, simple random sample (seed 2030)", "RQ4 source-code-first", "random 30"),
    ("RQ4 500 B (sample 30)", "500 tools, second independent sample", "RQ4 replication, extended C–D", "random 30"),
    ("Round 3 (sample 30)", f"{len(r3)} tools", "Round 3 labeling (in progress)", "random 30"),
    ("RQ1 evaluation set (all 20)", "20 tools (18 after deletions)", "RQ1 detection accuracy", "all"),
    ("RQ1 development set (all 40)", "40 tools", "RQ1 development, RQ4 development", "all"),
    ("Remote PoC dev (all 43)", "23 remote operations + 20 GET controls", "Qwen remote-effect PoC (development)", "all"),
    ("Remote holdout (all 57)", "57 operations", "Qwen holdout (not run yet)", "all"),
    ("External benchmark (all 130)", "130 synthetic servers", "External benchmark", "all"),
]
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Overview"
ws.append(["Sheet", "Dataset", "Used for", "Shown"])
for o in overview:
    ws.append(list(o))
ws.append([])
ws.append([f"Random samples use seed {SEED}. Annotations, code effects and C–A flags come from detector v3 at the pinned commit."])
ws.append(["The registry set (77,084 tools from 3,718 remote servers) has descriptions only and is not shown."])
for c in ws[1]:
    c.font, c.fill = Font(name=F, bold=True), PatternFill("solid", fgColor="D9E1F2")
for col, w in zip("ABCD", (32, 60, 40, 12)):
    ws.column_dimensions[col].width = w
for name, rs in sheets.items():
    s = wb.create_sheet(name[:31])
    cols = list(dict.fromkeys(k for r in rs for k in r))
    s.append(cols)
    for r in rs:
        s.append([r.get(c, "") for c in cols])
    for c in s[1]:
        c.font, c.fill = Font(name=F, bold=True), PatternFill("solid", fgColor="D9E1F2")
    for j, c in enumerate(cols, 1):
        s.column_dimensions[openpyxl.utils.get_column_letter(j)].width = 55 if "description" in c or "link" in c.lower() or c == "call" else 22
    for rr in s.iter_rows(min_row=2):
        for c in rr:
            c.font = Font(name=F)
            c.alignment = Alignment(wrap_text=True, vertical="top")
    s.freeze_panes = "B2"
    s.auto_filter.ref = s.dimensions
wb.save(OUT)
print({k: len(v) for k, v in sheets.items()})
