"""Check amendment 2 and export code-only E3A inputs. No inference or scoring."""
import argparse, csv, json, sys, hashlib
from collections import Counter
from pathlib import Path
from remote_checks import read, require

def prepare(root, dest):
    sys.path.insert(0, str(root / 'scripts/remote_poc'))
    import build_holdout as b
    d = root / 'data/results/remote_poc/holdout'
    orig, audit, key, ops, final, refs = [read(d, x) for x in (
        'ops_key','eligibility_audit','ops_key_v2','ops_v2','final_audit','references_semantic_holdout_DRAFT')]
    first, second = [json.loads((d / f).read_text()) for f in ('draw_log.json','draw_log_v2.json')]
    logs = first['repos'] + second['continuation']
    require(len(first['repos']) == second['first_draw_repos'] == 40 and len(logs) <= 80, 'draw cap')
    require(second['downloaded_bytes_total'] <= 500*2**20, 'download cap')
    owners = {r['repo'].split('/')[0].lower() for r in logs}
    previous = b.used_owners() | {r['repo'].split('/')[0].lower() for r in read(d.parent,'ops_key').values()}
    require(len(owners)==len(logs) and not owners & previous, 'owner overlap')
    pins = {r['repo']:r['sha'] for r in logs if r['status']=='used'}
    require(set(orig)=={i for i,r in audit.items() if r['source']=='first draw'}, 'original IDs')
    require(set(key)==set(ops)==set(final)=={i for i,r in audit.items() if r['eligible'] is True}, 'audit IDs')
    replacements=set()
    for i,r in audit.items():
        base = orig.get(i,key.get(i))
        require(all(base[k]==r[k] for k in ('repo','file','line','stratum','code')), i)
        if not r['eligible']:
            j=r['replacement']
            require(j in key and j not in orig and j not in replacements and key[j]['stratum']==r['stratum'] and r['reason'], i)
            replacements.add(j)
    require(max(Counter(k['repo'] for k in key.values()).values())<=3, 'repo cap')
    require(len({(k['repo'],k['file'],k['line']) for k in key.values()})==len(key),'sites')
    require(Counter(k['stratum'] for k in key.values())==Counter(second['fill']),'draw counts')
    for i,k in key.items():
        require(k['sha']==pins[k['repo']] and all(k[f]==final[i][f] for f in ('repo','file','line','stratum')), i)
        require(isinstance(final[i]['included'],bool) and (final[i]['included'] or final[i]['note']), i)
        if i in orig:
            require(all(k[f]==orig[i][f] for f in ('sha','repo','file','line','code','stratum')),i)
    kept={i for i in final if final[i]['included']}
    semantic={i for i in kept if key[i]['stratum'] in ('POST','SDK')}
    require(set(refs)==semantic,'semantic references')
    with (d.parent/'reference_review_sheet.csv').open(encoding='utf-8-sig',newline='') as f:
        sheet=[r for r in csv.DictReader(f) if r['part']=='B holdout']
    require(Counter(r['op_id'] for r in sheet)==Counter(semantic),'review IDs')
    for r in sheet:
        ref=refs[r['op_id']]
        require(r['draft_label']==ref['reference_effect'], r['op_id'])
        require(r['quote']==ref['quote'] and r['source']==ref['source'], r['op_id'])
        require(bool(ref['quote'] and ref['source'])==(ref['category']!='no reference'), r['op_id'])
    rows=[]
    for i,row in ops.items():
        if i not in kept:
            continue
        ctx=row['context_a']
        require(ctx.count('<<< OPERATION')==1 and not b.HIDE.search(ctx),i)
        mark=next(x for x in ctx.splitlines() if '<<< OPERATION' in x)
        require(mark.split('// <<< OPERATION')[0].strip()==key[i]['code'].strip(),i)
        rows.append({f:row[f] for f in ('op_id','lang','context_a')})
    data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode()
    report=dict(tried=len(logs),automatic_exclusions=len(replacements),final_exclusions=sorted(set(key)-kept),
                inputs=len(rows),repos=len({key[i]['repo'] for i in kept}),
                strata=dict(sorted(Counter(key[i]['stratum'] for i in kept).items())),
                draft_categories=dict(sorted(Counter(r['category'] for r in refs.values()).items())),
                missing=sorted(i for i,r in refs.items() if not r['quote']),
                schema_text=sorted(r['op_id'] for r in rows if '.describe(' in r['context_a']),
                author_entries=sum(bool(r['author_confirm (Y/N)'].strip()) for r in sheet),
                sha256=hashlib.sha256(data).hexdigest())
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'E3A_inputs.jsonl').write_bytes(data)
    (dest/'v2_summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(report)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('checkout',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    prepare(args.checkout.resolve(),args.output)
