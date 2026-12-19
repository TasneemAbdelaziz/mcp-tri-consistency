"""Pick the tools the execution oracle runs, from the v1 scan, without looking at the code.

A tool qualifies when M2 or M3 applies (destructiveHint=false and readOnlyHint not true, or
readOnlyHint=true) and its handler was found. A TypeScript repo qualifies when it imports a stdio
transport; Python repos are checked after download (infer.py), since the scan keeps no imports.
Repos already run by hand (the dev 40, Round 2) are left out.

Stratified by the v1 strict verdict (M2/M3 families), so precision and recall both get cases:
  --flagged N repos with at least one flagged tool, --clean N repos with none,
  up to --per-repo tools each (flagged first). Seeded, so the sample is reproducible.

Usage: python oracle/select_tools.py [--flagged 60 --clean 60 --per-repo 3 --seed 7]
Output: oracle/batch/candidates.csv
"""
import argparse
import csv
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCAN = ROOT / "data" / "results" / "scan"
FAMS = {"nondestructive", "readOnly"}


def applies(a):
    return a.get("readOnlyHint") == "true" or (a.get("destructiveHint") == "false" and a.get("readOnlyHint") != "true")


def excluded_repos():
    import openpyxl
    out = set()
    for wb in [ROOT / "labeling/c_labels_v1/c_eval_40_tasneem.xlsx", ROOT / "labeling/round2_v1/c_round2_20_tasneem.xlsx"]:
        if wb.exists():
            ws = openpyxl.load_workbook(wb).worksheets[0]
            rows = list(ws.iter_rows(values_only=True))
            i = rows[0].index("repo")
            out |= {r[i] for r in rows[1:] if r[i]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flagged", type=int, default=60)
    ap.add_argument("--clean", type=int, default=60)
    ap.add_argument("--per-repo", type=int, default=3)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    skip = excluded_repos()
    pools = {"flagged": [], "clean": []}
    for f in sorted(SCAN.glob("*.jsonl")):
        recs = [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
        if not recs or recs[0].get("repo") in skip:
            continue
        lang = recs[0].get("lang")
        imports = {i for r in recs for i in (r.get("mcp_imports") or [])}
        if lang == "ts" and not any("stdio" in i.lower() for i in imports):
            continue
        tools, seen = [], set()
        for r in recs:
            a_ = r.get("annotations") or {}
            if not r.get("entry") or r.get("annotations_kind") in ("none", "unresolved") or not applies(a_) or r["tool"] in seen:
                continue
            seen.add(r["tool"])
            fams = sorted({v["rule"].split("_")[0] for v in r.get("inconsistencies", [])} & FAMS)
            tools.append({"repo": r["repo"], "key": f.stem, "lang": lang, "tool": r["tool"], "sha": r["sha"],
                          "flagged": "yes" if fams else "no", "families": "/".join(fams)})
        if tools:
            pools["flagged" if any(t["flagged"] == "yes" for t in tools) else "clean"].append(tools)
    rnd = random.Random(a.seed)
    out = []
    for name, n in (("flagged", a.flagged), ("clean", a.clean)):
        pool = pools[name]
        rnd.shuffle(pool)
        for tools in pool[:n]:
            tools = sorted(tools, key=lambda t: t["flagged"] != "yes")
            rest = tools[1:]
            rnd.shuffle(rest)
            for t in ([tools[0]] + rest)[:a.per_repo]:
                out.append(t | {"stratum": name})
    (HERE / "batch").mkdir(exist_ok=True)
    with open(HERE / "batch" / "candidates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print({k: len(v) for k, v in pools.items()}, "repos in pools;", len(out), "tools,",
          len({t["repo"] for t in out}), "repos,", sum(t["flagged"] == "yes" for t in out), "flagged,",
          sum(t["lang"] == "python" for t in out), "python")


if __name__ == "__main__":
    main()
