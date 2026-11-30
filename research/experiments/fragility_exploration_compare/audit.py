import argparse,json
from pathlib import Path
import numpy as np
import run,base

def audit(path):
    records=[json.loads(p.read_text()) for p in sorted(Path(path).glob('*.json')) if p.name!='summary.json']
    assert len(records)==12
    d={(r['config']['mode'],r['config']['stream']):r for r in records};assert len(d)==12
    historical=json.loads((run.ROOT/'historical_reference.json').read_text())
    ref={(r['config']['mode'],r['config']['stream']):r for r in historical}
    maxdiff=0.
    for j in run.STREAMS:
        group=[d[mode,j] for mode in run.MODES]
        anchor=ref['fixed',j]
        for r in group:
            for k in ('initial_hash','initial_rng_hash','final_rng_hash','task_stream_hash','source_checkpoint_sha256','widths'):
                assert r[k]==anchor[k],(j,k,r['config']['mode'])
            for split,bank in r['before'].items():
                for t,e in bank.items():
                    a=anchor['before'][split][t]
                    assert e['sampled']==a['sampled'] and e['greedy']==a['greedy']
                    assert abs(e['exact']-a['exact'])<1e-6
            for key in ('attempts','forward_ticks','backward_ticks','forward_node_ticks','backward_node_ticks'):
                assert r['counts'][key]==anchor['counts'][key]
            ww={k:np.array(a,'f') for k,a in r['weights'].items()}
            mm,vv=({k:np.array(a,'f') for k,a in r['optimizer'][key].items()} for key in ('m','v'))
            assert r['optimizer']['step']==r['config']['updates']
            assert r['final_state_hash']==base.hash_state(ww,mm,vv)
            rr=[np.random.default_rng() for _ in r['final_rng_states']]
            for rng,state in zip(rr,r['final_rng_states']):rng.bit_generator.state=state
            assert r['final_rng_hash']==run.rng_hash(rr)
            n=r['config']['eval_n']
            for width,t in ((5,6),(8,12),(16,32),(32,64)):
                a=base.evaluate(ww,width,'random',[t],n,97000+width)[str(t)]
                b=r['eval'][f'{width}-random'][str(t)]
                assert a['sampled']==b['sampled'] and a['greedy']==b['greedy']
                maxdiff=max(maxdiff,abs(a['exact']-b['exact']));assert abs(a['exact']-b['exact'])<1e-6
    out={}
    d.update(ref)
    for mode in tuple(base.MODES)+run.MODES:
        out[mode]={}
        for split in records[0]['eval']:
            out[mode][split]={t:{key:[d[mode,j]['eval'][split][t][key] for j in run.STREAMS] for key in ('exact','sampled','greedy','mean_bit_accuracy','carry_exact')} for t in records[0]['eval'][split]}
        print(mode,{f'{w}-random/{t}':np.round(out[mode][f'{w}-random'][str(t)]['exact'],4).tolist() for w,t in ((5,6),(8,12),(16,32),(32,64))})
    print('Exact historical fork, paired streams, node-ticks and replay passed; maxdiff',maxdiff)
    Path(path,'summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');audit(p.parse_args().path)
