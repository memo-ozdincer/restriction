"""Frozen zero-gradient Adam coasts, exhaustive preset checkpoint/horizon grid."""
import argparse,hashlib,json,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import corridor as c
import audit,timeline as t
from portable_pulse import unit
from extract import MODES,KEYS,UPDATES

HORIZONS=(0,1,5,10,20)
BANKS={'native6':(78220,64,2,1,2,6),'long18':(78221,64,2,4,6,18),
       'confirmation18':(78222,512,2,4,6,18)}

def phash(P):
    return hashlib.sha256(b''.join(P[k].tobytes() for k in KEYS)).hexdigest()
def norm(P):
    return float(np.sqrt(sum(float(np.sum(x*x,dtype=np.float64)) for x in P.values())))
def mark(P,S):
    _,don,_=t.native(P,S['donor'],18)
    rec,_,base=t.native(P,S['recipient'],18)
    n=np.linalg.norm(don,axis=1);nz=n>1e-4
    out={'cut_mean_norm':rec['18']['mean_norm'],'donor_count':int(nz.sum()),
         'root_true_prob':rec['18']['root_true']['prob'],'root_old_prob':rec['18']['root_old']['prob']}
    if nz.sum()<2:return {**out,'signature':False,'pulse5.8_separation':None}
    mean=unit(unit(don[nz]).mean(0));s=S['recipient'];rows=np.arange(len(s['x']));ps=[]
    for idx in (s['correct'],1-s['correct']):
        h0=base.copy();cut=s['cut'][rows,idx];h0[rows,cut]=np.clip(h0[rows,cut]+mean*5.8,-1,1)
        st=audit.recurrence(P,s,s['xnone'],12,h0)[-1];ps.append(audit.score(P,s,st)['prob'])
    sep=ps[0]-ps[1]
    return {**out,'signature':bool(rec['18']['mean_norm']>=3 and sep>=.5),'pulse5.8_separation':sep,'pulse_true':ps[0],'pulse_wrong':ps[1]}

def candidate(score,baseline):
    return score>=.90 or (score>=.75 and score-baseline>=.20)

def zero_step(P,m,v,clock,lr=.003):
    zeros={k:np.zeros_like(x) for k,x in P.items()}
    assert c.update(P,m,v,zeros,clock,lr)==0

def run_file(args):
    name,reference,meta=args;start=time.monotonic();f=Path(reference)/f'{name}.npz'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==meta['array_sha256']
    with np.load(f) as data:arr={k:data[k] for k in data.files}
    banks={k:(c.bank(*b[:-1]),b[-1]) for k,b in BANKS.items()}
    S={k:audit.setup(c.bank(*b)) for k,b in t.BANKS.items()}
    output=[]
    for j,cap in enumerate(meta['captures']):
        P,m,v=[{k:arr[f'{kind}_{k}'][j].copy() for k in KEYS} for kind in ('P','m','v')]
        assert phash(P)==cap['parameter_hash']
        initial={k:x.copy() for k,x in P.items()};baseline=None;prev=0;rows=[]
        for h in HORIZONS:
            for i in range(prev+1,h+1):zero_step(P,m,v,cap['update']+i,meta['config']['lr'])
            prev=h
            scores={k:c.evaluate(P,bs,ticks) for k,(bs,ticks) in banks.items() if k!='confirmation18'}
            val=scores['long18']['exact_mean_success']
            if baseline is None:baseline=val
            row={'horizon':h,'parameter_hash':phash(P),'drift_l2':norm({k:P[k]-initial[k] for k in KEYS}),
                 **scores,'screen_gain':val-baseline,'candidate':candidate(val,baseline)}
            if row['candidate']:
                row['confirmation18']=c.evaluate(P,*banks['confirmation18']);row['mark']=mark(P,S)
            rows.append(row)
        output.append({'update':cap['update'],'source_hash':cap['state_hash'],'gradient_norm':cap['gradient_norm'],'mixed':cap['mixed'],'rows':rows})
    return name,{'captures':output,'seconds':time.monotonic()-start,'source_sha256':meta['source_sha256']}

def summarize(result):
    summary={};marked=[];gains=[];candidates=0
    for mode in MODES:
        all_caps=[(name,cap) for name,r in result.items() if name.rsplit('-',1)[0]==mode for cap in r['captures']]
        if not all_caps:continue
        cols={h:[] for h in HORIZONS}
        high={h:0 for h in HORIZONS};confirmed={h:0 for h in HORIZONS};gain_count={h:0 for h in HORIZONS};gaining_seeds=set();high_seeds={h:set() for h in HORIZONS}
        for name,cap in all_caps:
            for row in cap['rows']:
                h=row['horizon'];val=row['long18']['exact_mean_success'];cols[h].append(val)
                if val>=.90:high[h]+=1;high_seeds[h].add(name)
                if h>0 and row['screen_gain']>=.20:gain_count[h]+=1;gaining_seeds.add(name)
                if not row['candidate']:continue
                candidates+=1;conf=row['confirmation18']['exact_mean_success']
                if conf>=.90:confirmed[h]+=1
                data={'name':name,'update':cap['update'],'horizon':h,'screen':val,'gain':row['screen_gain'],'confirmation':conf,'native':row['native6']['exact_mean_success'],'mark':row['mark']}
                if row['mark']['signature']:marked.append(data)
                if h>0 and row['screen_gain']>=.20:gains.append(data)
        summary[mode]={'captures':len(all_caps),'mean_scores':{h:float(np.mean(v)) for h,v in cols.items()},
                       'high_count':high,'confirmed_high_count':confirmed,'gain_count':gain_count,
                       'high_seed_counts':{h:len(v) for h,v in high_seeds.items()},'any_gain_seed_count':len(gaining_seeds)}
    return dict(summary=summary,candidates=candidates,marked=marked,gains=gains)

def main(args):
    meta=json.loads((Path(args.reference)/'metadata.json').read_text());names=list(meta)
    assert len(names)==56
    if args.only:names=[args.only];assert args.only in meta
    works=[(n,args.reference,meta[n]) for n in names];rows={}
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for n,out in pool.map(run_file,works):
            rows[n]=out;print(n,'elapsed',round(out['seconds'],2),flush=True)
    stat=summarize(rows);out={'banks':BANKS,'horizons':HORIZONS,'records':rows,**stat}
    p=Path(args.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,separators=(',',':'))+'\n')
    for m,r in stat['summary'].items():print(m,r,flush=True)
    print('candidates',stat['candidates'],'mark signatures',len(stat['marked']),'large candidate gains',len(stat['gains']),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reference',default='reference');p.add_argument('--out',required=True)
    p.add_argument('--workers',type=int,default=56);p.add_argument('--only');a=p.parse_args();main(a)
