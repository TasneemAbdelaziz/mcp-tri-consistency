"""Large-scale, model-assisted tri-consistency on the census tools with model D labels (corpus checkpoint).

D(t): data/corpus_d/D_current.jsonl (3,617 census records labeled by a model; Menna branch,
      Week 4/MCP_Description_Results_Evidence/corpus_checkpoint; unreviewed model output).
A(t): the tool registration at the pinned commit (registry scan), cross-checked against the live
      census value.
C(t): frozen detector v3 on the server's GitHub repository at the commit pinned when scanned
      (scripts/scan_repos.py with SCAN_RESULTS=data/results/scan_registry).

Identity checks, in order (each failure is one exclusion reason):
  1. the census record and its description exist;
  2. the registry entry of the server links a GitHub repository;
  3. the repository was scanned (status ok or partial);
  4. exactly one scanned repository of the server registers a tool with the exact name;
  5. same version: the description in the code equals the census description (whitespace normalised);
  6. the registration has readable annotations (not none / unresolved);
  7. per hint: the code value equals the live census value, else that hint is excluded.
Code coverage: a tool whose handler the detector does not resolve keeps its D-A decisions; its C-A
decisions are unresolved.

Decisions use the frozen evaluators unchanged: eval_da.decide (DM1-DM3) on the model claims; the
detector's lenient findings (strict as sensitivity) for C-A; eval_tri's pattern rules. Disclosure uses the
detector's effects (lenient kinds dropped).

Usage: python scripts/rq4_corpus.py [--out data/results/rq_tri_corpus.md]
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_da as DA  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SCAN = ROOT / "data/results/scan_registry"
LENIENT_DROP = {"bookkeeping", "cleanup", "temp", "execute_fixed", "post_read_like", "log"}  # detector/python/effects.py
HINTS = [("readOnlyHint", "true", "readOnly", "DM3"), ("destructiveHint", "false", "nondestructive", "DM2"),
         ("openWorldHint", "false", "closedworld", "DM1")]
ORDER = ["consistent", "code diverges", "description diverges", "annotation diverges", "unresolved"]
EFFECTS = ("write", "delete", "execute", "network")
WORLD = {"open": "open", "closed": "closed"}


def ws(s):
    return " ".join((s or "").split())


def model_claims(rec):
    out = []
    for c in rec["claims"]:
        out.append({"effect": c.get("effect"), "polarity": c.get("polarity"), "actor": c.get("actor"),
                    "mode": c.get("mode") or "unknown", "world": WORLD.get(c.get("interaction_domain"), "unknown")})
    return out


def stance(claims, effect):
    pols = {c["polarity"] for c in claims if c["effect"] == effect and c["actor"] in (None, "tool")}
    for p in ("affirmed", "denied", "uncertain"):
        if p in pols:
            return p
    return "not_stated"


def pattern(c, d):
    if "unresolved" in (c, d):
        return "unresolved"
    if c == "inconsistent" and d == "inconsistent":
        return "annotation diverges"
    if c == "inconsistent":
        return "code diverges"
    if d == "inconsistent":
        return "description diverges"
    return "consistent"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/results/rq_tri_corpus.md"))
    a = ap.parse_args()
    reg = json.load(open(ROOT / "data/raw/census_v2/registry_snapshot.json", encoding="utf-8"))
    repos_of = defaultdict(set)
    for it in reg:
        s = it["server"]
        m = re.match(r"https?://github\.com/([^/]+)/([^/#?]+)", (s.get("repository") or {}).get("url") or "")
        if m:
            repos_of[s["name"]].add(m.group(1) + "/" + m.group(2).removesuffix(".git"))
    census = open(ROOT / "data/raw/census_v2/tools_full.jsonl", encoding="utf-8").read().splitlines()
    status = {r["repo"]: r for r in csv.DictReader(open(ROOT / "data/results/scan_registry_manifest.csv", encoding="utf-8"))}
    scan = {}
    for p in SCAN.glob("*.jsonl"):
        for line in open(p, encoding="utf-8"):
            r = json.loads(line)
            scan.setdefault(r["repo"], []).append(r)

    funnel, reasons = Counter(), Counter()
    eligible, seen = [], set()
    for line in open(ROOT / "data/corpus_d/D_current.jsonl", encoding="utf-8"):
        d = json.loads(line)
        funnel["census records with model D labels"] += 1
        n = int(d["tool_id"].split(":")[1])
        t = json.loads(census[n - 1])
        if not ws(t.get("description")):
            reasons["no description"] += 1
            continue
        repos = sorted(repos_of.get(t["server_name"], set()))
        if not repos:
            reasons["no GitHub repository in the registry entry"] += 1
            continue
        ok = [r for r in repos if status.get(r, {}).get("status") in ("ok", "partial")]
        if not ok:
            st = {status.get(r, {}).get("status") or "not scanned" for r in repos}
            if "error" in st or "not scanned" in st:
                reasons["repository download failed"] += 1
            elif "no_hints" in st:
                reasons["no annotation in the repository code (no_hints)"] += 1
            else:
                reasons["repository not found (unreachable)"] += 1
            continue
        hits = [(r, x) for r in ok for x in scan.get(r, []) if x.get("tool") == t["tool_name"]]
        if not hits:
            reasons["tool name not registered in the code"] += 1
            continue
        if len({r for r, _ in hits}) > 1:
            reasons["tool name in several repositories of the server (identity ambiguous)"] += 1
            continue
        same = [x for _, x in hits if ws(x.get("description")) == ws(t["description"])]
        if not same:
            reasons["description in the code differs (other version)"] += 1
            continue
        x = same[0]
        if x.get("annotations_kind") in ("none", "unresolved") or not x.get("annotations"):
            reasons["no readable annotations in the code"] += 1
            continue
        key = (x["repo"], x["tool"], x.get("file"), x.get("line"))
        if key in seen:
            reasons["duplicate of another census record (same registration)"] += 1
            continue
        seen.add(key)
        eligible.append((d, t, x))
    funnel["eligible tools"] = len(eligible)

    pats = defaultdict(Counter)
    pats_strict = defaultdict(Counter)
    pair = {"C–A": defaultdict(Counter), "D–A": defaultdict(Counter)}
    hint_mismatch = Counter()
    disc, over = defaultdict(Counter), Counter()
    resolved_handlers = 0
    tools_applicable = 0
    for d, t, x in eligible:
        claims = model_claims(d)
        live = t["annotations"]
        code_ann = {k: str(v).lower() for k, v in x["annotations"].items()}
        handler = bool(x.get("entry"))
        resolved_handlers += handler
        lenient = {v["rule"].split("_")[0] for v in x.get("inconsistencies_lenient", [])}
        strict = {v["rule"].split("_")[0] for v in x.get("inconsistencies", [])}
        any_app = False
        for name, val, fam, dm in HINTS:
            if code_ann.get(name) != val:
                continue
            if str(live.get(name)).lower() != val:
                hint_mismatch[name] += 1
                continue
            ann = dict(code_ann)
            if name == "destructiveHint" and ann.get("readOnlyHint") == "true":
                continue  # DM2 / M2 do not apply to read-only tools
            any_app = True
            dd = DA.decide(dm, claims, ann)
            if dd is None:
                continue
            cl = ("inconsistent" if fam in lenient else "none") if handler else "unresolved"
            cs = ("inconsistent" if fam in strict else "none") if handler else "unresolved"
            label = f"{name}={val}"
            pats[label][pattern(cl, dd)] += 1
            pats_strict[label][pattern(cs, dd)] += 1
            pair["C–A"][label][cl] += 1
            pair["D–A"][label][dd] += 1
        tools_applicable += any_app
        if handler:
            cats = {e["category"] for e in x.get("effects", []) if e.get("kind") not in LENIENT_DROP}
            for eff in EFFECTS:
                st = stance(claims, eff)
                if eff in cats:
                    disc[eff][st] += 1
                elif st == "affirmed":
                    over[eff] += 1

    lines = ["# Tri-consistency at scale: census tools with model D labels (model-assisted)", "",
             "D(t) labels are unreviewed model output (corpus checkpoint, 3,617 census records). C(t) is the frozen",
             "detector v3; A(t) is read from the code at the pinned commit and must equal the live census value.",
             "Results describe automated analyses under fixed rules, not accuracy, and are not corpus prevalence.", "",
             "## Eligibility", "", "| step | records |", "|---|---|",
             f"| census records with model D labels | {funnel['census records with model D labels']} |"]
    lines += [f"| excluded: {k} | {v} |" for k, v in reasons.most_common()]
    lines += [f"| **eligible tools** | **{len(eligible)}** |", "",
              f"Eligible tools with a resolved handler: {resolved_handlers}. Tools with at least one applicable restrictive hint: {tools_applicable}.",
              f"Hints excluded because the code value differs from the live census value: {dict(hint_mismatch) or 'none'}.",
              f"Repositories: {len({x['repo'] for _, _, x in eligible})}; servers: {len({t['server_name'] for _, t, _ in eligible})}.", ""]

    def table(title, P):
        out = [f"## {title}", "", "| hint | applicable | " + " | ".join(ORDER) + " |", "|---|---|" + "---|" * len(ORDER)]
        tot = Counter()
        for name, val, _, _ in HINTS:
            c = P[f"{name}={val}"]
            tot.update(c)
            out.append(f"| `{name}={val}` | {sum(c.values())} | " + " | ".join(str(c[o]) for o in ORDER) + " |")
        out.append(f"| all hints | {sum(tot.values())} | " + " | ".join(str(tot[o]) for o in ORDER) + " |")
        return out + [""]

    lines += table("Three-way pattern (lenient C)", pats)
    lines += table("Three-way pattern, strict C (sensitivity)", pats_strict)
    lines += ["## Pairwise decisions", "", "| comparison | hint | applicable | contradiction | no contradiction | unresolved |",
              "|---|---|---|---|---|---|"]
    for comp in ("C–A", "D–A"):
        for name, val, _, _ in HINTS:
            c = pair[comp][f"{name}={val}"]
            lines.append(f"| {comp} | `{name}={val}` | {sum(c.values())} | {c['inconsistent']} | {c['none']} | {c['unresolved']} |")
    lines += ["", "## Disclosure: how descriptions treat the detector's effects (lenient, resolved handlers)", "",
              "| effect in the code | tools | described | uncertain | not mentioned | denied |", "|---|---|---|---|---|---|"]
    tot = Counter()
    for eff in EFFECTS:
        c = disc[eff]
        tot.update(c)
        lines.append(f"| {eff} | {sum(c.values())} | {c['affirmed']} | {c['uncertain']} | {c['not_stated']} | {c['denied']} |")
    lines.append(f"| all effects | {sum(tot.values())} | {tot['affirmed']} | {tot['uncertain']} | {tot['not_stated']} | {tot['denied']} |")
    lines += ["", "Over-claims (the description affirms an effect the detector does not find): "
              + (", ".join(f"{k} {v}" for k, v in over.items()) or "none") + ".", ""]
    lines += ["## Eligible tools", "", "| census record | repository @ commit | tool | code annotations | lenient C findings |",
              "|---|---|---|---|---|"]
    for d, t, x in eligible:
        ann = ", ".join(f"{k}={v}" for k, v in x["annotations"].items())
        fl = ", ".join(sorted({v["rule"] for v in x.get("inconsistencies_lenient", [])})) or "none"
        lines.append(f"| {d['tool_id']} | {x['repo']} @ {x['sha'][:7]} | `{x['tool']}` | {ann} | {fl} |")
    lines.append("")
    Path(a.out).write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
