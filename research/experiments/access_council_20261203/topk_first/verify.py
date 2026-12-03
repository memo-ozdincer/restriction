from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent
z=np.load(P/'result/all_actions.npz');r=json.load(open(P/'result/report.json'));a=z['actions'];rw=z['reward'];ln=z['lengths'];f=z['f'];ids=z['ids'];n=f.shape[-1]
count=0;stops=0
for t in range(len(f)):
 y=np.stack((f[t],np.take_along_axis(f[t],f[t],axis=1)))
 for p in range(2):
  for i in range(len(f[t])):
   k=int(ln[t,p,i]);q=a[t,p,i,:k];rr=rw[t,p,i,:k];assert np.array_equal(rr,(q==y[p,i]).all(-1))
   assert len(set(map(tuple,q)))==k and np.all(a[t,p,i,k:]==255) and not rw[t,p,i,k:].any()
   assert not rr[:-1].any() and (rr[-1] or k==128);count+=k;stops+=int(rr.sum())
assert count==r['physical_proposals']
q=np.load(P/'result/snaps.npz');arr=np.indices([n]*n).reshape(n,-1).T;c=0
for k in q.files:
 if not k.endswith('_logits'):continue
 x=k[:-7];l=q[k].astype(float);ac=q[x+'_actions'];length=q[x+'_lengths']
 for i in range(len(l)):
  v=l[i,np.arange(n)[None,:],arr].sum(1);observed=l[i,np.arange(n)[None,:],ac[i,:length[i]]].sum(1)
  assert np.allclose(observed,np.sort(v)[::-1][:len(observed)],rtol=0,atol=1e-10)
  c+=len(observed)
e=np.load(P/'result/eval.npz');checks=0
for k,v in r['eval'].items():
 if k.endswith('pair'):
  f=e[k+'_f'];g=e[k+'_g'];y=np.take_along_axis(f,f,axis=1);yy=np.take_along_axis(g,g,axis=1)
  assert np.array_equal(y,e[k+'_y']) and np.array_equal(yy,e[k+'_yy']);assert int(((e[k+'_a']==y).all(1)&(e[k+'_b']==yy).all(1)).sum())==v;checks+=y.size+yy.size
 else:
  f=e[k+'_f'];p=int(k.split('-')[1]);y=f if p==1 else np.take_along_axis(f,f,axis=1)
  assert np.array_equal(y,e[k+'_y']);assert int((e[k+'_pred']==y).all(1).sum())==v;checks+=y.size
sib=P.parent/'rl/failure-stop/report.json'
s=json.load(open(sib));assert r['source']==s['source'] and r['root_sha']==s['root_sha'] and r['uniform_sha']==s['uniform_sha']
out=dict(proposals=count,successful_roots=stops,exhaustive_order_verified=c,heldout_labels=checks,source_root_uniform_hashes_match=True)
(P/'verified.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
