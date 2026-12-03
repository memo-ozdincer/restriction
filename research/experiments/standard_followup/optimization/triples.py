"""Audit seven exact profitable changes against model uncertainty and the realized path."""
from pathlib import Path
import sys,json,gzip,itertools
import numpy as np
from scipy.sparse import csr_matrix,diags
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'standard_discovery_20261203/combinatorial'
G=OLD/'G55'
def main():
    with G.open() as f:
        n,count=map(int,next(f).split())
        edges=np.loadtxt(f,dtype=int)
    assert len(edges)==count and np.all(edges[:,2]==1)
    a,b=edges[:,:2].T-1
    adj=csr_matrix((np.ones(count*2), (np.r_[a,b],np.r_[b,a])),shape=(n,n))
    graph=[set(adj[i].indices) for i in range(n)]
    triples=sorted({tuple(sorted((i,*pair))) for i,row in enumerate(graph) for pair in itertools.combinations(row,2)})
    v=np.array(triples)
    raw=json.load(gzip.open(OLD/'exact_replay.json.gz'))
    path=np.array(raw['raw_cuts']);s=path[0]
    margin=np.abs(raw['original_margin'])
    assert np.array_equal(s,np.where(np.array(raw['original_margin'])>0,1,-1))
    g=s*(adj@s)
    pre=g[v].sum(1)
    twice=np.array([sum(2*s[i]*s[j] for i,j in itertools.combinations(tr,2) if j in graph[i]) for tr in triples])
    target=pre-twice>0
    assert int(target.sum())==7
    x=np.random.default_rng(410342).standard_normal((4,n),dtype='f')[3]
    M=diags((1 / np.maximum(1, np.asarray(adj.sum(1)).ravel())).astype('f'))@adj.astype('f')
    h=np.zeros_like(x)
    for _ in range(293): h=np.tanh(.5*h-(M@h)+.03*x)
    q=margin[v].sum(1)
    scalar=np.abs(h[v]).sum(1)
    # Rank (1=best), account explicitly for score ties using best and worst tie ordering.
    # Same score ties are set bounds; neural tie-breaks within exactly equal individual gain sums.
    def rank_bounds(prior,score):
        return {str(i):[int(np.sum((prior<prior[i])|((prior==prior[i])&(score<score[i])))+1),
                        int(np.sum((prior<prior[i])|((prior==prior[i])&(score<=score[i]))))] for i in np.flatnonzero(target)}
    zero=np.zeros(len(v))
    ranks=dict(native=rank_bounds(zero,q),scalar=rank_bounds(zero,scalar),individual=rank_bounds(-pre,zero),
               native_after_gain=rank_bounds(-pre,q),scalar_after_gain=rank_bounds(-pre,scalar),exact=rank_bounds(-(pre-twice),zero))
    rows=[]
    for i in np.flatnonzero(target):
        tr=v[i]
        flipped=path[:,tr]!=s[tr]
        same=np.flatnonzero(flipped.all(1))
        ss=s.copy();ss[tr]*=-1
        assert int(np.sum(ss[a]!=ss[b])-np.sum(s[a]!=s[b]))==pre[i]-twice[i]
        rows.append(dict(vertices=tr.tolist(),gain=int(pre[i]-twice[i]),single=g[tr].tolist(),max_flipped=int(flipped.sum(1).max()),
                         joint_tick=int(same[0]+293) if len(same) else None,ranks={k:r[str(i)] for k,r in ranks.items()}))
    print(len(triples),rows)
    (HERE/'g55_triples.json').write_text(json.dumps(dict(total=len(triples),rows=rows),indent=2)+'\n')
if __name__=='__main__':
    main()
