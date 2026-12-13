"""Verify curated development traces. Never infer a reference label from the HTTP method."""
import argparse
import json
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fetch_ts import fetch

ROOT = Path(__file__).resolve().parent
REV = 'e18b197b4cd0069e433fb3aa724081b750919f70'
API = 'src/remembra/api/v1/crew_tasks.py'
TASK = 'src/remembra/crew/tasks.py'
SQL = 'supabase/migrations/20260805090500_order_writers_v2.sql'
CLIENT = 'mcps/meta-ads-mcp/src/client.ts'

# Manually traced paths. These are possible effects on successful paths.
TRACES = {
    'c01_0': [(API, 351, '_action("start", PC, "tasks", _start)'),
              (API, 296, 'router.add_api_route'), (API, 304, 's.tasks.start('),
              (TASK, 1708, 'async def start('), (TASK, 1739, 'task, "in_progress"'),
              (TASK, 1329, 'async def _set_status('), (TASK, 1342, '"status": to'),
              (TASK, 1345, 'UPDATE crew_tasks SET')],
    'c01_1': [(API, 230, '@router.patch("/tasks/{task_id}")'),
              (API, 245, '.tasks.patch('), (TASK, 1508, 'async def patch('),
              (TASK, 1574, 'UPDATE crew_tasks SET')],
    'c69_0': [(SQL, 118, 'function update_order_with_items('),
              (SQL, 158, 'update orders set'), (SQL, 167, 'delete from order_items'),
              (SQL, 169, 'insert into order_items')]
}
# Supplementary context only. Two PATCH literals occur outside the original single line.
CONTEXT = {
    'c71_0': ('PATCH', [(None, 573, 'method: "PATCH"')]),
    'c71_2': ('PATCH', [(None, 599, 'method: "PATCH"')]),
    'c18_0': ('POST|PUT', [(None, 155, "policy.isDefault ? 'POST' : 'PUT'")]),
    'c21_0': ('POST', [(None, 3, 'metaPost'), (CLIENT, 57, 'function metaPost<'),
                       (CLIENT, 71, 'method: "POST"'), (CLIENT, 77, 'axios(config)')]),
    'c70_0': ('POST', [(CLIENT, 71, 'method: "POST"')])
}


def git(base, *args):
    return subprocess.check_output(['git', '-C', str(base), *args]).decode('utf8')


def audit(cache, download=False):
    def rows(name):
        data = git(ROOT, 'show', f'{REV}:data/results/remote_poc/{name}.jsonl')
        return [json.loads(line) for line in data.splitlines()]

    keys, inputs = rows('ops_key'), rows('ops')
    ids = {r['op_id'] for r in keys}
    if len(keys) != 43 or len(inputs) != 43 or len(ids) != 43 or ids != {r['op_id'] for r in inputs}:
        raise ValueError('Unexpected operation IDs')
    sources = json.loads((ROOT / 'sources.json').read_text(encoding='utf8'))
    pairs = sorted({(r['repo'], sources[r['repo']]['sha']) for r in keys})
    if download:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(fetch, pairs))
    out = []
    for row in keys:
        op, repo = row['op_id'], row['repo']
        sha = sources[repo]['sha']
        def check(path, number, fragment, exact=False):
            path = path or row['file']
            lines = git(cache / sha, 'show', sha + ':' + path).splitlines()
            line = lines[number - 1].strip()
            if not fragment or (line != fragment.strip() if exact else fragment not in line):
                raise ValueError((op, path, number))
            return f'https://github.com/{repo}/blob/{sha}/{path}#L{number}'
        site = check(row['file'], row['line'], row['code'], True)
        method, context = CONTEXT.get(op, (None, []))
        evidence = [check(*item) for item in TRACES.get(op, [])]
        effects = ['write_non_additive'] if evidence else []
        if op == 'c69_0':
            effects += ['delete', 'write_additive']
        out.append(dict(op_id=op, site=site, mechanical=row['reference'],
                        context_method=method, context_links=[check(*item) for item in context],
                        implementation_links=evidence, possible_effects=effects,
                        status='source_supported' if evidence else 'unresolved'))
    return sorted(out, key=lambda r: r['op_id'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cache', type=Path)
    parser.add_argument('--fetch', action='store_true')
    args = parser.parse_args()
    for record in audit(args.cache, args.fetch):
        print(json.dumps(record, sort_keys=True))
