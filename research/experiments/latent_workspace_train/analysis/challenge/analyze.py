import ast
from collections import Counter,defaultdict
import gzip
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from verifier import run,statements

NAMES='xyz'

def resolve(source,index,budget=None, fallback=None, final_ref=False):
    forms=statements(source)
    before=len(forms)
    var=NAMES[index]
    edges=[]
    seen=set()
    while True:
        for i in reversed(range(before)):
            line=forms[i]
            if line.targets[0].id==var:
                break
        else:
            raise ValueError(var)
        edges.append(i-3)
        if isinstance(line.value,ast.Constant):
            return line.value.value,edges[::-1]
        if budget==0 or (final_ref and i in seen):
            initial={s.targets[0].id:s.value.value for s in forms[:3]}
            return initial[var] if fallback is None else fallback,edges[::-1]
        if budget is not None:
            budget-=1
        var=line.value.id
        before=len(forms) if final_ref else i
        seen.add(i)


def capped(source,index,edges):
    # Spend each copy edge to reach its source AT THE TIME OF THE WRITE.
    # Once exhausted, a pending copy is replaced by the reached register's initial literal.
    return resolve(source,index,edges)[0]


def audit_fixture(fixture):
    lineage=defaultdict(Counter)
    controls=defaultdict(dict)
    for fam in fixture:
        i=fam['id']; n=fam['n']; q=fam['target']
        for depth in ['short','deep']:
            live=fam[depth]['live']
            for status in ['live','dead']:
                row=fam[depth][status]
                sources=row['programs']
                assert all(len(s)==3+n for s in sources)
                assert sum(a!=b for a,b in zip(*sources))==1 and sources[0][3]!=sources[1][3]
                for v,src in enumerate(sources):
                    gold,path=resolve(src,q)
                    assert row['answers'][v]==run(src)[NAMES[q]]==gold
                    assert path==row['chains'][v]
                    if status=='live':
                        assert path[0]<0 and path[1]==0 and len(path)==fam[depth]['after']+2
                    else:
                        assert 0 not in path and sum(a!=b for a,b in zip(live['programs'][v],src))==1
                    assert (row['answers'][0]!=row['answers'][1])==(status=='live')
                total=len(row['chains'][0])-1
                lineage[n,depth,status][total]+=1
                for add in (0,1,2):
                    key=(i,depth,status,add)
                    expected=[v+add for v in row['answers']]
                    src=sources
                    ctrl={}
                    ctrl['early_binding']=[fam['initial'][fam['bind'][1+v]]+add for v in (0,1)]
                    ctrl['initial_target']=[fam['initial'][q]+add]*2
                    ctrl['final_ref']=[resolve(s,q,final_ref=True)[0]+add for s in src]
                    for edges in (1,2,3,4):
                        ctrl[f'early_fallback_{edges}']=[resolve(s,q,edges, fam['initial'][fam['bind'][v+1]])[0]+add for v,s in enumerate(src)]
                        ctrl[f'bounded_{edges}']=[capped(s,q,edges)+add for s in src]
                    controls[key] = {k:[int(p==y) for p,y in zip(pred,expected)] for k,pred in ctrl.items()}
    return {str(k):v for k,v in lineage.items()},controls

def stats(records):
    classes=defaultdict(list)
    for r in records:
        if r['panel']=='new':
            classes[r['arm'],r['vis'],r['length'],r['depth'],r['status'],'native' if r['add']<2 else 'new'].append(r)
    out={}
    for k,rows in classes.items():
        out['/'.join(map(str,k))]=dict(n=len(rows),both=sum(all(r['correct']) for r in rows),
             slots=sum(sum(r['correct']) for r in rows),changed_pred=sum(r['top_id'][0]!=r['top_id'][1] for r in rows))
    return out

def main():
    fixture=json.loads((HERE/'cases.json').read_text())
    lineage,controls=audit_fixture(fixture)
    raw=json.load(gzip.open(HERE/'raw.json.gz'))
    rows=raw['rows']
    guards={}
    for arm in ('base','full','sealed'):
        for panel in ('prior_blind','new'):
            r=[z for z in rows if z['arm']==arm and z['panel']==panel and z['vis']=='blind']
            guards[f'{arm}/{panel}']=dict(pairs=len(r),pair_max=max(z['max_pair_delta'] for z in r),
                duplicates_max=max(z['max_duplicate_delta'] for z in r),pair_different=sum(z['max_pair_delta']>0 for z in r),
                greedy_different=sum(z['top_id'][0]!=z['top_id'][1] for z in r))
    fullsuites=defaultdict(dict)
    for r in rows:
        if r['panel']=='new':
            k=(r['id'],r['depth'],r['status'],r['add'])
            assert len(r['top'])==4
            fullsuites[r['arm']+'/'+r['vis']][k]=all(r['correct'])
    for f in controls[next(iter(controls))]:
        fullsuites['control/'+f]={k:all(c[f]) for k,c in controls.items()}
    matched={}
    for mode,d in fullsuites.items():
        groups=defaultdict(Counter)
        for fam in fixture:
            for depth in ('short','deep'):
                for subset,adds in [('direct',[0]),('native',[0,1]),('new',[2])]:
                    k=f"{fam['n']}/{depth}/{subset}"
                    g=groups[k];g['families']+=1
                    for s in ('live','dead'):
                        g[s]+=all(d[fam['id'],depth,s,a] for a in adds)
                    g['joint']+=all(d[fam['id'],depth,s,a] for s in ('live','dead') for a in adds)
        matched[mode]=groups
    witnesses={}
    primary=[r for r in rows if r['panel']=='new' and r['arm']=='full' and r['vis']=='full' and r['add']==0]
    for fam in fixture:
        for depth in ('short','deep'):
            subset=[r for r in primary if r['id']==fam['id'] and r['depth']==depth]
            win=all(all(r['correct']) for r in subset)
            label=f"{fam['n']}/{depth}/"+('win' if win else 'miss')
            if label not in witnesses:
                witnesses[label]=dict(family=fam,predictions=subset)
    result=dict(counts=stats(rows),lineage=lineage,blind=guards,matched=matched,witness=witnesses,
                duplicate_max=max(x['max_duplicate_delta'] for x in rows))
    (HERE/'summary.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    main()
