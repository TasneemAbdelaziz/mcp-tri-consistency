"""Inspect saved development predictions or check a frozen holdout before inference."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(folder, name, fields=('op_id',)):
    result = {}
    for line in (folder / (name + '.jsonl')).read_text(encoding='utf8').splitlines():
        row = json.loads(line)
        key = tuple(row[f] for f in fields)
        key = key[0] if len(key) == 1 else key
        require(key not in result, f'Duplicate {name} key {key}')
        result[key] = row
    return result


def check_inputs(folder, hide):
    inputs, key = read(folder, 'ops'), read(folder, 'ops_key')
    require(inputs and inputs.keys() == key.keys(), 'Missing or mismatched operations')
    for oid, row in inputs.items():
        require(set(row) == {'op_id', 'lang', 'helper', 'helper_definition', 'context_a'}, f'Unexpected fields {oid}')
        ctx = row['context_a']
        require(ctx.count('<<< OPERATION') == 1, f'Marker count {oid}')
        marked = next(x for x in ctx.splitlines() if '<<< OPERATION' in x)
        require(marked.split('// <<< OPERATION')[0].strip() == key[oid]['code'].strip(), f'Wrong target {oid}')
        for field in ('context_a', 'helper_definition'):
            require(not hide.search(row[field] or ''), f'Possible metadata {oid} {field}')
    return inputs, key


def inspect_candidates(inputs, key):
    """Diagnostic flags only. Never change the draw or reference labels."""
    import re
    expressions = {}
    suspect = Counter()
    for oid, row in sorted(key.items()):
        code = row['code']
        text = inputs[oid]['context_a']
        flags = []
        match = re.search(r'\b(\w+)\.get\(', code)
        if row['stratum'] == 'GET' and match:
            name = re.escape(match.group(1))
            if 'request.session.get(' in code:
                flags.append('session lookup')
            elif re.search(r'\b' + name + r'\s*:\s*(?:dict|Dict)\b|isinstance\(\s*' + name + r'\s*,\s*dict\)', text):
                flags.append('dictionary lookup')
        if 'registerHttpRoute(' in code:
            flags.append('route registration')
        if flags:
            suspect[row['stratum']] += 1
        if '.describe(' in text + (inputs[oid]['helper_definition'] or ''):
            flags.append('schema text')
        if 'ensureQueryData(' in code or 'setFollowUpMode(' in code:
            flags.append('verify transport')
        group = row['repo'], row['call_expression']
        if group in expressions:
            flags.append('same call expression as ' + expressions[group])
        expressions.setdefault(group, oid)
        if flags:
            print(oid, ', '.join(flags))
    print('Eligibility flags by stratum:', dict(suspect))


def holdout(folder, builder):
    inputs, key = check_inputs(folder, builder.HIDE)
    log = json.loads((folder / 'draw_log.json').read_text(encoding='utf8'))
    used = builder.used_owners()
    used |= {r['repo'].split('/')[0].lower() for r in read(folder.parent, 'ops_key').values()}
    require(log['population_repos'] > 0, 'No scan population')
    require(len(log['repos']) <= builder.MAX_REPOS, 'Repository limit')
    pins, owners, sites = {}, set(), set()
    for row in log['repos']:
        repo = row['repo']
        owner = repo.lower().split('/')[0]
        require(owner not in used | owners, 'Excluded or repeated owner in draw')
        owners.add(owner)
        if row['status'] == 'used':
            pins[repo] = row['sha']
    counts = Counter(r['repo'] for r in key.values())
    for row in log['repos']:
        require(counts[row['repo']] == row.get('taken', 0) <= builder.PER_REPO, 'Repository counts')
    methods = {'GET': 'read', 'DELETE': 'delete', 'PUT_PATCH': 'write_non_additive'}
    for oid, r in key.items():
        require(pins.get(r['repo']) == r['sha'] and len(r['sha']) == 40, f'Pin {oid}')
        site = r['repo'], r['file'], r['line']
        require(site not in sites, f'Duplicate site {oid}')
        sites.add(site)
        s = r['stratum']
        require(s in builder.STRATA and builder.stratum(r['call_expression'], r['code']) == s, f'Stratum {oid}')
        require(r['reference'] == methods.get(s), f'Reference {oid}')
    fill = Counter(r['stratum'] for r in key.values())
    require(fill == Counter(log['fill']), 'Draw log mismatch')
    require(all(fill[s] <= n for s, n in builder.STRATA.items()), 'Oversampling')
    inspect_candidates(inputs, key)
    print(json.dumps(dict(operations=len(inputs), repositories=len(counts), observed=fill,
                          shortfall=Counter(builder.STRATA)-fill, full=fill == Counter(builder.STRATA))))
    if fill != Counter(builder.STRATA):
        raise SystemExit(2)


def development(folder, builder, runner, validator):
    inputs, key = check_inputs(folder, builder.HIDE)
    refs = read(folder, 'references_semantic_DRAFT')
    pred = read(folder, 'llm_outputs', ('op_id', 'method'))
    semantic = {o for o in key if not key[o]['reference']}
    require(semantic == set(refs), 'Semantic IDs')
    cited = sorted(o for o in semantic if refs[o]['category'])
    expected = {(o, m) for o in inputs for m in ('E3A', 'E3B')} | {(o, 'E5') for o in cited}
    require(expected == set(pred), 'Prediction matrix')
    print('# Remote inference development audit\n')
    print('Pinned tasneem revision 4386d21. Post hoc inspection of saved outputs only. No model was rerun.')
    print(f'Checked {len(key)} input and key pairs and {len(pred)} saved outputs. '
          f'{len(cited)} of {len(semantic)} semantic operations have draft categories.\n')
    print('## Draft composition and predictions\n')
    print('Author confirmation is pending. The table compares raw predictions with drafts and does not certify accuracy.\n')
    print('| Operation | Draft mode | Code | Code + helper | Quote rule | Code + helper + quote |')
    print('|---|---|---|---|---|---|')
    diff = []
    for o in cited:
        ref = refs[o]
        e4 = runner.e4_rule(ref['quote'])
        e5 = pred[o, 'E5']['effect']
        if e4 != e5:
            diff.append(o)
        print('|', ' | '.join([o, ref['mode'], pred[o,'E3A']['effect'], pred[o,'E3B']['effect'], e4, e5]), '|')
    print('\nDraft categories:', dict(Counter(refs[o]['category'] for o in cited)))
    print('\nRaw E4 and E5 disagreement IDs:', ', '.join(diff) or 'none')
    controls = [o for o in key if key[o]['kind'] == 'control']
    alarms = lambda outputs: sum(runner.CAT[e] in ('write', 'delete', 'execute') for e in outputs)
    raw = [pred[o,'E3A']['effect'] for o in controls]
    validated = [validator.validate(key[o], pred[o,'E3A']) for o in controls]
    print(f'\nMechanical GET controls ({len(raw)}). State-changing predictions before V: {alarms(raw)}. '
          f'After V: {alarms(validated)}. Explicit verbs override the model.')
    changed = [o for o in semantic if validator.validate(key[o], pred[o,'E3A']) !=
               validator.validate(key[o], pred[o,'E3A'], refs[o].get('quote') or '')]
    print(f'\nRemoving the reference quote from code-only validation changed {len(changed)} semantic decisions.')
    print("""
