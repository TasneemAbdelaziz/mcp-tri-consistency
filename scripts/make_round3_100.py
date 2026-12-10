"""Round 3: 100 new tools labeled independently by two annotators (code and description).

Protocol: labeling/round3_v1/PROTOCOL.md (frozen before the tools are drawn).
Population: the tri-consistency population of labeling/tri_sample500_v1/PROTOCOL.md (scan v3; A, D, C and an
applicable hint; owners of the development set, evaluation set and validation set B excluded), minus the tools of
samples a and b. Strata: applicable hint x frozen detector v3 lenient finding for that hint (6 strata).
Sizes 17,17,17,17,16,16; one tool per owner; seed 2034. Each stratum is split into wave 1 and wave 2,
so wave 1 alone (50 tools) is a complete stratified sample.

Outputs in labeling/round3_v1/:
  d_round3_w{1,2}_{tasneem,menna}.xlsx    description sheets (as round 2)
  c_round3_w{1,2}_{tasneem,menna}.xlsx    code sheets (as round 2)
  round3_key.csv                          stratum, wave, stratum size (do not open while labeling)
  model_inputs.jsonl                      tool_id + description, for the frozen prompt DA v0.2
Usage: python scripts/make_round3_100.py
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tri_sample500 as T  # noqa: E402
from make_adjudication_40 import NOTES_TEMPLATE  # noqa: E402
from make_d_labeling import write_sheet  # noqa: E402
from make_labeling_sample import annotator_row, write_xlsx  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "labeling/round3_v1"
SEED = 2034
STRATA = [(h, f) for h in ("readOnlyHint", "destructiveHint", "openWorldHint") for f in ("flagged", "not flagged")]
SIZES = [17, 17, 17, 17, 16, 16]


def sample_keys(v):
    return {(r["repo"], r["file"], r["line"], r["tool"])
            for r in map(json.loads, open(v / "sample_key.jsonl", encoding="utf-8"))}


def strata_of(r):
    lenient = {v["rule"].split("_")[0] for v in r.get("inconsistencies_lenient", [])}
    return [(name, "flagged" if fam in lenient else "not flagged")
            for name, val, fam, dm in T.applicable_hints(T.explicit(r["annotations"]))]


def main():
    pop, excl = T.population()
    used = sample_keys(ROOT / "labeling/tri_sample500_v1") | sample_keys(ROOT / "labeling/cd_v1/sample_b")
    pop = [r for r in pop if (r["repo"], r.get("file"), r.get("line"), r.get("tool")) not in used]
    pools = defaultdict(list)
    for r in pop:
        for s in strata_of(r):
            pools[s].append(r)
    rng = random.Random(SEED)
    owners, picked = set(), []
    for s, n in zip(STRATA, SIZES):
        pool = sorted(pools[s], key=lambda r: (r["repo"], r["file"], r["line"], r["tool"]))
        rng.shuffle(pool)
        got = []
        for r in pool:
            o = r["repo"].split("/")[0].lower()
            if len(got) == n:
                break
            if o in owners or any(r is p[0] for p in picked):
                continue
            owners.add(o)
            got.append(r)
        if len(got) < n:
            raise SystemExit(f"stratum {s}: only {len(got)} tools")
        half = (n + 1) // 2
        picked += [(r, s, 1 if i < half else 2, len(pools[s])) for i, r in enumerate(got)]
    rng.shuffle(picked)
    OUT.mkdir(parents=True, exist_ok=True)
    ids = {id(p[0]): f"r3_{i:03d}" for i, p in enumerate(picked, 1)}
    for wave in (1, 2):
        sel = [p for p in picked if p[2] == wave]
        tools = [(ids[id(r)], r["repo"], r["tool"], r["description"]) for r, *_ in sel]
        rows = []
        for n, (r, *_) in enumerate(sel, 1):
            row = annotator_row(n, r)
            row["id"] = ids[id(r)]
            row["notes"] = NOTES_TEMPLATE
            rows.append(row)
        for who in ("tasneem", "menna"):
            write_sheet(OUT / f"d_round3_w{wave}_{who}.xlsx", tools)
            write_xlsx(OUT / f"c_round3_w{wave}_{who}.xlsx", rows, f"c_round3_w{wave}")
    with open(OUT / "round3_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tool_id", "repo", "sha", "file", "line", "tool", "language", "stratum_hint", "stratum_detector",
                    "wave", "stratum_population", "all_strata"])
        for r, s, wave, npop in sorted(picked, key=lambda p: ids[id(p[0])]):
            w.writerow([ids[id(r)], r["repo"], r["sha"], r["file"], r["line"], r["tool"], r["lang"], s[0], s[1], wave,
                        npop, "; ".join(f"{a}:{b}" for a, b in strata_of(r))])
    with open(OUT / "model_inputs.jsonl", "w", encoding="utf-8") as f:
        for r, *_ in sorted(picked, key=lambda p: ids[id(p[0])]):
            f.write(json.dumps({"tool_id": ids[id(r)], "description": r["description"]}, ensure_ascii=False) + "\n")
    print(f"population {len(pop)} tools; strata sizes", {f"{a}/{b}": len(pools[(a, b)]) for a, b in STRATA})
    print(f"picked {len(picked)} tools, {len({p[0]['repo'] for p in picked})} repositories, "
          f"{len(owners)} owners; waves", dict(Counter(p[2] for p in picked)),
          "; languages", dict(Counter(p[0]["lang"] for p in picked)))


if __name__ == "__main__":
    main()
