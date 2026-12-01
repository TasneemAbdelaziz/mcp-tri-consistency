"""RQ3: why do code and annotations disagree? Git history of each inconsistency.

For every tool with a lenient C<->A inconsistency in the 5,000-repo scan:
  * annotation line: the line, near the tool's definition, that writes the hint
    the rule is about (readOnlyHint / destructiveHint / openWorldHint)
  * sink line(s): the witness line(s) of the inconsistency
  * git blame at the scanned commit gives each line's commit and author time
Classification per tool:
  drift            every sink line is newer than the annotation line: the code
                   changed after the annotation was written (gap_days says by how
                   much; a same-day gap is one work session, not later drift)
  born             a sink line is as old as or older than the annotation line:
                   inconsistent from the moment the annotation was added
  unknown          a line could not be found or blamed
Caveat: blame gives a line's LAST change, not its first appearance; a later
reformat makes a sink look newer and inflates "drift". A manual sample checks it.

The copy-paste signal (all tools in a repo carry the same annotation tuple)
needs no git and is computed in rq3_summary().

Output: data/results/rq3/<owner>__<repo>.jsonl and data/results/rq3_manifest.csv
(resumable). Usage: python rq3_git_history.py [--limit N] [--workers 6] [--summary]
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN = ROOT / "data/results/scan"
OUT = ROOT / "data/results/rq3"
MANIFEST = ROOT / "data/results/rq3_manifest.csv"
WORK = ROOT / "data/tmp/rq3"
HINT_OF_RULE = {"readOnly": "readOnlyHint", "nondestructive": "destructiveHint", "closedworld": "openWorldHint"}
FIELDS = ["repo", "status", "tools", "drift", "born", "unknown", "seconds", "error"]
GIT_ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
ONLY = None  # optional repo filter (--repos-file)


def rmtree(path):
    """Windows marks git objects read-only; clear the flag so the folder really goes."""
    def onexc(func, p, exc):
        os.chmod(p, 0o700)
        func(p)
    if Path(path).exists():
        shutil.rmtree(path, onexc=onexc)


def git(args, cwd, timeout=300):
    r = subprocess.run(["git", "-c", "core.longpaths=true", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout, env=GIT_ENV)
    return r.returncode, r.stdout, r.stderr


def inconsistent_tools():
    """repo -> [tool records with lenient inconsistencies]"""
    by = defaultdict(list)
    for path in sorted(SCAN.glob("*.jsonl")):
        for line in open(path, encoding="utf-8"):
            t = json.loads(line)
            if t.get("inconsistencies_lenient"):
                by[t["repo"]].append(t)
    return by


def full_path(t, rel):
    root = t.get("package_root") or "."
    return rel if root == "." or rel.startswith(root + "/") else f"{root}/{rel}"


def blame(cwd, sha, path, line):
    """(commit, author_time) of one line at sha, or None."""
    code, out, _ = git(["blame", "--porcelain", "-L", f"{line},{line}", sha, "--", path], cwd)
    if code != 0 or not out:
        return None
    commit = out.split()[0]
    for row in out.splitlines():
        if row.startswith("author-time "):
            return commit, int(row.split()[1])
    return None


def annotation_line(cwd, sha, t, hint):
    """Line number of `hint` closest after the tool's definition line (same file)."""
    code, text, _ = git(["show", f"{sha}:{t['file']}"], cwd)
    if code != 0:
        return None
    lines = text.splitlines()
    start = max(t["line"] - 1, 0)
    for i in range(start, min(start + 60, len(lines))):  # the config block below the definition
        if hint in lines[i]:
            return i + 1
    hits = [i + 1 for i, l in enumerate(lines) if hint in l]  # elsewhere in the file (a shared constant)
    return min(hits, key=lambda n: abs(n - t["line"])) if hits else None


