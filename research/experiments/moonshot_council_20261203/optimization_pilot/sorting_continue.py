from sorting_repair import *
if __name__=='__main__':
 w=int(sys.argv[1]);assert w in (0,2,3,4);old=OUT/f'window{w:02d}';prev=json.loads((old/'result.json').read_text());assert prev['result']=='conflict_limit';out=OUT/f'continue{w:02d}';out.mkdir(exist_ok=True)
 n=28;net=read_record();a=SAT(n,net[:w],net[w+3:]);now=time.monotonic()
 for row in prev['initial']:a.add_row(row)
 for r in prev['rows']:
  for row in r.get('counterexamples',[]):a.add_row(row)
 assert len(a.inputs)==prev['constraints'] and a.v==prev['variables'] and len(a.cnf)==prev['clauses']
 rows=[];result='timeout';proof=None;network=None
 while time.monotonic()-now<120:
  t=time.monotonic();ok,unknown=a.candidate(100000);elapsed=time.monotonic()-t
  if ok is None:result='conflict_limit';rows.append(dict(status=result,stats=a.solver.accum_stats(),seconds=elapsed));break
  if not ok:
   result='unsat';a.dump(out/'terminal.cnf');p=a.solver.get_proof();(out/'terminal.drat').write_text('\n'.join(p or []));t=time.monotonic();b=Solver(name='glucose4',bootstrap_with=a.cnf);b.conf_budget(100000);r=b.solve_limited(expect_interrupt=True);proof=dict(independent_glucose=r,seconds=time.monotonic()-t,stats=b.accum_stats(),proof_lines=len(p or []));b.delete();break
  candidate=net[:w]+unknown+net[w+3:];bad,et=check(n,candidate,out/'candidate.txt',64)
  r=dict(candidate=unknown,counterexamples=bad,sat_seconds=elapsed,exact_seconds=et,stats=a.solver.accum_stats());rows.append(r)
  if not bad:result='verified';network=candidate;break
  added=sum(a.add_row(x) for x in bad);assert added>0;r['unique_new_prefix_rows']=added
  print('continue',w,'attempt',len(rows),'rows',len(a.inputs),'seconds',time.monotonic()-now,flush=True)
 ret=dict(n=n,window=w,starting_constraints=prev['constraints'],result=result,rows=rows,constraints=len(a.inputs),variables=a.v,clauses=len(a.cnf),seconds=time.monotonic()-now,unsat_control=proof,network=network);(out/'result.json').write_text(json.dumps(ret,indent=2));print('continue',w,result,'attempts',len(rows),'rows',len(a.inputs),'seconds',ret['seconds'],flush=True)
