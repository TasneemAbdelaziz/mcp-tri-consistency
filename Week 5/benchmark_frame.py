"""Build an exploratory owner-disjoint evaluation frame. No operation labels are loaded."""
from pathlib import Path
import sys
import json
from hashlib import sha256


def rows(p):
    return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]


def owner(r):
    return r['repo'].split('/')[0].lower()


def frame(root):
    a=rows(root/'labeling/tri_sample500_v1/sample_key.jsonl')
    b=rows(root/'labeling/cd_v1/sample_b/sample_key.jsonl')
    if len(a)!=500 or len(b)!=500:
        raise ValueError('sample size')
    if {r['repo'].lower() for r in a} & {r['repo'].lower() for r in b}:
        raise ValueError('repository overlap')
    blocked={owner(r) for r in a}
    hold=root/'data/results/remote_poc/holdout'
    for file,key in [('draw_log.json','repos'),('draw_log_v2.json','continuation')]:
        blocked.update(owner(r) for r in json.loads((hold/file).read_text())[key])
    records=[{k:r[k] for k in ('tool_id','repo','sha','file','line','tool')} for r in b if owner(r) not in blocked]
    if len(set((r['repo'],r['sha'],r['file'],r['line'],r['tool']) for r in records))!=len(records):
        raise ValueError('duplicate registration')
    digest=sha256(json.dumps(records,sort_keys=True).encode()).hexdigest()
    return dict(sample='B',eligible=len(records),excluded=500-len(records),repos=len({r['repo'] for r in records}),
                owners=len({owner(r) for r in records}),sha256=digest,ids=[r['tool_id'] for r in records])


if __name__=='__main__':
    print(json.dumps(frame(Path(sys.argv[1])),sort_keys=True))
