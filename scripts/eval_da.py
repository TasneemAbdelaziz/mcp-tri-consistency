"""D<->A on the 40 development tools: do the descriptions contradict the annotations?

Labels: the two annotators' D sheets (labeling/d_labels_v1/d_eval_40_{tasneem,menna}_done.xlsx), and an
adjudicated version (Tasneem's rows, with the 19 disagreement rows replaced by the LLM-proposed and
unreviewed adjudication in adjudication_40_proposed.xlsx, sheet D_description: provisional).
Annotations: the tool's record in the v2 scan (v1 if absent), same pinned commits.

D->A mapping: Menna's draft v0.1 with the three changes the frozen rules list before freezing it
(rules_v1.0_FROZEN.md, "Not frozen yet"): overwrite in the destructive rule; the D sheet's write modes;
running caller-supplied commands as a readOnly candidate. Only claims whose actor is the tool count.
  DM3  readOnlyHint=true      inconsistent: write or delete affirmed; unresolved: write/delete uncertain,
                              or execute affirmed (whether the code is caller-supplied is not recorded)
  DM2  destructiveHint=false  (readOnlyHint not true) inconsistent: delete affirmed, or a write affirmed
                              as modifying / overwrite; unresolved: write mode unknown, write/delete uncertain
  DM2b sensitivity            only delete or overwrite count
  DM1  openWorldHint=false    inconsistent: network affirmed with an open world; unresolved: network
                              uncertain, or affirmed with an unknown world
Everything else is "none" (the description does not contradict the hint).

Usage: python scripts/eval_da.py [--out data/results/rq_da_40.md]
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
RULES = ["DM1", "DM2", "DM2b", "DM3"]


def sheet_rows(path, sheet=None):
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    return [dict(zip(rows[0], r)) for r in rows[1:] if any(v is not None for v in r)]


def claims_by_tool(rows):
    out = defaultdict(list)
    for r in rows:
        if r.get("tool_id"):
            out[r["tool_id"]].append({k: (str(r.get(k)).strip() if r.get(k) is not None else None)
                                      for k in ("effect", "polarity", "actor", "mode", "world")})
    return out


def adjudicated(tasneem_rows):
    adj = sheet_rows(ROOT / "labeling/adjudication_v1/adjudication_40_proposed.xlsx", "D_description")
    replace = {(r["tool_id"], r["effect"]): r for r in adj if str(r.get("final_or_unresolved")).strip() == "final"}
    out = [r for r in tasneem_rows if (r["tool_id"], r["effect"]) not in replace]
    return out + list(replace.values())


def annotations(tools):
    """tool_id -> annotation states, from the v2 scan record (v1 if absent)"""
    meta = {}
    for r in sheet_rows(ROOT / "labeling/d_labels_v1/d_eval_40_tasneem_done.xlsx"):
        meta[r["tool_id"]] = (r["server"], r["tool"])
    out = {}
    for tid in tools:
        repo, tool = meta[tid]
        for scan in ("data/results/scan_v2", "data/results/scan"):
            p = ROOT / scan / f"{repo.replace('/', '__')}.jsonl"
            if not p.exists():
                continue
            for line in p.read_text(encoding="utf-8").splitlines():
                t = json.loads(line)
                if t.get("tool") == tool and t.get("annotations_kind") not in ("none", "unresolved"):
                    out[tid] = t["annotations"]
                    break
            if tid in out:
                break
    return out


def decide(rule, claims, ann):
    own = [c for c in claims if c["actor"] in (None, "tool", "None") and c["polarity"] != "not_stated"]
    aff = lambda e: [c for c in own if c["effect"] == e and c["polarity"] == "affirmed"]
    unc = lambda e: [c for c in own if c["effect"] == e and c["polarity"] == "uncertain"]
    if rule == "DM3":
        if ann.get("readOnlyHint") != "true":
            return None
        if aff("write") or aff("delete"):
            return "inconsistent"
        return "unresolved" if unc("write") or unc("delete") or aff("execute") else "none"
    if rule in ("DM2", "DM2b"):
        if ann.get("destructiveHint") != "false" or ann.get("readOnlyHint") == "true":
            return None
        harmful = {"modifying", "overwrite"} if rule == "DM2" else {"overwrite"}
        if aff("delete") or any(c["mode"] in harmful for c in aff("write")):
            return "inconsistent"
        if unc("write") or unc("delete") or any(c["mode"] in (None, "None", "unknown") for c in aff("write")):
            return "unresolved"
        return "none"
    if rule == "DM1":
        if ann.get("openWorldHint") != "false":
            return None
        if any(c["world"] == "open" for c in aff("network")):
            return "inconsistent"
        if unc("network") or any(c["world"] in (None, "None", "unknown") for c in aff("network")):
            return "unresolved"
        return "none"


def kappa(pairs):
    n = len(pairs)
    if not n:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/results/rq_da_40.md"))
    a = ap.parse_args()
    t_rows = sheet_rows(ROOT / "labeling/d_labels_v1/d_eval_40_tasneem_done.xlsx")
    m_rows = sheet_rows(ROOT / "labeling/d_labels_v1/d_eval_40_menna_done.xlsx")
    sources = {"tasneem": claims_by_tool(t_rows), "menna": claims_by_tool(m_rows),
               "adjudicated (provisional)": claims_by_tool(adjudicated(t_rows))}
    tools = sorted(sources["tasneem"])
    ann = annotations(tools)
    lines = ["# D↔A on the 40 development tools", "",
             f"Tools: {len(tools)}; with readable annotations: {len(ann)}. Mapping: draft v0.1 plus the three changes listed in",
             "rules_v1.0_FROZEN.md (pending Menna's confirmation). Adjudicated labels are LLM-proposed and unreviewed.", "",
             "| labels | rule | applies | inconsistent | none | unresolved | inconsistent tools |", "|---|---|---|---|---|---|---|"]
    decisions = {}
    for src, by in sources.items():
        for rule in RULES:
            d = {t: decide(rule, by.get(t, []), ann[t]) for t in tools if t in ann}
            d = {t: v for t, v in d.items() if v is not None}
            decisions[(src, rule)] = d
            c = Counter(d.values())
            inc = ", ".join(sorted(t.split(":")[1] for t, v in d.items() if v == "inconsistent")) or "-"
            lines.append(f"| {src} | {rule} | {len(d)} | {c['inconsistent']} | {c['none']} | {c['unresolved']} | {inc} |")
    lines += ["", "Agreement between the annotators on the decisions (Cohen's kappa over tools where the rule applies):", ""]
    for rule in RULES:
        dt, dm = decisions[("tasneem", rule)], decisions[("menna", rule)]
        pairs = [(dt[t], dm[t]) for t in dt if t in dm]
        agree = sum(x == y for x, y in pairs)
        lines.append(f"- {rule}: {agree}/{len(pairs)} identical decisions, kappa {kappa(pairs):.2f}")
    adj = "adjudicated (provisional)"
    any_inc = {t for rule in ("DM1", "DM2", "DM3") for t, v in decisions[(adj, rule)].items() if v == "inconsistent"}
    applies = {t for rule in ("DM1", "DM2", "DM3") for t in decisions[(adj, rule)]}
    lines += ["", f"Tools with at least one D↔A inconsistency (adjudicated, DM1–DM3): {len(any_inc)} of {len(applies)} tools with an applicable hint."]
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
