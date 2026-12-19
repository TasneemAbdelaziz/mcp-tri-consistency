"""Call-depth sensitivity of detector v3 (unchanged; its --k option), k = 1, 3, 5, 7.

Protocol: labeling/disagreement_v1/PROTOCOL.md, Part 3 (post hoc relative to the 500-tool results).
  mutation   final-holdout hosts (data/tmp/mutation_work_final, --per 15 as in the final run); inline operators,
             the existing placements and helper chains d1-d8; per k: kills, false alarms, invalid, wall time
  sample     the repositories of the 500-tool sample at the pinned SHAs; per k: findings among the 500 tools,
             changes against scan v3, tools not found, partial repositories, wall time
  report     -> data/results/depth_sensitivity.md
Usage: python scripts/depth_sensitivity.py mutation | sample | report
"""
import json
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/results/depth_sensitivity"
KS = [1, 3, 5, 7]
VARIANTS = ["d1", "d2", "d3", "d4", "d5", "d6", "d7", "d8", "xmod", "guard", "alias", "obj", "objvar"]
WORKERS = 7


def mutation():
    import mutation_test as MT
    MT.WORK = ROOT / "data/tmp/mutation_work_final"
    orig = MT.detect
    OUT.mkdir(parents=True, exist_ok=True)
    chosen, pool = MT.hosts(15)
    for k in KS:
        dest = OUT / f"mutation_k{k}.jsonl"
        if dest.exists():
            continue

        def detect(lang, root, out, k=k):
            cmd = [MT.PY, str(ROOT / "detector/python/effects.py"), str(root)] if lang == "python" else \
                ["node", str(ROOT / "detector/ts/effects.js"), str(root)]
            r = subprocess.run(cmd + ["--k", str(k), "--out", str(out)], capture_output=True, text=True, timeout=600, cwd=ROOT)
            if r.returncode != 0 or not out.exists():
                raise RuntimeError(r.stderr[-400:])
            return [json.loads(x) for x in out.open(encoding="utf-8") if x.strip()]

        MT.detect = detect
        t0 = time.time()
        with ThreadPoolExecutor(WORKERS) as ex:
            base = list(ex.map(MT.run_one, [(h, None, None, None) for h in chosen]))
        jobs, rows = [], []
        for h, b in zip(chosen, base):
            fam = MT.HINTS[h["hint"]][2]
            clean = b["status"] == "ok" and not any(x.startswith(fam) for x in b["baseline_rules"])
            rows.append(b | {"op": None, "clean": clean})
            if not clean:
                continue
            for op, exp in MT.OPS[h["hint"]]:
                jobs.append((h, op, "d0", exp))
            op = MT.VARIANT_OP[h["hint"]]
            exp = dict(MT.OPS[h["hint"]])[op]
            jobs += [(h, op, v, exp) for v in VARIANTS]
        with ThreadPoolExecutor(WORKERS) as ex:
            rows += list(ex.map(MT.run_one, jobs))
        secs = round(time.time() - t0, 1)
        with open(dest, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
            f.write(json.dumps({"_meta": True, "k": k, "seconds": secs, "hosts": len(chosen)}) + "\n")
        print(f"k={k}: {len(jobs)} mutants, {secs}s", flush=True)
    MT.detect = orig


def sample():
    import scan_repos as SR
    key = [json.loads(x) for x in open(ROOT / "labeling/tri_sample500_v1/sample_key.jsonl", encoding="utf-8")]
    repos = sorted({(k["repo"], k["sha"]) for k in key})
    work = ROOT / "data/tmp/depth_work"
    OUT.mkdir(parents=True, exist_ok=True)

    def fetch(item):
        repo, sha = item
        src = work / repo.replace("/", "__") / "src"
        if src.is_dir() and any(src.iterdir()):
            return repo, "ok"
        src.mkdir(parents=True, exist_ok=True)
        arch = src.parent / "a.tar.gz"
        try:
            SR.download(repo, sha, arch)
            SR.extract(arch, src)
            arch.unlink()
            return repo, "ok"
        except Exception as e:  # noqa: BLE001
            return repo, "failed: " + str(e)[:100]

    with ThreadPoolExecutor(6) as ex:
        got = dict(ex.map(fetch, repos))
    print("downloaded", Counter(v == "ok" for v in got.values()), flush=True)

    def run(args):
        repo, k = args
        src = work / repo.replace("/", "__") / "src"
        t0 = time.time()
        tools, partial = [], 0
        deadline = time.time() + SR.ANALYSIS_BUDGET
        for i, root in enumerate(SR.analysis_roots(src)):
            prefix = root.relative_to(src).as_posix()
            has_py = any(root.rglob("*.py"))
            has_ts = any(p.suffix in SR.CODE_EXTS - {".py"} for p in root.rglob("*.*"))
            runs = ([("python", [SR.PYTHON, "detector/python/effects.py", str(root), "--k", str(k)])] if has_py else []) + \
                   ([("ts", ["node", "detector/ts/effects.js", str(root), "--k", str(k)])] if has_ts else [])
            for lang, cmd in runs:
                left = deadline - time.time()
                if left < 5:
                    partial += 1
                    continue
                try:
                    found = SR.run_detector(cmd, src.parent / f"k{k}_{lang}{i}.jsonl", left)
                except subprocess.TimeoutExpired:
                    partial += 1
                    continue
                for t in found:
                    if prefix != ".":
                        t["file"] = f"{prefix}/{t['file']}"
                    tools.append(t)
        return repo, k, tools, partial, round(time.time() - t0, 1)

    for k in KS:
        dest = OUT / f"sample_k{k}.jsonl"
        if dest.exists():
            continue
        jobs = [(r, k) for r, s in repos if got.get(r) == "ok"]
        t0 = time.time()
        with ThreadPoolExecutor(WORKERS) as ex, open(dest, "w", encoding="utf-8") as f:
            for repo, kk, tools, partial, secs in ex.map(run, jobs):
                want = {(x["file"], x["line"], x["tool"]): x["tool_id"] for x in key if x["repo"] == repo}
                for t in tools:
                    tid = want.get((t.get("file"), t.get("line"), t.get("tool")))
                    if tid:
                        f.write(json.dumps({"tool_id": tid, "repo": repo, "entry": t.get("entry"),
                                            "lenient": sorted({v["rule"] for v in t.get("inconsistencies_lenient", [])}),
                                            "strict": sorted({v["rule"] for v in t.get("inconsistencies", [])})}) + "\n")
                f.write(json.dumps({"_repo": repo, "partial": partial, "seconds": secs}) + "\n")
            f.write(json.dumps({"_meta": True, "k": k, "seconds": round(time.time() - t0, 1)}) + "\n")
        print(f"k={k} done", flush=True)


def report():
    import d_validation as DV
    import tri_sample500 as T
    L = ["# Call-depth sensitivity of detector v3 (post hoc)", "",
         "Protocol: `labeling/disagreement_v1/PROTOCOL.md`, Part 3. Detector v3 unchanged, run with `--k`.", ""]
    if all((OUT / f"mutation_k{k}.jsonl").exists() for k in KS):
        L += ["## Mutation testing, final-holdout hosts", "",
              "| k | clean hosts | " + " | ".join(["inline"] + VARIANTS) + " | false alarms | invalid | seconds |",
              "|---|---|" + "---|" * (len(VARIANTS) + 4)]
        summ = []
        for k in KS:
            rows = [json.loads(x) for x in open(OUT / f"mutation_k{k}.jsonl", encoding="utf-8")]
            meta = rows.pop()
            hosts = [r for r in rows if r.get("op") is None]
            mut = [r for r in rows if r.get("op") is not None]
            ok = [r for r in mut if r.get("status") == "ok"]
            cell = {}
            for v in ["d0"] + VARIANTS:
                pos = [r for r in ok if r["variant"] == v and r["expected"]]
                cell[v] = f"{sum(r['detected'] for r in pos)}/{len(pos)}"
            neg = [r for r in ok if not r["expected"]]
            L.append(f"| {k} | {sum(h['clean'] for h in hosts)} of {len(hosts)} | " + " | ".join(cell[v] for v in ["d0"] + VARIANTS)
                     + f" | {sum(r['detected'] for r in neg)}/{len(neg)} | {len(mut) - len(ok)} | {meta['seconds']} |")
            pos = [r for r in ok if r["expected"]]
            summ.append(f"| {k} | {sum(h['clean'] for h in hosts)} of {len(hosts)} | {sum(r['detected'] for r in pos)} of {len(pos)} | "
                        f"{sum(not r['detected'] for r in pos)} | {sum(r['detected'] for r in neg)} of {len(neg)} | {meta['seconds']:.0f} |")
        L += ["", "Summary:", "", "| k | clean hosts | positive mutants killed | missed | false alarms | seconds |", "|---|---|---|---|---|---|"] + summ
        L.append("")
    if all((OUT / f"sample_k{k}.jsonl").exists() for k in KS):
        key = {json.loads(x)["tool_id"]: json.loads(x) for x in open(ROOT / "labeling/tri_sample500_v1/sample_key.jsonl", encoding="utf-8")}
        base = {}
        for t, k in key.items():
            for x in open(ROOT / "data/results/scan_v3" / (k["repo"].replace("/", "__") + ".jsonl"), encoding="utf-8"):
                r = json.loads(x)
                if (r.get("file"), r.get("line"), r.get("tool")) == (k["file"], k["line"], k["tool"]):
                    base[t] = r
                    break

        def fams(t, rules):
            a = T.explicit(base[t]["annotations"])
            app = {fam for _, _, fam, _ in T.applicable_hints(a)}
            return {x.split("_")[0] for x in rules} & app

        L += ["## The 500 sampled tools", "",
              "| k | tools found | readOnly flagged | destructive flagged | closed-world flagged | tools flagged | new vs scan v3 | lost vs scan v3 | partial repositories | seconds |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        b = {t: fams(t, [v["rule"] for v in r.get("inconsistencies_lenient", [])]) for t, r in base.items()}
        for k in KS:
            res, partial, meta = {}, 0, {}
            for x in open(OUT / f"sample_k{k}.jsonl", encoding="utf-8"):
                r = json.loads(x)
                if r.get("_meta"):
                    meta = r
                elif "_repo" in r:
                    partial += r["partial"] > 0
                else:
                    res[r["tool_id"]] = fams(r["tool_id"], r["lenient"])
            per = Counter(f for v in res.values() for f in v)
            flagged = sum(bool(v) for v in res.values())
            new = sum(bool(res[t] - b[t]) for t in res)
            lost = sum(bool(b[t] - res[t]) for t in res)
            L.append(f"| {k} | {len(res)} | {per['readOnly']} | {per['nondestructive']} | {per['closedworld']} | "
                     f"{flagged} ({DV.wilson(flagged, len(res))}) | {new} | {lost} | {partial} | {meta.get('seconds')} |")
        L.append("")
    (ROOT / "data/results/depth_sensitivity.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"mutation": mutation, "sample": sample, "report": report}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
