"""Bottom-up (summary-based) variant of the frozen Python detector v3 — proof of concept, NOT the frozen detector.

Same sink catalog, call resolution, effect kinds and rules as detector/python/effects.py (imported unchanged).
Only the interprocedural step differs:
  v3:  top-down from each handler, following repository calls up to depth k (default 3).
  BU:  one effect summary per repository function, with no depth bound; a summary is the deduplicated set of
       sink sites reachable from the function (shortest call path kept). Recursion: functions on a cycle are
       recomputed until their summaries stop changing (at most MAX_ROUNDS rounds).
Usage: python scripts/bottomup_poc/effects_bu.py <repo> [--out file]
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "detector/python"))
import effects as E  # noqa: E402

MAX_ROUNDS = 5


def site(e):
    return (e["category"], e["sink"], e["file"], e["line"], e["kind"], e.get("mode"), e.get("world"))


def dedupe(effects):
    best = {}
    for e in effects:
        k = site(e)
        if k not in best or len(e["path"]) < len(best[k]["path"]):
            best[k] = e
    return list(best.values())


class BottomUp(E.Analyzer):
    def __init__(self, repo):
        super().__init__(repo, k=10 ** 9)  # statements_effects follows every resolved repository call
        self.summary, self.previous, self.stack, self.cycle = {}, {}, set(), False

    def function_effects(self, qname, depth=0):
        if qname in self.summary:
            return self.summary[qname]
        if qname in self.stack:  # recursion: use last round's summary, mark for another round
            self.cycle = True
            return self.previous.get(qname, [])
        self.stack.add(qname)
        node, module, cls = self.repo.functions[qname]
        ctx = E.Context(self.repo, module, cls, node)
        effs = dedupe(self.statements_effects(node.body, ctx, 0, node.name))
        self.stack.discard(qname)
        self.summary[qname] = effs
        return effs

    def analyze(self):
        for _ in range(MAX_ROUNDS):
            self.summary, self.cycle = {}, False
            results = super().analyze()
            stable = {q: sorted(map(site, v), key=str) for q, v in self.summary.items()} == \
                     {q: sorted(map(site, v), key=str) for q, v in self.previous.items()}
            self.previous = self.summary
            if not self.cycle or stable:
                break
        for t in results:
            t["effects"] = dedupe(t["effects"])
        return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--out")
    ap.add_argument("--k", help="ignored (no depth bound)")
    args = ap.parse_args()
    repo = E.Repo(args.repo)
    mcp = E.uses_mcp([repo.root / info["rel"] for info in repo.modules.values()])
    results = BottomUp(repo).analyze() if mcp else []
    sys.stdout.reconfigure(encoding="utf-8")
    out = open(args.out, "w", encoding="utf-8") if args.out else sys.stdout
    for r in results:
        out.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
