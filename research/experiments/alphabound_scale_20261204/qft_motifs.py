import collections,itertools as it,json,time,sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from scale import graph,check_cert

def run(name):
 row=next(r for r in json.load(open('inputs.json')) if r['name']==name)
 n=row['n'];g=row['interactions'];gs=[x for x,_ in it.groupby(tuple(sorted(x)) for x in g)]
 assert gs==[(a,b) for b in range(1,n) for a in range(b)]
 nodes,edges=graph(n,g);idx={p:i for i,p in enumerate(nodes)};gt={p:i for i,p in enumerate(gs)}
 chains=collections.defaultdict(list);idata={}
 for i,(u,v,s,p,start,end) in enumerate(edges):
  chains[p].append(i);idata[p,v]=len(chains[p])
 for p in chains:idata[p,0]=0
 def path(p,a,b):
  x,y=sorted((idata[p,a],idata[p,b]));return chains[p][x:y]
 def cycle(parts):
  e=tuple(sorted(i for p,a,b in parts for i in path(p,a,b)))
  assert len(set(e))==len(e)
  s=0;d=collections.Counter()
  for i in e:
   a,b,t,*_=edges[i];s^=t;d[a]+=1;d[b]+=1
  assert s==1 and all(x%2==0 for x in d.values())
  return e
 t=time.perf_counter();cycles=[]
 for a,b,c in it.combinations(range(n),3):
  U=idx[gt[a,b],c];V=idx[gt[a,c],b];W=idx[gt[b,c],a]
  cycles.append(cycle([((b,c),U,V),((a,b),V,W),((a,c),W,U)]))
  cycles.append(cycle([((a,b),0,V),((b,c),0,V)]))
 f=json.load(open('fallback_out/'+name+'.json'))
 cycles=sorted(set(cycles)|{tuple(c) for c,w in f['certificate']})
 rr=np.repeat(np.arange(len(cycles)),[len(x) for x in cycles])
 cc=np.concatenate([np.array(c,dtype=np.int64) for c in cycles])
 A=csr_matrix((np.ones(len(rr),dtype=np.int8),(rr,cc)),shape=(len(cycles),len(edges)))
 setup=time.perf_counter()-t;print(name,'motif count',len(cycles),'nnz',len(rr),'setup',setup,flush=True)
 lp=linprog(-np.ones(len(cycles)),A_ub=A.T,b_ub=np.ones(len(edges)),bounds=(0,None),method='highs',options={'time_limit':60,'threads':1})
 if lp.x is None:
  print(name,'FAIL',lp.message,flush=True);return
 w=np.floor(np.maximum(lp.x,0)*1e6+1e-5).astype(np.int64)
 den=max(1000000,int((A.T@w).max()));cert=[(c,int(v)) for c,v in zip(cycles,w) if v]
 lb,num=check_cert(len(nodes),edges,cert,den)
 assert lb<=f['abstract']
 out=dict(name=name,n=n,lower=lb,abstract=f['abstract'],route=f['decoded'],certificate=cert,den=den,numerator=num,seconds=time.perf_counter()-t,setup=setup,cycles=len(cycles),nnz=len(rr),lp_status=int(lp.status))
 print({k:v for k,v in out.items() if k!='certificate'},flush=True)
 Path(name+'-motifs.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':run(sys.argv[1])
