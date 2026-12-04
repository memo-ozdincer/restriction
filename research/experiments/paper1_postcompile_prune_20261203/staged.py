import json,gzip,heapq,time
import numpy as np
from run import P,parent,segments,encode,decode,unframe,verify,finish,roots,missing_control
def split(seq,n):
 chunks=[];chunk=[];used=set()
 for v in seq:
  pair=set(divmod(v,n))
  if len(used|pair)>8:chunks.append(chunk);chunk=[];used=set()
  chunk.append(v);used|=pair
 if chunk:chunks.append(chunk)
 return chunks
def chunk_bound(seq,n):
 wires=sorted({u for a in seq for u in divmod(a,n)})
 rows=[1<<i for i in range(8)]
 mp={a:i for i,a in enumerate(wires)}
 for a in reversed(seq):
  c,t=divmod(a,n);rows[mp[t]]^=rows[mp[c]]
 m=np.array([[(r>>j)&1 for j in range(8)] for r in rows],np.uint8)
 return missing_control(m)
def stage(root,old,co):
 x=np.array(root['x'],np.uint8);n=len(x);frames=parent.framebank(n);cands=root['arms']['alpha']['candidates'];tasks=[];ts=time.perf_counter()
 for j,(k,p) in enumerate(frames):
  ori=parent.alpha.orient(x,k,p);l,m,r,active=parent.dynamic(ori);chunks=(split(encode(l,n),n),split(encode(r,n),n))
  lb=sum(chunk_bound(s,n) for seq in chunks for s in seq)+missing_control(m)
  tasks.append(dict(lb=lb,inner_bound=missing_control(m),chunks=chunks,k=k,p=p,l=l,m=m,r=r,active=active))
 prep=time.perf_counter()-ts;full=[];old_cost=[];outertime=[];outer_lens=[];inner_time=[]
 for j,(c,t) in enumerate(zip(cands,tasks)):
  ts=time.perf_counter();out=[sum((co.chunk(s,n) for s in seq),[]) for seq in t['chunks']];outertime.append(time.perf_counter()-ts)
  b=sum(map(len,out))+t['inner_bound'];assert t['lb']<=b;outer_lens.append(b)
  if 'raw' not in c:full.append(None);inner_time.append(0.);continue
  parts=segments(x,t['k'],t['p'],c['raw']);seq,dt=finish(co,x,t['k'],t['p'],parts,known=out);assert b<=len(seq)
  full.append(seq);inner_time.append(dt)
 h=[(t['lb'],j,False) for j,t in enumerate(tasks)];heapq.heapify(h);rank=[];outer_req=[];inner_req=[];trace=[]
 while h:
  lb,j,ready=heapq.heappop(h)
  if len(rank)>=8 and (lb,j)>=rank[7]:break
  if not ready:
   outer_req.append(j);heapq.heappush(h,(outer_lens[j],j,True));trace.append((j,'outer',lb,outer_lens[j]));continue
  inner_req.append(j);score=None if full[j] is None else len(full[j]);trace.append((j,'inner',lb,score))
  if score is not None:rank.append((score,j));rank.sort()
 desired=[(len(s),j) for j,s in enumerate(full) if s is not None];desired.sort();assert rank[:8]==desired[:8]
 return dict(name=root['name'],width=n,full_sequences=full,final_ids=[j for _,j in desired[:8]],overall=desired[0][0],unrestricted=min(v for v in old['full_scores'] if v is not None),outer_query=outer_req,inner_query=inner_req,trace=trace,known_lower=[t['lb'] for t in tasks],tightened=outer_lens,outer_chunks=[sum(map(len,t['chunks'])) for t in tasks],raw_calls=[c['calls'] for c in cands],outer_time=outertime,inner_time=inner_time,prebound_seconds=prep)
def main():
 ar=json.load(gzip.open(P/'archive.json.gz','rt'));co=parent.prior.Compiler();out=[]
 for r,old in zip(roots(),ar):
  assert r['name']==old['name'];z=stage(r,old,co);out.append(z)
  print(z['name'],z['overall'],z['unrestricted'],len(z['outer_query']),len(z['inner_query']),sum(z['raw_calls'][i] for i in z['inner_query']),sum(z['raw_calls']),flush=True)
  with gzip.GzipFile(P/'staged.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
 co.proc.stdin.close();assert co.proc.wait()==0
if __name__=='__main__':main()
