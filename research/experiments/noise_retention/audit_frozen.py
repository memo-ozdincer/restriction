"""Independent artifact and frozen optimizer diagnostic; no new training."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
import corridor as c
root=Path(__file__).resolve().parent
source=root.parent/'noise_aggressive_panel/results/noise_retention/results'
historical=root.parent/'internal_computation_panel/results/internal_compute_puzzle/results'
def array(d):return {k:np.array(v,'f') for k,v in d.items()}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def digest(P,m,v,rng):return hashlib.sha256(b''.join(a.tobytes() for z in (P,m,v) for a in z.values())+json.dumps(rng,sort_keys=True).encode()).hexdigest()
def check_eval(P,saved):
    n=saved['same']['6']['total']
    banks={'same':c.bank(90001,n,2,1,2),'longer':c.bank(90002,n,2,2,3),'long':c.bank(90003,n,2,4,6),'fresh_long':c.bank(93001,n,2,4,6),'fresh_deeper':c.bank(93002,n,3,3,4)}
    maxdiff=0; panels=0
    for k,b in banks.items():
        for t in (6,18,32):
            a=c.evaluate(P,b,t);s=saved[k][str(t)];diff=abs(a['exact_mean_success']-s['exact_mean_success']);maxdiff=max(maxdiff,diff);panels+=1
            assert a['wins']==s['wins'] and diff<1e-6,(k,t,a,s)
    return panels,maxdiff

def main():
    out={};panels=0;maxdiff=0.
    for seed in range(42,46):
        cf=source/f'checkpoint-{seed}.json';checkpoint=json.loads(cf.read_text());P,m,v=[array(checkpoint[k]) for k in ('weights','m','v')]
        oldf=historical/f'hidden_noise-{seed}.json';old=json.loads(oldf.read_text())
        assert checkpoint['step']==600 and all(np.array_equal(P[k],np.array(old['weights'][k],'f')) for k in P)
        h=digest(P,m,v,checkpoint['rng']);assert h==checkpoint['fork_hash']
        sd={'checkpoint_sha256':sha(cf),'historical_sha256':sha(oldf),'fork_hash':h,'arms':{}}
        baseline=None
        for arm in ('fixed-reset','fixed-retain','noise-reset','noise-retain'):
            f=source/f'{arm}-{seed}.json';d=json.loads(f.read_text());assert d['fork_hash']==h and d['reference_max_weight_diff']==0
            assert d['prefix_wins']==old['training_counts']['wins']
            rec=d['records'];last=rec[-1];Pfinal=array(d['weights'])
            if baseline is None:baseline=rec[0]['eval']
            assert rec[0]['eval']==baseline
            nn,diff=check_eval(Pfinal,last['eval']);panels+=nn;maxdiff=max(maxdiff,diff)
            drift=np.sqrt(sum(np.sum((Pfinal[k]-P[k])**2) for k in P))
            assert abs(float(drift)-last['parameter_drift'])<1e-6
            for a,b in zip(rec,rec[1:]):
                assert b['nonzero']>=a['nonzero'] and b['zero_moved']>=a['zero_moved']
                assert b['nonzero']+b['zero_moved']<=b['step']
            sd['arms'][arm]={'sha256':sha(f),'nonzero':last['nonzero'],'zero_moved':last['zero_moved'],'weight_drift':float(drift),'curve':[[r['step'],r['eval']['fresh_long']['32']['exact_mean_success'],r['eval']['same']['6']['exact_mean_success'],r['parameter_drift'],r['nonzero'],r['zero_moved']] for r in rec]}
        nn,diff=check_eval(P,baseline);panels+=nn;maxdiff=max(maxdiff,diff)
        # Frozen zero-new-gradient optimizer counterfactual: old moments
        # decay and move weights. This is NOT an observed training trajectory.
        W={k:z.copy() for k,z in P.items()};mm={k:z.copy() for k,z in m.items()};vv={k:z.copy() for k,z in v.items()};g={k:np.zeros_like(z) for k,z in P.items()}
        bank=c.bank(93001,baseline['same']['6']['total'],2,4,6)
        curve=[]
        for i in range(1,201):
            c.update(W,mm,vv,g,600+i,.003)
            if i in (1,5,20,50,100,200):
                a=c.evaluate(W,bank,32);drift=float(np.sqrt(sum(np.sum((W[k]-P[k])**2) for k in P)))
                curve.append([i,a['exact_mean_success'],drift])
                if i==1:
                    for arm in ('fixed-retain','noise-retain'):
                        act=sd['arms'][arm]['curve'][1]
                        if act[-2]==0:
                            assert abs(act[1]-a['exact_mean_success'])<1e-6 and abs(act[3]-drift)<1e-6
        sd['zero_gradient_counterfactual']=curve;out[str(seed)]=sd
    result={'verified_panels':panels,'max_probability_diff':maxdiff,'seeds':out}
    (root/'frozen_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print('verified',panels,'maxdiff',maxdiff)
    for s,x in out.items():print(s,x['zero_gradient_counterfactual'])
if __name__=='__main__':main()
