"""Extended model: C–D contradiction rules (CD1–CD5), tested on a new independent 500-tool sample.

Protocol: labeling/cd_v1/PROTOCOL.md (frozen before the sample is drawn and before any verdict).
  build     population of the 500-tool protocol minus the first sample's repositories; SRS of 500, seed 2032; inputs
  validate  schema and exact-evidence check of the model outputs
  analyse   frozen 500-tool analysis repeated on the new sample (-> rq_tri_sample500b.md), and C–D verdicts on the
            new sample (primary) and on the first sample (post hoc) (-> rq_cd_extended.md)
Usage: python scripts/cd_extended.py build | validate | analyse
"""
import inspect
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d_validation as DV  # noqa: E402
import rq4_corpus as RC  # noqa: E402
import tri_sample500 as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
V1 = ROOT / "labeling/tri_sample500_v1"
V2 = ROOT / "labeling/cd_v1/sample_b"
SEED = 2032
FIRST = {json.loads(x)["repo"] for x in open(V1 / "sample_key.jsonl", encoding="utf-8")}


def use(v, seed):
    T.V, T.SEED = v, seed


_population = T.population


def population_b():
    pop, excl = _population()
    keep = [r for r in pop if r["repo"] not in FIRST]
    excl["repository of the first 500-tool sample"] = len(pop) - len(keep)
    return keep, excl


def build():
    use(V2, SEED)
    T.population = population_b
    T.build()


def validate():
    use(V2, SEED)
    T.validate()


def matches(claim, effs):
    e = claim["effect"]
    found = [x for x in effs if x["category"] == e]
    if e == "write" and claim.get("mode") in ("modifying", "overwrite"):
        found = [x for x in found if x.get("mode") in ("modifying", "overwrite")]
    if e == "network" and claim.get("interaction_domain") == "open":
        found = [x for x in found if x.get("world") == "open"]
    return bool(found)


def cd_verdicts(v):
    """[(tool_id, repo, effect, verdict, detail)] for every tool of the sample in folder v"""
    use(v, SEED if v == V2 else 2030)
    inputs, out, bad, missing = T.load()
    key = {json.loads(x)["tool_id"]: json.loads(x) for x in open(v / "sample_key.jsonl", encoding="utf-8")}
    rows = []
    for t in sorted(key):
        k = key[t]
        for x in open(ROOT / "data/results/scan_v3" / (k["repo"].replace("/", "__") + ".jsonl"), encoding="utf-8"):
            r = json.loads(x)
            if (r.get("file"), r.get("line"), r.get("tool")) == (k["file"], k["line"], k["tool"]):
                break
        effs = [e for e in r.get("effects", []) if e.get("kind") not in RC.LENIENT_DROP]
        cats = {e["category"] for e in effs}
        claims = [c for c in (out[t]["claims"] if t in out else []) if c.get("actor") in (None, "tool")]
        for e in RC.EFFECTS:
            mine = [c for c in claims if c["effect"] == e]
            aff = [c for c in mine if c["polarity"] == "affirmed"]
            den = [c for c in mine if c["polarity"] == "denied"]
            unc = [c for c in mine if c["polarity"] == "uncertain"]
            det = e in cats
            if t not in out:
                v_ = ("CD5", "model output invalid or missing") if det else None
            elif den and det:
                unc_den = [c for c in den if not c.get("condition")]
                if any(matches(c, effs) for c in unc_den):
                    v_ = ("CD1", "denial contradicted by a detected effect")
                elif unc_den:
                    v_ = ("CD5", "denial does not match the detected effect")
                else:
                    v_ = ("CD5", "conditional denial")
            elif aff and det:
                v_ = ("CD3", "agreement")
            elif aff:
                v_ = ("CD5", "affirmed, not detected (absence not established)")
            elif unc and det:
                v_ = ("CD5", "uncertain claim")
            elif det:
                v_ = ("CD4", "undisclosed")
            elif den:
                v_ = ("none", "denied, not detected")
            else:
                v_ = None
            if v_:
                rows.append((t, k["repo"], e, v_[0], v_[1]))
    return rows


