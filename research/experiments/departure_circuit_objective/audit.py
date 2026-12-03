import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

out=Path(__file__).resolve().parent
source=out.parent/'alphacnot_deep_20261203/looped_access/artifacts/ck1600_audit.npz'
z=np.load(source)
states,d,T=z['states'],z['d'],z['T']
logits=z['logits'][3].astype(float)
p=np.exp(logits-logits.max(axis=1,keepdims=True))
p/=p.sum(axis=1,keepdims=True)
index={int(s):i for i,s in enumerate(states)}
roots=np.array([index[int(s)] for s in z['holdout']])
F=[(d==0).astype(float)]
for t in range(1,19):
    f=(p*F[-1][T]).sum(axis=1)
    f[d==0]=1.
    F.append(f)
F=np.asarray(F)
assert np.allclose(F[d,np.arange(len(d))],z['vs'][3,:,0],atol=1e-7)
moves=list(itertools.permutations(range(4),2))
for a,(src,dst) in enumerate(moves):
    assert np.array_equal(states[T[:,a]],states^(((states>>(4*src))&15)<<(4*dst)))

def scores(h):
    return F[np.broadcast_to(h,(len(roots),))[:,None]-1,T[roots]]
short=scores(d[roots])
progress=(d[T[roots]]==d[roots,None]-1)

def choose(values, restrict=False):
    values=values.copy()
    if restrict: values[~progress]=-np.inf
    valid=values>=values.max(1,keepdims=True)-1e-12
    weights=valid*p[roots]
    return weights/weights.sum(1,keepdims=True)

def report(weights):
    achieved=(short*weights).sum(1)
    return dict(mean_opt=float(achieved.mean()),n_zero=int((achieved==0).sum()),
                n_below_native=int((achieved<native-1e-9).sum()),
                n_above_native=int((achieved>native+1e-9).sum()),
                mean_progress=float((weights*progress).sum(1).mean()),
                mean_deadline_plus4=float((weights*scores(d[roots]+4)).sum(1).mean()))

native=(short*p[roots]).sum(1)
candidates={'native':p[roots], 'uniform':np.ones_like(short)/12,'greedy':choose(p[roots]),
            'uniform_progress':progress/progress.sum(1,keepdims=True)}
for name,h in [('tight',d[roots]),('plus1',d[roots]+1),('plus2',d[roots]+2),('plus4',d[roots]+4),('plus8',d[roots]+8),('fixed12',12)]:
    for restrict in (False,True): candidates[name+('_progress' if restrict else '')]=choose(scores(h),restrict)

summary={k:report(w) for k,w in candidates.items()}
tight=(short*candidates['tight']).sum(1)
loose=(short*candidates['plus4']).sum(1)
def witness(j):
    s=int(roots[j]);dist=int(d[s]);loose_action=int(candidates['plus4'][j].argmax())
    tight_action=int(candidates['tight'][j].argmax())
    actionrows=[dict(gate=moves[a],p=float(p[s,a]),next=int(states[T[s,a]]),next_d=int(d[T[s,a]]),
                     deadline_cdf=F[dist-1:dist+8,T[s,a]].tolist()) for a in range(12)]
    def best_path(first,budget):
        i=s;path=[]
        while d[i] and budget:
            a=first if not path else int((p[i]*F[budget-1,T[i]]).argmax())
            n=int(T[i,a])
            path.append([int(states[i]),*moves[a],int(states[n])]); i=n;budget-=1
        assert d[i]==0
        return path
    return dict(root=int(states[s]),d=dist,loose=moves[loose_action],tight=moves[tight_action],actions=actionrows,
                tight_path=best_path(tight_action,dist),loose_path=best_path(loose_action,dist+4))

if __name__=='__main__':
    w=witness(int(np.argmax(tight-loose)))
    summary['biggest']=w
    summary['sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
    np.savez_compressed(out/'per_root.npz',states=states[roots],d=d[roots],short=short,loose=scores(d[roots]+4),**{'choice_'+k:v for k,v in candidates.items()})
    (out/'result.json').write_text(json.dumps(summary,indent=1)+'\n')
    for k,v in summary.items():
        if isinstance(v,dict) and 'mean_opt' in v: print(k,round(v['mean_opt'],5),v['n_zero'],v['n_below_native'],round(v['mean_deadline_plus4'],5))
    print(w['root'],w['d'],w['tight'],w['loose'],[a['deadline_cdf'][0:5:4] for a in w['actions'] if a['gate'] in [w['tight'],w['loose']]])
