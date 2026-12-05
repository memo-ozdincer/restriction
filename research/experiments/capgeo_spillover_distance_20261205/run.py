#!/usr/bin/env python3
"""Paired graph relocation and frozen prediction on disjoint calibration/heldout graphs."""
import argparse,collections,concurrent.futures as cf,copy,hashlib,json,os,time
from pathlib import Path
import numpy as np
import corridor as c

TICKS=np.array([8,12,16,20,24,32,48,64])
K=4
A='calibration'
B='heldout'
SEEDS={A:706501,B:706502}
COUNTS={A:64,B:128}
ARMS=('base','target','decoy','irrelevant','relabel')
MAX=int(TICKS[-1])

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def make_family(rng):
    # Fixed complete binary skeleton ids 0...6, random target, randomized action ordering.
    target=int(rng.integers(3,7)); parent=(target-1)//2; wrong_parent=3-parent
    donor_leaf=int(rng.choice([2*wrong_parent+1,2*wrong_parent+2]))
    irrelevant_leaf=4*wrong_parent+3-donor_leaf  # sum of two child ids
    true_leaf=target
    decoy_leaf=4*parent+3-target
    opts={}; nex=7
    for j in range(3):
        paths=[]
        for child in (2*j+1,2*j+2):
            length=int(rng.integers(7,9) if child==donor_leaf else rng.integers(4,7))
            paths.append(list(range(nex,nex+length-1))+[child]);nex+=length-1
        if rng.integers(2):paths.reverse()
        opts[j]=paths
    pidx=lambda choice,child: next((j,i) for j,paths in choice.items() for i,p in enumerate(paths) if p[-1]==child)
    j_d,i_d=pidx(opts,donor_leaf)
    baseperm=rng.permutation(nex)
    def board(options,perm):
        adj=[[] for _ in range(nex)]
        for j,paths in options.items():
            for path in paths:
                prev=j
                for ix in path:
                    adj[prev].append(ix);adj[ix].append(prev);prev=ix
        adj2=[[] for _ in adj]
        for j,nbs in enumerate(adj): adj2[int(perm[j])]=[int(perm[n]) for n in nbs]
        opt2={int(perm[j]):[[int(perm[x]) for x in path] for path in ps] for j,ps in options.items()}
        return c.Board(adj2,int(perm[0]),int(perm[target]),opt2,tuple(int(perm[l]) for l in range(3,7)),2)
    rr={'base': board(opts,baseperm),'relabel':board(opts,rng.permutation(nex))}
    for key,recipient in [('target',true_leaf),('decoy',decoy_leaf),('irrelevant',irrelevant_leaf)]:
        new=copy.deepcopy(opts);path=new[j_d][i_d];moved=path[-K-1:-1]
        assert len(moved)==K and moved[0]!=path[0]
        new[j_d][i_d]=path[:-K-1]+path[-1:]
        j,i=pidx(opts,recipient)
        new[j][i]=new[j][i][:-1]+moved+new[j][i][-1:]
        rr[key]=board(new,baseperm)
    return rr

def route(b):
    pos=b.root;acts=[];ds=[];trace=[]
    for _ in range(b.depth):
        tr=c.true_next(b,pos);acts.append(tr);p=b.options[pos][tr];trace+=p
        ds.append((pos,p[0],b.options[pos][1-tr][0]));pos=p[-1]
    assert pos==b.target and c.explicit_replay(b,trace)
    for j,p in enumerate(b.options[b.root]):
        for k,pp in enumerate(b.options[p[-1]]):
            assert c.explicit_replay(b,p+pp)==(j==acts[0] and k==acts[1])
    return acts,ds,trace

def distances(b):
    dist={b.target:0};front=[b.target]
    for i in front:
        for j in b.adj[i]:
            if j not in dist:dist[j]=dist[i]+1;front.append(j)
    assert len(dist)==len(b.adj)
    return dist

