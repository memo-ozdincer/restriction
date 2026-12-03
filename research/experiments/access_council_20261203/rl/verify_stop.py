from pathlib import Path
import json,itertools
import numpy as np
from verify import scalar
P=Path(__file__).resolve().parent
def explicit(z,u,a,r,kind,temp):
 n=z.shape[-1];out=np.array(list(itertools.product(range(n),repeat=n)));scores=(z[np.arange(n),out]/temp).sum(1);block=np.zeros(len(out),bool);codes=(out*n**np.arange(n-1,-1,-1)).sum(1)
 for k in range(len(a)):
  if k%64==0:block[:]=False
  x=out[~block];s=scores[~block];q=np.exp(s-s.max());q/=q.sum()
  for i in range(n):
   val=np.bincount(x[:,i],weights=q,minlength=n);val/=val.sum();v=int((u[k,i]>val.cumsum()).sum());assert v==int(a[k,i]);keep=x[:,i]==v;x=x[keep];q=q[keep]
  if kind and not r[k]:block[int((a[k]*n**np.arange(n-1,-1,-1)).sum())]=True
def main():
 summary={};reports=[]
 for mode in ('failure-stop','ordinary-stop','T4-stop'):
  d=P/mode;rep=json.loads((d/'report.json').read_text());reports.append(rep);kind=int(mode=='failure-stop');temp=4 if mode=='T4-stop' else 1
  z=np.load(d/'all_actions.npz');f=z['f'];a=z['actions'];r=z['reward'];length=z['lengths'];active=np.arange(128)[None,None,None,:]<length[...,None];gt=np.stack((f,np.take_along_axis(f,f,axis=-1)),1)
  assert np.array_equal(r,(a==gt[:,:,:,None]).all(-1)&active);assert np.array_equal(active,a[...,0]!=255);assert (r.sum(-1)<=1).all();ok=r.any(-1)
  assert (length[~ok]==128).all();assert np.array_equal(np.take_along_axis(r,length[...,None].astype(int)-1,axis=-1).squeeze(-1),ok)
  n=a.shape[-1];c=(a.astype(np.int64)*n**np.arange(n)).sum(-1).reshape(-1,64);bad=(active&~r.astype(bool)).reshape(-1,64);c=np.where(bad,c,n**n+np.arange(64));v=np.sort(c,axis=1);dups=int((v[:,1:]==v[:,:-1]).sum());
  if kind:assert dups==0
  assert int(length.sum())==rep['physical_proposals'];assert sum(x['rowdraws'] for x in rep['totals'])==n*rep['physical_proposals'];assert sum(x['successful_roots'] for x in rep['totals'])==int(ok.sum())
  snap=np.load(d/'snaps.npz');checks=0
  for t in (0,49,99,249,499):
   for p in (0,1):
    k=f'{t}_{p}';aa=snap[k+'_actions'];rr=snap[k+'_rewards'];ll=snap[k+'_lengths'];zz=snap[k+'_logits'].astype(float);scores=zz/temp;pr=np.exp(scores-scores.max(-1,keepdims=True));pr/=pr.sum(-1,keepdims=True);j=np.flatnonzero(rr.any(1));g=np.zeros_like(pr)
    g[j]=(pr[j]-np.eye(n)[aa[j,ll[j]-1]])/temp;assert np.allclose(g,snap[k+'_unnormalized_gradient'],atol=1e-10);assert np.array_equal(a[t,p],np.where(aa<0,255,aa).astype(np.uint8));assert np.array_equal(rr,r[t,p])
    if t in (0,499) and p==1:
     j=0;explicit(zz[j],snap[k+'_uniform'][j],aa[j,:ll[j]],rr[j,:ll[j]],kind,temp);checks+=int(ll[j])
  ev=np.load(d/'eval.npz');lab=0
  for k in ev.files:
   if not k.endswith('_f'):continue
   base=k[:-2];f=ev[k]
   if base.endswith('-pair'):
    y=scalar(f,2);yy=scalar(ev[base+'_g'],2);assert np.array_equal(y,ev[base+'_y']) and np.array_equal(yy,ev[base+'_yy'])
    assert ((ev[base+'_a']==y).all(1)&(ev[base+'_b']==yy).all(1)).sum()==rep['eval'][base];lab+=2*f.size
   else:
    n0,p,kind0=base.split('-');y=scalar(f,int(p));assert np.array_equal(y,ev[base+'_y'])
    assert (ev[base+'_pred']==y).all(1).sum()==rep['eval'][base];lab+=f.size
  summary[mode]=dict(actual_proposals=rep['physical_proposals'],first_success_roots=int(ok.sum()),duplicate_failed=dups,explicit_n6_conditional_rows=checks,eval_labels=lab)
 old=json.loads((P/'ordinary'/'report.json').read_text());assert all(r['root_sha']==old['root_sha'] and r['uniform_sha']==old['uniform_sha'] for r in reports)
 (P/'verified-stop.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
if __name__=='__main__':main()
