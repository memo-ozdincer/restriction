"""Exact pre-treatment checkpoint reconstruction; no noise treatment."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import base

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',default='checkpoint.npz');p.add_argument('--meta',default='checkpoint.json');a=p.parse_args()
    src=Path(a.source);prior=json.loads(src.read_text());c=prior['config'];assert c['seed']==43 and c['prefix']==2400 and c['mode']=='fixed'
    seed=c['seed'];w=base.init(np.random.default_rng(seed),c['channels'])
    m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(z) for k,z in w.items()}
    trng=np.random.default_rng(seed+10000);arng=np.random.default_rng(seed+20000);nrng=np.random.default_rng(seed+30000)
    assert base.hash_state(w,m,v)==prior['initial_hash']
    for j in range(1,c['prefix']+1):
        width=int(trng.integers(1,min(5,1+(j-1)//300)+1));x,y=base.tasks(trng,c['batch'],width,'random')
        g,_=base.batch(w,x,y,c['groups'],'fixed',arng,nrng);base.update(w,m,v,g,j,c['lr'])
    h=base.hash_state(w,m,v);assert h==prior['fork_hash'],(h,prior['fork_hash'])
    arrays={f'{key}_{k}':val for key,d in [('w',w),('m',m),('v',v)] for k,val in d.items()}
    np.savez_compressed(a.out,**arrays)
    info=dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),source_fork_hash=h,source_config=c,
              checkpoint_sha256=hashlib.sha256(Path(a.out).read_bytes()).hexdigest(),training_update=c['prefix'],
              keys=list(w),rng_states=[r.bit_generator.state for r in (trng,arng,nrng)],
              qualification_native=prior['history'][-2]['native'])
    Path(a.meta).write_text(json.dumps(info,indent=2)+'\n')
    print('Exact historical fork hash reconstructed',h,'native',info['qualification_native']['exact'])
if __name__=='__main__':main()
