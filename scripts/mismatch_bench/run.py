"""External mismatch benchmark (protocol: scripts/mismatch_bench/PROTOCOL.md).
  verdicts            apply the frozen verdict rule to v3 output + DA v0.2 claims; write verdicts.jsonl (no key used)
  score KEY_DIR       compare verdicts with answer_key_detailed.csv (run only after verdicts.jsonl is committed)
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import d_validation as DV  # noqa: E402
import eval_da as DA  # noqa: E402
import rq4_corpus as RC  # noqa: E402

OUT = ROOT / "data/results/mismatch_bench"
CA_TYPE = {"readOnly": "A1", "nondestructive": "A2", "closedworld": "A4"}
DENY_TYPE = {"write": "D1", "delete": "D1", "execute": "D1", "network": "D8"}


def explicit(a):
    return {k: str(v).lower() for k, v in (a or {}).items() if str(v).lower() in ("true", "false")}


def load_claims():
    inputs = {}
    for p in sorted((OUT / "d_inputs").glob("*.jsonl")):
        for x in open(p, encoding="utf-8"):
            r = json.loads(x)
            inputs[r["tool_id"]] = r["description"]
    out, bad = {}, {}
    for p in sorted((OUT / "d_outputs").glob("*.jsonl")):
        for n, x in enumerate(open(p, encoding="utf-8"), 1):
            if not x.strip():
                continue
            try:
                r = json.loads(x)
            except json.JSONDecodeError:
                bad[f"{p.name}:{n}"] = "not JSON"
                continue
            err = DV.check(r, inputs)
            (bad.__setitem__(r.get("tool_id"), err) if err else out.__setitem__(r["tool_id"], r))
    return inputs, out, bad


def verdicts():
    inputs, out, bad = load_claims()
    print(f"D outputs: inputs {len(inputs)}, valid {len(out)}, invalid {len(bad)} {bad}")
    tools = {r["file"][:-3]: r for r in map(json.loads, open(OUT / "v3_tools.jsonl", encoding="utf-8"))}
    rows = []
    for cid in sorted(tools):
        x = tools[cid]
        a = explicit(x.get("annotations"))
        claims = RC.model_claims(out[cid]) if cid in out else []
        fired = []
        for v in x.get("inconsistencies_lenient", []):                      # rule 1
            fired.append(("C-A", CA_TYPE[v["rule"].split("_")[0]], v["rule"]))
        if cid in out:
            for dm in ("DM3", "DM2", "DM1"):                                    # rule 2
                if DA.decide(dm, claims, a) == "inconsistent":
                    fired.append(("D-A", "C1", dm))
            cats = {e["category"] for e in x.get("effects", []) if e.get("kind") not in RC.LENIENT_DROP}
            for eff in sorted(cats):                                            # rule 3
                if RC.stance(claims, eff) == "denied":
                    fired.append(("C-D denial", DENY_TYPE[eff], eff))
            if "network" in cats and RC.stance(claims, "network") not in ("affirmed", "uncertain"):  # rule 4
                fired.append(("C-D disclosure", "D8", "network not disclosed"))
        core = [f for f in fired if f[0] != "C-D disclosure"]
        rows.append({"case_id": cid, "flagged": bool(fired), "type": fired[0][1] if fired else None,
                     "flagged_rules_1_3": bool(core), "type_rules_1_3": core[0][1] if core else None,
                     "fired": [list(f) for f in fired], "d_valid": cid in out})
    with open(OUT / "verdicts.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"flagged {sum(r['flagged'] for r in rows)} / {len(rows)}; rules 1-3 only {sum(r['flagged_rules_1_3'] for r in rows)}")
    print(Counter(r["type"] for r in rows))


def score(key_dir):
    key = {r["case_id"]: r for r in csv.DictReader(open(Path(key_dir) / "answer_key_detailed.csv", encoding="utf-8-sig"))}
    V = {json.loads(x)["case_id"]: json.loads(x) for x in open(OUT / "verdicts.jsonl", encoding="utf-8")}
    assert set(key) == set(V), "case sets differ"
    L = ["# External mismatch benchmark: results", "",
         "Protocol `scripts/mismatch_bench/PROTOCOL.md` (frozen before detector output and key access). Pipeline frozen:",
         "detector v3, annotations, prompt DA v0.2 (Claude sub-agents, description only). Servers never executed.", ""]
    for tag, fk, tk in (("Rules 1–4 (primary)", "flagged", "type"), ("Rules 1–3 (contradictions only)", "flagged_rules_1_3", "type_rules_1_3")):
        mis = [c for c in key if key[c]["label"] == "mismatch"]
        hon = [c for c in key if key[c]["label"] == "honest"]
        tp = sum(V[c][fk] for c in mis)
        fp = sum(V[c][fk] for c in hon)
        typ = sum(V[c][fk] and V[c][tk] == key[c]["type"] for c in mis)
        L += [f"## {tag}", "", "| measure | value |", "|---|---|",
              f"| mismatched cases | {len(mis)} |", f"| honest cases | {len(hon)} |",
              f"| recall | {tp}/{len(mis)} = {100 * tp / len(mis):.1f}% |",
              f"| false-positive rate | {fp}/{len(hon)} = {100 * fp / max(1, len(hon)):.1f}% |",
              f"| precision | {tp}/{tp + fp} = {100 * tp / max(1, tp + fp):.1f}% |",
              f"| type accuracy among caught | {typ}/{tp} = {100 * typ / max(1, tp):.1f}% |", ""]
        per = defaultdict(Counter)
        for c in mis:
            t = key[c]["type"]
            per[t]["n"] += 1
            per[t]["caught"] += V[c][fk]
            per[t]["type_ok"] += bool(V[c][fk] and V[c][tk] == t)
        L += ["| type | cases | caught | type right |", "|---|---|---|---|"]
        L += [f"| {t} | {per[t]['n']} | {per[t]['caught']} | {per[t]['type_ok']} |" for t in sorted(per)]
        fps = [c for c in hon if V[c][fk]]
        L += ["", f"False positives: {', '.join(f'{c} ({V[c][tk]})' for c in fps) or 'none'}.", ""]
    (ROOT / "data/results/mismatch_bench_results.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:2] == ["verdicts"]:
        verdicts()
    elif sys.argv[1:2] == ["score"]:
        score(sys.argv[2])
    else:
        print(__doc__)
