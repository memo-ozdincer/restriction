"""Native-only latent dynamics selectors, followed by fixed supervised diagnostic."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,json,copy
import numpy as np
import corridor as c
import run

ROOT=Path(__file__).resolve().parent
FEATURES=('native6','robust','robust-coast5','coast5_l2','goaloff','selectivity','nuisance',
          'residual','swap_sensitivity','target_norm','wrong_norm','signal_nuisance')
INTRINSIC=('goaloff','selectivity','nuisance')

def native_alt(bank):
    x=bank.x.copy()
    # For each verified path junction create a reachable alternative goal.
    for i,b in enumerate(bank.boards):
        pos=b.root
        for j in range(b.depth):
            idx=bank.success_idx[i,j];a=bank.success_act[i,j]
            other=b.options[pos][1-a][-1]
            while other not in b.leaves:other=b.options[other][0][-1]
            x[idx,:,1]=0;x[idx,other,1]=1
            pos=b.options[pos][a][-1]
    return x

def recurrence(P,bank,x,n,initial=None,times=()):
    h=np.zeros((*bank.x.shape[:2],len(P['out'])),'f') if initial is None else initial
    b=x@P['obs']+P['bias'];out={}
    for t in range(1,n+1):
        h=np.tanh(h@P['self']+c.gather(h,bank.nb,bank.mask)@P['near']+b)*bank.valid
        if t in times:out[t]=h
    return out

def pr(P,bank,h):
    logits=h[bank.rows[:,None],bank.cand]@P['out']
    logits-=logits.max(1,keepdims=True);p=np.exp(logits);p/=p.sum(1,keepdims=True)
    return p
def full(P,bank,h):
    p=pr(P,bank,h);r=np.prod(p[bank.route_idx,bank.route_act].astype(np.float64),axis=-1)
    return (r*bank.route_rewards).sum(1)
def cond(P,bank,h):return pr(P,bank,h)[bank.success_idx,bank.success_act]

def features(P,bank,alt,eps):
    none=bank.x.copy();none[:,:,1]=0
    tr=recurrence(P,bank,bank.x,32,times=(6,12,18,31,32))
    no=recurrence(P,bank,none,18,times=(18,))
    ta=recurrence(P,bank,alt,18,times=(6,18))
    off=recurrence(P,bank,none,26,tr[6],(6,12,26))
    # Matched full-state isotropic perturbation of native six-tick latent state.
    d=np.linalg.norm((tr[6]-ta[6]).reshape(len(bank.rows),-1),axis=1)
    e=np.linalg.norm(eps.reshape(len(bank.rows),-1),axis=1)
    pert=np.clip(tr[6]+eps*(d/np.maximum(e,1e-9))[:,None,None],-1,1)*bank.valid
    npulse=recurrence(P,bank,bank.x,26,pert,(6,12,26))
    cp=bank.cand[bank.success_idx,bank.success_act];wp=bank.cand[bank.success_idx,1-bank.success_act]
    delta=tr[18]-no[18];dt=delta[bank.success_idx,cp];dw=delta[bank.success_idx,wp]
    u=P['out']/max(np.linalg.norm(P['out']),1e-9)
    tnorm=np.linalg.norm(dt,axis=-1);wnorm=np.linalg.norm(dw,axis=-1)
    ndiff=np.linalg.norm((tr[32]-npulse[26])[bank.success_idx,cp],axis=-1)
    sig=float((tnorm+wnorm).mean())/2
    return dict(goaloff=float(np.stack([full(P,bank,off[t]) for t in (6,12,26)]).min(0).mean()),
                nuisance=float(np.stack([full(P,bank,npulse[t]) for t in (6,12,26)]).min(0).mean()),
                selectivity=float(((dt-dw)@u).min(1).mean()),
                residual=float(np.linalg.norm(tr[32]-tr[31])/np.sqrt(np.sum(bank.valid)*len(u))),
                swap_sensitivity=float((cond(P,bank,tr[18])-cond(P,bank,ta[18])).mean()),
                target_norm=float(tnorm.mean()),wrong_norm=float(wnorm.mean()),
                signal_nuisance=float(sig/(float(ndiff.mean())+.01)),
                pulse_actual_norm=float(np.linalg.norm((pert-tr[6]).reshape(len(bank.rows),-1),axis=1).mean()))

def pick(rows,k):
    allowed=[i for i,r in enumerate(rows) if r['native6']>=.95]
    if not allowed:return max(range(len(rows)),key=lambda i:(rows[i]['native6'],-i))
    return max(allowed,key=lambda i:(rows[i][k],-i))
def one(item):
    f,old=item;assert run.filehash(f)==old['source_sha256']
    record=json.loads(f.read_text());bank=run.Bank(run.NATIVE);alt=native_alt(bank)
    eps=np.random.default_rng(192002).standard_normal((*bank.x.shape[:2],12)).astype('f')*bank.valid
    rows=[]
    for cap,s in zip(record['captures'],old['captures']):
        P=run.weights(cap);assert run.parameter_hash(P)==s['parameter_hash']
        r={**s,**features(P,bank,alt,eps)}
        rows.append(r)
    # True 32 + none18 + alternate18 + continuation26 ×2 = 120 ticks.
    choices={k:pick(rows,k) for k in INTRINSIC}
    return f.stem,dict(mode=old['mode'],seed=old['seed'],offset=old['offset'],source_sha256=old['source_sha256'],
                       captures=rows,choices=choices,forward_padded_node_ticks=120*bank.padded_nodes*len(rows),
                       forward_valid_node_ticks=120*bank.valid_nodes*len(rows))
def select(a):
    old=json.loads((ROOT/'selection.json').read_text());assert run.filehash(ROOT/'selection.json')==(ROOT/'selection.sha256').read_text().strip()
    items=[(Path(a.source)/(name+'.json'),r) for name,r in old['runs'].items()]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:rr=dict(pool.map(one,items))
    result={'features':FEATURES,'rules':INTRINSIC,'runs':rr}
    path=ROOT/'latent_selection.json';path.write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'latent_selection.sha256').write_text(run.filehash(path)+'\n')
    print('Frozen latent selection',len(rr),run.filehash(path),flush=True)
def evaluate(a):
    path=ROOT/'latent_selection.json';assert run.filehash(path)==(ROOT/'latent_selection.sha256').read_text().strip()
    rr=json.loads(path.read_text())['runs'];ood=json.loads((ROOT/'results.json').read_text())['runs']
    X=[];Y=[]
    for name,r in rr.items():
        if r['offset']==0 and r['seed']<=45:
            X.extend([[cap[k] for k in FEATURES] for cap in r['captures']]);Y.extend(ood[name]['all_long18'])
    X=np.array(X);Y=np.array(Y);mean=X.mean(0);sd=np.maximum(X.std(0),1e-8)
    z=(X-mean)/sd;alpha=1.
    coef=np.linalg.solve(z.T@z+alpha*np.eye(len(FEATURES)),z.T@(Y-Y.mean()))
    result={'fit':{'features':FEATURES,'alpha':alpha,'means':mean.tolist(),'scales':sd.tolist(),'coefficients':coef.tolist(),
                   'intercept_centered':float(Y.mean()),'development_n':len(X)},'runs':{}}
    for name,r in rr.items():
        rows=r['captures'];choices=dict(r['choices'])
        zz=(np.array([[cap[k] for k in FEATURES] for cap in rows])-mean)/sd
        predicted=zz@coef+Y.mean()
        rr2=[{**cap,'predicted':float(v)} for cap,v in zip(rows,predicted)]
        choices['supervised-ridge']=pick(rr2,'predicted')
        result['runs'][name]=dict(seed=r['seed'],offset=r['offset'],mode=r['mode'],oracle=ood[name]['oracle_peak'],
                                  predictions=predicted.tolist(),rules={k:dict(update=rows[i]['update'],index=i,
                                     long18=ood[name]['all_long18'][i],score=rr2[i][k if k!='supervised-ridge' else 'predicted'])
                                      for k,i in choices.items()})
    summary={}
    for label,rs in {'development':[r for r in result['runs'].values() if r['seed']<=45 and not r['offset']],
                     'confirmation':[r for r in result['runs'].values() if r['seed']>=46 and not r['offset']],
                     'offsets':[r for r in result['runs'].values() if r['offset']]}.items():
        summary[label]={}
        for k in (*INTRINSIC,'supervised-ridge'):
            vals=[r['rules'][k]['long18'] for r in rs]
            summary[label][k]=dict(mean=float(np.mean(vals)),high90=sum(v>=.9 for v in vals),oracle_high90=sum(r['oracle']>=.9 for r in rs))
    result['summary']=summary
    (ROOT/'latent_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('select','evaluate'));p.add_argument('--source',default=str(run.SOURCE));p.add_argument('--workers',type=int,default=8)
    a=p.parse_args();(select if a.phase=='select' else evaluate)(a)
