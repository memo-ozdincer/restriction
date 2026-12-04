"""Exact finite-pool selection curves, no simulated optimization or learned fit."""
from pathlib import Path
from math import comb, floor
from collections import defaultdict
from itertools import combinations
import gzip,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
E=P.parents[2]/'experiments'
files=['consequence_circuit/portfolio_rows.json.gz','consequence_circuit/fresh.json.gz','consequence_circuit/five.json.gz','selection_transfer_tours/clustered.json.gz','selection_transfer_tours/uniform.json.gz']
def read(f):return json.load(gzip.open(E/f,'rt'))
g=read(files[0]);f=read(files[1]);c=read(files[2])
compiled={(r['panel'],r['root'],r['proposal']):len(r['retime']['seq']) for r in c['rows']}
def circuits(name,raw):
 out=[]
 for i,rows in enumerate(raw):
  row=[]
  for j,r in enumerate(rows):
   good=r.get('solved',r.get('status')=='solved')
   assert good==((name,i,j) in compiled)
   row.append((len(r['seq']),compiled[name,i,j]) if good else (100,100))
  assert len(row)==50
  out.append(row)
 return np.asarray(out,float)
data={'Gold8':circuits('gold',[g[i*50:i*50+50] for i in range(100)]),'Fresh GL8':circuits('fresh',f['cells']['50']['rows'])}
for name,file in [('Clustered TSP50',files[3]),('Uniform TSP50',files[4])]:
 data[name]=np.array([[(x[0],x[1]) for x in row['50']] for row in read(file)['rows']])
def expected(pool,k,after):
 # Uniform subset, then random uniform tie among minimal score. Permutation of equal entries doesn't change expected winner after averaging.
 key=pool[:,1] if after else pool[:,0]
 idx=np.argsort(key,kind='stable');s=key[idx];v=pool[idx,1].copy()
 for x in np.unique(s):v[s==x]=np.mean(v[s==x])
 n=len(v);w=np.array([comb(n-i-1,k-1)/comb(n,k) if n-i>=k else 0 for i in range(n)])
 return float(w@v)
toy=np.array([[1.,3.],[1.,2.],[2.,1.],[3.,4.]])
for k in range(1,5):
 for after in [False,True]:
  vals=[]
  for sub in combinations(toy,k):
   t=np.array(sub);s=t[:,1] if after else t[:,0];vals.append(t[s==s.min(),1].mean())
  assert abs(expected(toy,k,after)-np.mean(vals))<1e-12
out={}
rgrid=np.r_[0,np.geomspace(.01,20,120)]
fig,axs=plt.subplots(2,2,figsize=(10,6.5),layout='constrained')
for (name,arr),ax in zip(data.items(),axs.flat):
 raw50=np.array([expected(p,50,False) for p in arr]);opt50=np.array([expected(p,50,True) for p in arr])
 inv=[np.min(p[p[:,0]==p[:,0].min(),1])>p[:,1].min()+1e-9 for p in arr]
 curves=[]
 for r in rgrid:
  k=max(1,min(50,floor((50+r)/(1+r)+1e-10)))
  q=np.array([expected(p,k,True) for p in arr])
  curves.append(dict(cost_ratio=float(r),k=k,mean=float(q.mean()),mean_relative_gap=float((q/raw50-1).mean())))
 ax.plot(rgrid[1:],[100*z['mean_relative_gap'] for z in curves[1:]],color='#146b8c',lw=2)
 ax.axhline(0,color='#333',ls='--',lw=1);ax.set_xscale('log');ax.set_title(f'{name} · {sum(inv)}/{len(inv)} strict inversions');ax.set_xlabel('Finisher / generation cost per draft');ax.set_ylabel('Compiled quality gap (%)\nnegative favors compile-all')
 out[name]=dict(roots=len(arr),raw50_finished_mean=float(raw50.mean()),opt50_mean=float(opt50.mean()),strict_inverting_roots=int(sum(inv)),curves=curves,invalid=int((arr[:,:,0]==100).sum()) if 'TSP' not in name else 0)
fig.suptitle('Equal nominal budget: select raw from 50, or finish a smaller subset',fontsize=14)
fig.savefig(P/'finite_pool_cost_curves.pdf');fig.savefig(P/'finite_pool_cost_curves.png',dpi=180)
(P/'finite_pool_results.json').write_text(json.dumps({'sha256':{f:hashlib.sha256((E/f).read_bytes()).hexdigest() for f in files},'domains':out},indent=2)+'\n')
for name,d in out.items():print(name,d['roots'],d['strict_inverting_roots'],d['raw50_finished_mean'],d['opt50_mean'],d['invalid'])
