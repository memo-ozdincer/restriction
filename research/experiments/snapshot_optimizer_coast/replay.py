"""Independent optimizer arithmetic and frozen evaluation of prespecified high-level crossings."""
import argparse,hashlib,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import corridor as c
import run,extract

def coast(P,m,v,clock,h,lr):
    # Deliberately independent from c.update: closed-form zero-gradient
    # recurrence evaluated iteratively to preserve float32 rounding.
    Q={k:a.copy() for k,a in P.items()}; a={k:z.copy() for k,z in m.items()};b={k:z.copy() for k,z in v.items()}
    for j in range(1,h+1):
        step=clock+j
        for k in Q:
            a[k]=.9*a[k];b[k]=.999*b[k]
            Q[k]-=lr*(a[k]/(1-.9**step))/(np.sqrt(b[k]/(1-.999**step))+1e-8)
    return Q

def replay_file(args):
    name,r,meta,ref=args;f=Path(ref)/f'{name}.npz'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==meta['array_sha256']
    with np.load(f) as z:d={k:z[k] for k in z.files}
    old=c.bank(78222,512,2,4,6);fresh=c.bank(78223,512,2,4,6)
    S={k:run.audit.setup(c.bank(*v)) for k,v in run.t.BANKS.items()}
    n=0;markn=0;errs=[];crossings=[];candn=0;valerr=0
    for i,cap in enumerate(r['captures']):
        cfg=meta['captures'][i];assert cfg['update']==cap['update'] and cfg['state_hash']==cap['source_hash']
        P,m,v=[{k:d[f'{kind}_{k}'][i] for k in extract.KEYS} for kind in ('P','m','v')]
        assert run.phash(P)==cfg['parameter_hash']
        scores={z['horizon']:z['long18']['exact_mean_success'] for z in cap['rows']}
        base_high=scores[0]>=.9
        crossing_h={h for h,score in scores.items() if h>0 and (score>=.9)!=base_high}
        crossing_h |= {0} if crossing_h else set()
        checked={}
        for z in cap['rows']:
            h=z['horizon'];Q=coast(P,m,v,cap['update'],h,meta['config']['lr']);got=run.phash(Q);n+=1
            if got!=z['parameter_hash']:errs.append([name,cap['update'],h,'hash',got,z['parameter_hash']])
            if z['candidate'] or h in crossing_h:
                pred=c.evaluate(Q,old,18)
                if z['candidate']:
                    candn+=1;delta=abs(pred['exact_mean_success']-z['confirmation18']['exact_mean_success']);valerr=max(delta,valerr)
                    if pred['wins']!=z['confirmation18']['wins'] or delta>1e-6:errs.append([name,cap['update'],h,'confirmation',pred,z['confirmation18']])
                    mark=run.mark(Q,S);markn+=1
                    if mark['signature']!=z['mark']['signature']:errs.append([name,cap['update'],h,'mark',mark,z['mark']])
                if h in crossing_h:
                    third=c.evaluate(Q,fresh,18)
                    checked[h]={'screen':scores[h],'confirmation':pred,'fresh':third}
        if checked:crossings.append({'name':name,'update':cap['update'],'base_screen_high':base_high,'endpoints':checked})
    return {'n_hash':n,'n_cand':candn,'n_marks':markn,'max_probability_difference':valerr,'errors':errs,'crossings':crossings}

def main(args):
    src=json.loads(Path(args.source).read_text());meta=json.loads((Path(args.reference)/'metadata.json').read_text())
    items=[(name,r,meta[name],args.reference) for name,r in src['records'].items()]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:rows=list(pool.map(replay_file,items))
    cross=[c for z in rows for c in z['crossings']]
    result={'hashes_checked':sum(z['n_hash'] for z in rows),'candidates_checked':sum(z['n_cand'] for z in rows),
             'marks_checked':sum(z['n_marks'] for z in rows),'max_probability_difference':max(z['max_probability_difference'] for z in rows),
             'errors':[e for z in rows for e in z['errors']],'crossings':cross,'fresh_bank_seed':78223}
    summary={}
    for mode in extract.MODES:
        cases=[z for z in cross if z['name'].rsplit('-',1)[0]==mode]
        a=[];l=[]
        for z in cases:
            e=z['endpoints'];base=e[0]
            for h,c in e.items():
                if h==0:continue
                # Strictly require same sign crossing on both independent
                # confirmation and newly generated third bank alike.
                if z['base_screen_high']:
                    if all(base[k]['exact_mean_success']>=.9 and c[k]['exact_mean_success']<.9 for k in ('confirmation','fresh')):l.append((z['name'],z['update'],h))
                else:
                    if all(base[k]['exact_mean_success']<.9 and c[k]['exact_mean_success']>=.9 for k in ('confirmation','fresh')):a.append((z['name'],z['update'],h))
        summary[mode]={'robust_acquisition_endpoints':len(a),'robust_acquisition_captures':len(set(x[:2] for x in a)),
                       'robust_acquisition_seeds':sorted(set(x[0] for x in a)),
                       'robust_loss_endpoints':len(l),'robust_loss_captures':len(set(x[:2] for x in l)),
                       'acquisitions':a,'losses':l}
    result['summary']=summary
    Path(args.out).write_text(json.dumps(result,indent=2)+'\n')
    print('hashes',result['hashes_checked'],'candidates',result['candidates_checked'],'mark cases',result['marks_checked'],'issues',len(result['errors']))
    print('max prob delta',result['max_probability_difference'])
    for mode,z in summary.items():print(mode,{k:v for k,v in z.items() if k not in ('acquisitions','losses')})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--reference',required=True);p.add_argument('--out',required=True)
    p.add_argument('--workers',type=int,default=8);main(p.parse_args())
