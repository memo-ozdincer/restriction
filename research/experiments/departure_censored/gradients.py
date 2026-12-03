"""Uniform first-action softmax, fixed greedy continuation, terminal feedback only."""
import gzip
import json
from pathlib import Path
import numpy as np
from fractions import Fraction
from test import load

results=[]
for step in [7,11]:
    with gzip.open(f'panel{step}.txt.gz','rt') as f:
        data=np.array([line.split() for line in f],dtype=int)
    moves,sizes=data[:,0],data[:,1:]
    truth={r['move']:float(Fraction(r['p'])) for r in (
        load('blind_exact.json')['rows'] if step==7 else load('probabilities_11.json'))}
    strict=np.array([truth.get(m,0.) for m in moves])
    k=len(moves)
    centered=strict-strict.mean()
    for cutoff in range(31,41):
        terminal=sizes>=cutoff
        prob=terminal.mean(axis=1)
        # K-times gradient step in the tabular logits; units chosen so that comparing
        # different cardinalities does not automatically shrink the reported derivative.
        derivative=(centered[:,None]*terminal).mean(axis=0)
        avg=derivative.mean()
        se=derivative.std(ddof=1)/np.sqrt(len(derivative))
        # Direct finite step with the same empirical expected update.
        logits=prob-prob.mean()
        policy=np.exp(logits); policy/=policy.sum()
        results.append(dict(step=step,cutoff=cutoff,scaled_derivative=avg,se=se,
                            dot_product=avg/k,old=strict.mean(),after=policy@strict))
    print(step,[(r['cutoff'],round(r['scaled_derivative'],6),round(r['se'],6)) for r in results if r['step']==step])
Path('gradient.json').write_text(json.dumps(results,indent=1)+'\n')
