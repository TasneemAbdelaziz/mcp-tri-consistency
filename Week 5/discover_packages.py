"""Development screen for npm transport and library candidates. No registry access."""
import json
from pathlib import PurePosixPath, Path
import re
import sys
import posixpath
from retrieve_local import REV, ROOT, git

IMPORT=re.compile(r"""(?m)^import\s+([\w$]+)(?:,\s*\{[^}]*\})?\s+from\s+['"]([^'"]+)['"]""")
NAMED=re.compile(r"""(?m)^import\s+\{([^}]+)\}\s+from\s+['"](\.[^'"]+)['"]""")
CALL=r'(?:(?:await|return)\s+)([A-Za-z_$][\w$]*)\s*(?:[.(<])'


def identify(source,expr,path,files):
    target=re.search(CALL,expr)
    if not target:
        return set()
    name=target[1]
    def imports(text):
        return {n:p for n,p in IMPORT.findall(text) if not p.startswith(('.','node:','/'))}
    packages=imports(source)
    found=set()
    if name in packages:
        found.add((packages[name],path,'direct'))
    for alias in re.findall(r'\bconst\s+'+re.escape(name)+r'\s*=\s*([\w$]+)\.create\s*\(',source):
        if alias in packages:
            found.add((packages[alias],path,'factory'))
    for symbols,relative in NAMED.findall(source):
        if name not in [s.strip() for s in symbols.split(',')]:
            continue
        candidate=posixpath.normpath(posixpath.join(posixpath.dirname(path),relative))
        choices=[candidate] if candidate in files else [re.sub(r'\.js$','',candidate)+s for s in ('.ts','.js')]
        present=[p for p in choices if p in files]
        if len(present)!=1:
            continue
        helper=present[0]
        text=files[helper]
        block=re.search(r'(?ms)^export (?:async )?function '+re.escape(name)+r'\b.*?^}',text)
        if not block:
            continue
        for symbol,pkg in imports(text).items():
            if re.search(r'\bawait\s+'+re.escape(symbol)+r'\s*[.(]',block[0]):
                found.add((pkg,helper,'one_hop'))
    return found


def resolve(files,path,pkg):
    if not re.fullmatch(r'(?:@[\w.-]+/)?[\w.-]+',pkg):
        return None
    for parent in PurePosixPath(path).parents:
        manifest=str(parent/'package.json')
        if manifest not in files:
            continue
        declared=json.loads(files[manifest]).get('dependencies',{}).get(pkg)
        lock=str(parent/'package-lock.json')
        if not declared or lock not in files or any(str(parent/x) in files for x in ('pnpm-lock.yaml','yarn.lock')):
            return None
        entries=json.loads(files[lock]).get('packages',{})
        version=entries.get('node_modules/'+pkg,{}).get('version','')
        if entries.get('',{}).get('dependencies',{}).get(pkg)!=declared or not re.fullmatch(r'\d+\.\d+\.\d+',version):
            return None
        return dict(package=pkg,version=version,lock=lock)
    return None


def discover(cache):
    pins=json.loads((ROOT/'sources.json').read_text())
    result={}
    trees={}
    for row in map(json.loads,git(ROOT,'show',REV+':data/results/remote_poc/ops_key.jsonl').splitlines()):
        i,path=row['op_id'],row['file']
        if not path.endswith(('.js','.ts')):
            continue
        sha=pins[row['repo']]['sha']
        if sha not in trees:
            trees[sha]=set(git(cache/sha,'ls-tree','-rz','--name-only',sha).split('\0'))
        tree=trees[sha]
        def source(p):
            return git(cache/sha,'show',sha+':'+p)
        text=source(path)
        if text.splitlines()[row['line']-1].strip()!=row['code'].strip():
            raise ValueError(i)
        files={}
        for _,relative in NAMED.findall(text):
            base=posixpath.normpath(posixpath.join(posixpath.dirname(path),relative))
            for p in (base,re.sub(r'\.js$','',base)+'.ts',base+'.js'):
                if p in tree:
                    files[p]=source(p)
        candidates=identify(text,row['call_expression'],path,files)
        if len(candidates)!=1:
            continue
        package,helper,kind=candidates.pop()
        for parent in PurePosixPath(helper).parents:
            for name in ('package.json','package-lock.json','pnpm-lock.yaml','yarn.lock'):
                p=str(parent/name)
                if p in tree:
                    files[p]=source(p)
        match=resolve(files,helper,package)
        if match:
            result[i]=dict(**match,repo=row['repo'],sha=sha,via=helper,kind=kind)
    return result


if __name__=='__main__':
    print(json.dumps(discover(Path(sys.argv[1])),sort_keys=True,indent=2))
