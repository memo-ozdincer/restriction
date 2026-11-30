"""Audit common optimizer/RNG forks and replay each final policy's clean panels."""
import json,sys
from pathlib import Path
import numpy as np
import corridor as c
import retention as r

def main(directory,out):
    p=Path(directory);rows={};delta=0.;checked=0;issues=[]
    for seed in range(42,46):
        fork=json.loads((p/f'fork-{seed}.json').read_text())
        rng=[]
        for state in fork['rng']:
            q=np.random.default_rng();q.bit_generator.state=state;rng.append(q)
        w,m,v=({k:np.array(x,'f') for k,x in fork[key].items()} for key in ('weights','m','v'))
        assert r.digest(w,m,v,rng)==fork['hash']
        ref=fork['reference'];assert ref['max_weight_diff']==0. and ref['wins']==ref['historical_wins'] and ref['train_board_hash_match']
        common=None
        for mode in r.MODES:
            d=json.loads((p/f'{mode}-{seed}.json').read_text());assert d['fork_hash']==fork['hash']
            start=d['records'][0]['evaluation'];assert common is None or start==common;common=start
            cnt=d['records'][-1]['counts'];assert cnt['attempts']==200*96 and cnt['active_ticks']==cnt['padded_ticks']==200*1440
            if mode=='fixed-skipzero':assert cnt['zero_moved']==0
            w={k:np.array(x,'f') for k,x in d['weights'].items()}
            for key,s,dpth,lo,hi,t in [('same',90001,2,1,2,6),('long',90003,2,4,6,18),('fresh_long',99101,2,4,6,18),('fresh_verylong',99103,2,7,9,32)]:
                e=c.evaluate(w,c.bank(s,d['config']['eval_n'],dpth,lo,hi),t);old=d['records'][-1]['evaluation'][key][str(t)]
                diff=abs(e['exact_mean_success']-old['exact_mean_success']);delta=max(delta,diff);checked+=1
                if e['wins']!=old['wins'] or diff>1e-6:issues.append((seed,mode,key,e,old))
            rows[f'{mode}-{seed}']={'reference':ref,'records':[{'step':x['step'],'counts':x['counts'],'drift':x['drift'],'native6':x['evaluation']['same']['6']['exact_mean_success'],'long18':x['evaluation']['long']['18']['exact_mean_success'],'fresh_long18':x['evaluation']['fresh_long']['18']['exact_mean_success'],'fresh_verylong32':x['evaluation']['fresh_verylong']['32']['exact_mean_success']} for x in d['records']]}
    result={'checked':checked,'delta':delta,'issues':issues,'rows':rows}
    Path(out).write_text(json.dumps(result,indent=2))
    print(checked,delta,len(issues));assert not issues
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
