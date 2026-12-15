"""Post hoc HTTP binding lookup in a manually selected, pinned vendor contract."""
from pathlib import Path
import hashlib
import json
import re
import sys
import urllib.request
from retrieve_local import git, ROOT, REV, normalize, query

PIN='bbe2c5bfc19fdf122aaadd0b6d66f2979a856667'
FILES={'management.proto':'f29338bd697db1c52ceb664459a24ece7a7e7baf7dbdd4b911460ee4af158699',
       'user/v2/user_service.proto':'ae9cb9c529f2e0ab603151fa1ca99c3d1e1b555ceaa1bfc0f9b77384732fec4f'}


def bindings(text):
    prefix=re.findall(r'(?m)^\s*base_path:\s*"([^"]*)"',text)
    if len(prefix)!=1:
        raise ValueError('ambiguous base path')
    rpc=None
    http=False
    for n,line in enumerate(text.splitlines(),1):
        match=re.match(r'\s*rpc\s+(\w+)\s*\(',line)
        if match:
            rpc=match[1]
            http=False
        if 'option (google.api.http)' in line:
            http=True
        if http and rpc:
            path=re.match(r'\s*(get|post|put|patch|delete):\s*"(/[^"]+)"',line)
            if path:
                yield (path[1].upper(),normalize(prefix[0].rstrip('/')+path[2])),rpc,n
                http=False
            if '};' in line:
                http=False


def targets(expr,before):
    direct=query(expr,before)
    if direct:
        return [direct]
    arg=re.search(r'\.request\((\w+),\s*\{\s*method\s*,',expr)
    if not arg:
        return []
    paths=re.findall(r"\bconst\s+"+re.escape(arg[1])+r"\s*=\s*'(/[^']+)'",before)
    methods=re.findall(r"\bconst method\s*=\s*[\w.]+\s*\?\s*'(POST|PUT)'\s*:\s*'(POST|PUT)'",before)
    if len(paths)==len(methods)==1:
        return [(verb,normalize(paths[0])) for verb in methods[0]]
    return []


def run(cache,contracts,fetch=False):
    contracts.mkdir(exist_ok=True,parents=True)
    index={}
    for path,digest in FILES.items():
        file=contracts/Path(path).name
        if fetch and not file.exists():
            url=f'https://raw.githubusercontent.com/zitadel/zitadel/{PIN}/proto/zitadel/{path}'
            with urllib.request.urlopen(url,timeout=40) as response:
                raw=response.read(1500000)
            if hashlib.sha256(raw).hexdigest()!=digest:
                raise ValueError(path)
            file.write_bytes(raw)
        raw=file.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:
            raise ValueError(path)
        for key,name,n in bindings(raw.decode()):
            link=f'https://github.com/zitadel/zitadel/blob/{PIN}/proto/zitadel/{path}#L{n}'
            index.setdefault(key,[]).append(dict(method=key[0],rpc=name,source=link))
    pins=json.loads((ROOT/'sources.json').read_text())
    results={}
    for line in git(ROOT,'show',REV+':data/results/remote_poc/ops_key.jsonl').splitlines():
        row=json.loads(line)
        if row['repo']!='takleb3rry/zitadel-mcp':
            continue
        sha=pins[row['repo']]['sha']
        source=git(cache/sha,'show',sha+':'+row['file']).splitlines()
        if source[row['line']-1].strip()!=row['code'].strip():
            raise ValueError(row['op_id'])
        keys=targets(row['call_expression'],'\n'.join(source[:row['line']-1]))
        if keys and all(len(index.get(k,[]))==1 for k in keys):
            results[row['op_id']]=[index[k][0] for k in keys]
    return results


if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2]),'--fetch' in sys.argv),indent=2,sort_keys=True))
