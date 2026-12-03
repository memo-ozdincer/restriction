from collections import Counter
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[3]
R=REPO/'research/experiments/rrl_sharpening_20261126/results.json'
A=REPO/'artifacts/rrl-sharpening-audit/restriction-rl/runs'
audit=json.loads(R.read_text())['per_theorem']
key=lambda n:audit[n]['c3']['top_alt']-audit[n]['c2']['top_alt']
names=sorted(audit,key=lambda n:(-key(n),n))[:5]+sorted(audit,key=lambda n:(key(n),n))[:5]
excluded=set(names)
key=lambda n:audit[n]['c3']['correct']-audit[n]['c2']['correct']
candidate=set(audit)-excluded
names=sorted(candidate,key=lambda n:(-key(n),n))[:3]+sorted(candidate,key=lambda n:(key(n),n))[:3]
archive=json.loads(next(A.glob('*/mode_archive.json')).read_text())['counts']
out={n:dict(stats=audit[n],c0_counts=archive[n],c0_dom=max(archive[n],key=archive[n].get)) for n in names}
for p in sorted(A.glob('*/artifacts/proofs/*.jsonl')):
    arm=p.parents[2].name[:2]
    with p.open() as f:
        for line in f:
            row=json.loads(line);n=row['theorem_name']
            if n not in out: continue
            if row['candidate_index']>=32: continue
            out[n].setdefault(arm,[]).append({k:row[k] for k in ('candidate_index','theorem_statement','proof','correct','tactic_prefix_signature','proposal_id','batch_id','failure_class')})
for n,r in out.items():
    print(n,key(n),r['stats']['c2']['step'])
    print(r['c2'][0]['theorem_statement'])
    for arm in ('c2','c3'):
        d=r[arm]
        m=Counter(x['tactic_prefix_signature'] for x in d if x['correct'] and x['tactic_prefix_signature']!=r['c0_dom'])
        print(arm,'counts',sorted(m.values(),reverse=True),'blocked',sum(x['correct'] and x['tactic_prefix_signature']==r['c0_dom'] for x in d))
        for mode,c in m.most_common(2):
            common=Counter(x['proof'] for x in d if x['correct'] and x['tactic_prefix_signature']==mode).most_common(1)[0]
            print('  top',c,'exact',common[1],common[0])
        dom=[x['proof'] for x in d if x['correct'] and x['tactic_prefix_signature']==r['c0_dom']]
        if dom: print('  C0 dom',Counter(dom).most_common(1)[0])
(ROOT/'correctness_cases.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
