"""Third independent sample (sample c): 1,000 tools from repositories outside samples a and b.

Protocol: labeling/tri_sample_c_v1/PROTOCOL.md (frozen before the sample is drawn and before any output).
  build     population of the 500-tool protocol minus every repository of samples a and b; SRS of 1,000, seed 2033
  validate  schema and exact-evidence check of the model outputs
  analyse   frozen 500-tool analysis repeated unchanged on sample c (-> rq_tri_sample_c.md);
            frozen C-D rules (labeling/cd_v1) on sample c and the a/b/c comparison (-> rq_tri_samples_abc.md)
Usage: python scripts/tri_sample_c.py build | validate | analyse
"""
import inspect
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cd_extended as CE  # noqa: E402
import d_validation as DV  # noqa: E402
import tri_sample500 as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VA, SA = ROOT / "labeling/tri_sample500_v1", 2030
VB, SB = ROOT / "labeling/cd_v1/sample_b", 2032
VC, SC = ROOT / "labeling/tri_sample_c_v1", 2033
N = 1000


def repos(v):
    return {json.loads(x)["repo"] for x in open(v / "sample_key.jsonl", encoding="utf-8")}


_population = T.population


def population_c():
    pop, excl = _population()
    used = repos(VA) | repos(VB)
    keep = [r for r in pop if r["repo"] not in used]
    excl["repository of sample a or b"] = len(pop) - len(keep)
    return keep, excl


def use_c():
    T.V, T.SEED, T.N = VC, SC, N


def build():
    use_c()
    T.population = population_c
    T.build()


def validate():
    use_c()
    T.validate()


def cd1_tools(v):
    return {r[0] for r in CE.cd_verdicts(v) if r[3] == "CD1"}


def analyse():
    use_c()
    src = inspect.getsource(T.analyse).replace("rq_tri_sample500.md", "rq_tri_sample_c.md").replace(
        "# Large-scale tri-consistency, source-code-first (500-tool simple random sample)",
        "# Independent replication: third sample, 1,000 tools (seed 2033)").replace(
        "Protocol: `labeling/tri_sample500_v1/PROTOCOL.md`",
        "Protocol: `labeling/tri_sample_c_v1/PROTOCOL.md` (analysis of `labeling/tri_sample500_v1/PROTOCOL.md`)")
    ns = dict(vars(T))
    exec(src, ns)
    ns["analyse"]()

    L = ["# Samples a, b and c side by side", "",
         "Protocol: `labeling/tri_sample_c_v1/PROTOCOL.md`. Each sample is analysed on its own; the samples are not pooled.",
         "Sample a was analysed first (its follow-ups are post hoc); b and c are prespecified replications.", "",
         "| tool-level pattern | sample a (seed 2030) | sample b (seed 2032) | sample c (seed 2033) |", "|---|---|---|---|"]
    pats = {v: CE.tool_patterns(v, s) for v, s in ((VA, SA), (VB, SB), (VC, SC))}
    scored = {v: [p for p in P.values() if p] for v, P in pats.items()}
    for p in T.SEVERITY:
        cells = []
        for v in (VA, VB, VC):
            k, n = sum(x == p for x in scored[v]), len(scored[v])
            cells.append(f"{k} of {n} ({100 * k / n:.1f}%, {DV.wilson(k, n)})")
        L.append(f"| {'no detected divergence' if p == 'consistent' else p} | " + " | ".join(cells) + " |")
    cells = []
    for v in (VA, VB, VC):
        k, n = len(cd1_tools(v)), len(pats[v])
        cells.append(f"{k} of {n} ({100 * k / n:.1f}%, {DV.wilson(k, n)})")
    L += ["| C–D contradiction (CD1, extended model) | " + " | ".join(cells) + " |", ""]
    L += CE.section("C–D rules on sample c (seed 2033), prespecified", VC, SC)
    (ROOT / "data/results/rq_tri_samples_abc.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"build": build, "validate": validate, "analyse": analyse}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
