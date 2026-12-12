"""RQ2 corrected by RQ1: the detector's flag rate per hint family, adjusted by its
precision and recall on adjudicated labels.

  true rate = flagged rate x precision / recall

(flagged x precision = true positives in the population; dividing by recall adds the
inconsistencies the detector misses.) Precision, recall and the flagged rate each get a
Jeffreys Beta posterior from their counts; the 95% interval comes from 20,000 Monte
Carlo draws, so the small labelled sets show up as wide intervals rather than being hidden.

Lenient (exception-adjusted) labels and detector output, as the RQ2 main variant.
Families: M1 closedworld (openWorldHint=false), M2 nondestructive, M3 readOnly.
Unresolved labels are left out of precision and recall (as in eval_rq1_c.py).

The workbook(s) given are pooled. Use the evaluation set (Round 2) for the paper; the
development set (the 40) is optimistic for v2, whose fixes came from it.

Usage:
  python corrected_prevalence.py --scan data/results/scan_v2 \
      --workbook labeling/round2_v1/adjudication_round2.xlsx [--workbook ...] [--out X.md]
"""
import argparse
import random
from pathlib import Path

import eval_rq1_c as E
import rq2_prevalence as P

FAMILIES = [("M1", "closedworld"), ("M2", "nondestructive"), ("M3", "readOnly")]
DRAWS = 20000


def interval(xs):
    xs = sorted(xs)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", default="data/results/scan_v2")
    ap.add_argument("--workbook", action="append", required=True)
    ap.add_argument("--out")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    E.set_scan(a.scan)
    final = []
    for wb in a.workbook:
        final += E.final_rows(wb)[1]
    counts, _ = E.evaluate(final, adjusted=True)
    tools = P.load(P.ROOT / a.scan)
    rng = random.Random(a.seed)
    lines = [f"# RQ2 corrected by RQ1 ({a.scan})", "",
             "Labels: " + ", ".join(Path(w).name for w in a.workbook) + f" ({len(final)} final tools). Lenient.",
             "true rate = flagged rate x precision / recall; 95% interval from Jeffreys posteriors (Monte Carlo).", "",
             "| Family | tools where it applies | flagged | precision (tp/tp+fp) | recall (tp/tp+fn) | corrected rate | 95% interval |",
             "|---|---|---|---|---|---|---|"]
    for rule, fam in FAMILIES:
        c = counts[rule]
        base = [t for t in tools if P.applies(t, fam)]
        k = sum(fam in P.families(t, "main") for t in base)
        n = len(base)
        tp, fp, fn = c["tp"], c["fp"], c["fn"]
        if not n or not tp:
            lines.append(f"| {fam} | {n:,} | {k:,} | {tp}/{tp + fp} | {tp}/{tp + fn} | - | no true positive in the labels |")
            continue
        point = (k / n) * (tp / (tp + fp)) / (tp / (tp + fn))
        sims = []
        for _ in range(DRAWS):
            f = rng.betavariate(k + 0.5, n - k + 0.5)
            p = rng.betavariate(tp + 0.5, fp + 0.5)
            r = rng.betavariate(tp + 0.5, fn + 0.5)
            sims.append(min(1.0, f * p / r))
        lo, hi = interval(sims)
        lines.append(f"| {fam} | {n:,} | {k:,} ({100 * k / n:.1f}%) | {tp}/{tp + fp} ({tp / (tp + fp):.2f}) | "
                     f"{tp}/{tp + fn} ({tp / (tp + fn):.2f}) | {100 * point:.1f}% | {100 * lo:.1f}-{100 * hi:.1f}% |")
    lines += ["", "A family's rate is among the tools where its hint is explicit (e.g. openWorldHint=false).",
              "Families overlap within a tool, so they are not summed into one tool-level rate."]
    text = "\n".join(lines) + "\n"
    print(text)
    if a.out:
        (P.ROOT / a.out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
