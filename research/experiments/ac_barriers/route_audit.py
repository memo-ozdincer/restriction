import argparse, json, hashlib
from pathlib import Path
from collections import Counter
import numpy as np
import run as r
from graph import *

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--results',type=Path,required=True);args=ap.parse_args()
    P=args.results
    b=json.loads((P/'bank.json').read_text())
    r.CAP=11;r.ST,r.T,r.L=graph(11)
    assert hashlib.sha256(r.T.tobytes()).hexdigest()==b['transition_sha256']
    r.BANK,r.D,r.LOW=make_bank(r.ST,r.T,r.L,11)
    r.F=r.encode(r.ST)
    root=340520;H=64;N=len(r.ST)
    masked=r.T.copy();masked[masked<0]=N
    goal=r.L==2;low=r.LOW>=0
    output=[]
    for arm in ('ordinary','branch','shape'):
        p=r.Policy(45)
        with np.load(P/f'seed45-{arm}.npz') as z:p.w=[z[f'w{i}'] for i in range(4)]
        pmat=np.concatenate([p.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype(np.float64)
        pmat/=pmat.sum(1,keepdims=True)
        val=np.zeros((H+1,N+1),np.float64);val[:,np.flatnonzero(goal)]=1.
        for h in range(1,H+1):
            val[h,:N]=(pmat*val[h-1,masked]).sum(1)
            val[h,np.flatnonzero(goal)]=1.
        f=np.zeros(N);f[root]=1.
        entries=np.zeros(N);contrib=np.zeros(N);cross_by_time=[]
        for h in range(1,H+1):
            active=np.flatnonzero(f>0)
            mass=(f[active,None]*pmat[active]).ravel()
            new=np.bincount(masked[active].ravel(),weights=mass,minlength=N+1)[:N]
            en=new*low
            entries+=en;contrib+=en*val[H-h,:N]
            cross_by_time.append(float(en.sum()))
            new[low]=0;f=new
        assert abs(contrib.sum()-val[H,root])<1e-10
        roots=np.full(1024,root,np.int32)
        samples=r.rollout([p],roots,roots.copy(),[[]]*len(roots),H,np.random.default_rng(9841))
        rawseq=Counter(); loopfree=Counter(); crossedges=Counter()
        for i in np.flatnonzero(samples['won']):
            ac=tuple(samples['AC'][:,i][samples['AC'][:,i]>=0].tolist())
            rawseq[ac]+=1
            state=root;path=[state]; acts=[];first=None
            for j,a in enumerate(ac):
                old=state;state=int(r.T[state,a])
                if first is None and low[state]:
                    first=(old,a,state);crossedges[first]+=1
                if state in path:
                    k=path.index(state);path=path[:k+1];acts=acts[:k]
                else:path.append(state);acts.append(a)
            loopfree[tuple(acts)]+=1
        entry_top=[]
        for i in np.argsort(contrib)[-5:][::-1]:
            if contrib[i]>0:
                entry_top.append(dict(id=int(i),words=[w.decode() for w in r.ST[i]],entry_probability=float(entries[i]),success_contribution=float(contrib[i])))
        output.append(dict(arm=arm,root=root,exact_success=float(val[H,root]),exact_escape=float(entries.sum()),conditional_success=float(val[H,root]/entries.sum()) if entries.sum()>0 else 0.,entry_top=entry_top,
                           root_actions=[dict(action=a,prob=float(pmat[root,a]),next_id=int(r.T[root,a]),next_length=int(r.L[r.T[root,a]]),value_after=float(val[H-1,r.T[root,a]])) for a in range(A) if r.T[root,a]>=0],
                           escape_time=cross_by_time,sample_n=len(roots),sample_wins=int(samples['won'].sum()),
                           raw_action_sequence_unique=len(rawseq),loop_erased_sequence_unique=len(loopfree),
                           loop_erased_top=[dict(action_seq=list(a),count=n) for a,n in loopfree.most_common(5)],
                           first_escape_edges_top=[dict(edge=list(a),count=n) for a,n in crossedges.most_common(5)]))
    (P/'route_audit.json').write_text(json.dumps(output,indent=2))
if __name__=='__main__':main()
