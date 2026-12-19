"""Download a repo at its pinned v1 commit, complete (not code-only as in the scan),
so it can be installed and run in the sandbox.

Usage: python oracle/fetch.py owner/repo [owner/repo ...]
Output: oracle/work/<owner>__<repo>/src (the repo), sha.txt
"""
import json
import shutil
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scan_repos as S  # noqa: E402

WORK = Path(__file__).resolve().parent / "work"


def fetch(repo):
    key = repo.replace("/", "__")
    sha = json.loads(open(S.RESULTS / f"{key}.jsonl", encoding="utf-8").readline())["sha"]
    d = WORK / key
    shutil.rmtree(d, ignore_errors=True)
    src = d / "src"
    src.mkdir(parents=True)
    archive = d / "a.tar.gz"
    S.download(repo, sha, archive)
    with tarfile.open(archive, "r:gz") as tar:
        for m in tar:
            parts = m.name.split("/")[1:]  # drop the <repo>-<sha>/ prefix
            if not parts or ".." in parts or not (m.isfile() or m.isdir()):
                continue  # no links, no paths outside src
            target = src.joinpath(*parts)
            if m.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(m) as f, open(target, "wb") as out:
                shutil.copyfileobj(f, out)
    archive.unlink()
    (d / "sha.txt").write_text(sha)
    (d / "date.txt").write_text(commit_date(repo, sha))
    return sha


def commit_date(repo, sha):
    """committer date of the pinned commit: dependencies are resolved as of that day (uv --exclude-newer)"""
    import os
    import httpx  # same client as the scan's download (its certificate store)
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    r = httpx.get(f"https://api.github.com/repos/{repo}/commits/{sha}", headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()["commit"]["committer"]["date"]


if __name__ == "__main__":
    for r in sys.argv[1:]:
        print(r, fetch(r)[:10])
