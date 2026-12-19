"""Bottom-up proof of concept: runs the summary-based variant (effects_bu.py) against detector v3.

Protocol: scripts/bottomup_poc/PROTOCOL.md (exploratory, post hoc; written before any run).
  mutation   Python hosts of the final mutation holdout, same operators and helper chains d1-d8 as the depth
             sensitivity run; compares with the stored v3 runs at k = 3 and k = 7 (Python rows only)
  real       the 3 Python call-depth cases of the disagreement analysis: does the variant reach the effect
             the analyst cited?  and every Python repository of data/tmp/disagreement_work: findings that
             change between v3 (k = 3) and the variant (unverified), and run time
  report     -> data/results/bottomup_poc.md
Usage: python scripts/bottomup_poc/run.py mutation | real | report
"""
import json
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "data/results/bottomup_poc"
BU = ROOT / "scripts/bottomup_poc/effects_bu.py"
V3 = ROOT / "detector/python/effects.py"
DEPTH = ROOT / "data/results/depth_sensitivity"
VARIANTS = ["d1", "d2", "d3", "d4", "d5", "d6", "d7", "d8", "xmod", "guard", "alias", "obj", "objvar"]
CASES = {"c30": ("norman-finance__norman-mcp-server", "update_tax_setting"),
         "c55": ("verkyyi__claude-fleet", "config_set"),
         "c40": ("averatec0773__beatos", "detach_assets")}
PY = sys.executable


def run_detector(script, root, out, extra=()):
    t0 = time.time()
    r = subprocess.run([PY, str(script), str(root), "--out", str(out), *extra], capture_output=True, text=True,
                       timeout=900, cwd=ROOT)
    if r.returncode != 0 or not Path(out).exists():
        raise RuntimeError(r.stderr[-400:])
    return [json.loads(x) for x in open(out, encoding="utf-8") if x.strip()], time.time() - t0


