import json,math,itertools as it,time
import numpy as np
from scipy.sparse import csc_matrix,hstack
from run import OLD,enumerate_cols,solve,stripped

class Engine:
 def __init__(self,k):
    self.k=k;self.p=list(it.combinations(range(k),2))
    perms=np.array(list(it.permutations(range(k))),dtype='int16')
    self.n=len(perms);self.order=perms[:,[a for a,b in self.p]]<perms[:,[b for a,b in self.p]]
    self.adj=[np.flatnonzero(abs(perms[:,a]-perms[:,b])==1) for a,b in self.p]
    self.neighbor=np.empty((self.n,k-1),dtype='int16')
    self.edge=np.empty((self.n,k-1),dtype='int16')
    index={tuple(p):i for i,p in enumerate(perms)}
    for i,pos in enumerate(perms):
      line=np.argsort(pos)
      for j in range(k-1):
        a,b=line[j:j+2];new=pos.copy();new[a],new[b]=new[b],new[a]
        self.neighbor[i,j]=index[tuple(new)]
        self.edge[i,j]=self.p.index(tuple(sorted((a,b))))
    self.cache={};self.weights={}
 def cost(self,seq,mask):
    key=seq,mask
    if key in self.cache:return self.cache[key]
    if not seq or mask==0:return 0
    if mask not in self.weights:
      w=np.array([mask>>i&1 for i in range(len(self.p))],dtype='int16')
      self.weights[mask]=w[self.edge]
    tariff=self.weights[mask]
    v=np.zeros(self.n,dtype='int16')
    for a in reversed(seq):
      u=np.full(self.n,10000,dtype='int16');ok=self.adj[a];u[ok]=v[ok]
      for _ in range(len(self.p)):
        new=np.minimum(u,(u[self.neighbor]+tariff).min(1))
        if np.array_equal(new,u):break
        u=new
      v=u
    ans=int(v[0]);self.cache[key]=ans
    return ans
 def seq(self,s,g):
    local={a:i for i,a in enumerate(s)}
    seq=[]
    # iterate unique consecutive gates; skip absent
    for a,b in g:
      if a in local and b in local:
        p=self.p.index((local[a],local[b]))
        if not seq or seq[-1]!=p:seq.append(p)
    return tuple(seq)

def make_sparse(cols,nrows):
    row=np.concatenate([np.array(c[3]) for c in cols]); col=np.repeat(np.arange(len(cols)),[len(c[3]) for c in cols])
    return csc_matrix((np.ones(len(row),dtype='int64'),(row,col)),shape=(nrows,len(cols)))
def main():
  r=json.load(open(OLD/'scale.json'))['circuits'][1];n=28;g=r['interactions']
  g=[x for x,_ in it.groupby(tuple(sorted(x)) for x in g)]
  cols,vals,A,basic,types,enum=enumerate_cols(n,g)
  p=list(it.combinations(range(n),2));pid={x:i for i,x in enumerate(p)}
  current=solve(vals,A,np.arange(len(vals)))
  assert current['lower']==158
  records=[];seen={(c[0],c[1]) for c in cols};start=time.perf_counter()
  for k in (5,6):
    engine=Engine(k);allmask=(1<<len(engine.p))-1
    # precompute each k-subset's compressed interaction pattern and pair incidence; exclude 0 local gates
    patterns=[]
    t=time.perf_counter()
    for s in it.combinations(range(n),k):
      seq=engine.seq(s,g)
      if seq:patterns.append((s,seq,tuple(pid[s[a],s[b]] for a,b in engine.p)))
    print(k,len(patterns),'prepare',time.perf_counter()-t,flush=True)
    # first pass isolates uniform vs guided; second pass after dual update, same proposal logic
    for policy in ('uniform','threshold','threshold'):
      t=time.perf_counter();cand=[];evaluated=0;dual=current['dual'];max_violation=0
      for s,seq,ids in patterns:
        x=dual[list(ids)]
        if policy=='uniform':
          masks=[allmask]
        else:
          # sorted distinct thresholds, rounded to 1e-7 to avoid insignificant near-ties
          x=np.round(x,7)
          values=sorted(set(x))
          masks=[]
          for v in values:
            mask=sum(1<<i for i,y in enumerate(x) if y<=v)
            if mask!=allmask:masks.append(mask)
        for mask in masks:
          if (s,mask) in seen:continue
          selected=tuple(ids[i] for i in range(len(ids)) if mask>>i&1)
          # no lower bound above possible max move count is safe for skipping
          d=sum(dual[list(selected)])
          cost=engine.cost(seq,mask);evaluated+=1
          if cost>d+1e-7:
            cand.append((s,mask,cost,selected));seen.add((s,mask))
            max_violation=max(max_violation,cost-d)
      if cand:
        A=hstack((A,make_sparse(cand,A.shape[0])),format='csc')
        vals=np.concatenate((vals,np.array([c[2] for c in cand])))
        cols+=cand
        current=solve(vals,A,np.arange(len(vals)))
      rec=dict(k=k,policy=policy,columns_added=len(cand),evaluated=evaluated,cache=len(engine.cache),max_violation=max_violation,elapsed=time.perf_counter()-t,solution=stripped(current,cols))
      records.append(rec)
      open('wider.json','w').write(json.dumps(records,indent=1)+'\n')
      print(k,policy,'eval',evaluated,'added',len(cand),'bound',current['lower'],'raw',current['raw'],'seconds',rec['elapsed'],flush=True)
  print('total',time.perf_counter()-start)
if __name__=='__main__':main()
