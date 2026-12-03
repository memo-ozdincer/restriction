from pathlib import Path
import argparse,json,hashlib,time,sys,gzip,itertools,heapq
from collections import deque
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'noise_sokoban'));import run as old
MODELS=ROOT/'noise_sokoban_retry/results';PERM=np.array(list(itertools.permutations(range(4))))

def parse():
    chunks=(P/'boxoban_test.txt').read_text().split(';');rows=[]
    for chunk in chunks[1:]:
        x=chunk.splitlines();i=int(x[0]);ss=x[1:11];assert len(ss)==10 and all(len(s)==10 for s in ss);s=''.join(ss);fl=set(i for i,z in enumerate(s) if z!='#');go=tuple(i for i,z in enumerate(s) if z in '.+*');bo=tuple(i for i,z in enumerate(s) if z in '$*');p=next(i for i,z in enumerate(s) if z in '@+');assert len(go)==len(bo)==4;rows.append((i,fl,go,bo,p,ss))
    assert len(rows)==1000;return [rows[i] for i in np.random.default_rng(20261203).choice(len(rows),64,replace=False)]

def reach(f,b,p,D):
    q=[p];paths={p:[]};bb=set(b)
    for k in q:
        for d in (-D,D,-1,1):
            j=k+d
            if j in f and j not in bb and j not in paths:paths[j]=paths[k]+[d];q.append(j)
    return paths

def actions(f,b,p,D):
    paths=reach(f,b,p,D);bb=set(b);acts=[]
    for x in b:
        for d in (-D,D,-1,1):
            j=x+d;k=x-d
            if k in paths and j in f and j not in bb:acts.append((x,j,k,paths[k]+[d]))
    return acts

def apply(b,a):return tuple(sorted(a[1] if b0==a[0] else b0 for b0 in b)),a[0]
def replay(f,b,p,path,D):
    # Independent coordinate checks (not action generator or compressed state transition).
    b=set(b)
    for d in path:
        dr,dc={-D:(-1,0),D:(1,0),-1:(0,-1),1:(0,1)}[d];r,c=divmod(p,D);q=(r+dr)*D+c+dc;assert 0<=r+dr<D and 0<=c+dc<D and q in f
        if q in b:
            v=(r+2*dr)*D+c+2*dc;assert 0<=r+2*dr<D and 0<=c+2*dc<D and v in f and v not in b;b.remove(q);b.add(v)
        p=q
    return tuple(sorted(b)),p

def geom(D):
    N=D*D;dirs=(-D,D,-1,1);nb=np.array([[max(0,min(N-1,i+d)) for d in dirs] for i in range(N)]);return nb

def inputs(bs,st,D):
    N=D*D;nb=geom(D);B=len(bs);K=len(bs[0][2])*4;x=np.zeros((B,N,4),'f');c=np.zeros((B,K,3),int);ok=np.zeros((B,K),bool);acts=[]
    for i,((_,f,g,_,_,_), (b,p)) in enumerate(zip(bs,st)):
        x[i,list(f),0]=1;x[i,list(g),1]=1;x[i,list(b),2]=1;x[i,list(reach(f,b,p,D)),3]=1;a=[] if b==g else actions(f,b,p,D);acts.append(a)
        if not a:ok[i,0]=1
        for j,v in enumerate(a):c[i,j]=v[:3];ok[i,j]=1
    m=x[:,nb,0]*x[:,:,0,None];return x,m,c,ok,acts

def forward(w,x,m,c,ok,D,ticks):
    h=np.zeros((len(x),D*D,12),'f');v=x[:,:,0,None];bx=x@w['obs']+w['bias'];nb=geom(D)
    for _ in range(ticks):h=np.tanh(h@w['self']+(h[:,nb,:]*m[...,None]).sum(2)@w['near']+bx)*v
    logits=(h[np.arange(len(x))[:,None,None],c]*w['out']).sum((2,3));logits=np.where(ok,logits,-1e9);logits-=logits.max(1,keepdims=True);p=np.exp(logits);p/=p.sum(1,keepdims=True);return p

def load(f):return {k:np.array(v,'f') for k,v in json.loads(f.read_text())['weights'].items()}
def parity():
    rng=np.random.default_rng(662);raw=old.bank(98765,16,2,1,3);bs=[(i,*b[:-1],None) for i,b in enumerate(raw)];st=[(b[2],b[3]) for b in raw];o=old.setup(raw,st);a=inputs(bs,st,7);assert all(np.array_equal(v,w) for v,w in zip(a[:4],o[:4])) and a[4]==o[4]
    for fp in sorted(MODELS.glob('*.json')):
        if not fp.name.startswith(('fixed','noise','logit')):continue
        w=load(fp);p=forward(w,*a[:4],7,6);q=old.forward(w,*o[:4],6,'fixed',rng)[0];assert np.array_equal(p,q),float(np.max(np.abs(p-q)))

