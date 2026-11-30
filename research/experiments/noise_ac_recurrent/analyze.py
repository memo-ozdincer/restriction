import json,hashlib,collections
from pathlib import Path
import numpy as np
D=Path(__file__).parent/'results';arms=('ordinary','noise10','noise30')
R=[]
for seed in (42,43,44,45):
 p=json.loads((D/f'{seed}-prefix.json').read_text());q={m:json.loads((D/f'{seed}-{m}.json').read_text()) for m in arms}
 assert all(v['fork']==p['fork'] for v in q.values())
 for k in ('task_hash','noise_hash','action_hash'):assert len({v[k] for v in q.values()})==1
 assert len({v['counts']['padded_slots'] for v in q.values()})==1
 R.append(dict(seed=seed,common=p,arms=q))
def score(e,horizon,split,label,key='win'):
 rows=e[str(horizon)]['rows'];return np.mean([r[key] for r in rows if r['split']==split and r['label']==label])
def full(e,horizon,key='win'):
 return np.mean([q[key] for q in e[str(horizon)]['full'] if not q['rep']])
def mean(a):return float(np.mean(a))
md=['# Recurrent hidden-noise AC: results','','All four paired seeds retained. Prefix/fork hashes, padded budget and all task, action-uniform, and noise-tensor streams match exactly across continuations. Exact finite-state rollouts are evaluated without noise; no solver traces or process rewards in training.','',
'| Seed | Common training moderate P(success) | Qualifies ≥.5 | Common held-out nonrep P(success) | Ordinary | Noise .1 | Noise .3 |','|---:|---:|---|---:|---:|---:|---:|']
for r in R:
 p=r['common']['frozen'];nat=score(p,64,'train','moderate');xs=[full(r['arms'][m]['eval'],64) for m in arms]
 md.append(f'| {r["seed"]} | {100*nat:.2f}% | {nat>=.5} | {100*full(p,64):.2f}% | '+' | '.join(f'{100*x:.2f}%' for x in xs)+' |')
md+=['','## Primary and extended exact hitting probability','','Mean across four seeds; full 124 nonrepresentative held-out barrier roots. The finite graph is solvable by exact search and remains one cyclic family. H128 is a secondary horizon, not extra training.','',
'| Endpoint | H32 | H64 | H128 | Cap10 component entry by64 | H64 conditional P(goal given entry) |','|---|---:|---:|---:|---:|---:|'.replace('| entry',' entry')]
for name in ('frozen',)+arms:
 es=[r['common']['frozen'] if name=='frozen' else r['arms'][name]['eval'] for r in R];w=[mean([full(e,h) for e in es]) for h in (32,64,128)];ent=mean([full(e,64,'entry') for e in es]);md.append(f'| {name} | {100*w[0]:.2f}% | {100*w[1]:.2f}% | {100*w[2]:.2f}% | {100*ent:.2f}% | {100*w[1]/ent:.2f}% |')
md+=['','## Representative banks (exact H64)','',
'| Endpoint | Train barriers | Train controls | Train moderate | Heldout barriers | Heldout controls | Heldout moderate |','|---|---:|---:|---:|---:|---:|---:|']
for name in ('frozen',)+arms:
 es=[r['common']['frozen'] if name=='frozen' else r['arms'][name]['eval'] for r in R];v=[mean([score(e,64,s,l) for e in es]) for s in ('train','test') for l in ('barrier','control','moderate')];md.append(f'| {name} | '+' | '.join(f'{100*x:.2f}%' for x in v)+' |')
md+=['','## Training budget','', '| Arm | Padded primitive slots | Active decisions | Actual computational ticks forward+gradient replay | Successes | Mixed groups |','|---|---:|---:|---:|---:|---:|']
for m in arms:
 x=collections.Counter()
 for r in R:x.update(r['arms'][m]['counts'])
 md.append(f'| {m} | {x["padded_slots"]:,} | {x["active_calls"]:,} | {6*x["active_calls"]:,} | {x["successes"]:,} | {x["mixed_groups"]:,} |')
md+=['','Padded compute and rollout budgets are fixed; realized active calls differ due to episode termination. Recomputing forward with exactly the generating noise before BPTT is counted (six recurrent forward ticks per active decision, three propagation steps additional). The hit11 field in the raw exact record is a nonabsorbing Markov-chain hitting probability; for barrier roots every goal path must enter length11 first, but controls could visit length11 after reaching a goal, so it is not used in the summary. Entry and goal hitting are correct absorbing recurrences.','',
'Historical context (not a matched causal comparison): exact nonrepresentative heldout H64 mean old MLP ordinary 14.99%, uniform full revival 19.19%, adaptive full revival 25.91%. The recurrent model differs in architecture and padded RNG implementation; within-recurrent ordinary/noise causal comparison is the primary evidence.']
(Path(__file__).parent/'RESULTS.md').write_text('\n'.join(md)+'\n')
print('\n'.join(md))
