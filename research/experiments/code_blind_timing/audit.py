import gzip
import itertools
import json
from collections import Counter, defaultdict

neighbors = [sum(1 << j for j in range(1024) if (i ^ j).bit_count() >= 4)
             for i in range(1024)]

def replay(words, step):
    active=(1<<1024)-1
    checks=0
    for k,w in enumerate(words,1):
        assert (active >> w)&1
        if k != step:
            chosen=(neighbors[w]&active).bit_count()
            alternatives=active
            while alternatives:
                bit=alternatives&-alternatives
                alternatives^=bit
                checks+=1
                assert (neighbors[bit.bit_length()-1]&active).bit_count()<=chosen
        active &= neighbors[w]
    assert active==0
    return checks

if __name__=='__main__':
    totals=defaultdict(Counter)
    attempts=Counter()
    hits=Counter()
    costs=Counter()
    first={}
    eligible=0
    success_paths=[]
    trajectories=0
    for line in gzip.open('paths.gz','rt'):
        seed, step, cost, *words=map(int,line.split())
        arm='timed_uniformly' if step else 'ordinary'
        trajectories+=1
        assert len(words)==len(set(words)) and all(0<=w<1024 for w in words)
        assert all((x^y).bit_count()>=4 for x,y in itertools.combinations(words,2))
        totals[arm][len(words)]+=1
        costs[arm]+=cost
        attempts[step]+=1
        if step and step<=len(words): eligible+=1
        if len(words)==40:
            assert replay(words,step)==cost
            hits[step]+=1
            success_paths.append(dict(seed=seed,step=step,words=words))
            if arm not in first:
                first[arm]=dict(attempt=seed-700000+1,seed=seed,step=step,degree_scores=costs[arm])
    assert trajectories==8192
    result=dict(totals=totals,attempts=attempts,hits=hits,costs=costs,eligible=eligible,
                first=first,witnesses=success_paths)
    with open('results.json','w') as f: json.dump(result,f,indent=1)
    print(totals,hits,first,costs)
