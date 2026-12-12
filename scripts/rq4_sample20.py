"""RQ4 on the independent 20-tool sample, under the frozen automated protocol
(Menna branch 185885c, Week 4/RQ4_Automated_Protocol_FROZEN.md; copy in data/rq4_sample20/inputs/).

Inputs (data/rq4_sample20/inputs/, SHA-256 checked against the protocol):
  label set 1 = RQ1_D_Menna_classified.xlsx + RQ1_C_Menna_AI_Classified.xlsx
  label set 2 = RQ1_D_Tasneem_AI_Classified.xlsx + RQ1_C_Tasneem_AI_Classified.xlsx
  Both sets are AI-generated; the file names identify files, not human annotators.
  A(t) = data/results/rq4_sample20_A.csv (scripts/rq4_sample20_A.py): explicit values at the pinned commit.

Decisions use the pinned evaluators unchanged: eval_rq1_c.decide (C-A, M1-M3, M2b sensitivity),
eval_da.decide (D-A, DM1-DM3, DM2b) and eval_tri's pattern and disclosure logic.
Protocol additions, all logged in the output:
  * exception notes normalised to the evaluator's "-> effect" syntax only where rule and effect are explicit
    (NORMALISE below, with the original text);
  * could_not_trace = yes turns a C decision of "no contradiction" into unresolved (untraced behaviour
    could change it); a contradiction already established stays;
  * a D claim whose evidence is not an exact substring of the description is dropped and the tool's D
    decisions for that effect become unresolved;
  * combined result: a decision counts only when both label sets reach the same resolved verdict.

Usage: python scripts/rq4_sample20.py [--out data/results/rq_tri_sample20.md]
"""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_da as DA  # noqa: E402
import eval_rq1_c as E  # noqa: E402
import eval_tri as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data/rq4_sample20/inputs"
SHA = {"RQ1_D_Menna_classified.xlsx": "052fe8d9b540e92f51fdbcda3e3444321d7419dc6a60823da92a758ff447afcc",
       "RQ1_C_Menna_AI_Classified.xlsx": "5dcf4caf42a747af7be6d8d8596a803e56de673847a65b6b68e09479b7fbbd0b",
       "RQ1_D_Tasneem_AI_Classified.xlsx": "0ea35e7b81612e333108be678794ad77363ba367dac4dbfeee98460e14e213f2",
       "RQ1_C_Tasneem_AI_Classified.xlsx": "22220bb865bbe2d72a0cccc96d6118ab3b522e320af684db72ab49c4562f9848"}
SETS = {"set 1": ("RQ1_D_Menna_classified.xlsx", "RQ1_C_Menna_AI_Classified.xlsx"),
        "set 2": ("RQ1_D_Tasneem_AI_Classified.xlsx", "RQ1_C_Tasneem_AI_Classified.xlsx")}
# (label set, tool) -> normalised exception, rationale. Only explicit rule + effect are normalised.
NORMALISE = {
    ("set 1", "sample_400:82"): ("R2 -> delete", "rule R2 and the removed object named (rollback of the object created by this call)"),
    ("set 1", "sample_400:272"): ("R2 -> delete", "rule R2 and the removed object named (same-call copy)"),
    ("set 1", "sample_400:386"): ("R3 -> execute", "rule R3 and the operation named (fixed Git read commands); C2: does not cover other effects"),
    ("set 1", "sample_400:293"): ("", "R4 note states there is no effect to suppress"),
    ("set 2", "sample_400:82"): ("R2 -> delete", "special_case R2; note names delete of the object created by this call"),
    ("set 2", "sample_400:272"): ("R2 -> delete", "special_case R2; note names delete of the conversion copy only"),
    ("set 2", "sample_400:293"): ("", "R4 note names a read (history query), not a suppressible effect"),
}
TRACE_RULE = True  # could_not_trace = yes -> "no contradiction" becomes unresolved (sensitivity: off)
HINTS = [("M3", "DM3", "readOnlyHint=true"), ("M2", "DM2", "destructiveHint=false"), ("M1", "DM1", "openWorldHint=false")]
ORDER = ["consistent", "code diverges", "description diverges", "annotation diverges", "unresolved"]
EFFECTS = ("write", "delete", "execute", "network")


def clean(v):
    return "" if v is None or str(v).strip() == "None" else str(v).strip()


def table_rows(path, sheet, first_col):
    """rows of a template sheet: the header is the row whose cells include first_col"""
    rows = list(openpyxl.load_workbook(path, read_only=True, data_only=True)[sheet].iter_rows(values_only=True))
    h = next(i for i, r in enumerate(rows) if first_col in [clean(x) for x in r])
    head = [clean(x) for x in rows[h]]
    return [dict(zip(head, r)) for r in rows[h + 1:] if any(x is not None for x in r)]


