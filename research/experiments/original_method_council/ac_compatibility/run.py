import os
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'; os.environ['VECLIB_MAXIMUM_THREADS']='1'
import hashlib,json,sys,time
from collections import defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
AC=P.parent.parent/'revival_ac';sys.path.insert(0,str(AC))
import train as b

def apply(st, actions, cap=11):
    s=int(st); seq=[]
    for a in actions:
        s=int(b.T[s,a]);seq.append(int(a))
        if s<0:return False,False,len(seq),s
        if b.L[s]==2:return True,True,len(seq),s
    return False,True,len(seq),s

def batched(st, words, policy=None, rng=None):
    s=st.copy(); active=np.ones(len(s),bool); win=np.zeros(len(s),bool); illegal=np.zeros(len(s),bool); used=np.zeros(len(s),np.int16)
    for j in range(words.shape[1]):
        ix=np.flatnonzero(active)
        if not len(ix):break
        a=words[ix,j] if policy is None else b.sample(policy.probs(s[ix]),rng)
        s[ix]=b.T[s[ix],a]; used[ix]+=1
        bad=ix[s[ix]<0];illegal[bad]=True;active[bad]=False
        valid=ix[s[ix]>=0]; done=valid[b.L[s[valid]]==2];win[done]=True;active[done]=False
    return win,illegal,used,s

def main():
    start=time.time(); b.ST,b.T,b.L=b.graph(11); b.F=b.encode(b.ST); b.D=b.multi_dist(b.T,np.flatnonzero(b.L==2))
    digest=hashlib.sha256(b.T.tobytes()).hexdigest();assert digest==json.loads((AC/'results/bank.json').read_text())['transition_sha256']
    allout=[]
    for seed in range(42,46):
        rng=np.random.default_rng(seed+91683); pol=b.Policy(seed)
        with np.load(AC/'results'/f'seed{seed}-common.npz') as z:pol.w=[z[f'w{i}'] for i in range(4)]
        roots=defaultdict(dict)
        for row in json.loads((AC/'results'/f'fixed_bank_seed{seed}.json').read_text())['rows']:
            path=tuple(row['failed_path']); assert len(path)==64; roots[row['root']][path]=row['label']
        rows=[]
        for root, paths in roots.items():
            ws=np.asarray(list(paths),np.int32); n=len(ws)
            ss=np.empty((n,65),np.int32);ss[:,0]=root
            for t in range(64):ss[:,t+1]=b.T[ss[:,t],ws[:,t]];assert np.all(ss[:,t+1]>=0) and np.all(b.L[ss[:,t+1]]!=2)
            aa,bb=np.where(~np.eye(n,dtype=bool)); counters={v:dict(wins=0,illegal=0,calls=0) for v in ('cross','shuffle','fresh')}; examples=[]; tested=0;same=0
            for t in range(1,64):
                # Same-state joins are mathematically incapable of producing success here; count but exclude both arms equally.
                keep=ss[aa,t]!=ss[bb,t];same+=int((~keep).sum()); a,c=aa[keep],bb[keep]; tested+=len(a)
                if not len(a):continue
                tails=ws[c,t:].copy(); shuf=np.take_along_axis(tails,rng.random(tails.shape).argsort(axis=1),axis=1)
                for name,words,p in [('cross',tails,None),('shuffle',shuf,None),('fresh',tails,pol)]:
                    w,il,used,end=batched(ss[a,t],words,p,rng); v=counters[name];v['wins']+=int(w.sum());v['illegal']+=int(il.sum());v['calls']+=int(used.sum())
                    if name=='cross':
                        for j in np.flatnonzero(w):
                            seq=ws[a[j],:t].tolist()+tails[j,:used[j]].tolist(); assert b.replay(b.ST[root],seq,11)==b.ST[end[j]] and b.L[end[j]]==2
                            if len(examples)<3:
                                examples.append(dict(seam=t,source_a=ws[a[j]].tolist(),source_b=ws[c[j]].tolist(),state_a=[x.decode() for x in b.ST[ss[a[j],t]]],state_b=[x.decode() for x in b.ST[ss[c[j],t]]],source_a_end=[x.decode() for x in b.ST[ss[a[j],-1]]],source_b_end=[x.decode() for x in b.ST[ss[c[j],-1]]],combined=seq,goal=[x.decode() for x in b.ST[end[j]]]))
            rows.append(dict(root=root,words=[x.decode() for x in b.ST[root]],distance=int(b.D[root]),n_sources=n,tested=tested,same_state_excluded=same,metrics=counters,examples=examples))
        allout.append(dict(seed=seed,rows=rows));print(seed,[(r['root'],r['distance'],r['metrics']['cross']['wins']) for r in rows if r['metrics']['cross']['wins']],flush=True)
    (P/'results.json').write_text(json.dumps(dict(graph_sha256=digest,wall_seconds=time.time()-start,source_sha256={str(s):hashlib.sha256((AC/'results'/f'fixed_bank_seed{s}.json').read_bytes()).hexdigest() for s in range(42,46)},results=allout),indent=2))
if __name__=='__main__':main()
