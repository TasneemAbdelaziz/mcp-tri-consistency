"""Tri-consistency on the 40 development tools: code C(t), description D(t) and annotations A(t) together.

Labels: C(t) = adjudicated code labels (adjudication_40_proposed.xlsx, C_code, rows marked final);
D(t) = adjudicated description labels (eval_da.adjudicated). Both adjudications are LLM-proposed and
unreviewed: provisional. A(t) = the tool's annotations in the v2 scan.

1. Three-way pattern per tool and applicable hint (lenient decisions; M1-M3 for C, DM1-DM3 for D):
     consistent             neither code nor description contradicts the hint
     code diverges          the code contradicts the hint, the description does not
     description diverges   the description contradicts the hint, the code does not
     annotation diverges    code and description both contradict the hint (they agree against it)
     unresolved             either decision is unresolved
2. Disclosure (C -> D): for every effect the code has (lenient), how the description treats it:
   affirmed / uncertain / not_stated / denied. And the reverse: effects a description affirms that the
   code does not have (over-claims).

Usage: python scripts/eval_tri.py [--out data/results/rq_tri_40.md]
"""
import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_da as DA  # noqa: E402
import eval_rq1_c as E  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [("M3", "DM3", "readOnlyHint=true"), ("M2", "DM2", "destructiveHint=false"), ("M1", "DM1", "openWorldHint=false")]


def code_effects(r):
    """effect -> present? from the adjudicated C row (lenient: exceptions removed)"""
    e = E.effects(r, True)
    net = (e["network"] or "").lower()
    return {"write": e["writes"] == "yes", "delete": e["deletes"] == "yes",
            "execute": (e["executes"] or "no").lower() not in ("no", "", "unsure"),
            "network": net not in ("no", "", "unsure")}


def code_unsure(r):
    e = E.effects(r, True)
    return {"write": e["writes"] == "unsure", "delete": e["deletes"] == "unsure",
            "execute": (e["executes"] or "").lower() == "unsure", "network": (e["network"] or "").lower() == "unsure"}


def description_stance(claims, effect):
    own = [c for c in claims if c["effect"] == effect and c["actor"] in (None, "None", "tool")]
    pols = {c["polarity"] for c in own}
    for p in ("affirmed", "denied", "uncertain"):
        if p in pols:
            return p
    return "not_stated"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/results/rq_tri_40.md"))
    a = ap.parse_args()
    E.set_scan("data/results/scan_v2")
    _, c_final = E.final_rows(ROOT / "labeling/adjudication_v1/adjudication_40_proposed.xlsx")
    t_rows = DA.sheet_rows(ROOT / "labeling/d_labels_v1/d_eval_40_tasneem_done.xlsx")
    d_claims = DA.claims_by_tool(DA.adjudicated(t_rows))
    patterns, examples = defaultdict(Counter), defaultdict(list)
    disclosure, overclaim = defaultdict(Counter), Counter()
    tools = 0
    for r in c_final:
        tid = r["id"]
        if tid not in d_claims:
            continue
        rec = E.record_for(r)
        ann = rec["annotations"]
        tools += 1
        for m, dm, label in PAIRS:
            c = E.decide(m, r, ann, True)
            d = DA.decide(dm, d_claims[tid], ann)
            if c is None or d is None:
                continue
            if "unresolved" in (c, d):
                p = "unresolved"
            elif c == "inconsistent" and d == "inconsistent":
                p = "annotation diverges"
            elif c == "inconsistent":
                p = "code diverges"
            elif d == "inconsistent":
                p = "description diverges"
            else:
                p = "consistent"
            patterns[label][p] += 1
            if p not in ("consistent", "unresolved"):
                examples[(label, p)].append(f"{tid.split(':')[1]} {r['tool']}")
        has, unsure = code_effects(r), code_unsure(r)
        for eff in ("write", "delete", "execute", "network"):
            stance = description_stance(d_claims[tid], eff)
            if has[eff]:
                disclosure[eff][stance] += 1
            elif not unsure[eff] and stance == "affirmed":
                overclaim[eff] += 1
    order = ["consistent", "code diverges", "description diverges", "annotation diverges", "unresolved"]
    lines = ["# Tri-consistency on the 40 development tools", "",
             f"Tools with both adjudicated C and D labels: {tools}. Adjudications are LLM-proposed and unreviewed (provisional).", "",
             "## Three-way pattern per hint (lenient)", "",
             "| hint | applies | " + " | ".join(order) + " |", "|---|---|" + "---|" * len(order)]
    total = Counter()
    for _, _, label in PAIRS:
        c = patterns[label]
        total.update(c)
        lines.append(f"| `{label}` | {sum(c.values())} | " + " | ".join(str(c[o]) for o in order) + " |")
    lines.append(f"| all hints | {sum(total.values())} | " + " | ".join(str(total[o]) for o in order) + " |")
    lines += ["", "Divergent cases:"] + [f"- {lab} / {p}: {', '.join(v)}" for (lab, p), v in sorted(examples.items())]
    lines += ["", "## Disclosure: how descriptions treat the effects the code has (lenient)", "",
              "| effect in the code | tools | described (affirmed) | uncertain | not mentioned | denied |", "|---|---|---|---|---|---|"]
    tot = Counter()
    for eff in ("write", "delete", "execute", "network"):
        c = disclosure[eff]
        tot.update(c)
        n = sum(c.values())
        lines.append(f"| {eff} | {n} | {c['affirmed']} | {c['uncertain']} | {c['not_stated']} | {c['denied']} |")
    n = sum(tot.values())
    lines.append(f"| all effects | {n} | {tot['affirmed']} | {tot['uncertain']} | {tot['not_stated']} | {tot['denied']} |")
    lines += ["", f"Over-claims (the description affirms an effect the code does not have): "
              + (", ".join(f"{k} {v}" for k, v in overclaim.items()) or "none") + "."]
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
