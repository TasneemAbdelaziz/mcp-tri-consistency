"""Description extraction (model) against the development-set reference labels.

Frozen criteria: labeling/d_labels_v1/D_EXTRACTION_EVAL_CRITERIA.md (committed before the sealed output was scored).
Model: labeling/d_labels_v1/sealed/d_eval_100_claude_SEALED.xlsx (first 50 of the 100 tools; 17 development tools).
Reference: eval_da.adjudicated (blind labels of both annotators; disagreements settled by consensus).

Usage: python scripts/eval_d_extraction.py [--out data/results/d_extraction_dev.md]
"""
import argparse
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_da as DA  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
L = ROOT / "labeling/d_labels_v1"
EFFECTS = ["read", "write", "delete", "execute", "network"]
BEHAV = ["write", "delete", "execute", "network"]
MODE_RANK = {"overwrite": 3, "modifying": 2, "additive": 1}
WORLD_RANK = {"open": 2, "closed": 0}


def norm(v):
    return "" if v is None or str(v).strip() in ("None", "") else str(v).strip()


def claims(rows):
    out = defaultdict(list)
    for r in rows:
        if norm(r.get("tool_id")):
            out[norm(r["tool_id"])].append({k: norm(r.get(k)) for k in ("effect", "polarity", "actor", "mode", "world", "evidence")})
    return out


def own(cs, effect):
    return [c for c in cs if c["effect"] == effect and c["actor"] in ("", "tool")]


def stance(cs, effect):
    pols = {c["polarity"] for c in own(cs, effect)}
    for p in ("affirmed", "denied", "uncertain"):
        if p in pols:
            return p
    return "not_stated"


def attr(cs, effect):
    """the rule-relevant attribute of the affirmed claims (most severe value), or '' when none is needed"""
    aff = [c for c in own(cs, effect) if c["polarity"] == "affirmed"]
    if effect == "write":
        return max((c["mode"] for c in aff), key=lambda m: MODE_RANK.get(m, 0), default="")
    if effect == "network":
        return max((c["world"] for c in aff), key=lambda w: WORLD_RANK.get(w, 1), default="")
    return ""


def wilson(k, n):
    if n == 0:
        return "–"
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{100 * (c - h):.0f}–{100 * (c + h):.0f}%"


def prf(c):
    p = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else float("nan")
    r = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else float("nan")
    f = 2 * p * r / (p + r) if p == p and r == r and p + r else float("nan")
    return p, r, f


def fmt(x):
    return "–" if x != x else f"{x:.2f}"


def row(name, c):
    p, r, f = prf(c)
    return (f"| {name} | {c['tp']} | {c['fp']} | {c['fn']} | {c['tn']} | {fmt(p)} ({wilson(c['tp'], c['tp'] + c['fp'])}) | "
            f"{fmt(r)} ({wilson(c['tp'], c['tp'] + c['fn'])}) | {fmt(f)} |")


