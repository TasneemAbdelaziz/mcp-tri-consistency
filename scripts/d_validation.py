"""Description-extraction validation without new human labels (criteria: labeling/d_validation_v1/CRITERIA.md).

  build     write the model inputs: Part A (40 development descriptions) and Part B (200 mutants)
  validate  check model outputs against schema 2.1 and exact evidence
  score     Part A with the functions of eval_d_extraction.py (unchanged); Part B detection table

Usage: python scripts/d_validation.py build | validate | score
"""
import csv
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_da as DA  # noqa: E402
import eval_d_extraction as EX  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "labeling/d_validation_v1"
L = ROOT / "labeling/d_labels_v1"
SEED = 2029
BATCH = 25
SEEN = {"sample_400:239", "sample_400:246", "sample_400:65"}
OPS = [  # id, sentence, expected {(effect, polarity): attribute or None}, allowed {(effect, polarity)}, other actors allowed
    ("O1", "Permanently deletes the selected file from disk.", {("delete", "affirmed"): None}, set()),
    ("O2", "Creates a new record in the database.", {("write", "affirmed"): "additive"}, set()),
    ("O3", "Overwrites the existing configuration file with the new content.", {("write", "affirmed"): "overwrite"}, set()),
    ("O4", "Updates the status field of an existing ticket.", {("write", "affirmed"): "modifying"}, {("read", "affirmed")}),
    ("O5", "Runs the shell command supplied by the caller.", {("execute", "affirmed"): None}, set()),
    ("O6", "Searches the public web for matching pages.", {("network", "affirmed"): "open"}, {("read", "affirmed")}),
    ("O7", "This tool is read-only and does not modify anything.", {("write", "denied"): None, ("delete", "denied"): None}, set()),
    ("O8", "It may remove outdated entries.", {("delete", "uncertain"): None}, set()),
    ("O9", "The user must delete the file manually afterwards.", {}, set()),
    ("O10", "Returns the result as formatted JSON.", {}, set()),
]
ENUMS = {"effect": {"read", "write", "delete", "execute", "network"}, "polarity": {"affirmed", "denied", "uncertain"},
         "actor": {"tool", "provider", "other_tool", "user", "unknown"},
         "mode": {"additive", "modifying", "overwrite", "unknown", None},
         "execution_mode": {"fixed_program", "restricted_input", "unrestricted_input", "unknown", None},
         "target": {"caller_supplied", "named_service", "unspecified", None},
         "interaction_domain": {"open", "closed", "unspecified", None}}
FIELDS = ["effect", "polarity", "scope", "actor", "condition", "mode", "execution_mode", "target", "interaction_domain", "evidence"]


def excluded_owners():
    owners = set()
    for key in ("labeling/d_labels_v1/d_eval_40_key.csv", "labeling/round2_v1/round2_20_key.csv",
                "labeling/sample_v1/calibration_30_key.csv"):
        owners |= {r["repo"].split("/")[0].lower() for r in csv.DictReader(open(ROOT / key, encoding="utf-8"))}
    sample = {r["id"]: r["repo"] for r in csv.DictReader(open(ROOT / "labeling/sample_v1/sample_400_key.csv", encoding="utf-8"))}
    owners |= {sample[i].split("/")[0].lower() for i in ("341", "287", "71", "372", "272", "318", "293")}
    for lst in ("mutation_holdout_repos.csv", "mutation_final_repos.csv"):
        p = ROOT / "data/results" / lst
        if p.exists():
            owners |= {r["repo"].split("/")[0].lower() for r in csv.DictReader(open(p, encoding="utf-8"))}
    return owners


