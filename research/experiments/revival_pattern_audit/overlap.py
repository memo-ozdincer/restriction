import run as r
import numpy as np, json,hashlib
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
b=r.b
P=r.P
def worker(seed):
    data=json.loads((P/f'seed{seed}.json').read_text())
    roots=sorted({v['first']['root'] for a in data for v in a['rows']})
    old=r.policy(seed,'common')
    pols={a:r.policy(seed,file) for a,file in [('ordinary-final','ordinary-then-ordinary'),('adaptive-full-norm-final','adaptive-full-norm-then-ordinary'),('branch-full-norm-final','branch-full-norm-then-ordinary'),('repeat','common')]}
    banks={}
    for arm in ('ordinary-final','adaptive-full-norm-final'):
        p=pols[arm];rng=np.random.default_rng(seed+913257)
        for start in range(0,len(roots),4):
            rt=roots[start:start+4];rr=np.repeat(rt,128).astype(np.int32)
            q=b.rollout([p],rr,rr.copy(),[[]]*len(rr),64,rng)
            for k,root in enumerate(rt):
                paths=set();edges=set()
                for j in np.flatnonzero(q['won'][k*128:(k+1)*128])+k*128:
                    ac=q['AC'][:,j][q['AC'][:,j]>=0].tolist();st=r.states(root,ac);s,a,_=r.erase(st,ac)
                    paths.add(tuple(s));edges.update(zip(s[:-1],s[1:]))
                banks[arm,root]=(paths,edges,int(q['won'][k*128:(k+1)*128].sum()))
    out=[]
    for a in data:
        arm=a['arm']
        for row in a['rows']:
            v=row['first'];root=v['root'];q=v['preserved_prefix_edges'];st=v['simple_path'];acts=v['simple_actions']
            prefix=st[:q+1];pa=acts[:q]
            metrics=dict(index=row['index'],root=root,preserved=q,old_preserved_nll=r.nll(old,prefix,pa),new_preserved_nll=r.nll(pols[arm],prefix,pa))
            for mode in ('ordinary-final','adaptive-full-norm-final'):
                paths,edges,n=banks[mode,root];suffix_edges=list(zip(st[q:-1],st[q+1:]))
                metrics[mode]=dict(nrootwins=n,exact_match=tuple(st) in paths,suffix_edge_overlap=sum(e in edges for e in suffix_edges)/max(1,len(suffix_edges)),prefix_all_seen=bool(q and all(e in edges for e in zip(prefix[:-1],prefix[1:]))),simple_root_nll=r.nll(pols[mode],st,acts))
            out.append(dict(arm=arm,**metrics))
    (P/f'overlap{seed}.json').write_text(json.dumps(out,separators=(',',':')))
    print('overlap!',seed,len(out),flush=True)
def main():
    b.CAP=11;b.ST,b.T,b.L=b.graph(11);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,11);b.F=b.encode(b.ST)
    assert hashlib.sha256(b.T.tobytes()).hexdigest()==json.loads((r.RESULTS/'bank.json').read_text())['transition_sha256']
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as pool:list(pool.map(worker,range(42,46)))
if __name__=='__main__':main()