def bank(phase):
    rng=np.random.default_rng(SEEDS[phase]);families=[make_family(rng) for _ in range(COUNTS[phase])]
    records=[]
    for f in families:
        a,d,tr=route(f['base']);n=len(f['base'].adj);db=distances(f['base'])
        for arm,g in f.items():
            aa,dd,tt=route(g);dg=distances(g)
            assert len(g.adj)==n and aa==a
            assert len(tt)==len(tr)+(K if arm=='target' else 0)
            assert all(0<len(q)<=3 for q in g.adj) and sum(map(len,g.adj))==2*(n-1)
            if arm!='relabel':
                assert dd==d and g.root==f['base'].root and g.target==f['base'].target
                for (pos,targ,wrong) in dd:
                    assert dg[pos]-db[pos]==(K if arm=='target' else 0)
                    assert dg[targ]-db[targ]==(K if arm=='target' else 0)
                    assert dg[wrong]-db[wrong]==(K if arm=='target' else 0)
        records.append({'families':{arm:dict(adj=g.adj,root=g.root,target=g.target,options=g.options) for arm,g in f.items()}})
    out={arm:[f[arm] for f in families] for arm in ARMS}
    return out,hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def sigmoid(z):
    return 1/(1+np.exp(-np.clip(z.astype('d'),-80,80)))

def native(P,boards,goal=True):
    """Native h=0 reset at both decisions; all ticks, actual target/decoy logits."""
    B=len(boards); nb,mask,x=c.pack(boards); pos=np.array([q.root for q in boards]);rows=np.arange(B)
    valid=x[:,:,0,None]; all_l=[]; all_p=[];all_g=[]
    for _ in range(2):
        true=np.array([c.true_next(q,int(j)) for q,j in zip(boards,pos)])
        cand=np.asarray([[p[0] for p in q.options[int(j)]] for q,j in zip(boards,pos)])
        tar=cand[rows,true];bad=cand[rows,1-true];h=np.zeros((*x.shape[:2],len(P['out'])),'f')
        arr=x.copy();arr[rows,pos,2]=1
        if not goal:arr[:,:,1]=0
        bx=arr@P['obs']+P['bias'];ls=[];ps=[];gs=[]
        for t in range(MAX+1):
            if t:
                h=np.tanh(h@P['self']+c.gather(h,nb,mask)@P['near']+bx)*valid
            logits=h[rows[:,None],cand]@P['out'];ordered=logits[rows[:,None],np.stack([true,1-true],axis=1)]
            probs=np.exp(logits-logits.max(1,keepdims=True));probs/=probs.sum(1,keepdims=True)
            ls.append(ordered);ps.append(probs[rows,true]);gs.append(logits.argmax(1)==true)
        all_l.append(ls);all_p.append(ps);all_g.append(gs)
        pos=np.array([q.options[int(j)][a][-1] for q,j,a in zip(boards,pos,true)])
    assert np.array_equal(pos,[q.target for q in boards])
    l=np.array(all_l);p=np.asarray(all_p,dtype='d');g=np.array(all_g)
    assert np.max(np.abs(sigmoid(l[...,0]-l[...,1])-p))<2e-6
    return {'l':l,'p':p,'g':g,'valid_node_ticks':2*MAX*sum(len(q.adj) for q in boards),'padded_node_ticks':2*MAX*B*nb.shape[1]}

def joint(a):return np.prod(a,axis=0)

def load(path,block):
    d=json.loads(path.read_text())
    w=(d['weights'] if block=='snapshot' else d['endpoint_weights'] if block=='endpoint' else d['fragility'][block]['weights'])
    return {k:np.array(v,'f') for k,v in w.items()}

def enumerate_policies(snap,direct):
    items=[]
    for p in sorted(snap.glob('*.json')):
        if p.stem=='summary':continue
        seed=int(p.stem.rsplit('-',1)[-1]);items.append((f'snapshot_{p.stem}',p,'snapshot',seed))
    for p in sorted(direct.glob('*.json')):
        if p.stem=='summary':continue
        seed=int(p.stem.rsplit('-',1)[-1]);d=json.loads(p.read_text());assert len(d['fragility'])==3
        for kind in ['endpoint',*sorted(d['fragility'])]:items.append((f'direct_{p.stem}_{kind}',p,kind,seed))
    assert len(items)==108,len(items)
    return items

