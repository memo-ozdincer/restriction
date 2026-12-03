from pathlib import Path
import numpy as np,json,itertools
P=Path(__file__).resolve().parent;out={};digests=set();perm=np.asarray(list(itertools.permutations(range(8))),np.int16)
for d in sorted(P.iterdir()):
 if not (d/'report.json').exists():continue
 r=json.load(open(d/'report.json'));z=np.load(d/'all_actions.npz');f=z['f'];a=z['actions'];rw=z['reward'];ln=z['lengths'];n=f.shape[-1];digests.add((r['source'],r['root_sha'],r['uniform_sha']));y=np.stack((f,np.take_along_axis(f,f,axis=-1)),1)
 active=np.arange(a.shape[3])[None,None,None,:]<ln[...,None]
 assert np.array_equal(rw.astype(bool),active&(a==y[...,None,:]).all(-1))
 assert np.all(a[~active]==255)
 assert np.all(rw.sum(-1)<=1)
 found=rw.any(-1);assert np.all((ln==128)|found)
 assert np.all(rw[np.where(found)[0],np.where(found)[1],np.where(found)[2],ln[found]-1]==1)
 if d.name!='T4-stop':
  for t,p,i in zip(*np.where(ln>1)):
   v=a[t,p,i,:int(ln[t,p,i])];assert len(set(map(tuple,v)))==len(v)
 if d.name.startswith('legal'):
  assert np.all(np.sort(a[active],axis=1)==np.arange(n))
 q=np.load(d/'snaps.npz');ordered=0
 for k in q.files:
  if not k.endswith('_logits'):continue
  x=k[:-7];l=q[k].astype(float);ac=q[x+'_actions'];length=q[x+'_lengths']
  for i in range(len(l)):
   v=ac[i,:length[i]];actual=l[i,np.arange(n)[None,:],v].sum(1)
   if d.name=='legal-topk':
    s=l[i,np.arange(n)[None,:],perm].sum(1);assert np.allclose(actual,np.sort(s)[::-1][:len(actual)],rtol=0,atol=1e-10)
    ordered+=len(actual)
   elif d.name=='full-topk':
    assert np.all(np.diff(actual)<=1e-10);ordered+=len(actual)
 e=np.load(d/'eval.npz');checks=0
 for k,v in r['eval'].items():
  if k.endswith('pair'):
   f=e[k+'_f'];g=e[k+'_g'];y=np.take_along_axis(f,f,axis=1);yy=np.take_along_axis(g,g,axis=1)
   assert np.array_equal(y,e[k+'_y']) and np.array_equal(yy,e[k+'_yy']);assert int(((e[k+'_a']==y).all(1)&(e[k+'_b']==yy).all(1)).sum())==v;checks+=y.size+yy.size
  else:
   f=e[k+'_f'];p=int(k.split('-')[1]);y=f if p==1 else np.take_along_axis(f,f,axis=1)
   assert np.array_equal(y,e[k+'_y']);assert int((e[k+'_pred']==y).all(1).sum())==v;checks+=y.size
 hist=json.load(open(d/'history.json'));first=next((i for i,x in enumerate(hist) if x[1]['nonidentity_roots']>0),None)
 p2proposals_before=sum(x[1]['proposals'] for x in hist[:first+1]) if first is not None else None
 qfirst=next((i for i,x in enumerate(hist) if x[1]['q_nonidentity'] is not None and x[1]['q_nonidentity']>=.90),None)
 out[d.name]=dict(proposals=int(active.sum()),successful_roots=int(found.sum()),ordered_snapshot_candidates=ordered,heldout_labels=checks,first_nonidentity_update=first,first_nonidentity_p2_proposals=p2proposals_before,first_batch_q_ge_90_update=qfirst)
 assert out[d.name]['proposals']==r['physical_proposals'];print(d.name,out[d.name],flush=True)
assert len(digests)==1
(P/'verified.json').write_text(json.dumps(dict(matched_digests=True,arms=out),indent=2)+'\n')
