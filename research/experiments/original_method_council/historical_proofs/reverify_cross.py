"""Frozen, local CLI splice checker, under pre-existing smaller mathlib subset."""
import importlib.util,itertools,json, concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[3]
spec=importlib.util.spec_from_file_location('local_verify',ROOT.parents[1]/'mathematical_speculation_lean_20261126/verify.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
src=json.loads((ROOT/'results.json').read_text())
# at most one witness per theorem, all sorted by absence and size (deterministic).
seen=set(); panel=[]
for w in sorted(src['witnesses'],key=lambda w:(not w['unsolved128'],not w['absent128'],-min(w['top_level_blocks']),w['theorem'],w['arm'],w['accepted'])):
    if w['theorem'] not in seen:
        seen.add(w['theorem']);panel.append(w)
    if len(panel)>=12:break
def check(k):
    i,w,kind,b=k
    return i,kind,v.verify(w['statement'],w['theorem'],b,ROOT/'local_checks'/f'{i:02d}-{kind}')
jobs=[]
for i,w in enumerate(panel):
    p,s=w['pre'],w['suf']; a,b=w['prefix_source'],w['suffix_source']
    choices={'a':a,'b':b,'cross':w['accepted'],'reciprocal':b[:-len(s)].rstrip('\n')+'\n'+a[len(p):].lstrip('\n')}
    jobs.extend((i,w,key,val) for key,val in choices.items())
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for i,kind,result in pool.map(check,jobs):
        panel[i].setdefault('local',{})[kind]=result
        print(i,kind,result['accepted'],result['reason'],flush=True)
(ROOT/'local_results.json').write_text(json.dumps(panel,indent=2,ensure_ascii=False)+'\n')
