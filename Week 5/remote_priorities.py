"""Reproduce the development-only tri-pattern replay and check review readiness."""
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict
from openpyxl import load_workbook
from retrieve_local import git, REV


def index(path, field):
    rows = [json.loads(s) for s in path.read_text(encoding='utf8').splitlines() if s]
    out = {(tuple(r[k] for k in field) if isinstance(field,tuple) else r[field]):r for r in rows}
    if len(out)!=len(rows):
        raise ValueError(f'duplicate ID in {path}')
    return out


def check(ok, message):
    if not ok:
        raise ValueError(message)


def review_status(base, cache):
    book=load_workbook(base/'reference_review_sheet.xlsx',read_only=True)
    hold=list(book['Holdout (B)'].values)[1:]
    keys=index(base/'holdout/ops_key_v2.jsonl','op_id')
    refs=index(base/'holdout/references_semantic_holdout_DRAFT.jsonl','op_id')
    check(len(hold)==24 and {r[0] for r in hold}==set(refs),'holdout IDs')
    for r in hold:
        check((r[8] or '')==(refs[r[0]]['quote'] or ''),'quote '+r[0])
    checks={
        'h14':[('backend/ask/router.py',61,'ask(req.question'),('backend/ask/pipeline.py',640,'memory.append('),
               ('backend/ask/memory.py',71,'pipe.rpush('),('backend/ask/memory.py',72,'pipe.ltrim(')],
        'h27':[('src/server.js',42,'ingestSnapshot(s)'),('src/ingest.js',71,'upsertItem('),
               ('src/store.js',34,'ON CONFLICT(id) DO UPDATE')],
        'h28':[('src/server.js',92,"process.emit('SIGTERM')"),('src/server.js',117,'httpServer.close(')],
        'h29':[('src/server.js',103,'await chat('),('src/deepseek.js',10,'addMessage('),
               ('src/store.js',73,'INSERT INTO messages')]}
    links={}
    for i,checks_i in checks.items():
        sha=keys[i]['sha']
        links[i]=[]
        for path,n,fragment in checks_i:
            line=git(cache/sha,'show',sha+':'+path).splitlines()[n-1]
            check(fragment in line,(i,path,n))
            links[i].append(f"https://github.com/{keys[i]['repo']}/blob/{sha}/{path}#L{n}")
    return dict(incomplete=[r[0] for r in hold if r[11] not in ('Y','N') or not r[13]],
                check_first=[r[0] for r in hold if r[10]],no_quote=[r[0] for r in hold if not r[8]],
                source_links=links,semantic_accuracy=None)


def as_effect(label):
    if label in ('write_additive','write_non_additive'):
        return {'category':'write','mode':'additive' if label=='write_additive' else 'modifying'}
    return {'category':label}


def replay(root):
    check(git(root,'rev-parse','HEAD').strip()==REV,'expected clean tasneem 6b5d387 checkout')
    sys.path[:0]=[str(root/'detector/python'),str(root/'scripts'),str(root/'scripts/remote_poc')]
    import effects, tri_sample500 as tri
    from validate import validate, norm
    from build_ops import verb_reference
    base=root/'data/results/remote_poc'
    rows=index(base/'remote_cases.jsonl','op_id')
    cases=index(root/'labeling/disagreement_v1/cases_key.jsonl',('case_id','hint'))
    sample=index(root/'labeling/tri_sample500_v1/sample_key.jsonl','tool_id')
    keys=index(base/'ops_key.jsonl','op_id')
    _,descriptions,bad,missing=tri.load()
    check(len(sample)==len(descriptions)==500 and not bad and not missing,'D completeness')
    preds={}
    for line in (base/'llm_outputs.jsonl').read_text(encoding='utf8').splitlines():
        r=json.loads(line)
        if r['method']=='E3A':
            check(r['op_id'] not in preds,'duplicate')
            preds[r['op_id']]=r
    check(len(preds)==43 and set(preds)==set(keys),'prediction IDs')
    def full_span(i):
        call=keys[i]['call_expression']
        verb=verb_reference(call)
        if verb:
            return verb
        evidence=norm(preds[i]['evidence'])
        if evidence and evidence in norm(call):
            return preds[i]['effect']
        return 'unresolved'

    controls=[i for i in keys if keys[i]['kind']=='control']
    check(len(controls)==20,'controls')
    control_effects={m:dict(Counter(f(i) for i in controls)) for m,f in (
        ('raw',lambda i:preds[i]['effect']),('hybrid',lambda i:validate(keys[i],preds[i])),
        ('full_span',full_span))}
    groups=defaultdict(list)
    for i,r in rows.items():
        groups[r['case_id']].append(i)
        check(all(keys[i][f]==r[f] for f in ('repo','file','line','code')),i)
    check(len(rows)==23 and len(groups)==17,'sample size')
    records=[]
    for cid,ids in sorted(groups.items()):
        c=cases[cid,rows[ids[0]]['hint']]
        t=c['tool_id']
        s=sample[t]
        check(c['pattern']=='description diverges' and c['group']=='primary',cid)
        for i in ids:
            check(all(rows[i][k]==s[k] for k in ('repo','sha','tool')) and rows[i]['hint']==c['hint'],i)
        check(c['hint'] in ('readOnlyHint','destructiveHint'),cid)
        ann={'readOnlyHint':'unknown','openWorldHint':'unknown','destructiveHint':'unknown'}
        ann[c['hint']]='true' if c['hint']=='readOnlyHint' else 'false'
        dd=tri.DA.decide(c['dm'],tri.RC.model_claims(descriptions[t]),ann)
        check(dd=='inconsistent',cid)
        labels={'verb':[], 'raw':[], 'hybrid':[], 'full_span':[]}
        for i in ids:
            labels['verb'].append(verb_reference(keys[i]['call_expression']) or 'unresolved')
            labels['raw'].append(preds[i]['effect'])
            labels['hybrid'].append(validate(keys[i],preds[i]))
            labels['full_span'].append(full_span(i))
        methods={}
        for name,values in labels.items():
            hits,_=effects.inconsistencies(ann,[as_effect(v) for v in values])
            state='inconsistent' if hits else 'none'
            methods[name]=dict(pattern=tri.RC.pattern(state,dd),effects=dict(zip(ids,values)),
                               rules=sorted({h['rule'] for h in hits}))
        records.append(dict(case=cid,tool_id=t,tool=s['tool'],repo=s['repo'],hint=c['hint'],methods=methods))
    check(len({x['tool_id'] for x in records})==17,'tool identity')
    counts={m:dict(Counter(r['methods'][m]['pattern'] for r in records)) for m in labels}
    return dict(registrations=len(records),repositories=len({x['repo'] for x in records}),
                counts=counts,tools=records,control_effects=control_effects)


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    result=replay(root)
    result['review']=review_status(root/'data/results/remote_poc',Path(sys.argv[2]))
    print(json.dumps(result,indent=2,sort_keys=True))
