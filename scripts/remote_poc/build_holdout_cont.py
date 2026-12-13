"""Holdout continuation (PROTOCOL_holdout.md, amendment 2).
1. Audit the 43 drawn operations with eligibility.eligible (client identity); ineligible ones are excluded with a reason.
2. Continue the seed-2037 repository order after the repositories already tried, with the original finder followed by
   the eligibility check, per-repository cap 3, the same stratum targets, candidate shuffling with seed 20372,
   at most 80 repositories in total and the original 500 MB total cap.
3. Write holdout/eligibility_audit.jsonl, ops_v2.jsonl, ops_key_v2.jsonl and draw_log_v2.json. The original
   ops.jsonl, ops_key.jsonl and draw_log.json stay unchanged.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_holdout as B  # noqa: E402
from eligibility import eligible  # noqa: E402
from build_ops import window, helper_definition  # noqa: E402

SEED2, MAX_REPOS2 = 20372, 80
MECH = {"GET": "read", "PUT_PATCH": "write_non_additive", "DELETE": "delete"}


def src_of(repo):
    return B.WORK / repo.replace("/", "__") / "src"


def check(repo, row):
    text = (src_of(repo) / row["file"]).read_text(encoding="utf-8", errors="replace")
    return eligible(text, row["code"], row.get("call_expression") or row["code"], row["stratum"])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pop, n_owners = B.population()
    order = random.Random(B.SEED).sample(pop, len(pop))
    log1 = json.load(open(B.OUTD / "draw_log.json", encoding="utf-8"))
    tried = [r["repo"] for r in log1["repos"]]
    assert [r for r, _ in order[:len(tried)]] == tried, "seed order does not reproduce the first draw"
    key1 = [json.loads(x) for x in open(B.OUTD / "ops_key.jsonl", encoding="utf-8")]
    rows1 = {r["op_id"]: r for r in map(json.loads, open(B.OUTD / "ops.jsonl", encoding="utf-8"))}

    audit, keep, fill = [], [], Counter()
    for k in key1:
        ok, why = check(k["repo"], k)
        audit.append({"op_id": k["op_id"], "stratum": k["stratum"], "repo": k["repo"], "file": k["file"], "line": k["line"],
                      "code": k["code"], "eligible": ok, "reason": why, "source": "first draw"})
        if ok:
            keep.append(k)
            fill[k["stratum"]] += 1
    print("first draw eligible", dict(fill))

    rng = random.Random(SEED2)
    total, log2, new = log1["downloaded_bytes"], [], []
    for repo, sha in order[len(tried):]:
        if all(fill[s] >= n for s, n in B.STRATA.items()) or len(tried) + len(log2) >= MAX_REPOS2 or total >= B.MAX_TOTAL:
            break
        d = B.WORK / repo.replace("/", "__")
        arch = B.WORK / f"{repo.replace('/', '__')}.tar.gz"
        try:
            if not (d / "src").exists():
                B.S.download(repo, sha, arch)
                total += arch.stat().st_size
                B.S.extract(arch, d / "src")
                arch.unlink()
        except Exception as e:  # noqa: BLE001
            log2.append({"repo": repo, "sha": sha, "status": f"skipped: {str(e)[:80]}"})
            arch.unlink(missing_ok=True)
            continue
        cands, rejected = [], Counter()
        for c in B.candidates(d / "src"):
            if fill[c["stratum"]] >= B.STRATA[c["stratum"]]:
                continue
            ok, why = check(repo, c)
            if ok:
                cands.append(c)
            else:
                rejected[why.split(" (")[0]] += 1
        rng.shuffle(cands)
        took = []
        for c in cands:
            if len(took) >= B.PER_REPO:
                break
            if fill[c["stratum"]] < B.STRATA[c["stratum"]]:
                fill[c["stratum"]] += 1
                took.append(c | {"repo": repo, "sha": sha})
        new += took
        log2.append({"repo": repo, "sha": sha, "status": "used", "eligible_candidates": len(cands), "taken": len(took),
                     "rejected_by_eligibility": dict(rejected)})
        print(repo, len(cands), len(took), dict(fill), flush=True)

    rows, key = [], []
    for j, o in enumerate(new, start=len(key1)):
        oid = f"h{j:02d}"
        a, removed = window(src_of(o["repo"]) / o["file"], o["line"])
        hname, hdef = helper_definition(src_of(o["repo"]), o["code"])
        rows.append({"op_id": oid, "lang": "python" if o["file"].endswith(".py") else "ts", "context_a": a,
                     "helper": hname, "helper_definition": hdef})
        key.append({"op_id": oid, "stratum": o["stratum"], "repo": o["repo"], "sha": o["sha"], "file": o["file"],
                    "line": o["line"], "code": o["code"], "call_expression": o["call_expression"],
                    "reference": MECH.get(o["stratum"]), "context_lines_removed": removed})
    # replacement record: excluded operations of a stratum map, in order, to new operations of the same stratum
    pool = {s: [k["op_id"] for k in key if k["stratum"] == s] for s in B.STRATA}
    for a in audit:
        if not a["eligible"]:
            a["replacement"] = pool[a["stratum"]].pop(0) if pool[a["stratum"]] else None
    for k in key:
        audit.append({"op_id": k["op_id"], "stratum": k["stratum"], "repo": k["repo"], "file": k["file"], "line": k["line"],
                      "code": k["code"], "eligible": True, "reason": "passed eligibility check", "source": "continuation"})

    all_key = keep + key
    all_rows = [rows1[k["op_id"]] for k in keep] + rows
    rng.shuffle(all_rows)
    with open(B.OUTD / "eligibility_audit.jsonl", "w", encoding="utf-8") as f:
        for a in audit:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    with open(B.OUTD / "ops_v2.jsonl", "w", encoding="utf-8") as f:
        for r in all_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(B.OUTD / "ops_key_v2.jsonl", "w", encoding="utf-8") as f:
        for k in all_key:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    json.dump({"owners_excluded": n_owners, "population_repos": len(pop), "first_draw_repos": len(tried),
               "continuation": log2, "fill": fill, "targets": B.STRATA, "downloaded_bytes_total": total},
              open(B.OUTD / "draw_log_v2.json", "w", encoding="utf-8"), indent=1)
    print("fill", dict(fill), "repos tried", len(tried) + len(log2), "MB", round(total / 2**20))


if __name__ == "__main__":
    main()
