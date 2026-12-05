from pathlib import Path
import sys,json,time,numpy as np,hashlib
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'noise_nand_timing_certificate'))
import timing,certificate
W0=json.load(open(certificate.FILE));w={k:np.array(v,dtype=np.float64) for k,v in W0['weights'].items()}
assert hashlib.sha256(certificate.FILE.read_bytes()).hexdigest()==json.load(open(certificate.ROOT/'certificate.json'))['checkpoint_sha256'] if 'checkpoint_sha256' in json.load(open(certificate.ROOT/'certificate.json')) else True
L={k:np.nextafter(np.array(v[0],dtype=float),np.inf) for k,v in certificate.B.items()};U={k:np.nextafter(np.array(v[1],dtype=float),-np.inf) for k,v in certificate.B.items()}
def inbox(h,k):return np.all((h>=L[k])&(h<=U[k]),axis=-1)
def output(h):
 z=h@w['out']+w['ob'];return (z[...,1]>z[...,0]).astype(int)
def run(ch,o,x,V,dep,kind):
 B,N,_=x.shape;ix=np.flatnonzero(ch[:,0]>=0);lf=np.flatnonzero(ch[:,0]<0);a,b=ch[ix].T
 T=15+5*int(dep.max());h=np.zeros((B,N,2));bx=x@w['obs']+w['bias'];cert=np.full((B,N),-1,dtype=np.int8);n=0;first=None;zd=0;t0=time.perf_counter()
 for t in range(1,T+1):
  if kind in ('dense','dense_fixed'):
   near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@w['left']+bx);n+=B*N
   if kind=='dense' and first is None and np.array_equal(output(h),V):first=t
   continue
  if kind=='static':
   mask=t<=15+5*dep;rows,cols=np.nonzero(np.broadcast_to(mask,(B,N)))
  else:
   rows,cols=np.nonzero(cert<0)
   if not len(rows):break
  aa=ch[cols,0];bb=ch[cols,1];zz=np.zeros((len(rows),2));g=aa>=0;zz[g]=h[rows[g],aa[g]]+h[rows[g],bb[g]]
  h[rows,cols]=np.tanh(h[rows,cols]@w['self']+zz@w['left']+bx[rows,cols]);n+=len(rows)
  if kind=='static':continue
  # All decisions are simultaneous from previous certificates. Do not use V.
  nxt=cert.copy()
  leaf=cert[:,lf]<0
  for bit,k in ((0,'L0'),(1,'L1')):
   ok=leaf&(x[:,lf,bit]==1)&inbox(h[:,lf],k)
   part=nxt[:,lf].copy();part[ok]=bit;nxt[:,lf]=part
  ca,cb=cert[:,a],cert[:,b];both=(ca>=0)&(cb>=0);onezero=(ca==0)|(cb==0)
  known=both if kind=='membership' else both|onezero
  bit0=both&(ca==1)&(cb==1);bit1=known&~bit0
  open_=cert[:,ix]<0
  p0=open_&bit0&inbox(h[:,ix],'G11')
  p1=open_&bit1&(inbox(h[:,ix],'G00')|inbox(h[:,ix],'G01'))
  part=nxt[:,ix].copy();part[p0]=0;part[p1]=1;nxt[:,ix]=part
  zd+=int((p1&~both).sum())
  cert=nxt
  if np.all(cert>=0):
   first=t;break
 dt=time.perf_counter()-t0
 good=output(h)==V
 if kind in ('membership','short'):
  assert np.all(cert>=0) and np.array_equal(cert,V)
 return {'arm':kind,'deadline':T,'elapsed':dt,'node_updates':n,'first_all_correct_or_certified':first,'all_nodes_correct':int(good.sum()),'all_nodes_total':good.size,'all_examples_exact':int(good.all(1).sum()),'inputs':B,'early_short_circuit_freezes':zd}
if __name__=='__main__':
 results=[]
 for k in ('adder-64-prefix','adder-64-ripple','multiplier-8','dag-10000'):
  ch,o,x,V,d,m=timing.bank(k);r={'bank':k,'meta':m,'rows':[]}
  for arm in ('dense','static','membership','short'):
   q=run(ch,o,x,V,d,arm);r['rows'].append(q);print(k,q,flush=True)
  results.append(r);(P/'results.json').write_text(json.dumps({'source_sha256':hashlib.sha256(certificate.FILE.read_bytes()).hexdigest(),'banks':results},indent=2))