def tool_patterns(v, seed):
    """frozen tool-level pattern per tool (same rules as tri_sample500.analyse)"""
    use(v, seed)
    inputs, out, bad, missing = T.load()
    key = {json.loads(x)["tool_id"]: json.loads(x) for x in open(v / "sample_key.jsonl", encoding="utf-8")}
    import eval_da as DA
    res = {}
    for t in sorted(key):
        k = key[t]
        for x in open(ROOT / "data/results/scan_v3" / (k["repo"].replace("/", "__") + ".jsonl"), encoding="utf-8"):
            r = json.loads(x)
            if (r.get("file"), r.get("line"), r.get("tool")) == (k["file"], k["line"], k["tool"]):
                break
        a = T.explicit(r["annotations"])
        claims = RC.model_claims(out[t]) if t in out else []
        lenient = {x["rule"].split("_")[0] for x in r.get("inconsistencies_lenient", [])}
        tp = []
        for name, val, fam, dm in T.applicable_hints(a):
            dd = DA.decide(dm, claims, a) if t in out else "unresolved"
            if dd is None:
                continue
            tp.append(RC.pattern("inconsistent" if fam in lenient else "none", dd))
        res[t] = min(tp, key=T.SEVERITY.index) if tp else None
    return res


def section(title, v, seed):
    rows = cd_verdicts(v)
    pats = tool_patterns(v, seed)
    repo_of = {t: r for t, r, *_ in rows}
    key = {json.loads(x)["tool_id"]: json.loads(x)["repo"] for x in open(v / "sample_key.jsonl", encoding="utf-8")}
    L = [f"## {title}", "", "| effect | CD1 contradiction | CD3 agreement | CD4 undisclosed | CD5 unresolved | denied, not detected |",
         "|---|---|---|---|---|---|"]
    tot = Counter()
    for e in RC.EFFECTS:
        c = Counter(r[3] for r in rows if r[2] == e)
        tot.update(c)
        L.append(f"| {e} | {c['CD1']} | {c['CD3']} | {c['CD4']} | {c['CD5']} | {c['none']} |")
    L.append(f"| all effects | {tot['CD1']} | {tot['CD3']} | {tot['CD4']} | {tot['CD5']} | {tot['none']} |")
    det = Counter(r[4] for r in rows if r[3] == "CD5")
    L += ["", "CD5 by reason: " + ", ".join(f"{k} {n}" for k, n in det.most_common()) + ".", ""]
    cd1 = {r[0] for r in rows if r[3] == "CD1"}
    units = [{"repo": key[t], "x": t in cd1} for t in key]
    rng = random.Random(seed)
    n = len(units)
    k = len(cd1)
    T.BOOT = 2000
    ci = T.boot(units, lambda s: sum(u["x"] for u in s) / len(s), rng)
    L += [f"Tools with a C–D contradiction (CD1): {k} of {n} ({100 * k / n:.1f}%, Wilson {DV.wilson(k, n)}, clustered {ci}).", "",
          "| frozen tool-level pattern | tools | with a C–D contradiction |", "|---|---|---|"]
    for p in T.SEVERITY:
        sel = [t for t in key if pats.get(t) == p]
        L.append(f"| {'no detected divergence' if p == 'consistent' else p} | {len(sel)} | {sum(t in cd1 for t in sel)} |")
    sel = [t for t in key if pats.get(t) is None]
    if sel:
        L.append(f"| no applicable pair | {len(sel)} | {sum(t in cd1 for t in sel)} |")
    only = [t for t in cd1 if pats.get(t) in ("consistent", "unresolved", None)]
    L += ["", f"C–D only (CD1 and no hint-based divergence): {len(only)} tools.", ""]
    return L


def analyse():
    use(V2, SEED)
    src = inspect.getsource(T.analyse).replace("rq_tri_sample500.md", "rq_tri_sample500b.md").replace(
        "# Large-scale tri-consistency, source-code-first (500-tool simple random sample)",
        "# Independent replication: second 500-tool simple random sample (seed 2032)").replace(
        "Protocol: `labeling/tri_sample500_v1/PROTOCOL.md`", "Protocol: `labeling/cd_v1/PROTOCOL.md` (analysis of `labeling/tri_sample500_v1/PROTOCOL.md`)")
    ns = dict(vars(T))
    exec(src, ns)
    ns["analyse"]()
    L = ["# Extended model: C–D contradiction rules (CD1–CD5)", "",
         "Protocol: `labeling/cd_v1/PROTOCOL.md`. Static C (detector v3 lenient) never establishes absence, so CD2 does not fire.", ""]
    L += section("New independent sample (seed 2032), primary", V2, SEED)
    L += section("First 500-tool sample (seed 2030), post hoc", V1, 2030)
    (ROOT / "data/results/rq_cd_extended.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"build": build, "validate": validate, "analyse": analyse}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
