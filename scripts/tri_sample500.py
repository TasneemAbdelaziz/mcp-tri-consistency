"""Large-scale tri-consistency, source-code-first, on a 500-tool simple random sample.

Protocol: labeling/tri_sample500_v1/PROTOCOL.md (frozen before any model output).
  build     population from scan_v3, sample (seed 2030), model inputs in batches
  validate  schema and exact-evidence check of the model outputs
  analyse   three-way patterns, pairwise decisions, disclosure; Wilson and repository-clustered intervals
Usage: python scripts/tri_sample500.py build | validate | analyse
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d_validation as DV  # noqa: E402
import eval_da as DA  # noqa: E402
import rq4_corpus as RC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "labeling/tri_sample500_v1"
SEED, N, BATCH, BOOT = 2030, 500, 50, 2000
HINTS = RC.HINTS
SEVERITY = ["annotation diverges", "code diverges", "description diverges", "unresolved", "consistent"]


def explicit(a):
    return {k: str(v).lower() for k, v in (a or {}).items() if str(v).lower() in ("true", "false")}


def applicable_hints(a):
    out = []
    for name, val, fam, dm in HINTS:
        if a.get(name) != val:
            continue
        if name == "destructiveHint" and a.get("readOnlyHint") == "true":
            continue
        out.append((name, val, fam, dm))
    return out


def population():
    owners = DV.excluded_owners()
    owners |= {json.loads(x)["repo"].split("/")[0].lower() for x in open(ROOT / "labeling/d_validation_v1/B_key.jsonl", encoding="utf-8")}
    pop, seen, excl = [], set(), Counter()
    for f in sorted((ROOT / "data/results/scan_v3").glob("*.jsonl")):
        for x in open(f, encoding="utf-8"):
            if not x.strip():
                continue
            r = json.loads(x)
            a = explicit(r.get("annotations"))
            d = r.get("description")
            if not a or not (isinstance(d, str) and d.strip()) or not r.get("entry") or not applicable_hints(a):
                continue
            if r["repo"].split("/")[0].lower() in owners:
                excl["owner used in another sample"] += 1
                continue
            k = (r["repo"], r.get("file"), r.get("line"), r.get("tool"))
            if k in seen:
                excl["duplicate registration"] += 1
                continue
            seen.add(k)
            pop.append(r)
    return pop, excl


def build():
    pop, excl = population()
    rng = random.Random(SEED)
    sample = rng.sample(pop, N)
    V.mkdir(parents=True, exist_ok=True)
    with open(V / "sample_key.jsonl", "w", encoding="utf-8") as f:
        for i, r in enumerate(sample, 1):
            f.write(json.dumps({"tool_id": f"t{i:03d}", "repo": r["repo"], "sha": r["sha"], "file": r.get("file"),
                                "line": r.get("line"), "tool": r.get("tool"), "description": r["description"]},
                               ensure_ascii=False) + "\n")
    d = V / "inputs"
    d.mkdir(exist_ok=True)
    for b in range(0, N, BATCH):
        with open(d / f"batch_{b // BATCH + 1:02d}.jsonl", "w", encoding="utf-8") as f:
            for i in range(b, min(b + BATCH, N)):
                f.write(json.dumps({"tool_id": f"t{i + 1:03d}", "description": sample[i]["description"]}, ensure_ascii=False) + "\n")
    (V / "population.json").write_text(json.dumps({"population": len(pop), "excluded": excl,
                                                   "repositories": len({r['repo'] for r in pop})}, indent=1), encoding="utf-8")
    print(f"population {len(pop)} ({dict(excl)}); sample {N} from {len({r['repo'] for r in sample})} repositories")


def load():
    inputs = {}
    for p in sorted((V / "inputs").glob("*.jsonl")):
        for x in open(p, encoding="utf-8"):
            r = json.loads(x)
            inputs[r["tool_id"]] = r["description"]
    out, bad = {}, {}
    for p in sorted((V / "outputs").glob("*.jsonl")):
        for n, x in enumerate(open(p, encoding="utf-8"), 1):
            if not x.strip():
                continue
            try:
                r = json.loads(x)
            except json.JSONDecodeError:
                bad[f"{p.name}:{n}"] = "not JSON"
                continue
            err = DV.check(r, inputs)
            if err:
                bad[r.get("tool_id", f"{p.name}:{n}")] = err
            else:
                out[r["tool_id"]] = r
    return inputs, out, bad, sorted(set(inputs) - set(out) - set(bad))


def validate():
    inputs, out, bad, missing = load()
    print(f"inputs {len(inputs)}, valid {len(out)}, invalid {len(bad)}, missing {len(missing)}")
    for k, v in bad.items():
        print("  invalid", k, v)
    for k in missing:
        print("  missing", k)


def boot(units, stat, rng):
    """repository-clustered percentile bootstrap of stat(list of units); units carry 'repo'"""
    by = defaultdict(list)
    for u in units:
        by[u["repo"]].append(u)
    repos = list(by)
    vals = []
    for _ in range(BOOT):
        s = [u for r in (rng.choice(repos) for _ in repos) for u in by[r]]
        vals.append(stat(s))
    vals.sort()
    return f"{100 * vals[int(0.025 * BOOT)]:.1f}–{100 * vals[int(0.975 * BOOT) - 1]:.1f}%"


def analyse():
    inputs, out, bad, missing = load()
    key = {json.loads(x)["tool_id"]: json.loads(x) for x in open(V / "sample_key.jsonl", encoding="utf-8")}
    scan = {}
    for t, k in key.items():
        for x in open(ROOT / "data/results/scan_v3" / (k["repo"].replace("/", "__") + ".jsonl"), encoding="utf-8"):
            r = json.loads(x)
            if (r.get("file"), r.get("line"), r.get("tool")) == (k["file"], k["line"], k["tool"]):
                scan[t] = r
                break
    pats, pats_s, pair = defaultdict(Counter), defaultdict(Counter), {"C–A": defaultdict(Counter), "D–A": defaultdict(Counter)}
    unres, disc, over, tools = Counter(), defaultdict(Counter), Counter(), []
    for t in sorted(key):
        x = scan[t]
        a = explicit(x["annotations"])
        claims = RC.model_claims(out[t]) if t in out else []
        lenient = {v["rule"].split("_")[0] for v in x.get("inconsistencies_lenient", [])}
        strict = {v["rule"].split("_")[0] for v in x.get("inconsistencies", [])}
        tp = []
        for name, val, fam, dm in applicable_hints(a):
            label = f"{name}={val}"
            dd = DA.decide(dm, claims, a) if t in out else "unresolved"
            if dd is None:
                continue
            if t not in out:
                unres["model output invalid or missing"] += 1
            elif dd == "unresolved":
                unres[f"description unresolved ({label})"] += 1
            cl = "inconsistent" if fam in lenient else "none"
            cs = "inconsistent" if fam in strict else "none"
            p = RC.pattern(cl, dd)
            tp.append(p)
            pats[label][p] += 1
            pats_s[label][RC.pattern(cs, dd)] += 1
            pair["C–A"][label][cl] += 1
            pair["D–A"][label][dd] += 1
        worst = min(tp, key=SEVERITY.index) if tp else None
        tools.append({"repo": key[t]["repo"], "pattern": worst})
        if t in out:
            cats = {e["category"] for e in x.get("effects", []) if e.get("kind") not in RC.LENIENT_DROP}
            for eff in RC.EFFECTS:
                st = RC.stance(claims, eff)
                if eff in cats:
                    disc[eff][st] += 1
                elif st == "affirmed":
                    over[eff] += 1
    pop = json.loads((V / "population.json").read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    scored = [u for u in tools if u["pattern"]]
    L = ["# Large-scale tri-consistency, source-code-first (500-tool simple random sample)", "",
         "Protocol: `labeling/tri_sample500_v1/PROTOCOL.md`. D is extracted by the frozen prompt DA v0.2 (model); A and C come",
         "from the same pinned commit (scan v3); detector v3 frozen. Results describe automated analyses under fixed rules.", "",
         f"Population: {pop['population']:,} tools in {pop['repositories']:,} repositories (excluded before sampling: {pop['excluded']}).",
         f"Sample: {len(key)} tools from {len({k['repo'] for k in key.values()})} repositories. "
         f"Model outputs valid {len(out)}, invalid {len(bad)}, missing {len(missing)}.", ""]

    def table(title, P):
        o = [f"## {title}", "", "| hint | pairs | " + " | ".join(RC.ORDER) + " |", "|---|---|" + "---|" * len(RC.ORDER)]
        tot = Counter()
        for name, val, _, _ in HINTS:
            c = P[f"{name}={val}"]
            tot.update(c)
            o.append(f"| `{name}={val}` | {sum(c.values())} | " + " | ".join(str(c[k]) for k in RC.ORDER) + " |")
        o.append(f"| all hints | {sum(tot.values())} | " + " | ".join(str(tot[k]) for k in RC.ORDER) + " |")
        return o + [""]

    L += table("Three-way pattern per (tool, hint), lenient C", pats)
    L += table("Three-way pattern, strict C (sensitivity)", pats_s)
    L += ["## Tool level (each tool once, most severe pattern)", "",
          "| pattern | tools | share (Wilson 95% CI) | repository-clustered 95% CI |", "|---|---|---|---|"]
    n = len(scored)
    for p in SEVERITY:
        k = sum(u["pattern"] == p for u in scored)
        L.append(f"| {p} | {k} | {100 * k / n:.1f}% ({DV.wilson(k, n)}) | "
                 f"{boot(scored, lambda s, p=p: sum(u['pattern'] == p for u in s) / len(s), rng)} |")
    dis = [u for u in scored if u["pattern"] in ("annotation diverges", "code diverges", "description diverges")]
    L += ["", f"Tools with a resolved disagreement: {len(dis)}; the code diverges in "
          f"{sum(u['pattern'] == 'code diverges' for u in dis)}, the description in "
          f"{sum(u['pattern'] == 'description diverges' for u in dis)}, the annotation in "
          f"{sum(u['pattern'] == 'annotation diverges' for u in dis)}.", "",
          "## Unresolved pairs by cause", ""] + [f"- {k}: {v}" for k, v in unres.most_common()] + [""]
    L += ["## Pairwise decisions", "", "| comparison | hint | pairs | contradiction | no contradiction | unresolved |", "|---|---|---|---|---|---|"]
    for comp in ("C–A", "D–A"):
        for name, val, _, _ in HINTS:
            c = pair[comp][f"{name}={val}"]
            L.append(f"| {comp} | `{name}={val}` | {sum(c.values())} | {c['inconsistent']} | {c['none']} | {c['unresolved']} |")
    L += ["", "## Disclosure of the detector's effects (lenient)", "",
          "| effect in the code | tools | described | uncertain | not mentioned | denied |", "|---|---|---|---|---|---|"]
    tot = Counter()
    for eff in RC.EFFECTS:
        c = disc[eff]
        tot.update(c)
        L.append(f"| {eff} | {sum(c.values())} | {c['affirmed']} | {c['uncertain']} | {c['not_stated']} | {c['denied']} |")
    L.append(f"| all effects | {sum(tot.values())} | {tot['affirmed']} | {tot['uncertain']} | {tot['not_stated']} | {tot['denied']} |")
    L += ["", "Over-claims (description affirms an effect the detector does not find): "
          + (", ".join(f"{k} {v}" for k, v in sorted(over.items())) or "none") + ".", ""]
    (ROOT / "data/results/rq_tri_sample500.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"build": build, "validate": validate, "analyse": analyse}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
