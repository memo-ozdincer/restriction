"""Frozen result replay and separation of count conservation vs ordering."""
import argparse,json
from pathlib import Path
import numpy as np
import run

def main(p,out):
    rows=[];checks=0;delta=0.;mismatch=[]
    for f in sorted(Path(p).glob('*.json')):
        if f.name=='summary.json':continue
        r=json.loads(f.read_text());weights={k:np.array(v,'f') for k,v in r['weights'].items()};n=r['config']['eval_n']
        replay=run.evaluate(weights,n)
        for key,ts in r['eval'].items():
            for t,a in ts.items():
                b=replay[key][t];checks+=1
                delta=max(delta,abs(a['exact']-b['exact']),abs(a['bit']-b['bit']))
                if a['sampled']!=b['sampled'] or a['greedy']!=b['greedy'] or abs(a['exact']-b['exact'])>1e-6:
                    mismatch.append([f.name,key,t,a,b])
        diag={}
        for width,tick in ((5,6),(8,12),(16,32),(32,64),(32,128)):
            for kind in ('random','balanced','alternating'):
                rng=np.random.default_rng(90000+width+1000*('random','balanced','alternating').index(kind))
                x,y=run.tasks(rng,n,width,kind)
                p_,_,_=run.forward(weights,x,tick)
                a=(p_>.5).astype(int)
                monotone=np.all(a[:,1:]>=a[:,:-1],axis=1)
                count_delta=a.sum(1)-x[:,:,0].sum(1)
                correct=np.all(a==y,axis=1)
                # independent Python semantics
                assert np.array_equal(correct,[list(z)==sorted(int(q) for q in xx[:,0]) for xx,z in zip(x,a)])
                assert np.array_equal(correct,monotone&(count_delta==0))
                diag[f'{width}-{kind}/{tick}']={'n':n,'greedy':int(correct.sum()),'monotone':int(monotone.sum()),'exact_count':int((count_delta==0).sum()),'mean_count_error':float(abs(count_delta).mean()),'mean_signed_count_error':float(count_delta.mean())}
        rows.append({'mode':r['config']['mode'],'seed':r['config']['seed'],'diagnostics':diag})
    data={'source':str(p),'checks':checks,'count_replay_discrepancies':mismatch,'max_probability_or_bit_diff':delta,'rows':rows}
    Path(out).write_text(json.dumps(data,indent=2)+'\n')
    print('replayed',checks,'panels, mismatches',len(mismatch),'max diff',delta)
    for key in ('8-random/12','16-random/32','32-random/64','32-alternating/64'):
        for mode in run.MODES:
            a=[r['diagnostics'][key] for r in rows if r['mode']==mode]
            print(key,mode,{k:round(float(np.mean([d[k]/d['n'] for d in a])*100),2) for k in ('greedy','monotone','exact_count')},'countMAE',round(float(np.mean([d['mean_count_error'] for d in a])),3))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--results',default='../noise_generalization_panel/results/noise_binary_sort/results');ap.add_argument('--out',default='replay_analysis.json');a=ap.parse_args();main(a.results,a.out)
