"""Phase-2 development variant of the Python detector — NOT the frozen detector v3.

Same sink catalog, call resolution, effect kinds and rules as detector/python/effects.py (imported unchanged).
Interprocedural step: explicit call graph + worklist fixed point (no depth bound, no round limit).
  1. local effects of every repository function (no call following)
  2. call edges, from the same resolution v3 uses (ctx.resolve on every call node)
  3. worklist: a function's summary = local effects + callee summaries (path prefixed); when a summary changes,
     its callers are queued again; stop when nothing changes. Summaries are sets of sink sites with the shortest
     path, so they only grow or get shorter paths: the iteration terminates. BUDGET bounds the number of
     summary updates; if exhausted, the run is marked incomplete.
Census (--census FILE): calls in handler-reachable functions that are neither a sink nor a resolved repository
function, by syntactic reason (see reason()).
Usage: python scripts/bottomup_poc/effects_v4dev.py <repo> [--out F] [--census F] [--stats F] [--memory]
"""
import argparse
import ast
import builtins
import json
import sys
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "detector/python"))
import effects as E  # noqa: E402

BUDGET = 2_000_000
WRAPPER_ROOTS = ("asyncio.", "functools.", "threading.", "concurrent.", "multiprocessing.", "anyio.", "trio.")
WRAPPER_ATTRS = {"run_in_executor", "submit", "to_thread", "run_sync", "create_task", "apply_async", "map", "start_soon"}
PY_BUILTINS = set(dir(builtins))
# methods of str, bytes, list, dict, set, tuple: no resource effect by themselves (census refinement, 12 Dec)
CONTAINER_METHODS = {m for t in (str, bytes, list, dict, set, tuple) for m in dir(t) if not m.startswith("_")}
# names that mutate a container, and that an SDK or database object may also use for a real write or delete
CONTAINER_METHODS -= {"update", "pop", "remove", "clear", "insert", "append", "extend", "add", "discard",
                      "setdefault", "popitem", "sort", "reverse", "difference_update", "intersection_update",
                      "symmetric_difference_update"}
GAP_REASONS = ["repository name not resolved (re-export or attribute)", "callback argument", "receiver is an untyped parameter", "receiver from a subscript or .get()",
               "receiver is a closure or global variable", "dispatch through a subscript or getattr",
               "callable parameter or variable", "attribute on an unknown object", "unresolved name", "other"]


def site(e):
    return (e["category"], e["sink"], e["file"], e["line"], e["kind"], e.get("mode"), e.get("world"))


def dedupe(effects):
    best = {}
    for e in effects:
        k = site(e)
        if k not in best or len(e["path"]) < len(best[k]["path"]):
            best[k] = e
    return list(best.values())


def params_of(func):
    a = func.args
    return {x.arg: x.annotation for x in a.args + a.kwonlyargs + a.posonlyargs + [v for v in (a.vararg, a.kwarg) if v]}


def is_dict_source(node):
    if isinstance(node, ast.Await):
        node = node.value
    return isinstance(node, ast.Subscript) or (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                                                and node.func.attr == "get")


def reason(call, ctx, func):
    """Why a call is neither a sink nor a resolved repository function (syntactic, coarse)."""
    f = call.func
    q = ctx.resolve(f)
    attr = f.attr if isinstance(f, ast.Attribute) else None
    if call.args and ((q or "").startswith(WRAPPER_ROOTS) or attr in WRAPPER_ATTRS):
        return "callback argument"
    if q is not None:
        if q.startswith("builtins."):
            return "builtin"
        mod = q.rsplit(".", 1)[0]
        if mod in ctx.repo.modules or any(q.startswith(m + ".") for m in (mod.rsplit(".", 1)[0],) if m in ctx.repo.modules):
            return "repository name not resolved (re-export or attribute)"
        return "library call (resolved, not a sink)"
    if isinstance(f, ast.Name) and f.id in PY_BUILTINS and f.id not in params_of(func):
        return "builtin"
    if attr in CONTAINER_METHODS:
        return "container or string method"
    params = params_of(func)
    if isinstance(f, ast.Subscript) or (isinstance(f, ast.Call) and isinstance(f.func, ast.Name) and f.func.id == "getattr"):
        return "dispatch through a subscript or getattr"
    if isinstance(f, ast.Attribute):
        b = f.value
        while isinstance(b, (ast.Attribute, ast.Subscript, ast.Call)):
            b = b.value if not isinstance(b, ast.Call) else b.func
        if isinstance(b, ast.Name):
            if b.id in params and b.id not in ctx.types:
                return "receiver is an untyped parameter"
            if b.id in ctx.assigned:
                return "receiver from a subscript or .get()" if is_dict_source(ctx.assigned[b.id]) else "attribute on an unknown object"
            return "receiver is a closure or global variable"
        return "attribute on an unknown object"
    if isinstance(f, ast.Name):
        if f.id in params or f.id in ctx.assigned:
            src = ctx.assigned.get(f.id)
            return "dispatch through a subscript or getattr" if src is not None and is_dict_source(src) else "callable parameter or variable"
        return "unresolved name"
    return "other"


