"""Step 1 of the frozen RQ4 protocol (Menna branch, Week 4/RQ4_Automated_Protocol_FROZEN.md): A(t) for the
20-tool sample, read from the tool registration at the pinned commit. Never inferred from D or C.

Source: the pinned scan record (data/results/scan_v3; the v1 scan at the same commit when v2/v3 could not
download the repository), matched by repository, exact
tool name and pinned commit. A hint counts as explicit only when its value is the literal true or false.
  * no scan record, a different commit, or several records with conflicting values -> unresolved
  * a value that is not a literal (variable, expression) -> unresolved for that hint
  * hint absent from a readable annotation object -> omitted (outside the applicable denominator)
Applicable restrictive claims: readOnlyHint=true, destructiveHint=false, openWorldHint=false.

Usage: python scripts/rq4_sample20_A.py [IDs ...]   (default: the 18 retained Round 2 candidates and the 4 replacements)
Output: data/results/rq4_sample20_A.md and .csv
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HINTS = ["readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"]
RESTRICTIVE = {"readOnlyHint": "true", "destructiveHint": "false", "openWorldHint": "false"}
# Menna's candidate list (Week 4/RQ1_Round2_Independent_Candidates/RQ1_Selection_Audit.md) without the two deleted
# repositories (383, 387), plus the four replacements of data/results/round2_replacements.md
# values the scan could not read as literals, resolved statically from the pinned source (protocol step 1);
# each with its evidence, read at the pinned commit
STATIC = {
    ("sample_400:286", "readOnlyHint"): ("false", "server/src/mcp/registry.ts:71 readOnlyHint: !scope || "
                                         "!['activities:write', 'activities:import'].includes(scope); the tool is "
                                         "registered at line 216 with the constant scope 'activities:import' -> false"),
}
DEFAULT = [240, 12, 17, 71, 82, 100, 167, 386, 287, 133, 166, 248, 341, 286, 226, 84, 159, 90, 372, 272, 318, 293]


def main():
    ids = [f"sample_400:{int(x.split(':')[-1])}" for x in sys.argv[1:]] or [f"sample_400:{n}" for n in DEFAULT]
    key = {f"sample_400:{r['id']}": r for r in csv.DictReader(open(ROOT / "labeling/sample_v1/sample_400_key.csv", encoding="utf-8"))}
    rows = []
    for tid in ids:
        k = key[tid]
        same, source = [], ""
        for scan in ("scan_v3", "scan"):  # latest pinned scan; v1 scan (same commit) when v2/v3 could not download it
            f = ROOT / "data/results" / scan / (k["repo"].replace("/", "__") + ".jsonl")
            if f.exists():
                recs = [r for r in map(json.loads, open(f, encoding="utf-8")) if r.get("tool") == k["tool"]]
                same = [r for r in recs if r.get("sha", k["sha"]) == k["sha"]]
                if same:
                    source = scan
                    break
        row = {"tool_id": tid, "repo": k["repo"], "tool": k["tool"], "sha": k["sha"][:10],
               "records": len(same), "source": source, "where": "", "kind": "", "status": "ok"}
        if not same:
            row["status"] = "unresolved: no record at the pinned commit"
        vals = {}
        for h in HINTS:
            seen = {str((r.get("annotations") or {}).get(h)) for r in same if r.get("annotations_kind") not in ("none", "unresolved")}
            seen.discard("None")
            seen.discard("omitted")  # the scanner writes "omitted" for a hint absent from the annotation object
            if not same:
                vals[h] = "unresolved"
            elif not seen:
                vals[h] = "omitted"
            elif len(seen) > 1:
                vals[h] = "unresolved (conflicting: " + "/".join(sorted(seen)) + ")"
            else:
                v = seen.pop().lower()
                vals[h] = v if v in ("true", "false") else f"unresolved ({v})"
        if same:
            row["where"] = ", ".join(sorted({f"{r['file']}:{r['line']}" for r in same}))
            row["kind"] = ", ".join(sorted({r.get("annotations_kind", "") for r in same}))
            if any(r.get("annotations_kind") in ("none", "unresolved") for r in same):
                row["status"] = "check: annotations " + row["kind"]
        # the sample key holds the values read when the sample was drawn (v1 scan): cross-check
        for h in ("readOnlyHint", "destructiveHint", "openWorldHint"):
            kv = (k.get(h) or "").strip().lower()
            if kv and vals[h] in ("true", "false") and kv != vals[h]:
                row["status"] = f"check: {h} {vals[h]} at commit vs {kv} in sample key"
        notes = []
        for (t, h), (v, ev) in STATIC.items():
            if t == tid and vals[h].startswith("unresolved"):
                vals[h] = v
                notes.append(f"{h} resolved statically: {ev}")
        row["status"] = "; ".join([row["status"]] + notes)
        row.update(vals)
        row["applicable"] = ", ".join(f"{h}={v}" for h, v in RESTRICTIVE.items() if vals[h] == v) or "-"
        rows.append(row)

    cols = ["tool_id", "repo", "tool", "sha", *HINTS, "applicable", "source", "where", "kind", "records", "status"]
    with open(ROOT / "data/results/rq4_sample20_A.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    n_app = sum(r["applicable"] != "-" for r in rows)
    claims = sum(r["applicable"].count("=") for r in rows)
    lines = ["# RQ4 sample: annotation values A(t) at the pinned commits", "",
             "Step 1 of the frozen RQ4 protocol. Source: pinned scan records (scan_v3), matched by repository, exact",
             "tool name and commit. Literal values only; anything else is unresolved. Omitted hints are outside the",
             "applicable denominator. A is never inferred from D or C.", "",
             f"Tools: {len(rows)}; with at least one applicable restrictive hint: {n_app}; applicable (tool, hint) pairs: {claims}.", "",
             "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    (ROOT / "data/results/rq4_sample20_A.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
