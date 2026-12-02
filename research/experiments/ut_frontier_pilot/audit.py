"""Independent NumPy replay of selected checkpoint banks, no Torch required.

Only reads the trusted checkpoints produced by this experiment. Restricts
available pickle globals, no dynamic object importing or executable classes.
"""
import argparse,collections,hashlib,io,json,pickle,zipfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.special import erf
C=16; HEADS=4

def load_pt(path):
    with zipfile.ZipFile(path) as z:
        root=z.namelist()[0].split('/')[0]
        assert z.read(root+'/byteorder')==b'little'
        class SafeReader(pickle.Unpickler):
            def find_class(self,mod,name):
                if (mod,name)==('collections','OrderedDict'):return collections.OrderedDict
                if (mod,name)==('torch._utils','_rebuild_tensor_v2'):return rebuild
                if mod=='torch' and name in ('FloatStorage','ByteStorage','LongStorage','DoubleStorage'):return name
                raise ValueError((mod,name))
            def persistent_load(self,p):
                tag,typ,key,location,n=p
                assert tag=='storage' and location=='cpu'
                dtype={'FloatStorage':'<f4','ByteStorage':'u1','LongStorage':'<i8','DoubleStorage':'<f8'}[typ]
                b=np.frombuffer(z.read(root+'/data/'+key),dtype)
                assert len(b)==n
                return b
        def rebuild(storage,offset,shape,stride,requires_grad,hooks):
            if len(shape)==0:return storage[offset].copy()
            item=storage.dtype.itemsize
            return np.lib.stride_tricks.as_strided(storage[offset:],shape=shape,strides=tuple(k*item for k in stride)).copy()
        return SafeReader(io.BytesIO(z.read(root+'/data.pkl'))).load()

def gen(seed,n,N,long):
    rng=np.random.default_rng(seed)
    x=np.zeros((N,n+1,33),'f');f=np.full((N,C),-1,dtype=int);s=[]
    for i in range(N):
        ids=rng.choice(C,n,replace=False);order=rng.permutation(ids)
        vals=np.roll(order,-1) if long else rng.permutation(order)
        f[i,order]=vals
        perm=rng.permutation(n);key=order[perm];val=vals[perm]
        x[i,np.arange(n)+1,key]=1
        x[i,np.arange(n)+1,C+val]=1
        s.append(rng.choice(ids));x[i,0,s[-1]]=1;x[i,0,-1]=1
    return x,f,np.asarray(s),rng

def oracle(x,h):
    ans=[]
    for xx in x:
        dic={int(row[:C].argmax()):int(row[C:2*C].argmax()) for row in xx[1:]}
        s=int(xx[0,:C].argmax());traj=[]
        for j in range(h):
            s=dic[s];traj.append(s)
        ans.append(traj)
    return np.array(ans)

def digest(ws):return hashlib.sha256(b''.join(np.asarray(a).tobytes() for a in ws.values())).hexdigest()

def linear(w,z,p):return z@w[p+'.weight'].T+w[p+'.bias']
def norm(w,z,p):
    y=z-z.mean(-1,keepdims=True)
    return y/np.sqrt((y*y).mean(-1,keepdims=True)+1e-5)*w[p+'.weight']+w[p+'.bias']
def softmax(q):
    q=np.exp(q-q.max(-1,keepdims=True));return q/q.sum(-1,keepdims=True)
