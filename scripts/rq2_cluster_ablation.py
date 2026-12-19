"""RQ2 additions: repository-clustered confidence intervals and a handler-only ablation.

1. Cluster bootstrap: tools in one repository are not independent. Resample repositories with
   replacement (2,000 draws, seed 2026) and recompute the tool-level lenient rate, overall and per hint.
2. Handler-only ablation: keep only lenient inconsistencies whose witness effect lies in the handler
   body itself (empty call path). The difference to the full rate is the share that needs the
   interprocedural analysis (calls up to depth 3).
3. Witness depth: for each flagged tool, the shortest call path among its lenient witnesses.

RQ2 units as rq2_prevalence.py: tools with at least one explicit hint, annotations readable.
Usage: python scripts/rq2_cluster_ablation.py [--scan data/results/scan_v2] [--out data/results/rq2_cluster_ablation.md]
"""
import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAM = {"readOnly": ("readOnlyHint", "true"), "nondestructive": ("destructiveHint", "false"),
       "closedworld": ("openWorldHint", "false")}


def applies(a, fam):
    name, val = FAM[fam]
    if a.get(name) != val:
        return False
    return not (fam == "nondestructive" and a.get("readOnlyHint") == "true")


def load(scan):
    repos = defaultdict(list)
    for p in sorted(scan.glob("*.jsonl")):
        for line in p.open(encoding="utf-8"):
            t = json.loads(line)
            if t.get("annotations_kind") in ("none", "unresolved"):
                continue
            if not any(t["annotations"].get(h) in ("true", "false") for h in t["annotations"]):
                continue
            inc = t["inconsistencies_lenient"]
            depths = [len(i["witness"].get("path") or []) for i in inc]
            fams = {i["rule"].split("_but_")[0] for i in inc}
            fams0 = {i["rule"].split("_but_")[0] for i in inc if not (i["witness"].get("path") or [])}
            repos[t["repo"]].append(dict(flag=bool(inc), flag0=bool(fams0), mind=min(depths) if depths else None,
                                         app={f: applies(t["annotations"], f) for f in FAM},
                                         fam={f: f in fams for f in FAM}, fam0={f: f in fams0 for f in FAM}))
    return repos


def rates(tools):
    n = len(tools)
    out = {"all": (sum(t["flag"] for t in tools), n), "all_handler_only": (sum(t["flag0"] for t in tools), n)}
    for f in FAM:
        app = [t for t in tools if t["app"][f]]
        out[f] = (sum(t["fam"][f] for t in app), len(app))
        out[f + "_handler_only"] = (sum(t["fam0"][f] for t in app), len(app))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", default="data/results/scan_v2")
    ap.add_argument("--out", default="data/results/rq2_cluster_ablation.md")
    ap.add_argument("--draws", type=int, default=2000)
    a = ap.parse_args()
    repos = load(ROOT / a.scan)
    keys = sorted(repos)
    tools = [t for k in keys for t in repos[k]]
    point = rates(tools)
    rng = random.Random(2026)
    boot = defaultdict(list)
    for _ in range(a.draws):
        sample = [t for k in (rng.choice(keys) for _ in keys) for t in repos[k]]
        for m, (k_, n_) in rates(sample).items():
            boot[m].append(k_ / n_ if n_ else 0)
    lines = [f"# RQ2: repository-clustered intervals and handler-only ablation ({a.scan})", "",
             f"Tools: {len(tools):,} in {len(keys):,} repositories. Cluster bootstrap over repositories, "
             f"{a.draws} draws, seed 2026; percentile 95% interval.", "",
             "| Measure | Flagged | Rate | 95% CI (clustered) |", "|---|---|---|---|"]
    for m, (k_, n_) in point.items():
        b = sorted(boot[m])
        lo, hi = b[int(0.025 * len(b))], b[int(0.975 * len(b)) - 1]
        lines.append(f"| {m} | {k_:,}/{n_:,} | {100 * k_ / n_:.1f}% | {100 * lo:.1f}-{100 * hi:.1f}% |")
    d = Counter(t["mind"] for t in tools if t["flag"])
    total = sum(d.values())
    lines += ["", "Shortest witness call path per flagged tool (0 = effect in the handler body):", "",
              "| Calls from the handler | Tools | Share |", "|---|---|---|"]
    for k in sorted(d):
        lines.append(f"| {k} | {d[k]:,} | {100 * d[k] / total:.1f}% |")
    (ROOT / a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
