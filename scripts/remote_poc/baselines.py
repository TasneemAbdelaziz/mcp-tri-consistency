"""E1 (verb rule) and E2 (frozen detector v3, run with --all on the pinned sources) per operation.
E2: the effects v3 reports whose sink is on the operation line or whose call path passes through it.
Writes data/results/remote_poc/baselines.jsonl
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from build_ops import verb_reference  # noqa: E402

OUT = ROOT / "data/results/remote_poc"
TMP = ROOT / "data/tmp/remote_poc"


def v3_label(effects):
    cats = {(e["category"], e.get("mode")) for e in effects}
    if any(c == "delete" for c, _ in cats):
        return "delete"
    if any(c == "write" for c, _ in cats):
        return "write_additive" if all(m == "additive" for c, m in cats if c == "write") else "write_non_additive"
    if any(c == "execute" for c, _ in cats):
        return "execute"
    if any(c == "network" for c, _ in cats):
        return "network_only"
    return "none"


def main():
    rows = []
    for k in map(json.loads, open(OUT / "ops_key.jsonl", encoding="utf-8")):
        r = k["repo"].replace("/", "__")
        hits = []
        for p in TMP.glob(f"{r}.*.jsonl"):
            for t in map(json.loads, open(p, encoding="utf-8")):
                for e in t.get("effects") or []:
                    on_line = e["file"] == k["file"] and e["line"] == k["line"]
                    via = any(s.split(":")[0] == k["file"] and s.rsplit(":", 1)[-1] == str(k["line"]) for s in e.get("path", []))
                    if on_line or via:
                        hits.append({"category": e["category"], "mode": e.get("mode"), "sink": e.get("sink")})
        uniq = [dict(t) for t in {tuple(sorted(h.items())) for h in hits}]
        rows.append({"op_id": k["op_id"], "E1_verb_rule": verb_reference(k["code"]) or "unresolved",
                     "E2_v3": v3_label(uniq), "E2_v3_effects": uniq})
    with open(OUT / "baselines.jsonl", "w", encoding="utf-8") as f:
        for x in rows:
            f.write(json.dumps(x) + "\n")
    key = {k["op_id"]: k for k in map(json.loads, open(OUT / "ops_key.jsonl", encoding="utf-8"))}
    for x in rows:
        k = key[x["op_id"]]
        print(x["op_id"], k["kind"][:3], "ref", k["reference"], "| E1", x["E1_verb_rule"], "| E2", x["E2_v3"], "| analyst", k["analyst"])


if __name__ == "__main__":
    main()
