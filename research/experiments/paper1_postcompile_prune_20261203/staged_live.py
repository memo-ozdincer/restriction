import json,gzip,time,heapq,hashlib
import numpy as np
from itertools import permutations
from run import P,E,parent,encode,decode,finish,verify,missing_control,roots
from staged import split,chunk_bound
from packed import bound
def tasks(root,compute_bounds):
 x=np.array(root['x'],np.uint8);n=len(x);out=[]
 for j,(k,p) in enumerate(parent.framebank(n)):
  ori=parent.alpha.orient(x,k,p);l,m,r,active=parent.dynamic(ori);chunks=(split(encode(l,n),n),split(encode(r,n),n))
  ib=missing_control(m);lb=sum(bound(s,n) for ss in chunks for s in ss)+ib if compute_bounds else None
  out.append(dict(lb=lb,ib=ib,k=k,p=p,l=l,m=m,r=r,active=active,chunks=chunks))
 return out

def full_outer(co,n,t):
 return [sum((co.chunk(s,n) for s in ss),[]) for ss in t['chunks']]

def audit():
 old=json.load(gzip.open(P/'staged.json.gz'));out=[];ts=time.perf_counter()
 for r,q in zip(roots(),old):
  ts=time.perf_counter();tt=tasks(r,True);fast=time.perf_counter()-ts;ts=time.perf_counter();n=r['n'];num=0
  for i,t in enumerate(tt):
   # every individual chunk, not sum only
   for ss in t['chunks']:
    for s in ss:assert bound(s,n)==chunk_bound(s,n);num+=1
   assert t['lb']==q['known_lower'][i]
  out.append(dict(name=r['name'],chunks=num,packed_time=fast,old_and_audit_time=time.perf_counter()-ts))
  print('audit',out[-1],flush=True)
 (P/'packed_audit.json').write_text(json.dumps(out,indent=2)+'\n')

def live(root,expected,w,co,staged):
 x=np.array(root['x'],np.uint8);n=len(x);A=list(permutations(range(8),2));ts=time.perf_counter()
 tt=tasks(root,staged);prep=time.perf_counter()-ts
 rank=[];sols={};logical=unique=chunks=0;outer_req=[];inner_req=[];outer_w=inner_w=neural_w=0.
 def outer(j):
  nonlocal chunks,outer_w
  t=tt[j];q=time.perf_counter();known=full_outer(co,n,t);outer_req.append(j);chunks+=sum(map(len,t['chunks']));outer_w+=time.perf_counter()-q;return known
 def query(ids):
  nonlocal logical,unique,inner_w,neural_w
  t0=time.perf_counter()
  p,status,ca,uc=parent.alpha.greedy(w,np.stack([tt[j]['m'] for j in ids]),A)
  neural_w+=time.perf_counter()-t0;logical+=ca;unique+=uc
  for j,s,pa in zip(ids,status,p):
   inner_req.append(j);assert s=='solved' or expected['full_sequences'][j] is None
   if s!='solved':continue
   t=tt[j];seq,dt=finish(co,x,t['k'],t['p'],(t['l'],t['m'],t['r'],t['active'],encode([A[a] for a in pa],8)),known=t['known'])
   assert seq==expected['full_sequences'][j],(root['name'],staged,j)
   inner_w+=dt;sols[j]=seq;rank.append((len(seq),j))
  rank.sort()
 if not staged:
  for j,t in enumerate(tt):t['known']=outer(j)
  query(list(range(50)))
 else:
  h=[(t['lb'],j,False) for j,t in enumerate(tt)];heapq.heapify(h)
  while h:
   lb,j,ready=heapq.heappop(h)
   if len(rank)>=8 and (lb,j)>=rank[7]:break
   t=tt[j]
   if not ready:
    t['known']=outer(j);b=sum(map(len,t['known']))+t['ib'];assert b==expected['tightened'][j] and b>=lb
    heapq.heappush(h,(b,j,True))
   else:query([j])
 ids=[j for _,j in rank[:8]];assert ids==expected['final_ids']
 if staged:assert outer_req==expected['outer_query'] and inner_req==expected['inner_query']
 return dict(staged=staged,logical=logical,unique=unique,chunks=chunks,outer_req=outer_req,inner_req=inner_req,ids=ids,selected=[sols[j] for j in ids],prep_seconds=prep,outer_seconds=outer_w,inner_seconds=inner_w,neural_seconds=neural_w,wall_seconds=time.perf_counter()-ts)

def main():
 audit();co=parent.prior.Compiler();cp=parent.alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl';w,meta=parent.alpha.base.read_checkpoint(cp,8)
 assert hashlib.sha256(cp.read_bytes()).hexdigest()=='0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082'
 parent.alpha.base.forward(w['pi'],np.zeros((32,64),'f'));ar=json.load(gzip.open(P/'staged.json.gz'));out=[]
 for i,(r,q) in enumerate(zip(roots()[-3:],ar[-3:])):
  assert r['name']==q['name']
  rr=[live(r,q,w['pi'],co,a) for a in ([False,True] if i%2==0 else [True,False])]
  assert rr[0]['ids']==rr[1]['ids'] and rr[0]['selected']==rr[1]['selected']
  out.append(dict(name=r['name'],runs=rr));(P/'staged_live.json').write_text(json.dumps(out,indent=2)+'\n')
  print('live',r['name'],[(a['staged'],a['logical'],a['chunks'],a['wall_seconds']) for a in rr],flush=True)
 co.proc.stdin.close();assert co.proc.wait()==0
if __name__=='__main__':main()
