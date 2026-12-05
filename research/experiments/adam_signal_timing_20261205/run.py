"""Prospective two-phase native corridor intervention, no training."""
from pathlib import Path
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import corridor as c

TICKS = (12, 18, 24, 32)
KEYS = ('self', 'near', 'obs', 'bias', 'out')
SCRATCH = Path('/scratch/memoozd/rrl')
HIST = SCRATCH / 'snapshot-coast-20261130-d520eca/reference'
SAME = SCRATCH / 'snapshot-research-20261130-cd09479/snapshot_exact_retention'
DIRECT = SCRATCH / 'fragility-panel-20261130-5c6529e/fragility_full_corridor'
VARIANTS = ('base','far','reverse','decoy','perm')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def phash(weights):
    return hashlib.sha256(b''.join(weights[k].tobytes() for k in KEYS)).hexdigest()


def prepare():
    dest = Path('weights')
    dest.mkdir(exist_ok=True)
    inventory = {}
    def save(name, seed, P, source, expected):
        P = {k:np.asarray(P[k], np.float32) for k in KEYS}
        assert phash(P) == expected
        np.savez_compressed(dest / name, **P)
        inventory[name] = dict(seed=seed, source=str(source), input_sha256=digest(source),
                               parameter_hash=expected)
    expectations = json.loads(Path('expected.json').read_text())
    for name, spec in expectations.items():
        history, cap = name.split('@')
        seed = int(history.rsplit('-',1)[1])
        cap = int(cap)
        source = HIST / (history + '.npz')
        assert digest(source) == spec['file']
        with np.load(source) as f:
            P,m,v = [{k:f[f'{field}_{k}'][(cap-100)//25].copy() for k in KEYS}
                     for field in ('P','m','v')]
        save(name+'-pre',seed,P,source,spec['states'][0])
        zero = {k:np.zeros_like(w) for k,w in P.items()}
        for i in range(1,21):
            assert c.update(P,m,v,zero,cap+i,.003) == 0
        save(name+'-post',seed,P,source,spec['states'][1])
    for name, loc, hashes in [('direct',DIRECT,None),('spill',SAME,{
              'fork-42':'a53e67b9d16c14ead163295ca804e6ce6e2b2af8c4c355da0c61abc1c5db4dec',
              'fixed-momentum-only-42':'fba8279172b7c3ed8248a467aa440247e86b7016377f026905349f191abf72b7'})]:
        manifests = {line.split(maxsplit=1)[1].lstrip('*'):line.split()[0]
                     for line in (loc/'results.sha256').read_text().splitlines()}
        def fetch(stem):
            src = loc/'results'/(stem+'.json')
            assert digest(src) == manifests['results/'+src.name]
            if hashes:
                assert digest(src) == hashes[stem]
            return src,json.loads(src.read_text())
        if name=='spill':
            for stage,stem in [('pre','fork-42'),('post','fixed-momentum-only-42')]:
                src,doc=fetch(stem)
                P={k:np.asarray(v,'f') for k,v in doc['weights'].items()}
                save('spill-42-'+stage,42,P,src,phash(P))
        else:
            for mode in ('long-budget','short-noise'):
                for seed in (42,43,44,45):
                    stem=f'{mode}-{seed}'
                    src,doc=fetch(stem)
                    for stage,w in [('pre',doc['endpoint_weights']),('post',doc['fragility']['coast']['weights'])]:
                        P={k:np.asarray(v,'f') for k,v in w.items()}
                        save(stem+'-'+stage,seed,P,src,phash(P))
    Path('inventory.json').write_text(json.dumps(inventory,indent=2))
    print('snapshot count',len(inventory),flush=True)


def panel(seed, n):
    rng=np.random.default_rng(seed)
    out={v:[] for v in VARIANTS}; distances=[]
    for _ in range(n):
        lengths=rng.integers(4,8,6); target=int(rng.integers(3,7))
        parent=(target-1)//2
        remote=5 if parent==1 else 3
        sibling=target+1 if target%2 else target-1
        permutations=[rng.permutation(1+sum(lengths)) for _ in range(2)]
        flips=rng.integers(2,size=3)
        distances.append([lengths[parent-1]+lengths[target-1],lengths[target-1]])
        for variant in VARIANTS:
            lens=lengths.copy()
            if variant in ('far','reverse','decoy'):
                offset=-2 if variant=='reverse' else 2
                lens[(sibling if variant=='decoy' else target)-1]+=offset
                lens[remote-1]-=offset
            assert sum(lens)==sum(lengths) and min(lens)>=2
            perm=permutations[int(variant=='perm')]
            adj=[[] for _ in perm]; options={int(perm[i]):[] for i in range(3)}
            new=7
            for child in range(1,7):
                anc=(child-1)//2
                nodes=[anc,*range(new,new+lens[child-1]-1),child]
                new+=lens[child-1]-1
                nodes=[int(perm[i]) for i in nodes]
                options[nodes[0]].append(nodes[1:])
                for a,b in zip(nodes,nodes[1:]):
                    adj[a].append(b);adj[b].append(a)
            for i,flip in enumerate(flips):
                if flip: options[int(perm[i])].reverse()
            board=c.Board(adj,int(perm[0]),int(perm[target]),options,tuple(int(perm[i]) for i in range(3,7)),2)
            out[variant].append(board)
    return out,np.asarray(distances)


def propagate(P,nb,mask,x,end):
    valid=x[:,:,0,None]; bx=x@P['obs']+P['bias']
    h=np.zeros((*x.shape[:2],len(P['out'])),'f')
    for t in range(1,end+1):
        h=np.tanh(h@P['self']+c.gather(h,nb,mask)@P['near']+bx)*valid
        yield t,h


def native(P,boards,times,parity=False):
    times=sorted(set(times)); out=[]; branch_ids=[]
    for lo in range(0,len(boards),32):
        bs=boards[lo:lo+32]; rows=np.arange(len(bs)); nb,mask,x=c.pack(bs)
        pos=[b.root for b in bs]
        route=[[] for b in bs]; cond=[];branch=[]
        for _ in range(2):
            candidates=np.asarray([[p[0] for p in b.options[k]] for b,k in zip(bs,pos)])
            choices=np.array([c.true_next(b,k) for b,k in zip(bs,pos)])
            a=x.copy();a[rows,pos,2]=1
            scores=[]
            for t,h in propagate(P,nb,mask,a,max(times)):
                if t in times:
                    logits=h[rows[:,None],candidates]@P['out']
                    logits-=logits.max(axis=1,keepdims=True)
                    prob=np.exp(logits);prob/=prob.sum(axis=1,keepdims=True)
                    scores.append(prob[rows,choices])
            cond.append(np.stack(scores));branch.append(choices)
            paths=[b.options[k][ac] for b,k,ac in zip(bs,pos,choices)]
            for tr,p in zip(route,paths):tr.extend(p)
            pos=[p[-1] for p in paths]
        assert all(c.explicit_replay(b,tr) for b,tr in zip(bs,route))
        out.append(np.stack(cond,axis=-1));branch_ids.append(np.stack(branch,axis=-1))
    q=np.concatenate(out,axis=1); ac=np.concatenate(branch_ids)
    if parity:
        v=c.evaluate(P,boards[:8],18)
        assert abs(v['exact_mean_success']-np.prod(q[times.index(18),:8],axis=-1).mean())<2e-6
    return q,ac


def fixture(P):
    qs=[];projections=[];cost=0
    for d in range(2,17):
        adj=[[] for _ in range(1+d+12)];next_id=1
        for length in (d,6,6):
            prev=0
            for _ in range(length):
                adj[prev].append(next_id);adj[next_id].append(prev);prev=next_id;next_id+=1
        b=c.Board(adj,0,d,{},(),1)
        nb,mask,x=c.pack([b,b]);x[:,0,2]=1;x[1,:,1]=0
        st=[]; effects=[]
        for t,h in propagate(P,nb,mask,x,max(TICKS)):
            if t in TICKS:
                logits=h[:,[1,d+1]]@P['out']
                p=np.exp(logits[0]-np.max(logits[0]))
                st.append(p[0]/p.sum());effects.append(logits[0]-logits[1])
        cost+=2*len(adj)*max(TICKS);qs.append(st);projections.append(effects)
    return np.asarray(qs).T,np.array(projections),cost


def predict(name,P):
    qs,projections,cost=fixture(P)
    _,d=panel(25120501,128)
    pre=qs[:,d-2];post=qs[:,d]
    forecast=post.prod(axis=2)-pre.prod(axis=2)
    cb,_=panel(25120502,128)
    costs=np.array([len(b.adj)*2*2*max(TICKS) for b in cb['base']])
    n=int((costs.cumsum()<=cost).sum())
    assert n>=2
    a,_=native(P,cb['base'][:n],(*TICKS,*(t-2 for t in TICKS)))
    b,_=native(P,cb['far'][:n],TICKS)
    a=a.prod(axis=-1);b=b.prod(axis=-1)
    np.savez_compressed(Path('predictions')/name,forecast=forecast,fixture_cond=qs,
                        fixture_goal_projections=projections,cost=cost,behavior_cost=costs[:n].sum(),
                        cal_delta=(b-a[1::2])[:,:n],cal_prior=a[1::2,:n],
                        cal_slope=(a[::2]-a[1::2])[:,:n],cal_n=n)


def evaluate(name,P):
    pred=np.load(Path('predictions')/(name+'.npz')); panel_data,_=panel(25120501,128)
    times=sorted((*TICKS,*(t-2 for t in TICKS))); data={};active=0
    for key in VARIANTS:
        b=panel_data[key]
        q,ac=native(P,b,times,parity=key=='base')
        data[key]=q[1::2];data['action_order']=ac
        if key=='base':data['earlier']=q[::2]
        active+=2*max(TICKS)*sum(len(bb.adj) for bb in b)
    assert np.array_equal(data['base'],data['perm'])
    short=c.bank(25120503,64,2,1,2);s,sa=native(P,short,[6])
    data['short']=s;data['short_action_order']=sa
    data['active_native_node_ticks']=active+12*sum(len(b.adj) for b in short)
    np.savez_compressed(Path('outcomes')/name,**data)


def worker(args):
    mode,name=args
    with np.load(Path('weights')/(name+'.npz')) as f:P={k:f[k] for k in KEYS}
    if mode=='predict':predict(name,P)
    else:evaluate(name,P)
    return name


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prepare':prepare()
    else:
        dest=Path('predictions' if mode=='predict' else 'outcomes');dest.mkdir(exist_ok=True)
        names=sorted(json.loads(Path('inventory.json').read_text()))
        with ProcessPoolExecutor(max_workers=min(78,len(names))) as pool:
            for result in pool.map(worker,[(mode,n) for n in names]):pass
        print(mode,len(names),flush=True)