def block(w,q,kv):
    d=q.shape[-1]
    def shape(z):return z.reshape(len(z),z.shape[1],HEADS,d//HEADS).transpose(0,2,1,3)
    a=shape(linear(w,norm(w,q,'block.norm'),'block.q'))
    k=shape(linear(w,norm(w,kv,'block.norm'),'block.k'))
    v=shape(linear(w,norm(w,kv,'block.norm'),'block.v'))
    att=(softmax(a@k.swapaxes(-1,-2)/np.float32(np.sqrt(d//HEADS)))@v).transpose(0,2,1,3).reshape(q.shape)
    h=q+linear(w,att,'block.proj')
    ff=linear(w,norm(w,h,'block.norm2'),'block.ff.0')
    ff=ff*.5*(1+erf(ff/np.float32(np.sqrt(2))))
    return h+linear(w,ff,'block.ff.2')
def forward(w,x,hops,arch):
    rows=linear(w,x[:,1:],'enc');z=linear(w,x,'enc')
    outs=[]
    for t in range(hops):
        if arch=='static':z=block(w,z[:,:1],np.concatenate([z[:,:1],rows],1))
        else:
            zz=np.concatenate([z[:,:1],z[:,1:]+rows],1)
            z=block(w,zz,zz)
        outs.append(linear(w,norm(w,z[:,0],'final'),'out'))
    return np.stack(outs,1)

def eval_bank(w,n,h,kind,N,arch):
    x,f,s,rng=gen(98100+100*n+h+int(kind=='long')*30000,n,N,kind=='long')
    yy=oracle(x,h);y=yy[:,-1].copy()
    logits=np.concatenate([forward(w,z,h,arch) for z in np.array_split(x,max(1,N//32))],0)
    preds=logits.argmax(-1);correct=preds==yy;mask=y!=s
    return dict(N=N,correct=int(correct[:,-1].sum()),expected=float(softmax(logits[:,-1])[np.arange(N),y].mean()),
      traj_correct=correct.sum(0).tolist(),all_steps=int(correct.all(1).sum()),no_wrap_n=int(mask.sum()),
      no_wrap_correct=int(correct[mask,-1].sum()),bank_sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())

def eval_cf(w,arch,n=16,h=11,N=512):
    x,_,_,rng=gen(65500+n+h,n,N,True);z=x.copy()
    for i in range(N):
        j,k=rng.choice(n,2,replace=False)+1
        z[i,[j,k],C:2*C]=z[i,[k,j],C:2*C]
    y=oracle(x,h)[:,-1].copy();yy=oracle(z,h)[:,-1].copy();mask=y!=yy
    def pred(t):return np.concatenate([forward(w,v,h,arch)[:,-1] for v in np.array_split(t,max(1,len(t)//32))],0).argmax(-1)
    a=pred(x[mask]);b=pred(z[mask])
    return dict(N=int(mask.sum()),both=int(((a==y[mask])&(b==yy[mask])).sum()),changed=int((a!=b).sum()),
                first=int((a==y[mask]).sum()),second=int((b==yy[mask]).sum()),
                bank_sha256=hashlib.sha256(x[mask].tobytes()+z[mask].tobytes()+y[mask].tobytes()+yy[mask].tobytes()).hexdigest())

def audit_one(path):
    d=json.loads(path.read_text());a=d['arch'];w=load_pt(path.with_suffix('.pt'))
    if path.name.startswith('prefix-'):w=w['model']
    else:assert digest(w)==d['final']
    labels=[f'8-{h}-random' for h in (1,2,3,4)]+['16-11-long','16-15-long','16-31-long']
    # Replay critical banks even if not qualified.
    if 'counterfactual' in d['eval']:labels.append('counterfactual')
    rows={};diff=0
    for k in labels:
        if k=='counterfactual':z=eval_cf(w,a)
        else:
            n,h,kind=k.split('-',2);z=eval_bank(w,int(n),int(h),kind,d['eval'][k]['N'],a)
        ref=d['eval'][k];mismatches={}
        for field,val in z.items():
            if field=='expected':
                diff=max(diff,abs(val-ref[field]))
                if abs(val-ref[field])>=1e-4:mismatches[field]=[val,ref[field]]
            elif val!=ref[field]:mismatches[field]=[val,ref[field]]
        if mismatches:rows[k]=mismatches
    return dict(path=path.name,panels=len(labels),max_probability_difference=diff,mismatches=rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--dir',type=Path,required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    files=sorted(a.dir.glob('prefix-*.json'))+sorted(a.dir.glob('suffix-*.json'))
    assert len([p for p in files if p.name.startswith('prefix-')])==12
    records=[json.loads(p.read_text()) for p in files]
    forks=[r for r in records if r.get('qualified')]
    assert len(records)==12+len(forks)*4
    for r in records:
        cnt=r['counts'];assert cnt['attempts']==cnt['updates']*192
        assert 0<=cnt['wins']<=cnt['attempts']
        assert 0<=cnt['mixed']<=cnt['updates']*24
        assert cnt['attention_pair_ticks']==cnt['node_ticks']*9
    for f in forks:
        rows=[r for r in records if r.get('obj') and r['arch']==f['arch'] and r['source']==f['source'] and r['seed']==f['seed']]
        assert len(rows)==4 and len({r['fork'] for r in rows})==1 and rows[0]['fork']==f['fork']
        for k in ('updates','attempts','data_digest','noise_digest','action_digest','node_ticks','attention_pair_ticks'):
            assert len({r['counts'][k] for r in rows})==1,(f['arch'],f['seed'],k)
    with ProcessPoolExecutor(a.workers) as pool:out=list(pool.map(audit_one,files))
    print(json.dumps(dict(records=len(records),qualified=len(forks),panel_replays=sum(r['panels'] for r in out),
        max_probability_difference=max(r['max_probability_difference'] for r in out),
        mismatches=[r for r in out if r['mismatches']]),indent=2))
if __name__=='__main__':main()
