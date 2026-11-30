import json,statistics,hashlib
from collections import Counter
from pathlib import Path
import numpy as np
import run as r
import base as b
out={}
for domain in ('sliding','sokoban'):
    r.setup(domain);d=json.loads((Path('retire_results')/f'{domain}.json').read_text());orig=json.loads((Path('results')/f'{domain}.json').read_text());assert d['transition_hash']==orig['transition_hash']==hashlib.sha256(b.T.tobytes()).hexdigest();assert d['train']==orig['train'] and d['test']==orig['test'];T=set(d['train']);test=np.asarray(d['test']);deep=test[b.D[test]>max(b.D[b.TRAIN])];rows=[];err=0;nverified=nmoves=nretired=0
    for c,o in zip(d['common'],orig['common']):assert c['fork']==o['fork'] and c['values']==o['values'] and c['bank']==o['bank'] and c['result']==o['result']
    for rr in d['results']:
        o=next(a for a in orig['results'] if a['seed']==rr['seed'] and a['mode']+'-retire'==rr['mode']);assert rr['fork']==o['fork'];p=b.Pol(rr['seed']);p.w=[np.asarray(w,dtype='f') for w in rr['weights']];v=b.exact(p);err=max(err,float(np.max(np.abs(v-np.asarray(rr['values'])))));assert err<1e-5
        tt=Counter(rr['first'][0])+Counter(rr['second'][0]);assert tt['padded']==d['post']*b.H*b.G*b.B;rescues=Counter()
        for phase in (rr['first'],rr['second']):
            for root,dep,st,k in phase[2]:rescues[(root,dep,st)]+=k
            for root,dep,st,pre,su in phase[4]:assert b.check(root,pre)==b.ST[st] and b.GOAL[b.LOOKUP[b.check(root,pre+su)]] and len(pre+su)<=b.H;nverified+=1;nmoves+=len(pre+su)
        events=rr['retire_events'];assert sum(e[5] for e in events)==tt['revival_groups'];assert sum(e[6] for e in events)==tt['revival_groups']*b.B;assert sum(e[7] for e in events)==tt['revival_hits'];repaired={tuple(e[:3]) for e in events if e[4]>=0};assert repaired==set(rescues)=={tuple(x[:3]) for x in rr['retired_prefixes']}
        for root,dep,st,path in rr['retired_prefixes']:assert root in T and dep==len(path) and b.check(root,path)==b.ST[st];nretired+=1;nmoves+=len(path)
        for root,dep,st,path,w,n,last in rr['bank']:assert root in T and dep==len(path) and b.check(root,path)==b.ST[st] and (root,dep,st) not in repaired;nverified+=1;nmoves+=len(path)
        later=sum(e[3]>=0 and e[4]>e[3] for e in events);earliest=sum(e[3]>=0 and e[4]>=0 and e[3]==e[4] for e in events)
        rows.append(dict(seed=rr['seed'],mode=rr['mode'],success=float(v[test].mean()),deep=float(v[deep].mean()),train=float(v[b.TRAIN].mean()),switch=float(np.asarray(rr['switch'])[test].mean()),baseline_success=float(np.asarray(o['values'])[test].mean()),distinct_repaired=len(repaired),zero_then_positive=later,same_batch_zero_positive=earliest,total_points_tested=len(events),unique_zero_points=sum(e[3]>=0 for e in events),totals=dict(tt),mixed_fraction=tt['mixed_revival']/max(1,tt['revival_groups']),success_fraction=tt['revival_hits']/max(1,b.B*tt['revival_groups'])))
    by={}
    for m in sorted(set(x['mode'] for x in rows)):
        q=[x for x in rows if x['mode']==m];by[m]={k:statistics.mean(x[k] for x in q) for k in ('success','deep','train','switch','baseline_success','distinct_repaired','zero_then_positive','total_points_tested','unique_zero_points','mixed_fraction','success_fraction')};print(domain,m,by[m],'per seed',[(x['seed'],x['success'],x['distinct_repaired']) for x in q])
    out[domain]=dict(by=by,per_seed=rows,verified_active_prefix_or_combined=nverified,verified_retired_prefixes=nretired,verified_moves=nmoves,max_probability_error=err)
Path('audit_retire.json').write_text(json.dumps(out,indent=2))
