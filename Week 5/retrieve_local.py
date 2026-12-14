"""Offline development retrieval. No model calls, no reference quotes, no sampled code execution."""
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REV = '6b5d3877d3c8e44933f9a0b332cf1058b7303cba'
METHOD = r'GET|POST|PUT|PATCH|DELETE'
DOC = re.compile(r'\b('+METHOD+r')\s+(/[^\s`"\'?#|)\]]+)')
SQL = re.compile(r'(?im)^\s*create\s+(?:or\s+replace\s+)?function\s+(?:public\.)?(\w+)\s*\(')


def normalize(route):
    path = re.sub(r'\$?\{[^{}]+\}|(?<=/):\w+', '{}', route.split('?')[0])
    return path.rstrip('/') or '/'


def query(expression, source):
    rpc = re.search(r"""\.rpc\(\s*['"](\w+)['"]""",expression)
    if rpc:
        return ('RPC',rpc[1].lower())
    # Restrict method lookup to the current call, before any subsequent statement.
    text = expression.split(';',1)[0]
    methods = re.findall(r"""(?:\.(GET|POST|PUT|PATCH|DELETE)\s*\(|['"](GET|POST|PUT|PATCH|DELETE)['"])""",text,re.I)
    verbs = {(a or b).upper() for a,b in methods}
    paths = re.findall(r"""(?:`(/[^`]+)`|"(/[^"]+)"|'(/[^']+)')""",text)
    if len(verbs)!=1 or len(paths)!=1:
        return None
    route = ''.join(paths[0])
    if re.search(r'\$?\{[^{}]*/[^{}]*\}', route) or re.search(r'\+\s*[a-zA-Z_]',text):
        return None
    if re.search(r'\b\w+\.call\(',text):
        prefixes = set(re.findall(r'base_url\}(/[^{}" ]+)\{path\}',source))
        if len(prefixes)!=1:
            return None
        route = prefixes.pop()+route
    return (verbs.pop(),normalize(route))


def index_file(path,text):
    if path.lower().endswith('.json'):
        try:
            doc=json.loads(text)
        except ValueError:
            return
        if not isinstance(doc,dict) or 'openapi' not in doc:
            return
        for route,verbs in doc.get('paths',{}).items():
            for verb,spec in verbs.items():
                if re.fullmatch(METHOD,verb.upper()) and isinstance(spec,dict):
                    excerpt=' '.join(str(spec.get(k) or '') for k in ('summary','description')).strip()
                    if excerpt:
                        yield (verb.upper(),normalize(route)),'contract',verb.upper()+' '+route,excerpt
    elif path.lower().endswith('.md'):
        for n,line in enumerate(text.splitlines(),1):
            for m in DOC.finditer(line):
                yield (m[1],normalize(m[2].rstrip('.,'))),'documentation',n,line.strip()
    elif path.lower().endswith('.sql'):
        for m in SQL.finditer(text):
            end=re.search(r'(?ims)\bas\s+(\$\w*\$).*?\1\s*;',text[m.end():])
            if not end or SQL.search(text,m.end(),m.end()+end.end()):
                continue
            start=m.start()+len(m[0])-len(m[0].lstrip())
            yield ('RPC',m[1].lower()),'sql_definition',text.count('\n',0,start)+1,text[start:m.end()+end.end()]


def git(folder,*args):
    return subprocess.check_output(['git','-C',str(folder),*args]).decode('utf8')


def run(cache):
    pins=json.loads((ROOT/'sources.json').read_text(encoding='utf8'))
    groups=defaultdict(list)
    for line in git(ROOT,'show',REV+':data/results/remote_poc/ops_key.jsonl').splitlines():
        row=json.loads(line)
        groups[row['repo']].append({k:row[k] for k in ('op_id','file','line','code','call_expression')})
    results={}
    for repo,rows in sorted(groups.items()):
        sha=pins[repo]['sha']
        folder=cache/sha
        if git(folder,'rev-parse','HEAD').strip()!=sha:
            raise ValueError(repo)
        lookup=defaultdict(list)
        for path in git(folder,'ls-tree','-rz','--name-only',sha).split('\0'):
            if not re.search(r'(?i)(?:\.md|\.sql|(?:openapi|swagger)[^/]*\.json)$',path):
                continue
            for key,kind,where,excerpt in index_file(path,git(folder,'show',sha+':'+path)):
                lookup[key].append(dict(kind=kind,path=path,location=where,
                    sha256=hashlib.sha256(excerpt.encode()).hexdigest(),excerpt=excerpt))
        for row in rows:
            source=git(folder,'show',sha+':'+row['file'])
            i=row['op_id']
            if i in results or source.splitlines()[row['line']-1].strip()!=row['code'].strip():
                raise ValueError(i)
            q=query(row['call_expression'],source)
            hits=lookup.get(q,[])
            results[i]=dict(repo=repo,sha=sha,query=q,candidates=hits,
                            status='candidate' if hits else 'no_match' if q else 'no_query')
    if len(results)!=43 or len(groups)!=13:
        raise ValueError('Development sample changed')
    return results


def summary(results):
    return dict(total=len(results),
                repos=len({r['repo'] for r in results.values()}),
                samples={label:dict(Counter(r['status'] for i,r in results.items() if i.startswith(prefix)))
                         for label,prefix in [('original','c'),('controls','g')]},
                status=dict(Counter(r['status'] for r in results.values())),
                matches={i:dict(repo=r['repo'],sha=r['sha'],query=list(r['query']),
                           candidates=[{k:v for k,v in h.items() if k!='excerpt'} for h in r['candidates']])
                         for i,r in results.items() if r['candidates']})


if __name__=='__main__':
    results=run(Path(sys.argv[1]))
    print(json.dumps(results if '--excerpts' in sys.argv else summary(results),sort_keys=True,indent=2))
