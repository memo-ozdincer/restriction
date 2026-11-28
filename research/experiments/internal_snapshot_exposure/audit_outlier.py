"""Predeclared inference-only diagnostic motivated by seed42 long18 outlier.

Question: is this policy's existing long18 success a fixed panel artifact,
or does its learned computation extrapolate to entirely new larger boards?
Use already saved weights; no tuning, optimization, or extra training.
Inspect paired fixed/independent/same/same-switch seed42 at equal ticks.
Selection is outcome-motivated; this is NOT a new average treatment effect.
"""
import json
from pathlib import Path
import argparse
import numpy as np
import corridor as base

MODES=("fixed","independent","same","same-switch")
BANKS={"fresh-long":(99001,512,2,4,6),
       "longer-distance":(99002,512,2,7,9),
       "depth-three-long":(99003,512,3,3,4),
       "depth-four":(99004,512,4,1,2)}
TICKS=(6,12,18,24,32)

def main(directory,out):
    banks={k:base.bank(*v) for k,v in BANKS.items()}
    result={"selection":"seed42 chosen for observed same-mode long18 outlier; inference only",
            "banks":BANKS,"ticks":TICKS,"results":{}}
    for mode in MODES:
        r=json.loads((Path(directory)/f"{mode}-42.json").read_text())
        w={k:np.array(v,dtype='f') for k,v in r["weights"].items()}
        results={}
        for key,boards in banks.items():
            results[key]={str(t):base.evaluate(w,boards,t,seed=99005) for t in TICKS}
            print(mode,key,[round(100*results[key][str(t)]["exact_mean_success"],2) for t in TICKS],flush=True)
        result["results"][mode]=results
    Path(out).write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("directory");p.add_argument("out");a=p.parse_args();main(a.directory,a.out)
