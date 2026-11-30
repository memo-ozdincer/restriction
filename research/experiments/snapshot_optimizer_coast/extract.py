"""Compact existing captured P/m/v into array files, verify exact source state."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

MODES=('fixed','independent','permute','same','root-only','late-only','all-shared')
KEYS=('self','near','obs','bias','out')
UPDATES=list(range(100,601,25))

def restore(cap):
    D=[{k:np.asarray(cap[key][k],'f') for k in KEYS} for key in ('weights','optimizer_m','optimizer_v')]
    assert hashlib.sha256(b''.join(v.tobytes() for v in D[0].values())).hexdigest()==cap['parameter_hash']
    payload=b''.join(v.tobytes() for z in D for v in z.values())
    payload+=json.dumps(cap['rng_states'],sort_keys=True).encode()
    assert hashlib.sha256(payload).hexdigest()==cap['state_hash']
    return D

def main(src,out):
    a=Path(out);a.mkdir(exist_ok=True,parents=True)
    meta={}
    for mode in MODES:
        for seed in range(42,50):
            name=f'{mode}-{seed}';f=Path(src)/f'{name}.json';r=json.loads(f.read_text())
            caps=r['captures'];assert [c['update'] for c in caps]==UPDATES
            assert r['config']['mode']==mode and r['config']['seed']==seed and r['config']['select_offset']==0
            assert r['config']['lr']==.003
            vals=[restore(c) for c in caps]
            payload={f'{kind}_{k}':np.stack([d[i][k] for d in vals]) for i,kind in enumerate(('P','m','v')) for k in KEYS}
            dest=a/f'{name}.npz';np.savez_compressed(dest,**payload)
            meta[name]={'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),
                        'array_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
                        'config':r['config'],'captures':[{k:c[k] for k in ('update','parameter_hash','state_hash','gradient_norm','mixed','nonzero_grad')} for c in caps]}
    (a/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('verified captures',len(meta)*len(UPDATES))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('out');a=p.parse_args();main(a.source,a.out)
