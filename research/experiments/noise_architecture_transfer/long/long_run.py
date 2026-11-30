import argparse,hashlib,json
from pathlib import Path
import numpy as np
import run,cells,scale,mixed_bank as mb

def nand_bank(task):
 rng=np.random.default_rng(80444)
 if task=='mul8': c,o,f=scale.spec('mul',8,'carrysave',rng);n=32
 else:c,o,f=scale.spec('dag',10000,'100-16-0',rng);n=4
 rows=[f() for _ in range(n)];raw=np.array([r[0] for r in rows]);y=np.zeros((n,len(c.ch)),int);y[:,:c.n]=raw;ch=np.array(c.ch);lf=ch[:,0]<0
 for i,(a,b) in enumerate(ch):
  if a>=0:y[:,i]=1-y[:,a]*y[:,b]
 assert np.array_equal(y[:,o],np.array([r[1] for r in rows]))
 x=np.zeros((n,len(ch),3),'f');x[:,lf,:2]=np.eye(2,dtype='f')[y[:,lf]];x[:,~lf,2]=1
 return ch,x,y,np.array(o),max(c.dep)
def mixed_graph(layers):
 c=[(-1,-1)]*8
 for layer in range(layers):
  p=8*layer
  for j in range(8):c.append((p+j,p+(j+1)%8))
 last=list(range(len(c)-8,len(c)))
 while len(last)>1:
  q=[]
  for a,b in zip(last[::2],last[1::2]):q.append(len(c));c.append((a,b))
  last=q
 c=np.array(c[::-1]);g=c[:,0]>=0;c[g]=len(c)-1-c[g]
 seen={0}
 for i in range(len(c)):
  if i in seen and c[i,0]>=0:seen.update(c[i])
 assert len(seen)==len(c)
 return c
def mixed_short():
 c=mixed_graph(12);rng=np.random.default_rng(809600);x,y=mb.tasks(c,rng,1024,'mixed',False)
 pools=[[],[],[]];ys=[[],[],[]]
 for _ in range(1000):
  z,t=mb.tasks(c,rng,256,'mixed',False)
  for k in range(3):
   ix=np.flatnonzero(t[:,0]==k)[:max(0,256-sum(len(a) for a in pools[k]))]
   if len(ix):pools[k].append(z[ix]);ys[k].append(t[ix])
  if all(sum(len(a) for a in q)==256 for q in pools):break
 xx=np.concatenate([a for q in pools for a in q]);yy=np.concatenate([a for q in ys for a in q]);assert len(xx)==768
 xf,yf=mb.flip_pairs(c,rng,256)
 return [(c,xx,yy,np.array([0]),mb.depth(c)),(c,xf,yf,np.array([0]),mb.depth(c))]
def banks(d):
 if d=='nand':return {k:nand_bank(k) for k in ('mul8','dag10000-d100')}
 c=mixed_graph(64);x,y=mb.tasks(c,np.random.default_rng(90904),128,'mixed',False);a,b=mixed_short()
 return {'mixed-dag64':(c,x,y,np.array([0]),mb.depth(c)), 'structured-balanced':a,'flip-structured':b}
def evaluate(kind,w,bank,pair=False):
 ch,x,y,o,D=bank;T=2*(D+1);g=ch[:,0]>=0;n=len(y);gc=gn=allg=outc=outbits=outn=0;expected=0;outexp=0;pairc=0;C=w['out'].shape[-1];label=np.zeros(C,int);labelgood=np.zeros(C,int)
 for s in range(0,n,4):
  p,_=cells.forward(kind,w,x[s:s+4],ch,T,allnodes=True);z=y[s:s+4];right=p.argmax(-1)==z;probs=np.take_along_axis(p,z[...,None],axis=-1)[...,0]
  gc+=int(right[:,g].sum());gn+=int(right[:,g].size);allg+=int(right[:,g].all(1).sum());expected+=float(probs[:,g].astype('d').sum())
  outc+=int(right[:,o].all(1).sum());outbits+=int(right[:,o].sum());outn+=right[:,o].size;outexp+=float(probs[:,o].astype('d').sum())
  label+=np.bincount(z[:,o].ravel(),minlength=C);labelgood+=np.bincount(z[:,o][right[:,o]],minlength=C)
  if pair:pairc+=int(right[:,o].all(1).reshape(-1,2).all(1).sum())
 return dict(n=n,nodes=len(ch),depth=D,ticks=T,gate_correct=gc,gate_count=gn,gate_expected=expected/gn,all_gates=allg,output_correct=outc,output_bits=outbits,output_count=outn,output_expected=outexp/outn,labels=label.tolist(),correct_by_class=labelgood.tolist(),pair_both=pairc if pair else None,bank_sha256=hashlib.sha256(ch.tobytes()+x.tobytes()+y.tobytes()+o.tobytes()).hexdigest())
def main(a):
 f=Path(a.policy);r=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};e={k:evaluate(r['kind'],w,b,k.startswith('flip')) for k,b in banks(r['domain']).items()};o={k:r[k] for k in ('domain','kind','mode','seed')};o['eval']=e;o['source_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();Path(a.out).write_text(json.dumps(o)+'\n');print(f.name,[(k,v['all_gates']/v['n']) for k,v in e.items()],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--policy',required=True);p.add_argument('--out',required=True);main(p.parse_args())
