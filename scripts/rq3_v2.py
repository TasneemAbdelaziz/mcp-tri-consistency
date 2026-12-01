"""RQ3 on detector v2, reusing the git-blame data of the v1 run (same pinned commits).

For each tool with a lenient v2 inconsistency and each hint it violates, the v2 witness lines
are looked up in the blame data of data/results/rq3/ (annotation line time, sink line times):
  born   a v2 witness line is as old as or older than the annotation line
  drift  every v2 witness line is newer than the annotation line
A tool whose v2 witness lines were never blamed (new in v2, or a different line) is reported
as 'not covered' rather than guessed. The copy-paste signal is recomputed on v2.

Usage: python scripts/rq3_v2.py [--scan data/results/scan_v2] [--out data/results/rq3_v2_summary.md]
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY_HINT = {"readOnly": "readOnlyHint", "nondestructive": "destructiveHint", "closedworld": "openWorldHint"}


def load_blame():
    out = {}
    # v1 blame first, then blame traced on v2 output (data/results/rq3_v2), which takes precedence
    files = sorted((ROOT / "data/results/rq3").glob("*.jsonl")) + sorted((ROOT / "data/results/rq3_v2").glob("*.jsonl")) + sorted((ROOT / "data/results/rq3_v2b").glob("*.jsonl"))
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("annotation_time") is None:
                continue
            times = {(s["file"], s["line"]): s.get("time") for s in r.get("sinks", [])}
            out[(r["repo"], r["tool"], r["hint"])] = (r["annotation_time"], times, r.get("same_commit"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", default="data/results/scan_v2")
    ap.add_argument("--out", default="data/results/rq3_v2_summary.md")
    a = ap.parse_args()
    blame = load_blame()
    classes, same_commit = Counter(), Counter()
    tuples = defaultdict(list)
    inconsistent_repos = set()
    for f in sorted((ROOT / a.scan).glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            t = json.loads(line)
            ann = t.get("annotations") or {}
            if t.get("entry") and t.get("annotations_kind") not in ("none", "unresolved") and \
                    any(v in ("true", "false") for v in ann.values()):
                tuples[t["repo"]].append(tuple(ann.get(h) for h in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint")))
            by_hint = defaultdict(set)
            for v in t.get("inconsistencies_lenient", []):
                fam = v["rule"].split("_")[0]
                w = v.get("witness") or {}
                if fam in FAMILY_HINT and w.get("file"):
                    # blame data keeps repository-relative paths (package root prefixed), as rq3_git_history
                    root = t.get("package_root") or "."
                    path = w["file"] if root == "." or w["file"].startswith(root + "/") else f"{root}/{w['file']}"
                    by_hint[FAMILY_HINT[fam]].add((path, w.get("line")))
            if not by_hint:
                continue
            inconsistent_repos.add(t["repo"])
            for hint, lines in by_hint.items():
                b = blame.get((t["repo"], t["tool"], hint))
                if not b:
                    classes["not covered (no v1 blame for this tool and hint)"] += 1
                    continue
                ann_time, times, same = b
                known = [times[x] for x in lines if times.get(x) is not None]
                if len(known) < len(lines):
                    classes["not covered (a v2 witness line was not blamed)"] += 1
                    continue
                c = "born" if any(x <= ann_time for x in known) else "drift"
                classes[c] += 1
                if c == "born" and same:
                    same_commit["born, same commit"] += 1
    decided = classes["born"] + classes["drift"]
    uniform = lambda rs: [r for r in rs if len(tuples[r]) >= 3]
    multi = uniform(tuples)
    multi_inc = uniform(inconsistent_repos)
    u = lambda rs: sum(1 for r in rs if len(set(tuples[r])) == 1)
    lines = ["# RQ3 on detector v2 (v1 blame data, same pinned commits)", "",
             "| Class | Tool-hint pairs | Share of decided |", "|---|---|---|"]
    for k in ("born", "drift"):
        lines.append(f"| {k} | {classes[k]} | {classes[k] / decided:.1%} |" if decided else f"| {k} | 0 | - |")
    for k, v in classes.items():
        if k.startswith("not covered"):
            lines.append(f"| {k} | {v} | - |")
    lines += ["", f"Born in the same commit as the conflicting code: {same_commit['born, same commit']} of {classes['born']} born pairs.", "",
              "Copy-paste signal (repositories with at least three annotated tools):",
              f"- all tools share one annotation tuple: {u(multi)} of {len(multi)} ({u(multi) / len(multi):.1%})",
              f"- among repositories with a v2 inconsistency: {u(multi_inc)} of {len(multi_inc)} ({u(multi_inc) / max(1, len(multi_inc)):.1%})"]
    (ROOT / a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
