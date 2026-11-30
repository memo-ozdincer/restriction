import argparse,json
from pathlib import Path
import numpy as np
import run,base

def audit(path):
    records=[json.loads(p.read_text()) for p in sorted(Path(path).glob('*.json')) if p.name!='summary.json']
    assert len(records)==12
    d={(r['config']['mode'],r['config']['stream']):r for r in records};assert len(d)==12
    w,m,v,info=run.load(run.ROOT/'checkpoint.npz',run.ROOT/'checkpoint.json');init=base.hash_state(w,m,v)
    maxdiff=0.
    for j in run.STREAMS:
        group=[d[mode,j] for mode in run.MODES]
        for k in ('initial_hash','initial_rng_hash','final_rng_hash','task_stream_hash','source_checkpoint_sha256'):
            assert len({r[k] for r in group})==1,(j,k)
        for r in group:
            assert r['initial_hash']==init
            for key in ('attempts','forward_ticks','backward_ticks','forward_node_ticks','backward_node_ticks'):
                assert r['counts'][key]==group[0]['counts'][key]
            assert r['widths']==group[0]['widths']
            assert r['before']==group[0]['before']
            ww={k:np.array(a,'f') for k,a in r['weights'].items()}
            n=r['config']['eval_n']
            for width,t in ((5,6),(8,12),(16,32),(32,64)):
                a=base.evaluate(ww,width,'random',[t],n,97000+width)[str(t)]
                b=r['eval'][f'{width}-random'][str(t)]
                assert a['sampled']==b['sampled'] and a['greedy']==b['greedy']
                maxdiff=max(maxdiff,abs(a['exact']-b['exact']));assert abs(a['exact']-b['exact'])<1e-6
    out={}
    for mode in run.MODES:
        out[mode]={}
        for split in records[0]['eval']:
            out[mode][split]={t:{key:[d[mode,j]['eval'][split][t][key] for j in run.STREAMS] for key in ('exact','sampled','greedy','mean_bit_accuracy','carry_exact') } for t in records[0]['eval'][split]}
        print(mode,{f'{w}-random/{t}':np.round(out[mode][f'{w}-random'][str(t)]['exact'],4).tolist() for w,t in ((5,6),(8,12),(16,32),(32,64))})
    print('Exact fork, paired task/noise streams, node-tick counts and replay passed; maxdiff',maxdiff)
    Path(path,'summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');audit(p.parse_args().path)
