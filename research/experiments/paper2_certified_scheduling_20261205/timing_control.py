from run import *
r=[]
for k in ('adder-64-prefix','adder-64-ripple','multiplier-8','dag-10000'):
 ch,o,x,V,d,m=timing.bank(k)
 q=run(ch,o,x,V,d,'dense_fixed');start=time.perf_counter();z=np.zeros_like(V)
 for i,(a,b) in enumerate(ch):
  z[:,i]=x[:,i,1] if a<0 else 1-(z[:,a]&z[:,b])
 dt=time.perf_counter()-start;assert np.array_equal(z,V)
 q.update(bank=k,classical_topological_seconds=dt,classical_correct=int((z==V).sum()))
 print(q,flush=True);r.append(q)
(P/'timing_control.json').write_text(json.dumps(r,indent=2))
