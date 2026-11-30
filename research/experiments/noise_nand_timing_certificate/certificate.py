"""Rational interval certificate for historical seed42 two-channel weights.

The checker uses exact Fraction affine arithmetic and correctly rounded
Decimal.exp (Python specification) enlarged by one representable Decimal
in each direction. Fixed-grid outward rounding prevents fraction growth.
The certificate covers the exact real dynamics plus arbitrary per-coordinate
additive errors <= 1e-5 after each update. The machine-implementation
corollary is explicitly conditional on numerical bounds; it does not
rely on empirical trajectories for inequality validation.
"""
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import hashlib,json,math,struct
ROOT=Path(__file__).resolve().parent
FILE=ROOT.parent/'noise_capacity_comparison/results/nand-42-noise30-h2-u0.json'
V={'L0':[['.938','-.921'],['.940','-.919']], 'L1':[['-.980','-.144'],['-.978','-.138']],
   'G00':[['-1.00002','-1.00002'],['-.9999','-.99']], 'G01':[['-.998','-.995'],['-.970','-.825']],
   'G11':[['.984','.967'],['.998','.996']]}
B={k:tuple(tuple(Q(x) for x in row) for row in v) for k,v in V.items()}
FULL=((Q('-1.00002'),)*2,(Q('1.00002'),)*2)
EPS=Q('0.00001');GRID=10**16
cl={0:['L0','G11'],1:['L1','G00','G01']}
def grid(x,up=False):
 a=x*GRID
 return Q(-((-a.numerator)//a.denominator) if up else a.numerator//a.denominator,GRID)
def exp_bound(z,up):
 with localcontext() as c:
  c.prec=70;c.rounding=ROUND_CEILING if up else ROUND_FLOOR
  x=Decimal(z.numerator)/Decimal(z.denominator)
  y=x.exp() # Decimal guarantees correctly rounded exp using ROUND_HALF_EVEN
  return Q(y.next_plus() if up else y.next_minus())
def tanh_bound(z,up):
 e=exp_bound(2*z,up)
 return grid((e-1)/(e+1),up)
def boxadd(a,b):
 return tuple(tuple(x+y for x,y in zip(A,B)) for A,B in zip(a,b))
def boxlin(b,W):
 l,u=b;out=[]
 for j in range(len(W[0])):
  out.append((sum(min(l[i]*W[i][j],u[i]*W[i][j]) for i in range(len(l))),sum(max(l[i]*W[i][j],u[i]*W[i][j]) for i in range(len(l)))))
 return tuple(tuple(z) for z in zip(*out))
def addconst(b,c):return tuple(tuple(v+x for v,x in zip(r,c)) for r in b)
def step(W,b,tag,children=()):
 z=boxlin(b,W['self'])
 if children:z=boxadd(z,boxlin(boxadd(*children),W['left']))
 z=addconst(z,tuple(x+y for x,y in zip(W['obs'][tag],W['bias'])))
 return tuple(tuple(tanh_bound(v,bool(i)) + (-EPS if i==0 else EPS) for v in r) for i,r in enumerate(z))
def contained(a,b):return all(x>=y for x,y in zip(a[0],b[0])) and all(x<=y for x,y in zip(a[1],b[1]))
def floats(x):
 if isinstance(x,(list,tuple)):return [floats(y) for y in x]
 return float(x)
def main():
 r=json.loads(FILE.read_text())
 def q(x):
  if isinstance(x,list):return tuple(q(y) for y in x)
  # Stored JSON numbers must equal their actual binary32 weight values.
  assert struct.unpack('f',struct.pack('f',float(x)))[0]==float(x)
  return Q(float(x))
 W={k:q(v) for k,v in r['weights'].items()}
 assert contained(step(W,FULL,2,[FULL,FULL]),FULL)
 assert all(contained(step(W,FULL,j),FULL) for j in (0,1))
 rows=[];attract={}
 for tag,p in [('L0',None),('L1',None),('G00',(0,0)),('G01',(0,1)),('G11',(1,1))]:
  opts=[()] if p is None else list(product(*[cl[v] for v in p]));
  if p==(0,1):opts+=list(product(cl[1],cl[0]))
  target=B[tag];obs=int(tag[-1]) if p is None else 2
  for children in opts:
   cs=[B[k] for k in children];F=lambda z:step(W,z,obs,cs)
   im=F(target);assert contained(im,target),(tag,children,'invariance',floats(im))
   z=FULL
   for k in range(1,201):
    z=F(z)
    if contained(z,target):break
   assert k<201 and contained(z,target),(tag,children,'attraction')
   # Children may vary adversarially each tick within their specified types.
   attract[tag]=max(attract.get(tag,0),k)
   rows.append(dict(tag=tag,children=children,entry_ticks=k,invariant_image=floats(im),entry_image=floats(z)))
  d=tuple((row[1]-row[0],) for row in W['out']);qv=addconst(boxlin(target,d),(W['ob'][1]-W['ob'][0],));v=1 if tag in cl[1] else 0
  # Also leave margin for conservative readout logit-difference bound.
  assert qv[0][0]>Q('.0001') if v else qv[1][0]<Q('-.0001'),(tag,qv)
  rows.append(dict(tag=tag,value=v,logit1_minus_0=floats(qv)))
 # For arbitrary inputs in the global box, one exact update is in [-1,1], with epsilon slack.
 # Bound linear float32 expression via straightforward scalar operations, allowing FMA.
 u=Q(1,2**24);eta=Q(1,2**149);R=FULL[1][0]
 def rounderr(z):return u*z+eta
 # Bound |dot(a,w)| and error in dot2 including input perturbation.
 def mbound(A,j):return sum(abs(x[j]) for x in A)
 aff=[]
 for j in range(2):
  S=R*mbound(W['self'],j);se=3*u*S+4*eta
  N=2*R*mbound(W['left'],j);ne=(rounderr(2*R)*mbound(W['left'],j))+3*u*(N+rounderr(2*R)*mbound(W['left'],j))+4*eta
  O=max(abs(row[j]) for row in W['obs'])+abs(W['bias'][j]);oe=rounderr(O)
  e1=rounderr(S+se+N+ne);e2=rounderr(S+se+N+ne+e1+O+oe)
  aff.append(se+ne+oe+e1+e2)
 assert max(aff)<EPS-Q('0.000001')
 # Each output logit is dot2 plus bias; absolute roundoff bound under
 # the same scalar round-to-nearest arithmetic model.
 readerr=[]
 for j in range(2):
  S=R*mbound(W['out'],j);se=3*u*S+4*eta
  readerr.append(se+rounderr(S+se+abs(W['ob'][j])))
 # Recompute certified conservative margin directly from rational boxes.
 exactmargin=min(min(abs(a[0]),abs(a[1])) for a in [
  tuple(z[0] for z in addconst(boxlin(B[tag],tuple((row[1]-row[0],) for row in W['out'])),(W['ob'][1]-W['ob'][0],))) for tag in B])
 assert exactmargin-sum(readerr)>Q('.17')
 # Even after subtract-max rounding, exponential inputs are in [-20,0].
 max_abslogit=max(R*mbound(W['out'],j)+abs(W['ob'][j])+readerr[j] for j in range(2))
 assert 2*max_abslogit+rounderr(2*max_abslogit)<Q(20)
 # With logit margin > .17, subtract-max under float rounding leaves
 # the runner-up exponent <= -.169 (wide slack from readout rounding).
 # Exp error <= .001 on [-20,0] leaves exp gap > .15. After normalization
 # probability margin > .07, even allowing .001 probability error.
 assert exp_bound(Q('-.169'),True)<Q('.85')
 
 out=dict(checkpoint_sha256=hashlib.sha256(FILE.read_bytes()).hexdigest(),boxes=V,full_box=floats(FULL),postactivation_error=float(EPS),entry_ticks=attract,rows=rows,
  affine_fp32_error_upper_bound=floats(aff),remaining_tanh_error_budget=float(EPS-max(aff)),
  readout_fp32_logit_error_upper_bounds=floats(readerr),minimum_exact_logit_margin=float(exactmargin),minimum_machine_logit_margin=float(exactmargin-sum(readerr)),
  induction_bound=f"{max(attract['L0'],attract['L1'])} + {max(attract[k] for k in ('G00','G01','G11'))}*depth",
  scope="real arithmetic and arbitrary bounded postactivation perturbations; binary32 corollary conditional on round-to-nearest dot2/add model and tanh absolute error below remaining budget, exp absolute error <= .001 on [-20,0] and normalization error <= .001 (or direct argmax readout)")
 (ROOT/'certificate.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
