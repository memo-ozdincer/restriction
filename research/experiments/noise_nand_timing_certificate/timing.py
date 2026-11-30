import argparse,collections,hashlib,json
from pathlib import Path
import numpy as np
import circuits as circ
ROOT=Path(__file__).resolve().parent

def bitfield(a,n):return [(int(a)>>j)&1 for j in range(n)]
def operands(n,N=16):
 rng=np.random.default_rng(6028831+n)
 out=[]
 for _ in range(N//2):
  out.append((circ.intbits(rng.integers(2,size=n)),circ.intbits(rng.integers(2,size=n)),'random'))
 # Carry chain of exactly L low bits, with randomized complementary bits
 # above the least significant generate bit through the chain.
 for j in range(N-N//2):
  L=max(2,n-(j%4)*(n//8));a=b=1
  for i in range(1,L):
   if j==0 or rng.integers(2):a|=1<<i
   else:b|=1<<i
  if j!=0 and L<n:
   for i in range(L+1,n):
    if rng.integers(2):a|=1<<i
    if rng.integers(2):b|=1<<i
  out.append((a,b,'carry'+str(L)))
 return out

def bank(k):
 if k.startswith('adder'):
  _,n,style=k.split('-');n=int(n);p=operands(n,N=16 if n==64 else 8);c=circ.C(2*n);o=c.add(list(range(n)),list(range(n,2*n)),style)
  X=np.array([bitfield(a,n)+bitfield(b,n)+[0] for a,b,c0 in p],int);y=np.array([bitfield(a+b,n+1) for a,b,c0 in p]);types=[z[2] for z in p]
 elif k=='multiplier-8':
  n=8;rng=np.random.default_rng(83788);p=rng.integers(256,size=(16,2));c=circ.C(2*n);o=c.multiply(list(range(n)),list(range(n,2*n)),'carrysave')
  X=np.array([bitfield(a,n)+bitfield(b,n)+[0] for a,b in p]);y=np.array([bitfield(int(a)*int(b),2*n) for a,b in p]);types=['random']*len(X)
 elif k=='dag-10000':
  rng=np.random.default_rng(63551);c=circ.C(64)
  prev=list(range(64))
  for level in range(20):
   L=[]
   for i in range(500):L.append(c.nd(int(rng.choice(prev)),int(rng.choice(prev))))
   prev=L
  o=list(range(c.n+1,len(c.ch)));X=np.c_[rng.integers(2,size=(4,64)),np.zeros(4,int)];V=np.zeros((len(X),len(c.ch)),int);V[:,:X.shape[1]]=X
  for i,(a,b) in enumerate(c.ch):
   if a>=0:V[:,i]=1-V[:,a]*V[:,b]
  y=V[:,o];types=['random']*len(X)
 else:raise ValueError(k)
 ch=np.array(c.ch);o=np.array(o);V=np.zeros((len(X),len(ch)),int);V[:,:X.shape[1]]=X
 for i,(a,b) in enumerate(ch):
  if a>=0:V[:,i]=1-(V[:,a]&V[:,b])
 assert np.array_equal(V[:,o],y)
 leaf=ch[:,0]<0;x=np.zeros((len(X),len(ch),3),'f');x[:,leaf,0]=1-X;x[:,leaf,1]=X;x[:,~leaf,2]=1
 D=max(c.dep[i] for i in o);meta=dict(depth=D,gate_count=int((~leaf).sum()),output_count=len(o),inputs=len(X),input_sha256=hashlib.sha256(X.tobytes()).hexdigest(),operand_types=types)
 return ch,o,x,V,np.array(c.dep),meta

def grouped(good,first,lastwrong,hadcorrect,everwrong_after,t):
 first[(first<0)&good]=t
 lastwrong[~good]=t
 everwrong_after |= hadcorrect&(~good);hadcorrect |= good

def run(w,ch,o,x,V,dep,D):
 N=len(ch);B=len(x);H=len(w['bias']);M=w['left'] if 'left' in w else w['near'];ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T
 reg=2*(D+1);end=8*(D+1);marks={D+1,reg,4*(D+1),end}
 # modest chunks for consistent memory; track each input throughout entire window
 rows=[]
 for s in range(0,B,2):
  xx=x[s:s+2];z=V[s:s+2];n=len(xx);h=np.zeros((n,N,H),'f');bx=xx@w['obs']+w['bias']
  first=np.full(n,-1);lastwrong=np.zeros(n,int);had=np.zeros(n,bool);badlater=np.zeros(n,bool)
  gf=np.full(n,-1);gl=np.zeros(n,int);gh=np.zeros(n,bool);gb=np.zeros(n,bool)
  snapshots={};series=[]
  gate_truth=z[:,ix]
  for t in range(1,end+1):
   near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@M+bx)
   logits=h@w['out']+w['ob']
   p=(logits>0) if logits.ndim==2 else (logits[...,1]>logits[...,0])
   # Greedy sigmoid/softmax rounding threshold matches argmax/tie 0; logit
   # sign could differ only for extremely near-zero logits, explicitly
   # validate below at registered tick against actual probability decode.
   if logits.ndim==2:
    pp=np.exp(-np.logaddexp(0.,-logits));p=pp>.5
   else:
    zz=logits-logits.max(axis=-1,keepdims=True);pp=np.exp(zz);pp/=pp.sum(axis=-1,keepdims=True);p=pp.argmax(-1)
   err=p!=z;oe=err[:,o].sum(1);ge=err[:,ix].sum(1)
   grouped(oe==0,first,lastwrong,had,badlater,t);grouped(ge==0,gf,gl,gh,gb,t)
   series.append([int(oe.sum()),int((oe==0).sum()),int(ge.sum()),int((ge==0).sum())])
   if t in marks:
    snapshots[str(t)]=dict(output_errors=oe.tolist(),gate_errors=ge.tolist(),leaf_errors=err[:,dep==0].sum(1).tolist(),gate_errors_by_depth=[int(err[:,dep==i].sum()) for i in range(1,int(dep.max())+1)])
  rows.append(dict(start=s,n=n,first_correct=first.tolist(),persistent_correct=[int(t+1) if t<end else None for t in lastwrong],ever_correct_then_wrong=badlater.tolist(),first_all_gates_correct=gf.tolist(),persistent_all_gates_correct=[int(t+1) if t<end else None for t in gl],all_gates_ever_correct_then_wrong=gb.tolist(),snapshots=snapshots,series=series))
 return dict(registered=reg,extended=end,rows=rows)

def main():
 p=argparse.ArgumentParser();p.add_argument('--policy',required=True);p.add_argument('--out',required=True);p.add_argument('--bank',required=True);a=p.parse_args()
 r=json.loads(Path(a.policy).read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};ch,o,x,V,dep,m=bank(a.bank)
 R=run(w,ch,o,x,V,dep,m['depth']);R.update(bank=a.bank,meta=m,policy=Path(a.policy).name,policy_sha256=hashlib.sha256(Path(a.policy).read_bytes()).hexdigest(),seed=r['seed'],mode=r['mode'],parameters=sum(v.size for v in w.values()))
 Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')
 print(a.bank,R['policy'],m['depth'],sum(v is not None for r0 in R['rows'] for v in r0['persistent_correct']),len(x),flush=True)
if __name__=='__main__':main()
