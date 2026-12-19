"""RQ2: how often code and annotations disagree, with the sensitivity analyses the
frozen rules call for (labeling/adjudication_v1/rules_v1.0_FROZEN.md).

Decisions are re-derived from each tool's effects (not from the stored findings), so
every variant applies the same logic with one switch changed:

  main         lenient: the detector's exception kinds (R1-R5) dropped
  strict       every effect counts
  m3_aligned   readOnlyHint: execution alone does not count, only execution of a
               command from input (mapping M3) -- the detector's own rule counts any execute
  m2b          destructiveHint: only delete / overwrite count (mapping M2b)
  config_open  openWorldHint: a host from deployer config or a relative path on a
               configured client counts as open (the reading rules C1a/C1b rejected)
  toctou       a write that is additive only because of an existence check counts as
               overwrite (mode_basis = exists_check)
  owner_cap    main, with each owner capped at 5 repos (template families)

Units: tools with at least one explicit hint (true / false), annotations readable.
Detector output only: candidate inconsistencies, to be read with RQ1's precision/recall.

Usage: python rq2_prevalence.py [--scan data/results/scan_v2] [--out data/results/rq2_v2.md]
"""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LENIENT_DROP = {"bookkeeping", "cleanup", "temp", "execute_fixed", "post_read_like", "log"}
HINTS = ["readOnlyHint", "destructiveHint", "openWorldHint"]
VARIANTS = ["main", "strict", "m3_aligned", "m2b", "config_open", "toctou", "owner_cap"]
OWNER_CAP = 5


def load(scan):
    tools = []
    for path in sorted(scan.glob("*.jsonl")):
        for line in open(path, encoding="utf-8"):
            t = json.loads(line)
            if t.get("annotations_kind") in ("none", "unresolved"):
                continue
            if any(t["annotations"].get(h) in ("true", "false") for h in t["annotations"]):
                tools.append(t)
    return tools


def families(t, v):
    """set of inconsistent families (readOnly / nondestructive / closedworld) under variant v"""
    if t.get("entry_shared"):  # a dispatcher shared by several tools: findings go to review (effects.js)
        return set()
    ann = t["annotations"]
    eff = t.get("effects", [])
    if v != "strict":
        eff = [e for e in eff if e.get("kind", "plain") not in LENIENT_DROP]
    out = set()
    if ann.get("readOnlyHint") == "true":
        for e in eff:
            c = e["category"]
            if c in ("write", "delete") or (c == "execute" and (v != "m3_aligned" or e.get("kind") == "execute_dynamic")):
                out.add("readOnly")
    if ann.get("destructiveHint") == "false" and ann.get("readOnlyHint") != "true":
        harmful = {"overwrite"} if v == "m2b" else {"modifying", "overwrite"}
        for e in eff:
            mode = e.get("mode")
            if v == "toctou" and e.get("mode_basis") == "exists_check":
                mode = "overwrite"
            if e["category"] == "delete" or (e["category"] == "write" and mode in harmful):
                out.add("nondestructive")
    if ann.get("openWorldHint") == "false":
        opened = {"open", "config", "relative"} if v == "config_open" else {"open"}
        if any(e["category"] == "network" and e.get("world") in opened for e in eff):
            out.add("closedworld")
    return out


def applies(t, fam):
    a = t["annotations"]
    return {"readOnly": a.get("readOnlyHint") == "true",
            "nondestructive": a.get("destructiveHint") == "false" and a.get("readOnlyHint") != "true",
            "closedworld": a.get("openWorldHint") == "false"}[fam]


def cap_owners(tools):
    by = defaultdict(list)
    for r in sorted({t["repo"] for t in tools}):
        by[r.split("/")[0].lower()].append(r)
    keep = {r for rs in by.values() for r in rs[:OWNER_CAP]}
    return [t for t in tools if t["repo"] in keep]


def wilson(k, n, z=1.96):
    if not n:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def summary(tools, v):
    flagged = [t for t in tools if families(t, "main" if v == "owner_cap" else v)]
    k, n = len(flagged), len(tools)
    lo, hi = wilson(k, n)
    repos = {t["repo"] for t in tools}
    frepos = {t["repo"] for t in flagged}
    per = {}
    for fam in ("readOnly", "nondestructive", "closedworld"):
        base = [t for t in tools if applies(t, fam)]
        per[fam] = (sum(fam in families(t, "main" if v == "owner_cap" else v) for t in base), len(base))
    return k, n, lo, hi, len(frepos), len(repos), per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", default="data/results/scan")
    ap.add_argument("--out")
    a = ap.parse_args()
    tools = load(ROOT / a.scan)
    lines = [f"# RQ2 prevalence and sensitivity ({a.scan})", "",
             f"Tools with explicit annotations: {len(tools):,} in {len({t['repo'] for t in tools}):,} repos.",
             "Detector output only (candidate inconsistencies); read with RQ1 precision and recall.",
             "95% CI: Wilson, tools treated as independent (repos cluster tools, so the true interval is wider).", "",
             "| Variant | Tools inconsistent | 95% CI | Repos with one | readOnly | nondestructive | closedworld |",
             "|---|---|---|---|---|---|---|"]
    for v in VARIANTS:
        ts = cap_owners(tools) if v == "owner_cap" else tools
        k, n, lo, hi, fr, nr, per = summary(ts, v)
        cell = lambda f: f"{per[f][0]:,}/{per[f][1]:,} ({100 * per[f][0] / per[f][1]:.1f}%)" if per[f][1] else "-"
        lines.append(f"| {v} | {k:,}/{n:,} ({100 * k / n:.1f}%) | {lo:.1f}-{hi:.1f}% | {fr:,}/{nr:,} ({100 * fr / nr:.1f}%) | "
                     f"{cell('readOnly')} | {cell('nondestructive')} | {cell('closedworld')} |")
    lines += ["", "Variants: see the docstring of scripts/rq2_prevalence.py. `toctou` and `config_open` only differ",
              "from `main` on detector v2 output (v1 records no mode_basis and no config/relative world)."]
    text = "\n".join(lines) + "\n"
    print(text)
    if a.out:
        (ROOT / a.out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
