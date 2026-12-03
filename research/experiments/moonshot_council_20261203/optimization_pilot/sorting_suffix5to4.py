from sorting_repair import *
class SuffixSAT(SAT):
 def __init__(self,n,prefix,layers=3):
  super().__init__(n,prefix,[])
  for _ in range(layers-2):
   es={(i,j):self.var() for i in range(n) for j in range(i+1,n)};idle=[self.var() for _ in range(n)]
   for i in range(n):
    card=CardEnc.equals([idle[i]]+[es[e] for e in es if i in e],bound=1,top_id=self.v,encoding=EncType.seqcounter);self.v=card.nv
    for cl in card.clauses:self.add(cl)
   self.layers.append((es,idle))
if __name__=='__main__':
 n=28;net=read_record();w=8;out=OUT/'suffix5to4';out.mkdir(exist_ok=True);a=SuffixSAT(n,net[:w],4);now=time.monotonic();rng=random.Random(20261203+w);initial=[]
 for weight in range(1,n):
  row=sum(1<<i for i in rng.sample(range(n),weight));initial.append(row);a.add_row(row)
 for _ in range(8):
  row=rng.randrange(1<<n);initial.append(row);a.add_row(row)
 rows=[];result='timeout';proof=None;network=None
 while time.monotonic()-now<120:
  t=time.monotonic();ok,unknown=a.candidate(100000);elapsed=time.monotonic()-t
  if ok is None:result='conflict_limit';rows.append(dict(status=result,stats=a.solver.accum_stats(),seconds=elapsed));break
  if not ok:
   result='unsat';a.dump(out/'terminal.cnf');p=a.solver.get_proof();(out/'terminal.drat').write_text('\n'.join(p or []));break
  candidate=net[:w]+unknown;bad,et=check(n,candidate,out/'candidate.txt',64)
  r=dict(candidate=unknown,counterexamples=bad,sat_seconds=elapsed,exact_seconds=et,stats=a.solver.accum_stats());rows.append(r)
  if not bad:result='verified';network=candidate;break
  added=sum(a.add_row(x) for x in bad);assert added>0;r['unique_new_prefix_rows']=added
  print('suffix5to4 attempt',len(rows),'rows',len(a.inputs),'seconds',time.monotonic()-now,flush=True)
 ret=dict(n=n,window=w,result=result,initial=initial,rows=rows,constraints=len(a.inputs),variables=a.v,clauses=len(a.cnf),seconds=time.monotonic()-now,network=network);(out/'result.json').write_text(json.dumps(ret,indent=2));print('suffix5to4',result,'attempts',len(rows),'rows',len(a.inputs),'seconds',ret['seconds'],flush=True)
