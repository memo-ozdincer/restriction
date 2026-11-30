"""Independent reload and exact-word replay plus paired invariants."""
import argparse,json
from pathlib import Path
import numpy as np
import run,base
def audit(path):
    files=list(Path(path).glob('*.json'));rows=[json.loads(f.read_text()) for f in files if f.name!='summary.json']
    d={(r['config']['mode'],r['config']['stream']):r for r in rows};assert len(d)==len(rows)==12
    diff=0.;ncheck=0
    for s in run.STREAMS:
        group=[d[m,s] for m in run.MODES];n,f,doc=run.donors(s);z=run.hybrid(n,f)
        for key in ('initial_hash','initial_rng_hash','final_rng_hash','task_stream_hash','donor_sha256','widths'):
            assert all(r[key]==group[0][key] for r in group),key
        for key in ('attempts','forward_ticks','backward_ticks','forward_node_ticks','backward_node_ticks'):
            assert all(r['counts'][key]==group[0]['counts'][key] for r in group),key
        for r in group:
            cfg=r['config'];mask=run.make_mask(z,cfg['mode'],s)
            assert r['mask_hash']==run.digest(mask);assert r['initial_hash']==run.digest(z)
            w=run.convert(r['weights']);m=run.convert(r['optimizer']['m']);v=run.convert(r['optimizer']['v'])
            assert r['final_state_hash']==base.hash_state(w,m,v)
            assert r['optimizer']['step']==cfg['updates']
            for k in w:
                assert np.array_equal(w[k][~mask[k]],z[k][~mask[k]])
                assert np.count_nonzero(m[k][~mask[k]])==0 and np.count_nonzero(v[k][~mask[k]])==0
            for width,t in ((3,4),(5,4),(5,6),(32,64)):
                a=base.evaluate(w,width,'random',[t],cfg['eval_n'],94000+width)[str(t)]
                b=r['eval'][f'{width}-random'][str(t)]
                assert a['sampled']==b['sampled'] and a['greedy']==b['greedy']
                diff=max(diff,abs(a['exact']-b['exact']));assert diff<1e-6;ncheck+=1
            if cfg['mode']=='frozen':assert run.digest(w)==run.digest(z)
    summary={}
    for mode in run.MODES:
        summary[mode]={f'{w}/{t}':[d[mode,s]['eval'][f'{w}-random'][str(t)]['exact'] for s in run.STREAMS] for w,t in ((3,4),(5,4),(5,6),(32,64))}
        print(mode,summary[mode])
    print('Audited',ncheck,'panels; max diff',diff)
    Path(path,'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');audit(p.parse_args().path)
