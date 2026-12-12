"""Experimental Python effect propagation. Run with a path to an MCP project."""
import argparse
import ast
import json
import sys
from collections import defaultdict, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'detector/python'))
from effects import Analyzer, Context, Repo


def edges(statements, context):
    for statement in statements:
        for call in ast.walk(statement):
            if isinstance(call, ast.Call):
                target = context.resolve(call.func)
                if target in context.repo.functions:
                    yield target, f'{target}:{call.lineno}'


def identity(effect):
    return tuple(sorted((k, v) for k, v in effect.items() if k != 'path'))


class BottomUp(Analyzer):
    def __init__(self, repo):
        super().__init__(repo, k=0)
        self.summaries = defaultdict(dict)
        callers = defaultdict(list)
        pending = deque()
        for name, (node, module, cls) in repo.functions.items():
            context = Context(repo, module, cls, node)
            for target, step in edges(node.body, context):
                callers[target].append((name, step))
            for effect in super().statements_effects(node.body, context, 0, node.name):
                key = identity(effect)
                if key not in self.summaries[name]:
                    self.summaries[name][key] = effect
                    pending.append((name, key))

        # Multi-source BFS retains one shortest witness per effect, even for cycles.
        while pending:
            name, key = pending.popleft()
            effect = self.summaries[name][key]
            for caller, step in callers[name]:
                if key not in self.summaries[caller]:
                    self.summaries[caller][key] = dict(effect, path=[step, *effect['path']])
                    pending.append((caller, key))

    def function_effects(self, qname, depth):
        return list(self.summaries[qname].values())

    def statements_effects(self, stmts, ctx, depth, fname=None):
        # Low-level dispatchers use the selected branch and its shared prelude.
        direct = super().statements_effects(stmts, ctx, 0, fname)
        found = {identity(effect): effect for effect in direct}
        for target, step in edges(stmts, ctx):
            for key, effect in self.summaries[target].items():
                if key not in found or len(found[key]['path']) > len(effect['path']) + 1:
                    found[key] = dict(effect, path=[step, *effect['path']])
        return list(found.values())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    options = parser.parse_args()
    if not options.project.is_dir():
        parser.error('Expected a project directory')
    for tool in BottomUp(Repo(options.project)).analyze():
        print(json.dumps(tool))
