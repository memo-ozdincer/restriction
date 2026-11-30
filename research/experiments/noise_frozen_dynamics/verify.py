from audit import *
r=json.loads((root/'results.json').read_text())
src=root.parent/'internal_computation_panel/results/internal_compute_puzzle/results'
src2=root.parent/'internal_computation_followup/results/internal_snapshot_exposure/results'
maxdiff=0; count=0
for name,data in r.items():
 f=(src2 if name=='same-42' else src)/f'{name}.json'
 assert hashlib.sha256(f.read_bytes()).hexdigest()==data['sha256']
 P={k:np.array(v,'f') for k,v in json.loads(f.read_text())['weights'].items()}
 for split,boards in [('long',run.bank(104391,64,2,4,6)),('deep',run.bank(104392,64,3,3,4))]:
  computed=full(P,boards); saved=data['banks'][split]['full']
  assert np.allclose(computed,saved,atol=1e-7,rtol=0)
  for tick in (6,18,128):
   independent=run.evaluate(P,boards,tick)['exact_mean_success']
   delta=abs(independent-saved[tick-1]);maxdiff=max(delta,maxdiff);count+=1
   assert delta<1e-6,(name,split,tick,delta)
out={'checked_artifacts':len(r),'checked_probability_panels':count,'max_abs_diff':maxdiff,'complete':True}
(root/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
