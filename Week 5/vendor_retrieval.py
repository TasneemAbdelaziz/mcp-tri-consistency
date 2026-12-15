"""Exploratory adapters for supplied development calls. No samples are executed."""
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path
import yaml
from retrieve_local import ROOT, REV, git, run

PINS = json.loads((ROOT/'vendor_pins.json').read_text())
SDK = '@supabase/supabase-js'
REST = '@supabase/postgrest-js'


def verify(blob, expected):
    if hashlib.sha256(blob).hexdigest()!=expected:
        raise ValueError('Vendor file hash mismatch')
    return blob.decode('utf8')


def load_vendor(cache, fetch=False):
    data={}
    for version,entry in PINS.items():
        data[version]={}
        for path,checksum in entry['files'].items():
            dest=cache/entry['revision']/path
            if fetch and not dest.exists():
                url=f"https://raw.githubusercontent.com/{entry['repo']}/{entry['revision']}/{path}"
                with urllib.request.urlopen(url,timeout=45) as response:
                    blob=response.read(1000000)
                verify(blob,checksum)
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(blob)
            data[version][path]=verify(dest.read_bytes(),checksum)
    return data


def lock_versions(files, package):
    # Root npm and pnpm layouts only. Reject multiple lockfiles or conflicting versions.
    locks=set(files) & {'package-lock.json','pnpm-lock.yaml'}
    if len(locks)!=1:
        return None
    lock=locks.pop()
    if lock=='package-lock.json':
        packages=json.loads(files[lock])['packages']
        if package not in packages[''].get('dependencies',{}):
            return None
        entry=packages['node_modules/'+package]
        version=entry['version']
        if package==SDK:
            downstream=packages.get('node_modules/'+SDK+'/node_modules/'+REST,
                                    packages.get('node_modules/'+REST,{}))
            if downstream.get('version')!=version or entry['dependencies'][REST]!=version:
                return None
    else:
        doc=yaml.safe_load(files[lock])
        deps=doc['importers']['.']['dependencies']
        version=deps[package]['version']
        if package==SDK:
            if doc['snapshots'][SDK+'@'+version]['dependencies'][REST]!=version:
                return None
            if REST+'@'+version not in doc['snapshots']:
                return None
            if '('+SDK+'@'+version+')' not in deps['@supabase/ssr']['version']:
                return None
    return (lock,version) if re.fullmatch(r'\d+\.\d+\.\d+',version) else None


def binding(files,path,line):
    lines=files[path].splitlines()
    marked=lines[line-1].strip()
    prior='\n'.join(lines[:line-1])
    call=' '.join(x.strip() for x in lines[max(0,line-3):line])
    parent=Path(path).parent
    if 'client.run("UpdateItem",' in marked:
        helper=(parent/'ews-client.ts').as_posix()
        body=files.get(helper,'')
        if ('from "./ews-client.js"' in prior and 'const client = makeEwsClient(' in prior
            and 'import EWS from "node-ews"' in body and 'new (EWS as any)' in body
            and 'return ews.run(operation, args,' in body and 'function makeEwsClient(' in body):
            return 'node-ews','UpdateItem',[helper]
    if re.search(r"await ctx\.db\s*\.from\('[^']+'\)\s*\.delete\(\)$",call):
        helper=(parent.parent/'context.ts').as_posix()
        body=files.get(helper,'')
        if ("from '../context'" in prior and 'const ctx = await loadContext()' in prior
            and 'loadContext(): Promise<McpContext>' in body and 'db: SupabaseClient' in body
            and "import type { SupabaseClient } from '@supabase/supabase-js'" in body):
            return SDK,'delete',[helper]
    m=re.search(r'await \(supabase as any\)\s*(?:\.from\("[^"]+"\)\s*)?\.(delete|rpc|upsert)\(',call)
    if m and '.'+m[1]+'(' in marked:
        helpers=['shared/supabase/server.ts','shared/supabase/request-client.ts']
        server,request=[files.get(p,'') for p in helpers]
        if ('import { createSupabaseServerClient } from "@/shared/supabase/server"' in prior
            and 'const supabase = await createSupabaseServerClient()' in prior
            and 'createSupabaseServerClient = cache(' in server and 'return createServerClient<' in server
            and 'from "@supabase/ssr"' in server and 'return requestClient' in server
            and 'from "@supabase/supabase-js"' in request and 'RequestSupabaseClient = SupabaseClient<' in request
            and json.loads(files['tsconfig.json'])['compilerOptions']['paths']['@/*']==['./*']):
            return SDK,m[1],helpers