def load_c(name, label, log):
    out = {}
    for r in table_rows(IN / name, "Labels", "id"):
        tid = clean(r.get("id"))
        if not tid.startswith("sample_400:"):
            continue
        row = {k: clean(r.get(k)) for k in ("id", "repo", "tool", "writes", "write_mode", "deletes", "executes",
                                             "network", "special_case", "could_not_trace", "notes", "code_evidence")}
        if row["special_case"] not in ("", "none"):
            orig = E.notes_fields(row["notes"]).get("exception_operation_effect", "")
            norm, why = NORMALISE.get((label, tid), (None, "not in the normalisation table: lenient comparison unresolved"))
            log.append(f"| {label} | {tid} | {row['special_case']} | {orig.replace('|', '/')} | {norm if norm is not None else '(unresolved)'} | {why} |")
            lines = [l for l in row["notes"].splitlines() if not l.strip().startswith("exception_operation_effect")]
            row["notes"] = "\n".join(lines + [f"exception_operation_effect: {norm}"] if norm else lines)
            row["exception_unresolved"] = norm is None
        out[tid] = row
    return out


def load_d(name, log):
    desc = {}
    for r in table_rows(IN / name, "Descriptions", "tool_id"):
        if clean(r.get("tool_id")):
            desc[clean(r["tool_id"])] = clean(r.get("description"))
    claims, bad = defaultdict(list), defaultdict(set)
    rows = table_rows(IN / name, "Labels", "tool_id")
    for r in rows:
        tid = clean(r.get("tool_id"))
        if not tid:
            continue
        c = {k: (clean(r.get(k)) or None) for k in ("effect", "polarity", "actor", "mode", "world")}
        if c["polarity"] and c["polarity"] != "not_stated":
            ev = clean(r.get("evidence"))
            text = desc.get(tid) or clean(r.get("description"))
            if not ev or ev not in text:
                bad[tid].add(c["effect"])
                log.append(f"{name}: {tid} {c['effect']} {c['polarity']}: evidence not an exact substring; claim dropped")
                continue
        claims[tid].append(c)
    return claims, bad, len(rows), desc


