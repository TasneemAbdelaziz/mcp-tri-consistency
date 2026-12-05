"""RQ3 robustness: does reformatting or moving code inflate "drift"?

git blame reports a line's last change, so a reformat or a move makes an old sink line look new.
For every tool classified as drift (v1 data/results/rq3 and v2 data/results/rq3_v2), the annotation
line and the sink lines are blamed again with
    -w   ignore whitespace changes
    -M   detect lines moved within a file
    -C   detect lines moved or copied from other files of the same commit
and the class is recomputed. A drift case that becomes born was an artefact of reformatting or moving.
This replaces the planned manual check of 30 tools with a check of every drift case.

Output: data/results/rq3_reformat.jsonl (per tool) and data/results/rq3_reformat_summary.md
Usage: python scripts/rq3_reformat_check.py [--workers 4]
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_git_history as G  # noqa: E402

ROOT = G.ROOT
OUT = ROOT / "data/results/rq3_reformat.jsonl"


def blame_robust(cwd, sha, path, line):
    code, out, _ = G.git(["blame", "-w", "-M", "-C", "--porcelain", "-L", f"{line},{line}", sha, "--", path], cwd, timeout=600)
    if code != 0 or not out:
        return None
    commit = out.split()[0]
    for row in out.splitlines():
        if row.startswith("author-time "):
            return commit, int(row.split()[1])
    return None


def check(repo, recs):
    work = G.WORK / ("reformat_" + repo.replace("/", "__"))
    out = []
    try:
        G.rmtree(work)
        code, _, err = G.git(["clone", "--filter=blob:none", "--no-checkout", "--quiet",
                              f"https://github.com/{repo}.git", str(work)], G.ROOT, timeout=600)
        if code != 0:
            return repo, [], f"clone failed: {err.strip()[:120]}"
        sha = recs[0]["sha"]
        if G.git(["cat-file", "-e", sha], work)[0] != 0:
            G.git(["fetch", "--quiet", "--filter=blob:none", "origin", sha], work)
        for r in recs:
            ann = blame_robust(work, sha, r["file"], r["annotation_line"]) if r.get("annotation_line") else None
            times = []
            for s in r["sinks"]:
                b = blame_robust(work, sha, s["file"], s["line"])
                if b:
                    times.append(b[1])
            if not ann or not times:
                cls = "unknown"
            elif all(x > ann[1] for x in times):
                cls = "drift"
            else:
                cls = "born"
            out.append({"repo": repo, "tool": r["tool"], "hint": r["hint"], "source": r["source"],
                        "class_before": r["class"], "class_robust": cls})
        return repo, out, ""
    except Exception as e:  # noqa: BLE001
        return repo, out, f"{type(e).__name__}: {e}"[:150]
    finally:
        try:
            G.rmtree(work)
        except OSError:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    G.WORK.mkdir(parents=True, exist_ok=True)
    drift = {}
    for source, folder in (("v1", "data/results/rq3"), ("v2", "data/results/rq3_v2")):
        for f in (ROOT / folder).glob("*.jsonl"):
            for line in f.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                if r.get("class") == "drift":
                    drift[(r["repo"], r["tool"], r["hint"], source)] = r | {"source": source}
    by_repo = defaultdict(list)
    for r in drift.values():
        by_repo[r["repo"]].append(r)
    done = set()
    if OUT.exists():
        done = {json.loads(x)["repo"] for x in OUT.read_text(encoding="utf-8").splitlines() if x.strip()}
    todo = [r for r in sorted(by_repo) if r not in done]
    print(f"{len(drift)} drift cases in {len(by_repo)} repos; {len(todo)} repos to check", file=sys.stderr)
    with open(OUT, "a", encoding="utf-8") as fh, ProcessPoolExecutor(a.workers) as pool:
        futs = [pool.submit(check, r, by_repo[r]) for r in todo]
        for i, fut in enumerate(as_completed(futs), 1):
            repo, rows, err = fut.result()
            for x in rows:
                fh.write(json.dumps(x) + "\n")
            fh.flush()
            print(f"{i}/{len(todo)} {repo} {len(rows)} {err}", file=sys.stderr)
    summary()


def summary():
    rows = [json.loads(x) for x in OUT.read_text(encoding="utf-8").splitlines() if x.strip()]
    lines = ["# RQ3: drift re-checked with blame -w -M -C (whitespace, moved and copied lines ignored)", "",
             "| detector | drift cases checked | still drift | now born | unknown |", "|---|---|---|---|---|"]
    for src in ("v1", "v2"):
        c = Counter(r["class_robust"] for r in rows if r["source"] == src)
        n = sum(c.values())
        if n:
            lines.append(f"| {src} | {n} | {c['drift']} ({c['drift'] / n:.0%}) | {c['born']} ({c['born'] / n:.0%}) | {c['unknown']} |")
    (ROOT / "data/results/rq3_reformat_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--summary":
        summary()
    else:
        main()
