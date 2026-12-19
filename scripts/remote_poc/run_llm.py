"""E3 (Qwen + code context, variants A and B), E4 (evidence + deterministic rules), E5 (Qwen + code + evidence).
Needs a running llama-server (OpenAI-compatible) at http://127.0.0.1:8088. Temperature 0, fixed seed.
Usage: python scripts/remote_poc/run_llm.py run | score
"""
import json
import re
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/results/remote_poc"
PROMPT = (Path(__file__).parent / "prompt_effect_v1.txt").read_text(encoding="utf-8")
EFFECTS = ["read", "write_additive", "write_non_additive", "delete", "execute", "network_only", "unresolved"]
SCHEMA = {"type": "object", "properties": {"effect": {"type": "string", "enum": EFFECTS}, "evidence": {"type": "string"},
          "confidence": {"type": "string", "enum": ["high", "medium", "low"]}}, "required": ["effect", "evidence", "confidence"]}
CAT = {"read": "read", "write_additive": "write", "write_non_additive": "write", "delete": "delete", "execute": "execute",
       "network_only": "network_only", "none": "none", "unresolved": "unresolved"}


def ask(user):
    body = {"messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": user}], "temperature": 0,
            "seed": 2036, "max_tokens": 200, "response_format": {"type": "json_object", "schema": SCHEMA}}
    req = urllib.request.Request("http://127.0.0.1:8088/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    r = json.load(urllib.request.urlopen(req, timeout=1800))
    txt = r["choices"][0]["message"]["content"]
    try:
        out = json.loads(txt)
        assert out["effect"] in EFFECTS
    except Exception:
        out = {"effect": "unresolved", "evidence": "", "confidence": "low", "invalid": txt[:200]}
    out["seconds"] = round(time.time() - t, 1)
    out["prompt_tokens"] = r.get("usage", {}).get("prompt_tokens")
    return out


def user_text(op, helper, evidence):
    s = f"Language: {op['lang']}\n\nCode:\n```\n{op['context_a']}\n```\n"
    if helper and op.get("helper_definition"):
        s += f"\nDefinition of the called helper `{op['helper']}`:\n```\n{op['helper_definition']}\n```\n"
    if evidence:
        s += f"\nEvidence about the remote operation ({evidence['evidence_kind']}):\n\"{evidence['quote']}\"\n"
    return s


def e4_rule(quote):
    q = quote.lower()
    for pat, eff in ((r"\b(delete|remove)", "delete"), (r"\b(update|change|modif|replace|overwrite|set )", "write_non_additive"),
                     (r"\b(create|add|append|queue|say something)", "write_additive"), (r"\b(get|list|read|retriev)", "read")):
        if re.search(pat, q):
            return eff
    return "unresolved"


def run():
    ops = [json.loads(x) for x in open(OUT / "ops.jsonl", encoding="utf-8")]
    refs = {r["op_id"]: r for r in map(json.loads, open(OUT / "references_semantic_DRAFT.jsonl", encoding="utf-8")) if r["category"]}
    path = OUT / "llm_outputs.jsonl"
    done = {(r["op_id"], r["method"]) for r in map(json.loads, open(path, encoding="utf-8"))} if path.exists() else set()
    with open(path, "a", encoding="utf-8") as f:
        for op in ops:
            jobs = [("E3A", False, None), ("E3B", True, None)]
            if op["op_id"] in refs:
                jobs.append(("E5", True, refs[op["op_id"]]))
            for m, helper, ev in jobs:
                if (op["op_id"], m) in done:
                    continue
                out = ask(user_text(op, helper, ev))
                f.write(json.dumps({"op_id": op["op_id"], "method": m} | out, ensure_ascii=False) + "\n")
                f.flush()
                print(op["op_id"], m, out["effect"], out["seconds"], flush=True)


def score():
    key = {k["op_id"]: k for k in map(json.loads, open(OUT / "ops_key.jsonl", encoding="utf-8"))}
    refs = {r["op_id"]: r for r in map(json.loads, open(OUT / "references_semantic_DRAFT.jsonl", encoding="utf-8"))}
    base = {b["op_id"]: b for b in map(json.loads, open(OUT / "baselines.jsonl", encoding="utf-8"))}
    llm = defaultdict(dict)
    for r in map(json.loads, open(OUT / "llm_outputs.jsonl", encoding="utf-8")):
        llm[r["op_id"]][r["method"]] = r
    pred = defaultdict(dict)
    for oid in key:
        pred[oid]["E1"] = base[oid]["E1_verb_rule"]
        pred[oid]["E2"] = base[oid]["E2_v3"]
        for m in ("E3A", "E3B", "E5"):
            if m in llm[oid]:
                pred[oid][m] = llm[oid][m]["effect"]
        if refs.get(oid, {}).get("category"):
            pred[oid]["E4"] = e4_rule(refs[oid]["quote"])
    sets = {"sanity: positives (9)": [o for o, k in key.items() if k["kind"] == "positive" and k["reference"]],
            "sanity: GET controls (20)": [o for o, k in key.items() if k["kind"] == "control"],
            "semantic with a reference (9 of 14)": [o for o, r in refs.items() if r["category"]]}
    def ref_cat(o):
        k = key[o]
        return CAT[k["reference"]] if k["reference"] else refs[o]["category"]
    L = []
    for name, ids in sets.items():
        L += [f"### {name}", "", "| method | decided | correct | accuracy on decided | correct yield | false alarms (write/delete/execute on a GET) |", "|---|---|---|---|---|---|"]
        for m in ("E1", "E2", "E3A", "E3B", "E4", "E5"):
            have = [o for o in ids if m in pred[o]]
            if not have:
                continue
            dec = [o for o in have if pred[o][m] != "unresolved"]
            cor = [o for o in dec if CAT[pred[o][m]] == ref_cat(o)]
            fa = sum(CAT[pred[o][m]] in ("write", "delete", "execute") for o in have) if "controls" in name else "—"
            acc = f"{len(cor)}/{len(dec)}" if dec else "—"
            L.append(f"| {m} | {len(dec)}/{len(have)} | {len(cor)} | {acc} | {len(cor)}/{len(have)} | {fa} |")
        L.append("")
    amb = [o for o, r in refs.items() if not r["category"]]
    L += ["### Semantic operations without a reference (not scored)", "", "| op | analyst (earlier) | E2 | E3A | E3B |", "|---|---|---|---|---|"]
    for o in amb:
        L.append(f"| {o} | {key[o]['analyst']} | {pred[o]['E2']} | {pred[o].get('E3A')} | {pred[o].get('E3B')} |")
    L += ["", "### Per operation (positives)", "", "| op | reference | E2 | E3A | E3B | E4 | E5 |", "|---|---|---|---|---|---|---|"]
    for o, k in key.items():
        if k["kind"] == "positive":
            r = k["reference"] or (refs[o]["category"] and f"{refs[o]['category']} {refs[o]['mode']}") or "—"
            L.append(f"| {o} | {r} | {pred[o]['E2']} | {pred[o].get('E3A')} | {pred[o].get('E3B')} | {pred[o].get('E4', '')} | {pred[o].get('E5', '')} |")
    # post-hoc measures added after the run (13 Dec), marked as such in the report
    def norm(t):
        return re.sub(r"\s+", "", t or "")
    L += ["", "### Post hoc: mode-level agreement and evidence grounding (LLM methods)", "",
          "Mode-level: additive vs non-additive also scored where the reference has a definite mode. Grounded: the quoted "
          "evidence is a substring of the operation's call expression (whitespace ignored) or of the given evidence text.", "",
          "| method | mode-level correct / with a definite mode | evidence grounded at the operation |", "|---|---|---|"]
    for m in ("E3A", "E3B", "E5"):
        mm = [o for o in key if m in llm[o]]
        definite = []
        for o in mm:
            k = key[o]
            ref = k["reference"] or (refs.get(o, {}).get("category") and refs[o]["mode"] in ("additive", "non_additive")
                                     and f"write_{refs[o]['mode']}")
            if ref and ref != "read":
                definite.append((o, ref))
        mc = sum(llm[o][m]["effect"] == ref for o, ref in definite)
        g = 0
        for o in mm:
            ev = norm(llm[o][m]["evidence"])
            hay = norm(key[o]["code"]) + norm(key[o].get("call_expression", "")) + norm(refs.get(o, {}).get("quote", ""))
            g += bool(ev) and (ev in hay or norm(key[o]["code"]) in ev)
        L.append(f"| {m} | {mc}/{len(definite)} | {g}/{len(mm)} |")
    secs = [r["seconds"] for d in llm.values() for r in d.values()]
    toks = [r["prompt_tokens"] or 0 for d in llm.values() for r in d.values()]
    L += ["", f"Model calls: {len(secs)}; seconds per call median {sorted(secs)[len(secs)//2] if secs else 0}, total {round(sum(secs))}; "
          f"prompt tokens median {sorted(toks)[len(toks)//2] if toks else 0}. Invalid JSON: "
          f"{sum('invalid' in r for d in llm.values() for r in d.values())}."]
    print("\n".join(L))
    return L


if __name__ == "__main__":
    {"run": run, "score": score}[sys.argv[1]]()
