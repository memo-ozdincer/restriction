from pathlib import Path
import numpy as np,json
ROOT=Path(__file__).parent
def scalar(f):
 B,L,n=f.shape;y=np.empty((B,n),int)
 for b in range(B):
  for i in range(n):
   v=i
   for t in range(L):v=int(f[b,t,v])
   y[b,i]=v
 return y
def verify_schedule(groups,L):
 active={i:(i,i+1) for i in range(L)}
 for group in groups:
  used=set()
  for q,v,k in group:
   assert q in active and v in active and q!=v and q not in used and v not in used and k not in active
   assert active[q][1]==active[v][0]
   used.update((q,v));active[k]=(active[q][0],active[v][1])
  for x in used:active.pop(x)
 assert list(active.values())==[(0,L)] and sum(map(len,groups))==L-1
counts={}
res=ROOT/'gpu_1479514'
for p in sorted(res.glob('*_eval.npz')):
 a=np.load(p);r=json.load(p.with_suffix('.json').open());count=0
 for key,rows in r.items():
  y=scalar(a[key+'_f']);yy=scalar(a[key+'_g']);assert np.array_equal(y,a[key+'_y']) and np.array_equal(yy,a[key+'_yy']);assert (y!=yy).any(1).all()
  count+=y.size+yy.size;allok=np.ones(len(y),bool)
  for name,q in rows.items():
   if not isinstance(q,dict):continue
   pred=a[key+'_'+name+'_pred'];changed=a[key+'_'+name+'_changed'];ok=(pred==y).all(1);oq=(changed==yy).all(1)
   assert (q['exact'],q['changed'],q['both'],q['nodes'])==(int(ok.sum()),int(oq.sum()),int((ok&oq).sum()),int((pred==y).sum()))
   if name in ('balanced','random91822','random91823'):allok&=ok&oq
  assert rows['joint_bal_random']==int(allok.sum())
 counts[p.name]=count
samples={}
for p in sorted(res.glob('*_samples.json')):
 rows=json.load(p.open());count=0
 for r in rows:
  f=np.asarray(r['f']);y=scalar(f);assert np.array_equal(y,r['y']);verify_schedule(r['schedule'],f.shape[1]);count+=y.size
 counts[p.name]=count
 samples[p.stem]=rows
for i,(a,b,c) in enumerate(zip(samples['left_samples'],samples['balanced_samples'],samples['random_samples'])):
 for k in ('ix','ids','f','y'):assert a[k]==b[k]==c[k]
counts['exact_match_inputs_sampled_L8_updates']=len(samples['left_samples'])
(ROOT/'verified.json').write_text(json.dumps(counts,indent=2)+'\n');print(counts)
for d in sorted(ROOT.glob('audit_*')):
 if not d.is_dir():continue
 c=0
 for r in json.load((d/'report.json').open()):
  a=np.load(d/f"{r['kind']}_{r['seed']}.npz");f=a['f'];assert np.array_equal(scalar(f),a['y'])
  for node in r['records']:
   k=node['node'];lo,hi,_=node['interval'];truth=scalar(f[:,lo:hi]);assert np.array_equal(truth,a[f'{k}_truth']);c+=truth.size
 counts[d.name+'_node_labels']=c
(ROOT/'verified.json').write_text(json.dumps(counts,indent=2)+'\n');print(counts)
