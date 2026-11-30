"""Frozen enumeration of every distinct solvable small-board configuration.

No training or choice of checkpoint. Evaluates all 12 final policies.
"""
from pathlib import Path
import argparse,json
import numpy as np
import run

SHAPES=((2,2),(2,3),(2,4),(2,5),(3,3))
TICKS=(6,18,32)
MODES=('fixed','noise','matched')

def enumerate_states(g):
    n=g.rows*g.cols
    w=((np.arange(2**n)[:,None]>>np.arange(n))&1).astype(np.uint8)
    x=(w@g.A)%2
    x,j=np.unique(x,axis=0,return_index=True)
    w=w[j]
    assert len(x)*len(g.null)==2**n
    assert np.array_equal((w@g.A)%2,x)
    return x,w

def main():
    p=argparse.ArgumentParser();p.add_argument('--results',default='../noise_cross_domain_panel/results/noise_lights_out/results');p.add_argument('--out',default='exhaustive_audit.json');a=p.parse_args()
    rows=[]
    for mode in MODES:
        for seed in (42,43,44,45):
            src=Path(a.results)/f'{mode}-{seed}.json'
            d=json.loads(src.read_text());P={k:np.asarray(v,dtype='f') for k,v in d['weights'].items()}
            assert d['config']['mode']==mode and d['config']['seed']==seed
            r=dict(mode=mode,seed=seed,source=str(src),eval={})
            for shape in SHAPES:
                g=run.geometry(*shape);x,w=enumerate_states(g)
                sols=w[:,None,:]^g.null[None,:,:]
                assert np.array_equal((sols@g.A)%2,np.broadcast_to(x[:,None,:],sols.shape))
                tt={}
                for t in TICKS:
                    pr,_=run.forward(P,g,x,t,np.random.default_rng(0),False,False)
                    q=np.where(sols,pr[:,None,:],1-pr[:,None,:]).prod(-1,dtype=np.float64).sum(-1)
                    a0=(pr>=.5).astype(np.uint8)
                    win=~np.any((x+a0@g.A)%2,axis=1)
                    replay=np.asarray([run.scalar_verify(g,z,b) for z,b in zip(x,a0)])
                    assert np.array_equal(win,replay)
                    tt[str(t)]=dict(uniform_exact_success=float(q.mean()),greedy_solved=int(win.sum()),states=len(win),
                        finite_bank_exact=d['eval'][f'{shape[0]}x{shape[1]}'][str(t)]['exact'])
                r['eval'][f'{shape[0]}x{shape[1]}']=tt
            rows.append(r)
    Path(a.out).write_text(json.dumps(dict(shapes=SHAPES,ticks=TICKS,rows=rows),indent=2)+'\n')
    print('verified',len(rows)*len(TICKS)*len(SHAPES),'frozen evaluation panels; no training')
if __name__=='__main__':main()
