"""Oracle vs detector vs human labels, per tool and rule (M1, M2, M2b, M3 of mapping_v0.4).

The oracle row is built from the execution records (oracle/out/<key>/record.json, effects as in
truth.py) in the shape of an adjudication row, and decided with the same decide() as RQ1:
  effect observed                                   -> yes (write mode from the observation)
  not observed, every detector sink of that category
    executed in some call (coverage)                -> no
  not observed, a sink never executed               -> unsure (rule unresolved)
M1 needs the interaction domain: a connect() to a non-local address -> open; otherwise unresolved
(no network was observed, but the sandbox cannot tell a closed domain from an unreached request).

Usage: python oracle/compare.py [--annotator NAME X.xlsx ...] [--out oracle/out/compare.md]
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
import eval_rq1_c as E  # noqa: E402
from truth import effects  # noqa: E402

CATS = {"write": "writes", "delete": "deletes", "execute": "executes", "network": "network"}
MODE_RANK = ["additive", "modifying", "overwrite"]


ERROR_TEXT = re.compile(r"^\W*(error|failed|failure|could not|cannot|can't|unable|not installed|exception|traceback)\b", re.I)


def accepted(call):
    """the tool did its work: no protocol error and no error text in place of a result
    ("Error: Taskwarrior is not installed", "Could not connect to Pure Data")"""
    return call["status"] == "ok" and not ERROR_TEXT.search(call.get("result") or "")


def missing_programs(calls):
    """programs the server tried to start that are not in the sandbox (every execve of that name failed);
    what they would have written or deleted cannot be observed"""
    ok, failed = set(), set()
    for c in calls:
        for e in c["syscalls"]:
            if e["call"] == "execve" and e.get("argv"):
                (failed if e["failed"] else ok).add(Path(e["argv"][0]).name)
    return sorted(failed - ok)


def oracle_row(rec, lenient=False):
    """strict: every effect counts except C9 (a boundary rule); lenient: the exceptions R1 / R2 are left out too"""
    calls = [c for c in rec.get("calls", []) if not c.get("repeat")]  # repeat calls are for idempotence only
    counted = [e for c in calls for e in effects(c) if e["rule"] != "C9" and not (lenient and e["rule"])]
    missing = missing_programs(calls)
    sinks = rec["spec"].get("sinks") or []
    reached = {s["i"]: False for s in sinks}
    for c in calls:
        for r in c.get("reach", []):
            reached[r["i"]] = reached[r["i"]] or bool(r["reached"])
    row, why = {"special_case": "", "notes": ""}, {}
    for cat, col in CATS.items():
        obs = [e for e in counted if e["category"] == cat]
        # sinks of an exception kind (bookkeeping, cleanup, temp, ...) decide nothing in lenient mode
        pred = [s for s in sinks if s["category"] == cat and (not lenient or s.get("kind") in (None, "plain"))]
        if obs:
            row[col] = "yes"
        elif missing and cat in ("write", "delete"):
            row[col] = "unsure"
            why[col] = f"external program not in the sandbox: {', '.join(missing)[:80]}"
        elif all(reached[s["i"]] for s in pred):
            row[col] = "no"
        else:
            row[col] = "unsure"
            why[col] = f"{sum(not reached[s['i']] for s in pred)}/{len(pred)} {cat} sinks never executed"
    modes = [e["mode"] for e in counted if e["category"] == "write" and e["mode"] in MODE_RANK]
    row["write_mode"] = max(modes, key=MODE_RANK.index) if modes else ""
    # a changed data store that could not be read per record: the mode is unknown unless a harmful one is seen
    if row["write_mode"] in ("", "additive") and any(e["category"] == "write" and e["mode"] == "unknown" for e in counted):
        row["write_mode"] = "unknown"
    if any(e["category"] == "delete" and e["mode"] == "record" for e in counted):
        row["deletes"] = "yes"  # a record removed from a data file (C6)
    if row["network"] == "yes":
        row["notes"] = "interaction_domain: open"
    return row, why


def human_rows(workbook):
    """tool -> row of one annotator's workbook (first sheet, same columns as the adjudication)"""
    import openpyxl
    ws = openpyxl.load_workbook(workbook).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    out = {}
    for r in rows[1:]:
        d = {k: ("" if v is None else str(v)) for k, v in zip(rows[0], r)}
        if d.get("id"):
            out[d["id"]] = d
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--annotator", nargs=2, action="append", metavar=("NAME", "XLSX"),
                    help="default: tasneem and menna, labeling/c_labels_v1/c_eval_40_<name>_done.xlsx")
    ap.add_argument("--out", default=str(HERE / "out" / "compare.md"))
    a = ap.parse_args()
    servers = json.loads((HERE / "servers.json").read_text(encoding="utf-8"))
    ann_books = a.annotator or [(n, str(ROOT / f"labeling/c_labels_v1/c_eval_40_{n}_done.xlsx")) for n in ("tasneem", "menna")]
    humans = {n: human_rows(x) for n, x in ann_books}
    lines = ["# Oracle vs detector vs human labels", "",
             "Per tool: the effects each source gives, then each rule that applies (strict).", "",
             "| id | tool | source | writes | mode | deletes | executes | network | M1 | M2 | M2b | M3 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    agree = {n: {"agree": 0, "decided": 0} for n in humans}
    unresolved = 0
    det = {}
    for s in servers:
        key = s["repo"].replace("/", "__")
        rp = HERE / "out" / key / "record.json"
        if s.get("skip") or not rp.exists():
            lines.append(f"| {s['id']} | {s['tool']} | oracle | not run: {s.get('skip', 'no record')[:60]} |||||||||")
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        if rec.get("error"):
            lines.append(f"| {s['id']} | {s['tool']} | oracle | run error |||||||||")
            continue
        orow, why = oracle_row(rec)
        rows = [("oracle", orow)] + [(n, h.get(s["id"])) for n, h in humans.items()]
        for src, r in rows:
            if r is None:
                lines.append(f"| {s['id']} | {s['tool']} | {src} | not labelled |||||||||")
                continue
            ann = None
            dec = []
            for rule in E.RULES:
                if ann is None:
                    E.set_scan("data/results/scan")
                    ann = E.record_for({"definition": f"https://github.com/{s['repo']}/blob/x", "tool": s["tool"]})["annotations"]
                d = E.decide(rule, r, ann, False)
                dec.append(d or "n/a")
            lines.append(f"| {s['id']} | {s['tool']} | {src} | {r['writes']} | {r['write_mode'] or ''} | {r['deletes']} | "
                         f"{r['executes']} | {r['network']} | " + " | ".join(dec) + " |")
            if src == "oracle":
                odec = dec
                unresolved += sum(o == "unresolved" for o in dec)
            else:
                for o, h in zip(odec, dec):
                    if o in ("inconsistent", "none"):
                        agree[src]["decided"] += 1
                        agree[src]["agree"] += o == h
        for ver, scan in (("v1", "data/results/scan"), ("v2", "data/results/scan_v2")):
            E.set_scan(scan)
            try:
                t = E.record_for({"definition": f"https://github.com/{s['repo']}/blob/x", "tool": s["tool"]})
            except (SystemExit, FileNotFoundError):
                continue
            flags = ["flag" if E.detector(t, rule, False) else "-" for rule in E.RULES]
            lines.append(f"| {s['id']} | {s['tool']} | detector {ver} | | | | | | " + " | ".join(flags) + " |")
            det.setdefault(ver, []).append((s["tool"], odec, flags))
        if why:
            lines.append(f"| | | oracle unsure | {'; '.join(why.values())} |||||||||")
    lines += [""] + [f"Oracle vs {n} (rule decisions the oracle decided): {v['agree']}/{v['decided']} agree" for n, v in agree.items()]
    lines += [f"Oracle unresolved rule decisions: {unresolved}", ""]
    for ver, items in det.items():
        c = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
        for _, odec, flags in items:
            for o, f in zip(odec, flags):
                if o in ("inconsistent", "none"):
                    c[("tp" if f == "flag" else "fn") if o == "inconsistent" else ("fp" if f == "flag" else "tn")] += 1
        lines.append(f"Detector {ver} against the oracle (strict, decided rules): {c}")
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
