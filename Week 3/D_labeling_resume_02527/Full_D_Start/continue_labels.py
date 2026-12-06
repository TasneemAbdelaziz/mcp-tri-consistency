"""Resume a description-only run on a user-selected chat/completions endpoint."""
import argparse
import csv
import json
import os
import sqlite3
import urllib.request
from pathlib import Path
from jsonschema import Draft202012Validator

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--endpoint', help='Full chat/completions URL')
parser.add_argument('--model')
parser.add_argument('--limit', type=int, default=0, help='Maximum new calls; 0 means status only')
args = parser.parse_args()
if args.limit and not (args.endpoint and args.model):
    parser.error('Supply --endpoint and --model')
if args.endpoint and not args.endpoint.startswith(('https://','http://localhost:','http://127.0.0.1:')):
    parser.error('Use HTTPS or a local endpoint')
schema = json.loads((root/'claims_schema_DA_v02.json').read_text())
validator = Draft202012Validator(schema)
prompt = (root/'prompt_DA_v02.txt').read_text(encoding='utf8')
db = sqlite3.connect(root/'labels.sqlite')
db.execute('CREATE TABLE IF NOT EXISTS labels (id TEXT PRIMARY KEY, record TEXT, model TEXT)')
for filename, source in [('D81_resolved.jsonl','pilot-adjudicated'), ('assistant_start.jsonl','assistant-direct')]:
    with (root/filename).open(encoding='utf8') as f:
        for line in f:
            record = json.loads(line)
            db.execute('INSERT OR IGNORE INTO labels VALUES (?,?,?)',(record['tool_id'],line.strip(),source))
db.commit()
known = {r[0] for r in db.execute('SELECT id FROM labels')}
calls = 0
for batch in sorted((root/'full_run_inputs').glob('*.jsonl')):
    if calls >= args.limit:
        break
    with batch.open(encoding='utf8') as f:
        for line in f:
            if calls >= args.limit:
                break
            row = json.loads(line)
            if row['tool_id'] in known:
                continue
            headers = {'Content-Type':'application/json'}
            key = os.environ.get('LABEL_API_KEY')
            if key:
                headers['Authorization'] = 'Bearer '+key
            body = {'model':args.model,'messages':[{'role':'system','content':prompt},{'role':'user','content':line}]}
            req = urllib.request.Request(args.endpoint,data=json.dumps(body).encode(),headers=headers)
            with urllib.request.urlopen(req,timeout=180) as resp:
                record = json.loads(json.load(resp)['choices'][0]['message']['content'])
            validator.validate(record)
            if record['tool_id'] != row['tool_id'] or any(c['evidence'] not in row['description'] for c in record['claims']):
                raise ValueError('Invalid ID or evidence for '+row['tool_id'])
            with db:
                db.execute('INSERT INTO labels VALUES (?,?,?)',(row['tool_id'],json.dumps(record,ensure_ascii=False),args.model))
            calls += 1
            known.add(row['tool_id'])
with (root/'id_map.csv').open(encoding='utf8') as f:
    mapping = list(csv.DictReader(f))
records = dict(db.execute('SELECT id,record FROM labels'))
output = root/'D_current.jsonl'
with output.with_suffix('.tmp').open('w',encoding='utf8') as f:
    for item in mapping:
        if item['representative_id'] in records:
            record = json.loads(records[item['representative_id']])
            record['tool_id'] = item['tool_id']
            print(json.dumps(record,ensure_ascii=False),file=f)
output.with_suffix('.tmp').replace(output)
print('Representatives labeled:',len(records),'Original IDs covered:',sum(x['representative_id'] in records for x in mapping),'of',len(mapping))
