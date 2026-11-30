import argparse,json,hashlib,time,math
from pathlib import Path
from collections import deque
import numpy as np
D=7; N=D*D; C=12; H=6; DIR=(-D,D,-1,1)
# Outer wall guarantees all valid floor neighbors index-safe.
NB=np.array([[max(0,min(N-1,i+d)) for d in DIR] for i in range(N)])
BORDER={i for i in range(N) if i//D in (0,D-1) or i%D in (0,D-1)}

def reach(floor,boxes,p):
    box=set(boxes);q=[p]; paths={p:[]}
    for j in q:
        for d in DIR:
            k=j+d
            if k in floor and k not in box and k not in paths:
                paths[k]=paths[j]+[d];q.append(k)
    return paths

def actions(floor,boxes,p):
    paths=reach(floor,boxes,p);box=set(boxes)
    out=[]
    for j in boxes:
        for d in DIR:
            standing=j-d;dest=j+d
            if standing in paths and dest in floor and dest not in box:
                out.append((j,dest,standing,paths[standing]+[d]))
    return out

def push(boxes,a):
    j,dest,_,_=a
    return tuple(sorted(dest if x==j else x for x in boxes)),j

def primitive_replay(floor,boxes,p,moves):
    b=set(boxes)
    for d in moves:
        assert d in DIR
        q=p+d
        assert q in floor
        if q in b:
            r=q+d;assert r in floor and r not in b
            b.remove(q);b.add(r)
        p=q
    return tuple(sorted(b)),p

def dist(floor,boxes,p,goals,cap=6):
    if boxes==goals:return 0
    q=deque([(boxes,p,0)]);seen={(boxes,min(reach(floor,boxes,p)))}
    while q:
        b,p,k=q.popleft()
        if k==cap:continue
        for a in actions(floor,b,p):
            bb,pp=push(b,a)
            if bb==goals:return k+1
            key=(bb,min(reach(floor,bb,pp)))
            if key not in seen:seen.add(key);q.append((bb,pp,k+1))
    return None

def generate(rng,nbox,lo,hi):
    for tries in range(5000):
        floor=set(range(N))-BORDER
        # Interior walls sparse; omit disconnected maps naturally via reverse.
        for j in rng.choice(sorted(floor),int(rng.integers(0,4)),replace=False):floor.remove(int(j))
        goals=tuple(sorted(map(int,rng.choice(sorted(floor),nbox,replace=False))))
        boxes=goals;p=int(rng.choice(sorted(floor-set(boxes))))
        for k in range(int(rng.integers(lo,max(hi+5,lo+1)))):
            r=reach(floor,boxes,p); opts=[]
            for j in boxes:
                for d in DIR:
                    a=j+d;z=a+d
                    if a in r and z in floor and z not in boxes:
                        opts.append((j,a,z))
            if not opts:break
            j,a,z=opts[int(rng.integers(len(opts)))];boxes=tuple(sorted(a if b==j else b for b in boxes));p=z
        if boxes==goals:continue
        k=dist(floor,boxes,p,goals,hi)
        if k is not None and lo<=k<=hi:return floor,goals,boxes,p,k
    raise RuntimeError('generation exhausted')

def key(b):
    floor,goals,boxes,p,_=b
    return tuple(sorted(floor)),goals,boxes,min(reach(floor,boxes,p))

def bank(seed,n,nbox,lo,hi,exclude=()):
    rng=np.random.default_rng(seed);seen=set(map(key,exclude));out=[]
    while len(out)<n:
        b=generate(rng,nbox,lo,hi);k=key(b)
        if k not in seen:seen.add(k);out.append(b)
    return out

def banks(n):
    trainbank=bank(10451,96,1,1,3)+bank(10452,96,2,1,3)
    evaluations={'same1':bank(20451,n,1,1,3,trainbank),'same2':bank(20452,n,2,1,3,trainbank),'long1':bank(20453,n,1,4,6),'long2':bank(20454,n,2,4,6)}
    return trainbank,evaluations

def init(seed):
    rng=np.random.default_rng(seed)
    return {k:rng.normal(0,s,shape).astype('f') for k,s,shape in [('self',.3/math.sqrt(C),(C,C)),('near',.3/math.sqrt(C),(C,C)),('obs',.4,(4,C)),('bias',0,(C,)),('out',.3/math.sqrt(C),(3,C))]}

def gather(h,mask):
    return (h[:,NB,:]*mask[...,None]).sum(2)

def setup(bs,states):
    B=len(bs);x=np.zeros((B,N,4),'f');m=np.zeros((B,N,4),'f');c=np.zeros((B,8,3),int);valid=np.zeros((B,8),bool);aa=[]
    for i,((floor,goals,_,_,_), (b,p)) in enumerate(zip(bs,states)):
        x[i,list(floor),0]=1;x[i,list(goals),1]=1;x[i,list(b),2]=1;x[i,list(reach(floor,b,p)),3]=1
        m[i]=x[i,NB,0]*x[i,:,0,None]
        acts=[] if b==goals else actions(floor,b,p)
        assert len(acts)<=8
        aa.append(acts)
        if not acts:valid[i,0]=True
        else:
            for j,a in enumerate(acts):c[i,j]=a[:3];valid[i,j]=True
    return x,m,c,valid,aa

def forward(P,x,m,c,valid,ticks,mode,rng):
    B=len(x);h=np.zeros((B,N,C),'f');v=x[:,:,0,None];bx=x@P['obs']+P['bias'];rec=[]
    for _ in range(ticks):
        prev=h;near=gather(prev,m);z=np.tanh(prev@P['self']+near@P['near']+bx)*v
        h=z+rng.normal(0,.1,z.shape).astype('f')*v if mode=='noise' else z
        rec.append((prev,near,z))
    ch=h[np.arange(B)[:,None,None],c]
    logits=(ch*P['out']).sum((2,3))
    if mode=='logit':logits+=rng.normal(0,.1*np.linalg.norm(P['out'])*math.sqrt(ticks),logits.shape).astype('f')
    logits=np.where(valid,logits,-1e9);logits-=logits.max(1,keepdims=True)
    p=np.exp(logits);p/=p.sum(1,keepdims=True)
    return p,(rec,x,m,c,ch,v)

def backward(P,ca,dl):
    rec,x,m,c,ch,v=ca;B=len(x);rows=np.arange(B)
    g={k:np.zeros_like(z) for k,z in P.items()}
    g['out']=(ch*dl[:,:,None,None]).sum((0,1))
    dh=np.zeros((B,N,C),'f')
    for j in range(8):
        for k in range(3):dh[rows,c[:,j,k]]+=dl[:,j,None]*P['out'][k]
    for prev,near,z in rec[::-1]:
        raw=dh*(1-z*z)*v;flat=raw.reshape(-1,C)
        g['self']+=prev.reshape(-1,C).T@flat;g['near']+=near.reshape(-1,C).T@flat
        g['obs']+=x.reshape(-1,4).T@flat;g['bias']+=flat.sum(0)
        dh=raw@P['self'].T+gather(raw@P['near'].T,m)
    return g

def rollout(P,boards,g,ticks,mode,rng,prng,train=True):
    bs=[b for b in boards for _ in range(g)];B=len(bs);states=[(b[2],b[3]) for b in bs];moves=[[] for _ in bs];hist=[]
    for _ in range(H):
        x,m,c,v,aa=setup(bs,states);p,ca=forward(P,x,m,c,v,ticks,mode,prng)
        a=np.minimum((rng.random(B)[:,None]>=p.cumsum(1)).sum(1),v.sum(1)-1)
        for i,j in enumerate(a):
            if aa[i]:
                assert j<len(aa[i]);act=aa[i][j];states[i]=push(states[i][0],act);moves[i].extend(act[3])
        if train:hist.append((p,a,ca))
    rewards=np.array([int(b==board[1]) for (b,_),board in zip(states,bs)],'f')
    for board,trace,state in zip(bs,moves,states):
        assert primitive_replay(board[0],board[2],board[3],trace)==state
    if not train:return rewards
    r=rewards.reshape(-1,g);adv=(r-r.mean(1,keepdims=True)).reshape(-1)
    grad={k:np.zeros_like(v) for k,v in P.items()}
    for p,a,ca in hist:
        dl=p.copy();dl[np.arange(B),a]-=1;dl*=adv[:,None]/B
        part=backward(P,ca,dl)
        for k in grad:grad[k]+=part[k]
    return grad,int(rewards.sum())

def adam(P,m,v,g,t):
    norm=np.sqrt(sum(np.sum(z*z) for z in g.values()))
    for k in P:
        z=g[k]/max(1,norm);m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z
        P[k]-=.003*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)

