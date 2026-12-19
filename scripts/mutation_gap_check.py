"""Estimate how often the Python detector gap found by mutation testing occurs in real handlers.

Gap: a method called on an object of a class defined in the same module (C().m(), x = C(); x.m())
is not resolved. Counts annotated Python tools in oracle/work whose handler instantiates such a class.
Usage: python scripts/mutation_gap_check.py  ->  appends to data/results/mutation_report.md
"""
import ast, json, os, sys
from pathlib import Path
tot=hit=0; repos=set(); ex=[]
for key in os.listdir('oracle/work'):
    scan=Path(f'data/results/scan_v2/{key}.jsonl')
    if not scan.exists(): continue
    cache={}
    for l in scan.open(encoding='utf-8'):
        r=json.loads(l)
        if r['lang']!='python' or not r.get('handler'): continue
        a=r['annotations']
        if not any(a.get(h)==v for h,v in [('readOnlyHint','true'),('destructiveHint','false'),('openWorldHint','false')]): continue
        f=Path('oracle/work')/key/'src'/r['file']
        if f not in cache:
            try: cache[f]=ast.parse(f.read_text(encoding='utf-8'))
            except Exception: cache[f]=None
        t=cache[f]
        if t is None: continue
        classes={n.name for n in t.body if isinstance(n,ast.ClassDef)}
        fns=[n for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==r['handler']]
        if not fns: continue
        tot+=1
        fn=min(fns,key=lambda n:abs(n.lineno-r['handler_line']))
        local=False
        for n in ast.walk(fn):
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in classes: local=True
        if local:
            hit+=1; repos.add(key)
msg=(f"python annotated tools with handler: {tot}; handler instantiates a same-module class: {hit} ({100*hit/max(tot,1):.1f}%) in {len(repos)} repos")
print(msg)
rep = Path("data/results/mutation_report.md")
txt = rep.read_text(encoding="utf-8").split("\n## Gap prevalence")[0]
rep.write_text(txt.rstrip() + "\n\n## Gap prevalence (Python, same-module classes)\n\n" + msg + "\n", encoding="utf-8")
