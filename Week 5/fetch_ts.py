"""Fetch pinned source trees without running sampled application code."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def fetch(pair):
    repo, sha = pair
    dest = Path(sys.argv[1]).resolve() / sha
    dest.mkdir(exist_ok=True, parents=True)

    def git(*args):
        return subprocess.check_output(['git', *args], cwd=dest, timeout=180).decode().strip()

    if not (dest / '.git').exists():
        if any(dest.iterdir()):
            raise ValueError(f'Expected empty directory: {dest}')
        git('init', '-q')
    if git('status', '--porcelain'):
        raise ValueError(f'Local changes in {dest}')
    if not git('rev-list', '--all', '--max-count=1'):
        git('fetch', '-q', '--depth=1', '--no-tags', f'https://github.com/{repo}.git', sha)
        git('checkout', '-q', '--detach', sha)
    if git('rev-parse', 'HEAD') != sha:
        raise ValueError(f'Unexpected revision in {dest}')


if __name__ == '__main__':
    rows = json.loads(Path(__file__).with_name('ts_cases.json').read_text(encoding='utf8'))
    pairs = sorted({(row['repo'], row['sha']) for row in rows})
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(fetch, pairs))
    print(f'Checked {len(pairs)} pinned source trees')
