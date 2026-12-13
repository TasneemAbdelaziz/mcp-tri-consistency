"""Holdout of the remote-effect PoC (protocol: scripts/remote_poc/PROTOCOL_holdout.md).
Draw repositories (seed 2037, one per owner, excluding every owner used before), download each at the scan's pinned
commit (archive cap 25 MB, total cap 500 MB, at most 40 repositories), find candidate remote calls with one fixed
finder, fill the strata (at most 3 operations per repository). Writes data/results/remote_poc/holdout/.
"""
import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).parent))
import scan_repos as S  # noqa: E402
import d_validation as DV  # noqa: E402
from build_ops import verb_reference, call_expression, window, helper_definition, HIDE, COMMENT, DEFINITION  # noqa: E402

SEED = 2037
OUTD = ROOT / "data/results/remote_poc/holdout"
WORK = ROOT / "data/tmp/remote_holdout"
STRATA = {"GET": 15, "PUT_PATCH": 10, "DELETE": 10, "POST": 15, "SDK": 10}
MAX_REPOS, MAX_TOTAL, PER_REPO = 40, 500 * 1024 * 1024, 3
S.MAX_ARCHIVE = 25 * 1024 * 1024
EXT = {".ts", ".tsx", ".js", ".mjs", ".cjs", ".py"}
SKIP = {"node_modules", "dist", "build", ".git", "test", "tests", "__tests__", "vendor", "examples", "example", "docs"}
HTTP_CALL = re.compile(r"""\bfetch\s*\(|\baxios\s*(\.\w+)?\s*\(|\bgot\s*(\.\w+)?\s*\(|\b(requests|httpx|session|aiohttp)\.\w+\(|"""
                       r"""\b\w*(client|http|api|request|req|session)\w*\.(get|post|put|patch|delete|request)\s*(<[^>]*>)?\(|"""
                       r"""\b\w*(request|fetch|call|send|http|api)\w*\s*(<[^>]*>)?\(\s*["'](GET|POST|PUT|PATCH|DELETE)["']""", re.I)
SDK_CALL = re.compile(r"\b\w*(client|sdk|supabase|stripe|octokit|notion|slack|linear|graph|service)\w*(\.\w+)+\s*\(", re.I)
HTTP_VERB = {"GET": re.compile(r"""["']GET["']|\.get\s*(<[^>]*>)?\(\s*[`'"]""", re.I),
             "PUT_PATCH": re.compile(r"""["'](PUT|PATCH)["']|\.(put|patch)\s*(<[^>]*>)?\(""", re.I),
             "DELETE": re.compile(r"""["']DELETE["']|\.delete\s*(<[^>]*>)?\(\s*[`'"]""", re.I),
             "POST": re.compile(r"""["']POST["']|\.post\s*(<[^>]*>)?\(""", re.I)}


def used_owners():
    o = DV.excluded_owners()
    o |= {json.loads(x)["repo"].split("/")[0].lower() for x in open(ROOT / "labeling/d_validation_v1/B_key.jsonl", encoding="utf-8")}
    for v in ("labeling/tri_sample500_v1", "labeling/cd_v1/sample_b", "labeling/tri_sample_c_v1"):
        o |= {json.loads(x)["repo"].split("/")[0].lower() for x in open(ROOT / v / "sample_key.jsonl", encoding="utf-8")}
    o |= {r["repo"].split("/")[0].lower() for r in csv.DictReader(open(ROOT / "labeling/round3_v1/round3_key.csv", encoding="utf-8"))}
    o |= {json.loads(x)["repo"].split("/")[0].lower() for x in open(ROOT / "labeling/disagreement_v1/cases_key.jsonl", encoding="utf-8")}
    o |= {p.name.split("__")[0].lower() for d in ("data/tmp/bottomup_poc", "data/tmp/disagreement_work", "data/tmp/round2_sources")
          for p in (ROOT / d).glob("*__*")}
    return o


def population():
    owners, repos = used_owners(), {}
    for f in sorted((ROOT / "data/results/scan_v3").glob("*.jsonl")):
        for x in open(f, encoding="utf-8"):
            if not x.strip():
                continue
            r = json.loads(x)
            if not r.get("entry") or not r.get("sha") or r["repo"].split("/")[0].lower() in owners:
                continue
            repos.setdefault(r["repo"].split("/")[0].lower(), set()).add((r["repo"], r["sha"]))
    return [sorted(v)[0] for _, v in sorted(repos.items())], len(owners)


NOT_REMOTE = re.compile(r"\.(end|close|aclose|connect|disconnect|destroy|dispose|getConfig|config|health|ping|on|off|once|"
                        r"emit|map|filter|forEach|reduce|find|some|every|removeChannel|channel|subscribe|unsubscribe|"
                        r"toString|toJSON|log|debug|info|warn|error)\s*\(")


