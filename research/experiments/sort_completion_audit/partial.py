"""Enumerate distinct reachable output sets; collapse identical residuals at each layer."""
from audit import Oracle,network_output
from collections import Counter,defaultdict
import argparse,json,time
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument("depth",type=int,choices=(3,4))
depth=parser.parse_args().depth
start=time.perf_counter()
n=6
o=Oracle(n)
images=[[network_output(n,x,[layer]) for x in range(1<<n)] for layer in o.layers]
frontier={tuple(range(1<<n)):()}
counts=[]
for _ in range(depth):
    following={}
    for state,path in frontier.items():
        for i,image in enumerate(images):
            out=tuple(sorted({image[x] for x in state}))
            if out not in following:
                following[out]=(*path,i)
    frontier=following
    counts.append(len(frontier))
labels=defaultdict(lambda:[None,None])
strong=defaultdict(lambda:[None,None])
hist_counts=defaultdict(Counter)
def window(x):
    values=[(x>>i)&1 for i in range(n)]
    return max(0,max([i for i,v in enumerate(values) if v==0]+[-1])-min([i for i,v in enumerate(values) if v==1]+[n])+1)

for state,path in frontier.items():
    answer=o.candidates(state)
    profile=tuple(Counter(x.bit_count() for x in state)[i] for i in range(n+1))
    hist_counts[profile][bool(answer)]+=1
    record=dict(outputs=state,prefix=[o.layers[i] for i in path],suffix=o.witness(answer) if answer else None)
    labels[profile][bool(answer)] = record
    strong[(profile,tuple(len(o.layers[i]) for i in path),sum(map(window,state)))][bool(answer)] = record

def best(table):
    mixed=[v for v in table.values() if all(v)]
    if not mixed:
        return dict(mixed=0)
    def distance(pair):
        return len(set(pair[0]['outputs']) ^ set(pair[1]['outputs']))
    pair=min(mixed,key=distance)
    return dict(mixed=len(mixed),symmetric_difference=distance(pair),pair=pair)
result=dict(distinct_per_round=counts,profiles=len(labels),mixed_profile=best(labels),
        mixed_profile_gates_windows=best(strong),positive=sum(x[True] for x in hist_counts.values()),
        seconds=time.perf_counter()-start)
Path(__file__).with_name(f'partial6d{depth}.json').write_text(json.dumps(result,indent=2)+'\n')
print(counts,len(labels),result['mixed_profile']['mixed'],result['mixed_profile_gates_windows']['mixed'])
