from run import *

def stochastic(w,gold,A,budget,T,seed):
 rng=np.random.default_rng(seed);n=len(gold[0]);I=np.eye(n,dtype=np.uint8);cur=gold.copy();remain=np.array(budget,int);active=list(range(len(gold)));seq=[[] for _ in gold];best=[None for _ in gold];done=[[] for _ in gold];cache={};calls=0;unique=0
 while active:
  ids=np.array(active,int);keys=[np.packbits(cur[i].ravel(),bitorder='little').tobytes() for i in ids];missing={k:cur[i] for i,k in zip(ids,keys) if k not in cache};ms=list(missing)
  if ms:
   l=base.forward(w,np.array([missing[k] for k in ms]).reshape(len(ms),-1).astype('f'));cache.update(zip(ms,l));unique+=len(ms)
  logit=np.array([cache[k] for k in keys],float)/T;pr=np.exp(logit-logit.max(1,keepdims=True));pr/=pr.sum(1,keepdims=True);aa=(np.cumsum(pr,1)<rng.random((len(ids),1))).sum(1).clip(0,len(A)-1);calls+=len(ids);remain[ids]-=1;new=[]
  for i,a in zip(ids,aa):
   u,v=A[a];cur[i,v]^=cur[i,u];seq[i].append(int(a));success=np.array_equal(cur[i],I)
   if success or len(seq[i])==100:
    if success:
     assert verify(gold[i],seq[i],A);done[i].append(len(seq[i]));best[i]=seq[i].copy() if best[i] is None or len(seq[i])<len(best[i]) else best[i]
    else:done[i].append(-1)
    seq[i]=[];cur[i]=gold[i]
   if remain[i]>0:new.append(int(i))
  active=new
 assert calls==sum(budget);return [dict(best=z if z is not None else [],length=len(z) if z is not None else 100,completed=dd,incomplete=seq[i]) for i,(z,dd) in enumerate(zip(best,done))],calls,unique

def main():
 start=time.time();n=8;A=list(itertools.permutations(range(n),2));AI={a:i for i,a in enumerate(A)};d=json.load(gzip.open(P/'8-raw.json.gz','rt'));gold=np.array(d['gold'],np.uint8);coords=d['coords'][1:];mats=np.stack([orient(x,0,p) for x in gold for k,p in coords]);results={};summ={}
 for mode in ('mix','inf'):
  w,meta=base.read_checkpoint(base.R/f'trained_models/Card_8/identity-{mode}/alphacnot_8ALL_id.pkl',n);orig=d['models'][mode];budget=[sum(len(z['sequence']) for z in row[1:]) for row in orig['greedy']];seq,st,l,u=greedy(w['pi'],mats,A);co=[]
  for i,x in enumerate(gold):
   q=[]
   for j,(k,p) in enumerate(coords):
    ix=i*50+j;z=back(seq[ix],0,p,A,AI);valid=st[ix]=='solved'
    if valid:assert verify(x,z,A)
    q.append(dict(length=len(z) if valid else 100,sequence=z,status=st[ix]))
   co.append(q)
  r={'conjugation':co};z={'conjugation':dict(mean=float(np.mean([min(y['length'] for y in x) for x in co])),calls=l,unique=u)}
  for T in (2,4):
   a,c,u=stochastic(w['pi'],gold,A,budget,T,2026120300+T);r[f'T{T}']=a;z[f'T{T}']=dict(mean=float(np.mean([x['length'] for x in a])),calls=c,unique=u,solved=sum(x['length']<100 for x in a),completions=sum(sum(v>=0 for v in x['completed']) for x in a))
  results[mode]=r;summ[mode]=z;print(mode,z,flush=True)
 (P/'8-diversity.json').write_text(json.dumps(dict(wall_seconds=time.time()-start,models=summ),indent=2))
 with gzip.GzipFile(P/'8-diversity_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(results,separators=(',',':')).encode())
if __name__=='__main__':main()