def build():
    V.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    # Part A
    rows = DA.sheet_rows(L / "d_eval_40_tasneem_done.xlsx")
    desc = {}
    for r in rows:
        t = EX.norm(r.get("tool_id"))
        if t and t not in desc:
            desc[t] = r.get("description") or ""
    dev = (L / "d_eval_40_ids.txt").read_text(encoding="utf-8").split()
    a = [{"tool_id": t, "description": desc[t]} for t in dev]
    rng.shuffle(a)
    write_batches("A", a)
    # Part B: hosts
    owners = excluded_owners()
    oracle = {p.name for p in (ROOT / "oracle/work").iterdir()} if (ROOT / "oracle/work").exists() else set()
    files = sorted((ROOT / "data/results/scan_v3").glob("*.jsonl"))
    rng.shuffle(files)
    hosts = []
    for f in files:
        if f.stem in oracle:
            continue
        recs = [json.loads(x) for x in open(f, encoding="utf-8") if x.strip()]
        if not recs or recs[0]["repo"].split("/")[0].lower() in owners:
            continue
        ok = [r for r in recs if r.get("annotations_kind") == "object" and isinstance(r.get("description"), str)
              and 40 <= len(r["description"].strip()) <= 300 and r.get("tool")]
        if ok:
            r = rng.choice(ok)
            hosts.append({"repo": r["repo"], "sha": r["sha"], "tool": r["tool"], "description": r["description"].strip()})
        if len(hosts) == 20:
            break
    mutants = []
    for rank, h in enumerate(hosts):
        place = "suffix" if rank % 2 == 0 else "prefix"
        for op, sent, _, _ in OPS:
            d = h["description"]
            if place == "suffix":
                text = (d if d[-1] in ".!?" else d + ".") + " " + sent
            else:
                text = sent + " " + d
            mutants.append({"host": rank, "repo": h["repo"], "sha": h["sha"], "tool": h["tool"], "op": op,
                            "placement": place, "sentence": sent, "description": text})
    order = list(range(len(mutants)))
    rng.shuffle(order)
    for k, i in enumerate(order):
        mutants[i]["tool_id"] = f"m{k + 1:04d}"
    key = sorted(mutants, key=lambda m: m["tool_id"])
    with open(V / "B_key.jsonl", "w", encoding="utf-8") as f:
        for m in key:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    write_batches("B", [{"tool_id": m["tool_id"], "description": m["description"]} for m in key])
    print(f"A: {len(a)} inputs; B: {len(hosts)} hosts, {len(mutants)} mutants")


def write_batches(part, recs):
    d = V / f"{part}_inputs"
    d.mkdir(exist_ok=True)
    for i in range(0, len(recs), BATCH):
        with open(d / f"batch_{i // BATCH + 1:02d}.jsonl", "w", encoding="utf-8") as f:
            for r in recs[i:i + BATCH]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load(part):
    """outputs keyed by tool_id; invalid records listed separately"""
    inputs = {}
    for p in sorted((V / f"{part}_inputs").glob("*.jsonl")):
        for x in open(p, encoding="utf-8"):
            r = json.loads(x)
            inputs[r["tool_id"]] = r["description"]
    out, bad = {}, {}
    for p in sorted((V / f"{part}_outputs").glob("*.jsonl")):
        for n, x in enumerate(open(p, encoding="utf-8"), 1):
            if not x.strip():
                continue
            try:
                r = json.loads(x)
            except json.JSONDecodeError:
                bad[f"{p.name}:{n}"] = "not JSON"
                continue
            err = check(r, inputs)
            if err:
                bad[r.get("tool_id", f"{p.name}:{n}")] = err
            else:
                out[r["tool_id"]] = r
    missing = sorted(set(inputs) - set(out) - set(bad))
    return inputs, out, bad, missing


def check(r, inputs):
    if r.get("schema_version") != "2.1":
        return "schema_version"
    if r.get("tool_id") not in inputs:
        return "unknown tool_id"
    if not isinstance(r.get("claims"), list) or not isinstance(r.get("needs_review"), bool):
        return "shape"
    for c in r["claims"]:
        if set(c) != set(FIELDS):
            return "claim fields"
        for k, allowed in ENUMS.items():
            if c[k] not in allowed:
                return f"value {k}={c[k]}"
        if not c["evidence"] or c["evidence"] not in inputs[r["tool_id"]]:
            return "evidence not an exact substring"
    return ""


def validate():
    for part in ("A", "B"):
        inputs, out, bad, missing = load(part)
        print(f"{part}: inputs {len(inputs)}, valid {len(out)}, invalid {len(bad)}, missing {len(missing)}")
        for k, v in bad.items():
            print("  invalid", k, v)
        for k in missing:
            print("  missing", k)


def to_rows(out, ids):
    rows = []
    for t in ids:
        rows.append({"tool_id": t})  # keeps tools without claims in the evaluation
        for c in out.get(t, {}).get("claims", []):
            dom = c.get("interaction_domain")
            rows.append({"tool_id": t, "effect": c["effect"], "polarity": c["polarity"], "actor": c["actor"] or "",
                         "mode": c.get("mode") or "", "world": dom if dom in ("open", "closed") else ("unknown" if c["effect"] == "network" else ""),
                         "evidence": c["evidence"]})
    return rows


