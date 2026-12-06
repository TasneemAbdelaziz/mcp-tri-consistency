from pathlib import Path
import json, sqlite3, csv, hashlib, datetime, subprocess, sys, re
from collections import Counter
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parent
SOURCE='Codex current session; GPT-6; exact model variant unavailable; direct description-only labeling'
def inputs():
    rows={}
    for p in sorted((ROOT/'full_run_inputs').glob('*.jsonl')):
        for line in p.read_text(encoding='utf-8').splitlines():
            x=json.loads(line)
            if x['tool_id'] in rows:
                assert rows[x['tool_id']]['description']==x['description']
            else: rows[x['tool_id']]=x
    return rows
def selected():
    with sqlite3.connect('file:'+str(ROOT/'labels.sqlite')+'?mode=ro',uri=True) as db:
        known={x[0] for x in db.execute('SELECT id FROM labels')}
    return [x for i,x in inputs().items() if i not in known][:20]
def show_next():
    with sqlite3.connect('file:'+str(ROOT/'labels.sqlite')+'?mode=ro',uri=True) as db:
        known={x[0] for x in db.execute('SELECT id FROM labels')}
    rows=inputs()
    print('REMAINING',len(set(rows)-known))
    print(json.dumps([x for i,x in rows.items() if i not in known][:20],ensure_ascii=False,indent=2))
def c(effect,evidence,scope,polarity='affirmed',actor='tool',condition=None,mode=None,target=None,domain=None,execution=None):
    return dict(effect=effect,evidence=evidence,scope=scope,polarity=polarity,actor=actor,condition=condition,mode=mode,target=target,interaction_domain=domain,execution_mode=execution)
def record(n,claims,review=False,notes=None):
    return dict(schema_version='2.1',tool_id='census_v2:'+str(n),claims=claims,needs_review=review,notes=notes or [])
def commit(records):
    rows=selected(); ids=[x['tool_id'] for x in rows]
    assert 0<len(rows)<=20
    assert [x['tool_id'] for x in records]==ids and len(set(ids))==len(ids),'IDs/order mismatch'
    validator=Draft202012Validator(json.loads((ROOT/'claims_schema_DA_v02.json').read_text(encoding='utf-8')))
    for rec,row in zip(records,rows):
        validator.validate(rec)
        for cl in rec['claims']:
            assert cl['evidence'] in row['description'],(rec['tool_id'],cl['evidence'])
            flagged=cl['polarity']=='uncertain' or cl['actor']=='unknown' or (cl['effect']=='network' and cl['interaction_domain']=='unspecified') or (cl['effect']=='execute' and cl['execution_mode']=='unknown')
            assert not flagged or rec['needs_review'],rec['tool_id']
    name='D_batch_'+ids[0].split(':')[-1].zfill(5)+'_'+ids[-1].split(':')[-1].zfill(5)+'.jsonl'
    output=ROOT/name
    data=''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in records)
    if output.exists(): assert output.read_text(encoding='utf-8')==data,'Existing batch differs'
    else:
        with output.open('x',encoding='utf-8',newline='\n') as f:f.write(data)
    assert [json.loads(s) for s in output.read_text(encoding='utf-8').splitlines()]==records
    db=sqlite3.connect(ROOT/'labels.sqlite')
    before=list(db.execute('SELECT id,record,model FROM labels ORDER BY id'))
    backup=ROOT/'labels_before_continuation_00113.sqlite'
    if not backup.exists():
        with sqlite3.connect(backup) as dest:db.backup(dest)
    try:
        db.execute('BEGIN IMMEDIATE')
        assert list(db.execute('SELECT id,record,model FROM labels ORDER BY id'))==before
        db.executemany('INSERT INTO labels(id,record,model) VALUES (?,?,?)',[(x['tool_id'],json.dumps(x,ensure_ascii=False),SOURCE) for x in records])
        assert db.execute('SELECT COUNT(*) FROM labels').fetchone()[0]==len(before)+len(records)
        db.commit()
    except: db.rollback();raise
    db.close()
    run=subprocess.run([sys.executable,str(ROOT/'continue_labels.py')],cwd=ROOT,capture_output=True,text=True)
    print(run.stdout)
    assert run.returncode==0,run.stderr
    with sqlite3.connect(ROOT/'labels.sqlite') as db: current={i:(rec,src) for i,rec,src in db.execute('SELECT id,record,model FROM labels')}
    assert len(current)==len(before)+len(records)
    assert all(current[i]==(rec,src) for i,rec,src in before),'Existing labels changed'
    with (ROOT/'id_map.csv').open(encoding='utf-8') as f:mapping=list(csv.DictReader(f))
    assert len({x['tool_id'] for x in mapping})==len(mapping),'Duplicate IDs in mapping'
    expected=[]
    for x in mapping:
        if x['representative_id'] in current:
            rec=json.loads(current[x['representative_id']][0]);rec['tool_id']=x['tool_id'];expected.append(rec)
    actual=[json.loads(s) for s in (ROOT/'D_current.jsonl').read_text(encoding='utf-8').splitlines()]
    assert actual==expected
    assert all(v==1 for v in Counter(x['tool_id'] for x in actual).values())
    remaining=set(inputs())-set(current)
    log=dict(timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),batch=name,source=SOURCE,unique_before=len(before),unique_after=len(current),batch_size=len(records),original_ids_covered=len(actual),total_original_ids=len(mapping),remaining_representatives=len(remaining),new_needs_review=sum(x['needs_review'] for x in records),validation='schema, exact evidence, selected IDs and uniqueness passed; export verified; existing labels unchanged',batch_sha256=hashlib.sha256(output.read_bytes()).hexdigest())
    with (ROOT/'labeling_progress.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(log,ensure_ascii=False)+'\n')
    (ROOT/(name+'.validation.json')).write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
    if not remaining:
        assert {x['tool_id'] for x in actual}=={x['tool_id'] for x in mapping}
    print(json.dumps(log,ensure_ascii=False))
    show_next()
if __name__=='__main__':show_next()