## Interpretation for this revision

Every cited draft is a write. A constant write prediction reproduces all nine coarse categories.
The only E4/E5 difference is an E4 abstention on c01_0. Both methods receive the same text used to draft labels.
This comparison measures extraction from supplied text. It does not test retrieval or demonstrate generalization.

The coarse category also hides mistakes. On c48_0 the code-only prediction is additive while the draft says non-additive.
Two create-or-update drafts do not have a single unambiguous subtype. Avoid forcing either into a binary subtype.
For future evaluation report category frequencies and constant predictions beside the frozen metrics.
Keep GET controls separate from semantic negatives. A mixed set of documented reads and mutations is needed to measure discrimination.

## Reproduction

From the Menna repository root with a separate checkout of tasneem at 4386d21, run

    python "Week 5/remote_checks.py" ../tas

For a populated checkout containing data/results/remote_poc/holdout, run

    python "Week 5/remote_checks.py" ../tas --holdout

The second command checks owner exclusions available in the checkout, row counts, pins against the log,
unique sites, marked inputs, metadata patterns, strata and mechanical labels. It reports partial draws with exit code 2.
It does not verify seed replay, hidden local exclusions, semantic label validity or absence of every possible leak.
A fresh clone lacks ignored scan_v3 files. Do not draw from an empty directory.
Use the original draw log and paired inputs from the study machine. No holdout metrics are reported here.""")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('checkout', type=Path)
    parser.add_argument('--holdout', action='store_true')
    args = parser.parse_args()
    root = args.checkout.resolve()
    sys.path.insert(0, str(root / 'scripts/remote_poc'))
    import build_holdout
    folder = root / 'data/results/remote_poc'
    if args.holdout:
        holdout(folder / 'holdout', build_holdout)
    else:
        import run_llm
        import validate
        development(folder, build_holdout, run_llm, validate)
