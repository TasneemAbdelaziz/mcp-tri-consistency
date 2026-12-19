"""Phase 3: census subset against CodeQL's call graph.
  draw    seed 2035: five repositories besides the three case repositories, then 8 calls per bucket
  score   per call: CodeQL resolves a call on that line whose target name matches the called name
Usage: python scripts/bottomup_poc/codeql_census.py draw | score
"""
import ast
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / "data/tmp/bottomup_poc"
OUT = ROOT / "data/results/bottomup_poc/codeql_census_sample.json"
CASE_REPOS = ["norman-finance__norman-mcp-server", "verkyyi__claude-fleet", "averatec0773__beatos"]
BUCKETS = ["repository name not resolved (re-export or attribute)", "attribute on an unknown object",
           "receiver from a subscript or .get()", "callback argument", "receiver is an untyped parameter"]
SEED, PER = 2035, 8


def gaps(repo):
    seen = {}
    for x in open(TMP / f"{repo}.census.jsonl", encoding="utf-8"):
        r = json.loads(x)
        for g in r.get("gaps", []):
            seen[(g[1], g[2], g[3])] = g[0]
    return [(b, f, ln, txt) for (f, ln, txt), b in seen.items()]


def draw():
    rng = random.Random(SEED)
    others = sorted(p.name[: -len(".census.jsonl")] for p in TMP.glob("*.census.jsonl"))
    others = [r for r in others if r not in CASE_REPOS and gaps(r)]
    repos = CASE_REPOS + rng.sample(others, 5)
    pool = defaultdict(list)
    for r in repos:
        for b, f, ln, txt in gaps(r):
            if b in BUCKETS:
                pool[b].append({"repo": r, "bucket": b, "file": f, "line": ln, "call": txt})
    sample = []
    for b in BUCKETS:
        items = sorted(pool[b], key=lambda x: (x["repo"], x["file"], x["line"], x["call"]))
        sample += rng.sample(items, min(PER, len(items)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"repos": repos, "sample": sample}, indent=1), encoding="utf-8")
    print(repos, Counter(s["bucket"] for s in sample))


def called_name(txt):
    try:
        node = ast.parse(txt, mode="eval").body
    except SyntaxError:
        return txt.split(".")[-1]
    return node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", txt.split(".")[-1])


def score():
    d = json.loads(OUT.read_text(encoding="utf-8"))
    at = {}
    for r in d["repos"]:
        p = TMP / "codeql" / f"{r}.edges.csv"
        if not p.exists():
            continue
        m = defaultdict(list)
        for sf, sl, sn, cl, cn, tf, tl, tn in list(csv.reader(open(p, encoding="utf-8")))[1:]:
            m[(sf, int(cl))].append((re.sub(r"^\w+ ", "", tn), tf, int(tl)))
        at[r] = m
    rows, tab = [], defaultdict(Counter)
    for s in d["sample"]:
        if s["repo"] not in at:
            tab[s["bucket"]]["no database"] += 1
            continue
        cands = at[s["repo"]].get((s["file"], s["line"]), [])
        nm = called_name(s["call"])
        hit = [c for c in cands if c[0] == nm] if s["bucket"] != "callback argument" else cands
        res = "resolved" if hit else "not resolved"
        tab[s["bucket"]][res] += 1
        rows.append(s | {"codeql": res, "targets": [f"{c[0]} ({c[1]}:{c[2]})" for c in hit][:3]})
    json.dump(rows, open(TMP / "codeql" / "census_scored.json", "w", encoding="utf-8"), indent=1)
    L = ["| bucket | sampled | CodeQL resolves a target | not resolved |", "|---|---|---|---|"]
    for b in BUCKETS:
        c = tab[b]
        L.append(f"| {b} | {sum(c.values())} | {c['resolved']} | {c['not resolved']} |")
    L += ["", "Resolved calls:"] + [f"- {r['bucket']}: `{r['call']}` at `{r['repo']}/{r['file']}:{r['line']}` -> {r['targets']}"
                                   for r in rows if r["codeql"] == "resolved"]
    print("\n".join(L))
    return L


if __name__ == "__main__":
    {"draw": draw, "score": score}[sys.argv[1]]()