class Worklist(E.Analyzer):
    def __init__(self, repo):
        super().__init__(repo, k=1)  # depth 0 follows callees once, through function_effects (= summaries)
        self.summary, self.local, self.edges, self.census_calls = {}, {}, {}, {}
        self.stats = {"functions": 0, "edges": 0, "updates": 0, "incomplete": False}

    def function_effects(self, qname, depth=0):
        return self.summary.get(qname, [])

    def build(self, census=False):
        for q, (node, module, cls) in self.repo.functions.items():
            ctx = E.Context(self.repo, module, cls, node)
            self.local[q] = dedupe(self.statements_effects(node.body, ctx, 1, node.name))  # depth 1 = k: no following
            edges, gaps = [], []
            for stmt in node.body:
                for c in ast.walk(stmt):
                    if not isinstance(c, ast.Call):
                        continue
                    t = ctx.resolve(c.func)
                    if t in self.repo.functions:
                        edges.append((t, c.lineno))
                    elif census and not E.classify_call(c, ctx, self.libs, self.generic):
                        gaps.append((reason(c, ctx, node), ctx.info["rel"], c.lineno, ast.unparse(c.func)[:80]))
            self.edges[q] = edges
            if census:
                self.census_calls[q] = gaps
        self.stats["functions"] = len(self.local)
        self.stats["edges"] = sum(len(v) for v in self.edges.values())

    def propagate(self):
        callers = defaultdict(set)
        for f, es in self.edges.items():
            for g, _ in es:
                callers[g].add(f)
        self.summary = {f: list(v) for f, v in self.local.items()}
        lens = {f: {site(e): len(e["path"]) for e in v} for f, v in self.summary.items()}
        work, queued = deque(self.local), set(self.local)
        while work:
            f = work.popleft()
            queued.discard(f)
            cand = list(self.local[f])
            for g, ln in self.edges[f]:
                cand += [{**e, "path": [f"{g}:{ln}"] + e["path"]} for e in self.summary[g]]
            new = dedupe(cand)
            nl = {site(e): len(e["path"]) for e in new}
            if nl != lens[f]:
                old = {site(e): e for e in self.summary[f]}
                # equal path length: keep the old witness, so ties never oscillate
                self.summary[f] = [old[site(e)] if site(e) in old and len(old[site(e)]["path"]) == len(e["path"]) else e for e in new]
                lens[f] = nl
                self.stats["updates"] += 1
                if self.stats["updates"] > BUDGET:
                    self.stats["incomplete"] = True
                    return
                for c in callers[f]:
                    if c not in queued:
                        work.append(c)
                        queued.add(c)

    def reachable(self, entry):
        seen, stack = set(), [entry]
        while stack:
            f = stack.pop()
            if f in seen or f not in self.edges:
                continue
            seen.add(f)
            stack += [g for g, _ in self.edges[f]]
        return seen

    def analyze(self, census=False):
        self.build(census)
        self.propagate()
        results = super().analyze()
        for t in results:
            t["effects"] = dedupe(t["effects"])
        return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--out")
    ap.add_argument("--census")
    ap.add_argument("--stats")
    ap.add_argument("--memory", action="store_true")
    ap.add_argument("--k", help="ignored (no depth bound)")
    args = ap.parse_args()
    if args.memory:
        import tracemalloc
        tracemalloc.start()
    t0 = time.time()
    repo = E.Repo(args.repo)
    mcp = E.uses_mcp([repo.root / info["rel"] for info in repo.modules.values()])
    an = Worklist(repo)
    results = an.analyze(census=bool(args.census)) if mcp else []
    sys.stdout.reconfigure(encoding="utf-8")
    out = open(args.out, "w", encoding="utf-8") if args.out else sys.stdout
    for r in results:
        out.write(json.dumps(r, ensure_ascii=False) + "\n")
    if args.census:
        with open(args.census, "w", encoding="utf-8") as f:
            reach_all = set()
            for t in results:
                if t.get("entry") in an.edges:
                    r = an.reachable(t["entry"])
                    reach_all |= r
                    chain = [g for q in sorted(r) for g in an.census_calls.get(q, []) if g[0] in GAP_REASONS]
                    f.write(json.dumps({"tool": t["tool"], "file": t["file"], "line": t["line"], "reachable": len(r),
                                        "gaps": chain[:200], "gap_count": len(chain)}, ensure_ascii=False) + "\n")
            total = Counter(g[0] for q in reach_all for g in an.census_calls.get(q, []))
            f.write(json.dumps({"_summary": True, "reachable_functions": len(reach_all), "reasons": total}) + "\n")
    stats = an.stats | {"seconds": round(time.time() - t0, 2)}
    if args.memory:
        stats["peak_mb"] = round(tracemalloc.get_traced_memory()[1] / 2 ** 20, 1)
    if args.stats:
        Path(args.stats).write_text(json.dumps(stats), encoding="utf-8")


if __name__ == "__main__":
    main()
