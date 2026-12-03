import sys,json,math,itertools,time,hashlib
from pathlib import Path
import numpy as np,torch
P=Path(__file__).resolve().parent;R=P.parent/'rl';sys.path.insert(0,str(R))
import baseline as b
from sample import run
def logsumexp(x,axis=-1):
 m=x.max(axis=axis,keepdims=True);return m.squeeze(axis)+np.log(np.exp(x-m).sum(axis=axis))
def main():
 torch.set_num_threads(1);m=b.Model('static-key');ck=torch.load(R/'source.pt',weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert b.sh(m)==ck['model_hash'];saved=np.load(R/'gate_raw.npz');raw={};out={}
 for n in (6,8):
  if n==6:ids,f,y,l=(saved[f'6_{k}'] for k in ('ids','f','y','logits'));l=l[:,1]
  else:
   ids,f,y=b.gen(np.random.default_rng(661015+n),128,n,2)
   with torch.no_grad():l=m(torch.from_numpy(b.xbits(ids,f)),1).numpy()
  p=np.asarray(list(itertools.permutations(range(n))),np.int16);idx={tuple(a):i for i,a in enumerate(p)};truth=np.array([idx[tuple(a)] for a in y]);s=l.astype(np.float64);s-=logsumexp(s,axis=-1)[...,None]
  logw=np.stack([s[i,np.arange(n)[None,:],p].sum(1) for i in range(128)])
  lm=logsumexp(logw);logq=logw-lm[:,None];lptrue=logw[np.arange(128),truth];qtrue=np.exp(logq[np.arange(128),truth]);rank=(logw>lptrue[:,None]).sum(1)+1
  non=(y!=np.arange(n)).any(1);rng=np.random.default_rng(99000+n);modes={}
  for T in (1,4):
   zz=logw/T;zz-=logsumexp(zz)[:,None];q=np.exp(zz);q/=q.sum(1,keepdims=True)
   a=np.stack([rng.choice(len(p),128,p=q[i]) for i in range(128)]);rw=a==truth[:,None];modes[f'legal-iid-T{T}']=dict(hits=int(rw[non].sum()),roots=int(rw[non].any(1).sum()),first64=int(rw[non,:64].any(1).sum()))
   raw[f'{n}-legal-iid-T{T}']=a
  # Gumbel-top-k exact without replacement, no outcome label enters scores.
  g=rng.gumbel(size=logw.shape);order=np.argsort(-(logw+g),axis=1)[:,:128];rw=order==truth[:,None]
  modes['legal-unique-first']=dict(hits=int(rw[non].sum()),roots=int(rw[non].any(1).sum()),first64=int(rw[non,:64].any(1).sum()))
  raw[f'{n}-legal-unique']=order
  modes['legal-topk-first']=dict(roots=int(((rank<=128)&non).sum()),first64=int(((rank<=64)&non).sum()))
  if n==8:
   u=np.random.default_rng(661115+n).random((128,128,n))
   for mode,T,name in [(0,1,'full-iid-T1'),(0,4,'full-iid-T4'),(1,1,'full-failure')]:
    a,mm,rw,q,c=run(l,u,y,mode,T);modes[name]=dict(hits=int(rw[non].sum()),roots=int(rw[non].any(1).sum()),first64=int(rw[non,:64].any(1).sum()));raw[f'{n}-{name}']=a
  else:
   for name in ('ordinary','T4','failure'):
    rw=saved[f'6-2-{name}_reward'];modes['full-'+name]=dict(hits=int(rw[non].sum()),roots=int(rw[non].any(1).sum()),first64=int(rw[non,:64].any(1).sum()))
  raw[f'{n}-ids']=ids;raw[f'{n}-f']=f;raw[f'{n}-target']=y;raw[f'{n}-permutations']=p;raw[f'{n}-logits']=l;raw[f'{n}-logmass']=lm;raw[f'{n}-rank']=rank;raw[f'{n}-qtrue']=qtrue
  out[str(n)]=dict(nonidentity=int(non.sum()),legal_permutation_count=len(p),median_legal_mass=float(np.median(np.exp(lm[non]))),median_native_p=float(np.median(np.exp(lptrue[non]))),median_legal_conditional_p=float(np.median(qtrue[non])),median_legal_rank=float(np.median(rank[non])),modes=modes)
  print(n,out[str(n)],flush=True)
 (P/'results.json').write_text(json.dumps(out,indent=2)+'\n');np.savez_compressed(P/'raw.npz',**raw)
if __name__=='__main__':main()
