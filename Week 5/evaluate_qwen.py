"""Offline replay. Requires httpx and openpyxl. See QWEN_RESULTS.md."""
import argparse
import hashlib
import json
import math
import tempfile
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from remote_preflight import build, digest, read, require

UNKNOWN = 'unresolved'
MODEL = 'qwen2.5-coder-7b-instruct-q4_k_m.gguf'
SHA = '509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c'
EFFECTS = {'read','write_additive','write_non_additive','execute','delete','network_only'}


def category(label):
    return 'write' if label.startswith('write_') else label


def reviewed(template, completed, ids):
    import openpyxl
    def load(file):
        book = openpyxl.load_workbook(file, read_only=True)
        try:
            rows = list(book['Holdout (B)'].values)[1:]
            data = {r[0]: r for r in rows}
            require(len(rows) == len(data) and set(data) == ids, 'Review IDs')
            return data
        finally:
            book.close()
    original, filled = load(template), load(completed)
    truth = {}
    for i,r in filled.items():
        require(r[:11] == original[i][:11], f'Changed reference evidence {i}')
        decision, correction, initials = r[11:14]
        require(decision in ('Y','N') and isinstance(initials,str) and
                initials.strip() and not initials.startswith('='), f'Incomplete {i}')
        require((decision == 'Y' and not correction) or
                (decision == 'N' and correction in EFFECTS | {'no reference'}), i)
        label = r[3] if decision == 'Y' else correction
        if label != 'no reference':
            require(label in EFFECTS and r[8] and r[7], f'Unsupported label {i}')
            truth[i] = category(label)
    return truth


def score(ids, truth, predictions):
    ref = set(ids) & truth.keys()
    decided = {i for i in ref if predictions.get(i,UNKNOWN) != UNKNOWN}
    hits = sum(category(predictions[i]) == truth[i] for i in decided)
    errors = {}
    for label in sorted(set(map(category,EFFECTS))):
        actual = {i for i in ref if truth[i] == label}
        predicted = {i for i in decided if category(predictions[i]) == label}
        errors[label] = dict(fp=len(predicted-actual), fn=len(actual-predicted))
    return dict(total=len(ids), references=len(ref), decided=len(decided),
                unresolved_on_reference=len(ref-decided), correct=hits,
                accuracy=hits/len(decided) if decided else None,
                correct_coverage=hits/len(ref) if ref else None,
                resolution_on_reference=len(decided)/len(ref) if ref else None,
                errors=errors)


def evaluate(root, archive, review=None):
    with tempfile.TemporaryDirectory() as tmp, ZipFile(archive) as z:
        tmp = Path(tmp)
        llm, validate, jobs, keys, refs = build(root.resolve(), tmp)
        names = {'run_info.json','E1.jsonl'} | {m+'_predictions.jsonl' for m in jobs}
        require(set(z.namelist()) == names and len(z.namelist()) == len(names),'Archive entries')
        require(all(f.file_size < 1000000 for f in z.infolist()),'Entry too large')
        require(json.loads(z.read('run_info.json'))['model_sha256'] == SHA,'Model metadata')
        require(z.read('E1.jsonl') == (tmp/'E1.jsonl').read_bytes(),'Baseline')
        base = {i:r['E1'] for i,r in read(tmp,'E1').items()}
        raw, valid, seconds, high = {}, {}, {}, {}
        for m, job in jobs.items():
            rows = list(map(json.loads,z.read(m+'_predictions.jsonl').splitlines()))
            require(Counter(r['op_id'] for r in rows)==Counter(job.keys()), 'IDs '+m)
            raw[m], valid[m], seconds[m], high[m] = {}, {}, {}, set()
            for r in rows:
                i,p = r['op_id'],r['raw']
                require((r['method'],r['model'],r['sha256'])==(m,MODEL,digest(job[i])),i)
                require('invalid' not in p and p['effect'] in llm.EFFECTS and
                        isinstance(p['evidence'],str) and p['confidence'] in ('high','medium','low')
                        and math.isfinite(p['seconds']) and p['seconds']>=0, i)
                quote = refs[i]['quote'] if m=='E5' else ''
                require(validate(keys[i],p,quote)==r['validated'], 'Validation '+i)
                raw[m][i],valid[m][i],seconds[m][i] = p['effect'],r['validated'],p['seconds']
                if p['confidence']=='high':
                    high[m].add(i)
    a,b = valid['E3A'],valid['E5']
    sem,pair = set(refs),set(b)
    methods = {'E1':base,'E3A':raw['E3A'],'E3A+V':a,
               'E4':{i:llm.e4_rule(refs[i]['quote']) for i in pair},
               'E5':raw['E5'],'E5+V':b}
    groups = {'all':set(base),'semantic':sem,'paired':pair}
    for i in base:
        groups.setdefault(keys[i]['stratum'],set()).add(i)
    replay = {i:a[i] if i in sem else base[i] for i in base}
    require(replay==a,'Verb-first replay mismatch')
    def coverage(ids):
        return {m:dict(available=len(ids & p.keys()),
                       resolved=sum(p[i]!=UNKNOWN for i in ids & p.keys()))
                for m,p in methods.items()}
    transitions = {}
    for i in sorted(pair):
        change = ('same' if a[i]==b[i] else 'lost' if b[i]==UNKNOWN else
                  'gained' if a[i]==UNKNOWN else 'changed')
        transitions.setdefault(change,[]).append(i)
    result = dict(sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                  coverage={g:coverage(ids) for g,ids in groups.items()},
                  seconds={m:round(sum(t.values()),1) for m,t in seconds.items()},
                  replay_seconds=round(sum(seconds['E3A'][i] for i in sem),1),
                  high_confidence_semantic=len(sem & high['E3A']),
                  get_raw=dict(Counter(raw['E3A'][i] for i in groups['GET'])),
                  transitions=transitions,
                  mask_changes=sorted(i for i,v in raw['E3A_masked'].items() if raw['E3A'][i]!=v),
                  semantic_scores=None)
    if review:
        truth = reviewed(root/'data/results/remote_poc/reference_review_sheet.xlsx',review,sem)
        scores = {g:{m:score(groups[g],truth,p) for m,p in methods.items()}
                  for g in ('semantic','POST','SDK','paired')}
        for m in ('E3A+V','E5+V'):
            s = scores['semantic'][m]
            s['passes_numeric_thresholds'] = bool(s['decided'] and
                2*s['decided']>=s['references'] and 5*s['correct']>=4*s['decided'])
        result['semantic_scores'] = scores
        result['review_sha256'] = hashlib.sha256(review.read_bytes()).hexdigest()
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('checkout','archive','output','--review'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    report=evaluate(args.checkout,args.archive,args.review)
    with args.output.open('x',encoding='utf8') as f:
        json.dump(report,f,indent=2,sort_keys=True)
        f.write('\n')
