import json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
data=json.loads((P/'results.json').read_text())
rows={(k['seed'],i):r for k in data['data'] for i,r in enumerate(k['rows']) if not r['eval']['first']['wins']}
adaptive=[k for k,r in rows.items() if r['eval']['adaptive-full-norm-final']['wins']]
ordinary=[k for k,r in rows.items() if r['eval']['ordinary-final']['wins']]
strict={}
for seed in range(42,46):
    a=json.loads((P.parent/'revival_pattern_audit'/f'seed{seed}.json').read_text())
    z={r['index']:r['first'] for x in a if x['arm']=='adaptive-full-norm-final' for r in x['rows']}
    for x in json.loads((P.parent/'revival_pattern_audit'/f'overlap{seed}.json').read_text()):
        i=x['index'];r=z.get(i)
        if x['arm']=='adaptive-full-norm-final' and x['preserved']>=3 and x['new_preserved_nll']>x['old_preserved_nll'] and r['new_suffix_nll']<r['old_suffix_nll']:
            strict[(seed,i)]=x
def group(keys):
    R=[rows[k] for k in keys]
    out=dict(n=len(R),old_depth=float(np.median([r['depth'] for r in R])),erased_depth=float(np.median([r['erased_depth'] for r in R])),n_with_cycles=sum(r['depth']>r['erased_depth'] for r in R))
    for arm in ('common','ordinary','adaptive'):
        q=[r[arm]['q'] for r in R]
        out[arm]=dict(median={f:float(np.median([r[arm][f] for r in R])) for f in ('q','q_erased','prefix','erased_prefix','occ','erased_occ','max_earlier_occ','union_occ_upper','best_fraction','union_success_fraction_upper','root_win')})
        mat=[r for r in R if r[arm]['q']>=.1 and r[arm]['q']>=10*r['common']['q']]
        sup=[r for r in mat if r[arm]['occ']<.001 and r[arm]['occ']*10<=r['common']['occ']]
        out[arm].update(n_mature=len(mat),n_suppressed_at_depth=len(sup),n_suppressed_all_single_times=sum(r[arm]['max_earlier_occ']<.001 for r in sup),n_suppressed_union_upper=sum(r[arm]['union_occ_upper']<.001 for r in sup),n_best_success_frac_lt1pct=sum(r[arm]['best_fraction']<.01 for r in mat),n_union_success_frac_lt1pct=sum(r[arm]['union_success_fraction_upper']<.01 for r in mat))
    return out
out={k:group(v) for k,v in [('all',list(rows)),('adaptive_repaired',adaptive),('ordinary_repaired',ordinary),('adaptive_only',sorted(set(adaptive)-set(ordinary))),('strict_pattern',list(strict))]}
cases=[]
for k,x in strict.items():
    r=rows[k];v=r['adaptive']
    if v['q']>=.1 and v['q']>=10*r['common']['q'] and v['union_occ_upper']<.001:
        cases.append(dict(seed=k[0],index=k[1],root=r['root'],state=r['state'],depth=r['depth'],erased_depth=r['erased_depth'],metrics={a:r[a] for a in ('common','ordinary','adaptive')},structural=x))
out['strict_examples']=cases
(P/'summary.json').write_text(json.dumps(out,indent=2))
for k,v in out.items():
    if k!='strict_examples':print(k,v['n'],v['n_with_cycles'],v['old_depth'],v['erased_depth'],v['adaptive'])
print('strict examples',[(x['seed'],x['index'],x['root'],x['depth'],x['erased_depth'],x['metrics']['adaptive']['q'],x['metrics']['adaptive']['union_occ_upper']) for x in cases])
