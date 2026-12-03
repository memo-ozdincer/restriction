import numpy as np,json,time,math,heapq,gzip,functools,sys
from pathlib import Path
import baseline as b
P=Path(__file__).parent;z=np.load(P/'checkpoint-1024.npz');pol=b.Policy(42);pol.w=[z[f'w{i}'] for i in range(4)]
@functools.lru_cache(None)
def prob(s):
 a=pol.probs([s])[0].astype(np.float64);ls=b.legal(s[1]);v=a[list(ls)];out=[]
 for T in (1,2,4):
  t=v**(1/T);t/=t.sum();out.append(t)
 out.append(np.ones(len(ls))/len(ls));return ls,np.stack(out,axis=1)
@functools.lru_cache(None)
def opp(s):return min(b.opts(*s))
def enum(s):
 paths=[];weights=[];outs=[];node=transition=0
 def visit(s,seq,mass):
  nonlocal node,transition
  node+=1
  ls,pr=prob(s)
  for i,c in enumerate(ls):
   t,w=b.play(*s,c);transition+=1;p=mass*pr[i];q=seq+(c+1,)
   if w or t[1]==b.FULL:paths.append(q);weights.append(p);outs.append(int(w));continue
   cc=opp(t);u,v=b.play(*t,cc);transition+=1;q+=cc+1,
   if v or u[1]==b.FULL:paths.append(q);weights.append(p);outs.append(0);continue
   visit(u,q,p)
 visit(s,(),np.ones(4));w=np.asarray(weights);y=np.asarray(outs,np.int8);assert np.allclose(w.sum(0),1,rtol=1e-10,atol=1e-12)
 # Normalize separately only for accumulated fp rounding.
 w/=w.sum(0);return paths,w,y,node,transition
def check(s,path):
 actor=True;out=None
 for i,c in enumerate(path):
  c-=1;assert c in b.legal(s[1])
  if not actor:assert c==opp(s)
  s,w=b.play(*s,c)
  if w or s[1]==b.FULL:
   assert i==len(path)-1;out=int(actor and w);break
  actor=not actor
 assert out is not None;return out
def race(paths,w,s,K,rng,remove_success):
 # All support clocks initialized without consulting terminal outcome.
 ix=np.flatnonzero(w>0);times=rng.exponential(size=len(ix))/w[ix];heap=list(zip(times.tolist(),ix.tolist()));heapq.heapify(heap);tr=[];out=[]
 while heap and len(tr)<K:
  t,i=heapq.heappop(heap);y=check(s,paths[i]);tr.append(i);out.append(y)
  if y and not remove_success:heapq.heappush(heap,(t+float(rng.exponential())/w[i],i))
 return tr,out
def ordinary(paths,w,s,K,rng):
 tr=rng.choice(len(paths),K,p=w).tolist();return tr,[check(s,paths[i]) for i in tr]
def met(ids,out,paths,K):
 ids=ids[:K];out=out[:K];seen=set();failed=set();wins=set();repeat=0;first=None
 for i,(k,v) in enumerate(zip(ids,out)):
  if v:
   wins.add(k)
   if first is None:first=i+1
  else:
   if k in failed:repeat+=1
   failed.add(k)
 return dict(n=len(ids),win=sum(out),first=first,any=bool(wins),uniqwin=len(wins),uniqfail=len(failed),repeatfail=repeat,mixed=bool(wins and failed),moves=sum(len(paths[i]) for i in ids))
def main():
 t0=time.monotonic();rr=json.load((P/'roots.json').open());old=json.load((P/'old_results.json').open());q0=np.asarray(old['checkpoints']['1024']['q']);idx=np.flatnonzero(q0<.001);assert len(idx)==37
 roots=[];raw=[];allseq=[]
 for i in idx:
  s=b.parse(rr['heldout'][int(i)]);assert b.value(*s)==1 and not any(b.win(s[0]|b.mv(s[1],c)) for c in b.legal(s[1]))
  ts=time.monotonic();paths,w,y,n,moves=enum(s);q=(w*y[:,None]).sum(0)
  p=w[:,0];fail=p[y==0];unique=(-np.expm1(64*np.log1p(-np.minimum(fail,1-1e-16)))).sum();repeat=float((64*(1-q[0])-unique)/64)
  row=dict(index=int(i),sequence=rr['heldout'][int(i)],original_q=float(q0[i]),deterministic_q=q.tolist(),paths=len(paths),winning=int(y.sum()),zero_support=[int((w[:,j]==0).sum()) for j in range(4)],max_fail_mass=float(fail.max()),repeatfail64=repeat,enum_nodes=n,enum_moves=moves,enum_seconds=time.monotonic()-ts)
  roots.append(row);allseq.append((s,paths,w,y));print('root',i,'paths',len(paths),'wins',int(y.sum()),'q',q.tolist(),'repeat',repeat,flush=True)
  raw.append(dict(index=int(i),paths=[''.join(map(str,p)) for p in paths],w=w.tolist(),out=y.tolist(),runs=[]))
 starve=[r for r in roots if r['deterministic_q'][0]<.001];gate=len(starve)>=19 and float(np.median([r['repeatfail64'] for r in starve]))>=.25
 report=dict(roots=roots,deterministic_starved=len(starve),starved_repeat_median=float(np.median([r['repeatfail64'] for r in starve])) if starve else None,gate=bool(gate),enum_elapsed=time.monotonic()-t0)
 (P/'gate.json').write_text(json.dumps(report,indent=2)+'\n')
 if not gate:
  with gzip.GzipFile(P/'raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(raw,separators=(',',':')).encode())
  print('CULL gate',report['deterministic_starved'],report['starved_repeat_median'],flush=True);return
 methods=['T1','T2','T4','uniform','allout','failonly'];summary=[];K=512;T=8
 for row,(s,paths,w,y),ra in zip(roots,allseq,raw):
  for trial in range(T):
   runs={}
   for j,name in enumerate(methods):
    seed=931000+row['index']*1000+trial*10+(j if j<4 else 4);rng=np.random.default_rng(seed)
    if j<4:ids,out=ordinary(paths,w[:,j],s,K,rng)
    else:ids,out=race(paths,w[:,0],s,K,rng,remove_success=j==4)
    assert all(y[k]==v for k,v in zip(ids,out));runs[name]=dict(ids=ids,out=out)
    for budget in (64,512):summary.append(dict(index=row['index'],trial=trial,method=name,budget=budget,**met(ids,out,paths,budget)))
   a=runs['allout'];b1=runs['failonly'];first=next((i for i,v in enumerate(a['out']) if v),len(a['out']))
   assert a['ids'][:first+1]==b1['ids'][:first+1] and a['out'][:first+1]==b1['out'][:first+1]
   ra['runs'].append(dict(trial=trial,methods=runs))
  print('sampled root',row['index'],flush=True)
 report['summary']=summary;report['total_seconds']=time.monotonic()-t0
 (P/'result.json').write_text(json.dumps(report,indent=2)+'\n')
 with gzip.GzipFile(P/'raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