def a_values():
    out = {}
    for r in csv.DictReader(open(ROOT / "data/results/rq4_sample20_A.csv", encoding="utf-8")):
        out[r["tool_id"]] = {h: r[h] for h in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint")}
    return out


def c_decision(rule, row, ann, adjusted):
    d = E.decide(rule, row, ann, adjusted)
    if d is None:
        return None
    if adjusted and row.get("exception_unresolved"):
        return "unresolved"
    if TRACE_RULE and d == "none" and row["could_not_trace"].lower() == "yes":
        return "unresolved"
    return d


def d_decision(rule, claims, bad, ann):
    d = DA.decide(rule, claims, ann)
    if d is None:
        return None
    relevant = {"DM3": {"write", "delete", "execute"}, "DM2": {"write", "delete"}, "DM2b": {"write", "delete"},
                "DM1": {"network"}}[rule]
    if d == "none" and bad & relevant:
        return "unresolved"
    return d


def pattern(c, d):
    if "unresolved" in (c, d):
        return "unresolved"
    if c == "inconsistent" and d == "inconsistent":
        return "annotation diverges"
    if c == "inconsistent":
        return "code diverges"
    if d == "inconsistent":
        return "description diverges"
    return "consistent"


def detector_flag(tid, rule, scan_rows):
    t = scan_rows.get(tid)
    return None if t is None else E.detector(t, rule, True)


def main():
    global TRACE_RULE
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/results/rq_tri_sample20.md"))
    ap.add_argument("--no-trace-rule", action="store_true", help="sensitivity: ignore could_not_trace")
    a = ap.parse_args()
    TRACE_RULE = not a.no_trace_rule
    for f, h in SHA.items():
        got = hashlib.sha256((IN / f).read_bytes()).hexdigest()
        if got != h:
            raise SystemExit(f"{f}: SHA-256 {got} differs from the frozen protocol")
    A = a_values()
    norm_log, d_log = [], []
    data = {}
    for label, (dname, cname) in SETS.items():
        C = load_c(cname, label, norm_log)
        D, bad, nrows, desc = load_d(dname, d_log)
        data[label] = (C, D, bad, nrows)
    ids = sorted(data["set 1"][0], key=lambda t: int(t.split(":")[1]))
    assert set(ids) == set(data["set 2"][0]) == set(data["set 1"][1]) == set(data["set 2"][1]), "the four files cover different tools"
    missing_a = [t for t in ids if t not in A]
    if missing_a:
        raise SystemExit(f"no A values for {missing_a}: add them to scripts/rq4_sample20_A.py")
    ann = {t: A[t] for t in ids}

    # per set: C-A, D-A, pattern, disclosure
    dec = {}  # (set, tid, hint label) -> (c lenient, c strict, d)
    disc = {}  # (set, tid, effect) -> (code has?, code unsure?, stance)
    for label, (C, D, bad, _) in data.items():
        for t in ids:
            for m, dm, hl in HINTS:
                dec[(label, t, hl)] = (c_decision(m, C[t], ann[t], True), c_decision(m, C[t], ann[t], False),
                                       d_decision(dm, D.get(t, []), bad.get(t, set()), ann[t]))
            dec[(label, t, "M2b")] = (c_decision("M2b", C[t], ann[t], True), c_decision("M2b", C[t], ann[t], False),
                                      d_decision("DM2b", D.get(t, []), bad.get(t, set()), ann[t]))
            has, uns = T.code_effects(C[t]), T.code_unsure(C[t])
            for eff in EFFECTS:
                disc[(label, t, eff)] = (has[eff], uns[eff], T.description_stance(D.get(t, []), eff))

    def combine(x, y):
        return x if x == y and x != "unresolved" else ("unresolved" if (x, y) != (None, None) else None)

    lines = ["# RQ4: tri-consistency on the independent 20-tool sample (model-assisted)"
             + ("" if TRACE_RULE else ", sensitivity without the could_not_trace rule"), "",
             "Frozen protocol: Menna branch `185885c`, `Week 4/RQ4_Automated_Protocol_FROZEN.md` (v1.0, 7 Dec 2026).",
             "Label sets 1 and 2 are **AI-generated** (files named Menna and Tasneem; the names identify files, not",
             "annotators). Results measure agreement between automated analyses under fixed rules, not accuracy",
             "against a human reference, and do not estimate corpus prevalence.", "",
             f"Tools: {len(ids)}. D label rows: set 1 {data['set 1'][3]}, set 2 {data['set 2'][3]}. "
             "A(t): explicit values at the pinned commits (`data/results/rq4_sample20_A.md`).", "",
             "Input SHA-256 values match the protocol.", ""]

    def pattern_table(title, getpat):
        nonlocal lines
        lines += [f"## {title}", "", "| hint | applicable | " + " | ".join(ORDER) + " |", "|---|---|" + "---|" * len(ORDER)]
        tot = Counter()
        for _, _, hl in HINTS:
            c = Counter(p for p in (getpat(t, hl) for t in ids) if p)
            tot.update(c)
            lines.append(f"| `{hl}` | {sum(c.values())} | " + " | ".join(str(c[o]) for o in ORDER) + " |")
        lines.append(f"| all hints | {sum(tot.values())} | " + " | ".join(str(tot[o]) for o in ORDER) + " |")
        lines.append("")
        return tot

    def pat_set(label, idx=0):
        def f(t, hl):
            c, cs, d = dec[(label, t, hl)]
            c = (c, cs)[idx]
            return None if c is None or d is None else pattern(c, d)
        return f

    def pat_comb(idx=0):
        def f(t, hl):
            c1, d1 = dec[("set 1", t, hl)][idx], dec[("set 1", t, hl)][2]
            c2, d2 = dec[("set 2", t, hl)][idx], dec[("set 2", t, hl)][2]
            c, d = combine(c1, c2), combine(d1, d2)
            return None if c is None or d is None else pattern(c, d)
        return f

    comb = pattern_table("Combined three-way pattern (primary: lenient C, both sets agree)", pat_comb(0))
    pattern_table("Combined three-way pattern, strict C (sensitivity)", pat_comb(1))
    pattern_table("Label set 1 only, lenient", pat_set("set 1"))
    pattern_table("Label set 2 only, lenient", pat_set("set 2"))

    # pairwise decisions
    lines += ["## Pairwise decisions per hint (lenient C; combined = both sets agree)", "",
              "| comparison | hint | applicable | contradiction | no contradiction | unresolved | set 1 / set 2 contradictions |",
              "|---|---|---|---|---|---|---|"]
    for name, idx in (("C–A", 0), ("D–A", 2)):
        for hl in [h for _, _, h in HINTS] + ["M2b"]:
            cnt, per = Counter(), Counter()
            for t in ids:
                x, y = dec[("set 1", t, hl)][idx], dec[("set 2", t, hl)][idx]
                v = combine(x, y)
                if v is None:
                    continue
                cnt[v] += 1
                per["1"] += x == "inconsistent"
                per["2"] += y == "inconsistent"
            hint = "destructiveHint=false, M2b/DM2b (overwrite or delete only)" if hl == "M2b" else hl
            lines.append(f"| {name} | `{hint}` | {sum(cnt.values())} | {cnt['inconsistent']} | {cnt['none']} | {cnt['unresolved']} | {per['1']} / {per['2']} |")
    lines.append("")

    # disclosure
    lines += ["## Disclosure: how descriptions treat the code's effects (lenient C; both sets agree)", "",
              "| effect in the code | tools (agreed) | described | uncertain | not mentioned | denied | unresolved (sets differ) |",
              "|---|---|---|---|---|---|---|"]
    tot = Counter()
    over = Counter()
    for eff in EFFECTS:
        c = Counter()
        for t in ids:
            h1, u1, s1 = disc[("set 1", t, eff)]
            h2, u2, s2 = disc[("set 2", t, eff)]
            if h1 and h2:
                c[s1 if s1 == s2 else "unresolved"] += 1
            elif h1 or h2:
                c["unresolved"] += 1
            elif not u1 and not u2 and s1 == s2 == "affirmed":
                over[eff] += 1
        tot.update(c)
        n = sum(v for k, v in c.items() if k != "unresolved")
        lines.append(f"| {eff} | {n} | {c['affirmed']} | {c['uncertain']} | {c['not_stated']} | {c['denied']} | {c['unresolved']} |")
    n = sum(v for k, v in tot.items() if k != "unresolved")
    lines.append(f"| all effects | {n} | {tot['affirmed']} | {tot['uncertain']} | {tot['not_stated']} | {tot['denied']} | {tot['unresolved']} |")
    lines += ["", "Over-claims (both sets: the description affirms an effect the code does not have): "
              + (", ".join(f"{k} {v}" for k, v in over.items()) or "none") + ".", ""]

    # per tool
    lines += ["## Per tool (combined, lenient)", "", "| tool | " + " | ".join(h for _, _, h in HINTS) + " |", "|---|---|---|---|"]
    for t in ids:
        cells = []
        for _, _, hl in HINTS:
            p = pat_comb(0)(t, hl)
            cells.append(p or "–")
        lines.append(f"| {t} {data['set 1'][0][t]['tool']} | " + " | ".join(cells) + " |")
    lines.append("")

    # detector v3 against the agreed C-A decisions (not accuracy: the reference is model-generated)
    scan_rows = {}
    key = {f"sample_400:{r['id']}": r for r in csv.DictReader(open(ROOT / "labeling/sample_v1/sample_400_key.csv", encoding="utf-8"))}
    for t in ids:
        f = ROOT / "data/results/scan_v3" / (key[t]["repo"].replace("/", "__") + ".jsonl")
        if f.exists():
            for line in open(f, encoding="utf-8"):
                r = json.loads(line)
                if r.get("tool") == key[t]["tool"] and r.get("entry"):
                    scan_rows[t] = r
                    break
    lines += ["## Detector v3 against the agreed C–A decisions (lenient)", "",
              "The reference is the agreement of two AI-generated label sets, so this is agreement, not accuracy.", "",
              "| hint | agreed decisions | both contradiction | detector flags | detector agrees | detector misses | detector extra flags | no scan record |",
              "|---|---|---|---|---|---|---|---|"]
    for m, _, hl in HINTS:
        c = Counter()
        for t in ids:
            v = combine(dec[("set 1", t, hl)][0], dec[("set 2", t, hl)][0])
            if v in (None, "unresolved"):
                continue
            fl = detector_flag(t, m, scan_rows)
            c["n"] += 1
            if fl is None:
                c["noscan"] += 1
                continue
            truth = v == "inconsistent"
            c["truth"] += truth
            c["flag"] += fl
            c["agree"] += fl == truth
            c["miss"] += truth and not fl
            c["extra"] += fl and not truth
        lines.append(f"| `{hl}` | {c['n']} | {c['truth']} | {c['flag']} | {c['agree']} | {c['miss']} | {c['extra']} | {c['noscan']} |")
    lines.append("")

    lines += ["## Exception normalisation log", "", "| set | tool | special_case | original note | normalised | rationale |",
              "|---|---|---|---|---|---|"] + norm_log + [""]
    lines += ["## D evidence check", ""] + ([f"- {x}" for x in d_log] or ["Every affirmed, denied or uncertain claim quotes an exact substring of its description."]) + [""]
    Path(a.out).write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print("\ncombined lenient, all hints:", dict(comb))


if __name__ == "__main__":
    main()
