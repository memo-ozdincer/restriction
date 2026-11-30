"""Post-hoc frozen recurrent dynamics; no optimization."""
from pathlib import Path
import sys, json, hashlib, argparse, platform
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'internal_replan_followup'))
import base
HERE=Path(__file__).resolve().parent
POLICIES=HERE.parent/'internal_computation_followup/results/internal_replan_followup/results'
T=192

def setup(bank,P):
    nb,mask,x=base.pack(bank)
    rows=np.arange(len(bank)); pos=np.array([b.root for b in bank]); cand=np.array([[a[0] for a in b.options[b.root]] for b in bank]); corr=np.array([base.true_next(b,b.root) for b in bank])
    x[rows,pos,2]=1
    def impl(P,x,h):
        bias=x@P['obs']+P['bias']
        return np.tanh(h@P['self']+base.gather(h,nb,mask)@P['near']+bias)*x[:,:,0,None]
    def trace(P,x,h=None,T=T):
        if h is None:h=np.zeros((*x.shape[:2],len(P['out'])),'f')
        trace=[h]
        for _ in range(T):
            h=impl(P,x,h);trace.append(h)
        return np.stack(trace)
    def margin(h):
        z=h[:,rows[:,None],cand]@P['out']
        return (z[:,rows,corr]-z[:,rows,1-corr])
    def check(P,H,x):
        pr,h,*_=base.forward(P,nb,mask,x,pos,cand,np.full(len(bank),17),17,np.random.default_rng(723),cache=False)
        assert np.max(np.abs(H[17]-h))<1e-6
        assert np.max(np.abs(p_correct(margin(H)[17])-pr[rows,corr]))<1e-6
    return x,trace,margin,check

def p_correct(m):return 1/(1+np.exp(-m.astype('d')))
def rms(diff,live):
    return np.sqrt(np.sum(diff.astype('d')**2,axis=(-2,-1))/live)
def q(x):
    return [float(v) for v in np.quantile(x,[0,.25,.5,.75,1])]
def summary(H,m,x):
    live=np.sum(x[:,:,0],axis=1)*H.shape[-1]
    period_rms=np.array([np.mean(rms(H[-32:]-H[-32-lag:-lag],live),axis=0) for lag in range(1,49)])
    # minimal period strictly required at finite tolerance, not formal proof
    p={}
    for tol in [1e-4,1e-3,1e-2]:
        hits=period_rms<tol;first=np.where(hits.any(0),hits.argmax(0)+1,0); unique,counts=np.unique(first,return_counts=True)
        p[str(tol)]={str(k):int(v) for k,v in zip(unique,counts)}
    pm=p_correct(m)
    flips=np.sum((m[-63:]>0)!=(m[-64:-1]>0),axis=0)
    out={'late_p_correct_mean':float(pm[-64:].mean()),'late_argmax_correct_mean':float((m[-64:]>0).mean()),
         'late_prob_range_quantiles':q(np.ptp(pm[-64:],axis=0)), 'late_strong_flip_count':int(((pm[-64:].min(0)<.25)&(pm[-64:].max(0)>.75)).sum()), 'example_board_probability_traces':pm[:, :4].T.tolist(),'late_margin_range_quantiles':q(np.ptp(m[-64:],axis=0)),
         'late_signflip_counts_quantiles':q(flips),'late_signflip_board_fraction':float((flips>0).mean()),
         'period_counts':p,'late_1lag_rms_quantiles':q(period_rms[0]),'late_bestlag_rms_quantiles':q(period_rms.min(0)),
         'best_lag':(period_rms.argmin(0)+1).tolist(),'late_trace_mean_probability':pm[-64:].mean(1).tolist(),
         'all_trace_mean_probability':pm.mean(1).tolist()}
    return out

def perturbation(H,x,trace,margin,P,bank):
    rng=np.random.default_rng(1313)
    live=np.sum(x[:,:,0],axis=1)*H.shape[-1]
    controls={}
    initial=H[96]
    alt=x.copy(); corr=np.array([base.true_next(b,b.root) for b in bank])
    for i,b in enumerate(bank):
        other=[leaf for leaf in b.leaves if base.true_next(base.Board(b.adj,b.root,leaf,b.options,b.leaves,b.depth),b.root)!=corr[i]]
        target=int(rng.choice(other));alt[i,b.target,1]=0;alt[i,target,1]=1
    init={'same96':initial,'opposite96':trace(P,alt,T=96)[-1]}
    for std in [1e-4,1e-2,.1]:
        init[f'noise_{std}']=initial+rng.normal(0,std,initial.shape).astype('f')*x[:,:,0,None]
    for label,h in init.items():
        tr=trace(P,x,h,T=96)
        diffs=rms(tr-H[96:],live)
        # Compare perturbed state at each late step with original trajectory
        # offset by lag -32..32; best average full-state distance per board.
        offsets=np.arange(-32,33)
        lagvals=np.array([rms(tr[-32:-16]-H[(96+96-31+l):(96+96-15+l)],live).mean(0) if l<=16 else np.full(len(bank),np.inf) for l in offsets])
        controls[label]={'rms_quantiles':{str(t):q(diffs[t]) for t in [0,1,6,12,24,48,96]},
                         'best_phase_aligned_rms_quantiles':q(lagvals.min(0)),
                         'late_mean_probability':float(p_correct(margin(tr))[-32:].mean()),
                         'late_margin_range_quantiles':q(np.ptp(margin(tr)[-32:],axis=0))}
    assert controls['same96']['rms_quantiles']['96'][-1]<1e-6
    return controls

def main():
    p=argparse.ArgumentParser();p.add_argument('--boards',type=int,default=64);p.add_argument('--out',type=Path,default=HERE/'results.json');a=p.parse_args()
    results={'ticks':T,'bank_seeds':[99011,99012],'boards_per_bank':a.boards,'numpy':np.__version__,'platform':platform.platform(),'policies':{}}
    for f in sorted(POLICIES.glob('*-4[2-5].json')):
        d=json.loads(f.read_bytes()); P={k:np.array(v,'f') for k,v in d['weights'].items()};out={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'banks':{}}
        for seed in results['bank_seeds']:
            rng=np.random.default_rng(seed);boards=[base.make_board(rng,2,4,6) for _ in range(a.boards)]
            x,trace,margin,check=setup(boards,P);H=trace(P,x);check(P,H,x);out['banks'][str(seed)]=summary(H,margin(H),x)
            if f.stem=='replan_interrupt-45':out['banks'][str(seed)]['perturbation']=perturbation(H,x,trace,margin,P,boards)
        results['policies'][f.stem]=out
        print(f.stem,out['banks']['99011']['period_counts']['0.001'],out['banks']['99011']['late_signflip_board_fraction'],flush=True)
    a.out.write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
