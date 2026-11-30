"""Validate matched active steps, padded work, source identity, fixed replay and paired outcomes."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import run
def main():
    p=argparse.ArgumentParser();p.add_argument('path');p.add_argument('--partial',action='store_true');a=p.parse_args()
    root=Path(a.path);rows=[json.loads(f.read_text()) for f in sorted(root.glob('*.json')) if f.name!='summary.json']
    if not a.partial:assert len(rows)==32
    bymode={};byseed={};seen=set()
    for x in rows:
        c=x['config'];seed=x['seed'];mode=c['mode'];assert (seed,mode) not in seen;seen.add((seed,mode))
        cnt=x['counts'];n=c['updates']*c['batch']*c['groups']*2
        assert cnt['attempts']*2==n and cnt['active_ticks']==cnt['backward_ticks']==n*12
        if mode in run.MODES:
            assert cnt['padded_ticks']==cnt['padded_backward_ticks']==n*15
            h=np.array(x['readout_hist']);assert h.sum()==n and h@np.arange(16)==n*12
        else:
            fp=Path(__file__).parent/'fixed_results'/f'{mode}-{seed}-1000.json'
            old=json.loads(fp.read_text());assert x['fixed_result_sha256']==hashlib.sha256(fp.read_bytes()).hexdigest()
            assert x['weights']==old['weights'] and cnt==old['counts']
            for bank in ('main','stress'):
                for context in ('fresh','stale6'):
                    aa=x[bank][context];bb=old[bank][context]
                    np.testing.assert_allclose(aa['mean_correct_by_tick'],bb['mean_correct_by_tick'],atol=5e-5,rtol=0)
                    assert abs(aa['late']['persistent_fraction']-bb['late']['persistent_fraction'])<=2/c['eval_n']
                for name in old[bank]['episodes']:
                    for tick in old[bank]['episodes'][name]:
                        aa=x[bank]['episodes'][name][tick];bb=old[bank]['episodes'][name][tick]
                        assert aa['wins']==bb['wins'] and abs(aa['exact_mean_success']-bb['exact_mean_success'])<1e-6
        source=Path(__file__).parent/'checkpoints'/f'hidden_noise-{seed}.json'
        assert x['source_sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
        bymode.setdefault(mode,[]).append(x);byseed.setdefault(seed,[]).append(x)
    for seed,xx in byseed.items():
        if not a.partial:assert len(xx)==8
        assert len({x['init_hash'] for x in xx})==1
        if not a.partial:assert len({x['counts']['changed_observations_proposed'] for x in xx})==1
        train=[x for x in xx if x['config']['mode'] in run.MODES]
        if train:assert len({json.dumps(x['history'][0],sort_keys=True) for x in train})==1
    summary={}
    for mode,xx in bymode.items():
        summary[mode]={'seeds':[x['seed'] for x in xx]}
        for bank in ('main','stress'):
            z={}
            for context in ('fresh','stale6'):
                z[context]={name:[x[bank][context]['late'][name] for x in xx] for name in ('persistent_fraction','mean_hysteresis_crossings','late_readout_mean')}
            z['native12']={name:[x[bank]['episodes'][name]['12']['exact_mean_success'] for x in xx] for name in ('same','longer','long','deeper')}
            z['variable_native9_15']={name:[x[bank]['variable_readout_mean'][name] for x in xx] for name in ('same','longer','long','deeper')}
            z['native18_long']=[x[bank]['episodes']['long']['18']['exact_mean_success'] for x in xx]
            summary[mode][bank]=z
        main=summary[mode]['main'];stress=summary[mode]['stress']
        print(mode,'main flip',np.mean(main['fresh']['persistent_fraction']),'stress flip',np.mean(stress['fresh']['persistent_fraction']),
              'same12',np.mean(main['native12']['same']),'same9..15',np.mean(main['variable_native9_15']['same']))
    (root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('Audited',len(rows),'rows')
if __name__=='__main__':main()
