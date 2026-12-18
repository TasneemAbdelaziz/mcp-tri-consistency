"""Export the study's dataset as a standalone benchmark repository (MCP-benchmark).
Copies existing artifacts only; nothing is recomputed or relabeled.
Usage: python scripts/export_benchmark.py DEST_DIR"""
import csv
import gzip
import json
import shutil
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
DEST = Path(sys.argv[1])


def put(rel, src):
    p = DEST / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / src, p)


def sheet_csv(xlsx, sheet, rel):
    ws = openpyxl.load_workbook(ROOT / xlsx, read_only=True)[sheet]
    p = DEST / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for r in ws.iter_rows(values_only=True):
            if any(v not in (None, "") for v in r):
                w.writerow(["" if v is None else v for v in r])


def concat_jsonl(srcdir, rel):
    p = DEST / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(p, "w", encoding="utf-8") as f:
        for q in sorted((ROOT / srcdir).glob("*.jsonl")):
            for x in open(q, encoding="utf-8"):
                if x.strip():
                    f.write(x.rstrip("\n") + "\n")
                    n += 1
    return n


# 1. sampling frame and repository sample
put("frame/repositories_frame.csv", "data/processed/dataset_repos.csv")
put("frame/repositories_sample5000_scan.csv", "data/results/scan_manifest.csv")

# 2. every tool registration found by detector v3 at the pinned commits
n_all = n_ann = 0
(DEST / "tools").mkdir(parents=True, exist_ok=True)
with gzip.open(DEST / "tools/tools_v3.jsonl.gz", "wt", encoding="utf-8") as f:
    for q in sorted((ROOT / "data/results/scan_v3").glob("*.jsonl")):
        for x in open(q, encoding="utf-8"):
            if not x.strip():
                continue
            r = json.loads(x)
            r["has_explicit_hint"] = any(str(v).lower() in ("true", "false") for v in (r.get("annotations") or {}).values())
            n_all += 1
            n_ann += r["has_explicit_hint"]
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

# 3. samples
put("samples/tri500_A_sample.jsonl", "labeling/tri_sample500_v1/sample_key.jsonl")
put("samples/tri500_A_population.json", "labeling/tri_sample500_v1/population.json")
put("samples/tri500_B_sample.jsonl", "labeling/cd_v1/sample_b/sample_key.jsonl")
put("samples/tri500_B_population.json", "labeling/cd_v1/sample_b/population.json")
put("samples/rq1_eval20_sample.csv", "labeling/round2_v1/round2_20_key.csv")
put("samples/mutation_hosts_holdout.csv", "data/results/mutation_holdout_repos.csv")
put("samples/mutation_hosts_final.csv", "data/results/mutation_final_repos.csv")

# 4. human labels (frozen rules v1.0)
sheet_csv("labeling/adjudication_v1/adjudication_40.xlsx", "C_code", "labels/human/rq1_dev40_code_labels.csv")
sheet_csv("labeling/adjudication_v1/adjudication_40.xlsx", "D_description", "labels/human/rq1_dev40_description_labels.csv")
sheet_csv("labeling/round2_v1/round2_eval_tasneem_only.xlsx", "C_code", "labels/human/rq1_eval20_code_labels.csv")
put("labels/rules_v1.0_FROZEN.md", "labeling/adjudication_v1/rules_v1.0_FROZEN.md")
put("labels/mapping_v0.4.md", "labeling/adjudication_v1/mapping_v0.4.md")

# 5. model-generated description claims (prompt DA v0.2); marked as model output
put("labels/model/prompt_DA_v02.txt", "labeling/da_claims_v02/prompt_DA_v02.txt")
put("labels/model/claims_schema_DA_v02.json", "labeling/da_claims_v02/claims_schema_DA_v02.json")
na = concat_jsonl("labeling/tri_sample500_v1/outputs", "labels/model/tri500_A_description_claims.jsonl")
nb = concat_jsonl("labeling/cd_v1/sample_b/outputs", "labels/model/tri500_B_description_claims.jsonl")

# 6. mutation testing reports
for name in ("mutation_report_holdout.md", "mutation_report_final.md"):
    put(f"mutation/{name}", f"data/results/{name}")

print(json.dumps({"tools": n_all, "with_explicit_hint": n_ann, "claims_A": na, "claims_B": nb}))


# 7. readable forms of the same records: one JSONL per repository, and a flat CSV (one row per tool)
by = DEST / "tools/by_repo"
by.mkdir(parents=True, exist_ok=True)
rows = 0
with open(DEST / "tools/tools_v3.csv", "w", encoding="utf-8", newline="") as fc:
    w = csv.writer(fc)
    w.writerow(["repo", "sha", "file", "line", "tool", "lang", "style", "description", "readOnlyHint", "destructiveHint",
                "idempotentHint", "openWorldHint", "has_explicit_hint", "handler_resolved", "effects",
                "inconsistencies_strict", "inconsistencies_lenient", "github_link"])
    for q in sorted((ROOT / "data/results/scan_v3").glob("*.jsonl")):
        recs = [json.loads(x) for x in open(q, encoding="utf-8") if x.strip()]
        if not recs:
            continue
        with open(by / q.name, "w", encoding="utf-8") as fj:
            for r in recs:
                a = r.get("annotations") or {}
                r["has_explicit_hint"] = any(str(v).lower() in ("true", "false") for v in a.values())
                fj.write(json.dumps(r, ensure_ascii=False) + "\n")
                eff = "; ".join(f"{e['category']}:{e.get('sink')}@{e.get('file')}:{e.get('line')}" for e in r.get("effects", []))
                w.writerow([r["repo"], r.get("sha"), r.get("file"), r.get("line"), r.get("tool"), r.get("lang"), r.get("style"),
                            r.get("description") or "", a.get("readOnlyHint", ""), a.get("destructiveHint", ""),
                            a.get("idempotentHint", ""), a.get("openWorldHint", ""), r["has_explicit_hint"],
                            bool(r.get("entry")), eff, "; ".join(v["rule"] for v in r.get("inconsistencies", [])),
                            "; ".join(v["rule"] for v in r.get("inconsistencies_lenient", [])),
                            f"https://github.com/{r['repo']}/blob/{r.get('sha')}/{r.get('file')}#L{r.get('line')}"])
                rows += 1
print("csv rows", rows)
