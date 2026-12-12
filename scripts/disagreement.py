"""Evidence-based disagreement analysis and coverage-aware sensitivity of the 500-tool sample.

Protocol: labeling/disagreement_v1/PROTOCOL.md (frozen before any output; post hoc relative to the 500-tool results).
  build     pairs from the frozen analysis, primary + control cases (seed 2031), source trees, analyst and D-check inputs
  validate  schema and mechanical evidence check of analyst and D-check outputs
  classify  causes of description-diverges pairs, control measures -> data/results/disagreement_analysis.md
  coverage  coverage-aware variants CA-1..CA-3 -> data/results/rq_tri_sample500_coverage.md
Usage: python scripts/disagreement.py build | validate | classify | coverage
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d_validation as DV  # noqa: E402
import eval_da as DA  # noqa: E402
import rq4_corpus as RC  # noqa: E402
import tri_sample500 as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "labeling/disagreement_v1"
WORK = ROOT / "data/tmp/disagreement_work"
SEED = 2031
CONTROL = {"code diverges": 10, "annotation diverges": 5, "consistent": 15}
BATCH = 9
CATS = {"write", "delete", "execute", "network"}
MODES = {"additive", "modifying", "overwrite", None}
TARGETS = {"local_fs", "local_db", "process", "os_state", "remote_http", "remote_sdk", "in_memory", "other"}
KINDS = {"direct", "method", "injected_object", "dynamic_dispatch", "callback", "wrapper"}
SIGNALS = {"sink_call", "http_method", "sdk_method", "sql", "subprocess", "other"}
REASONS = {"external_package", "dynamic_dispatch", "unresolved_import", "code_missing", "too_large", "other"}


def scan_record(k):
    for x in open(ROOT / "data/results/scan_v3" / (k["repo"].replace("/", "__") + ".jsonl"), encoding="utf-8"):
        r = json.loads(x)
        if (r.get("file"), r.get("line"), r.get("tool")) == (k["file"], k["line"], k["tool"]):
            return r
    raise KeyError(k["tool_id"])


def pairs():
    """the frozen 500-tool decisions, one row per (tool, applicable hint)"""
    inputs, out, bad, missing = T.load()
    key = {json.loads(x)["tool_id"]: json.loads(x) for x in open(T.V / "sample_key.jsonl", encoding="utf-8")}
    rows = []
    for t in sorted(key):
        r = scan_record(key[t])
        a = T.explicit(r["annotations"])
        claims = RC.model_claims(out[t])
        lenient = {v["rule"].split("_")[0] for v in r.get("inconsistencies_lenient", [])}
        review = {v["rule"].split("_")[0] for v in r.get("review", [])}
        effs = [e for e in r.get("effects", []) if e.get("kind") not in RC.LENIENT_DROP]
        for name, val, fam, dm in T.applicable_hints(a):
            dd = DA.decide(dm, claims, a)
            if dd is None:
                continue
            cl = "inconsistent" if fam in lenient else "none"
            rows.append({"tool_id": t, "repo": key[t]["repo"], "hint": name, "fam": fam, "dm": dm, "c": cl, "d": dd,
                         "pattern": RC.pattern(cl, dd), "review": fam in review,
                         "cats": sorted({e["category"] for e in effs}), "rec": r, "key": key[t], "raw": out[t]})
    return rows


def violating_claims(raw, dm):
    own = [c for c in raw["claims"] if c.get("actor") in (None, "tool") and c.get("polarity") == "affirmed"]
    if dm == "DM2":
        return [c for c in own if c["effect"] == "delete" or (c["effect"] == "write" and c.get("mode") in ("modifying", "overwrite"))]
    return [c for c in own if c["effect"] in ("write", "delete")]


def build():
    import scan_repos as SR
    rows = pairs()
    rng = random.Random(SEED)
    primary = [p for p in rows if p["pattern"] == "description diverges"]
    chosen = [(p, "primary") for p in primary]
    for pat, n in CONTROL.items():
        pool = [p for p in rows if p["pattern"] == pat]
        chosen += [(p, "control") for p in rng.sample(pool, n)]
    tools = sorted({p["tool_id"] for p, _ in chosen})
    rng.shuffle(tools)
    cid = {t: f"c{i:02d}" for i, t in enumerate(tools, 1)}
    V.mkdir(parents=True, exist_ok=True)
    with open(V / "cases_key.jsonl", "w", encoding="utf-8") as f:
        for p, g in chosen:
            f.write(json.dumps({"case_id": cid[p["tool_id"]], "tool_id": p["tool_id"], "group": g, "hint": p["hint"],
                                "dm": p["dm"], "pattern": p["pattern"], "repo": p["repo"], "sha": p["rec"]["sha"],
                                "cats_v3": p["cats"]}, ensure_ascii=False) + "\n")
    fails = {}
    recs = {p["tool_id"]: p for p, _ in chosen}
    for repo, sha in sorted({(p["repo"], p["rec"]["sha"]) for p, _ in chosen}):
        src = WORK / repo.replace("/", "__") / "src"
        if src.is_dir() and any(src.iterdir()):
            continue
        src.mkdir(parents=True, exist_ok=True)
        arch = src.parent / "a.tar.gz"
        try:
            SR.download(repo, sha, arch)
            SR.extract(arch, src)
            arch.unlink()
        except Exception as e:  # noqa: BLE001
            fails[repo] = str(e)[:120]
    d = V / "inputs"
    d.mkdir(exist_ok=True)
    order = sorted(tools, key=lambda t: cid[t])
    for b in range(0, len(order), BATCH):
        with open(d / f"analyst_{b // BATCH + 1:02d}.jsonl", "w", encoding="utf-8") as f:
            for t in order[b:b + BATCH]:
                p = recs[t]
                f.write(json.dumps({"case_id": cid[t], "src": str((WORK / p["repo"].replace("/", "__") / "src").resolve()),
                                    "tool": p["rec"]["tool"], "file": p["rec"]["file"], "line": p["rec"]["line"],
                                    "lang": p["rec"].get("lang")}, ensure_ascii=False) + "\n")
    with open(d / "d_check.jsonl", "w", encoding="utf-8") as f:
        for p, g in sorted(chosen, key=lambda x: cid[x[0]["tool_id"]]):
            if p["pattern"] not in ("description diverges", "annotation diverges"):
                continue
            cl = [{"effect": c["effect"], "mode": c.get("mode"), "evidence": c["evidence"]} for c in violating_claims(p["raw"], p["dm"])]
            f.write(json.dumps({"case_id": f"{cid[p['tool_id']]}_{p['fam']}", "description": p["key"]["description"],
                                "claims": cl}, ensure_ascii=False) + "\n")
    print(f"pairs {len(chosen)} (primary {len(primary)}), tools {len(tools)}, repos "
          f"{len({p['repo'] for p, _ in chosen})}, download failures {fails}")


def norm(s):
    return " ".join((s or "").split())


def check_analyst(r, inp):
    err = []
    if r.get("trace_status") not in ("complete", "incomplete"):
        err.append("trace_status")
    if not set(r.get("incomplete_reasons") or []) <= REASONS:
        err.append("incomplete_reasons")
    good, dropped = [], []
    for e in r.get("effects") or []:
        ok = (e.get("category") in CATS and e.get("mode") in MODES and e.get("target") in TARGETS
              and set(e.get("call_kinds") or []) <= KINDS and e.get("signal") in SIGNALS
              and isinstance(e.get("depth"), int) and isinstance(e.get("evidence"), dict))
        if not ok:
            err.append("effect fields")
            continue
        ev = e["evidence"]
        f = Path(inp["src"]) / str(ev.get("file", ""))
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
            ln = int(ev.get("line", 0))
            code = norm(ev.get("code"))
            hit = bool(code) and any(code in norm(lines[i]) for i in range(max(0, ln - 3), min(len(lines), ln + 2)))
        except (OSError, ValueError, TypeError):
            hit = False
        (good if hit else dropped).append(e)
    return err, good, dropped


def load_analyst():
    inp = {}
    for p in sorted((V / "inputs").glob("analyst_*.jsonl")):
        for x in open(p, encoding="utf-8"):
            r = json.loads(x)
            inp[r["case_id"]] = r
    out, bad, drops = {}, {}, Counter()
    for p in sorted((V / "outputs").glob("analyst_*.jsonl")):
        for n, x in enumerate(open(p, encoding="utf-8"), 1):
            if not x.strip():
                continue
            try:
                r = json.loads(x)
            except json.JSONDecodeError:
                bad[f"{p.name}:{n}"] = "not JSON"
                continue
            c = r.get("case_id")
            if c not in inp:
                bad[f"{p.name}:{n}"] = "unknown case_id"
                continue
            err, good, dropped = check_analyst(r, inp[c])
            if err:
                bad[c] = sorted(set(err))
            r["effects_valid"], r["effects_dropped"] = good, dropped
            drops["valid"] += len(good)
            drops["dropped (evidence not found)"] += len(dropped)
            out[c] = r
    return inp, out, bad, drops


def load_d():
    inp = {json.loads(x)["case_id"]: json.loads(x) for x in open(V / "inputs/d_check.jsonl", encoding="utf-8")}
    out, bad = {}, {}
    p = V / "outputs/d_check.jsonl"
    if p.exists():
        for x in open(p, encoding="utf-8"):
            if not x.strip():
                continue
            r = json.loads(x)
            c = r.get("case_id")
            if c not in inp or r.get("answer") not in ("yes", "no", "unclear"):
                bad[c] = "fields"
            elif r.get("evidence") and norm(r["evidence"]) not in norm(inp[c]["description"]):
                bad[c] = "evidence not in description"
            else:
                out[c] = r
    return inp, out, bad


def validate():
    inp, out, bad, drops = load_analyst()
    print(f"analyst: inputs {len(inp)}, outputs {len(out)}, schema problems {len(bad)}, missing {sorted(set(inp) - set(out))}")
    print("  effects:", dict(drops))
    for k, v in bad.items():
        print("  problem", k, v)
    di, do, db = load_d()
    print(f"d-check: inputs {len(di)}, valid {len(do)}, invalid {db}, missing {sorted(set(di) - set(do) - set(db))}")


def violating(effects, fam):
    if fam == "nondestructive":
        return [e for e in effects if e["target"] != "in_memory" and (e["category"] == "delete" or (e["category"] == "write" and e["mode"] in ("modifying", "overwrite")))]
    if fam == "readOnly":
        return [e for e in effects if e["target"] != "in_memory" and e["category"] in ("write", "delete", "execute")]
    return [e for e in effects if e["category"] == "network" and e.get("world") == "open"]


def cause(case, a, dans, fam, no_sdk=False):
    if dans == "no":
        return "incorrect description extraction"
    eff = [e for e in a["effects_valid"] if not (no_sdk and e["signal"] == "sdk_method")]
    v = violating(eff, fam)
    if v:
        if all(e["target"] in ("remote_http", "remote_sdk") for e in v):
            return "remote-service effect not recognized"
        local = [e for e in v if e["target"] not in ("remote_http", "remote_sdk")]
        if all(e["depth"] > 3 for e in local):
            return "call-depth limitation"
        if all(set(e.get("call_kinds") or []) & {"dynamic_dispatch", "injected_object", "callback"} for e in local if e["depth"] <= 3):
            return "unresolved function call"
        return "missing sink in the detector catalog"
    if a["trace_status"] == "complete":
        return "description contradiction confirmed by code"
    return "insufficient evidence"


def classify():
    inp, out, bad, drops = load_analyst()
    di, do, db = load_d()
    cases = [json.loads(x) for x in open(V / "cases_key.jsonl", encoding="utf-8")]
    fam_of = {n: f for n, _, f, _ in RC.HINTS}
    ORDER_C = ["description contradiction confirmed by code", "incorrect description extraction", "missing sink in the detector catalog",
               "call-depth limitation", "unresolved function call", "remote-service effect not recognized", "insufficient evidence"]
    L = ["# Evidence-based disagreement analysis of the 500-tool sample (post hoc)", "",
         "Protocol: `labeling/disagreement_v1/PROTOCOL.md`. One AI code analyst per tool (Claude Opus 5.5, blind to",
         "description, annotation, detector output and group); evidence checked mechanically against the pinned code.", "",
         f"Analyst outputs: {len(out)} of {len(inp)} tools; schema problems {len(bad)}; effects {dict(drops)}.",
         f"Description check: {len(do)} of {len(di)} valid.", ""]
    for no_sdk in (False, True):
        tab = defaultdict(Counter)
        for c in cases:
            if c["group"] != "primary":
                continue
            fam = fam_of[c["hint"]]
            a = out.get(c["case_id"])
            if a is None:
                tab[c["hint"]]["analyst output missing or invalid"] += 1
                continue
            dans = (do.get(f"{c['case_id']}_{fam}") or {}).get("answer")
            tab[c["hint"]][cause(c, a, dans, fam, no_sdk)] += 1
        tot = Counter()
        for h in tab:
            tot.update(tab[h])
        L += [f"## Causes of the {sum(tot.values())} description-diverges pairs"
              + (" (sensitivity: SDK-method evidence ignored)" if no_sdk else ""), "",
              "| cause | " + " | ".join(f"`{h}`" for h in sorted(tab)) + " | all |", "|---|" + "---|" * (len(tab) + 1)]
        for k in ORDER_C + ["analyst output missing or invalid"]:
            if tot[k] or k in ORDER_C:
                L.append(f"| {k} | " + " | ".join(str(tab[h][k]) for h in sorted(tab)) + f" | {tot[k]} |")
        L.append("")
    dc = Counter(r["answer"] for k, r in do.items())
    L += [f"Description check answers (primary and annotation-diverges pairs): {dict(dc)}.", ""]
    L += ["## Control groups", "", "| pattern (v3, frozen) | pairs | analyst reports a violating effect | of which in v3 lenient findings' category | trace incomplete |",
          "|---|---|---|---|---|"]
    for pat in ("code diverges", "annotation diverges", "consistent"):
        sel = [c for c in cases if c["group"] == "control" and c["pattern"] == pat]
        n = len(sel)
        k = inc = same = 0
        for c in sel:
            a = out.get(c["case_id"])
            if not a:
                continue
            v = violating(a["effects_valid"], fam_of[c["hint"]])
            k += bool(v)
            inc += a["trace_status"] == "incomplete"
            same += bool(v) and any(e["category"] in c["cats_v3"] for e in v)
        L.append(f"| {pat} | {n} | {k} ({DV.wilson(k, n)}) | {same} | {inc} |")
    L += ["", "## In-memory-only and remote effects reported by the analyst (all tools)", ""]
    tg = Counter(e["target"] for a in out.values() for e in a["effects_valid"] if e["category"] in ("write", "delete"))
    L += [f"- write/delete targets: {dict(tg)}", ""]
    (ROOT / "data/results/disagreement_analysis.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


def coverage():
    rows = pairs()

    def c_state(p, variant):
        if p["c"] == "inconsistent":
            return "inconsistent"
        if variant >= 1 and p["review"]:
            return "unresolved"
        if variant >= 2 and not p["cats"]:
            return "unresolved"
        if variant >= 3 and p["fam"] in ("readOnly", "nondestructive") and p["cats"] == ["network"]:
            return "unresolved"
        return "none"

    label = lambda s: "no detected divergence" if s == "consistent" else s
    L = ["# Coverage-aware sensitivity of the 500-tool three-way patterns (post hoc)", "",
         "Protocol: `labeling/disagreement_v1/PROTOCOL.md`, Part 2. Frozen inputs and evaluators unchanged;",
         "only the C state of a pair without a lenient finding is reinterpreted. CA-0 = frozen analysis.", "",
         "- CA-1: v3 review record of the hint's family -> insufficient coverage (unresolved).",
         "- CA-2: CA-1 + handler without any detected effect -> unresolved.",
         "- CA-3: CA-2 + readOnly/destructive handler whose only detected effect is network access -> unresolved.", ""]
    for v in range(4):
        P = defaultdict(Counter)
        tools = defaultdict(list)
        for p in rows:
            pat = RC.pattern(c_state(p, v), p["d"])
            P[p["hint"]][pat] += 1
            tools[p["tool_id"]].append((p["repo"], pat))
        L += [f"## CA-{v}", "", "| hint | pairs | " + " | ".join(label(k) for k in RC.ORDER) + " |", "|---|---|" + "---|" * len(RC.ORDER)]
        tot = Counter()
        for name, val, _, _ in RC.HINTS:
            c = P[name]
            tot.update(c)
            L.append(f"| `{name}={val}` | {sum(c.values())} | " + " | ".join(str(c[k]) for k in RC.ORDER) + " |")
        L.append(f"| all hints | {sum(tot.values())} | " + " | ".join(str(tot[k]) for k in RC.ORDER) + " |")
        n = len(tools)
        excl = Counter(min((x[1] for x in v_), key=T.SEVERITY.index) for v_ in tools.values())
        nonx = Counter(k for v_ in tools.values() for k in {x[1] for x in v_})
        L += ["", f"Tools: {n}. Exclusive (severity order annotation > code > description > unresolved > none) and non-exclusive counts:", "",
              "| pattern | exclusive | share | non-exclusive | share |", "|---|---|---|---|---|"]
        for k in T.SEVERITY:
            L.append(f"| {label(k)} | {excl[k]} | {100 * excl[k] / n:.1f}% | {nonx[k]} | {100 * nonx[k] / n:.1f}% |")
        L.append("")
    (ROOT / "data/results/rq_tri_sample500_coverage.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"build": build, "validate": validate, "classify": classify, "coverage": coverage}.get(
        sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
