import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,gzip,itertools
from pathlib import Path
P=Path(__file__).resolve().parent;PRIOR=P.parents[1]/'moonshot_council_20261203/reuse_construction_pilot'
sys.path.insert(0,str(PRIOR));import run as r
from strong_controls import vector_batch
import numpy as np
def target(seq,s):
 idx={a:i for i,a in enumerate(s)};m=np.eye(len(s),dtype=np.uint8)
 # reduction circuit U (left-multiplication gates); solver needs U^-1 to regenerate U.
 # reversed gates construct inverse since self inverse
 for i,j in reversed(seq):m[idx[j]]^=m[idx[i]]
 return m
def to_global(seq,s):return [[s[i],s[j]] for i,j in seq]
def pick(ops):
 out=[];used=set()
 for o in sorted(ops,key=lambda o:(-len(o['ids']),o['ids'][0])):
  if not set(o['ids'])&used:
   out.append(o);used.update(o['ids'])
   if len(out)==10:break
 return out
def main():
 start=time.monotonic();d=json.load(open(P/'census.json'))['opportunities'];maps={};windows=[]
 for n in [16,32,64]:
  for i,row in enumerate(json.load(gzip.open(PRIOR/f'strong{n}.json.gz'))['rows']):
   maps[n,i]=row['global_vector_seq'];w=pick([z for z in d if z['n']==n and z['root']==i])
   for z in w:z['s8']=sorted(z['support']+[a for a in range(n) if a not in z['support']][:8-len(z['support'])]);windows.append(z)
 mats=[target(z['seq'],z['s8']) for z in windows]
 w,m=r.base.read_checkpoint(r.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
 ports=[r.frame(x,k,range(8)) for x in mats for k in range(4)]
 ls=[];st=[];calls=unique=0
 for i in range(0,len(ports),256):
  a,b,c,e=r.greedy(w['pi'],ports[i:i+256]);ls+=a;st+=b;calls+=c;unique+=e
 print('learned',len(windows),calls,unique,time.monotonic()-start,flush=True)
 ps=[r.pmh(x) for x in ports];vs,vm=vector_batch(ports)
 # native support classical vector and PMH for 2..7; including 8 padded portfolio
 for i,z in enumerate(windows):
  x=mats[i];c=[];l=[]
  for k in range(4):
   j=i*4+k
   if st[j]=='solved':
    seq=r.back(ls[j],k,range(8));r.verify(x,seq,True);l.append(to_global(seq,z['s8']))
   for qq in [ps[j],vs[j]]:
    if qq is not None:seq=r.back(qq,k,range(8));r.verify(x,seq,True);c.append(to_global(seq,z['s8']))
  z.update(learned=min(l,key=len,default=None),classical=min(c,key=len),learned_status=st[i*4:i*4+4],ports_classical_cost=[len(q) for q in c],ports_learned_cost=[len(q) for q in l])
 print('padded',time.monotonic()-start,flush=True)
 for kdim in range(2,8):
  zi=[i for i,z in enumerate(windows) if len(z['support'])==kdim];native=[target(windows[i]['seq'],windows[i]['support']) for i in zi]
  pp=[r.frame(x,k,range(kdim)) for x in native for k in range(4)];vv,_=vector_batch(pp);pv=[r.pmh(x) for x in pp]
  for idx,xx in enumerate(native):
   z=windows[zi[idx]];c=[z['classical']]
   for k in range(4):
    for qq in [vv[4*idx+k],pv[4*idx+k]]:
     if qq is not None:q=r.back(qq,k,range(kdim));r.verify(xx,q,True);c.append(to_global(q,z['support']))
   z['classical']=min(c,key=len)
 print('native',time.monotonic()-start,flush=True)
 # exact 4 native: enumerate BFS (also covers smaller embedded support).
 small=[z for z in windows if len(z['support'])<=4]
 for dim in sorted(set(len(z['support']) for z in small)):
  acts=list(itertools.permutations(range(dim),2));ident=tuple(1<<i for i in range(dim));tree={ident:None};queue=[ident]
  for s in queue:
   for a,b in acts:
    q=list(s);q[b]^=q[a];q=tuple(q)
    if q not in tree:tree[q]=((a,b),s);queue.append(q)
  for z in small:
   if len(z['support'])!=dim:continue
   m=target(z['seq'],z['support']);s=tuple(sum(int(x)<<j for j,x in enumerate(row)) for row in m);q=[]
   while s!=ident:a,s=tree[s];q.append(a)
   r.verify(m,q,True);z['classical']=min(z['classical'],to_global(q,z['support']),key=len)
 stats={}
 for n in (16,32,64):
  ww=[z for z in windows if z['n']==n];ss=[]
  for root in range(32):
   zs=[z for z in ww if z['root']==root];orig=maps[n,root]
   cs=sum(max(0,len(z['ids'])-len(z['classical'])) for z in zs)
   bs=sum(max(0,len(z['ids'])-min(len(z['classical']),len(z['learned']) if z['learned'] is not None else 10**9)) for z in zs)
   ss.append(dict(root=root,orig=len(orig),classical_saving=cs,local_combined_saving=bs,learned_extra=bs-cs))
  stats[n]=dict(root_count=len(ss),windows=len(ww),learned_reduction=sum(z['learned'] is not None and len(z['learned'])<len(z['ids']) for z in ww),learned_strict_vs_classical=sum(z['learned'] is not None and len(z['learned'])<min(len(z['ids']),len(z['classical'])) for z in ww),roots=ss,original=sum(z['orig'] for z in ss),classical_saving=sum(z['classical_saving'] for z in ss),combined_saving=sum(z['local_combined_saving'] for z in ss),roots_extra=sum(z['learned_extra']>0 for z in ss))
  print(n, {k:v for k,v in stats[n].items() if k!='roots'},flush=True)
 (P/'local_gate.json').write_text(json.dumps(dict(model=m,stats=stats,windows=windows,logical_calls=calls,unique_calls=unique,wall=time.monotonic()-start),separators=(',',':')))
if __name__=='__main__':main()
