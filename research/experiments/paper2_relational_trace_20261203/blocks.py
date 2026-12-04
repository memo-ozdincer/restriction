from trace import *
from fractions import Fraction as Q
BLOCKS=[((0,0),(1,1)),((0,0),(1,0),(1,1),(0,1))]
def tags(a):return (*a,0,0)
def rd(w,z,c,a):
 v=sum(a)+c;gold=(v%2,v//2);m=[]
 for k,g in zip(('sum','carry'),gold):
  x=w[k]*(1 if g else -1);m.append(float(z[0]@np.maximum(x,0)+z[1]@np.minimum(x,0)+w[k+'_b'][0]*(1 if g else -1)))
 return min(m),gold
def run(s,K,c):
 p,w=load(s);Fbase=setup(w);F=lambda h,pre,tag:Fbase(h,pre,tag)+np.array([[-1e-10],[1e-10]]);source=(0,0,1,c);keys=[()]+[x for n in range(1,K+1) for x in product(range(2),repeat=n)];z={():trace(F,None,source)};edges=[(k,(k+(i,))[-K:],i) for k in keys for i in range(2)]
 def block(pre,i):
  out=[]
  for a in BLOCKS[i]:pre=trace(F,pre,tags(a));out.append(pre)
  return out
 for k in keys[1:]:z[k]=block(z[k[:-1]],k[-1])[-1]
 rec=[]
 for sw in range(40):
  changed=0;minmargin=999
  for k,q,i in edges:
   out=block(z[k],i);cc=1 if k else c
   for a,v in zip(BLOCKS[i],out):m,g=rd(w,v[-1],cc,a);cc=g[1];minmargin=min(minmargin,m)
   if not contains(z[q],out[-1]):z[q]=hull(z[q],out[-1]);changed+=1
  span=max(float((a[:,1]-a[:,0]).max()) for a in z.values())
  rec.append(dict(sweep=sw,changed=changed,width=span,margin=minmargin))
  if changed==0 or minmargin<=0:break
 print(s,K,c,rec[-1],flush=True)
 ret=dict(stream=s,K=K,carry=c,source_sha=b.hashfile(p),records=rec,candidate=False)
 if changed or minmargin<=0:return ret
 # Each block edge retains all interior phase tubes; boundary modes are shared, terminal invariants checked via whole graph.
 inter={(k,i):block(z[k],i) for k,q,i in edges};tail={k:z[k][-1].copy() for k in keys};I={(k,i):[v[-1].copy() for v in out[:-1]] for (k,i),out in inter.items()}
 for sw in range(400):
  ch=0;minmargin=999
  a=F(tail[()],None,source)
  if not contains(tail[()],a):tail[()]=hull(tail[()],a);ch+=1
  for k,q,i in edges:
   pre=tail[k];cc=1 if k else c
   for j,tag in enumerate(BLOCKS[i]):
    own=tail[q] if j==len(BLOCKS[i])-1 else I[(k,i)][j];img=F(own,pre,tags(tag))
    if not contains(own,img):
     own=hull(own,img);ch+=1
     if j==len(BLOCKS[i])-1:tail[q]=own
     else:I[(k,i)][j]=own
    pre=own;m,g=rd(w,own,cc,tag);cc=g[1];minmargin=min(minmargin,m)
  if minmargin<=0 or ch==0:break
 ret['tail']=dict(changed=ch,margin=minmargin,sweep=sw)
 print('tail',ret['tail'],flush=True)
 if ch or minmargin<=0:return ret
 ret.update(candidate=True,keys=[list(k) for k in keys],traces=[z[k].tolist() for k in keys],ends=[tail[k].tolist() for k in keys],edges=[dict(pre=list(k),target=list(q),block=i,inter=[v.tolist() for v in I[k,i]],tube=[v.tolist() for v in inter[k,i]]) for k,q,i in edges])
 return ret

def verify(r):
 s,K,c=r['stream'],r['K'],r['carry'];p,ww=load(s);assert b.hashfile(p)==r['source_sha'];w={k:b.dyadic(v) for k,v in ww.items()};eps=Q('1e-5');zero=((Q(0),)*H,)*2;full=((-Q('1.00002'),)*H,(Q('1.00002'),)*H)
 def cv(a):return tuple(tuple(Q(str(x)) for x in row) for row in a)
 def check(x,z,tag):
  if not b.contain(x,z):raise RuntimeError(tag)
 def box(x):
  if not b.contain(x,full) or any(a>z for a,z in zip(*x)):raise RuntimeError('box')
 keys=[tuple(x) for x in r['keys']];assert set(keys)=={()}|{k for n in range(1,K+1) for k in product(range(2),repeat=n)}
 z={k:[cv(v) for v in tr] for k,tr in zip(keys,r['traces'])};e={k:cv(v) for k,v in zip(keys,r['ends'])}
 assert all(len(v)==T+1 for v in z.values())
 assert len(r['edges'])==2*len(keys) and {(tuple(a['pre']),a['block']) for a in r['edges']}==set(product(keys,(0,1)))
 def off(tag):return tuple(sum(Q(v)*w['obs'][i][j] for i,v in enumerate(tag))+w['bias'][j] for j in range(H))
 def F(h,pre,tag):
  z=b.mul(h,w['self'])
  if pre is not None:z=b.add(z,b.mul(pre,w['near']))
  return tuple(tuple(b.tanh_bound(v,bool(i))+(-eps if i==0 else eps) for v in row) for i,row in enumerate(b.shift(z,off(tag))))
 def rd(v,tag,cc):
  sm=sum(tag)+cc;out=(sm%2,sm//2);q=[]
  for k,g in zip(('sum','carry'),out):
   lo,hi=b.shift(b.mul(v,tuple((x,) for x in w[k])),(w[k+'_b'][0],));q.append(lo[0] if g else -hi[0])
  return min(q),out[1]
 try:
  for k in keys:
   for v in z[k]:box(v)
   box(e[k]);check(zero,z[k][0],('init',k));check(z[k][-1],e[k],('tail_entry',k))
  src=(0,0,1,c);check(F(e[()],None,src),e[()],'source_inv')
  for t in range(T):check(F(z[()][t],None,src),z[()][t+1],('source',t))
  margins=[]
  for ed in r['edges']:
   k=tuple(ed['pre']);q=tuple(ed['target']);i=ed['block'];assert q==(k+(i,))[-K:]
   ts=[[cv(v) for v in tr] for tr in ed['tube']];I=[cv(v) for v in ed['inter']]
   assert len(ts)==len(BLOCKS[i]) and len(I)==len(ts)-1 and all(len(tr)==T+1 for tr in ts)
   # Output trace is included in target mode; preserve single edge temporal correlation.
   for t in range(T+1):check(ts[-1][t],z[q][t],('edge_output',k,i,t))
   pred=z[k];pt=e[k];cc=1 if k else c
   for j,(tag,tr) in enumerate(zip(BLOCKS[i],ts)):
    own=e[q] if j==len(ts)-1 else I[j]
    for v in tr:box(v)
    box(own);check(zero,tr[0],('internal_init',k,i,j));check(tr[-1],own,('internal_entry',k,i,j))
    for t in range(T):check(F(tr[t],pred[t],tags(tag)),tr[t+1],('trace',k,i,j,t))
    check(F(own,pt,tags(tag)),own,('tail',k,i,j));m,cc=rd(own,tag,cc)
    if m<=0:raise RuntimeError(('readout',k,i,j,str(m)))
    margins.append(m);pred=tr;pt=own
   assert cc==1
  return dict(proved=True,entry=T,margin=str(min(margins)),modes=len(keys),edges=len(r['edges']),epsilon='1e-5')
 except RuntimeError as er:return dict(proved=False,failed=str(er))
if __name__=='__main__':
 for s,K,c in product((1,2),range(1,5),(0,1)):
  t=time.monotonic();r=run(s,K,c)
  if r['candidate']:r['proof']=verify(r);print(r['proof'],flush=True)
  r['seconds']=time.monotonic()-t;(P/f'blocks-{s}-{K}-{c}.json').write_text(json.dumps(r,indent=2)+'\n')
