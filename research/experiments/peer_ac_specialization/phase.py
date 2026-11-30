from baseline import *
from gradient import projected_train

def phase_projected(policy,archive,seed,start,end,arm,H=64,groups=8,group=32):
    rng=np.random.default_rng(seed+700003+start)
    roots_h=[t['root'] for t in BANK if t['split']=='train' and t['label']!='moderate']
    roots_m=[t['root'] for t in BANK if t['split']=='train' and t['label']=='moderate']
    totals=defaultdict(int); logs=[]
    for u in range(start,end):
        # Deterministic shared task schedule regardless of outcomes or treatment.
        task_rng=np.random.default_rng(seed*100003+u)
        grp_roots=task_rng.choice(roots_h,groups//2).tolist()+task_rng.choice(roots_m,groups//2).tolist()
        roots=np.repeat(grp_roots,group).astype(np.int32)
        starts=roots.copy(); prefixes=[[] for _ in roots]; branched=np.zeros(groups,bool)
        if arm=='branch':
            # Half of each difficulty class gets a root-conditioned random native snapshot.
            for g in [0,1,groups//2,groups//2+1]:
                root=grp_roots[g]; q=archive.data[root]
                if q:
                    s,pr=q[rng.integers(len(q))]; starts[g*group:(g+1)*group]=s
                    prefixes[g*group:(g+1)*group]=[pr]*group;branched[g]=True
        r=rollout([policy],roots,starts,prefixes,H,rng,label=arm)
        S,AC,rew=r['S'],r['AC'],r['R']
        adv=np.zeros_like(rew)
        ret=np.cumsum(rew[::-1],axis=0)[::-1]
        for g in range(groups):
            sl=slice(g*group,(g+1)*group)
            v=ret[:,sl]
            # subtract per-start group mean across all episodes; no distance/length reward except shaped arm.
            adv[:,sl]=v-v.mean(axis=1,keepdims=True)
            if np.any(v[0]!=v[0,0]):totals['mixed_groups']+=1
        active=S>=0
        updated,diag=projected_train(policy,S[active],AC[active],adv[active],np.broadcast_to(roots,S.shape)[active],np.random.default_rng(seed*100003+u+901312))
        for key,val in diag.items():totals[key]+=val
        totals['updates']+=int(updated); totals['padded_slots']+=H*len(roots); totals['active_calls']+=int(r['calls'])
        totals['successes']+=int(r['won'].sum());totals['replay_moves']+=r['replay_moves']
        totals['restored_prefix_moves']+=sum(map(len,prefixes));totals['primitive_proposal_calls']+=r['calls']
        isbranch=np.repeat(branched,group)
        totals['branch_episodes']+=int(isbranch.sum());totals['branch_success']+=int((isbranch&r['won']).sum())
        hard=np.arange(len(roots))<len(roots)//2
        totals['hard_root_success']+=int((hard&~isbranch&r['won']).sum())
        totals['moderate_root_success']+=int((~hard&~isbranch&r['won']).sum())
        # Archive uniformly-selected positive-depth snapshots from failed root episodes only.
        for i in np.flatnonzero(~r['won'] & ~isbranch):
            # one uniformly selected snapshot per failed root rollout; reservoir across such proposals.
            dep=int(rng.integers(1,H))
            if S[dep,i]>=0: archive.put(int(roots[i]),int(S[dep,i]),AC[:dep,i].tolist(),rng)
        if (u+1)%100==0:
            logs.append({'update':u+1,**totals})
    return dict(totals),logs
