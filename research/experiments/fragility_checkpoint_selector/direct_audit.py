"""Frozen native first/second correctness and goal-signal spillover audit."""
import argparse,json
from pathlib import Path
import numpy as np
import corridor as c
from run import Bank,parameter_hash
def one(P,boards,ticks=(6,18,32,64)):
    B=len(boards);rows=np.arange(B);nb,mask,x=c.pack(boards);pos=np.array([b.root for b in boards]);valid=x[:,:,0,None]
    rr={str(t):{'conditional':[],'target_norm':[],'wrong_norm':[],'target_projection':[],'wrong_projection':[],'margin':[],'perboard':[]} for t in ticks}
    un=P['out']/max(np.linalg.norm(P['out']),1e-12)
    for j in range(boards[0].depth):
        cand=np.asarray([[p[0] for p in b.options[int(k)]] for b,k in zip(boards,pos)])
        true=np.array([c.true_next(b,int(k)) for b,k in zip(boards,pos)])
        target=cand[rows,true];wrong=cand[rows,1-true]
        arr=x.copy();arr[rows,pos,2]=1;none=arr.copy();none[:,:,1]=0
        # Independent goal/no-goal recurrence from zero state.
        h=np.zeros((*arr.shape[:2],len(un)),'f');z=np.zeros_like(h)
        bx=arr@P['obs']+P['bias'];bz=none@P['obs']+P['bias']
        for t in range(1,max(ticks)+1):
            h=np.tanh(h@P['self']+c.gather(h,nb,mask)@P['near']+bx)*valid
            z=np.tanh(z@P['self']+c.gather(z,nb,mask)@P['near']+bz)*valid
            if t in ticks:
                r=rr[str(t)];delta=h-z;dt=delta[rows,target];dw=delta[rows,wrong]
                margin=(h[rows,target]-h[rows,wrong])@P['out']
                prob=1/(1+np.exp(-np.clip(margin.astype(np.float64),-80,80)))
                q=lambda a:float(np.mean(a))
                r['conditional'].append(q(prob));r['perboard'].append(prob)
                r['margin'].append(q(margin));r['target_norm'].append(q(np.linalg.norm(dt,axis=1)))
                r['wrong_norm'].append(q(np.linalg.norm(dw,axis=1)))
                r['target_projection'].append(q(dt@un));r['wrong_projection'].append(q(dw@un))
        pos=np.array([b.options[int(k)][a][-1] for b,k,a in zip(boards,pos,true)])
    for t,r in rr.items():
        r['full']=float(np.prod(r.pop('perboard'),axis=0).mean())
        orig=c.evaluate(P,boards,int(t))['exact_mean_success']
        assert abs(r['full']-orig)<2e-6
    return rr
def main(a):
    fs=sorted(f for f in Path(a.directory).glob('*.json') if f.name!='summary.json');assert fs
    out={}
    for f in fs:
        d=json.loads(f.read_text());n=min(64,d['config']['eval_n'])
        banks={'long':c.bank(18103,n,2,4,6),'giant':c.bank(18104,n,2,7,9)}
        policies={'endpoint':d['endpoint_weights'],**{k:v['weights'] for k,v in d['fragility'].items()}}
        rows={}
        for label,w in policies.items():
            P={k:np.asarray(v,'f') for k,v in w.items()}
            rows[label]={k:one(P,b) for k,b in banks.items()}
        out[f.stem]=dict(mode=d['mode'],seed=d['seed'],qualified=d['qualified'],policies=rows)
        print(f.stem,'qualified',d['qualified'],'long18',[(k,v['long']['18']['conditional']) for k,v in rows.items()],flush=True)
    Path(a.out).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(Path(__file__).with_name('direct_selectivity.json')));main(p.parse_args())
