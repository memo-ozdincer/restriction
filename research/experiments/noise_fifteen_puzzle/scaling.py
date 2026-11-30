import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import run,base
HORIZONS=(16,32,64,80,160,320);TICKS=(3,6,12,24);REPS=16
def eval_rows(w,rows,ticks,seed,max_h=320):
    rng=np.random.default_rng(seed);roots=np.repeat(np.array([r['state'] for r in rows]),REPS,axis=0);B=len(roots);s=roots.copy();times=np.zeros(B,int);actions=np.empty((max_h,B),'b');active=0
    for t in range(1,max_h+1):
        # paired action uniforms pre-generated for full batch even after solve
        u=rng.random(B);active+=int((times==0).sum())
        p,_,_=base.forward(w,run.visible(s),s.argmin(1),run.IDX,run.VALID,ticks);a=base.sample_actions(p,u);actions[t-1]=a
        s=np.where((times>0)[:,None],run.GOAL,run.action_step(s,a));done=np.all(s==run.GOAL,1);times[(times==0)&done]=t
    for j,t in enumerate(times):
        if not t:continue
        s=tuple(roots[j])
        for a in actions[:t,j]:s=base.move_tuple(s,int(a),4,4)
        assert s==tuple(map(int,run.GOAL))
    return dict(ticks=ticks,replicas=REPS,max_horizon=max_h,active=active,padded=B*max_h,node_ticks=B*max_h*ticks*16,
            rows=[dict(**r,first_hit=times[i*REPS:(i+1)*REPS].tolist()) for i,r in enumerate(rows)])
def main(a):
    r=json.loads(Path(a.model).read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};b=json.loads(Path('bank.json').read_text());stress=json.loads(Path('stress_bank.json').read_text());solver=[list(map(int,l.split())) for l in Path('solver_output.txt').read_text().splitlines()]
    rows={'shallow':[dict(state=s,depth=p['depth']) for p in b['pools'] for s in p['test']],'medium':[dict(state=q['state'],manhattan=q['manhattan'],pdb=solver[i][1],optimal=solver[i][4],solver_expanded=solver[i][3]) for i,q in enumerate(b['medium'])],'hard':[dict(state=q['state'],manhattan=q['manhattan'],pdb=solver[i+24][1],optimal=solver[i+24][4],solver_expanded=solver[i+24][3]) for i,q in enumerate(b['hard'])],'stress':stress}
    out=dict(seed=r['seed'],mode=r['mode'],model_sha256=hashlib.sha256(Path(a.model).read_bytes()).hexdigest(),bank_sha256=hashlib.sha256(Path('bank.json').read_bytes()+Path('stress_bank.json').read_bytes()+Path('solver_output.txt').read_bytes()).hexdigest(),eval={})
    for ticks in TICKS:
        for i,(name,rr) in enumerate(rows.items()):
            out['eval'][f'{name}-{ticks}']=eval_rows(w,rr,ticks,129911+i,max_h=320);print(r['seed'],r['mode'],name,ticks,sum(t>0 for q in out['eval'][f'{name}-{ticks}']['rows'] for t in q['first_hit']),flush=True)
    Path(a.out).write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--out',required=True);main(p.parse_args())
