from pathlib import Path
import json,itertools
import numpy as np
P=Path(__file__).resolve().parent
def scalar(f,p):
 y=np.empty_like(f)
 for j,ff in enumerate(f):
  for i in range(len(ff)):
   q=i
   for _ in range(p):q=int(ff[q])
   y[j,i]=q
 return y
def adv(r,exact):
 if exact:
  g=r.reshape(len(r),2,r.shape[1]//2).astype(float);u=g[:,:,::-1].cumsum(2)[:,:,::-1];return ((u-u[:,::-1])/(r.shape[1]//2)).reshape(r.shape)
 q=r.astype(float);return (q-q.mean(1,keepdims=True))/(q.std(1,keepdims=True)+1e-8)
def duplicate_count(a,r):
 # count repeat failed outputs per history, independent deterministic reward equivalence
 n=a.shape[-1];c=(a.astype(np.int64)*n**np.arange(n)).sum(-1);s=c.reshape(-1,64);q=r.reshape(-1,64)
 s=np.where(q, n**n+np.arange(64),s);z=np.sort(s,axis=1);return int((z[:,1:]==z[:,:-1]).sum())
def all_duplicate(a):
 n=a.shape[-1];s=(a.astype(np.int64)*n**np.arange(n)).sum(-1).reshape(-1,64);z=np.sort(s,axis=1);return int((z[:,1:]==z[:,:-1]).sum())
def explicit(z,u,a,mar,r,mode,temp):
 # independent brute complete distribution audit, not used for training.
 n=z.shape[-1];out=np.array(list(itertools.product(range(n),repeat=n)));score=(z[np.arange(n),out]/temp).sum(1);blocked=set()
 for k in range(len(a)):
  if k%64==0:blocked.clear()
  ok=np.array([tuple(x) not in blocked for x in out]);x=out[ok];s=score[ok];q=np.exp(s-s.max());q/=q.sum();mm=np.zeros((n,n))
  for i in range(n):
   mm[i]=np.bincount(x[:,i],weights=q,minlength=n)
  assert np.allclose(mm,mar[k],atol=1e-9,rtol=1e-9)
  for i in range(n):
   vals=np.bincount(x[:,i],weights=q,minlength=n);vals/=vals.sum();vv=int((u[k,i]>vals.cumsum()).sum());assert vv==int(a[k,i]);keep=x[:,i]==vv;x=x[keep];q=q[keep]
  if mode==2 or mode==1 and not r[k]:blocked.add(tuple(a[k]))
def main():
 summary={}
 for d in sorted(P.iterdir()):
  if d.name not in ('failure-IS','ordinary-IS','failure-GRPO'):continue
  rep=json.loads((d/'report.json').read_text());hist=json.loads((d/'history.json').read_text());kind=1 if d.name.startswith('failure') else 0;temp=4 if d.name=='T4' else 1
  z=np.load(d/'all_actions.npz');f=z['f'];a=z['actions'];r=z['reward'];gt=np.stack((f,np.take_along_axis(f,f,axis=-1)),1)
  assert np.array_equal(r,(a==gt[:,:,:,None]).all(-1));dups=duplicate_count(a,r);adup=all_duplicate(a)
  if kind in (1,2):assert dups==0
  if kind==2:assert adup==0
  assert int(r.sum())==sum(q['success'] for q in rep['totals'])
  snap=np.load(d/'snaps.npz');checked=0
  for t in (0,49,99,249,499):
   for p in (0,1):
    k=f'{t}_{p}';aa=snap[k+'_actions'];rr=snap[k+'_rewards'];mm=snap[k+'_marg'];zz=snap[k+'_logits'];u=snap[k+'_uniform'];native=np.exp(zz.astype(float)-zz.max(-1,keepdims=True));native/=native.sum(-1,keepdims=True)
    if d.name.endswith('-IS'):
     v=rr.astype(float)*np.exp(snap[k+'_logmass']);gm=native[:,None]
    else:
     v=adv(rr,False);gm=mm
    g=((gm-np.eye(aa.shape[-1])[aa])*v[:,:,None,None]).sum(1)/(2*rr.size*temp)
    assert np.allclose(v,snap[k+'_adv'],atol=1e-8);assert np.allclose(g,snap[k+'_gradient'],atol=1e-10);assert np.array_equal(a[t,p],aa) and np.array_equal(r[t,p],rr)
    if t in (0,499) and p==1 and kind in (1,2):
     explicit(zz[0].astype(float),u[0],aa[0],mm[0],rr[0],kind,temp);checked+=len(aa[0])
  ev=np.load(d/'eval.npz');lab=0
  for k in ev.files:
   if not k.endswith('_f'):continue
   base=k[:-2];f=ev[k]
   if base.endswith('-pair'):
    y=scalar(f,2);yy=scalar(ev[base+'_g'],2);assert np.array_equal(y,ev[base+'_y']) and np.array_equal(yy,ev[base+'_yy'])
    assert ((ev[base+'_a']==y).all(1)&(ev[base+'_b']==yy).all(1)).sum()==rep['eval'][base];lab+=2*f.size
   else:
    n,p,kind0=base.split('-');y=scalar(f,int(p));assert np.array_equal(y,ev[base+'_y'])
    assert (ev[base+'_pred']==y).all(1).sum()==rep['eval'][base];lab+=f.size
  summary[d.name]=dict(all_verified_complete_maps=int(r.size),duplicate_failed=dups,all_duplicate=adup,explicit_n6_conditional_rows=checked,eval_labels=lab)
 (P/'verified-IS.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
if __name__=='__main__':main()
