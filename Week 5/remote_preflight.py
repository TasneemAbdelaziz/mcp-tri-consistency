"""Build the fixed holdout jobs and a separate schema sensitivity check.

python remote_preflight.py /path/to/tasneem-6b5d387 output
Append --run E3A (or E5, E3A_masked) only with the frozen local llama-server.
Never scores draft labels. Run one process per output directory.
"""
import argparse
import hashlib
import json
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path
from remote_checks import read, require
from check_holdout_v2 import prepare

PIN = '6b5d3877d3c8e44933f9a0b332cf1058b7303cba'
COUNTS = dict(h09=2, h10=6, h33=1, h34=5, h35=3, h44=1, h70=1)
DESCRIBE = re.compile(r'(\.describe\(\s*")((?:[^"\\]|\\.)*)("\s*,?\s*\))')
HASHES = {
    'run_llm.py':'8776f1081a44f4b41df1f7e57793aa3008e44c1514d05f7e635527b23e4a9f2c',
    'prompt_effect_v1.txt':'f57894d87978e126072930af2422af2928280ad0ea11b38f63dadbadca792a21',
    'build_ops.py':'847612423d877af080c6da72f2d7663f1a5065ab0b50568a2a7e594fa5fc22d2',
    'validate.py':'e3db307282d32a5f65fab9f9cc94a1e33965101e2f80a91592b9ca03e8cc6975'
}


def digest(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def mask(text):
    changed, n = DESCRIBE.subn(lambda m: m[1]+'[MASKED]'+m[3], text)
    require(n == text.count('.describe('), 'Unrecognized schema text')
    marker = lambda s: [x for x in s.splitlines() if '<<< OPERATION' in x]
    require(marker(text)==marker(changed) and len(marker(text))==1, 'Changed operation')
    return changed, n


def save(path, rows):
    data = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode('utf8')
    if path.exists():
        require(data == path.read_bytes(), f'Changed inputs at {path}. Use a fresh output directory.')
    else:
        path.write_bytes(data)


def build(root, out):
    for name, expected in HASHES.items():
        require(digest((root/'scripts/remote_poc'/name).read_text(encoding='utf8'))==expected, name)
    prepare(root,out)
    import run_llm as llm
    from build_ops import verb_reference
    from validate import validate
    data=root/'data/results/remote_poc/holdout'
    keys=read(data,'ops_key_v2')
    ops=read(data,'ops_v2')
    refs=read(data,'references_semantic_holdout_DRAFT')
    base=read(out,'E3A_inputs')
    expected=json.loads(Path(__file__).with_name('v2_summary.json').read_text())['sha256']
    require(digest((out/'E3A_inputs.jsonl').read_text(encoding='utf8'))==expected, 'Unexpected sample')
    jobs={'E3A':{},'E5':{},'E3A_masked':{}}
    baseline=[]
    counts={}
    for i,row in base.items():
        op=ops[i]
        effect=verb_reference(keys[i]['call_expression']) or 'unresolved'
        baseline.append(dict(op_id=i,E1=effect))
        jobs['E3A'][i]=llm.user_text(row,False,None)
        masked,n=mask(row['context_a'])
        if n:
            counts[i]=n
            jobs['E3A_masked'][i]=llm.user_text(dict(row,context_a=masked),False,None)
        if i in refs and refs[i]['quote']:
            evidence={k:refs[i][k] for k in ('evidence_kind','quote')}
            jobs['E5'][i]=llm.user_text(op,True,evidence)
    require(counts==COUNTS and len(jobs['E5'])==22,'Unexpected arm sizes')
    save(out/'E1.jsonl',baseline)
    for method,items in jobs.items():
        save(out/(method+'_jobs.jsonl'),[dict(op_id=i,user=u,sha256=digest(u)) for i,u in items.items()])
    print('E1',dict(Counter(r['E1'] for r in baseline)))
    print('Prepared', {m:len(x) for m,x in jobs.items()})
    return llm,validate,jobs,keys,refs


def run(method,out,llm,validate,jobs,keys,refs):
    path=out/(method+'_predictions.jsonl')
    done=read(out,path.stem) if path.exists() else {}
    for i,r in done.items():
        require(i in jobs[method] and r['sha256']==digest(jobs[method][i]) and r['method']==method,'Stale output')
    if len(done)==len(jobs[method]):
        return
    with urllib.request.urlopen('http://127.0.0.1:8088/v1/models',timeout=10) as response:
        models=json.load(response)['data']
    require(len(models)==1,'Expected one local model')
    model=models[0]['id']
    require('qwen2.5-coder-7b-instruct' in model.lower() and 'q4_k_m' in model.lower(),'Check model ID')
    require(all(r['model']==model for r in done.values()),'Model changed')
    with path.open('a',encoding='utf8') as f:
        for i,user in jobs[method].items():
            if i in done:
                continue
            pred=llm.ask(user)
            if (not isinstance(pred.get('evidence'),str) or pred.get('confidence') not in ('low','medium','high')
                    or pred.get('effect') not in llm.EFFECTS):
                pred=dict(effect='unresolved',confidence='low',evidence='',invalid='schema',seconds=pred.get('seconds'))
            quote=refs[i]['quote'] if method=='E5' else ''
            row=dict(op_id=i,method=method,model=model,sha256=digest(user),raw=pred,
                     validated=validate(keys[i],pred,quote))
            f.write(json.dumps(row)+'\n')
            f.flush()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('checkout',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--run',choices=['E3A','E3A_masked','E5'])
    args=parser.parse_args()
    components=build(args.checkout.resolve(),args.output)
    if args.run:
        run(args.run,args.output,*components)
