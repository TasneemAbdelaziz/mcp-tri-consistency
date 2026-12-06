"""Compare detector v2 and v3 scans tool by tool, and report coverage.

RQ2 units (as rq2_prevalence.py): tools with at least one explicit hint. For each scan: tools, unanalyzed tools (no resolved handler entry), lenient and strict rates over
all tools (a lower bound: unanalyzed tools count as consistent) and over analyzed tools only, and
flagged repositories. Then the tools whose lenient or strict verdict changed between v2 and v3.

Usage: python scripts/compare_v2_v3.py [--out data/results/rq2_v2_v3.md]
"""
import argparse
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def wilson(k, n, z=1.96):
    if not n:
        return 0, 0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def load(d):
    """Tools keyed by (repo, file, line, tool); duplicate keys keep a numeric suffix so every record counts."""
    tools = {}
    for p in sorted(d.glob("*.jsonl")):
        for line in p.open(encoding="utf-8"):
            r = json.loads(line)
            if r.get("annotations_kind") in ("none", "unresolved"):
                continue  # RQ2 units: tools with at least one explicit hint (as rq2_prevalence.py)
            if not any(r["annotations"].get(h) in ("true", "false") for h in r["annotations"]):
                continue
            key = (r["repo"], r["file"], r["line"], r.get("tool"), 0)
            while key in tools:
                key = key[:4] + (key[4] + 1,)
            tools[key] = r
    return tools


def stats(tools):
    n = len(tools)
    ana = {k: r for k, r in tools.items() if r.get("entry")}
    len_all = sum(bool(r["inconsistencies_lenient"]) for r in tools.values())
    str_all = sum(bool(r["inconsistencies"]) for r in tools.values())
    repos = {k[0] for k in tools}
    frepos = {k[0] for k, r in tools.items() if r["inconsistencies_lenient"]}
    arepos = {k[0] for k in ana}
    return dict(n=n, ana=len(ana), unana=n - len(ana), len_all=len_all, str_all=str_all,
                repos=len(repos), arepos=len(arepos), frepos=len(frepos))


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k:,}/{n:,} = {100 * k / n:.1f}% (95% CI {lo:.1f}-{hi:.1f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/results/rq2_v2_v3.md")
    a = ap.parse_args()
    v2, v3 = load(ROOT / "data/results/scan_v2"), load(ROOT / "data/results/scan_v3")
    out = ["# Detector v2 vs v3 (RQ2 robustness check)", "",
           "v3 adds three fixes found by mutation testing: Python methods of same-module classes,",
           "Python functions inside module-level if/try/with blocks, and TS registration wrappers.", ""]
    for name, t in (("v2", v2), ("v3", v3)):
        s = stats(t)
        out += [f"## {name}", "",
                f"- tools: {s['n']:,}; analyzed (handler resolved): {s['ana']:,}; "
                f"unanalyzed: {s['unana']:,} ({100 * s['unana'] / s['n']:.1f}%)",
                f"- lenient, all tools (lower bound): {pct(s['len_all'], s['n'])}",
                f"- lenient, analyzed tools: {pct(s['len_all'], s['ana'])}",
                f"- strict, all tools: {pct(s['str_all'], s['n'])}",
                f"- strict, analyzed tools: {pct(s['str_all'], s['ana'])}",
                f"- repositories with a lenient inconsistency: {s['frepos']:,}/{s['repos']:,} "
                f"({100 * s['frepos'] / s['repos']:.1f}%); over repositories with an analyzed tool: "
                f"{s['frepos']:,}/{s['arepos']:,} ({100 * s['frepos'] / s['arepos']:.1f}%)", ""]
    common = v2.keys() & v3.keys()
    ch = Counter()
    examples = []
    for k in common:
        a2, a3 = v2[k], v3[k]
        l2, l3 = bool(a2["inconsistencies_lenient"]), bool(a3["inconsistencies_lenient"])
        s2, s3 = bool(a2["inconsistencies"]), bool(a3["inconsistencies"])
        e2, e3 = bool(a2.get("entry")), bool(a3.get("entry"))
        ch["lenient " + {(0, 1): "new", (1, 0): "gone"}.get((l2, l3), "same")] += 1
        ch["strict " + {(0, 1): "new", (1, 0): "gone"}.get((s2, s3), "same")] += 1
        ch["entry " + {(0, 1): "newly analyzed", (1, 0): "lost", }.get((e2, e3), "same")] += 1
        if l2 != l3:
            examples.append((k, l2, l3, [i["rule"] for i in a3["inconsistencies_lenient"]]))
    out += ["## Changes (tools present in both scans)", "",
            f"- tools in both: {len(common):,}; only v2: {len(v2.keys() - v3.keys()):,}; "
            f"only v3: {len(v3.keys() - v2.keys()):,}"]
    out += [f"- {k}: {v:,}" for k, v in sorted(ch.items())]
    by_repo = Counter(k[0] for k, *_ in examples)
    out += ["", "### Lenient verdict changes by repository", ""]
    out += [f"- {r}: {c}" for r, c in by_repo.most_common()]
    only3 = [k for k in v3.keys() - v2.keys() if v3[k]["inconsistencies_lenient"]]
    out += ["", f"Tools only in v3 that are flagged (lenient): {len(only3)}"]
    out += [f"- {k[0]} {k[1]}:{k[2]} {k[3]}" for k in sorted(only3)[:30]]
    Path(ROOT / a.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:60]))


if __name__ == "__main__":
    main()