def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/results/d_extraction_dev.md"))
    a = ap.parse_args()
    t_rows = DA.sheet_rows(L / "d_eval_40_tasneem_done.xlsx")
    m_rows = DA.sheet_rows(L / "d_eval_40_menna_done.xlsx")
    ref = claims(DA.adjudicated(t_rows))
    tas, men = claims(t_rows), claims(m_rows)
    model = claims(DA.sheet_rows(L / "sealed/d_eval_100_claude_SEALED.xlsx"))
    desc = {norm(r["tool_id"]): norm(r.get("description")) for r in t_rows if norm(r.get("tool_id"))}
    dev = (L / "d_eval_40_ids.txt").read_text(encoding="utf-8").split()
    tools = [t for t in dev if t in model]
    e100 = set((L / "d_eval_100_ids.txt").read_text(encoding="utf-8").split())
    never = sorted((t for t in dev if t not in e100), key=lambda t: int(t.split(":")[1]))
    unlabeled = sorted((t for t in dev if t in e100 and t not in model), key=lambda t: int(t.split(":")[1]))

    basic, detail, deny = defaultdict(Counter), defaultdict(Counter), Counter()
    basic_agreed, detail_agreed = defaultdict(Counter), defaultdict(Counter)
    pairs, agreed_units = [], 0
    for t in tools:
        for e in EFFECTS:
            rs, ms = stance(ref[t], e), stance(model[t], e)
            pairs.append((rs, ms))
            truth, pred = rs == "affirmed", ms == "affirmed"
            k = ("tp" if pred else "fn") if truth else ("fp" if pred else "tn")
            basic[e][k] += 1
            if truth and pred:
                same = attr(ref[t], e) == attr(model[t], e)
                kd = "tp" if same else "fn"
                detail[e][kd] += 1
                if not same:
                    detail[e]["fp"] += 1  # the model's detailed claim is wrong: counts against precision too
            else:
                detail[e][k] += 1
            deny[("tp" if ms == "denied" else "fn") if rs == "denied" else ("fp" if ms == "denied" else "tn")] += 1
            # sensitivity: both annotators gave the same stance and attribute before adjudication
            if stance(tas[t], e) == stance(men[t], e) and attr(tas[t], e) == attr(men[t], e):
                agreed_units += 1
                basic_agreed[e][k] += 1
                if truth and pred:
                    same = attr(ref[t], e) == attr(model[t], e)
                    detail_agreed[e]["tp" if same else "fn"] += 1
                    detail_agreed[e]["fp"] += 0 if same else 1
                else:
                    detail_agreed[e][k] += 1

    def total(d, keys):
        s = Counter()
        for e in keys:
            s.update(d[e])
        return s

    acc, kap = kappa(pairs)
    head = ["| effect | TP | FP | FN | TN | precision (95% CI) | recall (95% CI) | F1 |", "|---|---|---|---|---|---|---|---|"]
    lines = ["# Description extraction against the development-set reference", "",
             "Development-set evaluation under frozen criteria (`labeling/d_labels_v1/D_EXTRACTION_EVAL_CRITERIA.md`).",
             "Model output: Claude in chat, 30 October 2026, README rules, descriptions only (sealed until this run).",
             "Reference: blind labels of both annotators; disagreements settled by consensus after discussion of",
             "LLM-proposed decisions.", "",
             f"Tools with model output: {len(tools)} of 40. Without output: {len(never)} never in the 100-tool set "
             f"({', '.join(never)}); {len(unlabeled)} in the set but after the first 50 the model labeled "
             f"({', '.join(unlabeled)}).",
             f"Units (tool, effect): {len(pairs)}.", "",
             "## Basic extraction (positive = affirmed)", ""] + head
    lines += [row(e, basic[e]) for e in EFFECTS]
    lines += [row("**all five (micro)**", total(basic, EFFECTS)), row("**behavioral four (micro)**", total(basic, BEHAV)), ""]
    lines += ["## Detailed extraction (affirmed with write mode / network world)", ""] + head
    lines += [row(e, detail[e]) for e in EFFECTS]
    lines += [row("**all five (micro)**", total(detail, EFFECTS)), row("**behavioral four (micro)**", total(detail, BEHAV)), ""]
    lines += ["## Denials (positive = denied)", ""] + head + [row("all five (micro)", deny), ""]
    lines += ["## Stance agreement (affirmed / denied / uncertain / not stated)", "",
              f"Accuracy {acc:.2f}; Cohen's kappa {kap:.2f} over {len(pairs)} units.", "",
              "| reference \\ model | affirmed | denied | uncertain | not_stated |", "|---|---|---|---|---|"]
    conf = Counter(pairs)
    for r_ in ("affirmed", "denied", "uncertain", "not_stated"):
        lines.append(f"| {r_} | " + " | ".join(str(conf[(r_, m_)]) for m_ in ("affirmed", "denied", "uncertain", "not_stated")) + " |")
    lines.append("")

    # decision level
    ann = DA.annotations(tools)
    lines += ["## Decision level (D–A rules, model claims vs reference claims)", "",
              "| rule | applicable | agree | both contradiction | reference only | model only | other differences |", "|---|---|---|---|---|---|---|"]
    for rule in ("DM3", "DM2", "DM2b", "DM1"):
        c = Counter()
        for t in tools:
            if t not in ann:
                c["noann"] += 1
                continue
            x, y = DA.decide(rule, ref[t], ann[t]), DA.decide(rule, model[t], ann[t])
            if x is None:
                continue
            c["n"] += 1
            c["agree"] += x == y
            c["both"] += x == y == "inconsistent"
            c["ref"] += x == "inconsistent" and y != "inconsistent"
            c["mod"] += y == "inconsistent" and x != "inconsistent"
            c["other"] += x != y and "inconsistent" not in (x, y)
        lines.append(f"| {rule} | {c['n']} | {c['agree']} | {c['both']} | {c['ref']} | {c['mod']} | {c['other']} |")
    lines.append("")

    ev = [c for t in tools for c in model[t] if c["polarity"] not in ("", "not_stated")]
    ok = sum(1 for t in tools for c in model[t] if c["polarity"] not in ("", "not_stated") and c["evidence"] and c["evidence"] in desc.get(t, ""))
    lines += ["## Evidence", "", f"Model claims with an exact-substring evidence: {ok} of {len(ev)}.", ""]
    lines += ["## Sensitivity: units where both annotators agreed before adjudication", "",
              f"Units: {agreed_units} of {len(pairs)}.", "", "Basic:", ""] + head
    lines += [row("all five (micro)", total(basic_agreed, EFFECTS)), row("behavioral four (micro)", total(basic_agreed, BEHAV)), "",
              "Detailed:", ""] + head
    lines += [row("all five (micro)", total(detail_agreed, EFFECTS)), row("behavioral four (micro)", total(detail_agreed, BEHAV)), ""]
    Path(a.out).write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
