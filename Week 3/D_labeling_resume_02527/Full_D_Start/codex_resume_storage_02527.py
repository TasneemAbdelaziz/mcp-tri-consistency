from pathlib import Path
import json,sqlite3,csv,datetime,hashlib
import codex_batch_storage as base
c=base.c
R=base.record
ROOT=base.ROOT
STATE=ROOT/'resume_session_02527.json'
def initialize():
    assert not STATE.exists()
    with sqlite3.connect(ROOT/'labels.sqlite') as db:
        rows=list(db.execute('SELECT id,record,model FROM labels ORDER BY id'))
        backup=ROOT/'labels_before_resume_02527.sqlite'
        assert not backup.exists()
        with sqlite3.connect(backup) as dest:db.backup(dest)
    logs=[json.loads(s) for s in (ROOT/'labeling_progress.jsonl').read_text(encoding='utf-8').splitlines()]
    with (ROOT/'id_map.csv').open(encoding='utf-8') as f:mapping=list(csv.DictReader(f))
    known={x[0] for x in rows}
    state=dict(start_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),unique_before=len(rows),original_ids_before=sum(x['representative_id'] in known for x in mapping),log_start=len(logs),baseline_backup=backup.name,baseline_sha256=hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest())
    STATE.write_text(json.dumps(state,indent=2),encoding='utf-8')
    (ROOT/'continuation_checkpoint_before_02527.json').write_bytes((ROOT/'continuation_checkpoint.json').read_bytes())
def checkpoint(status='in_progress'):
    state=json.loads(STATE.read_text())
    with sqlite3.connect(ROOT/'labels.sqlite') as db:current={i:(rec,src) for i,rec,src in db.execute('SELECT id,record,model FROM labels')}
    with sqlite3.connect(ROOT/state['baseline_backup']) as db:old=list(db.execute('SELECT id,record,model FROM labels ORDER BY id'))
    assert all(current[i]==(rec,src) for i,rec,src in old)
    with (ROOT/'id_map.csv').open(encoding='utf-8') as f:mapping=list(csv.DictReader(f))
    actual=[json.loads(s) for s in (ROOT/'D_current.jsonl').read_text(encoding='utf-8').splitlines()]
    expected=[]
    for item in mapping:
        if item['representative_id'] in current:
            rec=json.loads(current[item['representative_id']][0]);rec['tool_id']=item['tool_id'];expected.append(rec)
    assert expected==actual and len({x['tool_id'] for x in actual})==len(actual)
    remaining=[i for i in base.inputs() if i not in current]
    assert set(remaining)=={x['representative_id'] for x in mapping}-set(current)
    logs=[json.loads(s) for s in (ROOT/'labeling_progress.jsonl').read_text(encoding='utf-8').splitlines()]
    session_logs=logs[state['log_start']:]
    report=dict(status=status if remaining else 'complete',timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),session_start_utc=state['start_utc'],batches_committed=len(session_logs),new_representatives=len(current)-state['unique_before'],unique_before=state['unique_before'],unique_after=len(current),original_ids_before=state['original_ids_before'],original_ids_covered=len(actual),total_original_ids=len(mapping),remaining_original_ids=len(mapping)-len(actual),remaining_representatives=len(remaining),new_needs_review=sum(x['new_needs_review'] for x in session_logs),last_committed_batch=logs[-1]['batch'],next_representative_id=remaining[0] if remaining else None,existing_labels_unchanged=True,covered_original_ids_exactly_once=True,all_original_ids_covered=not remaining,unresolved_validation_errors=[],resume='Use labels.sqlite and input filename/row order; committed needs_review records count as complete. Session model labels descriptions directly; Python is storage and validation only.')
    tmp=ROOT/'continuation_checkpoint.tmp'
    tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    tmp.replace(ROOT/'continuation_checkpoint.json')
    return report
def commit(records):
    state=json.loads(STATE.read_text())
    base.SOURCE='Codex current session resumed '+state['start_utc']+'; GPT-6; exact variant unavailable; direct description-only labeling'
    original=base.show_next
    base.show_next=lambda:None
    try:base.commit(records)
    finally:base.show_next=original
    checkpoint()
    original()
