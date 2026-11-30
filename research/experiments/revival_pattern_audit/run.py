import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
P=Path(__file__).resolve().parent
AC=P.parent/'revival_ac'
sys.path.insert(0,str(AC))
import train as b
RESULTS=AC/'results'

def policy(seed,file):
    p=b.Policy(seed)
    with np.load(RESULTS/f'seed{seed}-{file}.npz') as z:p.w=[z[f'w{i}'] for i in range(4)]
    return p

def states(root,seq):
    out=[root]
    for a in seq:
        out.append(int(b.T[out[-1],a]));assert out[-1]>=0
    return out

def erase(st,ac):
    path=[st[0]];ix={st[0]:0};edges=[];edge_ids=[]
    for j,(s,a) in enumerate(zip(st[1:],ac)):
        if s in ix:
            k=ix[s]
            for rem in path[k+1:]:del ix[rem]
            del path[k+1:];del edges[k:];del edge_ids[k:]
        else:
            ix[s]=len(path);path.append(s);edges.append(a);edge_ids.append(j)
    return path,edges,edge_ids

def nll(p,s,a):
    if not a:return None
    v=p.probs(np.asarray(s[:-1],np.int32))[np.arange(len(a)),np.asarray(a)]
    return float(-np.log(np.maximum(v,1e-30)).mean())
def metrics(old,new,root,pr,failed,suf):
    st=states(root,pr+suf);dep=len(pr);pst=st[:dep+1]
    oldst=states(root,failed)
    assert b.replay(b.ST[root],pr+suf,11)==b.ST[st[-1]] and b.L[st[-1]]==2
    pp,pa,pi=erase(pst,pr)
    fp,fa,fi=erase(st,pr+suf)
    preserved=sum(i<dep for i in fi)
    firstdiff=next((i for i,(a,c) in enumerate(zip(failed[dep:],suf)) if a!=c),min(len(failed)-dep,len(suf)))
    return dict(root=root,depth=dep,raw_prefix=len(pr),simple_prefix=len(pa),simple_full=len(fa),preserved_prefix_edges=preserved,all_retained=(preserved==len(pa) and len(pa)>0),returned_to_root=root in st[dep+1:],prefix_backtrack=any(v in pst[:-1] for v in st[dep+1:]),first_diff=firstdiff,suffix_len=len(suf),goal_distance=int(b.D[st[dep]]),root_distance=int(b.D[root]),old_prefix_nll=nll(old,pst,pr),new_prefix_nll=nll(new,pst,pr),old_simple_prefix_nll=nll(old,pp,pa),new_simple_prefix_nll=nll(new,pp,pa),old_suffix_nll=nll(old,st[dep:],suf),new_suffix_nll=nll(new,st[dep:],suf),old_path_repeats=len(oldst)-len(set(oldst)),prefix_peak=int(max(b.L[pst])),suffix_peak=int(max(b.L[st[dep:]])),prefix_entry=bool(any(b.LOW[pst]>=0)),suffix=suf,simple_path=fp,simple_actions=fa,archived_simple_prefix=pp,archived_simple_actions=pa)

def worker(seed):
    data=json.loads((RESULTS/f'fixed_bank_seed{seed}.json').read_text())['rows']
    old=policy(seed,'common');results=[]
    for arm,file in [('repeat','common'),('ordinary-final','ordinary-then-ordinary'),('branch-full-norm-final','branch-full-norm-then-ordinary'),('adaptive-full-norm-final','adaptive-full-norm-then-ordinary')]:
        new=policy(seed,file);rng=np.random.default_rng(seed+654321);mismatch=0;out=[]
        for start in range(0,len(data),8):
            g=data[start:start+8]
            roots=np.repeat([r['root'] for r in g],32).astype(np.int32);starts=np.repeat([r['state'] for r in g],32).astype(np.int32)
            prefixes=[r['prefix'] for r in g for _ in range(32)]
            q=b.rollout([new],roots,starts,prefixes,64,rng)
            for gi,r in enumerate(g):
                sl=slice(gi*32,(gi+1)*32);win=int(q['won'][sl].sum());mismatch+=win!=r['eval'][arm]['wins']
                if r['eval']['first']['wins']!=0 or not win:continue
                wins=np.flatnonzero(q['won'][sl])+gi*32
                row=[]
                for j in wins:
                    suf=q['AC'][:,j][q['AC'][:,j]>=0].tolist()
                    v=metrics(old,new,r['root'],r['prefix'],r['failed_path'],suf)
                    row.append(v)
                out.append(dict(index=start+gi,label=r['label'],wins=win,first=row[0],all=row))
        results.append(dict(seed=seed,arm=arm,mismatch=mismatch,rows=out))
    (P/f'seed{seed}.json').write_text(json.dumps(results,separators=(',',':')))
    print('done',seed,[(r['arm'],r['mismatch'],len(r['rows'])) for r in results],flush=True)
def main():
    b.CAP=11;b.ST,b.T,b.L=b.graph(11);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,11);b.F=b.encode(b.ST)
    assert hashlib.sha256(b.T.tobytes()).hexdigest()==json.loads((RESULTS/'bank.json').read_text())['transition_sha256']
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as pool:list(pool.map(worker,range(42,46)))
    # human-readable graph coordinates for example rendering
    data=[a for s in range(42,46) for a in json.loads((P/f'seed{s}.json').read_text())]
    ids={i for arm in data for r in arm['rows'] for v in r['all'] for i in v['simple_path']+v['archived_simple_prefix']}
    (P/'states.json').write_text(json.dumps({i:[w.decode() for w in b.ST[i]] for i in ids}))
if __name__=='__main__':main()
