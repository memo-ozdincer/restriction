from pathlib import Path
import json,hashlib,collections
import numpy as np
R=Path(__file__).resolve().parent
rows=[json.loads(p.read_text()) for p in (R/'results').glob('*.json')];assert len(rows)==16
A={r['seed']:r for r in rows if r['mode']=='fixed'};B={r['seed']:r for r in rows if r['mode']=='noise30'}
assert set(A)==set(B)==set(range(42,50))
bank=hashlib.sha256((R.parent/'bank.json').read_bytes()).hexdigest()
for s in A:
 a,b=A[s],B[s]
 assert a['fork']==b['fork'] and a['task_sha256']==b['task_sha256'] and a['history'][1]==b['history'][1]
 assert a['bank_sha256']==b['bank_sha256']==bank
 for k in ('node_ticks','attempts'):assert a['counts'][k]==b['counts'][k]
def get(g,key):return [q for r in g.values() for q in r['eval'][key]]
def avg(rows,t,k,stat='mean'):return np.mean([q['score'][f'{t}-{k}'][stat] for q in rows])
def p(v):return f'{100*v:.2f}'
md=['# Feasibility-preserving constructive MIS: results','','All 16 endpoints completed. Exact common-prefix and task stream hashes, proposal and padded node-tick budgets, and original held-out bank hash verified. Each trajectory remains feasible by legal action masking, and its whole terminal set independently checked. No reward or target before termination. More selected vertices require more actions; training padded to n/2, evaluation terminates when no legal vertices remain.','',
'| Graph bank | Ordinary greedy t3 | Noisy greedy t3 | Paired gain (pp) | Seeds improve | Ordinary best/8 | Noisy best/8 | Random-priority best/8 | Min-degree mean | Min-degree best/8 | Exact opt / upper |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for key in A[42]['eval']:
 a,b=get(A,key),get(B,key);delta=np.array([100*(avg(B[s]['eval'][key],3,'greedy')-avg(A[s]['eval'][key],3,'greedy')) for s in A]);opt=a[0]['ref']['opt'];upper=np.mean([q['ref']['opt'] if opt is not None else q['ref']['upper'] for q in a])
 md.append(f'| {key} | {p(avg(a,3,"greedy"))} | {p(avg(b,3,"greedy"))} | {delta.mean():+.2f} | {sum(delta>0)}/8 | {p(avg(a,3,"greedy","best"))} | {p(avg(b,3,"greedy","best"))} | {p(np.mean([q["ref"]["priority"]["best"] for q in a]))} | {p(np.mean([q["ref"]["min_degree"]["mean"] for q in a]))} | {p(np.mean([q["ref"]["min_degree"]["best"] for q in a]))} | {p(upper)} |')
md+=['','## Stochastic and extended inference','','| Graph bank | Ordinary sampled t3 | Noise sampled t3 | Ordinary greedy t6 | Noise greedy t6 |','|---|---:|---:|---:|---:|']
for key in A[42]['eval']:
 a,b=get(A,key),get(B,key);md.append(f'| {key} | {p(avg(a,3,"sample"))} | {p(avg(b,3,"sample"))} | {p(avg(a,6,"greedy"))} | {p(avg(b,6,"greedy"))} |')
md+=['','All results verified feasible, so the table measures quality independent of feasibility; these are still approximate solutions, not evidence of exact NP-hard optimization. The classical heuristic has access to the same problem state, not privileged labels. Neural inference runs a recurrent decoder at each selection, so its computational cost is not matched to min-degree greedy (a stronger, cheap reference). Noise is the only difference in the paired neural comparison. Eval sparse neighbor summation is algebraically equivalent to training dense mean adjacency aggregation, but floating-point summation ordering may differ.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md))