def mutation():
    import mutation_test as MT
    MT.WORK = ROOT / "data/tmp/mutation_work_final"
    OUT.mkdir(parents=True, exist_ok=True)
    chosen, _ = MT.hosts(15)
    chosen = [h for h in chosen if h["lang"] == "python"]
    MT.detect = lambda lang, root, out: run_detector(BU, root, out)[0]
    t0 = time.time()
    with ThreadPoolExecutor(7) as ex:
        base = list(ex.map(MT.run_one, [(h, None, None, None) for h in chosen]))
    jobs, rows = [], []
    for h, b in zip(chosen, base):
        fam = MT.HINTS[h["hint"]][2]
        clean = b["status"] == "ok" and not any(x.startswith(fam) for x in b["baseline_rules"])
        rows.append(b | {"op": None, "clean": clean})
        if not clean:
            continue
        jobs += [(h, op, "d0", exp) for op, exp in MT.OPS[h["hint"]]]
        op = MT.VARIANT_OP[h["hint"]]
        jobs += [(h, op, v, dict(MT.OPS[h["hint"]])[op]) for v in VARIANTS]
    with ThreadPoolExecutor(7) as ex:
        rows += list(ex.map(MT.run_one, jobs))
    with open(OUT / "mutation_bu.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
        f.write(json.dumps({"_meta": True, "seconds": round(time.time() - t0, 1), "hosts": len(chosen)}) + "\n")
    print(f"{len(chosen)} Python hosts, {len(jobs)} mutants")


def real():
    OUT.mkdir(parents=True, exist_ok=True)
    work = ROOT / "data/tmp/disagreement_work"
    tmp = ROOT / "data/tmp/bottomup_poc"
    tmp.mkdir(parents=True, exist_ok=True)
    rows = []
    for d in sorted(p for p in work.iterdir() if (p / "src").is_dir()):
        if not any((d / "src").rglob("*.py")):
            continue
        rec = {"repo": d.name}
        try:
            v3, t3 = run_detector(V3, d / "src", tmp / f"{d.name}.v3.jsonl", ("--k", "3"))
            bu, tb = run_detector(BU, d / "src", tmp / f"{d.name}.bu.jsonl")
        except Exception as e:  # noqa: BLE001
            rows.append(rec | {"error": str(e)[:200]})
            continue
        key = lambda t: (t.get("file"), t.get("line"), t.get("tool"))
        b = {key(t): t for t in bu}
        changed = []
        for t in v3:
            u = b.get(key(t))
            r3 = sorted({i["rule"] for i in t["inconsistencies_lenient"]})
            rb = sorted({i["rule"] for i in u["inconsistencies_lenient"]}) if u else None
            if r3 != rb:
                changed.append({"tool": t["tool"], "v3": r3, "bu": rb})
        rec |= {"tools": len(v3), "v3_flagged": sum(bool(t["inconsistencies_lenient"]) for t in v3),
                "bu_flagged": sum(bool(t["inconsistencies_lenient"]) for t in bu), "changed": changed,
                "seconds_v3": round(t3, 1), "seconds_bu": round(tb, 1)}
        for cid, (repo, tool) in CASES.items():
            if d.name == repo:
                def cats(res):
                    t = next((x for x in res if x.get("tool") == tool), None)
                    return None if t is None else sorted({(e["category"], e["file"], e["line"], len(e["path"])) for e in t["effects"]
                                                          if e["kind"] not in __import__("rq4_corpus").LENIENT_DROP})
                rec.setdefault("cases", {})[cid] = {"tool": tool, "v3": cats(v3), "bu": cats(bu)}
        rows.append(rec)
        print(d.name, rec.get("tools"), rec.get("v3_flagged"), rec.get("bu_flagged"), flush=True)
    with open(OUT / "real.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def report():
    L = ["# Bottom-up proof of concept (exploratory, post hoc)", "",
         "Protocol: `scripts/bottomup_poc/PROTOCOL.md`. Variant: `scripts/bottomup_poc/effects_bu.py` (Python only).", ""]
    p = OUT / "mutation_bu.jsonl"
    if p.exists():
        L += ["## Final mutation holdout, Python hosts", "",
              "| detector | clean hosts | positive mutants killed | missed | false alarms |", "|---|---|---|---|---|"]
        for name, path in (("v3, k = 3", DEPTH / "mutation_k3.jsonl"), ("v3, k = 7", DEPTH / "mutation_k7.jsonl"), ("bottom-up", p)):
            rows = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]
            rows = [r for r in rows if not r.get("_meta") and r.get("lang") == "python"]
            hosts = [r for r in rows if r["op"] is None]
            mut = [r for r in rows if r["op"] is not None and r["status"] == "ok"]
            pos = [r for r in mut if r["expected"]]
            neg = [r for r in mut if not r["expected"]]
            L.append(f"| {name} | {sum(h['clean'] for h in hosts)} of {len(hosts)} | {sum(r['detected'] for r in pos)} of {len(pos)} | "
                     f"{sum(not r['detected'] for r in pos)} | {sum(r['detected'] for r in neg)} of {len(neg)} |")
        rows = [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]
        miss = Counter(r["variant"] for r in rows if not r.get("_meta") and r["op"] and r["status"] == "ok" and r["expected"] and not r["detected"])
        L += ["", f"Bottom-up misses by variant: {dict(miss) or 'none'}.", ""]
    p = OUT / "real.jsonl"
    if p.exists():
        rows = [json.loads(x) for x in open(p, encoding="utf-8")]
        ok = [r for r in rows if "error" not in r]
        L += ["## Real repositories (Python repositories of the disagreement analysis)", "",
              f"Repositories: {len(ok)} analysed, {len(rows) - len(ok)} failed.",
              f"Tools: {sum(r['tools'] for r in ok)}; flagged by v3 (k = 3): {sum(r['v3_flagged'] for r in ok)}; "
              f"flagged by bottom-up: {sum(r['bu_flagged'] for r in ok)}.",
              f"Tools whose lenient rules change: {sum(len(r['changed']) for r in ok)} (unverified).",
              f"Run time: v3 {sum(r['seconds_v3'] for r in ok):.0f} s, bottom-up {sum(r['seconds_bu'] for r in ok):.0f} s.", "",
              "### The three Python call-depth cases", ""]
        for r in ok:
            for cid, c in (r.get("cases") or {}).items():
                L += [f"- {cid} `{c['tool']}` ({r['repo']}):", f"  - v3 effects (category, file, line, path length): {c['v3']}",
                      f"  - bottom-up: {c['bu']}"]
        L += ["", "### Changed tools", ""]
        for r in ok:
            for c in r["changed"]:
                L.append(f"- {r['repo']} `{c['tool']}`: v3 {c['v3']} → bottom-up {c['bu']}")
    (ROOT / "data/results/bottomup_poc.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"mutation": mutation, "real": real, "report": report}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
