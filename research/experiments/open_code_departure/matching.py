import json,random,itertools
from pathlib import Path
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from itertools import combinations
rng=random.Random(20261203)
def make(k):
   fixed=[];pairs=[rng.sample([10,12,18,20],2) for _ in range(6)]
   for g in range(6):
      for j in [0,1]:
         h=(g+j+1)%6
         fixed.append(1<<30 | ([7,25][j] <<(5*g)) | (pairs[h][j]<<(5*h)))
   assert all((a&b).bit_count()<=2 for a,b in combinations(fixed,2))
   return fixed
def solve(fixed,missing):
   tokens=[sum(1<<(5*g+i) for i in t) for g in range(6) for t in combinations(range(5),3)]
   tokens=[v for v in tokens if not any(v&f==v for f in fixed)]
   vs=[];cs=[];pool=IDPool();incs=[[] for i in tokens]
   for i,j in combinations(range(len(tokens)),2):
      if (tokens[i].bit_length()-1)//5==(tokens[j].bit_length()-1)//5:continue
      v=tokens[i]|tokens[j]
      if any((v&f).bit_count()>2 for f in fixed):continue
      var=pool.id(); vs.append((v,var));incs[i].append(var);incs[j].append(var)
   dummies=[]
   for adj in incs:
      d=pool.id();dummies.append(d)
      con=CardEnc.equals(adj+[d],bound=1,vpool=pool,encoding=EncType.seqcounter)
      cs+=con.clauses
   cs+=CardEnc.atmost(dummies,bound=missing,vpool=pool,encoding=EncType.seqcounter).clauses
   for (a,i),(b,j) in combinations(vs,2):
      if (a&b).bit_count()>=3:cs.append([-i,-j])
   with Solver(name='cadical195',bootstrap_with=cs) as sol:
      sol.conf_budget(12000)
      ok=sol.solve_limited()
      ret=dict(ok=ok,variables=len(vs),conflicts=sol.accum_stats()['conflicts'])
      if ok:
         model=set(sol.get_model());ret['extra']=fixed+[v for v,i in vs if i in model]
      return ret
def construct(extra):
    oa=[sum(1<<(5*x+((a*x*x+b*x+c)%5)) for x in range(5)) |1<<(25+a) for a,b,c in itertools.product(range(5),repeat=3)]
    full=oa+extra
    assert len(set(full))==len(full) and all(v.bit_count()==6 and v.bit_length()<=31 for v in full)
    assert all((a^b).bit_count()>=8 for a,b in combinations(full,2))
    return full
with open('matching.jsonl','w') as out:
 for k in range(32):
    f=make(k)
    for m in [0,2]:
       result=solve(f,m); print(json.dumps(dict(template=k,missing=m,fixed=f,**result)),file=out,flush=True)
       if result['ok']:
           full=construct(result['extra']);Path('candidate.json').write_text(json.dumps(full))
           print('HIT',len(full),k,m);quit()
