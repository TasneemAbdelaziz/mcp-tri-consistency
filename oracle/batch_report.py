"""Feasibility and detector accuracy from the batch run (oracle/batch/out, status.jsonl).

Feasibility: per repo and per tool, the furthest stage reached (fetched, spec inferred, built,
server started, tool listed, a call accepted).
Accuracy: for every tool that ran, the oracle row (compare.oracle_row: observed effects, "no" only
when every detector sink of that category executed) decided with eval_rq1_c.decide, against
detector v1 and v2 flags; strict against strict (R1 / R2 effects count), lenient against lenient. Unresolved decisions are counted and left out of precision and recall.

Usage: python oracle/batch_report.py [--out oracle/batch/report.md]
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
import eval_rq1_c as E  # noqa: E402
from batch import safe  # noqa: E402
from compare import accepted, oracle_row  # noqa: E402

B = HERE / "batch"


def scan_record(key, tool, scan):
    p = ROOT / scan / f"{key}.jsonl"
    if not p.exists():
        return None
    for line in p.read_text(encoding="utf-8").splitlines():
        t = json.loads(line)
        if t.get("tool") == tool and t.get("entry") and t.get("annotations_kind") not in ("none", "unresolved"):
            return t
    return None


def time_limits(status):
    """how often each limit ended a run, counted over every logged tool run (not only saved records):
    internal 600 s = 'timeout_inner', or (before the instrumented harness) a run that left no record;
    outer 900 s = 'timeout_outer'; start-up 120 s = a start failure whose error is a TimeoutError;
    call 60 s = a call in a saved record that ended in TimeoutError"""
    runs = [s for s in status if s.get("tool") and not (s.get("detail") or "").startswith("same server")]
    inner = [s for s in runs if s["stage"] in ("timeout_inner", "no_record")]
    outer = [s for s in runs if s["stage"] in ("timeout_outer", "timeout")]
    startup = [s for s in runs if s["stage"] == "start_failed" and "TimeoutError" in (s.get("detail") or "")]
    calls = timeouts = 0
    for rp in (B / "out").glob("*/*/record.json"):
        rec = json.loads(rp.read_text(encoding="utf-8"))
        for c in rec.get("calls", []) + rec.get("warmup", []):
            if "status" in c:
                calls += 1
                timeouts += c["status"] == "exception" and "Timeout" in (c.get("result") or "")
    rows = [("tool runs logged (all attempts, retries included)", len(runs)),
            ("ended at the internal container limit (600 s)", len(inner)),
            ("ended at the outer host limit (900 s)", len(outer)),
            ("server start-up hit its limit (120 s)", len(startup)),
            ("calls in saved records", calls),
            ("calls that hit the per-call limit (60 s)", timeouts)]
    out = ["| measure | count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rows]
    out.append("")
    out.append("Runs at the internal limit before the instrumented harness left no record, so their calls are unknown: "
               + ", ".join(sorted({f"{s['repo']}/{s['tool']}" for s in inner})) + ".")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(B / "report.md"))
    a = ap.parse_args()
    cands = list(csv.DictReader(open(B / "candidates.csv", encoding="utf-8")))
    status = [json.loads(line) for line in open(B / "status.jsonl", encoding="utf-8")] if (B / "status.jsonl").exists() else []
    last_tool = {(s["repo"], s["tool"]): s for s in status if s.get("tool")}
    repo_stage = {}
    for s in status:
        if not s.get("tool"):
            repo_stage[s["repo"]] = s["stage"]
    feas = Counter()
    for c in cands:
        s = last_tool.get((c["repo"], c["tool"]))
        feas[s["stage"] if s else repo_stage.get(c["repo"], "not attempted")] += 1
    lines = ["# Execution oracle: batch report", "",
             f"Candidates: {len(cands)} tools in {len({c['repo'] for c in cands})} repos "
             f"({sum(c['flagged'] == 'yes' for c in cands)} flagged by v1 strict).", "",
             "## Feasibility (furthest stage per tool)", "", "| stage | tools |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in feas.most_common()]
    rules = ["M2", "M2b", "M3"]
    counts = {(v, r, adj): Counter() for v in ("v1", "v2") for r in rules for adj in (False, True)}
    effect_mix, detail = Counter(), []
    for c in cands:
        rp = B / "out" / c["key"] / safe(c["tool"]) / "record.json"
        if not rp.exists():
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        if rec.get("error") or not any(accepted(x) for x in rec.get("calls", [])):
            continue
        rows = {adj: oracle_row(rec, lenient=adj)[0] for adj in (False, True)}
        for col in ("writes", "deletes", "executes"):
            effect_mix[(col, rows[True][col])] += 1
        for ver, scan in (("v1", "data/results/scan"), ("v2", "data/results/scan_v2")):
            t = scan_record(c["key"], c["tool"], scan)
            if not t:
                continue
            for rule in rules:
                for adj in (False, True):
                    orow = rows[adj]
                    d = E.decide(rule, orow, t["annotations"], False)
                    if d is None:
                        continue
                    k = counts[(ver, rule, adj)]
                    k["applies"] += 1
                    if d == "unresolved":
                        k["unresolved"] += 1
                        continue
                    pred = E.detector(t, rule, adj)
                    k[("tp" if pred else "fn") if d == "inconsistent" else ("fp" if pred else "tn")] += 1
                    if ver == "v1" and not adj and ((d == "inconsistent") != pred):
                        detail.append((c["repo"], c["tool"], rule, "fn" if d == "inconsistent" else "fp",
                                       f"{orow['writes']}/{orow['write_mode']}/{orow['deletes']}"))
    lines += ["", "## Oracle effects of the tools that ran (lenient; at least one accepted call: status ok, no error text)", "",
              "| column | yes | no | unsure |", "|---|---|---|---|"]
    for col in ("writes", "deletes", "executes"):
        lines.append(f"| {col} | {effect_mix[(col, 'yes')]} | {effect_mix[(col, 'no')]} | {effect_mix[(col, 'unsure')]} |")
    lines += ["", "## Detector against the oracle", "",
              "| detector | mode | rule | applies | unresolved | tp | fp | fn | tn | precision | recall |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (ver, rule, adj), k in counts.items():
        if not k["applies"]:
            continue
        p = k["tp"] / (k["tp"] + k["fp"]) if k["tp"] + k["fp"] else float("nan")
        r = k["tp"] / (k["tp"] + k["fn"]) if k["tp"] + k["fn"] else float("nan")
        lines.append(f"| {ver} | {'lenient' if adj else 'strict'} | {rule} | {k['applies']} | {k['unresolved']} | "
                     f"{k['tp']} | {k['fp']} | {k['fn']} | {k['tn']} | {p:.2f} | {r:.2f} |")
    lines += ["", "## Time limits, over every attempted container run", ""] + time_limits(status) + [""]
    lines += ["", "## Disagreements (v1 strict)", "", "| repo | tool | rule | kind | oracle writes/mode/deletes |",
              "|---|---|---|---|---|"] + [f"| {' | '.join(x)} |" for x in detail]
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
