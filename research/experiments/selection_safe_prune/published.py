"""Direct transcription of Bu, Fan & Joo theorem 5.3, checked against Fig. XI."""
from collections import Counter
import json
from pathlib import Path

n=4
identity=tuple(1<<i for i in range(n))

def transpose(rows):
    return tuple(sum(((v>>j)&1)<<i for i,v in enumerate(rows)) for j in range(n))

def inverse(rows):
    a=list(rows); b=list(identity)
    for i in range(n):
        p=next(j for j in range(i,n) if a[j]>>i&1)
        a[i],a[p]=a[p],a[i]; b[i],b[p]=b[p],b[i]
        for j in range(n):
            if j!=i and a[j]>>i&1:
                a[j]^=a[i];b[j]^=b[i]
    return tuple(b)

def components(rows,bipartite):
    group=list(range(n*(1+bipartite)))
    for i,row in enumerate(rows):
        for j in range(n):
            if row>>j&1:
                left,right=group[i],group[j+n*bipartite]
                if left!=right:group=[left if x==right else x for x in group]
    return len(set(group))

def cperfect(aux):
    counts=Counter(aux)
    return (n+2*counts[0]+sum(k//2 for v,k in counts.items() if v))//3

def lmc(rows, use_transpose):
    inv=inverse(rows)
    aux=tuple((v&w)^unit for v,w,unit in zip(rows,transpose(inv),identity))
    v=components(rows,False)
    middle=n-(min(cperfect(aux),cperfect(transpose(aux))) if use_transpose else cperfect(aux))
    zero=lambda r:sum(not (v&i) for v,i in zip(r,identity))
    return n-v+max(middle+components(rows,True)-v,zero(rows),zero(inv))

def missing(rows):
    def directional(r):
        dif=[v^i for v,i in zip(r,identity) if v!=i]
        return len(dif)+(len(set(dif)-set(r)-set(identity))+1)//2
    return max(directional(rows),directional(transpose(rows)))

dist={identity:0};queue=[identity]
for rows in queue:
    for c in range(n):
        for t in range(n):
            if c==t:continue
            child=list(rows);child[t]^=rows[c];key=tuple(child)
            if key not in dist:dist[key]=dist[rows]+1;queue.append(key)
def compare(use_transpose):
    hist=Counter();relation=Counter();tight=Counter();example=None
    for rows,d in dist.items():
        p=lmc(rows,use_transpose);o=missing(rows);hist[p,d]+=1
        assert max(p,o)<=d
        relation['missing_stronger' if o>p else 'lmc_stronger' if o<p else 'tie']+=1
        tight['lmc']+=p==d;tight['missing']+=o==d;tight['maximum']+=max(p,o)==d
        if o>p and not example:example=dict(rows=rows,lmc=p,missing=o,distance=d)
    published={0:[1],1:[12],2:[96],3:[542,138],4:[1920,756,12],5:[4560,2589,84],6:[4929,2464],7:[1510,469],8:[72],9:[6]}
    figure={(k,k+j):v for k,vs in published.items() for j,v in enumerate(vs)}
    delta={str(k):hist[k]-figure.get(k,0) for k in set(hist)|set(figure) if hist[k]!=figure.get(k,0)}
    return dict(maps=len(dist),exact_counts=tight,comparison=relation,example=example,figure_XI_cell_differences=delta)
out={name:compare(flag) for name,flag in [("theorem_5_3",True),("one_orientation",False)]}
assert out["one_orientation"]["figure_XI_cell_differences"]=={}
print(out)
Path(__file__).with_name('published.json').write_text(json.dumps(out,indent=2)+'\n')
