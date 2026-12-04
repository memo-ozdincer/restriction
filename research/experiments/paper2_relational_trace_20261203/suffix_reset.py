from trace import *
import reset_run as rr
from collections import deque
from fractions import Fraction as Q
# Replace only graph/label readout routines; preserve complete exact checker template independently by explicit graph argument below.
def graph(M,c,K):
 src=();keys=[src];parents={src:None};todo=deque([src]);edges=[]
 def gold(k):
  if not k:return c
  a,v=k[-1];return (a//2+a%2+v)//2
 while todo:
  k=todo.popleft();carry=gold(k);run=0
  for a,v in reversed(k):
   if a in (1,2):run+=1
   else:break
  for a in (0,1,2,3):
   if a in (1,2) and run>=M:continue
   q=(k+((a,carry),))[-K:]
   if q not in parents:keys.append(q);parents[q]=(k,a);todo.append(q)
   edges.append((k,q,a))
 return keys,parents,edges,gold
def read(w,x,k):
 if not k:return 999.
 a,c=k[-1];v=a//2+a%2+c;vals=(v%2,v//2);m=[]
 for key,g in zip(('sum','carry'),vals):
  wv=w[key]*(1 if g else -1);m.append(float(x[0]@np.maximum(wv,0)+x[1]@np.minimum(wv,0)+w[key+'_b'][0]*(1 if g else -1)))
 return min(m)
def run(s,M,K,c):
 p,w=load(s);F0=setup(w);F=lambda h,z,a:F0(h,z,a)+np.array([[-1e-10],[1e-10]])
 keys,parents,edges,gold=graph(M,c,K);src=keys[0];source=(0,0,1,c);z={src:trace(F,None,source)};rec=[]
 for k in keys[1:]:pre,a=parents[k];z[k]=trace(F,z[pre],rr.operand(a))
 for sw in range(30):
  ch=0
  for k,q,a in edges:
   im=trace(F,z[k],rr.operand(a))
   if not contains(z[q],im):z[q]=hull(z[q],im);z[q][0]=0;ch+=1
  m=min(read(w,v[-1],k) for k,v in z.items());width=max(float((v[:,1]-v[:,0]).max()) for v in z.values());rec.append(dict(sweep=sw,changed=ch,margin=m,width=width))
  if not ch or m<=0:break
 ret=dict(stream=s,M=M,K=K,carry=c,modes=len(keys),edges=len(edges),source_sha=b.hashfile(p),records=rec,candidate=False)
 print(s,M,K,c,'trace',rec[-1],flush=True)
 if ch or m<=0:return ret
 tail={k:v[-1].copy() for k,v in z.items()}
 for sw in range(400):
  ch=0;im=F(tail[src],None,source)
  if not contains(tail[src],im):tail[src]=hull(tail[src],im);ch+=1
  for k,q,a in edges:
   im=F(tail[q],tail[k],rr.operand(a))
   if not contains(tail[q],im):tail[q]=hull(tail[q],im);ch+=1
  m=min(read(w,v,k) for k,v in tail.items())
  if not ch or m<=0:break
 ret['tail']=dict(sweep=sw,changed=ch,margin=m);print('tail',ret['tail'],flush=True)
 if ch or m<=0:return ret
 ret.update(candidate=True,keys=keys,traces=[z[k].tolist() for k in keys],tail_boxes=[tail[k].tolist() for k in keys],edge_tubes=[trace(F,z[k],rr.operand(a)).tolist() for k,q,a in edges])
 return ret
def verify(r):
 s,M,K,c=r['stream'],r['M'],r['K'],r['carry'];p,w0=load(s);assert b.hashfile(p)==r['source_sha'];w={k:b.dyadic(v) for k,v in w0.items()};zero=((Q(0),)*H,)*2;full=((-Q('1.00002'),)*H,(Q('1.00002'),)*H);eps=Q('1e-5')
 keys,_,edges,_=graph(M,c,K);src=keys[0];assert keys==[tuple(map(tuple,z)) for z in r['keys']]
 def cv(a):return tuple(tuple(Q(str(x)) for x in z) for z in a)
 z={k:[cv(v) for v in tr] for k,tr in zip(keys,r['traces'])};tail={k:cv(v) for k,v in zip(keys,r['tail_boxes'])}
 def check(x,y,tag):
  if not b.contain(x,y):raise RuntimeError(tag)
 def box(x):
  if not b.contain(x,full) or any(v>u for v,u in zip(*x)):raise RuntimeError('box')
 def off(tag):return tuple(sum(Q(v)*w['obs'][i][j] for i,v in enumerate(tag))+w['bias'][j] for j in range(H))
 def F(x,y,tag):
  u=b.mul(x,w['self'])
  if y is not None:u=b.add(u,b.mul(y,w['near']))
  return tuple(tuple(b.tanh_bound(v,bool(i))+(-eps if i==0 else eps) for v in row) for i,row in enumerate(b.shift(u,off(tag))))
 def read(z,k):
  if not k:return Q(999)
  a,c=k[-1];sm=a//2+a%2+c;out=(sm%2,sm//2);m=[]
  for k,g in zip(('sum','carry'),out):
   lo,hi=b.shift(b.mul(z,tuple((x,) for x in w[k])),(w[k+'_b'][0],));m.append(lo[0] if g else -hi[0])
  return min(m)
 try:
  for k in keys:
   assert len(z[k])==T+1
   for v in z[k]:box(v)
   box(tail[k]);check(zero,z[k][0],('initial',k));check(z[k][-1],tail[k],('entry',k))
  for t in range(T):check(F(z[src][t],None,(0,0,1,c)),z[src][t+1],('source',t))
  check(F(tail[src],None,(0,0,1,c)),tail[src],'source_tail')
  assert len(r['edge_tubes'])==len(edges)
  for (k,q,a),raw in zip(edges,r['edge_tubes']):
   tr=[cv(v) for v in raw];assert len(tr)==T+1
   for t,v in enumerate(tr):box(v);check(v,z[q][t],('edge_inclusion',k,q,a,t))
   check(zero,tr[0],('edge_initial',k,q,a))
   for t in range(T):check(F(tr[t],z[k][t],rr.operand(a)),tr[t+1],('edge',k,q,a,t))
   check(F(tail[q],tail[k],rr.operand(a)),tail[q],('edge_tail',k,q,a))
  m=min(read(v,k) for k,v in tail.items())
  if m<=0:raise RuntimeError('readout')
  return dict(proved=True,entry=T,margin=str(m),modes=len(keys),edges=len(edges),epsilon='1e-5')
 except RuntimeError as e:return dict(proved=False,failed=str(e))
if __name__=='__main__':
 for s,c in product((1,2),(0,1)):
  chosen={}
  for M,K in [(1,2),(1,3),(1,4),(2,3),(2,4)]:
   if M in chosen:continue
   t=time.monotonic();r=run(s,M,K,c);r['seconds']=time.monotonic()-t
   if r['candidate']:chosen[M]=r
   out={k:v for k,v in r.items() if k not in ('keys','traces','tail_boxes','edge_tubes')};(P/f'suffix-screen-{s}-{c}-{M}-{K}.json').write_text(json.dumps(out,indent=2)+'\n')
  for m,r in sorted(chosen.items(),reverse=True):
   t=time.monotonic();r['proof']=verify(r);r['verify_seconds']=time.monotonic()-t;print('exact',s,c,r['M'],r['K'],r['proof'],flush=True)
   (P/f'suffix-proof-{s}-{c}-{r["M"]}-{r["K"]}.json').write_text(json.dumps(r,indent=2)+'\n')
   if r['proof']['proved']:break
