from pathlib import Path
import sys,json,gzip,time,hashlib
import numpy as np
P=Path(__file__).resolve().parent
COUNCIL=P.parent; SRC=COUNCIL.parent/'latent_block_schedule_20261202'
sys.path.insert(0,str(SRC)); import base_audit as a
WEIGHTS=SRC/'trajectory/results/pointer'
N=256; C=16

def build(rng,n,h,cut,mode):
    x=np.zeros((N,n+1,2*C+1),np.float32);z=x.copy();ys=[];zs=[]
    for i in range(N):
        ids=rng.choice(C,n,replace=False); old=ids.copy(); new=old.copy()
        if mode=='past':
            while np.array_equal(old,new):new[1:cut]=rng.permutation(old[1:cut])
        elif mode=='future':
            while new[h]==old[h]:new[cut+1:]=rng.permutation(old[cut+1:])
        perm=rng.permutation(n); slot=ids[perm];slot2=slot if mode!='row' else rng.permutation(slot)
        for arr,order,slots in ((x,old,slot),(z,new,slot2)):
            d=dict(zip(order,np.roll(order,-1)));arr[i,0,order[0]]=1;arr[i,0,-1]=1
            for j,k in enumerate(slots,1):arr[i,j,k]=1;arr[i,j,C+d[k]]=1
        ys.append(old[1:h+1]);zs.append(new[1:h+1])
    y=np.array(ys);q=np.array(zs)
    def oracle(x):
        f=np.full((N,C),-1,np.int64); f[np.arange(N)[:,None],x[:,1:,:C].argmax(-1)]=x[:,1:,C:2*C].argmax(-1);v=x[:,0,:C].argmax(-1);out=[]
        for _ in range(h):v=f[np.arange(N),v];out.append(v.copy())
        return np.stack(out,1)
    assert np.array_equal(oracle(x),y) and np.array_equal(oracle(z),q)
    assert np.array_equal(y[:,cut-1],q[:,cut-1])
    if mode=='past':assert np.all((y[:,:cut-1]!=q[:,:cut-1]).any(1)) and np.array_equal(y[:,cut-1:],q[:,cut-1:])
    elif mode=='future':assert np.array_equal(y[:,:cut],q[:,:cut]) and np.all(y[:,-1]!=q[:,-1])
    else:assert np.array_equal(y,q)
    return x,z,y,q

def step(w,q,rows):return a.block(w,q,np.concatenate((q,rows),1))
def logits(w,q):return a.linear(w,a.norm(w,q[:,0],'final'),'out')
def run(w,q,rows,h):
    traj=[];qs=[q]
    for _ in range(h):q=step(w,q,rows);qs.append(q);traj.append(logits(w,q))
    return qs,np.stack(traj,1)
def native(w,x,h):return run(w,a.linear(w,x[:,:1],'enc'),a.linear(w,x[:,1:],'enc'),h)
def cnt(m):return int(m.sum())
def eval_one(w,x,z,y,q,h,cut):
    ra=a.linear(w,x[:,1:],'enc');rb=a.linear(w,z[:,1:],'enc');qa,la=native(w,x,h);qb,lb=native(w,z,h)
    pa=la.argmax(-1);pb=lb.argmax(-1)
    # independent identity reconstruction tests
    _,diag=run(w,qb[cut],rb,h-cut);assert np.array_equal(diag.argmax(-1),pb[:,cut:])
    _,c=run(w,qa[cut],rb,h-cut);_,d=run(w,qb[cut],ra,h-cut)
    fresh=np.zeros_like(z[:,:1]);fresh[np.arange(N),0,q[:,cut-1]]=1;fresh[:,0,-1]=1
    _,oracleB=run(w,a.linear(w,fresh,'enc'),rb,h-cut)
    aa=pa==y;bb=pb==q;cc=c.argmax(-1)==q[:,cut:];dd=d.argmax(-1)==y[:,cut:];oo=oracleB.argmax(-1)==q[:,cut:]
    both=aa[:,-1]&bb[:,-1];whole=aa.all(1)&bb.all(1);boundary=aa[:,cut-1]&bb[:,cut-1];fail=~aa[:,-1]&~bb[:,-1]
    damage=both&~cc[:,-1];rescue=fail&cc[:,-1]
    m=dict(nativeA=cnt(aa[:,-1]),nativeB=cnt(bb[:,-1]),both=cnt(both),whole=cnt(whole),boundary=cnt(boundary),crossAB=cnt(cc[:,-1]),crossBA=cnt(dd[:,-1]),oracleB=cnt(oo[:,-1]),damage=cnt(damage),damage_boundary=cnt(damage&boundary),damage_whole=cnt(whole&~cc[:,-1]),damage_oracle_correct=cnt(damage&oo[:,-1]),rescue=cnt(rescue),rescue_boundary=cnt(rescue&boundary),nativePrefixAgree=cnt((pa[:,:cut]==pb[:,:cut]).all(1)),queryL2_mean=float(np.linalg.norm(qa[cut]-qb[cut],axis=-1).mean()),logitMaxDifference=float(np.max(np.abs(la-lb))))
    raw=dict(a=pa.tolist(),b=pb.tolist(),crossAB=c.argmax(-1).tolist(),crossBA=d.argmax(-1).tolist(),oracleB=oracleB.argmax(-1).tolist(),boundaryL2=np.linalg.norm(qa[cut]-qb[cut],axis=-1).ravel().tolist())
    return m,raw

def main():
    ts=time.time();rng=np.random.default_rng(831648);out=[];detail=[];banks={}
    for n,h,cut in ((8,4,3),(16,15,4),(16,15,7),(16,15,10)):
      for mode in ('past','future','row'):
        x,z,y,q=build(rng,n,h,cut,mode);key=f'{n}-{h}-{cut}-{mode}';banks[key]=dict(x=x.tolist(),z=z.tolist(),y=y.tolist(),q=q.tolist(),sha256=hashlib.sha256(x.tobytes()+z.tobytes()+y.tobytes()+q.tobytes()).hexdigest())
        for file in sorted(WEIGHTS.glob('*.json')):
          r=json.loads(file.read_text());w=a.load_pt(file.with_suffix('.pt'))
          for ck in ('t0','t600'):
            assert a.digest(w[ck])==r['hashes'][ck]
            m,raw=eval_one(w[ck],x,z,y,q,h,cut)
            out.append(dict(bank=key,file=file.stem,ck=ck,**m));detail.append(dict(bank=key,file=file.stem,ck=ck,**raw))
        print(key,flush=True)
    manifest=dict(seconds=time.time()-ts,numpy=np.__version__,plan_sha256=hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest(),src_sha256=hashlib.sha256((SRC/'base_audit.py').read_bytes()).hexdigest(),weights={f.stem:hashlib.sha256(f.read_bytes()).hexdigest() for f in WEIGHTS.glob('*.pt')})
    (P/'results.json').write_text(json.dumps(dict(manifest=manifest,rows=out),indent=2)+'\n')
    with gzip.GzipFile(P/'raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(banks=banks,rows=detail),separators=(',',':')).encode())
if __name__=='__main__':main()
