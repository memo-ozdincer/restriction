"""Exact finite native four-tick locality bound; no learning or supervision."""
import itertools,collections,json
from pathlib import Path
def compute(W,ticks=4):
    rows=[];counts=[collections.defaultdict(collections.Counter) for i in range(W+1)]
    for a in itertools.product(range(2),repeat=W):
        for b in itertools.product(range(2),repeat=W):
            for cin in (0,1):
                y=sum(v<<i for i,v in enumerate(a))+sum(v<<i for i,v in enumerate(b))+cin
                x=[("boundary",cin)]+list(zip(a,b));views=[]
                for i in range(W+1):
                    pos=min(i+1,W);views.append(tuple(x[max(0,pos-ticks+1):pos+1]))
                bits=[(y>>i)&1 for i in range(W+1)];rows.append((views,bits))
                for i in range(W+1):counts[i][views[i]][bits[i]]+=1
    def local(i,view):
        if view[0][0]=="boundary":carry=view[0][1];v=view[1:]
        else:carry=0;v=view
        for a,b in v:
            z=a+b+carry;bit=z%2;carry=z//2
        return bit if i<W else carry
    caps=[sum(max(c.values()) for c in x.values())/len(rows) for x in counts]
    return dict(width=W,ticks=ticks,n=len(rows),per_bit_Bayes_upper_bound=caps,
                whole_word_upper_bound=min(caps),
                local_exact_witness_full_word=sum(all(local(i,v)==y[i] for i,v in enumerate(xs)) for xs,y in rows)/len(rows))
if __name__=='__main__':
    ans=[compute(w) for w in (4,5)]
    Path(__file__).with_name('locality_bound.json').write_text(json.dumps(ans,indent=2)+'\n');print(ans)