def analyse(repo, tools):
    t0 = time.time()
    key = repo.replace("/", "__")
    work = WORK / key
    row = {f: "" for f in FIELDS} | {"repo": repo, "tools": len(tools)}
    results = []
    try:
        rmtree(work)
        code, _, err = git(["clone", "--filter=blob:none", "--no-checkout", "--quiet",
                            f"https://github.com/{repo}.git", str(work)], ROOT, timeout=600)
        if code != 0:
            return row | {"status": "clone_failed", "error": err.strip()[:150]}, []
        sha = tools[0]["sha"]
        if git(["cat-file", "-e", sha], work)[0] != 0:  # the scanned commit is no longer on a branch
            git(["fetch", "--quiet", "--filter=blob:none", "origin", sha], work)
        # one record per tool and violated hint (a tool can break several hints; each has its own
        # annotation line), with the witness lines of that hint's rules
        pairs = []
        for t in tools:
            by_hint = defaultdict(list)
            for v in t["inconsistencies_lenient"]:
                fam = v["rule"].split("_")[0]
                if fam in HINT_OF_RULE:
                    by_hint[HINT_OF_RULE[fam]].append(v)
            pairs += [(t, h, rs) for h, rs in by_hint.items()]
        for t, hint, rules in pairs:
            ann_line = annotation_line(work, sha, t, hint)
            ann = blame(work, sha, t["file"], ann_line) if ann_line else None
            sinks = []
            for v in rules:
                w = v["witness"]
                p = full_path(t, w["file"])
                b = blame(work, sha, p, w["line"])
                sinks.append({"rule": v["rule"], "file": p, "line": w["line"], "sink": w["sink"],
                              "commit": b[0] if b else None, "time": b[1] if b else None})
            known = [s for s in sinks if s["time"]]
            if not ann or not known:
                cls = "unknown"
            elif all(s["time"] > ann[1] for s in known):
                cls = "drift"
            else:
                cls = "born"
            results.append({"repo": repo, "sha": sha, "tool": t["tool"], "file": t["file"], "lang": t["lang"],
                            "hint": hint, "annotation_line": ann_line,
                            "annotation_commit": ann[0] if ann else None, "annotation_time": ann[1] if ann else None,
                            "sinks": sinks, "class": cls,
                            # days from the annotation line to the newest sink line (drift size)
                            "gap_days": round((max(x["time"] for x in known) - ann[1]) / 86400, 1)
                            if ann and known else None,
                            "same_commit": bool(ann and any(s["commit"] == ann[0] for s in known))})
        c = Counter(r["class"] for r in results)
        row |= {"status": "ok", "drift": c["drift"], "born": c["born"], "unknown": c["unknown"]}
    except subprocess.TimeoutExpired:
        row |= {"status": "timeout"}
    except Exception as e:  # noqa: BLE001
        row |= {"status": "error", "error": f"{type(e).__name__}: {e}"[:150]}
    finally:
        try:
            rmtree(work)
        except OSError:
            pass
    row["seconds"] = round(time.time() - t0, 1)
    return row, results


def run(limit, workers):
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    by = inconsistent_tools()
    done = set()
    if MANIFEST.exists():
        done = {r["repo"] for r in csv.DictReader(open(MANIFEST, encoding="utf-8"))}
    todo = [r for r in sorted(by) if r not in done and (ONLY is None or r in ONLY)][:limit]
    print(f"{len(by)} repos with inconsistencies, {len(done)} done, {len(todo)} to do", file=sys.stderr)
    new = not MANIFEST.exists()
    with open(MANIFEST, "a", newline="", encoding="utf-8") as f, ProcessPoolExecutor(workers) as pool:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        futures = {pool.submit(analyse, r, by[r]): r for r in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            row, results = fut.result()
            if results:
                with open(OUT / f"{row['repo'].replace('/', '__')}.jsonl", "w", encoding="utf-8") as g:
                    for r in results:
                        g.write(json.dumps(r) + "\n")
            w.writerow(row)
            f.flush()
            if i % 10 == 0 or i == len(todo):
                print(f"{i}/{len(todo)}", file=sys.stderr)


def rq3_summary():
    rows = [json.loads(l) for p in OUT.glob("*.jsonl") for l in open(p, encoding="utf-8")]
    c = Counter(r["class"] for r in rows)
    known = c["drift"] + c["born"]
    print(f"tools: {len(rows)}; drift {c['drift']}, born {c['born']}, unknown {c['unknown']}"
          + (f"; drift share of classified {100 * c['drift'] / known:.1f}%" if known else ""))
    print("same commit (annotation and sink written together):", sum(r["same_commit"] for r in rows))
    drift = [r for r in rows if r["class"] == "drift"]
    for lo, hi, name in ((0, 1, "same day"), (1, 7, "within a week"), (7, 30, "1-4 weeks"), (30, 1e9, "over a month")):
        print(f"  drift {name}: {sum(lo <= r['gap_days'] < hi for r in drift)}")
    # copy-paste signal: repos whose annotated tools all carry one annotation tuple
    tuples = defaultdict(list)
    for p in SCAN.glob("*.jsonl"):
        for line in open(p, encoding="utf-8"):
            t = json.loads(line)
            if t.get("annotations_kind") not in ("none", "unresolved"):
                tuples[t["repo"]].append(tuple(t["annotations"][h] for h in sorted(t["annotations"])))
    inc_repos = {r["repo"] for r in rows}
    multi = {r: v for r, v in tuples.items() if len(v) >= 3}
    uniform = {r for r, v in multi.items() if len(set(v)) == 1}
    print(f"repos with >=3 annotated tools: {len(multi)}; all tools share one annotation tuple: {len(uniform)} "
          f"({100 * len(uniform) / max(len(multi), 1):.1f}%)")
    inc_multi = inc_repos & set(multi)
    print(f"  among repos with inconsistencies: {len(inc_multi & uniform)}/{len(inc_multi)} uniform")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--scan", help="detector output to trace (default: v1, data/results/scan)")
    ap.add_argument("--out", help="folder for the per-repo results (default: data/results/rq3)")
    ap.add_argument("--manifest", help="manifest csv (default: data/results/rq3_manifest.csv)")
    ap.add_argument("--repos-file", help="trace only the repos listed in this file (one per line)")
    a = ap.parse_args()
    if a.scan:
        SCAN = ROOT / a.scan
    if a.out:
        OUT = ROOT / a.out
    if a.manifest:
        MANIFEST = ROOT / a.manifest
    if a.repos_file:
        ONLY = set(Path(a.repos_file).read_text(encoding="utf-8").split())
    rq3_summary() if a.summary else run(a.limit, a.workers)
