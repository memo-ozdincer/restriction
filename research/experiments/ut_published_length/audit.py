"""Independent data/budget checks and NumPy inference replay, no torch/upstream import."""
import json,hashlib
from pathlib import Path
import numpy as np

def gen(rng,B,lo,hi,N):
    ns=rng.randint(lo,hi,size=(B,1)).astype('int64')
    x=np.full((B,N),3,dtype='int64');y=np.full((B,N),3,dtype='int64');z=np.zeros((B,N),dtype='int64')
    for i,k in enumerate(ns[:,0]):
        bits=rng.randint(0,2,size=k);x[i,:k]=bits;x[i,k]=2;y[i,:k]=5;y[i,k]=sum(int(b) for b in bits)%2;z[i,k:]=1
    return x,ns,y,z
def addhash(h,arrays):
    for v in arrays:h.update(v.tobytes())
def training(seed):
    r=np.random.RandomState(seed+10000);h=hashlib.sha256()
    c=dict(examples=0,node_ticks=0,attention_pair_ticks=0,masked_targets=0,updates=0)
    for i in range(4000):
        n=min(21,2+i//100);x,ns,y,z=gen(r,16,1,n,n+1);addhash(h,(x,ns,y,z));T=n+2
        c['examples']+=16;c['node_ticks']+=16*(n+1)*T;c['attention_pair_ticks']+=16*(n+1)**2*T;c['masked_targets']+=int(z.sum());c['updates']+=1
    return h.hexdigest(),c
def softmax(z):
    p=np.exp(z-z.max(-1,keepdims=True));return p/p.sum(-1,keepdims=True)
def trace(weights,x,T):
    w={k:np.asarray(v,dtype='f') for k,v in weights.items()}
    def linear(z,k):return z@w[k+'.weight'].T+w[k+'.bias']
    def conv(z,k):return z@w[k+'.weight']+w[k+'.bias']
    def norm(z,k):
        z=z-z.mean(-1,keepdims=True)
        return z/np.sqrt((z*z).mean(-1,keepdims=True)+1e-5)*w[k+'.weight']+w[k+'.bias']
    e=linear(np.eye(6,dtype='f')[x],'_read_in');h=np.zeros_like(e);B,N,H=e.shape;head=16;zhead=H//head
    block='_backbone.h.0';a=block+'.attn';f=block+'.mlp';causal=np.tril(np.ones((N,N),bool))
    res=[]
    for _ in range(T):
        h=h+e;z=norm(h,block+'.ln_1')
        q,k,v=conv(z,a+'.c_attn').reshape(B,N,3,head,zhead).transpose(2,0,3,1,4)
        logits=q@k.transpose(0,1,3,2)/np.sqrt(np.float32(zhead))
        att=softmax(np.where(causal,logits,-1e4))@v
        h=h+conv(att.transpose(0,2,1,3).reshape(B,N,H),a+'.c_proj')
        z=conv(norm(h,block+'.ln_2'),f+'.c_fc');z=.5*z*(1+np.tanh(np.sqrt(2/np.pi)*(z+.044715*z**3))).astype('f')
        h=norm(h+conv(z,f+'.c_proj'),'_backbone.ln_f')
        res.append(linear(h,'_read_out'))
    return np.stack(res)
def replay(weights,n,row):
    N=128;x,ns,y,z=gen(np.random.RandomState(92800+n),N,n,n+1,n+2);h=hashlib.sha256();addhash(h,(x,ns,y,z));assert h.hexdigest()==row['bank_hash']
    # Match upstream replay's microbatch16. Score every depth, which also
    # independently verifies confidence-based selected loop and exact oracle.
    p=np.concatenate([trace(weights,x[i:i+16],n+20) for i in range(0,N,16)],axis=1)
    cells=[]
    for j in range(n+20):
        r=p[j].argmax(-1);g=int(np.all(r[:,n:]==y[:,n:],axis=1).sum())
        q=softmax(p[j])[:,n:];c=float(-np.log(q.max(-1)).mean())
        cells.append(dict(tick=j+1,greedy=g,confidence_ce=c))
    b=min(cells,key=lambda v:v['confidence_ce']);fixed=cells[n-1]
    return dict(length=n,fixed=fixed,reported_fixed=row['fixed'],adaptive=b,reported_adaptive=row['adaptive'],max_greedy_count_difference=max(abs(v['greedy']-w['greedy']) for v,w in zip(cells,row['curve'])),max_confidence_ce_difference=max(abs(v['confidence_ce']-w['confidence_ce']) for v,w in zip(cells,row['curve'])))
rows=[]
for f in sorted(Path('results').glob('*.json')):
    R=json.loads(f.read_text());h,c=training(R['seed']);assert h==R['task_hash'] and c==R['counts']
    for n,z in R['eval'].items():
        n=int(n);B=128;x,ns,y,m=gen(np.random.RandomState(92800+n),B,n,n+1,n+2);h=hashlib.sha256();addhash(h,(x,ns,y,m));assert h.hexdigest()==z['bank_hash']
        assert z['fixed']==z['curve'][n-1]
        assert z['adaptive']==min(z['curve'],key=lambda v:v['confidence_ce'])
        assert z['oracle_best']==max(z['curve'],key=lambda v:v['greedy'])
    rr=dict(file=f.name,train_hash_verified=True,all_bank_hashes_verified=True,replay=[replay(R['weights'],n,R['eval'][str(n)]) for n in (20,40)])
    print(f.name,[(v['length'],v['fixed']['greedy'],v['reported_fixed']['greedy'],v['adaptive']['greedy'],v['reported_adaptive']['greedy']) for v in rr['replay']],flush=True);rows.append(rr)
Path('audit.json').write_text(json.dumps(rows,indent=2)+'\n')
