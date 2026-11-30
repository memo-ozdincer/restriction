from pathlib import Path
import sys,json
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'internal_replan_followup'))
import base
data=here.parent/'internal_computation_followup/results/internal_replan_followup/results'
def evaluate(P, seed):
    boards=base.bank(seed,64,2,4,6)
    nb,mask,x=base.pack(boards)
    rows=np.arange(len(boards));pos=np.array([b.root for b in boards]);ca=np.array([[p[0] for p in b.options[b.root]] for b in boards])
    correct=np.array([base.true_next(b,b.root) for b in boards])
    # Native recurrence, cached every tick. Fixed mode uses no stochastic operations.
    pr,h,cache,*_=base.forward(P,nb,mask,x,pos,ca,np.full(len(boards),120),120,np.random.default_rng(0),cache=True)
    H=np.stack([rec[2] for rec in cache[0]])
    valid=x[:,:,0,None]
    logits=H[:,rows[:,None],ca]@P['out']
    margin=logits[:,rows,correct]-logits[:,rows,1-correct]
    probs=1/(1+np.exp(-margin.astype('d')))
    assert np.max(np.abs(probs[-1]-pr[rows,correct]))<1e-6
    tail=probs[60:]
    labels=np.where(tail>=.8,1,np.where(tail<=.2,-1,0))
    changes=[]
    for col in labels.T:
        q=col[col!=0];changes.append(int(np.count_nonzero(q[1:]!=q[:-1])))
    residuals={}
    for lag in range(1,21):
        d=H[60:]-H[60-lag:120-lag]
        residuals[str(lag)]=float(np.sqrt((d*d).sum()/(len(d)*valid.sum()*H.shape[-1])))
    return dict(mean_probability_each_tick=probs.mean(1).tolist(),tail_amplitude=float(np.ptp(tail.mean(1))),tail_individual_switch_counts=changes,tail_switch_fraction=float(np.mean(np.array(changes)>=3)),tail_hidden_lag_rms=residuals,min_lag=min(residuals,key=residuals.get))
def main():
    out={}
    for file in sorted(data.glob('*-4[2-5].json')):
        r=json.loads(file.read_text());P={k:np.array(v,'f') for k,v in r['weights'].items()}
        out[file.stem]={str(s):evaluate(P,s) for s in (290003,390003)}
        print(file.stem,[(round(q['tail_amplitude'],3),round(q['tail_switch_fraction'],3),q['min_lag'],round(min(q['tail_hidden_lag_rms'].values()),5)) for q in out[file.stem].values()])
    assert len(out)==24
    (here/'results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
