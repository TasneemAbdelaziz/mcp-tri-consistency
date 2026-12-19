"""Source archive for Round 2 C(t) labelling: the 20 repositories of the annotator sheet at the
exact pinned commits written in its definition / handler links.

Each repository is downloaded whole (GitHub archive of that commit), so handlers, called functions,
imported modules, configuration files and dependency manifests are all present. Excluded:
  .git metadata, installed dependencies (node_modules, virtual environments), files over 10 MB,
  symbolic links and paths that leave the repository (safety); every exclusion is listed.
Nothing from this project is added: no detector output, no labels, no oracle verdicts, no key file.
Third-party dependencies are not vendored; their declared versions are in the manifests listed.

Output: labeling/round2_v1/round2_sources.zip with
  MANIFEST.csv   tool id -> repository, commit, definition and handler path and line, folder, status
  DEPENDENCIES.csv  dependency manifest files found per repository
  EXCLUDED.csv   files left out and why
  README.md      what is inside, how it was made, what could not be retrieved
  <owner>__<repo>@<sha7>/...   the repository at the pinned commit

Usage: python scripts/round2_sources.py [--sheet labeling/round2_v1/c_round2_20_tasneem.xlsx]
"""
import argparse
import csv
import io
import re
import shutil
import sys
import tarfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan_repos as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "labeling" / "round2_v1" / "round2_sources.zip"
WORK = ROOT / "data" / "tmp" / "round2_sources"
MAX_FILE = 10 * 1024 * 1024
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".next", ".turbo"}
DEP_FILES = {"package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "tsconfig.json",
             "pyproject.toml", "requirements.txt", "uv.lock", "poetry.lock", "setup.py", "setup.cfg", "Pipfile",
             "Pipfile.lock", "go.mod", "Cargo.toml", "Dockerfile", ".python-version", ".nvmrc"}
LINK = re.compile(r"https://github\.com/([^/]+/[^/]+)/blob/([0-9a-f]{40})/(.+?)(?:#L(\d+))?$")


def parse(link):
    m = LINK.match((link or "").strip())
    return (m.group(1), m.group(2), m.group(3), m.group(4)) if m else (None, None, None, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default=str(ROOT / "labeling/round2_v1/c_round2_20_tasneem.xlsx"))
    a = ap.parse_args()
    ws = openpyxl.load_workbook(a.sheet).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    tools = [dict(zip(rows[0], r)) for r in rows[1:] if r[0]]
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    manifest, deps, excluded, failures, fetched = [], [], [], [], {}
    for t in tools:
        repo, sha, dpath, dline = parse(t["definition"])
        _, hsha, hpath, hline = parse(t["handler"])
        folder = f"{repo.replace('/', '__')}@{sha[:7]}" if repo else ""
        status = "ok"
        if not repo:
            status = "unparsed link"
        elif hsha and hsha != sha:
            status = "definition and handler commits differ"
        elif (repo, sha) not in fetched:
            try:
                buf = WORK / "a.tar.gz"
                S.download(repo, sha, buf)
                dest = WORK / folder
                n = 0
                with tarfile.open(buf, "r:gz") as tar:
                    for m in tar:
                        parts = m.name.split("/")[1:]  # drop the <repo>-<sha>/ prefix
                        rel = "/".join(parts)
                        if not parts or not rel:
                            continue
                        if ".." in parts or m.issym() or m.islnk():
                            excluded.append((repo, rel, "link or path outside the repository"))
                            continue
                        if set(parts[:-1]) & SKIP_DIRS or (m.isdir() and parts[-1] in SKIP_DIRS):
                            continue
                        if m.isdir():
                            continue
                        if m.size > MAX_FILE:
                            excluded.append((repo, rel, f"file over 10 MB ({m.size // 1024 // 1024} MB)"))
                            continue
                        target = dest.joinpath(*parts)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        with tar.extractfile(m) as f, open(target, "wb") as o:
                            shutil.copyfileobj(f, o)
                        n += 1
                        if parts[-1] in DEP_FILES:
                            deps.append((repo, sha, rel))
                buf.unlink()
                fetched[(repo, sha)] = n
            except Exception as e:  # noqa: BLE001
                status = f"download failed: {type(e).__name__}: {e}"[:160]
                failures.append((repo, sha, status))
                fetched[(repo, sha)] = 0
        if status == "ok":
            for path, what in ((dpath, "definition"), (hpath, "handler")):
                if path and not (WORK / folder / path).exists():
                    status = f"{what} file missing from the archive"
        manifest.append({"id": t["id"], "tool": t["tool"], "repo": repo, "commit": sha, "language": t.get("language"),
                         "definition_path": dpath, "definition_line": dline, "handler_path": hpath, "handler_line": hline,
                         "folder": folder, "status": status})
        print(t["id"], repo, status, fetched.get((repo, sha), ""))

    def write_csv(name, header, data):
        with open(WORK / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(data)

    write_csv("MANIFEST.csv", list(manifest[0]), [list(m.values()) for m in manifest])
    write_csv("DEPENDENCIES.csv", ["repo", "commit", "manifest_file"], deps)
    write_csv("EXCLUDED.csv", ["repo", "path", "reason"], excluded)
    ok = sum(m["status"] == "ok" for m in manifest)
    readme = [
        "# Round 2 sources (C(t) labelling, frozen rules v1.0)", "",
        f"Built {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC by scripts/round2_sources.py from {Path(a.sheet).name}.",
        f"{len(manifest)} tools, {len(fetched)} repositories; {ok} tools ready, {len(manifest) - ok} with a problem (see below).", "",
        "## Contents",
        "- `MANIFEST.csv`: tool id -> repository, pinned commit, definition and handler path and line, folder.",
        "- `DEPENDENCIES.csv`: dependency manifests found (package.json, lock files, pyproject.toml, requirements.txt, ...).",
        "- `EXCLUDED.csv`: files left out (over 10 MB, links); `.git`, `node_modules` and virtual environments are never included.",
        "- One folder per repository: `<owner>__<repo>@<first 7 characters of the commit>`, the whole repository at that commit.", "",
        "## Blindness",
        "Only the repositories' own files are included. No detector output, no previous labels, no oracle verdicts",
        "and no answer key are in this archive. The annotations are part of the source code and are therefore visible,",
        "as in the development round; label C(t) from the handler's behaviour, not from the hints.", "",
        "## Not included",
        "Third-party packages are not vendored. Their versions are declared in the manifests listed in DEPENDENCIES.csv;",
        "a call into a package outside the repository is labelled from its documented behaviour (rules v1.0).", "",
        "## Retrieval problems",
    ]
    readme += [f"- {r} @ {s[:7]}: {msg}" for r, s, msg in failures] or ["- none: every repository was retrieved at its pinned commit."]
    readme += [f"- {m['id']} ({m['repo']}): {m['status']}" for m in manifest if m["status"] not in ("ok",) and "download failed" not in m["status"]]
    (WORK / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in sorted(WORK.rglob("*")):
            if f.is_file() and f.name != "a.tar.gz":
                z.write(f, f.relative_to(WORK).as_posix())
    print(f"\n{OUT} ({OUT.stat().st_size / 1024 / 1024:.1f} MB): {ok}/{len(manifest)} tools ok, "
          f"{len(failures)} download failures, {len(excluded)} files excluded")


if __name__ == "__main__":
    main()
