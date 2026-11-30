import argparse,json,hashlib
from pathlib import Path
import numpy as np
import base,run
def build3():
    states,dist,_,_=base.enumerate_states(3,3);rng=np.random.default_rng(193711);out=[]
    assert len(states)==181440 and max(dist)==31
    for lo,hi in ((1,6),(7,12),(13,20),(21,31)):
        ids=rng.choice(np.flatnonzero((dist>=lo)&(dist<=hi)),16,replace=False)
        out.extend(dict(state=states[i].tolist(),depth=int(dist[i]),bin=f'{lo}-{hi}') for i in ids)
    return out
def eval_rows(w,rows,h,width,ticks,seed):
    idx,valid=base.grid(h,width);goal=np.array(base.goal(h,width));rng=np.random.default_rng(seed);reps=16;roots=np.repeat(np.array([r['state'] for r in rows]),reps,axis=0);s=roots.copy();B=len(s);times=np.zeros(B,int);seq=[];active=0
    for t in range(1,321):
        active+=int((times==0).sum());u=rng.random(B);z=s.argmin(1);p,_,_=base.forward(w,base.features(s,h,width),z,idx,valid,ticks);a=base.sample_actions(p,u);seq.append(a);assert valid[z,a].all();j=idx[z,a];ii=np.arange(B);s[ii,z]=s[ii,j];s[ii,j]=0;s[times>0]=goal;done=np.all(s==goal,1);times[(times==0)&done]=t
    seq=np.stack(seq)
    for j,t in enumerate(times):
        if t:
            s=tuple(roots[j])
            for a in seq[:t,j]:s=base.move_tuple(s,int(a),h,width)
            assert s==tuple(map(int,goal))
    return dict(height=h,width=width,ticks=ticks,replicas=reps,padded=320*B,node_ticks=320*B*ticks*h*width,active=active,rows=[dict(**r,first_hit=times[i*reps:(i+1)*reps].tolist()) for i,r in enumerate(rows)])
def main(a):
    b=json.loads(Path('bank.json').read_text());stress=json.loads(Path('stress_bank.json').read_text());b3=json.loads(Path('bank3.json').read_text());z=json.loads(Path(a.model).read_text());w={k:np.array(v,'f') for k,v in z['weights'].items()};rows={'3x3':b3,'4x4-shallow':[dict(state=s,depth=p['depth']) for p in b['pools'] for s in p['test']],'4x4-medium':b['medium'],'4x4-hard':b['hard'],'4x4-stress':stress};out=dict(seed=z['config']['seed'],mode=z['config']['mode'],model_sha256=hashlib.sha256(Path(a.model).read_bytes()).hexdigest(),eval={})
    for t in (3,6,12,24):
        for i,(k,q) in enumerate(rows.items()):
            h=3 if k=='3x3' else 4;v=eval_rows(w,q,h,h,t,193777+i);out['eval'][f'{k}-{t}']=v;print(out['seed'],out['mode'],k,t,sum(x>0 for r in v['rows'] for x in r['first_hit']),flush=True)
    Path(a.out).write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build',action='store_true');p.add_argument('--model');p.add_argument('--out');a=p.parse_args()
    if a.build:Path('bank3.json').write_text(json.dumps(build3(),indent=2)+'\n')
    else:main(a)
