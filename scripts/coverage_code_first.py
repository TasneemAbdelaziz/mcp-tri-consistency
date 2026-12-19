"""Feasibility of a source-code-first tri-consistency analysis on the RQ2 corpus (read-only; no detector change).

Counts, per scan (v2 = RQ2 headline, v3 = robustness), the tools whose three artifacts come from the same pinned
commit: explicit annotation (A), a literal description at the registration or docstring (D), and a handler the
detector resolves (C). Compares with the registry-first join (data/results/rq_tri_corpus.md).
Usage: python scripts/coverage_code_first.py [--out data/results/coverage_code_first.md]
"""
import argparse
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def explicit(a):
    return {k: str(v).lower() for k, v in (a or {}).items() if str(v).lower() in ("true", "false")}


def applicable(a):
    return a.get("readOnlyHint") == "true" or (a.get("destructiveHint") == "false" and a.get("readOnlyHint") != "true") \
        or a.get("openWorldHint") == "false"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/results/coverage_code_first.md"))
    out = ["# Source-code-first coverage on the RQ2 corpus (5,000 repositories, pinned commits)", "",
           "All three artifacts come from one commit per repository. D = description literal at the registration",
           "(or the FastMCP docstring), as recorded by the frozen detector; no detector change.", ""]
    for scan in ("scan_v2", "scan_v3"):
        c, per, nodesc, lens = Counter(), Counter(), Counter(), []
        for f in sorted((ROOT / "data/results" / scan).glob("*.jsonl")):
            for x in open(f, encoding="utf-8"):
                if not x.strip():
                    continue
                r = json.loads(x)
                c["registrations found"] += 1
                a = explicit(r.get("annotations"))
                if not a:
                    continue
                c["A: explicit annotation hint"] += 1
                d = r.get("description")
                if not (isinstance(d, str) and d.strip()):
                    nodesc[r.get("lang")] += 1
                    continue
                c["A+D: literal description"] += 1
                if not r.get("entry"):
                    continue
                c["A+D+C: handler resolved"] += 1
                if applicable(a):
                    c["A+D+C with an applicable restrictive hint"] += 1
                    per[r["repo"]] += 1
                    lens.append(len(d.strip()))
                    if r.get("inconsistencies_lenient"):
                        c["  of which C–A flagged (lenient)"] += 1
        k = sorted(per.values())
        out += [f"## {scan}", "", "| step | tools |", "|---|---|"] + [f"| {s} | {v:,} |" for s, v in c.items()]
        out += ["", f"Descriptions not literal (built at run time): {dict(nodesc)}.",
                f"Repositories with a fully covered applicable tool: {len(per):,}; tools per repository median {statistics.median(k)}, "
                f"max {k[-1]}; the 10 largest repositories hold {sum(k[-10:]) / sum(k):.1%}.",
                f"Description length median {statistics.median(lens)} characters; under 20 characters: {sum(n < 20 for n in lens)}.", ""]
    out += ["## Registry-first, for comparison", "", "3,617 registry records with model claims -> 27 eligible tools (0.7%), "
            "4 repositories (see `rq_tri_corpus.md`).", ""]
    Path(ap.parse_args().out).write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