def htables(f,g,D):
    md=np.zeros((len(g),D*D),int);rd=np.full_like(md,10000)
    for j,goal in enumerate(g):
        p=np.arange(D*D);md[j]=np.abs(p//D-goal//D)+np.abs(p%D-goal%D)
        rd[j,goal]=0;q=[goal]
        for v in q:
            for d in (-D,D,-1,1):
                u=v+d
                if u in f and u+d in f and rd[j,u]==10000:rd[j,u]=rd[j,v]+1;q.append(u)
    return md,rd

def heuristic(b,tab):
    g=len(b);v=tab[np.arange(g)[None,:],np.array(b)[PERM]];return int(v.sum(1).min())

def astar(board,rd,cap):
    i,f,g,b,p,_=board;start=(b,min(reach(f,b,p,10)));hh={};hv=lambda b:hh.setdefault(b,heuristic(b,rd));q=[(hv(b),0,b,p,())];best={start:0};expanded=0
    while q and expanded<cap:
        _,d,b,p,path=heapq.heappop(q);cid=(b,min(reach(f,b,p,10)))
        if best[cid]!=d:continue
        if b==g:assert replay(f,board[3],board[4],list(path),10)[0]==g;return dict(solved=True,pushes=d,expanded=expanded,walk=list(path))
        expanded+=1
        for a in actions(f,b,p,10):
            bb,pp=apply(b,a);h=hv(bb)
            if h>=10000:continue
            cid=(bb,min(reach(f,bb,pp,10)))
            if best.get(cid,100000)<=d+1:continue
            best[cid]=d+1;heapq.heappush(q,(d+1+h,d+1,bb,pp,path+tuple(a[3])))
    return dict(solved=False,expanded=expanded,exhausted=not q)

def run(bs,tables,kind,w,ticks):
    B=4*len(bs);bs=[b for b in bs for _ in range(4)];ts=[t for t in tables for _ in range(4)];st=[(b[3],b[4]) for b in bs];paths=[[] for _ in bs];pushs=[[] for _ in bs];done=np.zeros(B,bool);rnd=np.random.default_rng(483588)
    for step in range(80):
        u=rnd.random(B);live=np.flatnonzero(~done)
        if not len(live):break
        bb=[bs[j] for j in live];vv=[st[j] for j in live];x,m,c,ok,acts=inputs(bb,vv,10)
        if kind.startswith('model'):p=forward(w,x,m,c,ok,10,ticks)
        else:
            p=np.zeros_like(ok,float)
            for k,i in enumerate(live):
                a=acts[k]
                if not a:p[k,0]=1;continue
                val=[0]*len(a) if kind=='random' else [heuristic(apply(st[i][0],q)[0],ts[i][kind=='wall']) for q in a];mi=min(val);p[k,:len(a)]=(np.array(val)==mi);p[k]/=p[k].sum()
        choose=np.minimum((u[live,None]>=p.cumsum(1)).sum(1),ok.sum(1)-1)
        for k,j in enumerate(live):
            if not acts[k]:done[j]=True;continue
            a=acts[k][choose[k]];st[j]=apply(st[j][0],a);paths[j].extend(a[3]);pushs[j].append([a[0],a[1],float(p[k,choose[k]])]);done[j]=st[j][0]==bs[j][2]
    out=[]
    for b,s,m,q in zip(bs,st,paths,pushs):
        assert replay(b[1],b[3],b[4],m,10)==s;out.append(dict(level=b[0],won=s[0]==b[2],pushes=q,walk=m,final=[list(s[0]),int(s[1])]))
    return out

def main():
    t=time.time();parity();bs=parse();tabs=[htables(b[1],b[2],10) for b in bs];solver=[]
    for b,(_,rd) in zip(bs,tabs):
        r=astar(b,rd,20000);solver.append(dict(level=b[0],**r));print('solver',b[0],r.get('solved'),r.get('pushes'),r['expanded'],flush=True)
    out=[];raw={}
    def log(k,w,tick):
        r=run(bs,tabs,k,w,tick);win=[z for z in r if z['won']];raw[k]=r;out.append(dict(arm=k,wins=len(win),solved_levels=sorted(set(z['level'] for z in win)),pushes=sum(len(z['pushes']) for z in r)));print(k,out[-1],flush=True)
    for k in ('random','manhattan','wall'):log(k,None,0)
    for f in sorted(MODELS.glob('*.json')):
        if not f.name.startswith(('fixed','noise','logit')):continue
        w=load(f)
        for tick in (6,12):log('model-'+f.stem+f'-{tick}',w,tick)
    with gzip.open(P/'boxoban_raw.json.gz','wt') as f:json.dump(raw,f,separators=(',',':'))
    (P/'boxoban_results.json').write_text(json.dumps(dict(seconds=time.time()-t,board_ids=[b[0] for b in bs],boards={b[0]:b[5] for b in bs},solvers=solver,rows=out,weights={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in MODELS.glob('*.json') if f.name.startswith(('fixed','noise','logit'))},source_sha256=hashlib.sha256(Path(old.__file__).read_bytes()).hexdigest(),dataset_sha256=hashlib.sha256((P/'boxoban_test.txt').read_bytes()).hexdigest()),indent=2))
if __name__=='__main__':main()
