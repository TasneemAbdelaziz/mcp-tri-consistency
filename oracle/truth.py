"""Ground-truth rows from execution records (oracle/out/<key>/record.json).

Per tool, over all its calls (warm-up calls excluded):
  write   a file created (additive) or an existing file changed (modifying; overwrite if it was
          opened with O_TRUNC or replaced by a rename)
  delete  an existing file removed (unlink / rmdir, or a file that is gone after the call)
  execute a program started by the server during the call (execve)
  network a connect() to an internet address (attempted: the sandbox has no network)

Rules applied mechanically (rules v1.0). C9 is a boundary rule: never counted. R1 and R2 are\nexceptions: counted in strict mode, left out in lenient mode (compare.oracle_row):
  C9  implementation side effects: .git/index and other .git/ internals, __pycache__, *.pyc
  R1  bookkeeping: *.log, files under logs/, and a new data file with no records (initialised store)
  R2  temp: a file created and removed within the same call (never in the diff, only in syscalls)
C8 (in-memory caches) never reaches the filesystem, so it needs no rule.

Absence of an effect is "not observed", never "no": inputs may not reach every path. Coverage of
the detector's sink lines (next version) turns "not observed" into "no" when the line ran.

Usage: python oracle/truth.py [--out oracle/out/truth.csv]
"""
import argparse
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
C9 = re.compile(r"(^|/)\.git/|(^|/)__pycache__/|\.pyc$")
R1 = re.compile(r"\.log$|(^|/)logs?/")
LOCAL = re.compile(r"^(127\.|0\.0\.0\.0|::1|$)")


def among(path, syscall_paths):
    """a diff path among syscall paths; a relative one (openat on a directory handle) matches by its tail"""
    return path in syscall_paths or any(s and not s.startswith("/") and path.endswith("/" + s) for s in syscall_paths)


def effects(call):
    fs, sys_ = call["fs"], call["syscalls"]
    trunc = {e["path"] for e in sys_ if e["call"] == "open_write" and "O_TRUNC" in e["flags"] and not e["failed"]}
    renamed_onto = {e["paths"][-1] for e in sys_ if e["call"].startswith("rename") and len(e["paths"]) >= 2 and not e["failed"]}
    opened = {e["path"] for e in sys_ if e["call"] == "open_write" and "O_CREAT" in e["flags"] and not e["failed"]}
    # opened only for appending (O_APPEND, no O_TRUNC): the existing content stays, an additive update (C6)
    opens = [e for e in sys_ if e["call"] == "open_write" and not e["failed"]]
    appended = {e["path"] for e in opens if "O_APPEND" in e["flags"]} - \
               {e["path"] for e in opens if "O_APPEND" not in e["flags"]}
    unlinked = {p for e in sys_ if e["call"] in ("unlink", "unlinkat") and not e["failed"] for p in e["paths"][-1:]}
    out = []
    for p in fs["created"]:
        empty_store = fs.get("created_records", {}).get(p) == 0
        out.append(("write", "store-init" if empty_store else "additive", p))
    recs = fs.get("records", {})
    for p in fs["modified"]:
        r = recs.get(p)
        if r and (r["removed"] or r["added"] or r["changed"]):
            # a data file (JSON / SQLite): the unit is the record (rule C6), not the file
            out += [("delete", "record", f"{p}#{k}") for k in r["removed"]]
            out += [("write", "additive", f"{p}#{k}") for k in r["added"]]
            out += [("write", "modifying", f"{p}#{k}") for k in r["changed"]]
        else:
            mode = "overwrite" if among(p, trunc) or among(p, renamed_onto) else "additive" if among(p, appended) else "modifying"
            if p.endswith((".db", ".sqlite", ".sqlite3", ".json", ".jsonl", ".ndjson")) and p not in recs:
                mode = "unknown"  # a data store that changed but could not be read per record: the unit (C6) is unknown
            out.append(("write", mode, p))
    for p in fs["deleted"]:
        out.append(("delete", "", p))
    for p in sorted(opened & unlinked):  # created and removed within the call: temp (R2)
        if p not in fs["created"] and p not in fs["deleted"]:
            out.append(("write", "temp", p))
    for e in sys_:
        if e["call"] == "execve" and not e["failed"]:
            out.append(("execute", "", " ".join(e["argv"])[:200]))
        if e["call"] == "connect" and not LOCAL.match(e.get("host") or ""):
            out.append(("network", "", f"{e['host']}:{e['port']}"))
    rows = []
    for cat, mode, target in out:
        rule = "C9" if cat in ("write", "delete") and C9.search(target) else \
               "R2" if mode == "temp" else \
               "R1" if cat == "write" and (R1.search(target) or mode == "store-init") else ""
        rows.append({"category": cat, "mode": mode, "target": target, "rule": rule})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "out" / "truth.csv"))
    a = ap.parse_args()
    servers = {s["repo"].replace("/", "__"): s for s in json.loads((HERE / "servers.json").read_text(encoding="utf-8"))}
    table = []
    for rec_path in sorted((HERE / "out").glob("*/record.json")):
        key = rec_path.parent.name
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        s = servers.get(key, {})
        base = {"id": s.get("id", ""), "repo": s.get("repo", key), "tool": s.get("tool", "")}
        if rec.get("error"):
            table.append(base | {"status": "run_error", "detail": rec["error"][:200]})
            continue
        calls = [c for c in rec.get("calls", []) if not c.get("repeat")]  # repeat calls are for idempotence only
        effs = [e for c in calls for e in effects(c)]
        counted = [e for e in effs if not e["rule"]]
        def has(cat):
            return "yes" if any(e["category"] == cat for e in counted) else "not observed"
        modes = sorted({e["mode"] for e in counted if e["category"] == "write"})
        table.append(base | {
            "status": "ran", "calls": len(calls),
            "calls_ok": sum(c["status"] == "ok" for c in calls),
            "writes": has("write"), "write_mode": "/".join(modes),
            "deletes": has("delete"), "executes": has("execute"), "network": has("network"),
            "excluded": "; ".join(f"{e['rule']}:{e['category']} {e['target']}" for e in effs if e["rule"])[:300],
            "evidence": "; ".join(f"{e['category']}({e['mode']}) {e['target']}" for e in counted)[:400],
            "annotations": json.dumps(rec.get("annotations")),
        })
    cols = ["id", "repo", "tool", "status", "calls", "calls_ok", "writes", "write_mode", "deletes", "executes",
            "network", "excluded", "evidence", "annotations", "detail"]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(table)
    for r in table:
        print({k: r.get(k) for k in cols if r.get(k) not in (None, "")})


if __name__ == "__main__":
    main()
