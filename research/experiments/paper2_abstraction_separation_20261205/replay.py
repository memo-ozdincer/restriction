"""Independent explicit grammar and affine extrema replay, no candidate search."""
import json,sys,time,gzip
from pathlib import Path
from fractions import Fraction as Q
from collections import deque
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'paper2_relational_trace_20261203'))
from trace import load,b
H=16;E=Q(1,100000);Z=([Q(0)]*H,[Q(0)]*H)
def grammar(c):
    nodes=[()];edges=[];seen={()}
    for k in nodes:
        carry=c if not k else (k[0]//2+k[0]%2+k[1])//2
        run=0 if not k else k[2]
        for a in range(4):
            r=run+1 if a in (1,2) else 0
            if r>2:continue
            q=(a,carry,r)
            if q not in seen:nodes.append(q);seen.add(q)
            edges.append((k,q,a))
    return nodes,edges
def join(xs):
    return ([min(x[0][i] for x in xs) for i in range(H)],[max(x[1][i] for x in xs) for i in range(H)])
def replay(sc):
    s,c=sc;r=json.load(open(P/f'panel-{s}-{c}.json'));p,W=load(s);assert b.hashfile(p)==r['source_sha256']
    w={k:b.dyadic(v) for k,v in W.items()};nodes,edges=grammar(c);assert len(nodes)==r['coarse_modes'] and len(edges)==r['coarse_edges']
    def step(a,h,pre):
        output=[[],[]]
        for j in range(H):
            o=w['bias'][j]+sum(Q(t)*w['obs'][i][j] for i,t in enumerate(a))
            lo=hi=o
            for mat,box in ((w['self'],h),(w['near'],pre)):
                if box is None:continue
                for i in range(H):
                    v=mat[i][j]
                    if v>=0:lo+=v*box[0][i];hi+=v*box[1][i]
                    else:lo+=v*box[1][i];hi+=v*box[0][i]
            output[0].append(b.tanh_bound(lo,True)-E)
            output[1].append(b.tanh_bound(hi,False)+E)
        assert all(l<=u for l,u in zip(*output))
        return output
    h={k:Z for k in nodes};et={e:Z for e in edges}
    obs=lambda a:(a//2,a%2,0,0)
    for t in range(1,49):
        ee={e:step(obs(e[2]),et[e],h[e[0]]) for e in edges}
        h={():step((0,0,1,c),h[()],None),**{k:join([ee[e] for e in edges if e[1]==k]) for k in nodes if k}};et=ee
    for t in range(49,r['records'][-1]['tick']+1):
        ee={e:step(obs(e[2]),h[e[1]],h[e[0]]) for e in edges}
        h={():join([h[()],step((0,0,1,c),h[()],None)]),**{k:join([h[k]]+[ee[e] for e in edges if e[1]==k]) for k in nodes if k}}
    key=tuple(r['mode']);x=[Q(v) for v in r['forced_corner']]
    assert [[str(v) for v in row] for row in h[key]]==r['mandatory_box']
    assert all(l<=z<=u for l,z,u in zip(h[key][0],x,h[key][1]))
    a,carry,_=key;v=a//2+a%2+carry;name=r['readout'];bit=v%2 if name=='sum' else v//2;assert bit==r['true_bit']
    margin=(2*bit-1)*(sum(v*z for v,z in zip(w[name],x))+w[name+'_b'][0])
    assert margin==Q(r['final_exact_margin']) and margin<0
    # Deliberately wrong claim of a positive margin cannot match exact result.
    assert margin!=abs(margin)
    return {'stream':s,'carry':c,'tick':r['records'][-1]['tick'],'margin':str(margin),'pass':True,'coarse_modes':len(nodes),'coarse_edges':len(edges)}
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:out=list(pool.map(replay,[(1,0),(1,1),(2,0),(2,1)]))
    (P/'replay.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
