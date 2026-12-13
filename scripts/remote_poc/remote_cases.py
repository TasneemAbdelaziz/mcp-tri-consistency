"""Step 2 of the remote-effect phase: the 17 remote-service cases of the disagreement analysis.
For each case: the violating remote effects the analyst cited (model output), the exact code line at the pinned
commit, and a mechanical check: is there an HTTP verb literal or an SDK method call on that line?
Writes data/results/remote_poc/remote_cases.jsonl and data/results/remote_poc/remote_cases.md
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import disagreement as D  # noqa: E402
import rq4_corpus as RC  # noqa: E402

OUT = ROOT / "data/results/remote_poc"
VERB = re.compile(r"""["'](GET|POST|PUT|PATCH|DELETE|HEAD)["']|\.(get|post|put|patch|delete|head|request)\(""", re.I)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    inp, out, _, _ = D.load_analyst()
    di, do, _ = D.load_d()
    fam_of = {n: f for n, _, f, _ in RC.HINTS}
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for x in open(D.V / "cases_key.jsonl", encoding="utf-8"):
        c = json.loads(x)
        if c["group"] != "primary":
            continue
        fam = fam_of[c["hint"]]
        a = out[c["case_id"]]
        if D.cause(c, a, (do.get(f"{c['case_id']}_{fam}") or {}).get("answer"), fam) != "remote-service effect not recognized":
            continue
        src = Path(inp[c["case_id"]]["src"])
        for i, e in enumerate(D.violating(a["effects_valid"], fam)):
            f, ln = e["evidence"]["file"], e["evidence"]["line"]
            lines = (src / f).read_text(encoding="utf-8", errors="replace").splitlines()
            code = lines[ln - 1].strip() if 0 < ln <= len(lines) else ""
            rows.append({"op_id": f"{c['case_id']}_{i}", "case_id": c["case_id"], "repo": c["repo"], "sha": c["sha"],
                         "hint": c["hint"], "lang": inp[c["case_id"]]["lang"], "tool": inp[c["case_id"]]["tool"],
                         "file": f, "line": ln, "code": code, "signal": e["signal"], "target": e["target"],
                         "analyst_category": e["category"], "analyst_mode": e.get("mode"),
                         "http_verb_on_line": bool(VERB.search(code))})
    with open(OUT / "remote_cases.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    cases = sorted({r["case_id"] for r in rows})
    L = ["# The 17 remote-service cases: cited operations (analyst output, model-generated)", "",
         f"Cases: {len(cases)}; violating remote operations cited: {len(rows)}.",
         f"Signals: {dict(Counter(r['signal'] for r in rows))}; targets: {dict(Counter(r['target'] for r in rows))}.",
         f"Effects: {dict(Counter((r['analyst_category'], r['analyst_mode']) for r in rows))}.",
         f"HTTP verb literal or HTTP-style method on the cited line: {sum(r['http_verb_on_line'] for r in rows)} of {len(rows)}.", "",
         "| op | case | lang | hint | signal | analyst effect | code at the cited line |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['op_id']} | {r['repo']} `{r['tool']}` | {r['lang']} | {r['hint']} | {r['signal']} | "
                 f"{r['analyst_category']} {r['analyst_mode'] or ''} | `{r['code'][:110].replace('|', '/')}` |")
    (OUT / "remote_cases.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:7]))


if __name__ == "__main__":
    main()
