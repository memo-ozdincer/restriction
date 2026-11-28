"""Audit paired archive modes and summarize exact unassisted evaluation."""
import json
import sys
from pathlib import Path
import numpy as np

MODES=("fixed","independent","same","unrelated","scrambled","same-switch")
SEEDS=(42,43,44,45)
COMPUTE=("attempts","active_ticks","padded_ticks","donor_prefix_ticks","suffix_ticks","snapshot_uses","generated_donors")

def main(directory):
    data={(mode,seed):json.loads((Path(directory)/f"{mode}-{seed}.json").read_text())
          for mode in MODES for seed in SEEDS}
    for seed in SEEDS:
        group=[data[m,seed] for m in MODES]
        for key in ("fork_hash","init_hash","train_board_sha256"):
            assert len({x[key] for x in group})==1,(seed,key)
        for key in COMPUTE:
            assert len({x["training_counts"][key] for x in group})==1,(seed,key)
        assert data["same",seed]["pre_switch_hash"]==data["same-switch",seed]["pre_switch_hash"]
        for mode,x in zip(MODES,group):
            c=x["training_counts"]
            assert c["unique_donors"]+c["reused_uses"]==c["snapshot_uses"],(seed,mode)
            if mode in ("fixed","independent"):
                assert c["reused_uses"]==0
            elif mode=="unrelated":
                assert c["same_observation_uses"]==0
            else:
                assert 0<c["reused_uses"]<c["snapshot_uses"]
            if mode!="unrelated":
                assert c["same_observation_uses"]==c["snapshot_uses"]
    print("Paired fork, board streams, pre-switch hashes, donor usage and compute match")
    for split,ticks in [("same",6),("longer",6),("deeper",6),("long",12),("long",18)]:
        print(split,ticks)
        for mode in MODES:
            vals=[data[mode,s]["eval"][split][str(ticks)]["exact_mean_success"] for s in SEEDS]
            wins=[data[mode,s]["eval"][split][str(ticks)]["wins"] for s in SEEDS]
            diffs=[a-data["independent",s]["eval"][split][str(ticks)]["exact_mean_success"]
                   for a,s in zip(vals,SEEDS)]
            print(mode, f"mean {100*np.mean(vals):.2f}%", "paired",[round(100*d,2) for d in diffs],
                  "sampled",wins)
    print("Archive reuse")
    for mode in MODES:
        g=[data[mode,s]["training_counts"] for s in SEEDS]
        print(mode, f'{100*sum(x["reused_uses"] for x in g)/sum(x["snapshot_uses"] for x in g):.2f}%')
if __name__=="__main__": main(sys.argv[1])
