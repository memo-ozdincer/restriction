from pathlib import Path
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
import ast,re,random,json,subprocess,time,sys,hashlib,argparse
P=Path(__file__).resolve().parent;BIN=P/'verify_network';ROOT=Path('/tmp/moonshot-sort28');OUT=Path('/tmp/moonshot-sorting-repair')
def read_record():
 text=(ROOT/'README.md').read_text();lines=re.findall(r'^\[\(\d+,\d+\).*\]\s*$',text,re.M)
 net=[ast.literal_eval(l) for l in lines];assert len(net)==13 and sum(map(len,net))==159
 return net
def scalar(n,net,x):
 for lay in net:
  for i,j in lay:
   if (x>>i)&1 and not (x>>j)&1:x^=(1<<i)|(1<<j)
 return x
def sorted_row(n,x):return ((1<<x.bit_count())-1)<<(n-x.bit_count())
def check(n,net,path,cap=64):
 path.write_text(f'{n} {len(net)}\n'+'\n'.join(str(len(l))+' '+' '.join(f'{i} {j}' for i,j in l) for l in net)+'\n')
 t=time.monotonic();r=subprocess.run([str(BIN),str(path),str(cap)],capture_output=True,text=True,timeout=90);assert r.returncode in (0,1),(r.returncode,r.stderr)
 bad=[int(x) for x in r.stdout.split()];assert bool(bad)==bool(r.returncode)
 for x in bad:assert scalar(n,net,x)!=sorted_row(n,x)
 return bad,time.monotonic()-t
class SAT:
 def __init__(self,n,prefix,suffix,solver='cadical195'):
  self.n=n;self.pref=prefix;self.suf=suffix;self.solver=Solver(name=solver,with_proof=True) if solver!='glucose4' else Solver(name=solver);self.v=0;self.cnf=[];self.layers=[];self.inputs=set()
  for _ in range(2):
   es={(i,j):self.var() for i in range(n) for j in range(i+1,n)};idle=[self.var() for _ in range(n)]
   for i in range(n):
    card=CardEnc.equals([idle[i]]+[es[e] for e in es if i in e],bound=1,top_id=self.v,encoding=EncType.seqcounter);self.v=card.nv
    for cl in card.clauses:self.add(cl)
   self.layers.append((es,idle))
 def var(self):self.v+=1;return self.v
 def add(self,cl):self.cnf.append(cl);self.solver.add_clause(cl)
 def vect(self):return [self.var() for _ in range(self.n)]
 def eq(self,a,b,cond=None):
  p=[-cond] if cond else [];self.add(p+[-a,b]);self.add(p+[a,-b])
 def comp(self,x,y,a,b,cond=None):
  p=[-cond] if cond else []
  for cl in [[-a,x],[-a,y],[a,-x,-y],[b,-x],[b,-y],[-b,x,y]]:self.add(p+cl)
 def add_row(self,row):
  x=scalar(self.n,self.pref,row)
  if x in self.inputs:return False
  self.inputs.add(x);inp=self.vect()
  for j,v in enumerate(inp):self.add([v if x>>j&1 else -v])
  for es,idle in self.layers:
   out=self.vect()
   for i,j in es:self.comp(inp[i],inp[j],out[i],out[j],es[i,j])
   for i in range(self.n):self.eq(inp[i],out[i],idle[i])
   inp=out
  for lay in self.suf:
   out=self.vect();used=set()
   for i,j in lay:self.comp(inp[i],inp[j],out[i],out[j]);used|={i,j}
   for i in range(self.n):
    if i not in used:self.eq(inp[i],out[i])
   inp=out
  s=sorted_row(self.n,row)
  for j,v in enumerate(inp):self.add([v if s>>j&1 else -v])
  return True
 def candidate(self,lim=10000):
  self.solver.conf_budget(lim);r=self.solver.solve_limited(expect_interrupt=True)
  if r is not True:return r,None
  m=set(x for x in self.solver.get_model() if x>0);net=[[e for e,v in es.items() if v in m] for es,idle in self.layers]
  return True,net
 def dump(self,path):
  with path.open('w') as f:
   f.write(f'p cnf {self.v} {len(self.cnf)}\n');f.writelines(' '.join(map(str,c))+' 0\n' for c in self.cnf)
def one(n,net,w,out,cap=120):
 out.mkdir(exist_ok=True,parents=True);now=time.monotonic();rng=random.Random(20261203+w);a=SAT(n,net[:w],net[w+3:]);initial=[]
 for weight in range(1,n):
  row=sum(1<<i for i in rng.sample(range(n),weight));initial.append(row);a.add_row(row)
 for _ in range(8):
  row=rng.randrange(1<<n);initial.append(row);a.add_row(row)
 rows=[];result='timeout';proof=None;network=None
 while time.monotonic()-now<cap:
  t=time.monotonic();ok,unknown=a.candidate();elapsed=time.monotonic()-t
  if ok is None:result='conflict_limit';rows.append(dict(status=result,stats=a.solver.accum_stats(),seconds=elapsed));break
  if not ok:
   result='unsat';a.dump(out/'terminal.cnf');p=a.solver.get_proof();(out/'terminal.drat').write_text('\n'.join(p or []));t=time.monotonic();b=Solver(name='glucose4',bootstrap_with=a.cnf);b.conf_budget(10000);r=b.solve_limited(expect_interrupt=True);proof=dict(independent_glucose=r,seconds=time.monotonic()-t,stats=b.accum_stats(),proof_lines=len(p or []));b.delete();break
  candidate=net[:w]+unknown+net[w+3:];bad,et=check(n,candidate,out/'candidate.txt',64)
  row=dict(candidate=unknown,counterexamples=bad,sat_seconds=elapsed,exact_seconds=et,stats=a.solver.accum_stats());rows.append(row)
  if not bad:result='verified';network=candidate;break
  added=sum(a.add_row(x) for x in bad);assert added>0,'SAT candidate violates an already constrained row';row['unique_new_prefix_rows']=added
  if len(rows)%10==0:print('window',w,'attempt',len(rows),'constraints',len(a.inputs),'seconds',time.monotonic()-now,flush=True)
 ret=dict(n=n,window=w,hypothesis='3→2 replacement',result=result,initial=initial,rows=rows,constraints=len(a.inputs),variables=a.v,clauses=len(a.cnf),seconds=time.monotonic()-now,unsat_control=proof,network=network);(out/'result.json').write_text(json.dumps(ret,indent=2));print('window',w,result,'attempts',len(rows),'rows',len(a.inputs),'seconds',ret['seconds'],flush=True);return ret
if __name__=='__main__':
 args=argparse.ArgumentParser();args.add_argument('--window',type=int,default=-1);args.add_argument('--smoke',action='store_true');args.add_argument('--out',default=str(OUT));a=args.parse_args();out=Path(a.out);out.mkdir(exist_ok=True,parents=True)
 if a.smoke:
  net=[[(0,1)],[],[(1,2)],[(0,1)]];bad,_=check(3,net,out/'smoke-original.txt');assert not bad;r=one(3,net,0,out/'smoke',30);assert r['result']=='verified';sys.exit()
 net=read_record()
 if a.window==-1:
  bad,seconds=check(28,net,out/'record.txt');assert not bad;(out/'record.json').write_text(json.dumps(dict(network=net,n=28,depth=13,comparators=159,verified_binary_inputs=2**28,seconds=seconds,source_sha256=hashlib.sha256((ROOT/'README.md').read_bytes()).hexdigest()),indent=2));print('record verified',seconds,flush=True)
 else:assert 0<=a.window<11;one(28,net,a.window,out/f'window{a.window:02d}')
