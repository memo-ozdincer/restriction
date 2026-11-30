"""Check all training/pairing invariants; no training or checkpoint selection."""
import argparse,json
from pathlib import Path
import numpy as np
import corridor as base
import run
MODES=("fixed","independent","permute","same","root-only","late-only","all-shared")

def main():
    p=argparse.ArgumentParser();p.add_argument("directory",type=Path)
    p.add_argument("--historical-dir",type=Path)
    p.add_argument("--partial",action="store_true")
    args=p.parse_args()
    data={}
    for f in args.directory.glob("*.json"):
        r=json.loads(f.read_text())
        if not isinstance(r,dict) or "captures" not in r: continue
        c=r["config"];key=(c["mode"],c["seed"],c["select_offset"])
        assert key not in data
        data[key]=r
    expected={(m,s,0) for s in range(42,50) for m in MODES}|{(m,42,o) for m in MODES if m not in ("fixed","independent") for o in range(1,4)}
    if not args.partial:assert set(data)==expected,(set(data)-expected,expected-set(data))
    for seed in sorted({k[1] for k in data}):
        records=[r for k,r in data.items() if k[1]==seed]
        for key in ("prefix_learning_hash","init_hash","train_board_sha256"):
            assert len({r[key] for r in records})==1,(seed,key)
        for offset in sorted({k[2] for k in data if k[1]==seed}):
            chosen=[r for k,r in data.items() if k[1]==seed and k[2]==offset]
            assert len({r["fork_hash"] for r in chosen})==1
        for key in ("attempts","active_ticks","padded_ticks","donor_prefix_ticks","suffix_ticks","snapshot_uses","generated_donors"):
            assert len({r["training_counts"][key] for r in records})==1,(seed,key)
    for key,r in data.items():
        m,s,o=key;c=r["training_counts"]
        assert c["decision0_reuse"]+c["decision1_reuse"]==c["reused_uses"]
        assert c["reused_uses"]+c["unique_donors"]==c["snapshot_uses"]
        if m in ("fixed","independent","permute"):assert c["reused_uses"]==0
        if m=="root-only":assert c["decision1_reuse"]==0 and c["decision0_reuse"]>0
        if m=="late-only":assert c["decision0_reuse"]==0 and c["decision1_reuse"]>0
        if m=="all-shared":assert c["decision0_reuse"]==(r["config"]["updates"]-r["config"]["prefix"])*r["config"]["batch"]*(r["config"]["groups"]-1)
        assert r["captures"][-1]["weights"]==r["weights"]
        for checkpoint in r["captures"]:
            P={k:np.asarray(v,np.float32) for k,v in checkpoint["weights"].items()}
            mt={k:np.asarray(v,np.float32) for k,v in checkpoint["optimizer_m"].items()}
            vt={k:np.asarray(v,np.float32) for k,v in checkpoint["optimizer_v"].items()}
            rngs=[np.random.default_rng(0) for _ in checkpoint["rng_states"]]
            for rng,state in zip(rngs,checkpoint["rng_states"]):rng.bit_generator.state=state
            assert run.hash_state(P,mt,vt,rngs)==checkpoint["state_hash"],key
        # independent native primitive replay of fresh bank
        P={k:np.asarray(v,np.float32) for k,v in r["weights"].items()}
        evals=base.evaluate(P,base.bank(29112,r["config"]["fresh_n"],2,4,6),18)
        assert evals["wins"]==r["fresh"]["long18"]["wins"],key
        assert abs(evals["exact_mean_success"]-r["fresh"]["long18"]["exact_mean_success"])<1e-6,key
    summary={}
    for mode in MODES:
        g=[r for k,r in data.items() if k[0]==mode and k[2]==0]
        if not g:continue
        summary[mode]=dict(seeds=[r["config"]["seed"] for r in g],
             primary={split:[r["eval"][split]["6"]["exact_mean_success"] for r in g] for split in ("same","longer","deeper")},
             fresh={split:[r["fresh"][split]["exact_mean_success"] for r in g] for split in g[0]["fresh"]},
             ever_long18_90=[any(c["eval"]["long"]["exact_mean_success"]>=.9 for c in r["captures"]) for r in g],
             final_long18_90=[r["fresh"]["long18"]["exact_mean_success"]>=.9 for r in g],
             mean_reuse=float(np.mean([r["training_counts"]["reused_uses"]/r["training_counts"]["snapshot_uses"] for r in g])))
    historical={}
    if args.historical_dir:
        for k,r in data.items():
            m,s,o=k
            if m not in ("fixed","independent","same") or o or s>=46:continue
            old=json.loads((args.historical_dir/f"{m}-{s}.json").read_text())
            historical[f"{m}-{s}"]=dict(weights_exact=r["weights"]==old["weights"],fork_exact=r["fork_hash"]==old["fork_hash"],
                historical_eval_long18=old["eval"]["long"]["18"]["exact_mean_success"],
                new_eval_long18=r["eval"]["long"]["18"]["exact_mean_success"])
    offsets={f"{m}-{o}":{k:v["exact_mean_success"] for k,v in r["fresh"].items()} for (m,s,o),r in data.items() if s==42 and o}
    report=dict(runs=len(data),summary=summary,offsets=offsets,historical=historical)
    (args.directory/"audit_summary.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