def stratum(expr, line):
    if HTTP_CALL.search(line) or any(p.search(expr) for p in HTTP_VERB.values()) and HTTP_CALL.search(expr):
        for s in ("DELETE", "PUT_PATCH", "GET", "POST"):
            if HTTP_VERB[s].search(expr):
                return s
        return None  # HTTP call whose verb is not visible: not in any stratum
    if (SDK_CALL.search(line) and re.search(r"\bawait\b", line) and not NOT_REMOTE.search(line)
            and verb_reference(expr) is None and not re.search(r"\.(get|post|put|patch|delete|request)\s*\(", line)):
        return "SDK"
    return None


def candidates(src):
    out = []
    for p in sorted(src.rglob("*")):
        if p.suffix not in EXT or not p.is_file() or any(s in p.parts for s in SKIP) or ".test." in p.name or ".spec." in p.name:
            continue
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, t in enumerate(lines, 1):
            if COMMENT.match(t) or DEFINITION.match(t) or HIDE.search(t) or len(t) > 300:
                continue
            if not (HTTP_CALL.search(t) or SDK_CALL.search(t)):
                continue
            expr = call_expression(p, i)
            s = stratum(expr, t)
            if s:
                out.append({"file": p.relative_to(src).as_posix(), "line": i, "code": t.strip(), "stratum": s, "call_expression": expr})
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pop, n_owners = population()
    rng = random.Random(SEED)
    order = rng.sample(pop, len(pop))
    fill, ops, log, total = Counter(), [], [], 0
    WORK.mkdir(parents=True, exist_ok=True)
    for repo, sha in order:
        if all(fill[s] >= n for s, n in STRATA.items()) or len(log) >= MAX_REPOS or total >= MAX_TOTAL:
            break
        d = WORK / repo.replace("/", "__")
        arch = WORK / f"{repo.replace('/', '__')}.tar.gz"
        try:
            if not (d / "src").exists():
                S.download(repo, sha, arch)
                total += arch.stat().st_size
                S.extract(arch, d / "src")
                arch.unlink()
        except Exception as e:  # noqa: BLE001
            log.append({"repo": repo, "sha": sha, "status": f"skipped: {str(e)[:80]}"})
            arch.unlink(missing_ok=True)
            continue
        cands = [c for c in candidates(d / "src") if fill[c["stratum"]] < STRATA[c["stratum"]]]
        rng.shuffle(cands)
        took = []
        for c in cands:
            if len(took) >= PER_REPO:
                break
            if fill[c["stratum"]] < STRATA[c["stratum"]]:
                fill[c["stratum"]] += 1
                took.append(c | {"repo": repo, "sha": sha})
        ops += took
        log.append({"repo": repo, "sha": sha, "status": "used", "candidates": len(cands), "taken": len(took)})
        print(repo, len(cands), len(took), dict(fill), flush=True)
    OUTD.mkdir(parents=True, exist_ok=True)
    rows, key = [], []
    for j, o in enumerate(ops):
        oid = f"h{j:02d}"
        src = WORK / o["repo"].replace("/", "__") / "src"
        a, removed = window(src / o["file"], o["line"])
        hname, hdef = helper_definition(src, o["code"])
        rows.append({"op_id": oid, "lang": "python" if o["file"].endswith(".py") else "ts", "context_a": a,
                     "helper": hname, "helper_definition": hdef})
        mech = o["stratum"] in ("GET", "PUT_PATCH", "DELETE")
        key.append({"op_id": oid, "stratum": o["stratum"], "repo": o["repo"], "sha": o["sha"], "file": o["file"], "line": o["line"],
                    "code": o["code"], "call_expression": o["call_expression"],
                    "reference": {"GET": "read", "PUT_PATCH": "write_non_additive", "DELETE": "delete"}.get(o["stratum"]) if mech else None,
                    "context_lines_removed": removed})
    order2 = list(range(len(rows)))
    rng.shuffle(order2)
    with open(OUTD / "ops.jsonl", "w", encoding="utf-8") as f:
        for i in order2:
            f.write(json.dumps(rows[i], ensure_ascii=False) + "\n")
    with open(OUTD / "ops_key.jsonl", "w", encoding="utf-8") as f:
        for k in key:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    json.dump({"owners_excluded": n_owners, "population_repos": len(pop), "repos": log, "fill": fill,
               "downloaded_bytes": total}, open(OUTD / "draw_log.json", "w", encoding="utf-8"), indent=1)
    print("population", len(pop), "fill", dict(fill), "repos tried", len(log), "MB", round(total / 2**20))


if __name__ == "__main__":
    main()
