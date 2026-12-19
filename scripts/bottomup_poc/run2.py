"""Phase-2 runner (protocol: scripts/bottomup_poc/PROTOCOL_phase2.md).
  mutation   worklist variant on the Python hosts of the final mutation holdout (as phase 1)
  real       worklist variant with census and stats on the 29 Python repositories; a second run with --memory
  report     -> data/results/bottomup_poc_phase2.md
Usage: python scripts/bottomup_poc/run2.py mutation | real | report
"""
import json
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

ROOT = R.ROOT
WL = HERE / "effects_v4dev.py"
TMP = ROOT / "data/tmp/bottomup_poc"
CASES = {"c30": ("norman-finance__norman-mcp-server", "update_tax_setting"),
         "c55": ("verkyyi__claude-fleet", "config_set"),
         "c40": ("averatec0773__beatos", "detach_assets")}


def mutation():
    import mutation_test as MT
    MT.WORK = ROOT / "data/tmp/mutation_work_final"
    chosen, _ = MT.hosts(15)
    chosen = [h for h in chosen if h["lang"] == "python"]
    MT.detect = lambda lang, root, out: R.run_detector(WL, root, out)[0]
    t0 = time.time()
    with ThreadPoolExecutor(7) as ex:
        base = list(ex.map(MT.run_one, [(h, None, None, None) for h in chosen]))
    jobs, rows = [], []
    for h, b in zip(chosen, base):
        fam = MT.HINTS[h["hint"]][2]
        clean = b["status"] == "ok" and not any(x.startswith(fam) for x in b["baseline_rules"])
        rows.append(b | {"op": None, "clean": clean})
        if clean:
            jobs += [(h, op, "d0", exp) for op, exp in MT.OPS[h["hint"]]]
            op = MT.VARIANT_OP[h["hint"]]
            jobs += [(h, op, v, dict(MT.OPS[h["hint"]])[op]) for v in R.VARIANTS]
    with ThreadPoolExecutor(7) as ex:
        rows += list(ex.map(MT.run_one, jobs))
    with open(R.OUT / "mutation_wl.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
        f.write(json.dumps({"_meta": True, "seconds": round(time.time() - t0, 1), "hosts": len(chosen)}) + "\n")
    print(f"{len(chosen)} Python hosts, {len(jobs)} mutants")


def repos():
    work = ROOT / "data/tmp/disagreement_work"
    return [d for d in sorted(work.iterdir()) if (d / "src").is_dir() and (TMP / f"{d.name}.v3.jsonl").exists()]


def real():
    def one(d):
        try:
            R.run_detector(WL, d / "src", TMP / f"{d.name}.wl.jsonl",
                           ("--census", str(TMP / f"{d.name}.census.jsonl"), "--stats", str(TMP / f"{d.name}.stats.json")))
            R.run_detector(WL, d / "src", TMP / f"{d.name}.wlmem.jsonl", ("--memory", "--stats", str(TMP / f"{d.name}.mem.json")))
            return d.name, "ok"
        except Exception as e:  # noqa: BLE001
            return d.name, str(e)[:200]
    with ThreadPoolExecutor(4) as ex:
        for name, st in ex.map(one, repos()):
            print(name, st, flush=True)


def load(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def site_key(w):
    return (w["file"], w["line"], w["sink"])


def holder(e, entry):
    return e["path"][-1].rsplit(":", 1)[0] if e["path"] else entry


def report():
    L = ["# Bottom-up PoC, phase 2 (exploratory, development cases)", "",
         "Protocol: `scripts/bottomup_poc/PROTOCOL_phase2.md`. Variant: `scripts/bottomup_poc/effects_v4dev.py`",
         "(worklist fixed point, Python only). Regression tests: `scripts/bottomup_poc/test_v4dev.py`.", ""]
    p = R.OUT / "mutation_wl.jsonl"
    if p.exists():
        L += ["## Final mutation holdout, Python hosts", "",
              "| detector | clean hosts | positive mutants killed | missed | false alarms |", "|---|---|---|---|---|"]
        for name, path in (("v3, k = 3", R.DEPTH / "mutation_k3.jsonl"), ("v3, k = 7", R.DEPTH / "mutation_k7.jsonl"),
                           ("recursive PoC (phase 1)", R.OUT / "mutation_bu.jsonl"), ("worklist (phase 2)", p)):
            rows = [r for r in load(path) if not r.get("_meta") and r.get("lang") == "python"]
            hosts = [r for r in rows if r["op"] is None]
            mut = [r for r in rows if r["op"] is not None and r["status"] == "ok"]
            pos, neg = [r for r in mut if r["expected"]], [r for r in mut if not r["expected"]]
            L.append(f"| {name} | {sum(h['clean'] for h in hosts)} of {len(hosts)} | {sum(r['detected'] for r in pos)} of {len(pos)} | "
                     f"{sum(not r['detected'] for r in pos)} | {sum(r['detected'] for r in neg)} of {len(neg)} |")
        L.append("")
    names = [d.name for d in repos() if (TMP / f"{d.name}.wl.jsonl").exists()]
    if not names:
        (ROOT / "data/results/bottomup_poc_phase2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        return
    key = lambda t: (t.get("file"), t.get("line"), t.get("tool"))
    flagged = Counter()
    changed, by_site, by_holder = [], defaultdict(set), defaultdict(set)
    stats, mem, census_tot, reach = [], [], Counter(), 0
    for n in names:
        v3 = {key(t): t for t in load(TMP / f"{n}.v3.jsonl")}
        bu = {key(t): t for t in load(TMP / f"{n}.bu.jsonl")}
        wl = load(TMP / f"{n}.wl.jsonl")
        flagged["v3"] += sum(bool(t["inconsistencies_lenient"]) for t in v3.values())
        flagged["recursive"] += sum(bool(t["inconsistencies_lenient"]) for t in bu.values())
        flagged["worklist"] += sum(bool(t["inconsistencies_lenient"]) for t in wl)
        for t in wl:
            old = v3.get(key(t))
            r3 = {(i["rule"], site_key(i["witness"])) for i in old["inconsistencies_lenient"]} if old else set()
            new = [i for i in t["inconsistencies_lenient"] if (i["rule"], site_key(i["witness"])) not in r3]
            if {i["rule"] for i in t["inconsistencies_lenient"]} != ({i["rule"] for i in old["inconsistencies_lenient"]} if old else set()):
                changed.append((n, t["tool"]))
            for i in new:
                w = i["witness"]
                by_site[(n, w["file"], w["line"], w["sink"], i["rule"])].add(t["tool"])
                by_holder[(n, holder(w, t.get("entry")))].add(t["tool"])
        stats.append(json.loads((TMP / f"{n}.stats.json").read_text()))
        if (TMP / f"{n}.mem.json").exists():
            mem.append(json.loads((TMP / f"{n}.mem.json").read_text()))
        summ = load(TMP / f"{n}.census.jsonl")[-1] if (TMP / f"{n}.census.jsonl").exists() else {}
        census_tot.update(summ.get("reasons", {}))
        reach += summ.get("reachable_functions", 0)
    L += ["## The 29 Python repositories", "",
          f"Repositories: {len(names)}. Flagged tools (lenient): v3 {flagged['v3']}, recursive PoC {flagged['recursive']}, "
          f"worklist {flagged['worklist']}.",
          f"Tools whose lenient rule set changes against v3: {len(changed)}.",
          f"New findings (rule, sink site) against v3: {sum(len(v) for v in by_site.values())} tool findings from "
          f"{len(by_site)} unique sink sites in {len(by_holder)} holder functions.",
          f"Convergence: {sum(s['updates'] for s in stats)} summary updates in total, incomplete runs "
          f"{sum(s['incomplete'] for s in stats)}; functions {sum(s['functions'] for s in stats)}, call edges {sum(s['edges'] for s in stats)}.",
          f"Run time (with census): {sum(s['seconds'] for s in stats):.0f} s in total; the slowest repository "
          f"{max(s['seconds'] for s in stats):.0f} s.",
          (f"Peak traced memory (tracemalloc, separate run): median {sorted(m['peak_mb'] for m in mem)[len(mem) // 2]} MB, "
           f"maximum {max(m['peak_mb'] for m in mem)} MB." if mem else "Memory run missing."), "",
          "### New findings by unique sink site", "", "| repository | sink site | sink | rule | tools |", "|---|---|---|---|---|"]
    for (n, f, ln, sink, rule), tools in sorted(by_site.items(), key=lambda x: -len(x[1])):
        L.append(f"| {n} | `{f}:{ln}` | `{sink}` | {rule} | {len(tools)} |")
    L += ["", "### New findings by holder function (the function that contains the sink)", "",
          "| repository | holder | tools |", "|---|---|---|"]
    for (n, h), tools in sorted(by_holder.items(), key=lambda x: -len(x[1])):
        L.append(f"| {n} | `{h}` | {len(tools)} |")
    L += ["", "## Unresolved-call census (handler-reachable functions)", "",
          f"Reachable functions: {reach}.", "", "| reason | calls |", "|---|---|"]
    for k, v in census_tot.most_common():
        L.append(f"| {k} | {v} |")
    L += ["", "### The three Python cases: unresolved calls on the reachable chain", ""]
    for cid, (n, tool) in CASES.items():
        rows = [r for r in load(TMP / f"{n}.census.jsonl") if r.get("tool") == tool] if (TMP / f"{n}.census.jsonl").exists() else []
        if not rows:
            L.append(f"- {cid} `{tool}`: no census row")
            continue
        r = rows[0]
        L.append(f"- {cid} `{tool}` ({n}): {r['reachable']} reachable functions, {r['gap_count']} unresolved calls")
        for g in r["gaps"][:12]:
            L.append(f"  - {g[0]}: `{g[3]}` at `{g[1]}:{g[2]}`")
    (ROOT / "data/results/bottomup_poc_phase2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"mutation": mutation, "real": real, "report": report}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
