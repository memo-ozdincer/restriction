"""Read-only acquisition audit of the 25-update reproduction captures."""
from pathlib import Path
import argparse, json, hashlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import audit, corridor
from portable_pulse import unit

BANKS={'donor':(88121,32,2,4,6),'recipient':(88122,32,2,4,6)}
DOSES=(.5,3.,4.,5.8)

def native(P,S,ticks):
    rows=np.arange(len(S['x']));cut=S['cut'][rows,S['correct']]
    tr=audit.recurrence(P,S,S['x'],ticks)
    zero=audit.recurrence(P,S,S['xnone'],ticks)
    old=audit.recurrence(P,S,S['xold'],ticks)
    result={}
    delta=None
    for t in (12,18):
        delta=tr[t][rows,cut]-zero[t][rows,cut]
        n=np.linalg.norm(delta,axis=1)
        a=audit.score(P,S,tr[t]);b=audit.score(P,S,old[t])
        result[str(t)]={'mean_norm':float(n.mean()),'median_norm':float(np.median(n)),
            'large_mark_fraction':float((n>=4).mean()),'root_true':a,'root_old':b,
            'goal_separation':a['prob']-b['prob']}
    return result,delta,zero[18]

def probe(P,S,base,mean):
    rows=np.arange(len(S['x']));true=S['cut'][rows,S['correct']];opp=S['cut'][rows,1-S['correct']]
    rng=np.random.default_rng(88123)
    random=unit(rng.normal(size=(len(rows),len(mean))).astype('f'))
    variants={}
    for dose in DOSES:
        variants[str(dose)]={'true':(mean*dose,true),'opp':(mean*dose,opp)}
    variants['random']={'true':(random*5.8,true),'opp':(random*5.8,opp)}
    variants['zero']={'true':(mean*0,true),'opp':(mean*0,opp)}
    result={}
    for name,conditions in variants.items():
        result[name]={}
        for label,(pulse,idx) in conditions.items():
            zz=base.copy();zz[rows,idx]=np.clip(zz[rows,idx]+pulse,-1,1)
            st=audit.recurrence(P,S,S['xnone'],12,zz)[-1]
            a=audit.score(P,S,st)
            a['realized_norm']=float(np.linalg.norm(zz[rows,idx]-base[rows,idx],axis=1).mean())
            result[name][label]=a
        result[name]['separation']=result[name]['true']['prob']-result[name]['opp']['prob']
    return result

def run_file(f):
    row=json.loads(f.read_text())
    bs={k:corridor.bank(*v) for k,v in BANKS.items()}
    banks={k:audit.setup(v) for k,v in bs.items()}
    out=[]
    caps=row['captures']
    assert caps and all(b['update']>a['update'] for a,b in zip(caps,caps[1:]))
    for cap in caps:
        P={k:np.asarray(v,dtype='f') for k,v in cap['weights'].items()}
        assert hashlib.sha256(b''.join(x.tobytes() for x in P.values())).hexdigest()==cap['parameter_hash']
        d,don,_=native(P,banks['donor'],18)
        r,delta,base=native(P,banks['recipient'],18)
        n=np.linalg.norm(don,axis=1);nz=n>1e-4
        full=corridor.evaluate(P,bs['recipient'],18,seed=88124)
        x={'update':cap['update'],'archived_long18':cap['eval']['long']['exact_mean_success'],
            'archived_same6':cap['eval']['same']['exact_mean_success'],'fresh_long18':full,
            'donor':d,'recipient':r,'nonzero_donor_count':int(nz.sum()),
            'gradient_norm':cap['gradient_norm'],'mixed':cap['mixed'],'wins':cap['wins'],
            'parameter_hash':cap['parameter_hash']}
        if nz.sum()>=2:
            uu=unit(don[nz]);mean=unit(uu.mean(0));s=np.linalg.svd(uu,compute_uv=False)
            x['coherence']={'rank1_energy':float(s[0]**2/(s**2).sum()),'cos_mean':float((uu@mean).mean())}
            x['pulse']=probe(P,banks['recipient'],base,mean)
            x['mark_signature']=bool(r['18']['mean_norm']>=3 and x['pulse']['5.8']['separation']>=.5)
        else:
            x['mark_signature']=False
        out.append(x)
    return f.stem,{'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),
            'config':row['config'],'captures':out}

def main(directory,out,workers,pattern):
    files=[p for p in sorted(Path(directory).glob(pattern)) if p.name not in ('summary.json','gradient_audit.json')]
    assert files
    result={'banks':BANKS,'doses':DOSES,'runs':{}}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for name,x in pool.map(run_file,files):
            result['runs'][name]=x
            cap=x['captures'];hits=[q['update'] for q in cap if q['mark_signature']]
            print(name,len(cap),'onset',hits[0] if hits else None,'final',cap[-1]['fresh_long18']['exact_mean_success'],flush=True)
    Path(out).write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(Path(__file__).with_name('timeline.json')));p.add_argument('--workers',type=int,default=4);p.add_argument('--pattern',default='*-*.json');a=p.parse_args();main(a.directory,a.out,a.workers,a.pattern)
