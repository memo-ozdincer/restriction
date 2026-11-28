"""Small terminal-only REINFORCE experiment; no external models."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import itertools
import json
from pathlib import Path
import time

import numpy as np

N, T, G, CUT = 4, 8, 4, 3
EVENT = 3*N + N*N
D = N + N*N + T*EVENT
ALL = np.array(list(itertools.permutations(range(N))), dtype=np.int64)
def parity(perm):
    return sum(int(perm[i]>perm[j]) for i in range(N) for j in range(i+1,N))%2

TRAIN = ALL[np.array([parity(p)==0 for p in ALL])]
TEST = ALL[np.array([parity(p)==1 for p in ALL])]
EYE = np.eye(N, dtype=np.float32)
MODES = tuple((view, sampler) for view in ('slot','identity') for sampler in ('independent','branch'))


def init(rng, hidden):
    return dict(w1=rng.normal(0, 1/np.sqrt(D), (D,hidden)).astype(np.float32),
                b1=np.zeros(hidden, np.float32),
                w2=rng.normal(0, 1/np.sqrt(hidden), (hidden,N)).astype(np.float32),
                b2=np.zeros(N,np.float32))


def sample_tasks(chemistries, batch, rng, branch):
    assert batch % G == 0
    maps = np.repeat(chemistries[rng.integers(len(chemistries),size=batch//G)],G,axis=0)
    targets = rng.integers(N,size=(batch,T))
    orders = np.argsort(rng.random((batch,T,N)),axis=-1)
    uniforms = rng.random((batch,T))
    if branch:
        for a in (targets,orders,uniforms):
            a[:, :CUT] = np.repeat(a[::G,:CUT],G,axis=0)
    return maps,targets,orders,uniforms


def encode_input(target,order,history):
    b=len(target)
    return np.concatenate((EYE[target],EYE[order].reshape(b,-1),history.reshape(b,-1)),axis=1)


def event(target,order,chosen,outcome):
    return np.concatenate((EYE[target],EYE[order].reshape(len(target),-1),EYE[chosen],EYE[outcome]),axis=1)


def forward(x,w):
    h=np.tanh(x @ w['w1'] + w['b1'])
    logits=h @ w['w2'] + w['b2']
    p=np.exp(logits-logits.max(axis=1,keepdims=True))
    p/=p.sum(axis=1,keepdims=True)
    return h,p


def choose(p,u):
    return np.minimum((u[:,None]>=p.cumsum(axis=1)).sum(1),N-1)


def scalar_verify(m,targets,orders,actions,view):
    # Independent semantics using Python dictionaries/lists, not onehots.
    chemistry={int(k):int(v) for k,v in enumerate(m)}
    results=[]
    for target,order,chosen in zip(targets,orders,actions):
        label = int(order[chosen]) if view=='slot' else int(chosen)
        results.append(int(chemistry[label]==int(target)))
    return results


def rollout(w,tasks,view,grad=False,verify=False,branch=False):
    maps,targets,orders,uniforms=tasks
    b=len(maps)
    rows=np.arange(b)
    past=np.zeros((b,T,EVENT),np.float32)
    histories=[]
    labels=np.empty((b,T),dtype=np.int64)
    chosen_all=np.empty_like(labels)
    outcomes=np.empty_like(labels)
    hits=np.empty_like(labels)
    known=np.zeros_like(labels,dtype=bool)
    for t in range(T):
        order,target=orders[:,t],targets[:,t]
        x=encode_input(target,order,past)
        h,p=forward(x,w)
        action=choose(p,uniforms[:,t])
        if branch and t<CUT:
            assert np.all(action==np.repeat(action[::G],G))
        label=order[rows,action] if view=='slot' else action
        outcome=maps[rows,label]
        labels[:,t],chosen_all[:,t],outcomes[:,t]=label,action,outcome
        hits[:,t]=outcome==target
        known[:,t]=(outcomes[:,:t]==target[:,None]).any(axis=1)
        if grad: histories.append((x,h,p,action))
        past[:,t]=event(target,order,action,outcome)
    if verify:
        replay=np.array([scalar_verify(m,t,o,a,view) for m,t,o,a in zip(maps,targets,orders,chosen_all)])
        assert np.array_equal(hits,replay)
    results=stats(hits)
    results['previously_observed_target_cases']=int(known.sum())
    results['previously_observed_target_hits']=int(hits[known].sum())
    results['unobserved_target_cases']=int((~known).sum())
    results['unobserved_target_hits']=int(hits[~known].sum())
    # Distinct sampled prefixes, not duplicate replay slots.
    results['fresh_action_proposals']=b*T-(b-b//G)*CUT if branch else b*T
    results['primitive_transition_slots']=b*T
    results['verified_action_slots']=b*T if verify else 0
    if verify:
        unique=np.array([len(set(row)) for row in labels])
        results['label_counts']=np.bincount(labels.ravel(),minlength=N).tolist()
        results['mean_unique_labels']=float(unique.mean())
        results['all_labels_observed']=int((unique==N).sum())
        results['label_coverage_by_trial']=[float(np.mean([len(set(row[:t+1])) for row in labels])) for t in range(T)]
    if not grad: return results
    reward=hits.mean(1).astype(np.float32)
    group_reward=reward.reshape(-1,G).mean(1)
    base=(group_reward.sum()-group_reward)/(len(group_reward)-1)
    adv=reward-np.repeat(base,G)
    gradients={k:np.zeros_like(v) for k,v in w.items()}
    for x,h,p,a in histories:
        dl=-p.copy()
        dl[rows,a]+=1
        dl*=adv[:,None]/b
        gradients['w2']+=h.T@dl
        gradients['b2']+=dl.sum(0)
        dh=(dl@w['w2'].T)*(1-h*h)
        gradients['w1']+=x.T@dh
        gradients['b1']+=dh.sum(0)
    results['gradient_norm']=float(np.sqrt(sum((g*g).sum() for g in gradients.values())))
    results['different_group_returns']=int(np.sum(np.ptp(reward.reshape(-1,G),axis=1)>0))
    return results,gradients


def stats(hits):
    return dict(episodes=len(hits),hits=int(hits.sum()),perfect=int((hits.sum(1)==T).sum()),
                score=float(hits.mean()),trial_hits=hits.sum(0).tolist(),
                early=float(hits[:,:CUT].mean()),late=float(hits[:,CUT:].mean()))


def lookup_reference(tasks):
    maps,targets,orders,uniforms=tasks
    out=[]
    for m,tgt,order,u in zip(maps,targets,orders,uniforms):
        seen={}; hits=[]
        for t in range(T):
            known=[k for k,v in seen.items() if v==tgt[t]]
            unseen=[k for k in range(N) if k not in seen]
            if known: label=known[0]
            else:
                assert unseen
                label=unseen[min(int(u[t]*len(unseen)),len(unseen)-1)]
            obs=m[label]; seen[label]=obs; hits.append(int(obs==tgt[t]))
        out.append(hits)
    return stats(np.asarray(out))


def evaluate(w,view,seed,n):
    result={}
    for name,chem in [('fresh_train',TRAIN),('heldout',TEST)]:
        tasks=sample_tasks(chem,n,np.random.default_rng(seed),False)
        result[name]=rollout(w,tasks,view,verify=True)
        result[name]['lookup_reference']=lookup_reference(tasks)
    return result


def binding_probe(w,view,seed=567,per_pair=256):
    """Outcome-controlled valid one-event histories; no training use."""
    rng=np.random.default_rng(seed)
    n=per_pair*N*N
    target=np.repeat(np.arange(N),N*per_pair)
    label=np.tile(np.repeat(np.arange(N),per_pair),N)
    previous_target=rng.integers(N,size=n)
    previous_order=ALL[rng.integers(len(ALL),size=n)]
    current_order=ALL[rng.integers(len(ALL),size=n)]
    old_idx=label if view=='identity' else np.argmax(previous_order==label[:,None],axis=1)
    cur_idx=label if view=='identity' else np.argmax(current_order==label[:,None],axis=1)
    history=np.zeros((n,T,EVENT),np.float32)
    p=[]
    for offset in range(N):
        history[:,0]=event(previous_target,previous_order,old_idx,(target+offset)%N)
        _,q=forward(encode_input(target,current_order,history),w)
        p.append(q[np.arange(n),cur_idx])
    matching=p[0]; mismatching=np.mean(p[1:],axis=0)
    matrix=lambda a:a.reshape(N,N,per_pair).mean(2).tolist()
    # All current target × inventory order combinations without history.
    targets=np.repeat(np.arange(N),len(ALL)); orders=np.tile(ALL,(N,1))
    _,q=forward(encode_input(targets,orders,np.zeros((len(targets),T,EVENT),np.float32)),w)
    if view=='slot': q=np.take_along_axis(q,np.argsort(orders,axis=1),axis=1)
    no_history=q.reshape(N,len(ALL),N).mean(1)
    train_prior=(TRAIN[:,:,None]==np.arange(N)).mean(0).T
    test_prior=(TEST[:,:,None]==np.arange(N)).mean(0).T
    return dict(cases=n,forward_calls=n*N+len(targets),
                matching=float(matching.mean()),mismatching=float(mismatching.mean()),
                selective_delta=float((matching-mismatching).mean()),
                matching_target_by_label=matrix(matching),
                mismatching_target_by_label=matrix(mismatching),
                no_history_target_by_label=no_history.tolist(),
                exact_no_history_train_score=float((no_history*train_prior).sum()/N),
                exact_no_history_heldout_score=float((no_history*test_prior).sum()/N))


def train_one(args):
    view,sampler,seed,updates,batch,hidden,lr,eval_n,out=args
    start=time.monotonic()
    rng=np.random.default_rng(seed)
    w=init(rng,hidden)
    initial_hash=hashlib.sha256(b''.join(x.tobytes() for x in w.values())).hexdigest()
    first={k:np.zeros_like(v) for k,v in w.items()}; second={k:np.zeros_like(v) for k,v in w.items()}
    schedule=sorted(set([0,updates//4,updates//2,3*updates//4,updates]))
    checkpoints=[dict(update=0,evaluation=evaluate(w,view,seed+100000,eval_n),binding_probe=binding_probe(w,view))]
    totals=dict(hits=0,episodes=0,primitive_transition_slots=0,fresh_action_proposals=0,different_group_returns=0,nonzero_gradients=0)
    branch=sampler=='branch'; windows=[]
    accum=[]
    for i in range(1,updates+1):
        tasks=sample_tasks(TRAIN,batch,rng,branch)
        s,g=rollout(w,tasks,view,grad=True,branch=branch)
        for k in totals:
            totals[k]+=int(s['gradient_norm']>0) if k=='nonzero_gradients' else s[k]
        accum.append(s['score'])
        for k in w:
            first[k]=.9*first[k]+.1*g[k]
            second[k]=.999*second[k]+.001*g[k]*g[k]
            w[k]+=lr*(first[k]/(1-.9**i))/(np.sqrt(second[k]/(1-.999**i))+1e-8)
        if i in schedule:
            checkpoints.append(dict(update=i,evaluation=evaluate(w,view,seed+100000,eval_n)))
            windows.append(dict(update=i,score=float(np.mean(accum))))
            accum=[]
    checkpoints[-1]['binding_probe']=binding_probe(w,view)
    all_tasks=sample_tasks(ALL,eval_n,np.random.default_rng(seed+200000),False)
    all_eval=rollout(w,all_tasks,view,verify=True)
    all_eval['lookup_reference']=lookup_reference(all_tasks)
    result=dict(view=view,sampler=sampler,seed=seed,updates=updates,batch=batch,hidden=hidden,lr=lr,
                uniform_bijection_evaluation=all_eval,
                train_chemistries=TRAIN.tolist(),test_chemistries=TEST.tolist(),initial_hash=initial_hash,
                checkpoints=checkpoints,training_windows=windows,totals=totals,
                elapsed_s=time.monotonic()-start)
    name=f'{view}-{sampler}-{seed}'
    path=Path(out); path.mkdir(parents=True,exist_ok=True)
    (path/f'{name}.json').write_text(json.dumps(result,indent=2))
    np.savez_compressed(path/f'{name}.npz',**w)
    print(name,round(checkpoints[-1]['evaluation']['heldout']['score'],4),round(result['elapsed_s'],2),flush=True)
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--updates',type=int,default=2000)
    p.add_argument('--batch',type=int,default=128)
    p.add_argument('--hidden',type=int,default=48)
    p.add_argument('--lr',type=float,default=.003)
    p.add_argument('--eval-n',type=int,default=512)
    p.add_argument('--seeds',type=int,nargs='+',default=[42,43,44,45])
    p.add_argument('--workers',type=int,default=16)
    p.add_argument('--out',default='results')
    a=p.parse_args()
    assert a.batch%G==0 and a.batch>=2*G and a.eval_n%G==0 and a.updates>0
    jobs=[(v,m,s,a.updates,a.batch,a.hidden,a.lr,a.eval_n,a.out) for v,m in MODES for s in a.seeds]
    if a.workers==1: result=[train_one(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(a.workers,len(jobs))) as pool: result=list(pool.map(train_one,jobs))
    Path(a.out,'summary.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__': main()
