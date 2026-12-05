import gzip, itertools as it, json, math, time, hashlib, subprocess
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'consequence_routing'
P=list(it.combinations(range(4),2))
PERM=np.array(list(it.permutations(range(4)))) # position of each wire
N=24
BITS=((np.arange(1,64)[:,None]>>np.arange(6))&1).astype('int16')
ORDER=PERM[:,[a for a,b in P]]<PERM[:,[b for a,b in P]]
D=np.einsum('mp,ijp->mij',BITS,(ORDER[:,None,:]!=ORDER[None,:,:]).astype('int16'))
ADJ=[np.where(np.abs(PERM[:,a]-PERM[:,b])==1)[0] for a,b in P]
def all_costs(seq):
    v=np.zeros((63,N),dtype='int16')
    for p in reversed(seq):
        ok=ADJ[p]
        v=(D[:,:,ok]+v[:,None,ok]).min(2)
    return v[:,0]
def table(seq,mask):
    v=np.zeros(N,dtype='int16')
    rows=[v]
    for p in reversed(seq):
        if p>=0:
            ok=ADJ[p]
            v=(D[mask-1][:,ok]+v[None,ok]).min(1)
        rows.append(v)
    return np.array(rows[::-1])

def project(s,g):
    local={a:i for i,a in enumerate(s)}
    return tuple(P.index(tuple(sorted((local[a],local[b])))) if a in local and b in local else -1 for a,b in g)
def enumerate_cols(n,g):
    start=time.perf_counter(); q=list(it.combinations(range(n),2)); qi={p:i for i,p in enumerate(q)}
    dp={}
    cols=[]; baseline=[]
    for s in it.combinations(range(n),4):
        seq=tuple(x for x,_ in it.groupby(p for p in project(s,g) if p>=0))
        if seq not in dp:
            v=all_costs(seq).astype(int)
            keep=[]
            for mask,val in enumerate(v,start=1):
                if val<=0: continue
                if any(v[m-1]>=val and (mask&m)==m for m in keep):continue
                keep.append(mask)
            dp[seq]=(v,keep)
        v,keep=dp[seq]
        pairids=tuple(qi[(s[a],s[b])] for a,b in P)
        for mask in keep:
            cols.append((s,mask,int(v[mask-1]),tuple(p for i,p in enumerate(pairids) if mask>>i&1)))
        if v[-1]>0:
            record=(s,63,int(v[-1]),pairids)
            if 63 not in keep: cols.append(record)
            baseline.append(len(cols)-1 if 63 not in keep else next(i for i in range(len(cols)-1,len(cols)-1-len(keep),-1) if cols[i][1]==63))
    values=np.array([c[2] for c in cols],dtype='int64')
    row=np.concatenate([np.array(c[3]) for c in cols]) if cols else np.array([],dtype='int64')
    col=np.repeat(np.arange(len(cols)),[len(c[3]) for c in cols])
    A=csc_matrix((np.ones(len(row),dtype='int64'),(row,col)),shape=(len(q),len(cols)))
    return cols,values,A,np.array(baseline,dtype=int),len(dp),time.perf_counter()-start

