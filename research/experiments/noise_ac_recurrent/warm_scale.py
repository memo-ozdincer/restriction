import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np, json, hashlib, time, multiprocessing as mp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from scipy.sparse import csr_matrix
from graph import *
import run
b=run.b
D=Path('warm_results')
def p_forward(p,s,ticks,begin=None):
 x=b.F[s].astype('f');base=x@p.w[0]+p.w[1];h=np.zeros((len(s),32),'f') if begin is None else begin.copy()
 for _ in range(ticks):h=np.tanh(base+h@p.w[4])
 logits=h@p.w[2]+p.w[3];logits[b.T[s]<0]=-1e9;z=np.exp(logits-logits.max(1,keepdims=True));return z/z.sum(1,keepdims=True)
def graph12():
 st=[ROOT];ids={ROOT:0};rows=[]
 for p in st:
  row=[]
  for a in range(A):
   q=action(p,a)
   if length(q)>12 or max(map(len,q))>10:row.append(-1);continue
   j=ids.get(q)
   if j is None:
    j=len(st);ids[q]=j;st.append(q)
    if len(st)>2500000:raise RuntimeError('preregistered cap exceeded')
   row.append(j)
  rows.append(row)
 t=np.array(rows,np.int32);l=np.array([length(p) for p in st],np.int16)
 for a in range(A):
  g=t[:,a]>=0;assert np.array_equal(t[t[g,a],a^1],np.arange(len(st))[g])
 return st,t,l,ids
def dist_goals(T,L):
 from scipy.sparse.csgraph import shortest_path
 N=len(T);i=np.flatnonzero(T.ravel()>=0);P=csr_matrix((np.ones(len(i),'b'),(i//A,T.ravel()[i])),shape=(N,N))
 # BFS unweighted from goals; graph undirected. Use scipy dijkstra min_only.
 from scipy.sparse.csgraph import dijkstra
 return dijkstra(P,directed=False,indices=np.flatnonzero(L==2),unweighted=True,min_only=True).astype(int)
def cap12_bank(old_st,old_bank):
 import collections
 st,t,l,ids=graph12();mapped=np.array([ids[v] for v in old_st]);low=np.zeros(len(st),bool);low[mapped]=True;d=dist_goals(t,l);degree=(t>=0).sum(1);new=np.flatnonzero((l==11)&~low);print('cap12',len(st),'new barrier candidate count',len(new),flush=True)
 groups=collections.defaultdict(list)
 for i in new:groups[canon(st[i])].append(int(i))
 controls=collections.defaultdict(list)
 for i in np.flatnonzero((l==11)&low):controls[(d[i],degree[i])].append(int(i))
 # deterministic group selection sorted canonical bytes; pick shortest root that has matched control
 rs=[];used=set()
 for key,ix in sorted(groups.items()):
  cand=sorted(ix,key=lambda i:(d[i],i));found=None
  for i in cand:
   ok=[c for c in controls[(d[i],degree[i])] if c not in used]
   if ok:found=(i,ok[0]);break
  if found is None:continue
  i,j=found;used.add(j)
  for label,k in [('new_barrier',i),('matched_control',j)]:
   seq=path(t,d,k);assert length(replay(st[k],seq,12))==2
   rs.append(dict(root=k,label=label,split='test',distance=int(d[k]),degree=int(degree[k]),words=[w.decode() for w in st[k]],witness=seq))
  if len(rs)>=32:break
 for r in old_bank:
  if r['split']=='test':rs.append(dict(root=ids[old_st[r['root']]],label='old_'+r['label'],split='test'))
 return st,t,l,rs,dict(size=len(st),new_barriers=len(new),canonical_groups=len(groups),new_paired=len(rs)-len([r for r in old_bank if r['split']=='test']),transition_sha256=hashlib.sha256(t.tobytes()).hexdigest())
def audit(job):
 seed,mode,ticks,cap=job;p=run.Policy(seed)
 fn=D/f'{seed}-{mode}.npz'
 with np.load(fn) as z:p.w=[z[f'w{i}'] for i in range(5)]
 N=len(b.ST);i=np.flatnonzero(b.T.ravel()>=0);probs=np.concatenate([p_forward(p,np.arange(j,min(j+8192,N)),ticks) for j in range(0,N,8192)]).astype('d');probs/=probs.sum(1,keepdims=True);pm=csr_matrix((probs.ravel()[i],(i//A,b.T.ravel()[i])),shape=(N,N));goal=b.L==2;v=goal.astype('d')
 root=np.array([x['root'] for x in BANK],int);out={}
 for h in range(1,129):
  if h==64 and cap==11:
   rng=np.random.default_rng(9118);rr=np.repeat(root,128);pert=rng.uniform(-1,1,(len(rr),32)).astype('f');pp=p_forward(p,rr,ticks,pert).astype('d');pp/=pp.sum(1,keepdims=True);nxt=b.T[rr].clip(0);values=(pp*v[nxt]).sum(1).reshape(len(root),128);out['robust']=[dict(root=int(r),mean=float(values[j].mean()),min=float(values[j].min())) for j,r in enumerate(root)]
  v=pm@v;v[goal]=1
  if h in (32,64,128):out[str(h)]=[dict(**a,win=float(v[a['root']])) for a in BANK]
 fn=Path('warm_scale_results')/f'{cap}-{seed}-{mode}-{ticks}.json';fn.write_text(json.dumps(dict(seed=seed,mode=mode,ticks=ticks,cap=cap,eval=out)));print(cap,seed,mode,ticks,flush=True)
def main():
 global BANK
 Path('warm_scale_results').mkdir(exist_ok=True);b.ST,b.T,b.L=graph(11);b.BANK,b.D,b.LOW=make_bank(b.ST,b.T,b.L,11);b.F=b.encode(b.ST)
 ct={canon(b.ST[t['root']]):t for t in b.BANK if t['label']=='barrier'}
 BANK=[dict(root=t['root'],label=t['label'],split=t['split'],distance=t['distance']) for t in b.BANK]
 BANK+=[dict(root=int(i),label='nonrep',split='test') for i in np.flatnonzero((b.L==10)&(b.LOW<0)) if ct[canon(b.ST[i])]['split']=='test' and i!=ct[canon(b.ST[i])]['root']]
 jobs=[(s,m,t,11) for s in (42,43,44,45) for m in ('fork','ordinary','noise10','noise30','mlp') for t in (1,3,6,12)]
 with ProcessPoolExecutor(16,mp_context=mp.get_context('fork')) as ex:list(ex.map(audit,jobs))
 old_st=b.ST;old_bank=b.BANK
 try:b.ST,b.T,b.L,BANK,meta=cap12_bank(old_st,old_bank)
 except RuntimeError as e:
  Path('warm_scale_results/cap12_bank.json').write_text(json.dumps(dict(aborted=str(e))));return
 b.F=b.encode(b.ST);Path('warm_scale_results/cap12_bank.json').write_text(json.dumps(dict(meta=meta,bank=BANK),indent=2))
 jobs=[(s,m,t,12) for s in (42,43,44,45) for m in ('fork','ordinary','noise10','noise30','mlp') for t in (3,6)]
 with ProcessPoolExecutor(16,mp_context=mp.get_context('fork')) as ex:list(ex.map(audit,jobs))
if __name__=='__main__':main()
