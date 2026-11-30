"""Frozen evaluation replay plus matched-prefix discrimination diagnostic."""
import argparse,json
from pathlib import Path
import numpy as np
import run

def main(path,out):
    rows=[];checks=0;delta=0.;mismatch=[];forks={}
    for f in sorted(Path(path).glob('*.json')):
        if f.name=='summary.json':continue
        r=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};n=r['config']['eval_n']
        forks.setdefault(r['seed'],[]).append(r)
        diag={}
        for key,ts in r['eval'].items():
            width,kind=key.split('-');width=int(width)
            seed=90000+width+1000*('balanced','deep','prefix').index(kind)
            x,y=run.tasks(np.random.default_rng(seed),n,width,kind)
            # Independent string reduction verifier; eliminate adjacent () pairs.
            truth=[]
            for row in x:
                s=''.join('(' if b else ')' for b in row[1:,0])
                while '()' in s:s=s.replace('()','')
                truth.append(int(not s))
            assert np.array_equal(y,truth)
            u=np.random.default_rng(seed+45678).random(n)
            for t,a in ts.items():
                p,l,_=run.forward(w,x,int(t))
                b={'exact':float(np.where(y,p,1-p).mean()),'sampled':int(np.sum((u<p)==y)),'total':n,'greedy':int(np.sum((p>.5)==y))}
                checks+=1;delta=max(delta,abs(a['exact']-b['exact']))
                if a['sampled']!=b['sampled'] or a['greedy']!=b['greedy'] or abs(a['exact']-b['exact'])>1e-6:
                    mismatch.append([f.name,key,t,a,b])
                if kind=='prefix':
                    d=p[y==1]-p[y==0]
                    diag[f'{width}/{t}']={'pairs':n//2,'mean_abs_probability_difference':float(abs(d).mean()),'max_abs_probability_difference':float(abs(d).max()),'same_greedy_count':int(np.sum((p[y==1]>.5)==(p[y==0]>.5))),'both_correct':int(np.sum((p[y==1]>.5)&(p[y==0]<=.5)))}
        rows.append({'mode':r['mode'],'seed':r['seed'],'prefix_diagnostic':diag})
    for rs in forks.values():
        assert len(rs)==4 and len({r['fork_hash'] for r in rs})==1
        assert len({r['initial_hash'] for r in rs})==1
        for k in ('attempts','forward_ticks','backward_ticks','node_ticks'):
            assert len({r['counts'][k] for r in rs})==1
    data={'source':str(path),'checks':checks,'discrepancies':mismatch,'max_prob_diff':delta,'rows':rows}
    Path(out).write_text(json.dumps(data,indent=2)+'\n')
    print('replayed',checks,'panels, mismatches',len(mismatch),'max diff',delta)
    for key in ('10/11','12/26','16/34','32/66','64/130','64/260'):
        for mode in run.MODES:
            a=[r['prefix_diagnostic'][key] for r in rows if r['mode']==mode]
            print(key,mode,'paired both correct',sum(z['both_correct'] for z in a),'/',sum(z['pairs'] for z in a),'equal decisions',sum(z['same_greedy_count'] for z in a),'max gap',max(z['max_abs_probability_difference'] for z in a))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--results',default='../noise_dyck_retry/results');a.add_argument('--out',default='replay_analysis.json');p=a.parse_args();main(p.results,p.out)
