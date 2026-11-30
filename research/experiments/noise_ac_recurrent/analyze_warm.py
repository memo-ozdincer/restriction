import json
from pathlib import Path
import numpy as np
D=Path(__file__).parent/'warm_results';arms=('ordinary','noise10','noise30','mlp');R=[]
for seed in (42,43,44,45):
 p=json.loads((D/f'{seed}-prefix.json').read_text());assert p['exact_mlp_state_probability_equality'];q={m:json.loads((D/f'{seed}-{m}.json').read_text()) for m in arms};assert all(x['fork']==p['fork'] for x in q.values())
 for k in ('task_hash','action_hash'):assert len({x[k] for x in q.values()})==1
 assert len({q[m]['noise_hash'] for m in ('ordinary','noise10','noise30')})==1
 R.append(dict(seed=seed,common=p,arms=q))
def score(e,h,split,label,key='win'):return np.mean([v[key] for v in e[str(h)]['rows'] if v['label']==label and v['split']==split])
def full(e,h,key='win'):return np.mean([v[key] for v in e[str(h)]['full'] if not v['rep']])
def mean(x):return float(np.mean(x))
md=['# Recurrent warm-start from archived competent MLP','','All four previously ordinary MLP checkpoints loaded without selection. Appending a zero trainable recurrent matrix preserved all 350,356 state-action distributions bit-for-bit. Fresh Adam in all arms; matched same root, terminal reward, action and noise streams; one-tick MLP continuation is a native-step-matched contextual architecture control, not an internal-compute match.','',
'| Seed | Frozen native moderate H64 | Frozen nonrep H64 | Recurrent ordinary | Noise .1 | Noise .3 | MLP continuation |','|---:|---:|---:|---:|---:|---:|---:|']
for r in R:
 p=r['common']['frozen'];vals=[score(p,64,'train','moderate'),full(p,64)]+[full(r['arms'][m]['eval'],64) for m in arms];md.append(f'| {r["seed"]} | '+' | '.join(f'{100*v:.2f}%' for v in vals)+' |')
md+=['','| Endpoint | H32 | H64 | H128 | Cap10 entry H64 | Train moderate H64 | Heldout moderate H64 |','|---|---:|---:|---:|---:|---:|---:|']
for m in ('frozen',)+arms:
 es=[r['common']['frozen'] if m=='frozen' else r['arms'][m]['eval'] for r in R];vals=[mean([full(e,h) for e in es]) for h in (32,64,128)]+[mean([full(e,64,'entry') for e in es]),mean([score(e,64,'train','moderate') for e in es]),mean([score(e,64,'test','moderate') for e in es])]
 md.append(f'| {m} | '+' | '.join(f'{100*v:.2f}%' for v in vals)+' |')
(Path(__file__).parent/'WARM_RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md))
