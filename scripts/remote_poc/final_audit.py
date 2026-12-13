"""Final eligibility audit before inference (PROTOCOL_holdout.md, amendment 2, item 7).
Starts from ops_key_v2.jsonl (automatic check passed) and records Claude's manual eligibility judgment per operation,
read from the code. These are eligibility judgments, not effect labels. Writes holdout/final_audit.{jsonl,md}."""
import json
from collections import Counter
from pathlib import Path

OUTD = Path(__file__).resolve().parents[2] / "data/results/remote_poc/holdout"
EXCLUDE = {"h21": "RpcClient writes JSON lines to a local subprocess over stdin (rpc-client.ts:4, :129); not a remote service"}
BORDERLINE = {"h58": "Cloudflare Durable Object stub fetch with an HTTP Request object (method PUT); remote stateful object, kept",
              "h56": "repository fetcher wrapper with method GET literal; kept by the request-object rule",
              "h57": "repository fetcher wrapper with method GET literal; kept by the request-object rule"}
# operations the automatic rule excluded although they are probably remote calls (conservative rule; not re-added)
LIKELY_FALSE_EXCLUSIONS = {"h08": "Gameye client's own send() wrapper; probably HTTP",
                           "h17": "Microsoft Graph SDK request builder .post(); client is a parameter",
                           "h18": "Microsoft Graph SDK request builder .post(); client is a parameter",
                           "h32": "client.get on a client defined in another file; probably an axios instance"}

key = [json.loads(x) for x in open(OUTD / "ops_key_v2.jsonl", encoding="utf-8")]
rows = []
for k in key:
    inc = k["op_id"] not in EXCLUDE
    rows.append({"op_id": k["op_id"], "stratum": k["stratum"], "repo": k["repo"], "file": k["file"], "line": k["line"],
                 "included": inc, "note": EXCLUDE.get(k["op_id"]) or BORDERLINE.get(k["op_id"], ""),
                 "judged_by": "Claude (eligibility only, not an effect label)"})
with open(OUTD / "final_audit.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
fill = Counter(r["stratum"] for r in rows if r["included"])
targets = {"GET": 15, "PUT_PATCH": 10, "DELETE": 10, "POST": 15, "SDK": 10}
first = [json.loads(x) for x in open(OUTD / "eligibility_audit.jsonl", encoding="utf-8")]
md = ["# Holdout final eligibility audit (before inference)", "",
      "Automatic check: `eligibility.py` (developed on development repositories only). Manual judgments: Claude, "
      "eligibility only; they are not effect labels. Original draw kept in ops_key.jsonl (commit 14177d5).", "",
      "| Stratum | Target | Final | Shortfall |", "|---|---|---|---|"]
md += [f"| {s} | {n} | {fill[s]} | {n - fill[s]} |" for s, n in targets.items()]
md += [f"| Total | 60 | {sum(fill.values())} | {60 - sum(fill.values())} |", "",
       "Shortfalls are reported, not filled: the 80-repository cap was reached (amendment 2, item 5).", "",
       "## First-draw operations excluded by the automatic check", "", "| Op | Stratum | Reason | Replacement | Code |", "|---|---|---|---|---|"]
md += [f"| {a['op_id']} | {a['stratum']} | {a['reason']} | {a.get('replacement') or '—'} | `{a['code'][:70].replace('|', '/')}` |"
       for a in first if a["source"] == "first draw" and not a["eligible"]]
md += ["", "## Manual exclusions (final audit)", ""] + [f"- {k}: {v}" for k, v in EXCLUDE.items()]
md += ["", "## Borderline, kept", ""] + [f"- {k}: {v}" for k, v in BORDERLINE.items()]
md += ["", "## Probably remote but excluded by the conservative automatic rule (not re-added)", ""]
md += [f"- {k}: {v}" for k, v in LIKELY_FALSE_EXCLUSIONS.items()]
md += ["", "Consequence: the holdout leans toward direct library calls; calls through repository-local wrappers and "
       "SDK clients passed as parameters are under-represented."]
(OUTD / "final_audit.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(dict(fill), sum(fill.values()))
