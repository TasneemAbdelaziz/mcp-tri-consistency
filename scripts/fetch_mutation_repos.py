"""Download a second, independent set of host repositories for mutation testing.

The first mutation run used the 133 oracle repositories (oracle/work). This set is drawn at random
from the scan (data/results/scan_v2) and excludes:
  * the oracle repositories,
  * the repositories and owners of the development set (40) and the evaluation set (Round 2).
Repositories are added in random order (seed 2027) until every group (language x hint) has at least
--need candidate repositories, then downloaded at their pinned commits into
data/tmp/mutation_work/<key>/src (git-ignored).

Usage: python scripts/fetch_mutation_repos.py [--need 15] [--workers 6]
Then:  python scripts/mutation_test.py --work data/tmp/mutation_work --tag holdout --per 15

Final holdout (after detector v3 was frozen; excludes the first holdout and the RQ4 sample owners too):
  python scripts/fetch_mutation_repos.py --seed 2028 --scan data/results/scan_v3 --dest data/tmp/mutation_work_final       --list data/results/mutation_final_repos.csv --exclude-list data/results/mutation_holdout_repos.csv
  python scripts/mutation_test.py --work data/tmp/mutation_work_final --tag final --per 15
"""
import argparse
import csv
import json
import random
import shutil
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import scan_repos as S  # noqa: E402

SCAN = ROOT / "data/results/scan_v2"
DEST = ROOT / "data/tmp/mutation_work"
LIST = ROOT / "data/results/mutation_holdout_repos.csv"
HINTS = {"readOnly": ("readOnlyHint", "true", "readOnly_"),
         "destructive": ("destructiveHint", "false", "nondestructive_"),
         "openWorld": ("openWorldHint", "false", "closedworld_")}


def groups_of(path):
    g, repo, sha = set(), None, None
    for line in path.open(encoding="utf-8"):
        r = json.loads(line)
        repo, sha = r["repo"], r["sha"]
        if not (r.get("handler_line") and r.get("tool") and r.get("handler")):
            continue
        fams = {i["rule"].split("_but_")[0] + "_" for i in r["inconsistencies_lenient"]}
        a = r["annotations"]
        for hint, (name, value, fam) in HINTS.items():
            if a.get(name) == value and fam not in fams and not (hint == "destructive" and a.get("readOnlyHint") == "true"):
                g.add((r["lang"], hint))
    return repo, sha, g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--need", type=int, default=15)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--seed", type=int, default=2027)
    ap.add_argument("--scan", default=str(SCAN))
    ap.add_argument("--dest", default=str(DEST))
    ap.add_argument("--list", default=str(LIST))
    ap.add_argument("--exclude-list", nargs="*", default=[], help="repository lists of earlier host sets")
    a = ap.parse_args()
    dest, out_list = Path(a.dest), Path(a.list)
    excluded = {p.name for p in (ROOT / "oracle/work").iterdir()}
    owners = set()
    for key in ("labeling/d_labels_v1/d_eval_40_key.csv", "labeling/round2_v1/round2_20_key.csv",
                "labeling/sample_v1/calibration_30_key.csv"):
        for row in csv.DictReader(open(ROOT / key, encoding="utf-8")):
            owners.add(row["repo"].split("/")[0].lower())
    sample = {r["id"]: r["repo"] for r in csv.DictReader(open(ROOT / "labeling/sample_v1/sample_400_key.csv", encoding="utf-8"))}
    for i in ("341", "287", "71", "372", "272", "318", "293"):  # tri-consistency sample replacements
        owners.add(sample[i].split("/")[0].lower())
    for lst in a.exclude_list:
        for row in csv.DictReader(open(ROOT / lst, encoding="utf-8")):
            excluded.add(row["repo"].replace("/", "__"))
            owners.add(row["repo"].split("/")[0].lower())
    files = sorted(Path(a.scan).glob("*.jsonl"))
    random.Random(a.seed).shuffle(files)
    count, chosen = defaultdict(int), []
    for p in files:
        if p.stem in excluded:
            continue
        repo, sha, g = groups_of(p)
        if not g or repo.split("/")[0].lower() in owners:
            continue
        if all(count[x] >= a.need for x in g):
            continue  # adds nothing that is still needed
        chosen.append((repo, sha, sorted(g)))
        for x in g:
            count[x] += 1
        if len(count) == 6 and all(v >= a.need for v in count.values()):
            break
    print(f"{len(chosen)} repositories; candidates per group: {dict(count)}", flush=True)
    with open(out_list, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["repo", "sha", "groups"])
        for repo, sha, g in chosen:
            w.writerow([repo, sha, " ".join(f"{l}/{h}" for l, h in g)])

    def fetch(item):
        repo, sha, _ = item
        key = repo.replace("/", "__")
        src = dest / key / "src"
        if src.is_dir() and any(src.iterdir()):
            return repo, "cached"
        shutil.rmtree(dest / key, ignore_errors=True)
        src.mkdir(parents=True)
        archive = dest / key / "a.tar.gz"
        try:
            S.download(repo, sha, archive)
            S.extract(archive, src)
            archive.unlink()
            return repo, "ok"
        except Exception as e:  # noqa: BLE001
            shutil.rmtree(dest / key, ignore_errors=True)
            return repo, f"failed: {str(e)[:80]}"

    with ThreadPoolExecutor(a.workers) as ex:
        res = list(ex.map(fetch, chosen))
    bad = [r for r in res if not r[1] in ("ok", "cached")]
    print(f"downloaded {len(res) - len(bad)} of {len(res)}; failed: {bad}")


if __name__ == "__main__":
    main()
