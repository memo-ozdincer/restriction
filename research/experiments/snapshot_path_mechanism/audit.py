"""Evaluation-only causal interventions on historical corridor RNN checkpoints."""
import argparse, hashlib, json, sys
from pathlib import Path
from collections import deque
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'internal_snapshot_exposure'))
import corridor

MODES=('fixed','independent','same','same-switch')
SEEDS=(42,43,44,45)
BANKS={'depth2':(88101,128,2,4,6),'depth3':(88102,128,3,4,6)}
TICKS=(6,12,18,24,32)
PRE=(6,12,18)
PULSE=(12,18)
AFTER=(1,3,6,12,18)


def distance(b,node):
    d={node:0};q=deque([node])
    while q:
        i=q.popleft()
        for j in b.adj[i]:
            if j not in d:
                d[j]=d[i]+1;q.append(j)
    return d


def component(b,start,blocked):
    seen={blocked};q=deque([start])
    while q:
        i=q.popleft()
        if i in seen:continue
        seen.add(i);q.extend(b.adj[i])
    return seen-{blocked}


def setup(bs):
    nb,mask,x=corridor.pack(bs)
    rows=np.arange(len(bs))
    root=np.asarray([b.root for b in bs]);x[rows,root,2]=1
    cand=np.asarray([[p[0] for p in b.options[b.root]] for b in bs])
    correct=np.asarray([corridor.true_next(b,b.root) for b in bs])
    cut=np.asarray([[p[2] for p in b.options[b.root]] for b in bs])
    xold=x.copy();xnone=x.copy();xnone[:,:,1]=0
    side_masks={}
    for k in (4,8,'full'):
        side_masks[k]={name:np.zeros(x.shape[:2],bool) for name in ('old','true','root')}
    targets=[]
    rng=np.random.default_rng(88103)
    for i,b in enumerate(bs):
        t=int(correct[i]);w=1-t
        ctrue=component(b,int(cand[i,t]),b.root)
        cold=component(b,int(cand[i,w]),b.root)
        assert b.target in ctrue and b.target not in cold
        assert len(ctrue)+len(cold)+1==len(b.adj)
        assert b.target not in component(b,b.root,int(cut[i,t]))
        assert b.target in component(b,b.root,int(cut[i,w]))
        old=int(rng.choice([l for l in b.leaves if l in cold]))
        xold[i,b.target,1]=0;xold[i,old,1]=1;targets.append(old)
        dr=distance(b,b.root)
        for k in (4,8,'full'):
            ko=min(len(cold),len(ctrue)) if k=='full' else min(k,len(cold),len(ctrue))
            for name,cs in [('old',cold),('true',ctrue),('root',set(dr))]:
                count=len(cs) if k=='full' and name=='old' else ko
                inds=sorted(cs,key=lambda j:(dr[j],j))[:count]
                side_masks[k][name][i,inds]=True
    return dict(nb=nb,mask=mask,x=x,xold=xold,xnone=xnone,root=root,cand=cand,correct=correct,cut=cut,
                side_masks=side_masks,old_targets=targets)


def recurrence(P,S,X,ticks,h0=None,ref=None,clamp=None):
    valid=X[:,:,0,None];h=np.zeros((*X.shape[:2],len(P['out'])),dtype='f') if h0 is None else h0.copy()
    bx=X@P['obs']+P['bias'];states=[h.copy()]
    rows=np.arange(len(X))
    for i in range(ticks):
        h=np.tanh(h@P['self']+corridor.gather(h,S['nb'],S['mask'])@P['near']+bx)*valid
        if clamp is not None:h[rows,clamp]=ref[i+1][rows,clamp]
        states.append(h)
    return states


def score(P,S,h):
    rows=np.arange(len(h)); logits=h[rows[:,None],S['cand']]@P['out']
    margin=logits[rows,S['correct']]-logits[rows,1-S['correct']]
    p=1/(1+np.exp(-np.clip(margin,-80,80)))
    return dict(prob=float(p.mean()),margin=float(margin.mean()),strict_correct=float((margin>1e-7).mean()),ties=float((np.abs(margin)<=1e-7).mean()))


