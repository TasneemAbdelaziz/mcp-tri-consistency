"""Reference benchmark: MCP servers written by the protocol's maintainers.

The official reference servers (modelcontextprotocol/servers: everything, fetch, filesystem, git,
memory, sequentialthinking, time) carry annotations written by the people who define the hints,
have real side effects (files, a JSON store, git) and need no credentials. Each is checked three ways:
  static     the detector (current version) on the repository at a pinned commit
  execution  the oracle: every annotated tool in a fresh sandbox (same harness as the batch)
  (manual)   the set is small enough to read every disagreement by hand (report lists them)
FastMCP's own examples are analysed statically only (their effects go through physical devices).

Steps (each can be run alone; results are kept between steps):
  python oracle/reference.py scan      static analysis -> data/results/reference/<server>.jsonl
  python oracle/reference.py run       oracle on every annotated tool -> oracle/reference/out/...
  python oracle/reference.py report    -> oracle/reference/report.md
"""
import argparse
import csv
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
import batch as Bt  # noqa: E402
import fetch as F  # noqa: E402
import run as R  # noqa: E402
import scan_repos as S  # noqa: E402

REF = HERE / "reference"
RESULTS = ROOT / "data" / "results" / "reference"
REPOS = ["modelcontextprotocol/servers", "PrefectHQ/fastmcp"]
RUNNABLE = {"modelcontextprotocol/servers"}  # FastMCP examples: static only
HINTS = ("readOnlyHint", "destructiveHint", "openWorldHint")


def server_key(repo, root):
    return repo.replace("/", "__") + ("" if root in (".", "") else "__" + root.replace("/", "_"))


