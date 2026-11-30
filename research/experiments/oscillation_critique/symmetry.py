from pathlib import Path
import sys,json
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'internal_replan_followup'))
import base
from goal_controls import switch_fraction,rms,data

def evaluate(P,seed,lo,hi,clear):
    boards=base.bank(seed,64,2,lo,hi)
    nb,mask,x=base.pack(boards)
    if clear:x[:,:,1]=0
    rows=np.arange(len(boards));pos=np.array([b.root for b in boards]);ca=np.array([[p[0] for p in b.options[b.root]] for b in boards])
    correct=np.array([base.true_next(b,b.root) for b in boards])
    _,_,cache,*_=base.forward(P,nb,mask,x,pos,ca,np.full(len(boards),120),120,np.random.default_rng(0),cache=True)
    H=np.stack([r[2] for r in cache[0]])
    states=H[:,rows[:,None],ca]
    logits=states@P['out'];margin=logits[:,rows,correct]-logits[:,rows,1-correct]
    d=H[60:]-H[59:-1]
    return {'hidden1_rms':float(np.sqrt((d*d).sum()/(len(d)*x[:,:,0].sum()*H.shape[-1]))),
       'candidate_diff_rms':rms(states[60:, :, 0]-states[60:,:,1]),
       'max_abs_margin':float(np.max(np.abs(margin[60:]))),'mean_margin_ptp':float(np.mean(np.ptp(margin[60:],axis=0))),
       'switch_fraction':switch_fraction(margin[60:])}

def main():
    out={}
    for f in sorted(data.glob('*-4[2-5].json')):
        r=json.loads(f.read_text());P={k:np.array(v,'f') for k,v in r['weights'].items()}
        out[f.stem]={name+'_'+kind:evaluate(P,590003,lo,hi,kind=='none') for name,lo,hi in [('symmetric',5,5),('asymmetric',4,6)] for kind in ('none','true')}
        print(f.stem,out[f.stem]['symmetric_none'])
    assert len(out)==24
    (here/'symmetry.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
