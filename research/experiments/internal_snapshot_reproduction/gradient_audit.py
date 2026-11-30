"""Frozen-weight Monte Carlo estimator variance, no optimizer or training."""
import argparse,json
from pathlib import Path
import numpy as np
import run
import corridor as base
MODES=("fixed","independent","permute","same","root-only","late-only","all-shared")

def audit(weights,repeats,seed,batch,groups,sigma):
    P={k:np.asarray(v,np.float32) for k,v in weights.items()}
    # Same fixed independent board bank for every draw and arm; conditioned on boards
    # but not donor noise or routing. Every arm sees the same random seed tuple per draw.
    boards=[base.make_board(np.random.default_rng(seed+i)) for i in range(batch)]
    seeds=np.random.default_rng(seed+8132).integers(2**31,size=(repeats,4))
    gs={mode:[] for mode in MODES}; metadata={mode:[] for mode in MODES}
    for t in seeds:
        for mode in MODES:
            g,c=run.archive_batch(P,boards,groups,*(np.random.default_rng(int(k)) for k in t),mode,sigma)
            gs[mode].append(np.concatenate([v.ravel() for v in g.values()]).astype(np.float64))
            metadata[mode].append(c)
    gs={k:np.asarray(v) for k,v in gs.items()}
    ref=gs["independent"]
    means={};stats={}
    for mode,g in gs.items():
        mean=g.mean(0); means[mode]=mean
        diff=g-ref; dm=diff.mean(0)
        diff_var=float(diff.var(0,ddof=1).sum())
        var=float(g.var(0,ddof=1).sum())
        row=dict(trace_covariance=var,mean_norm=float(np.linalg.norm(mean)),
                 mean_diff_norm=float(np.linalg.norm(dm)),paired_difference_trace_covariance=diff_var,
                 paired_difference_vector_standard_error=float(np.sqrt(diff_var/repeats)),
                 zero_gradients=int(np.sum(~np.any(g!=0,axis=1))),
                 mean_total_reward=float(np.mean([x["wins"]/x["attempts"] for x in metadata[mode]])),
                 mean_mixed_groups=float(np.mean([x["mixed"] for x in metadata[mode]])),
                 mean_reuses=float(np.mean([x["reused_uses"] for x in metadata[mode]])))
        # Per-update directional agreement with independent estimator; zero-gradient
        # cases are tracked separately, not silently converted to zero cosine.
        den=np.linalg.norm(g,axis=1)*np.linalg.norm(ref,axis=1)
        row["mean_paired_gradient_cosine"]=float(np.mean((g*ref).sum(1)[den>0]/den[den>0])) if np.any(den>0) else None
        stats[mode]=row
    return stats

def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    p.add_argument("--repeats",type=int,default=128)
    p.add_argument("--batch",type=int,default=24)
    p.add_argument("--checkpoints",nargs="+",type=int,default=[100,300,600])
    p.add_argument("--modes",nargs="+",default=["fixed","independent","same"])
    p.add_argument("--seed",type=int,default=42); p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    result={"config":{k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},"panels":{}}
    seen_hashes=set()
    for mode in args.modes:
        rec=json.loads((args.directory/f"{mode}-{args.seed}.json").read_text())
        checkpoints={c["update"]:c for c in rec["captures"]}
        for t in args.checkpoints:
            c=checkpoints[t];h=c["parameter_hash"]
            if h in seen_hashes: continue
            seen_hashes.add(h)
            result["panels"][f"{mode}-{t}"]=dict(parameter_hash=h,stats=audit(c["weights"],args.repeats,
                812819+t,args.batch,rec["config"]["groups"],rec["config"]["sigma"]))
            print(mode,t,"done",flush=True)
    args.out.write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__": main()
