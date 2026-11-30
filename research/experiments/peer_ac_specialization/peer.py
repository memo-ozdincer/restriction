"""Native verified successful snapshot bank, matched source identity controls."""
import argparse, copy, hashlib, json, time
from pathlib import Path
import numpy as np
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import baseline as b
from run import setup
from audit import policy,matrix,backward

SEEDS=[42,43,44,45]
N=256
H=64
PRE=600
POST=900
MODES=['own-matched','peer-matched']

def source_job(seed):
    pol=policy(seed,COMMON/f'seed{seed}-common.npz')
    rng=np.random.default_rng(104102+seed)
    rows=[]; counts={}
    for t in b.BANK:
        if t['split']!='train':continue
        root=t['root'];rs=np.full(N,root,np.int32)
        r=b.rollout([pol],rs,rs.copy(),[[] for _ in rs],H,rng)
        counts[root]=dict(n=N,successes=int(r['won'].sum()),active=r['calls'],replay_moves=r['replay_moves'])
        for i in np.flatnonzero(r['won']):
            acts=r['AC'][:,i];acts=acts[acts>=0].tolist()
            if len(acts)<2:continue
            dep=int(rng.integers(1,len(acts)))
            s=int(r['S'][dep,i])
            assert b.replay(b.ST[root],acts[:dep],b.CAP)==b.ST[s]
            rows.append(dict(seed=seed,root=root,state=s,depth=dep,prefix=acts[:dep],suffix=acts[dep:]))
    return dict(seed=seed,rows=rows,counts=counts,padded=N*len(counts)*H)

def matched(seed):
    own=defaultdict(lambda:defaultdict(list)); peers=defaultdict(lambda:defaultdict(list))
    for src in SOURCES:
        bank=own if src['seed']==seed else peers
        for row in src['rows']:bank[row['root']][row['depth']].append(row)
    match_o=defaultdict(dict);match_p=defaultdict(dict)
    rng=np.random.default_rng(227771+seed)
    support=[]
    for t in b.BANK:
        if t['split']!='train':continue
        root=t['root']
        for d in sorted(set(own[root])&set(peers[root])):
            xs,ys=own[root][d],peers[root][d]
            k=min(len(xs),len(ys))
            for a,z in [(match_o,xs),(match_p,ys)]:
                a[root][d]=[z[i] for i in rng.choice(len(z),size=k,replace=False)]
        support.append(dict(root=root,label=t['label'],own_count=sum(map(len,own[root].values())),peer_count=sum(map(len,peers[root].values())),matched_count=sum(map(len,match_o[root].values())),matched_depths=sorted(match_o[root]),peer_depths=sorted(peers[root])))
    return match_o,match_p,peers,support

def phase(pol,seed,start,end,mode,own,peers,available,r_archive,out):
    rng=np.random.default_rng(seed+700003+start)
    roots_h=[t['root'] for t in b.BANK if t['split']=='train' and t['label']!='moderate']
    roots_m=[t['root'] for t in b.BANK if t['split']=='train' and t['label']=='moderate']
    totals=Counter();logs=[];use_counts=Counter()
    for u in range(start,end):
        if u==PRE+600:
            pol.save(out/f'seed{seed}-{mode}-switch.npz')
        mode_now=mode if u<PRE+600 else 'ordinary-extra'
        task_rng=np.random.default_rng(seed*100003+u)
        grp_roots=task_rng.choice(roots_h,4).tolist()+task_rng.choice(roots_m,4).tolist()
        roots=np.repeat(grp_roots,32).astype(np.int32)
        starts=roots.copy();prefixes=[[] for _ in roots];branched=np.zeros(8,bool)
        for g in [0,1,4,5]:
            if mode_now=='ordinary-extra':continue
            root=grp_roots[g]
            bank=own[root] if mode_now=='own-matched' else peers[root]
            if not bank and mode_now=='peer-available':bank=available[root]
            if bank:
                drng=np.random.default_rng(seed*100003+u*17+g+282941)
                ds=sorted(bank)
                d=ds[drng.integers(len(ds))];row=bank[d][drng.integers(len(bank[d]))]
                assert row['depth']==d and len(row['prefix'])==d
                starts[g*32:(g+1)*32]=row['state']
                prefixes[g*32:(g+1)*32]=[row['prefix']]*32
                branched[g]=True
                use_counts[(row['seed'],d)]+=32
        r=b.rollout([pol],roots,starts,prefixes,H,rng)
        adv=np.zeros_like(r['R'])
        ret=np.cumsum(r['R'][::-1],axis=0)[::-1]
        for g in range(8):
            sl=slice(g*32,(g+1)*32);v=ret[:,sl]
            adv[:,sl]=v-v.mean(axis=1,keepdims=True)
            if np.any(v[0]!=v[0,0]):totals['mixed_groups']+=1
        active=r['S']>=0
        updated=pol.train(r['S'][active],r['AC'][active],adv[active])
        totals['updates']+=int(updated);totals['padded_slots']+=H*len(roots);totals['active_calls']+=r['calls'];totals['successes']+=int(r['won'].sum());totals['replay_moves']+=r['replay_moves'];totals['restored_prefix_moves']+=sum(map(len,prefixes))
        isbranch=np.repeat(branched,32)
        totals['branch_episodes']+=int(isbranch.sum());totals['branch_success']+=int((isbranch&r['won']).sum())
        # Preserve original ordinary RNG consumption and failed snapshots as baseline.
        for i in np.flatnonzero(~r['won'] & ~isbranch):
            dep=int(rng.integers(1,H))
            if r['S'][dep,i]>=0:r_archive.put(int(roots[i]),int(r['S'][dep,i]),r['AC'][:dep,i].tolist(),rng)
        if (u+1)%100==0:logs.append(dict(update=u+1,**totals))
    return dict(totals),logs,[dict(source=s,depth=d,n=n) for (s,d),n in sorted(use_counts.items())]

