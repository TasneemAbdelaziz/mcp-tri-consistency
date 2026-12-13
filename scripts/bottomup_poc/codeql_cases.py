"""Phase 3: the three corrected cases in CodeQL's call graph (edges from codeql/edges.ql)."""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "data/tmp/bottomup_poc/codeql"
CASES = [  # case, repo, handler file, handler name, break calls (file, line), effect sites (file, line) cited by the analyst
    ("c30", "norman-finance__norman-mcp-server", "norman_mcp/tools/taxes.py", "update_tax_setting",
     [("norman_mcp/tools/taxes.py", 447)], [("norman_mcp/auth/provider.py", 157)]),
    ("c55", "verkyyi__claude-fleet", "bin/fleet_hub_mcp.py", "config_set",
     [("bin/fleet_hub_mcp.py", 112), ("bin/fleet_hub_mcp.py", 113)], [("bin/fleet_hub.py", 288)]),
    ("c40", "averatec0773__beatos", "packages/beatos-mcp/beatos_mcp/server.py", "detach_assets",
     [("packages/beatos-mcp/beatos_mcp/tools/ingest.py", 285), ("packages/beatos-core/beatos_core/approvals.py", 56)],
     [("packages/beatos-http/beatos_http/handlers/ingest.py", 203), ("packages/beatos-http/beatos_http/handlers/ingest.py", 208)]),
]


def name(s):
    m = re.search(r"Function (\S+)", s)
    return m.group(1) if m else s


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = []
    for cid, repo, hfile, hname, breaks, effects in CASES:
        rows = list(csv.reader(open(E / f"{repo}.edges.csv", encoding="utf-8")))[1:]
        g, by_call, funcs = defaultdict(set), defaultdict(set), set()
        for sf, sl, sn, cl, cn, tf, tl, tn in rows:
            s, t = (sf, int(sl), name(sn)), (tf, int(tl), name(tn))
            g[s].add(t)
            funcs |= {s, t}
            by_call[(sf, int(cl))].add(t)
        start = [f for f in funcs if f[0] == hfile and f[2] == hname]
        prev, seen, stack = {}, set(start), list(start)
        while stack:
            f = stack.pop()
            for t in g[f]:
                if t not in seen:
                    seen.add(t)
                    prev[t] = f
                    stack.append(t)
        out.append(f"- {cid} `{hname}` ({repo}): handler found {bool(start)}, {len(seen)} functions reachable in CodeQL's call graph")
        for b in breaks:
            tg = sorted(by_call.get(b, []))
            out.append(f"  - break call `{b[0]}:{b[1]}`: CodeQL targets {[f'{t[2]} ({t[0]}:{t[1]})' for t in tg] or 'none'}")
        for ef, el in effects:
            enc = [f for f in funcs if f[0] == ef and f[1] <= el]
            enc = max(enc, key=lambda f: f[1]) if enc else None
            if enc is None:
                out.append(f"  - effect `{ef}:{el}`: no function of that file appears in any resolved edge")
                continue
            path, f = [], enc
            while f in prev:
                path.append(f"{f[2]}")
                f = prev[f]
            out.append(f"  - effect `{ef}:{el}` in `{enc[2]}`: reachable {enc in seen}"
                       + (f"; path {' <- '.join(path)}" if enc in seen else ""))
    print("\n".join(out))
    return out


if __name__ == "__main__":
    main()