def solve(vals,A,select):
    if not len(select):return dict(rational='0/1',lower=0,raw=0,active=[],dual=np.zeros(A.shape[0]),seconds=0)
    t=time.perf_counter(); a=A[:,select]
    result=linprog(-vals[select],A_ub=a,b_ub=np.ones(A.shape[0]),bounds=(0,None),method='highs')
    assert result.success,result.message
    w=np.floor(np.maximum(result.x,0)*1000000+0.00001).astype(np.int64)
    den=max(1000000,int((a@w).max()))
    assert np.all(a@w<=den)
    num=int(w@vals[select])
    return dict(rational=f'{num}/{den}',lower=(num+den-1)//den,raw=float(-result.fun),active=[(int(i),int(v),den) for i,v in zip(select,w) if v],dual=-result.ineqlin.marginals,seconds=time.perf_counter()-t)

def stripped(obj,cols):
    o={k:v for k,v in obj.items() if k not in ('active','dual')}
    o['active']=[dict(subset=cols[i][0],mask=cols[i][1],value=cols[i][2],weight=w,den=d) for i,w,d in obj['active']]
    return o
def colgen(vals,A,baseline,mode,seed=42):
    used=np.zeros(len(vals),bool);used[baseline]=True
    rng=np.random.default_rng(seed)
    log=[];done=0;t=time.perf_counter()
    for _ in range(100):
        current=solve(vals,A,np.flatnonzero(used))
        reduced=vals-current['dual']@A
        reduced[used]=-np.inf
        mx=float(np.max(reduced,initial=-np.inf))
        log.append(dict(selected=int(used.sum()),lower=current['lower'],raw=current['raw'],max_reduced=mx,wall=time.perf_counter()-t))
        if mx<=1e-7 or used.all():break
        pool=np.flatnonzero(~used)
        if mode=='guided':
            pool=np.flatnonzero(reduced>1e-7)
            add=pool[np.argsort(-reduced[pool],kind='stable')[:64]]
        else:add=rng.choice(pool,min(64,len(pool)),replace=False)
        used[add]=True
    return log
def astar(n,g,upper,obj,cols):
    t=time.perf_counter()
    active=obj['active']
    den=active[0][2] if active else 1000000
    out=[(n,len(g),len(active),upper,den),*g]
    for i,w,d in active:
        s,mask,v,_=cols[i]
        tab=table(project(s,g),mask)
        assert tab[0,0]==v
        assert d==den
        out.extend([(*s,w),*tab])
    text='\n'.join(' '.join(map(str,row)) for row in out)+'\n'
    res=subprocess.check_output([str(HERE/'astar'),"1","1000000"],input=text,text=True)
    hdr,path=res.splitlines()
    lo,best,exact,nodes,stored,seconds=hdr.split()
    return dict(lower=int(lo),best=int(best),exact=bool(int(exact)),nodes=int(nodes),stored=int(stored),seconds=float(seconds),charged_wall=time.perf_counter()-t,path=path)
def main():
    subprocess.run(['c++','-O3','-std=c++17',str(OLD/'astar.cpp'),'-o',str(HERE/'astar')],check=True)
    rows=json.load(gzip.open(OLD/'meeting.json.gz'))
    historical={x['name']:x for x in json.load(open(OLD/'certificates.json'))['rows']}
    names=['adder_n10','dnn_n8','hhl_n7','sat_n7','ising_n10','adder_n28']
    scale=json.load(open(OLD/'scale.json'))
    results=[]
    for name in names:
        print(name,flush=True); t=time.perf_counter()
        if name=='adder_n28':
            r=next(x for x in scale['circuits'] if x['name']==name);n=28;g=r['interactions']; upper=r['route']['cost'];prev=r['bound']['bound']
        else:
            r=next(x for x in rows if x['name']==name);n=r['width'];g=r['interactions'];upper=r['h4']['cost'];prev=historical[name]['bound']
        cols,vals,A,basic,types,enum_time=enumerate_cols(n,g)
        print('candidates',len(cols),len(basic),types,enum_time,flush=True)
        base=solve(vals,A,basic);full=solve(vals,A,np.arange(len(vals)))
        assert base['lower']==prev,(name,base['lower'],prev)
        assert full['lower']<=upper and full['raw']+1e-7>=base['raw']
        result=dict(name=name,n=n,upper=upper,enum_time=enum_time,columns=len(cols),uniform_columns=len(basic),unique_sequences=types,uniform=stripped(base,cols),weighted=stripped(full,cols))
        print('bounds',base['lower'],full['lower'], 'time',full['seconds'],flush=True)
        if name in ('adder_n10','adder_n28') and len(cols):
            result['guided']=colgen(vals,A,basic,'guided')
            result['random']=colgen(vals,A,basic,'random')
            print('steps',len(result['guided']),len(result['random']),flush=True)
        if n<=10:
            result['astar_uniform']=astar(n,g,upper,base,cols)
            result['astar_weighted']=astar(n,g,upper,full,cols)
            print('astar',result['astar_uniform']['nodes'],result['astar_weighted']['nodes'],flush=True)
        result['wall']=time.perf_counter()-t
        results.append(result)
        (HERE/'results.json').write_text(json.dumps(results,indent=1)+'\n')
if __name__=='__main__':main()
