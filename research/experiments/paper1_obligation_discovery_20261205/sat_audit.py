import json,pathlib,subprocess,sys,time,concurrent.futures
from pysat.formula import CNF
from pysat.solvers import Solver
P=pathlib.Path(__file__).resolve().parent
def build(n,m,d):
 cnf=CNF(); counter=0
 def new(k):
  nonlocal counter
  a=list(range(counter+1,counter+k+1));counter+=k;return a
 def onehot(a,exact=True):
  if exact:cnf.append(a)
  for i in range(len(a)):
   for j in range(i):cnf.append([-a[i],-a[j]])
 # matrix bits
 b=[new(n*n) for _ in range(d+1)]
 for i in range(n*n):cnf.append([b[0][i] if (m>>i)&1 else -b[0][i]])
 for i in range(n*n):cnf.append([b[d][i] if i//n==i%n else -b[d][i]])
 allc=[];allt=[]
 for t in range(d):
  c=new(n);q=new(n);u=new(n);allc.append(c);allt.append(q)
  onehot(c);onehot(q,False)
  for i in range(n):cnf.append([-c[i],-q[i]])
  for i in range(n):
   for j in range(n):
    v=b[t][i*n+j];w=b[t+1][i*n+j]
    # c_i => u_j == v
    cnf.append([-c[i],-u[j],v]);cnf.append([-c[i],u[j],-v])
    # target_i false => w=v
    cnf.append([q[i],-v,w]);cnf.append([q[i],v,-w])
    # target_i true => w=v xor u_j
    cnf.append([-q[i],v,u[j],-w]);cnf.append([-q[i],v,-u[j],w]);cnf.append([-q[i],-v,u[j],w]);cnf.append([-q[i],-v,-u[j],-w])
 return cnf,allc,allt
def single(n,m,d,solver):
 t=time.monotonic();cnf,c,q=build(n,m,d)
 with Solver(name=solver,bootstrap_with=cnf.clauses) as s:
   v=s.solve();path=[]
   st=s.accum_stats()
   if v:
    model=set(x for x in s.get_model() if x>0)
    for a,b in zip(c,q):
     target=[j for j,g in enumerate(b) if g in model]
     if target:path.append(n*next(j for j,g in enumerate(a) if g in model)+target[0])
    x=m
    for g in path:
      i,j=divmod(g,n);x^=((x>>(n*i))&((1<<n)-1))<<(n*j)
    assert x==sum(1<<(i*(n+1)) for i in range(n))
 return dict(sat=v,path=path,seconds=time.monotonic()-t,vars=cnf.nv,clauses=len(cnf.clauses),stats=st)
def wrapped(root,d,solver):
 t=time.monotonic()
 try:
  x=subprocess.run([sys.executable,__file__,'--one',str(root['n']),str(root['matrix']),str(d),solver],capture_output=True,text=True,timeout=20,check=True)
  r=json.loads(x.stdout)
 except subprocess.TimeoutExpired:r=dict(timeout=True,seconds=time.monotonic()-t)
 return dict(root=root['id'],depth=d,solver=solver,**r)
if __name__=='__main__':
 if len(sys.argv)>1:
  print(json.dumps(single(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])));sys.exit()
 roots={r['id']:r for r in json.loads((P/'roots.json').read_text())}
 q=[]
 # pregistered obvious controls width3 identity, one gate, two gates (true distance 2: changed rows).
 m=sum(1<<(4*i) for i in range(3))
 for turn,g in enumerate([None,1,2]):
  if g is not None:
   a,b=divmod(g,3);m^=((m>>(3*a))&7)<<(3*b)
  root=dict(n=3,matrix=m,id='calibration-'+str(turn))
  q.append((root,turn,'glucose42'))
  if turn:q.append((root,turn-1,'glucose42'))
 for id,d in [('7-Overcooked-19',15),('8-Medium-15',16),('8-Overcooked-18',16)]:
  for solver in ('cadical195','glucose42'):
   for budget in (d-1,d):q.append((roots[id],budget,solver))
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  futures=[pool.submit(wrapped,*args) for args in q]
  for f in concurrent.futures.as_completed(futures):
   print(json.dumps(f.result()),flush=True)