def scan():
    """static analysis of each reference repository at its current head, split per package root"""
    RESULTS.mkdir(parents=True, exist_ok=True)
    S.RESULTS, S.WORK = RESULTS, ROOT / "data" / "tmp" / "reference"
    S.WORK.mkdir(parents=True, exist_ok=True)
    S.ANALYSIS_BUDGET = 900
    pins = {}
    for repo in REPOS:
        row = S.scan(repo)
        print(repo, row["status"], "tools", row.get("tools"), "annotated", row.get("annotated"), "sha", (row.get("sha") or "")[:10])
        pins[repo] = row.get("sha")
        whole = RESULTS / f"{repo.replace('/', '__')}.jsonl"
        if not whole.exists():
            continue
        per = {}
        for line in whole.read_text(encoding="utf-8").splitlines():
            t = json.loads(line)
            if repo == "PrefectHQ/fastmcp" and not t["file"].startswith("examples/"):
                continue  # the framework's own sources and tests are not servers
            per.setdefault(server_key(repo, t.get("package_root", ".")), []).append(line)
        whole.unlink()
        for key, lines in per.items():
            (RESULTS / f"{key}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("  ", key, len(lines), "tools")
    (REF / "pins.json").parent.mkdir(parents=True, exist_ok=True)
    (REF / "pins.json").write_text(json.dumps(pins, indent=1), encoding="utf-8")


def annotated(t):
    a = t.get("annotations") or {}
    return t.get("entry") and any(a.get(h) in ("true", "false") for h in HINTS)


def run(only=None):
    """the oracle on every annotated tool of the runnable reference servers"""
    Bt.B = REF
    R.SCANS = {"v1": RESULTS, "v2": RESULTS}
    pins = json.loads((REF / "pins.json").read_text(encoding="utf-8"))
    done = set()
    if (REF / "status.jsonl").exists():
        for line in open(REF / "status.jsonl", encoding="utf-8"):
            r = json.loads(line)
            if r.get("tool"):
                done.add((r["repo"], r["tool"]))
    for repo in RUNNABLE:
        sha = pins[repo]
        base = HERE / "work" / repo.replace("/", "__")
        if not (base / "src").exists():  # one download of the whole repository, at the pinned commit
            base.mkdir(parents=True, exist_ok=True)
            archive = base / "a.tar.gz"
            S.download(repo, sha, archive)
            S.extract_all = None
            import tarfile
            with tarfile.open(archive, "r:gz") as tar:
                for m in tar:
                    parts = m.name.split("/")[1:]
                    if not parts or ".." in parts or not (m.isfile() or m.isdir()):
                        continue
                    target = (base / "src").joinpath(*parts)
                    if m.isdir():
                        target.mkdir(parents=True, exist_ok=True)
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with tar.extractfile(m) as f, open(target, "wb") as out:
                        shutil.copyfileobj(f, out)
            archive.unlink()
            (base / "date.txt").write_text(F.commit_date(repo, sha))
        for f in sorted(RESULTS.glob(f"{repo.replace('/', '__')}__*.jsonl")):
            key = f.stem
            if only and key not in only:
                continue
            recs = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
            tools = [t for t in recs if annotated(t) and (key, t["tool"]) not in done]
            if not tools:
                continue
            work = HERE / "work" / key  # each server gets the whole repository (workspace lockfile)
            if not (work / "src").exists():
                shutil.copytree(base / "src", work / "src")
                shutil.copy(base / "date.txt", work / "date.txt")
            rec, date = tools[0], (work / "date.txt").read_text().strip()
            spec, why = (Bt.py_spec(work / "src", rec, date) if rec["lang"] == "python" else Bt.node_spec(work / "src", rec))
            if not spec:
                Bt.log({"repo": key, "stage": "no_spec", "detail": why})
                continue
            (REF / "out" / key).mkdir(parents=True, exist_ok=True)
            (REF / "out" / key / "inferred.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
            img, out = Bt.build(spec, key)
            if not img:
                Bt.log({"repo": key, "stage": "build_failed", "detail": out[-600:]})
                continue
            bundle_failed = "ORACLE_BUNDLE_FAILED" in out
            Bt.log({"repo": key, "stage": "built", "detail": "bundle failed, tsx fallback" if bundle_failed else spec["entry"]})
            commands = [spec["fallback_command"]] if bundle_failed else [spec["command"]]
            if spec.get("fallback_command") and not bundle_failed:
                commands.append(spec["fallback_command"])
            commands += [c + ["/work"] for c in list(commands)]
            good, stage = None, None
            for i, t in enumerate(tools):
                if i and good is None and stage == "start_failed":
                    Bt.log({"repo": key, "tool": t["tool"], "stage": "start_failed", "detail": "same server as " + tools[0]["tool"]})
                    continue
                for cmd, env in ([good] if good else [(c, spec["env"]) for c in commands]):
                    stage, detail = Bt.run_tool(spec, key, t["tool"], img, cmd, env)
                    for _ in range(2):
                        nxt = Bt.adapt(detail, cmd, env) if stage == "start_failed" else None
                        if not nxt:
                            break
                        cmd, env = nxt
                        stage, detail = Bt.run_tool(spec, key, t["tool"], img, cmd, env)
                    if stage != "start_failed":
                        good = good or (cmd, env)
                        break
                Bt.log({"repo": key, "tool": t["tool"], "stage": stage, "detail": detail, "command": cmd,
                        "env_added": sorted(set(env) - set(spec["env"]))})
            R.sh(["docker", "rmi", "-f", img], 300)


def report():
    """per tool: the maintainers' hints, the detector's verdict, the oracle's decision (strict and lenient)"""
    import eval_rq1_c as E
    from compare import accepted, oracle_row
    pins = json.loads((REF / "pins.json").read_text(encoding="utf-8"))
    rows, counts = [], {adj: {r: {"tp": 0, "fp": 0, "fn": 0, "tn": 0, "unresolved": 0} for r in ("M2", "M3")} for adj in (False, True)}
    flagged_static = []
    for f in sorted(RESULTS.glob("*.jsonl")):
        key = f.stem
        for line in f.read_text(encoding="utf-8").splitlines():
            t = json.loads(line)
            if not annotated(t):
                continue
            a = t["annotations"]
            flags = {adj: [r for r in ("M1", "M2", "M3") if E.detector(t, r, adj)] for adj in (False, True)}
            if flags[False]:
                flagged_static.append((key, t["tool"], flags[False], flags[True]))
            rp = REF / "out" / key / Bt.safe(t["tool"]) / "record.json"
            oracle = {False: {}, True: {}}
            ran = "not run"
            if rp.exists():
                rec = json.loads(rp.read_text(encoding="utf-8"))
                if rec.get("error"):
                    ran = "start failed"
                elif any(accepted(c) for c in rec.get("calls", [])):
                    ran = "ran"
                    for adj in (False, True):
                        orow = oracle_row(rec, lenient=adj)[0]
                        for rule in ("M2", "M3"):
                            d = E.decide(rule, orow, a, False)
                            if d is None:
                                continue
                            oracle[adj][rule] = d
                            c = counts[adj][rule]
                            if d == "unresolved":
                                c["unresolved"] += 1
                            else:
                                pred = E.detector(t, rule, adj)
                                c[("tp" if pred else "fn") if d == "inconsistent" else ("fp" if pred else "tn")] += 1
                else:
                    ran = "calls rejected"
            rows.append((key.split("__")[-1], t["tool"], a["readOnlyHint"], a["destructiveHint"], a["openWorldHint"],
                         "/".join(flags[False]) or "-", "/".join(flags[True]) or "-", ran,
                         " ".join(f"{k}:{v}" for k, v in oracle[False].items()) or "-",
                         " ".join(f"{k}:{v}" for k, v in oracle[True].items()) or "-"))
    lines = ["# Reference benchmark: maintainers' MCP servers", "",
             "Pinned commits: " + ", ".join(f"{r} {s[:10]}" for r, s in pins.items() if s), "",
             f"Annotated tools: {len(rows)}; flagged by the detector (strict): {len(flagged_static)}.", "",
             "| server | tool | RO | D | OW | detector strict | detector lenient | oracle | oracle strict | oracle lenient |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    lines += ["", "## Detector against the oracle (decided rules only)", "",
              "| mode | rule | tp | fp | fn | tn | unresolved |", "|---|---|---|---|---|---|---|"]
    for adj in (False, True):
        for rule in ("M2", "M3"):
            c = counts[adj][rule]
            lines.append(f"| {'lenient' if adj else 'strict'} | {rule} | {c['tp']} | {c['fp']} | {c['fn']} | {c['tn']} | {c['unresolved']} |")
    (REF / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["scan", "run", "report"])
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    REF.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    {"scan": scan, "run": lambda: run(a.only), "report": report}[a.step]()


if __name__ == "__main__":
    main()