def worker(arg):
    seed,mode,out=arg
    start=time.monotonic()
    p=b.Policy(seed);ar=b.Reservoir();common,_=b.phase(p,ar,seed,0,PRE,'ordinary')
    saved=json.loads((COMMON/f'seed{seed}.json').read_text())
    assert p.digest()==saved['fork'],(p.digest(),saved['fork'])
    o,m,a,support=matched(seed)
    # Extra ordinary uses the original unmodified phase including inherited archive, not our variant.
    extra=int(np.ceil(next(s['padded'] for s in SOURCES if s['seed']==seed)/(8*32*64)))
    if mode=='ordinary-extra':
        totals,logs=b.phase(p,ar,seed,PRE,PRE+POST+extra,'ordinary');uses=[]
    else:
        totals,logs,uses=phase(p,seed,PRE,PRE+POST,mode,o,m,a,ar,out)
    prior=json.loads((PRIOR/f'seed{seed}-{mode}.json').read_text())
    assert logs[:6]==prior['logs'][:6], (seed,mode)
    p.save(out/f'seed{seed}-{mode}.npz')
    rows=b.evaluate([p],b.BANK,256,64,seed+888,keep=True)
    P=matrix(p);V=backward(P,b.L==2)[-1];E=backward(P,b.LOW>=0)[-1]
    exact=[dict(root=t['root'],split=t['split'],label=t['label'],success=float(V[t['root']]),entry=float(E[t['root']]),conditional=float(V[t['root']]/E[t['root']]) if E[t['root']]>0 else None) for t in b.BANK]
    switch=policy(seed,out/f'seed{seed}-{mode}-switch.npz')
    # Evaluate offline at both checkpoints using unchanged original policy.
    switch_rows=b.evaluate([switch],b.BANK,256,64,seed+888,keep=True)
    def full400(p):
        P=matrix(p);V=backward(P,b.L==2)[-1];E=backward(P,b.LOW>=0)[-1]
        ct={b.canon(b.ST[t['root']]):t for t in b.BANK if t['label']=='barrier'}
        return [dict(root=int(i),group=ct[b.canon(b.ST[i])]['pair'],split=ct[b.canon(b.ST[i])]['split'],representative=int(i)==ct[b.canon(b.ST[i])]['root'],success=float(V[i]),entry=float(E[i])) for i in np.flatnonzero((b.L==10)&(b.LOW<0))]
    d=dict(switch_evaluation=switch_rows,switch_full400=full400(switch),full400=full400(p),seed=seed,mode=mode,fork=saved['fork'],totals=totals,logs=logs,extra_updates=extra if mode=='ordinary-extra' else 0,source_padded=next(s['padded'] for s in SOURCES if s['seed']==seed),support=support,uses=uses,evaluation=rows,exact=exact,elapsed=time.monotonic()-start)
    (out/f'seed{seed}-{mode}.json').write_text(json.dumps(d,indent=2))
    return seed,mode,d['elapsed']

def main():
    global COMMON,SOURCES,PRIOR
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);ap.add_argument('--common',required=True,type=Path);ap.add_argument('--prior',required=True,type=Path);args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True);COMMON=args.common;PRIOR=args.prior
    h=setup();assert h==json.loads((COMMON/'metadata.json').read_text())['graph_sha256']
    SOURCES=json.loads((PRIOR/'source_bank.json').read_text())
    for src in SOURCES:
        for row in src['rows']:
            assert b.replay(b.ST[row['root']],row['prefix'],b.CAP)==b.ST[row['state']]
            result=b.replay(b.ST[row['state']],row['suffix'],b.CAP)
            assert b.length(result)==2 and result[0].lower()!=result[1].lower()
    print('source certificates reverified',sum(len(s['rows']) for s in SOURCES),flush=True)
    jobs=[(s,m,args.out) for s in SEEDS for m in MODES]
    with ProcessPoolExecutor(16,mp_context=get_context('fork')) as ex:
        for row in ex.map(worker,jobs):print('done peer',row,flush=True)

if __name__=='__main__':main()
