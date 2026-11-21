"""Re-run the detectors on repos already scanned, at the SAME pinned commit, into a
separate results folder: a new detector version is then compared with the old one on
identical code (data/results/scan/ keeps the v1 output untouched).

Reuses scan_repos.py (download, extract, analysis roots, detector runs). The sha
comes from the repo's v1 record, not from the current HEAD.

Usage:
  python rescan_pinned.py --out data/results/scan_v2 owner/repo [owner/repo ...]
  python rescan_pinned.py --out data/results/scan_v2 --all [--workers 6]   (every repo in scan/, resumable)
"""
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


def pinned_sha(repo):
    path = S.RESULTS / f"{repo.replace('/', '__')}.jsonl"
    for line in open(path, encoding="utf-8"):
        return json.loads(line)["sha"]


def rescan(repo, out):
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
        deadline = time.time() + S.ANALYSIS_BUDGET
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
        with open(out / f"{key}.jsonl", "w", encoding="utf-8") as f:
            for t in tools:
                f.write(json.dumps(t | {"repo": repo, "sha": sha}, ensure_ascii=False) + "\n")
        return repo, "partial" if skipped else "ok", len(tools), round(time.time() - t0, 1)
    except Exception as e:  # noqa: BLE001
        return repo, f"error: {type(e).__name__}: {e}"[:200], 0, round(time.time() - t0, 1)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repos", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    S.WORK.mkdir(parents=True, exist_ok=True)
    repos = a.repos
    if a.all:
        done = {p.stem for p in out.glob("*.jsonl")}
        repos = [json.loads(open(p, encoding="utf-8").readline())["repo"]
                 for p in sorted(S.RESULTS.glob("*.jsonl")) if p.stem not in done]
    print(f"{len(repos)} repos to rescan -> {out}", file=sys.stderr)
    with ProcessPoolExecutor(a.workers) as pool:
        futs = [pool.submit(rescan, r, out) for r in repos]
        for i, fut in enumerate(as_completed(futs), 1):
            repo, status, n, sec = fut.result()
            if status != "ok" or len(repos) <= 20:
                print(f"{i}/{len(repos)} {repo} {status} tools={n} {sec}s", file=sys.stderr)
            elif i % 50 == 0:
                print(f"{i}/{len(repos)}", file=sys.stderr)


if __name__ == "__main__":
    main()