def snapshot(P, S):
    rows=np.arange(len(S['x'])); tb=S['cut'][rows,S['correct']]; ob=S['cut'][rows,1-S['correct']]
    tr=recurrence(P,S,S['x'],max(TICKS)); none=recurrence(P,S,S['xnone'],max(TICKS)); old=recurrence(P,S,S['xold'],max(TICKS))
    cutcorr=recurrence(P,S,S['x'],max(TICKS),ref=none,clamp=tb)
    cutwrong=recurrence(P,S,S['x'],max(TICKS),ref=none,clamp=ob)
    # Tree separation forces cut-correct candidate states to exactly equal no-goal trajectory.
    sepmax=max(float(np.max(np.abs(cutcorr[t][rows[:,None],S['cand']]-none[t][rows[:,None],S['cand']]))) for t in TICKS)
    assert sepmax<1e-6,sepmax
    cut_result={k:{str(t):score(P,S,h[t]) for t in TICKS} for k,h in [('normal',tr),('none',none),('correct_cut',cutcorr),('opposite_cut',cutwrong)]}
    cut_result['separator_maxdiff']=sepmax

    pulses={};rng=np.random.default_rng(88104)
    for t in PULSE:
        delta=tr[t][rows,tb]-none[t][rows,tb]
        norms=np.linalg.norm(delta,axis=1)
        v=rng.normal(size=delta.shape).astype('f')
        v*=norms[:,None]/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-20)
        pulse_result={}
        for name,loc,z in [('target_delta',tb,delta),('opposite_delta',ob,delta),('norm_noise',tb,v),('no_pulse',tb,np.zeros_like(delta))]:
            h=none[t].copy();h[rows,loc]+=z
            dist=recurrence(P,S,S['xnone'],max(AFTER),h)
            pulse_result[name]={str(s):score(P,S,dist[s]) for s in AFTER}
        pulse_result['delta_norm']=float(norms.mean());pulses[str(t)]=pulse_result

    stale={}
    for t in PRE:
        init={'stale':old[t],'no_goal':none[t],'zero':None}
        for k,masks in S['side_masks'].items():
            names=('old',) if k=='full' else ('old','true','root')
            for name in names:
                z=old[t].copy();mask=masks[name];z[mask]=none[t][mask]
                init[f'{name}_{k}']=z
        results={}
        energy=float(np.mean(np.linalg.norm(old[t]-none[t],axis=(1,2))))
        for name,h in init.items():
            dist=recurrence(P,S,S['x'],18,h)
            results[name]={str(s):score(P,S,dist[s]) for s in (6,12,18)}
            if h is not None:results[name]['retained_stale_norm']=float(np.mean(np.linalg.norm(h-none[t],axis=(1,2))))
        results['original_stale_norm']=energy;stale[str(t)]=results
    # Exact native replay equivalence on all target-on roots, then independent route check.
    pr,_,_,_,_=corridor.forward(P,S['nb'],S['mask'],S['x'],S['root'],S['cand'],np.full(len(S['root']),18),18,np.random.default_rng(0),cache=False)
    original=float(pr[rows,S['correct']].mean())
    assert abs(original-cut_result['normal']['18']['prob'])<1e-6
    return {'cuts':cut_result,'pulses':pulses,'stale':stale}


def main(directory,out):
    inputs={key:setup(corridor.bank(*spec)) for key,spec in BANKS.items()}
    results={'banks':BANKS,'rng':{'old_target':88103,'norm_noise':88104},'source':{},'results':{}}
    for mode in MODES:
        for seed in SEEDS:
            key=f'{mode}-{seed}';p=Path(directory)/f'{key}.json'
            raw=p.read_bytes();P={k:np.array(v,dtype='f') for k,v in json.loads(raw)['weights'].items()}
            results['source'][key]=hashlib.sha256(raw).hexdigest()
            results['results'][key]={k:snapshot(P,S) for k,S in inputs.items()}
            print(key, 'depth2 normal/cut', [round(results['results'][key]['depth2']['cuts'][n]['18']['prob'],3) for n in ('normal','none','correct_cut','opposite_cut')],flush=True)
    Path(out).write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(HERE/'results.json'))
    a=p.parse_args();main(a.directory,a.out)
