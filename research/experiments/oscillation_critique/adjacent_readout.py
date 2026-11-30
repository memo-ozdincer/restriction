from pathlib import Path
import sys,json
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'oscillation_replication'))
import base,prior_train as prior
data=here.parent/'oscillation_replication/results'

def evaluate(P,boards,ticks):
    B=len(boards);rows=np.arange(B);nb,mask,x=base.pack(boards);pos=np.array([b.root for b in boards])
    prob=np.ones((3,B),'d');root=None
    for depth in range(boards[0].depth):
        ca=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(boards,pos)])
        true=np.array([base.true_next(b,int(j)) for b,j in zip(boards,pos)])
        pr,h,cache,*_=base.forward(P,nb,mask,x,pos,ca,np.full(B,ticks),ticks,np.random.default_rng(0),cache=True)
        H=np.stack([r[2] for r in cache[0]])
        logits=H[:,rows[:,None],ca]@P['out']
        margin=logits[:,rows,true]-logits[:,rows,1-true]
        pp=1/(1+np.exp(-margin.astype('d')))
        assert np.max(np.abs(pp[-1]-pr[rows,true]))<1e-6
        p=np.stack([pp[-1],pp[-3:].mean(0),pp[-6:].mean(0)])
        if depth==0:root=p.mean(1).tolist()
        prob*=p
        pos=np.array([b.options[int(j)][a][-1] for b,j,a in zip(boards,pos,true)])
    assert all(j==b.target for b,j in zip(boards,pos))
    return {'exact_success':prob.mean(1).tolist(),'first_correct':root}

def main():
    out={}
    for f in sorted(data.glob('*-1000.json')):
        r=json.loads(f.read_text());P={k:np.array(v,'f') for k,v in r['weights'].items()}
        result={}
        for bank in ('main','stress'):
            banks=prior.banks(r['config']['eval_n'],bank=='stress')
            result[bank]={}
            for name,boards in banks.items():
                result[bank][name]={}
                for t in (6,12,18):
                    rec=evaluate(P,boards,t)
                    assert abs(rec['exact_success'][0]-r[bank]['episodes'][name][str(t)]['exact_mean_success'])<1e-6,(f.name,bank,name,t,rec)
                    result[bank][name][str(t)]=rec
        out[f.stem]=result;print(f.stem,flush=True)
    assert len(out)==28
    (here/'adjacent_readout.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
