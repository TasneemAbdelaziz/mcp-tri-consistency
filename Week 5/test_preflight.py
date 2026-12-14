"""Offline smoke tests. Stub responses never leave a temporary directory."""
import io
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from remote_preflight import build, run, read, require, mask

with tempfile.TemporaryDirectory() as tmp:
    out=Path(tmp)
    args=build(Path(sys.argv[1]).resolve(),out)
    llm,validate,jobs,key,refs=args
    require(len(jobs['E3A'])==57 and 'h21' not in jobs['E3A'],'IDs')
    require(set(jobs['E5'])==set(refs)-{'h05','h45'},'quotes')
    for i,txt in jobs['E3A_masked'].items():
        require(mask(jobs['E3A'][i])[0]==txt,'paired')
    require(all(refs[i]['quote'] in u for i,u in jobs['E5'].items()),'E5 text')
    def server(*args,**kwargs):
        return io.BytesIO(b'{"data":[{"id":"TEST-Qwen2.5-Coder-7B-Instruct-Q4_K_M"}]}')
    with patch('urllib.request.urlopen',server),patch.object(llm,'ask',return_value={'effect':'bad'}) as ask:
        for method in jobs:
            run(method,out,*args)
            run(method,out,*args)
            rows=read(out,method+'_predictions')
            require(set(rows)==set(jobs[method]),'missing outputs')
            require(all(r['raw']['effect']=='unresolved' for r in rows.values()),'invalid output')
        require(ask.call_count==86,'duplicate requests')
        jobs['E3A']['h00']+='changed'
        try:
            run('E3A',out,*args)
        except ValueError as err:
            require(str(err)=='Stale output','wrong failure')
        else:
            raise RuntimeError('resume accepted a changed prompt')
print('Offline checks passed. No actual model calls.')