def links(data,version,operation):
    pin=PINS[version]
    def locate(path,phrase,after=0):
        lines=data[version][path].splitlines()
        hits=[n for n,s in enumerate(lines,1) if n>after and phrase in s]
        if len(hits)!=1:
            raise ValueError((path,phrase,hits))
        n=hits[0]
        return n,f"https://github.com/{pin['repo']}/blob/{pin['revision']}/{path}#L{n}"
    if operation=='UpdateItem':
        return [locate('docs/web-service-reference/updateitem-operation.md','The **UpdateItem** operation is used to modify')[1]]
    client='packages/core/supabase-js/src/SupabaseClient.ts'
    rest='packages/core/postgrest-js/src/PostgrestClient.ts'
    builder='packages/core/postgrest-js/src/PostgrestQueryBuilder.ts'
    if operation=='rpc':
        return [locate(client,'return this.rest.rpc(')[1],locate(rest,'/rpc/${fn}')[1]]
    chain=[locate(client,'return this.rest.from(')[1],locate(rest,'return new PostgrestQueryBuilder(')[1]]
    n,url=locate(builder,'  delete({' if operation=='delete' else '  upsert<Row')
    chain.append(url)
    phrase="const method = 'DELETE'" if operation=='delete' else "const method = 'POST'"
    chain.append(locate(builder,phrase,n)[1])
    if operation=='upsert':
        chain.append(locate(builder,'resolution=',n)[1])
    return chain


def main(cache,vendor,fetch=False):
    data=load_vendor(vendor,fetch)
    local=run(cache)
    matched={}
    trees={}
    versions={}
    for line in git(ROOT,'show',REV+':data/results/remote_poc/ops_key.jsonl').splitlines():
        row=json.loads(line)
        i,path,n=row['op_id'],row['file'],row['line']
        sha=local[i]['sha']
        folder=cache/sha
        if not path.endswith(('.ts','.js')):
            continue
        if sha not in trees:
            trees[sha]=set(git(folder,'ls-tree','-rz','--name-only',sha).split('\0'))
        tree=trees[sha]
        parent=Path(path).parent
        needed={path,'tsconfig.json','shared/supabase/server.ts','shared/supabase/request-client.ts',
                (parent/'ews-client.ts').as_posix(),(parent.parent/'context.ts').as_posix()}
        files={p:git(folder,'show',sha+':'+p) for p in needed & tree}
        match=binding(files,path,n)
        if not match:
            continue
        pkg,op,helpers=match
        if (sha,pkg) not in versions:
            for p in tree & {'package-lock.json','pnpm-lock.yaml'}:
                files[p]=git(folder,'show',sha+':'+p)
            versions[sha,pkg]=lock_versions(files,pkg)
        lock=versions[sha,pkg]
        if not lock:
            continue
        lockfile,v=lock
        key='exchange' if pkg=='node-ews' else v
        if key not in data:
            continue
        matched[i]=dict(package=pkg,version=v,operation=op,helpers=helpers,lock=lockfile,
                        caller=f"https://github.com/{row['repo']}/blob/{sha}/{path}#L{n}",
                        kind='service_documentation' if key=='exchange' else 'sdk_source',
                        evidence=links(data,key,op))
    old={i for i,r in local.items() if r['candidates']}
    combined=old|set(matched)
    return dict(operations=len(local),local=len(old),matches=matched,added=sorted(combined-old),
                overlap=sorted(old & matched.keys()),combined=len(combined),
                original_cases=sorted({i.split('_')[0] for i in combined if i.startswith('c')}))


if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2]),'--fetch' in sys.argv),indent=2,sort_keys=True))
