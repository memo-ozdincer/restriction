from pathlib import Path
import sys,json,gzip,numpy as np
from fractions import Fraction as Q
from itertools import product
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));from synthesize import dyadic,hashfile,mul,shift,add,tanh_bound,contain
E=Q('1e-5');src=P.parent/'noise_addition_selected'/'results';prev=P.parent/'paper2_native_transient_induction_20261203'
def cv(x):return tuple(tuple(Q(str(z)) for z in a) for a in x)
def serialize(x):return [[str(z) for z in row] for row in x]
def run(s,c):
 path=src/f'noise30-{s}.json';raw=json.load(open(path));w={k:dyadic(np.array(v)) for k,v in raw['weights'].items()}
 r={tag:json.load(open(prev/f'wave-{s}-{tag}-{c}.json')) for tag in ['01','10']}
 avail=[a for a,v in r.items() if v.get('proof',{}).get('proved')]
 if len(avail)<2:return {'stream':s,'carry':c,'status':'missing one or more exact homogeneous sets','available':avail}
 W={tag:cv(r[tag]['W']) for tag in avail};B={tag:list(map(cv,r[tag]['B'])) for tag in avail}
 def F(x,y,tag):
  o=tuple(sum(Q(v)*w['obs'][j][i] for j,v in enumerate([int(tag[0]),int(tag[1]),0,0]))+w['bias'][i] for i in range(16))
  u=shift(add(mul(x,w['self']),mul(y,w['near'])),o)
  return u
 failures=[];checks=[]
 for a,b in [('01','10'),('10','01')]:
  for t in range(-1,26):
   x,y,d=(W[b],W[a],W[b]) if t==-1 else ((W[b] if t==0 else B[b][min(t-1,24)]),B[a][min(t,24)],B[b][min(t,24)])
   u=F(x,y,b)
   z=tuple(tuple(tanh_bound(v,bool(i))+(-E if i==0 else E) for v in row) for i,row in enumerate(u))
   ok=contain(z,d);checks.append({'from':a,'to':b,'phase':t,'contained':ok})
   if not ok:
    # To prove NONCONTAINMENT, use inward rounding at exact box corner.
    # tanh_bound(lower endpoint, True) provides upper bound of min;
    # tanh_bound(upper endpoint, False) lower bound of max.
    for i in range(16):
     true_lo_ub=tanh_bound(u[0][i],True)-E
     true_hi_lb=tanh_bound(u[1][i],False)+E
     if true_lo_ub<d[0][i] or true_hi_lb>d[1][i]:
      lower=true_lo_ub<d[0][i];value=true_lo_ub if lower else true_hi_lb;bd=d[0 if lower else 1][i]
      failures.append({'from':a,'to':b,'phase':t,'coordinate':i,'side':'lower' if lower else 'upper','image_bound':str(value),'target_endpoint':str(bd),'strict_violation':float(abs(value-bd))});break
 return {'stream':s,'carry':c,'source_sha':hashfile(path),'checks':checks,'strict_witnesses':failures}
if __name__=='__main__':
 r=[run(s,c) for s,c in product((1,2),(0,1))]
 (P/'interfaces.json').write_text(json.dumps(r,indent=2))
 for x in r:print(x['stream'],x['carry'],x.get('status','checked'),len(x.get('strict_witnesses',[])),x.get('strict_witnesses',[None])[0] if x.get('strict_witnesses') else None)