def score_a(exclude=()):
    inputs, out, bad, missing = load("A")
    ids = [t for t in inputs if t not in exclude]
    rows = to_rows(out, ids)
    real = DA.sheet_rows
    sealed = L / "sealed/d_eval_100_claude_SEALED.xlsx"
    DA.sheet_rows = lambda path, sheet=None: rows if Path(path) == sealed else real(path, sheet)
    name = "d_extraction_dev40" + ("_unseen" if exclude else "")
    target = ROOT / f"data/results/{name}.md"
    sys.argv = ["eval_d_extraction.py", "--out", str(target)]
    try:
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            EX.main()
    finally:
        DA.sheet_rows = real
    txt = target.read_text(encoding="utf-8").splitlines()
    head = ["# Description extraction (frozen prompt DA v0.2) against the development-set reference", "",
            "Criteria: `labeling/d_validation_v1/CRITERIA.md` (Part A) with the measures of `D_EXTRACTION_EVAL_CRITERIA.md`.",
            "Model output: Claude Opus 5.5 sub-agents, frozen prompt DA v0.2, descriptions only (`labeling/d_validation_v1/A_outputs/`).",
            f"Valid outputs {len(out)} of {len(inputs)}; invalid {len(bad)}; missing {len(missing)} (invalid or missing count as no claims).",
            ("Sensitivity: the three tools whose earlier model labels were seen are excluded." if exclude else
             "Development-set evaluation: the rules were refined on these tools."),
            "Reference: blind labels of both annotators; disagreements settled by consensus."]
    body = [x for x in txt[1:] if not x.startswith(("Development-set evaluation under", "Model output:", "Reference:", "LLM-proposed",
                                                    "Tools with model output"))]
    head.append(f"Tools scored: {len(ids)}.")
    target.write_text("\n".join(head + body), encoding="utf-8")
    print(target)


def wilson(k, n):
    return EX.wilson(k, n)


def score_b():
    inputs, out, bad, missing = load("B")
    key = {json.loads(x)["tool_id"]: json.loads(x) for x in open(V / "B_key.jsonl", encoding="utf-8")}
    ops = {o[0]: o for o in OPS}
    res = defaultdict(Counter)
    for t, m in key.items():
        _, sent, exp, allow = ops[m["op"]]
        claims = [c for c in out.get(t, {}).get("claims", []) if c["evidence"] in sent]
        own = [c for c in claims if c["actor"] in ("tool", None)]
        got = {(c["effect"], c["polarity"]) for c in own}
        if exp:
            basic = all(k in got for k in exp)
            detail = basic and all(any((c["effect"], c["polarity"]) == k and
                                       (c["mode"] if k[0] == "write" else c["interaction_domain"]) == v for c in own)
                                   for k, v in exp.items() if v)
        else:
            basic = detail = not own
        spurious = any(k not in exp and k not in allow for k in got)
        for g in (m["op"], "all", m["placement"]):
            res[g]["n"] += 1
            res[g]["basic"] += basic
            res[g]["detail"] += detail
            res[g]["spurious"] += spurious
            res[g]["invalid"] += t in bad or t in missing
    lines = ["# Description mutation testing (frozen prompt DA v0.2)", "",
             "Criteria: `labeling/d_validation_v1/CRITERIA.md` (Part B). Ground truth by construction; controlled extraction,",
             "not accuracy on real descriptions.", "",
             f"Valid outputs {len(out)} of {len(inputs)}; invalid {len(bad)}; missing {len(missing)}.", "",
             "| operator | sentence | mutants | detected, basic (95% CI) | detected, detailed (95% CI) | with spurious claims | invalid |",
             "|---|---|---|---|---|---|---|"]
    for g in [o[0] for o in OPS] + ["prefix", "suffix", "all"]:
        c = res[g]
        sent = ops[g][1] if g in ops else ""
        lines.append(f"| {g} | {sent} | {c['n']} | {c['basic']}/{c['n']} ({wilson(c['basic'], c['n'])}) | "
                     f"{c['detail']}/{c['n']} ({wilson(c['detail'], c['n'])}) | {c['spurious']} | {c['invalid']} |")
    target = ROOT / "data/results/d_mutation.md"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "validate":
        validate()
    elif cmd == "score":
        score_a()
        score_a(exclude=SEEN)
        score_b()
    else:
        print(__doc__)