def worker(args):
    phase, item, out=args
    name,path,block,seed=item;d=out/phase;st=time.monotonic()
    P=load(path,block);boards,b_hash=bank(phase);r={'name':name,'seed':seed,'source':str(path),'sha256':digest(path),'board_sha256':b_hash}
    arr={}
    if phase==A:
        a=native(P,boards['base']);b=native(P,boards['base'],False);e=native(P,boards['target'])
        assert len({q['padded_node_ticks'] for q in [a,b,e]})==1
        la,lb=a['l'],b['l'];da=la-lb
        lbnow=np.take(lb,TICKS,axis=1);danow=np.take(da,TICKS,axis=1);dapast=np.take(da,TICKS-K,axis=1)
        base=joint(a['p']).mean(1)
        margin=lbnow[...,0]-lbnow[...,1]+dapast[...,0]-dapast[...,1]
        assert margin.shape==(2,len(TICKS),len(boards['base']))
        pred=joint(sigmoid(margin)).mean(1)-base[TICKS]
        r['predictions']=dict(mechanistic=pred.tolist(),time_shift=(base[TICKS-K]-base[TICKS]).tolist(),direct_calibration=(joint(e['p'])[TICKS].mean(1)-base[TICKS]).tolist(),topology=[-1.]*len(TICKS),
                              initial_margin=[float(np.sign((la[:,TICKS[0],:,0]-la[:,TICKS[0],:,1]).mean()))]*len(TICKS))
        r['signal']={'target_delay':(danow[...,0]-dapast[...,0]).mean(2).tolist(),'decoy_delay':(danow[...,1]-dapast[...,1]).mean(2).tolist()}
        for key,x in [('base',a),('no_goal',b),('target',e)]:
            for k in ['l','p','g']:arr[key+'_'+k]=x[k]
        r['work']={key:[x['valid_node_ticks'],x['padded_node_ticks']] for key,x in [('base',a),('no_goal',b),('target',e)]}
    else:
        z={arm:native(P,bs) for arm,bs in boards.items()}
        for arm,x in z.items():
            for k in ['l','p','g']:arr[arm+'_'+k]=x[k]
        means={arm:joint(x['p'])[TICKS].mean(1).tolist() for arm,x in z.items()}
        r['outcomes']=means
        r['greedy']={arm:np.all(x['g'],axis=0)[TICKS].sum(1).tolist() for arm,x in z.items()}
        r['conditional']={arm:x['p'][:,TICKS,:].mean(2).tolist() for arm,x in z.items()}
        r['work']={arm:[x['valid_node_ticks'],x['padded_node_ticks']] for arm,x in z.items()}
        assert len({tuple(v) for v in r['work'].values()})==1
        r['relabel_max_per_board']=float(np.abs(joint(z['base']['p'])-joint(z['relabel']['p'])).max())
    r['seconds']=time.monotonic()-st
    (d/(name+'.json')).write_text(json.dumps(r,separators=(',',':'))+'\n')
    np.savez_compressed(d/(name+'.npz'),**arr)
    print(phase,name,r['seconds'],flush=True)
    return name

def parity(snap,direct,out):
    # Authenticate original mechanism and direct-selectivity controls independent of new edits.
    cases=[(snap/'fork-42.json','snapshot',88131,0.999),(snap/'fixed-momentum-only-42.json','snapshot',88131,0.487)]
    rs=[]
    for p,key,seed,approx in cases:
        P=load(p,key);bs=c.bank(seed,64,2,4,6);a=native(P,bs)
        full=joint(a['p'])[18].mean()
        actual=c.evaluate(P,bs,18)['exact_mean_success']
        assert abs(full-actual)<2e-6 and abs(full-approx)<.002
        rs.append(dict(path=str(p),sha256=digest(p),full=float(full),stock=actual))
    for p in sorted(direct.glob('*.json')):
        if p.stem=='summary':continue
        P=load(p,'endpoint');bs=c.bank(18103,64,2,4,6);a=native(P,bs)
        stock=c.evaluate(P,bs,18)['exact_mean_success'];full=joint(a['p'])[18].mean()
        assert abs(stock-full)<2e-6
        rs.append(dict(path=str(p),sha256=digest(p),full=float(full),stock=stock))
    (out/'parity.json').write_text(json.dumps(rs,indent=2)+'\n')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=(A,B),required=True);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--direct',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--workers',type=int,default=64);a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    if a.phase==A:parity(a.snapshot,a.direct,a.out)
    else:
        h=json.loads((a.out/'predictions_pre_eval.json').read_text())
        assert len(h)==108
        assert all(digest(a.out/A/(name+'.json'))==sha for name,sha in h.items())
    d=a.out/a.phase;d.mkdir(exist_ok=False)
    items=enumerate_policies(a.snapshot,a.direct)
    with cf.ProcessPoolExecutor(max_workers=a.workers) as pool:
        names=list(pool.map(worker,[(a.phase,i,a.out) for i in items]))
    if a.phase==A:
        (a.out/'predictions_pre_eval.json').write_text(json.dumps({name:digest(d/(name+'.json')) for name in sorted(names)},indent=2)+'\n')
if __name__=='__main__':main()
