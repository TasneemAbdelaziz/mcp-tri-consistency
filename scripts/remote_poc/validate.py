"""Evidence validation V (designed after seeing the development results; post hoc on this set):
  1. an explicit verb in the call expression decides (E1 wins over the model);
  2. otherwise the model's answer is kept only if its quoted evidence is at the operation (its first 25 characters
     occur in the call expression; whitespace, quote style, backslashes and semicolons ignored) or in the given evidence text; else "unresolved".
Applied to E3A and E5. Usage: python scripts/remote_poc/validate.py
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/results/remote_poc"
sys.path.insert(0, str(Path(__file__).parent))
from build_ops import verb_reference  # noqa: E402
from run_llm import CAT  # noqa: E402


def norm(t):
    """Whitespace, quote style, backslashes and semicolons ignored."""
    return re.sub(r"[\s;\\]", "", re.sub(r"[\"`]", "'", t or ""))


def validate(key_row, out, quote=""):
    v = verb_reference(key_row.get("call_expression") or key_row["code"])
    if v:
        return v
    ev = norm(out["evidence"])
    hay = norm(key_row.get("call_expression") or key_row["code"]) + norm(quote)
    return out["effect"] if ev and (ev[:25] in hay or norm(key_row["code"]) in ev) else "unresolved"


def main():
    key = {k["op_id"]: k for k in map(json.loads, open(OUT / "ops_key.jsonl", encoding="utf-8"))}
    refs = {r["op_id"]: r for r in map(json.loads, open(OUT / "references_semantic_DRAFT.jsonl", encoding="utf-8"))}
    llm = defaultdict(dict)
    for r in map(json.loads, open(OUT / "llm_outputs.jsonl", encoding="utf-8")):
        llm[r["op_id"]][r["method"]] = r
    sets = {"sanity positives (9)": [o for o, k in key.items() if k["kind"] == "positive" and k["reference"]],
            "GET controls (20)": [o for o, k in key.items() if k["kind"] == "control"],
            "semantic with a reference (9)": [o for o, r in refs.items() if r["category"]]}
    ref = lambda o: CAT[key[o]["reference"]] if key[o]["reference"] else refs[o]["category"]
    L = ["| set | method | decided | correct | false alarms |", "|---|---|---|---|---|"]
    for name, ids in sets.items():
        for m in ("E3A", "E3A+V", "E5", "E5+V"):
            base = m.split("+")[0]
            have = [o for o in ids if base in llm[o]]
            if not have:
                continue
            p = {o: (validate(key[o], llm[o][base], refs.get(o, {}).get("quote", "")) if "+V" in m else llm[o][base]["effect"]) for o in have}
            dec = [o for o in have if p[o] != "unresolved"]
            cor = sum(CAT[p[o]] == ref(o) for o in dec)
            fa = sum(CAT[p[o]] in ("write", "delete", "execute") for o in have) if "controls" in name else "—"
            L.append(f"| {name} | {m} | {len(dec)}/{len(have)} | {cor} | {fa} |")
    print("\n".join(L))
    return L


if __name__ == "__main__":
    main()
