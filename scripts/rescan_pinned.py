"""Re-run the detectors on repos already scanned, at the SAME pinned commit, into a
separate results folder: a new detector version is then compared with the old one on
identical code (data/results/scan/ keeps the v1 output untouched).

Reuses scan_repos.py (download, extract, analysis roots, detector runs). The sha
comes from the repo's v1 record, not from the current HEAD.

A repo's results are written only when its analysis finished in time ("ok"). A run that
ran out of time ("partial") or failed writes nothing, so it is retried on the next --all run
(use --budget and fewer --workers for the large ones). A repo whose pinned commit can no longer
be downloaded (HTTP 404: deleted or made private since v1) is recorded as "gone" and skipped:
v1 and v2 are compared on the repos both versions analysed. Every attempt is logged in
<out>_manifest.csv.

Usage:
  python rescan_pinned.py --out data/results/scan_v2 owner/repo [owner/repo ...]
  python rescan_pinned.py --out data/results/scan_v2 --all [--workers 6] [--budget 240]
"""
import csv
import argparse
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan_repos as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


LARGE_FILES = 3000  # code files in the v1 scan; above this a repo needs minutes, not seconds


def v1_file_counts():
    """repo -> number of code files the v1 scan extracted (data/results/scan_manifest.csv)"""
    return {r["repo"]: int(r["py_files"] or 0) + int(r["ts_files"] or 0)
            for r in csv.DictReader(open(S.MANIFEST, encoding="utf-8"))}


def pinned_sha(repo):
    """the v1 commit: from the repo's v1 results, or (a repo v1 found no annotation names in) the v1 manifest"""
    path = S.RESULTS / f"{repo.replace('/', '__')}.jsonl"
    if path.exists():
        for line in open(path, encoding="utf-8"):
            return json.loads(line)["sha"]
    for r in csv.DictReader(open(S.MANIFEST, encoding="utf-8")):
        if r["repo"] == repo and r["sha"]:
            return r["sha"]
    raise RuntimeError("no pinned commit")


def rescan(repo, out, budget):
    t0 = time.time()
    key = repo.replace("/", "__")
    work = S.WORK / f"v2_{key}"
    try:
        sha = pinned_sha(repo)
        shutil.rmtree(work, ignore_errors=True)
        src = work / "src"
        src.mkdir(parents=True)
        archive = work / "a.tar.gz"
        S.download(repo, sha, archive)
        S.extract(archive, src)
        archive.unlink()
        tools, skipped = [], 0
        deadline = time.time() + budget
        for i, root in enumerate(S.analysis_roots(src)):
            prefix = root.relative_to(src).as_posix()
            has_py = any(root.rglob("*.py"))
            has_ts = any(p.suffix in S.CODE_EXTS - {".py"} for p in root.rglob("*.*"))
            runs = ([("python", [S.PYTHON, "detector/python/effects.py", str(root)])] if has_py else []) + \
                   ([("ts", ["node", "detector/ts/effects.js", str(root)])] if has_ts else [])
            for lang, cmd in runs:
                left = deadline - time.time()
                if left < 5:
                    skipped += 1
                    continue
                try:
                    found = S.run_detector(cmd, work / f"{lang}{i}.jsonl", left)
                except subprocess.TimeoutExpired:
                    skipped += 1
                    continue
                for t in found:
                    if prefix != ".":
                        t["file"] = f"{prefix}/{t['file']}"
                    tools.append(t | {"lang": lang, "package_root": prefix})
        if skipped:  # ran out of time: incomplete, so nothing is written and the repo is retried
            return repo, "partial", len(tools), round(time.time() - t0, 1), ""
        with open(out / f"{key}.jsonl", "w", encoding="utf-8") as f:
            for t in tools:
                f.write(json.dumps(t | {"repo": repo, "sha": sha}, ensure_ascii=False) + "\n")
        return repo, "ok", len(tools), round(time.time() - t0, 1), ""
    except Exception as e:  # noqa: BLE001
        msg = f"{type(e).__name__}: {e}"[:200]
        return repo, "gone" if "http 404" in msg else "error", 0, round(time.time() - t0, 1), msg
    finally:
        shutil.rmtree(work, ignore_errors=True)


def keep_awake():
    """Windows: no idle sleep while this process runs (released when it exits; settings unchanged).
    A closed lid or a manual Sleep still sleeps."""
    if sys.platform == "win32":
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)


def main():
    keep_awake()
    ap = argparse.ArgumentParser()
    ap.add_argument("repos", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--budget", type=int, default=S.ANALYSIS_BUDGET, help="analysis seconds per repo")
    ap.add_argument("--size", choices=["all", "small", "large"], default="all",
                    help=f"with --all: only repos with at most / more than {LARGE_FILES} code files in the v1 scan, "
                         "so small and large repos can run as two processes with different settings")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    S.WORK.mkdir(parents=True, exist_ok=True)
    # one manifest per process, so two processes never append to the same file
    manifest = out.parent / f"{out.name}_manifest{'' if a.size == 'all' else '_' + a.size}.csv"
    gone = {r["repo"] for m in out.parent.glob(f"{out.name}_manifest*.csv")
            for r in csv.DictReader(open(m, encoding="utf-8")) if r["status"] == "gone"}
    repos = a.repos
    if a.all:
        done = {p.stem for p in out.glob("*.jsonl")}
        repos = [r for r in (json.loads(open(p, encoding="utf-8").readline())["repo"]
                             for p in sorted(S.RESULTS.glob("*.jsonl")) if p.stem not in done) if r not in gone]
        if a.size != "all":
            files = v1_file_counts()
            repos = [r for r in repos if (files.get(r, 0) > LARGE_FILES) == (a.size == "large")]
    print(f"{len(repos)} repos to rescan -> {out} (budget {a.budget}s, {a.workers} workers)", file=sys.stderr)
    new = not manifest.exists()
    with open(manifest, "a", newline="", encoding="utf-8") as mf, ProcessPoolExecutor(a.workers) as pool:
        w = csv.writer(mf)
        if new:
            w.writerow(["repo", "status", "tools", "seconds", "budget", "error"])
        futs = [pool.submit(rescan, r, out, a.budget) for r in repos]
        for i, fut in enumerate(as_completed(futs), 1):
            repo, status, n, sec, err = fut.result()
            w.writerow([repo, status, n, sec, a.budget, err])
            mf.flush()
            if status != "ok" or len(repos) <= 20:
                print(f"{i}/{len(repos)} {repo} {status} tools={n} {sec}s", file=sys.stderr)
            elif i % 50 == 0:
                print(f"{i}/{len(repos)}", file=sys.stderr)


if __name__ == "__main__":
    main()
