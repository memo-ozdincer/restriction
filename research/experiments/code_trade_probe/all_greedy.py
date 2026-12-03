import json
from pathlib import Path
from equivalent import map_sets

universe=range(1024)
def label(words):
    return tuple(sorted(tuple(sorted((x^y).bit_count() for y in words)) for x in words))

def stats(words):
    legal=[x for x in universe if all((x^z).bit_count()>=4 for z in words)]
    degrees={x:sum((x^z).bit_count()>=4 for z in legal) for x in legal}
    best=max(degrees.values())
    return [x for x in legal if degrees[x]==best]

def classify(classes, buckets, prefix):
    key=label(prefix)
    for i in buckets.get(key,[]):
        if map_sets(prefix,classes[i]['representative']) is not None:
            return i
    i=len(classes)
    buckets.setdefault(key,[]).append(i)
    classes.append(dict(representative=prefix,paths=0))
    return i

stages=[[dict(representative=[0],paths=1024)]]
for size in range(2,12):
    classes=[]
    buckets={}
    for source in stages[-1]:
        moves=stats(source['representative'])
        counts={}
        for x in moves:
            c=classify(classes,buckets,source['representative']+[x])
            counts[c]=counts.get(c,0)+1
        for i,count in counts.items():
            classes[i]['paths']+=source['paths']*count
        source['children']=counts
    stages.append(classes)
    print(size,len(classes),sum(c['paths'] for c in classes),flush=True)
Path('greedy_census.json').write_text(json.dumps(stages,indent=2)+'\n')
