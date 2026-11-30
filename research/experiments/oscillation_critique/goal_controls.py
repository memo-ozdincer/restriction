from pathlib import Path
import sys,json
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'internal_replan_followup'))
import base
data=here.parent/'internal_computation_followup/results/internal_replan_followup/results'

def switch_fraction(margin):
    threshold=np.log(4)
    labels=np.where(margin>=threshold,1,np.where(margin<=-threshold,-1,0))
    cs=[]
    for col in labels.T:
        q=col[col!=0];cs.append(int(np.count_nonzero(q[1:]!=q[:-1])))
    return float(np.mean(np.array(cs)>=3))
def rms(m): return float(np.sqrt(np.mean(np.square(m,dtype='d'))))
def evaluate(P,seed,low,high):
    boards=base.bank(seed,64,2,low,high)
    nb,mask,x=base.pack(boards)
    rows=np.arange(len(boards));pos=np.array([b.root for b in boards]); ca=np.array([[p[0] for p in b.options[b.root]] for b in boards]); correct=np.array([base.true_next(b,b.root) for b in boards])
    alt=x.copy(); both=x.copy(); none=x.copy(); none[:,:,1]=0
    for i,b in enumerate(boards):
        target=next(leaf for leaf in b.leaves if base.true_next(base.Board(b.adj,b.root,leaf,b.options,b.leaves,b.depth),b.root)!=correct[i])
        alt[i,b.target,1]=0;alt[i,target,1]=1;both[i,target,1]=1
    def forward(obs):
        pr,h,cache,*_=base.forward(P,nb,mask,obs,pos,ca,np.full(len(boards),120),120,np.random.default_rng(0),cache=True)
        H=np.stack([rec[2] for rec in cache[0]])
        logits=H[:,rows[:,None],ca]@P['out']
        margin=logits[:,rows,correct]-logits[:,rows,1-correct]
        probs=1/(1+np.exp(-margin[-1].astype('d')))
        assert np.max(np.abs(probs-pr[rows,correct]))<1e-6
        return margin[60:].astype('d')
    A,B,Z,D=map(forward,[x,alt,none,both])
    confident=(np.abs(A)>=np.log(4)) & (np.abs(B)>=np.log(4))
    return dict(
       switch_fraction={name:switch_fraction(M) for name,M in zip(('original','opposite','none','both'),[A,B,Z,D])},
       rms_margin={name:rms(M) for name,M in zip(('original','opposite','none','both','target_specific','shared'),[A,B,Z,D,(A-B)/2,(A+B)/2])},
       confident_pair_fraction=float(confident.mean()),
       opposite_sign_when_both_confident=float(np.mean((A[confident]*B[confident])<0)) if confident.any() else None,
       margin_correlation=float(np.corrcoef(A.ravel(),B.ravel())[0,1]) if A.std()>1e-9 and B.std()>1e-9 else None)
def main():
    out={}
    for file in sorted(data.glob('*-4[2-5].json')):
        r=json.loads(file.read_text());P={k:np.array(v,'f') for k,v in r['weights'].items()}
        out[file.stem]={name:evaluate(P,s,lo,hi) for name,s,lo,hi in [('familiar',490001,1,2),('long',490003,4,6)]}
        print(file.stem, out[file.stem]['long']['switch_fraction'])
    assert len(out)==24
    (here/'goal_controls.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
