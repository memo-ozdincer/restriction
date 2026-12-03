from hamming import *
from collections import Counter
def main():
    prefix=[134,120,211];missing=prefix[0]^prefix[1]^prefix[2]
    A,_=decode(HERE/'dimacs/hamming8-4.clq.b',8,4)
    nodes=np.array([q for q in range(256) if all((q^p).bit_count()>=4 for p in prefix)])
    B=A[nodes,:][:,nodes].toarray()
    d=B.sum(1);M=B/np.maximum(1,d[:,None])
    rng=np.random.default_rng(29177+8*100+4)
    x=rng.standard_normal(256,dtype='f')[nodes]
    exact=json.loads((HERE/'code_seam.json').read_text())
    truth=next(r['next_choices'] for r in exact if r['seed']==42 and r['k']==3)
    delta=[q^prefix[0] for q in prefix[1:]]
    groups=[sum(1<<i for i in range(8) if tuple((v>>i)&1 for v in delta)==pattern) for pattern in ((0,0),(0,1),(1,0),(1,1))]
    def orbit(q):return tuple(((int(q)^prefix[0])&m).bit_count() for m in groups)
    rows=[dict(word=int(q),orbit=orbit(q),dist=[(int(q)^p).bit_count() for p in prefix],degree=int(v),max_final=truth[str(q)]['max_final']) for q,v in zip(nodes,d)]
    out=[]
    ix=np.flatnonzero(nodes==missing).item()
    for seed in (42,43,44,45):
        w={k:np.array(v,'f') for k,v in json.loads((MODEL/f'{seed}-fixed.json').read_text())['weights'].items()}
        for fname,feat in [('original',x),('zero',np.zeros_like(x))]:
            for denom,scale in [('original',3),('active_max',max(d))]:
                obs=np.stack([feat,d/scale],axis=-1);bx=obs@w['obs']+w['bias'];h=np.zeros((len(nodes),16),'f')
                for _ in range(3):h=np.tanh(h@w['self']+(M@h)@w['near']+bx)
                score=h@w['out']+w['ob'][0];order=np.argsort(-score,kind='stable')
                out.append(dict(seed=seed,feature=fname,degree_scale=denom,chosen=int(nodes[order[0]]),
                                xor_rank_bounds=[int((score>score[ix]).sum()+1),int((score>=score[ix]).sum())],
                                top_margin=float(score[order[0]]-score[order[1]]),
                                distinct_logits=int(len(np.unique(score))),logits=score.tolist()))
    result=dict(nodes=rows,plane=[*prefix,missing],translation_masks=groups,
                orbits=len(set(orbit(q) for q in nodes)),xor_orbit_size=sum(orbit(q)==orbit(missing) for q in nodes),
                min_degree=[int(q) for q in nodes[d==min(d)]],max_degree=[int(q) for q in nodes[d==max(d)]],arms=out)
    print('degrees',Counter(d), 'orbits',result['orbits'],result['xor_orbit_size'])
    for r in out:print(r['seed'],r['feature'],r['degree_scale'],r['chosen'],r['xor_rank_bounds'],r['distinct_logits'],r['top_margin'])
    (HERE/'affine.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
