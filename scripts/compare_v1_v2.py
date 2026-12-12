"""Detector v1 vs v2 on the SAME repos and the same pinned commits.

Only repos that v2 has finished (a jsonl in the v2 folder) are compared, so the two
versions see identical code. Runs on a partial rescan too: the output says how many
repos it covers. Tool-level transitions show what the four v2 fixes changed.

Usage: python compare_v1_v2.py [--v2 data/results/scan_v2] [--out data/results/rq2_v1_v2_common.md]
"""
import argparse
from collections import Counter
from pathlib import Path

import rq2_prevalence as P

ROOT = P.ROOT


def key(t):
    return (t["repo"], t["file"], t.get("line"), t.get("tool"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", default="data/results/scan")
    ap.add_argument("--v2", default="data/results/scan_v2")
    ap.add_argument("--out")
    a = ap.parse_args()
    done = {p.stem for p in (ROOT / a.v2).glob("*.jsonl")}
    v1 = [t for t in P.load(ROOT / a.v1) if t["repo"].replace("/", "__") in done]
    v2 = P.load(ROOT / a.v2)
    lines = [f"# Detector v1 vs v2 on common repos ({len(done):,} repos rescanned so far)", "",
             f"Tools with explicit annotations: v1 {len(v1):,}, v2 {len(v2):,} "
             f"(repos with such tools: v1 {len({t['repo'] for t in v1}):,}, v2 {len({t['repo'] for t in v2}):,}).",
             "Same pinned commits; the difference is the detector only.", "",
             "| Variant | v1 inconsistent | v2 inconsistent | v1 repos | v2 repos |", "|---|---|---|---|---|"]
    for v in P.VARIANTS:
        r = []
        for ts in (v1, v2):
            ts = P.cap_owners(ts) if v == "owner_cap" else ts
            k, n, lo, hi, fr, nr, per = P.summary(ts, v)
            r.append((f"{k:,}/{n:,} ({100 * k / n:.1f}%, CI {lo:.1f}-{hi:.1f})", f"{fr:,}/{nr:,} ({100 * fr / nr:.1f}%)"))
        lines.append(f"| {v} | {r[0][0]} | {r[1][0]} | {r[0][1]} | {r[1][1]} |")

    lines += ["", "## Per hint family (main)", "", "| Family | v1 | v2 |", "|---|---|---|"]
    for fam in ("readOnly", "nondestructive", "closedworld"):
        cells = []
        for ts in (v1, v2):
            base = [t for t in ts if P.applies(t, fam)]
            k = sum(fam in P.families(t, "main") for t in base)
            cells.append(f"{k:,}/{len(base):,} ({100 * k / len(base):.1f}%)" if base else "-")
        lines.append(f"| {fam} | {cells[0]} | {cells[1]} |")

    # tool-level transitions (matched by repo, file, line, tool name)
    m1 = {key(t): P.families(t, "main") for t in v1}
    m2 = {key(t): P.families(t, "main") for t in v2}
    common = m1.keys() & m2.keys()
    trans = Counter()
    fam_trans = Counter()
    for k in common:
        a1, a2 = bool(m1[k]), bool(m2[k])
        trans[("flagged" if a1 else "clean", "flagged" if a2 else "clean")] += 1
        for f in m1[k] - m2[k]:
            fam_trans[(f, "dropped")] += 1
        for f in m2[k] - m1[k]:
            fam_trans[(f, "added")] += 1
    lines += ["", f"## Tool-level change (main), {len(common):,} tools matched in both "
                  f"({len(m1.keys() - m2.keys()):,} only in v1, {len(m2.keys() - m1.keys()):,} only in v2)", "",
              "| v1 -> v2 | Tools |", "|---|---|"]
    for (x, y), n in sorted(trans.items()):
        lines.append(f"| {x} -> {y} | {n:,} |")
    lines += ["", "| Family | dropped by v2 | added by v2 |", "|---|---|---|"]
    for fam in ("readOnly", "nondestructive", "closedworld"):
        lines.append(f"| {fam} | {fam_trans[(fam, 'dropped')]:,} | {fam_trans[(fam, 'added')]:,} |")

    # which effect kinds disappear / appear among the flagged ones
    kinds = Counter()
    for ts, tag in ((v1, "v1"), (v2, "v2")):
        for t in ts:
            if P.families(t, "main"):
                for e in t.get("effects", []):
                    if e.get("kind", "plain") not in P.LENIENT_DROP:
                        kinds[(tag, e["category"])] += 1
    lines += ["", "## Effects behind flagged tools (main)", "", "| Category | v1 | v2 |", "|---|---|---|"]
    for c in sorted({c for _, c in kinds}):
        lines.append(f"| {c} | {kinds[('v1', c)]:,} | {kinds[('v2', c)]:,} |")
    text = "\n".join(lines) + "\n"
    print(text)
    if a.out:
        (ROOT / a.out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