def main(a):
    t0=time.time();P=init(a.seed);m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(v) for k,v in P.items()}
    task=np.random.default_rng(a.seed+100);act=np.random.default_rng(a.seed+200);noise=np.random.default_rng(a.seed+300)
    # Fixed seeded pool avoids repeated expensive generation.
    trainbank,evaluations=banks(a.eval)
    history=[];wins=0;mode=a.mode
    for t in range(1,a.updates+1):
        batch=[trainbank[int(i)] for i in task.integers(len(trainbank),size=a.batch)]
        g,w=rollout(P,batch,a.groups,6,mode,act,noise);wins+=w;adam(P,m,v,g,t)
        if t%100==0 or t==a.updates:history.append([t,wins])
    results={}
    for name,evalbank in evaluations.items():
        results[name]={}
        for ticks in (6,12,18,32):
            rr=rollout(P,evalbank,4,ticks,'fixed',np.random.default_rng(901),np.random.default_rng(902),False)
            results[name][str(ticks)]=[int(rr.sum()),len(rr)]
    out={'config':vars(a),'weights':{k:w.tolist() for k,w in P.items()},'history':history,'train_sha256':hashlib.sha256(repr(list(map(key,trainbank))).encode()).hexdigest(),'eval_sha256':{k:hashlib.sha256(repr(list(map(key,b))).encode()).hexdigest() for k,b in evaluations.items()},'results':results,'attempts':a.updates*a.batch*a.groups,'padded_ticks':a.updates*a.batch*a.groups*H*6,'seconds':time.time()-t0}
    Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(a.mode,a.seed,results,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['fixed','noise','logit'],required=True);p.add_argument('--seed',type=int,required=True)
    p.add_argument('--updates',type=int,default=1500);p.add_argument('--batch',type=int,default=12);p.add_argument('--groups',type=int,default=4);p.add_argument('--eval',type=int,default=64);p.add_argument('--out',required=True);main(p.parse_args())
