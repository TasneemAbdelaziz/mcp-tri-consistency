"""Post-hoc analyses of the 500-tool source-code-first sample (defined AFTER the frozen results were seen).

Not part of the frozen protocol (labeling/tri_sample500_v1/PROTOCOL.md); reported as post hoc.
Inputs are the frozen model outputs and the v3 scan, unchanged; no detector or rule is modified.
  1. Description-witnessed detection: for tools whose description affirms an effect of the tool,
     does detector v3 (lenient) find that effect in the code?  What does it find otherwise?
  2. C effects behind the 'description diverges' pairs of destructiveHint=false.
Usage: python scripts/tri_sample500_posthoc.py   -> data/results/rq_tri_sample500_posthoc.md
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d_validation as DV  # noqa: E402
import eval_da as DA  # noqa: E402
import rq4_corpus as RC  # noqa: E402
import tri_sample500 as T  # noqa: E402


def c_class(effs, eff):
    cats = {e["category"] for e in effs}
    if eff in cats:
        return "detector finds the effect"
    if not effs:
        return "detector finds no effect at all"
    if cats == {"network"}:
        return "detector finds network access only"
    return "detector finds other effects only"


def main():
    inputs, out, bad, missing = T.load()
    key = {json.loads(x)["tool_id"]: json.loads(x) for x in open(T.V / "sample_key.jsonl", encoding="utf-8")}
    wit = {e: Counter() for e in RC.EFFECTS}
    div = Counter()
    for t in sorted(key):
        k = key[t]
        for x in open(T.ROOT / "data/results/scan_v3" / (k["repo"].replace("/", "__") + ".jsonl"), encoding="utf-8"):
            r = json.loads(x)
            if (r.get("file"), r.get("line"), r.get("tool")) == (k["file"], k["line"], k["tool"]):
                break
        claims = RC.model_claims(out[t])
        effs = [e for e in r.get("effects", []) if e.get("kind") not in RC.LENIENT_DROP]
        for eff in RC.EFFECTS:
            if RC.stance(claims, eff) == "affirmed":
                wit[eff][c_class(effs, eff)] += 1
        a = T.explicit(r["annotations"])
        lenient = {v["rule"].split("_")[0] for v in r.get("inconsistencies_lenient", [])}
        for name, val, fam, dm in T.applicable_hints(a):
            if name != "destructiveHint" or fam in lenient:
                continue
            if DA.decide(dm, claims, a) == "inconsistent":
                cats = {e["category"] for e in effs}
                if not effs:
                    div["detector finds no effect at all"] += 1
                elif cats == {"network"}:
                    div["detector finds network access only"] += 1
                elif "write" in cats:
                    div["detector finds an additive write only"] += 1
                else:
                    div["detector finds other effects only (read, execute)"] += 1
    L = ["# Post-hoc analyses of the 500-tool source-code-first sample", "",
         "Defined after the frozen results (`rq_tri_sample500.md`) were seen; not part of the frozen protocol.",
         "Inputs unchanged: frozen model outputs (prompt DA v0.2) and the v3 scan (lenient effects).", "",
         "## 1. Description-witnessed detection", "",
         "Tools whose description affirms an effect of the tool (model claim), by what detector v3 finds in the code.", "",
         "| effect affirmed by the description | tools | detector finds the effect | no effect at all | network access only | other effects only |",
         "|---|---|---|---|---|---|"]
    for eff in RC.EFFECTS:
        c = wit[eff]
        n = sum(c.values())
        if not n:
            continue
        f = c["detector finds the effect"]
        L.append(f"| {eff} | {n} | {f} ({DV.wilson(f, n)}) | {c['detector finds no effect at all']} | "
                 f"{c['detector finds network access only']} | {c['detector finds other effects only']} |")
    L += ["", "## 2. Detector effects behind 'description diverges' pairs of `destructiveHint=false`", "",
          f"Pairs: {sum(div.values())}.", ""] + [f"- {k}: {v}" for k, v in div.most_common()] + [""]
    (T.ROOT / "data/results/rq_tri_sample500_posthoc.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
