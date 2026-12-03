import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
import sys,json,hashlib,time,gzip,platform
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;S=P.parent.parent/'latent_block_schedule_20261202';sys.path.insert(0,str(S));import audit as aa;import base_audit as a
N=256

def edit(x,pairs):
 z=x.copy();keys=x[:,1:,:16].argmax(2)
 for i,(k,j) in enumerate(pairs):
  u=int(np.flatnonzero(keys[i]==k)[0])+1;v=int(np.flatnonzero(keys[i]==j)[0])+1
  z[i,[u,v],16:32]=z[i,[v,u],16:32]
 return z

def table(x):
 f=np.full((len(x),16),-1,int);f[np.arange(len(x))[:,None],x[:,1:,:16].argmax(2)]=x[:,1:,16:32].argmax(2);return f

def oracle(x,z,h,cut,mode):
 f,g=table(x),table(z);q=x[:,0,:16].argmax(1);out=[]
 for t in range(h):
  use=(t==cut if mode=='pulse' else t>=cut if mode=='permanent' else True if mode=='static' else False)
  q=(g if use else f)[np.arange(len(x)),q];assert np.all(q>=0);out.append(q.copy())
 return np.stack(out,1)

def run(w,x,z,h,cut,mode):
 q=a.linear(w,x[:,:1],'enc');r=a.linear(w,x[:,1:],'enc');rr=a.linear(w,z[:,1:],'enc');out=[]
 for t in range(h):
  use=(t==cut if mode=='pulse' else t>=cut if mode=='permanent' else True if mode=='static' else False)
  rows=rr if use else r;q=a.block(w,q,np.concatenate((q,rows),1));out.append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1))
 return np.stack(out,1)

def main():
 start=time.time();allrows=[];raw=[];banks=[]
 for n,h,kind,cut in [(8,4,'random',1),(16,15,'long',4),(16,15,'long',7)]:
  x,y=aa.bank(n,h,kind,N,5);f=table(x);q=y[:,cut-1];rng=np.random.default_rng(294023+n*100+h+cut);pairs=[];ir=[]
  for i,k in enumerate(q):
   avail=np.flatnonzero(f[i]>=0);other=avail[avail!=k];pairs.append([int(k),int(rng.choice(other))]);ir.append(rng.choice(other,2,replace=False).tolist())
  z=edit(x,pairs);zi=edit(x,ir);cases=[('native',x,'none'),('causal-pulse',z,'pulse'),('causal-permanent',z,'permanent'),('causal-static',z,'static'),('irrelevant-pulse',zi,'pulse')]
  truth={name:oracle(x,xx,h,cut,mode) for name,xx,mode in cases};assert np.array_equal(y,truth['native']) and np.array_equal(y,truth['irrelevant-pulse']);assert np.all(truth['causal-pulse'][:,cut:]!=y[:,cut:]);assert np.array_equal(truth['causal-pulse'][:,:cut],y[:,:cut]);key=f'{n}-{h}-{cut}'
  banks.append(dict(key=key,sha256=hashlib.sha256(x.tobytes()+z.tobytes()+zi.tobytes()).hexdigest(),start=x[:,0,:16].argmax(1).tolist(),function=f.tolist(),causal_swap=pairs,irrelevant_swap=ir,truth={k:v.tolist() for k,v in truth.items()}))
  for file in sorted((S/'trajectory/results/pointer').glob('*.json')):
   weights=a.load_pt(file.with_suffix('.pt'));ref=json.loads(file.read_text())
   for tick in (0,600):
    w=weights['t'+str(tick)];assert a.digest(w)==ref['hashes']['t'+str(tick)]
    pred={name:np.concatenate([run(w,x[ix],xx[ix],h,cut,mode) for ix in np.array_split(np.arange(N),4)]) for name,xx,mode in cases}
    orig=np.concatenate([aa.forward(w,xx,h,'rotate0') for xx in np.array_split(x,4)]).argmax(-1);assert np.array_equal(orig,pred['native']);native=(orig==y).all(1);cp=pred['causal-pulse'];acq=cp[:,cut]==truth['causal-pulse'][:,cut];before=np.all(cp[:,:cut]==y[:,:cut],1);scope=native&acq&before;final=cp[:,-1]==truth['causal-pulse'][:,-1];revert=cp[:,-1]==y[:,-1];irr=pred['irrelevant-pulse'];d=dict(bank=key,file=file.stem,tick=tick,native_whole=int(native.sum()),native_final=int((orig[:,-1]==y[:,-1]).sum()),edited_tick_correct=int(acq.sum()),conditions={k:dict(whole=int((v==truth[k]).all(1).sum()),final=int((v[:,-1]==truth[k][:,-1]).sum()),per_tick=(v==truth[k]).sum(0).tolist()) for k,v in pred.items()},scope=int(scope.sum()),scope_final=int((scope&final).sum()),scope_revert=int((scope&revert).sum()),scope_other_wrong=int((scope&~final&~revert).sum()),scope_whole=int((scope&(cp==truth['causal-pulse']).all(1)).sum()),irrelevant_spoils_native=int((native&~(irr==y).all(1)).sum()),scope_revert_indices=np.flatnonzero(scope&revert).tolist(),scope_final_indices=np.flatnonzero(scope&final).tolist())
    allrows.append(d);raw.append(dict(bank=key,file=file.stem,tick=tick,pred={k:v.tolist() for k,v in pred.items()}));print(key,file.stem,tick,'native',d['native_whole'],'scoped',d['scope'],'final',d['scope_final'],'revert',d['scope_revert'],flush=True)
 (P/'results.json').write_text(json.dumps(dict(platform=platform.platform(),wall_seconds=time.time()-start,source_sha256={str(p.relative_to(S)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [S/'audit.py',S/'base_audit.py']+list((S/'trajectory/results/pointer').glob('*.pt'))},rows=allrows),indent=2))
 with gzip.GzipFile(P/'traces.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(banks=banks,rows=raw),separators=(',',':')).encode())
if __name__=='__main__':main()
