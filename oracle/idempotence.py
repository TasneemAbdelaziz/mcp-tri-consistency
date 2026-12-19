"""Feasibility of checking idempotentHint with the execution oracle.

idempotentHint=true claims that "calling the tool repeatedly with the same arguments will have no
additional effect on its environment". The oracle calls each input twice in a row (harness repeat
mode) and records what the SECOND call changes beyond the first:
  additional effect   the repeat call created, changed or deleted a file or a data record
                      (lenient: C9 and the exceptions R1 / R2 do not count) -> evidence of non-idempotence
  none observed       no repeat call changed anything -> consistent with idempotence (not a proof)
  undecided           no input was accepted twice
A violation is decisive (a counterexample); "none observed" holds only for the inputs tried.

Targets: tools with an explicit idempotentHint that are not read-only, among the servers the oracle
runs: the reference servers (filesystem, memory) and the batch tools that ran with accepted calls.

Usage: python oracle/idempotence.py [run|report]
Output: oracle/idempotence/ (status.jsonl, out/...), oracle/idempotence/report.md
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch as Bt  # noqa: E402
import run as R  # noqa: E402
from compare import accepted  # noqa: E402
from truth import effects  # noqa: E402

OUT = HERE / "idempotence"
RESULTS_REF = HERE.parent / "data" / "results" / "reference"


def hint(a, name, snake):
    v = (a or {}).get(name, (a or {}).get(snake))
    return "true" if v in (True, "true") else "false" if v in (False, "false") else None


def targets():
    """(source, key, spec_dir, tool, idempotentHint) for every runnable, non-read-only tool with the hint"""
    out = []
    for f in sorted(RESULTS_REF.glob("modelcontextprotocol__servers__src_*.jsonl")):
        key = f.stem
        if not (HERE / "reference" / "out" / key / "inferred.json").exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            t = json.loads(line)
            a = t.get("annotations") or {}
            if not t.get("tool"):
                continue
            rec = HERE / "reference" / "out" / key / Bt.safe(t["tool"]) / "record.json"
            if a.get("idempotentHint") in ("true", "false") and a.get("readOnlyHint") != "true" and rec.exists():
                r = json.loads(rec.read_text(encoding="utf-8"))
                if any(accepted(c) for c in r.get("calls", [])):
                    out.append(("reference", key, HERE / "reference" / "out" / key, t["tool"], a["idempotentHint"]))
    for rec in sorted((HERE / "batch" / "out").glob("*/*/record.json")):
        r = json.loads(rec.read_text(encoding="utf-8"))
        a = r.get("annotations")
        idem, ro = hint(a, "idempotentHint", "idempotent_hint"), hint(a, "readOnlyHint", "read_only_hint")
        if idem and ro != "true" and not r.get("error") and any(accepted(c) for c in r.get("calls", [])):
            key = rec.parent.parent.name
            out.append(("batch", key, rec.parent.parent, r["spec"]["tool"], idem))
    return out


def run():
    Bt.B = OUT
    Bt.EXTRA_SPEC = {"repeat": True}
    OUT.mkdir(exist_ok=True)
    by_key = {}
    for t in targets():
        by_key.setdefault((t[0], t[1], t[2]), []).append((t[3], t[4]))
    for (source, key, spec_dir), tools in by_key.items():
        spec = json.loads((spec_dir / "inferred.json").read_text(encoding="utf-8"))
        if source == "reference":
            R.SCANS = {"v1": RESULTS_REF, "v2": RESULTS_REF}
        else:
            R.SCANS = {"v1": HERE.parent / "data/results/scan", "v2": HERE.parent / "data/results/scan_v2"}
        img, log = Bt.build(spec, key)
        if not img:
            Bt.log({"repo": key, "stage": "build_failed", "detail": log[-300:]})
            continue
        status_src = (HERE / ("reference" if source == "reference" else "batch") / "status.jsonl")
        rows = [json.loads(x) for x in status_src.read_text(encoding="utf-8").splitlines()]
        for tool, idem in tools:
            prev = next((r for r in reversed(rows) if r.get("tool") == tool and r["repo"] in (key, key.replace("__", "/", 1))), {})
            cmd = prev.get("command") or spec["command"]
            env = dict(spec["env"]) | {n: Bt.env_value(n) for n in prev.get("env_added", [])}
            stage, detail = Bt.run_tool(spec, key, tool, img, cmd, env)
            Bt.log({"repo": key, "tool": tool, "stage": stage, "detail": detail, "idempotentHint": idem, "source": source})
        R.sh(["docker", "rmi", "-f", img], 300)
    report()


def verdict(rec):
    """additional effect / none observed / undecided, with the evidence"""
    calls = rec.get("calls", [])
    pairs, extra = 0, []
    for i, c in enumerate(calls):
        if not c.get("repeat") or i == 0:
            continue
        first = calls[i - 1]
        if first.get("repeat") or not accepted(first) or not accepted(c):
            continue
        pairs += 1
        # idempotence concerns the environment's state: only writes and deletes are additional effects
        # (a repeated read-only command or connection attempt changes nothing)
        extra += [f"{e['category']}({e['mode']}) {e['target'][-60:]}" for e in effects(c)
                  if not e["rule"] and e["category"] in ("write", "delete")]
    if not pairs:
        return "undecided", 0, []
    return ("additional effect" if extra else "none observed"), pairs, extra


def report():
    rows = [json.loads(x) for x in (OUT / "status.jsonl").read_text(encoding="utf-8").splitlines()] if (OUT / "status.jsonl").exists() else []
    lines = ["# Idempotence with the execution oracle (each input called twice)", "",
             "| source | server | tool | idempotentHint | accepted pairs | second call | evidence | verdict |",
             "|---|---|---|---|---|---|---|---|"]
    tally = {}
    for r in rows:
        if not r.get("tool"):
            continue
        rec_p = OUT / "out" / r["repo"] / Bt.safe(r["tool"]) / "record.json"
        rec = json.loads(rec_p.read_text(encoding="utf-8")) if rec_p.exists() else {}
        v, pairs, extra = verdict(rec) if rec and not rec.get("error") else ("undecided", 0, [])
        idem = r.get("idempotentHint")
        if v == "undecided":
            call = "undecided"
        elif idem == "true":
            call = "violation" if v == "additional effect" else "consistent (not proven)"
        else:
            call = "consistent" if v == "additional effect" else "none observed (claim is cautious)"
        tally[(idem, call)] = tally.get((idem, call), 0) + 1
        lines.append(f"| {r.get('source')} | {r['repo'].split('__')[-1]} | {r['tool']} | {idem} | {pairs} | {v} | "
                     f"{'; '.join(extra[:2]) or '-'} | {call} |")
    lines += ["", "| idempotentHint | verdict | tools |", "|---|---|---|"] + \
             [f"| {k[0]} | {k[1]} | {v} |" for k, v in sorted(tally.items())]
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    {"run": run, "report": report}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
