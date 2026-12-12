"""Inventory remote evidence in the published disagreement audit, without executing sampled code."""
import argparse
import csv
import json
import re
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT


def records(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines() if line]


def inventory():
    cases = {row['case_id']: row for row in records(AUDIT / 'cases_key.jsonl')}
    sites = defaultdict(set)
    for path in sorted(AUDIT.glob('analyst_*.jsonl')):
        for row in records(path):
            case = cases[row['case_id']]
            for effect in row['effects']:
                if effect['target'] in ('remote_http', 'remote_sdk'):
                    ev = effect['evidence']
                    key = case['repo'], case['sha'], ev['file'], ev['line']
                    sites[key].add((case['tool_id'], effect['target'], ev['code']))
    return cases, sites


def fetch(pair):
    repo, sha = pair
    if not re.fullmatch(r'[\w.-]+/[\w.-]+', repo) or not re.fullmatch('[0-9a-f]{40}', sha):
        raise ValueError(pair)
    dest = args.cache / sha
    dest.mkdir(parents=True, exist_ok=True)
    def git(*command):
        return subprocess.run(['git', *command], cwd=dest, capture_output=True, timeout=100, check=True).stdout
    try:
        if not (dest / 'HEAD').exists():
            git('init', '--bare', '-q')
        try:
            git('cat-file', '-e', sha + '^{commit}')
        except subprocess.CalledProcessError:
            if not args.fetch:
                return None
            git('fetch', '--depth=1', '--no-tags', 'https://github.com/' + repo + '.git', sha)
        return git('ls-tree', '-r', '--name-only', sha).decode(errors='replace').splitlines()
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--out', type=Path, default=ROOT / 'reproduced')
    args = parser.parse_args()
    cases, sites = inventory()
    pairs = sorted({key[:2] for key in sites})
    with ThreadPoolExecutor(5) as pool:
        trees = dict(zip(pairs, pool.map(fetch, pairs)))
    print(len(sites), len(pairs), sum(t is not None for t in trees.values()))

    def read_blob(sha, path):
        return subprocess.check_output(
            ['git', '-C', str(args.cache / sha), 'show', sha + ':' + path]
        ).decode('utf8', errors='replace')

    def sources(sha, files):
        hits = defaultdict(list)
        for path in files:
            name = path.lower()
            if re.search(r'(^|/)(sdk|sdks|[^/]+-sdk|generated-client)/.*\.(ts|js|py|go|rs)$', name):
                hits['sdk_path'].append(path)
            if name.endswith(('.yaml', '.json', '.yml')) and re.search('openapi|swagger', name):
                if re.search(r'''(?m)^\s*["']?(openapi|swagger)["']?\s*:|^\s*\{\s*"(openapi|swagger)"''', read_blob(sha, path)):
                    hits['contract'].append(path)
            if name.endswith(('.md', '.mdx', '.rst')):
                doc = read_blob(sha, path)
                if re.search(r'(?i)api[-_ ]?(reference|docs?|documentation)|/api\.md', name):
                    hits['doc_path'].append(path)
                if re.search(r'(?i)https?://[^\s)]*(?:/docs[/#?]|docs\.|/api-reference|/developers/)', doc):
                    hits['doc_link'].append(path)
                if re.search(r'\b(?:POST|GET|DELETE|PATCH|PUT)\s+/[A-Za-z]', doc):
                    hits['route_example'].append(path)
        return hits

    evidence = {pair: sources(pair[1], tree) for pair, tree in trees.items() if tree is not None}
    def contract_match(sha, path, line, candidates):
        # Pilot adapter for Python http.call(method, path) wrappers with an explicit URL prefix.
        if not path.endswith('.py') or not candidates.get('contract'):
            return ''
        source = read_blob(sha, path)
        prefixes = set(re.findall(r'base_url\}(/[^{}" ]+)\{path\}', source))
        if len(prefixes) != 1:
            return ''
        call = re.search(r'http\.call\("([A-Z]+)", f?"([^"]+)"', source.splitlines()[line - 1])
        if not call:
            return ''
        def normalized(route):
            return re.sub(r'\{[^{}]+\}', '{}', route)
        target = normalized(prefixes.pop() + call[2])
        matches = []
        for file in candidates['contract']:
            if file.endswith('.json'):
                contract = json.loads(read_blob(sha, file))
                for route, verbs in contract.get('paths', {}).items():
                    if normalized(route) == target and call[1].lower() in verbs:
                        matches.append(f'{file} {call[1]} {route}')
        return matches[0] if len(matches) == 1 else ''

    rows = []
    for (repo, sha, path, line), entries in sorted(sites.items()):
        pair = repo, sha
        status = 'source_unavailable'
        if path in (trees[pair] or []):
            lines = read_blob(sha, path).splitlines()
            status = 'matched' if 0 < line <= len(lines) and all(
                code.strip() in lines[line-1] for _, _, code in entries
            ) else 'check_line'
        contract = contract_match(sha, path, line, evidence.get(pair, {})) if status == 'matched' else ''
        rows.append(dict(contract_match=contract, repo=repo, sha=sha, path=path, line=line,
                         tools='|'.join(sorted({entry[0] for entry in entries})),
                         targets='|'.join(sorted({entry[1] for entry in entries})),
                         source=status, repo_candidates='|'.join(sorted(evidence.get(pair, {}))),
                         sdk_source='site_inside_sdk' if '-sdk/src/' in path and status == 'matched' else 'unknown',
                         docs_verified='route_match' if contract else 'unknown', remote_semantics='unresolved'))
    args.out.mkdir(exist_ok=True, parents=True)
    with (args.out / 'sites.csv').open('w', encoding='utf8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    details = {repo: dict(sha=sha, available=(repo, sha) in evidence,
                          candidates=dict(evidence.get((repo, sha), {}))) for repo, sha in pairs}
    (args.out / 'sources.json').write_text(json.dumps(details, indent=2) + '\n')
    counts = dict(audit_tools=len({case['tool_id'] for case in cases.values()}),
                  remote_tools=len({e[0] for group in sites.values() for e in group}),
                  repositories=len(pairs), retrieved=len(evidence), sites=len(rows),
                  contract_matches=sum(bool(row['contract_match']) for row in rows),
                  sdk_source_sites=sum(row['sdk_source']=='site_inside_sdk' for row in rows),
                  targets=Counter(row['targets'] for row in rows),
                  source_check=Counter(row['source'] for row in rows),
                  repositories_by_candidate=Counter(key for item in evidence.values() for key in item),
                  repositories_without_candidate=sum(not v for v in evidence.values()))
    (args.out / 'counts.json').write_text(json.dumps(counts, indent=2) + '\n')
    print(counts)
