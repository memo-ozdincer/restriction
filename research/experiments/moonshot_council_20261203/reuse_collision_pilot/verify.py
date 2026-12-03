import json,numpy as np
from pathlib import Path
P=Path(__file__).parent
def cyc(f,k):
 n=len(f);y=np.empty_like(f);seen=set()
 for i in range(n):
  if i in seen:continue
  a=[];j=i
  while j not in seen:seen.add(j);a.append(j);j=int(f[j])
  assert j==i
  for u,x in enumerate(a):y[x]=a[(u+k)%len(a)]
 return y
z=np.load(P/'scale_raw.npz');out={}
for k in z.files:
 if not k.endswith('-f'):continue
 name=k[:-2];f=z[k];truth=z[name+'-truth'];pred=z[name+'-pred']
 assert all(np.array_equal(cyc(f,2**t),v) for t,v in enumerate(truth))
 assert all(len(set(a.tolist()))==len(a) for a in pred)
 out[name]=bool(np.array_equal(truth[-1],pred[-1]))
a=json.load(open(P/'scale.json'))
for r in a['rows']:
 p=f"{r['model']}-{r['kind']}-{r['bank']}-";v=[x for k,x in out.items() if k.startswith(p)];assert len(v)==r['n'] and sum(v)==r['complete']
sw=np.load(P/'swap_scale_raw.npz');ss=json.load(open(P/'swap_scale.json'));num=0
for k in sw.files:
 assert np.array_equal(sw[k],z[k+'-truth']);num+=1
assert num==192 and all(x['complete']==16 and x['all_stages']==16 for x in ss)
h=np.load(P/'horizon_raw.npz');hh=json.load(open(P/'horizon.json'));hn=0
for k in h.files:
 if not k.endswith('-f'):continue
 n=k[:-2];f=h[k];y=h[n+'-truth'];pr=h[n+'-pred'];assert all(np.array_equal(cyc(f,2**t),yy) for t,yy in enumerate(y));assert np.array_equal(y,pr)
 assert all((y[t]!=np.arange(len(f))).sum()>=512 for t in (20,32));hn+=1
assert hn==32 and all(x['all_stages']==16 for x in hh)
print(json.dumps(dict(base_scale_maps=len(out),swap_scale_exact_maps=num,swap_scale_all_nodes_verified=num*9*1024,horizon_exact_maps=hn,horizon_all_nodes_verified=hn*33*1024,independent_cycle_verifier=True),indent=2))
