import gzip
import itertools
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
from test import load

def packed(stem,extension):
    path=Path(stem+extension+'.gz')
    if not path.exists():
        src=Path(stem+extension)
        if not src.is_file(): raise FileNotFoundError(src)
        path.write_bytes(gzip.compress(src.read_bytes(),mtime=0))
        src.unlink()
    return gzip.decompress(path.read_bytes())

def replay(goal,seed,words,p40):
    stem=f'train-{goal}-{seed}'
    events=np.frombuffer(packed(stem,'.dat'),dtype='<u2')
    assert len(events)==65536
    lines=packed(stem,'.txt').decode().splitlines()
    snaps={}
    for l in lines:
        tail=np.fromstring(l,sep=' ')
        snaps[int(tail[0])]=tail[1:]
    index={w:i for i,w in enumerate(words)}
    logits=np.zeros(len(words))
    baseline=0.
    result=[]
    for t in range(len(events)+1):
        probs=np.exp(logits-logits.max())
        probs/=probs.sum()
        if t in snaps:
            assert np.allclose(probs,snaps[t],atol=1e-11,rtol=1e-10)
            freq=(events[max(0,t-1024):t]&1)
            result.append(dict(episodes=t,strict=float(probs@p40),
                               last1024_train=float(np.mean(freq)) if len(freq) else None,
                               modal_word=int(words[probs.argmax()]),modal_mass=float(probs.max())))
        if t==len(events):break
        event=int(events[t]); reward=event&1
        a=index[event>>1]
        delta=.25*(reward-baseline)
        logits-=delta*probs
        logits[a]+=delta
        baseline+=.01*(reward-baseline)
    return result

if __name__=='__main__':
    truth=load('blind_exact.json')['rows']
    ordered=sorted(truth,key=lambda r:r['move'])
    words=[r['move'] for r in ordered]
    p40=np.array([float(Fraction(r['p'])) for r in ordered])
    rows=[]
    for goal,seed in itertools.product([33,36,40],range(4)):
        curve=replay(goal,seed,words,p40)
        rows.append(dict(goal=goal,seed=seed,curve=curve))
        print(goal,seed,[(r['episodes'],round(r['strict'],4)) for r in curve if r['episodes'] in (4096,16384,65536)])
    Path('training.json').write_text(json.dumps(rows,indent=1)+'\n')
