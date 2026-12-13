// Experimental graph propagation using the checked-out detector's own resolver.
const { Repo, Analyzer } = require("../detector/ts/effects");

class BottomUp extends Analyzer {
  constructor(repo) {
    super(repo, 1);
  }

  bodyEffects(fn, scope, depth) {
    // During a one-hop scan, return an edge marker instead of descending.
    // The original walker adds the call location and name-resolution flag.
    if (depth > 0) {
      if (!this.graph.has(fn)) this.graph.set(fn, { scope, callers: [], summary: new Map() });
      return [{ targetNode: fn, path: [] }];
    }
    this.graph = new Map();
    this.cache.clear();
    this.graph.set(fn, { scope, callers: [], summary: new Map() });
    const queue = [];
    function add(node, effect) {
      const { path, ...identity } = effect;
      const key = JSON.stringify(identity);
      if (node.summary.has(key)) return;
      node.summary.set(key, effect);
      queue.push({ node, effect });
    }
    // Map iteration includes newly discovered bodies. Each body runs once per entry.
    for (const [body, node] of this.graph) {
      for (const item of super.bodyEffects(body, node.scope, 0)) {
        if (item.targetNode) {
          this.graph.get(item.targetNode).callers.push({
            caller: node, step: item.path[0], viaName: item.via_name
          });
        } else {
          add(node, item);
        }
      }
    }
    // Breadth-first propagation gives a shortest witness per sink and confidence class.
    for (const { node, effect } of queue) {
      for (const { caller, step, viaName } of node.callers) {
        const next = { ...effect, path: [step, ...effect.path] };
        if (viaName) next.via_name = true;
        add(caller, next);
      }
    }
    const result = [...this.graph.get(fn).summary.values()];
    this.graph.clear();
    this.cache.clear();
    return result;
  }
}

module.exports = { BottomUp };
if (require.main === module) {
  const analyzer = new BottomUp(new Repo(process.argv[2]));
  for (const tool of analyzer.analyze()) console.log(JSON.stringify(tool));
}
