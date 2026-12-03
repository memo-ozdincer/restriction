import json,gzip,time,sys,math,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'exposure_tsp_puzzles'));from run import TSP,softmax
def load(name):
 p=P/f'{name}.tsp';txt=p.read_text();assert 'EUC_2D' in txt;rows=[l.split() for l in txt.split('NODE_COORD_SECTION')[1].strip().splitlines() if l.strip()!='EOF'];orig=np.array([[float(a),float(b)] for _,a,b in rows]);n=len(orig);assert [int(row[0]) for row in rows]==list(range(1,n+1));d=np.floor(np.linalg.norm(orig[:,None]-orig[None,:],axis=-1)+.5).astype(int);coords=orig-orig.min(0);coords=(coords/coords.max()).astype('f');return coords,d,orig
def cost(d,p):return int(d[p,np.roll(p,-1)].sum())
def moves(n):
 i,j=np.triu_indices(n,2);valid=(j-i>1)&~((i==0)&(j==n-1));return np.stack([i[valid],j[valid]],1)
def repair(d,p,m):
 p=p.copy();i,j=m.T;n=len(m);c=0
 while True:
  q=np.roll(p,-1);a,b,cc,e=p[i],q[i],p[j],q[j];delta=d[a,cc]+d[b,e]-d[a,b]-d[cc,e];k=int(delta.argmin());c+=1
  if delta[k]>=0:break
  p[i[k]+1:j[k]+1]=p[i[k]+1:j[k]+1][::-1]
 return p,c
def run(w,start,coords,d,m,uniform):
 p=np.tile(start,(16,1));B=len(p);vals=[TSP.cost(d,p).tolist()];paths=[]
 for u in uniform:
  pscore=softmax(TSP.features(coords,d,m,p)@w);a=np.minimum((u[:,None]>pscore.cumsum(1)).sum(1),len(m)-1);paths.append(a.tolist())
  for z,(i,j) in enumerate(m[a]):p[z,i+1:j+1]=p[z,i+1:j+1][::-1]
  vals.append(TSP.cost(d,p).tolist())
 return np.array(vals).T.tolist(),np.array(paths).T.tolist()
def main():
 start=time.time();rows=[];src=ROOT/'exposure_cpu_launch/results/common-results';w0=np.zeros(15,'f');w0[12]=10;params={'gain-only':w0};hashes={}
 for seed in range(42,46):
  p=src/f'tsp-root-{seed}.json';w=np.array(json.load(open(p))['weights'],'f');init=np.random.default_rng(seed).normal(0,.02,15).astype('f');init[12]+=10;params[f'train{seed}']=w;params[f'init{seed}']=init;hashes[str(seed)]=hashlib.sha256(p.read_bytes()).hexdigest()
 for name in ('eil51','berlin52','st70'):
  coords,d,orig=load(name);n=len(coords);m=moves(n);rng=np.random.default_rng(219204+n);res=[]
  for j in range(8):
   init=rng.permutation(n);s,warm=repair(d,init,m);root=cost(d,s);uniform=rng.random((16,16));pol={}
   for k,w in params.items():
    v,a=run(w,s,coords,d,m,uniform);best=np.unravel_index(np.argmin(v),np.shape(v));tour=s.copy()
    for action in a[best[0]][:best[1]]:
     i,e=m[action];tour[i+1:e+1]=tour[i+1:e+1][::-1]
    assert sorted(tour.tolist())==list(range(n)) and cost(d,tour)==v[best[0]][best[1]]
    assert sum(math.floor(math.dist(orig[i],orig[j])+.5) for i,j in zip(tour,np.roll(tour,-1)))==cost(d,tour)
    pol[k]=dict(cost=v,actions=a,best=cost(d,tour),besttour=tour.tolist())
   # same number16 kick proposals (not equal work; score evals recorded)
   kick=[]
   for k in range(16):
    i,e=m[int(rng.integers(len(m)))];z=s.copy();z[i+1:e+1]=z[i+1:e+1][::-1];v=cost(d,z);z,c=repair(d,z,m);kick.append(dict(kick=[int(i),int(e)],cost=v,final=cost(d,z),candidate_evals=c*len(m),tour=z.tolist()))
   res.append(dict(draw=j,start=s.tolist(),startcost=root,warm=warm,policy=pol,kicks=kick))
  nn=[]
  for j in range(n):
   p=[j];remaining=set(range(n))-{j}
   while remaining:k=min(remaining,key=lambda v:(d[p[-1],v],v));remaining.remove(k);p.append(k)
   v,_=repair(d,np.array(p),m);nn.append(cost(d,v))
  rows.append(dict(case=name,n=n,sha256=hashlib.sha256((P/f'{name}.tsp').read_bytes()).hexdigest(),starts=res,nearest_best=min(nn)))
  print(name,'roots',[z['startcost'] for z in res])
  for k in params:
   v=[z['policy'][k]['best'] for z in res];print(k,min(v),sum(a<z['startcost'] for a,z in zip(v,res)),round(np.mean([z['startcost']-a for a,z in zip(v,res)]),3))
  print('kick',min(a['final'] for z in res for a in z['kicks']),'nn',min(nn),flush=True)
 with gzip.GzipFile(P/'tsplib_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(rows=rows,weights_sha256=hashes,seconds=time.time()-start),separators=(',',':')).encode())
if __name__=='__main__':main()
