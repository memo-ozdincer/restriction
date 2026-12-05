import itertools as it, json, math, time
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix
def table():
    p=list(it.permutations(range(4)));idx={x:i for i,x in enumerate(p)}
    adj=np.array([[idx[x[:k]+(x[k+1],x[k])+x[k+2:]] for k in range(3)] for x in p])
    pos=np.argsort(p,axis=1);pairs=list(it.combinations(range(4),2))
    v=[np.zeros(24,dtype=np.int16)];seen={v[0].tobytes():0};tr=[]
    for s in v:
        r=[]
        for a,b in pairs:
            d=np.abs(pos[:,a]-pos[:,b]);x=np.where(d==1,s,1000);legal=d[adj]<d[:,None]
            for _ in range(2):x=np.minimum(x,np.where(legal,x[adj]+1,1000).min(1))
            assert np.all(x[:,None]<=x[adj]+1)
            off=int(x.min());x=(x-off).astype(np.int16);key=x.tobytes()
            if key not in seen:seen[key]=len(v);v.append(x)
            r.append((seen[key],off))
        tr.append(r)
    assert len(v)==592
    return np.array(tr),np.array(v)[:,0]
def run(row):
    events=row['interactions'];n=max(max(e) for e in events)+1;sub=list(it.combinations(range(n),4));pairs=list(it.combinations(range(n),2));pid={p:i for i,p in enumerate(pairs)}
    incidence=csc_matrix((np.ones(len(sub)*6),( [pid[p] for s in sub for p in it.combinations(s,2)],np.repeat(np.arange(len(sub)),6))),shape=(len(pairs),len(sub)))
    tr,first=table();proj={p:[] for p in pairs}
    for j,s in enumerate(sub):
        for k,(a,b) in enumerate(it.combinations(s,2)):proj[a,b].append((j,k))
    proj={p:np.array(z).T for p,z in proj.items()}
    def solve(lo,hi):
        states=np.zeros(len(sub),dtype=np.int32);offset=np.zeros(len(sub),dtype=np.int32)
        for a,b in reversed(events[lo:hi]):
            j,k=proj[tuple(sorted((a,b)))];x=tr[states[j],k];states[j]=x[:,0];offset[j]+=x[:,1]
        costs=offset+(first[states] if lo==0 else 0)
        opt=linprog(-costs,A_ub=incidence,b_ub=np.ones(len(pairs)),bounds=(0,None),method='highs')
        assert opt.success
        w=np.floor(np.maximum(0,opt.x)*1000000+0.00001).astype(np.int64)
        den=max(1000000,int((incidence@w).max()));val=Fraction(int(w@costs),den)
        return dict(lo=lo,hi=hi,bound=math.ceil(val),rational=str(val),active=[(sub[j],int(costs[j]),int(w[j]),den) for j in np.flatnonzero(w)])
    out=[]
    for k in (1,2,3,4,6,8,12):
        start=time.monotonic();ends=[len(events)*i//k for i in range(k+1)]
        windows=[solve(a,b) for a,b in zip(ends,ends[1:])]
        result=dict(k=k,bound=sum(x['bound'] for x in windows),seconds=time.monotonic()-start,windows=windows)
        out.append(result);print(row['name'],k,result['bound'],result['seconds'],flush=True)
    return dict(name=row['name'],baseline=row['bound']['bound'],upper=row['route']['cost'],results=out)
if __name__=='__main__':
    src=Path(__file__).parent/'../consequence_routing/scale.json'
    out=[]
    for r in json.loads(src.read_text())['circuits']:
        out.append(run(r));Path('results.json').write_text(json.dumps(out,indent=1))
