"""Offline first-entry decomposition of AC root340520; all source weights frozen."""
import json,hashlib
from pathlib import Path
import numpy as np
import train
r=train.r
def analyze(seed,arm,stage,file):
    p=r.Policy(seed)
    with np.load(file) as z:p.w=[z[f'w{i}'] for i in range(4)]
    N=len(r.ST); root=340520;H=64
    mat=np.concatenate([p.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype(np.float64)
    mat/=mat.sum(1,keepdims=True)
    tr=r.T.copy();tr[tr<0]=N;goal=np.flatnonzero(r.L==2);low=r.LOW>=0
    V=np.zeros((H+1,N+1),np.float64);V[:,goal]=1.
    for h in range(1,H+1):
        V[h,:N]=(mat*V[h-1,tr]).sum(1);V[h,goal]=1.
    q=np.zeros(N);q[root]=1.
    entry=np.zeros((N,12));contrib=np.zeros_like(entry)
    for h in range(1,H+1):
        active=np.flatnonzero(q>0)
        mass=q[active,None]*mat[active]
        dest=tr[active]
        isentry=np.zeros_like(dest,bool);good=dest<N;isentry[good]=low[dest[good]]
        entry[active]+=mass*isentry
        contrib[active]+=mass*isentry*V[H-h,dest]
        new=np.bincount(dest.ravel(),weights=mass.ravel(),minlength=N+1)[:N]
        new[low]=0;q=new
    assert abs(contrib.sum()-V[H,root])<1e-10
    top=[]
    for j in np.argsort(contrib.ravel())[-5:][::-1]:
        if contrib.ravel()[j]<=0:continue
        s,a=divmod(int(j),12);n=int(tr[s,a])
        top.append(dict(state=s,action=a,next=n,entry_probability=float(entry[s,a]),success_contribution=float(contrib[s,a]),words=[w.decode() for w in r.ST[n]]))
    total=float(entry.sum());success=float(V[H,root])
    return dict(seed=seed,arm=arm,stage=stage,entry=total,success=success,conditional=success/total if total>0 else 0,top=top,root_actions=[dict(action=a,prob=float(mat[root,a]),success_after=float(V[H-1,tr[root,a]])) for a in range(12) if tr[root,a]<N])
if __name__=='__main__':
    out=Path(__file__).resolve().parent/'results';base=out.parent.parent/'ac_barriers'/'results';train.init_graph()
    b=json.loads((out/'bank.json').read_text());assert hashlib.sha256(r.T.tobytes()).hexdigest()==b['transition_sha256']
    dp=json.loads((out/'dp_audit.json').read_text())
    work=[]
    for rec in dp:
        row=next(x for x in rec['rows'] if x['root']==340520)
        if rec['stage']=='final' and row['success']>.5:
            s,a=rec['seed'],rec['arm'];work.append((s,a,'final',out/f'seed{s}-{a}.npz'))
    work.append((44,'constant','switch',out/'seed44-constant-switch.npz'))
    work += [(45,a,'historical',base/f'seed45-{a}.npz') for a in ('ordinary','branch')]
    rows=[]
    for j in work:
        row=analyze(*j);rows.append(row)
        print(row['seed'],row['arm'],row['stage'],row['entry'],row['conditional'],row['top'][0],flush=True)
        (out/'route_compare.json').write_text(json.dumps(rows,indent=2))
