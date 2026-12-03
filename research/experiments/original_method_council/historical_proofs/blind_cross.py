import importlib.util,json,concurrent.futures,collections,difflib,itertools,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent; REPO=ROOT.parents[3]
from inspect_cross import INPUT,body,cuts,ident
spec=importlib.util.spec_from_file_location('local_verify',ROOT.parents[1]/'mathematical_speculation_lean_20261126/verify.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
# stage 1 uses only acceptance status of other arms, never accepted bodies
group=collections.defaultdict(dict)
c0_positive=set(); other_positive=set()
for p in sorted(INPUT.glob('*/artifacts/proofs/*.jsonl')):
    arm=p.parents[2].name.split('-')[1]
    for line in p.open():
        r=json.loads(line)
        if r['candidate_index']>=128: continue
        k=(r['theorem_name'],r['theorem_statement'],r['context'])
        if r['correct']:
            (c0_positive if arm=='c0' else other_positive).add(k)
        elif arm=='c0' and r['candidate_index']<64 and not r['timed_out'] and r['failure_class']=='lean_rejected':
            b=body(r['proof']);group[k].setdefault(b,ident(r))
panel=[]
for k in sorted((other_positive-c0_positive)&set(group)):
    d=group[k]
    choices=[]
    valid=[b for b in sorted(d) if list(cuts(b))]
    for a,b in itertools.combinations(valid,2):
        # use equal top-level tactic counts and align boundary index.
        for (pa,sa,ia,ja),(pb,sb,ib,jb) in itertools.product(cuts(a),cuts(b)):
            if (ia,ja)!=(ib,jb) or pa==pb or sa==sb: continue
            ratio=difflib.SequenceMatcher(None,a.splitlines(),b.splitlines(),autojunk=False).ratio()
            choices.append((-ratio,a,b,pa,sa,pb,sb,ia,ja))
    if not choices:continue
    ratio,a,b,pa,sa,pb,sb,i,j=min(choices)
    panel.append(dict(theorem=k[0],statement=k[1],context=k[2],sources=[d[a],d[b]],similarity=-ratio,top_level_blocks=[i,j],bodies={'a':a,'b':b,'cross':pa+'\n'+sb,'reciprocal':pb+'\n'+sa}))
    if len(panel)>=24:break
(ROOT/'blind_panel.json').write_text(json.dumps(panel,indent=2,ensure_ascii=False)+'\n')
print('frozen panel',len(panel),flush=True)
def check(k):
    i,w,kind,b=k
    return i,kind,v.verify(w['statement'],w['theorem'],b,ROOT/'blind_checks'/f'{i:02d}-{kind}')
jobs=[(i,w,k,b) for i,w in enumerate(panel) for k,b in w['bodies'].items()]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    for i,kind,result in pool.map(check,jobs):
        panel[i].setdefault('local',{})[kind]=result
        print(i,panel[i]['theorem'],kind,result['accepted'],result['reason'],flush=True)
# Only now compare positive crossed proof bodies to historical exact accepted other-arm outputs.
for p in sorted(INPUT.glob('*/artifacts/proofs/*.jsonl')):
    arm=p.parents[2].name.split('-')[1]
    if arm=='c0':continue
    for line in p.open():
        r=json.loads(line)
        if not r['correct'] or r['candidate_index']>=128:continue
        for w in panel:
            if (r['theorem_name'],r['theorem_statement'],r['context'])!=(w['theorem'],w['statement'],w['context']):continue
            for key in ('cross','reciprocal'):
                if w['local'][key]['accepted'] and body(r['proof'])==w['bodies'][key]:
                    w.setdefault('matches',{}).setdefault(key,[]).append({'arm':arm,'row':ident(r)})
(ROOT/'blind_results.json').write_text(json.dumps(panel,indent=2,ensure_ascii=False)+'\n')
