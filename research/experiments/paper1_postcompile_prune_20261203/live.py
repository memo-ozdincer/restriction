import time,json,gzip,hashlib
import numpy as np
from itertools import permutations
from run import P,E,parent,missing_control,verify,encode,decode,finish,unframe
def run(root,archive,weights,co,order_batches):
 x=np.array(root['x'],np.uint8);n=len(x);A=list(permutations(range(8),2));frames=parent.framebank(n);tasks=[];start=time.perf_counter()
 for j,(k,p) in enumerate(frames):
  ori=parent.alpha.orient(x,k,p);l,m,r,active=parent.dynamic(ori);known=tuple(co.compile(s,n) for s in (encode(l,n),encode(r,n)))
  lb=sum(map(len,known))+missing_control(m);assert lb==archive['arms'][1]['lbs'][j]
  tasks.append((lb,j,k,p,l,m,r,active,known))
 prep=time.perf_counter()-start
 arms=[]
 for batch in order_batches:
  t=time.perf_counter();rank=[];sols={};logical=unique=0;visited=[];finisher=0.
  order=sorted(tasks,key=lambda z:z[:2])
  for i in range(0,len(order),batch):
   if batch<50 and len(rank)>=8 and order[i][:2]>=rank[7]:break
   request=order[i:i+batch]
   paths,st,ca,un=parent.alpha.greedy(weights,np.stack([z[5] for z in request]),A);logical+=ca;unique+=un
   for z,path,status in zip(request,paths,st):
    lb,j,k,p,l,m,r,active,known=z;visited.append(j)
    if status!='solved':assert archive['arms'][1]['scores'][j] is None;continue
    local=encode([A[a] for a in path],8)
    seq,dt=finish(co,x,k,p,(l,m,r,active,local),known=known);finisher+=dt
    assert seq==archive['arms'][1]['sequences'][j],(root['name'],batch,j)
    assert lb<=len(seq);rank.append((len(seq),j));sols[j]=seq
   rank.sort()
  ids=[j for _,j in rank[:8]];assert ids==archive['arms'][1]['full_ids']
  arms.append(dict(batch=batch,ids=ids,selected=[sols[j] for j in ids],visited=visited,logical=logical,unique=unique,wall=time.perf_counter()-t,finisher_wall=finisher,shared_prepare_seconds=prep))
 return dict(name=root['name'],width=n,arms=arms)
def main():
 ar=json.load(gzip.open(P/'archive.json.gz','rt'));assert len(ar)==15
 full=json.load(gzip.open(E/'selection_applications/dynamic-64.json.gz','rt'))
 co=parent.prior.Compiler()
 cp=parent.alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'
 w,meta=parent.alpha.base.read_checkpoint(cp,8);assert hashlib.sha256(cp.read_bytes()).hexdigest()=='0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082'
 parent.alpha.base.forward(w['pi'],np.zeros((32,64),'f'))
 out=[]
 for i,(r,q) in enumerate(zip(full,ar[-3:])):
  assert r['name']==q['name'] and r['x']==q['x']
  z=run(r,q,w['pi'],co,[50,4] if i%2==0 else [4,50]);out.append(z)
  print(z['name'],[(a['logical'],len(a['visited']),a['wall'],a['shared_prepare_seconds']) for a in z['arms']],flush=True)
  (P/'live.json').write_text(json.dumps(out,indent=2)+'\n')
 co.proc.stdin.close();assert co.proc.wait()==0
if __name__=='__main__':main()
