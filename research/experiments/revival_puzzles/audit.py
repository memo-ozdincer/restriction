import argparse,json,time,statistics,hashlib
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import run as r
import base as b

def summarize(domain,d,old=None):
    r.setup(domain);assert d['transition_hash']==hashlib.sha256(b.T.tobytes()).hexdigest();assert d['train']==b.TRAIN.tolist() and d['test']==b.TEST.tolist();assert not set(d['train'])&set(d['test'])
    train=set(d['train']);test=np.asarray(d['test']);same=test[b.D[test]<=max(b.D[b.TRAIN])];deep=test[b.D[test]>max(b.D[b.TRAIN])]
    common={a['seed']:a for a in d['common']};npre=d['pre'];npost=d['post'];bank_count=prefix_moves=rescued_count=0;rows=[];max_error=0;prior_common={}
    for s,c in common.items():
        assert c['result'][0]['padded']==npre*b.H*b.G*b.B
        if old:
            o=next(a for a in old['pre'] if a['seed']==s);prior_common[s]=dict(same_digest=c['fork']==o['digest'],max_probability_error=float(np.max(np.abs(np.asarray(c['values'])-o['values']))))
        for root,depth,st,path,w,n,last in c['bank']:
            assert root in train and depth==len(path) and depth<b.H and b.check(root,path)==b.ST[st] and not b.GOAL[st];bank_count+=1;prefix_moves+=len(path)
    for a in d['results']:
        s=a['seed'];assert a['fork']==common[s]['fork'];pol=b.Pol(s);pol.w=[np.asarray(w,dtype='f') for w in a['weights']];prob=b.exact(pol);err=float(np.max(np.abs(prob-a['values'])));max_error=max(max_error,err);assert err<1e-5
        first,second=a['first'],a['second'];total=Counter(first[0])+Counter(second[0]);assert total['padded']==npost*b.H*b.G*b.B
        assert total['mixed_revival']+total['zero_revival']+total['all_revival']==total['revival_groups']
        assert total['revival_hits']<=total['revival_groups']*b.B and total['prefix_gradient_tokens']<=total['restored_prefix_moves']
        for root,depth,st,path,w,n,last in a['bank']:
            assert root in train and depth==len(path) and depth<b.H and b.check(root,path)==b.ST[st] and not b.GOAL[st];bank_count+=1;prefix_moves+=len(path)
        repaired=Counter();depths=Counter();deadlocks=0;infeasible=0
        for stage in (first,second):
            t,_,rescues,select,ex=stage;assert sum(row[-1] for row in select)==t.get('revival_groups',0)
            assert sum(row[-1] for row in rescues)==t.get('revival_hits',0)
            for root,depth,st,w in rescues:
                assert root in train;repaired[(root,depth,st)]+=w
                assert b.D[st]>=0 and b.D[st]<=b.H-depth
            for root,depth,selection,n in select:depths[depth]+=n
            for root,depth,state,pre,su in ex:
                assert root in train and len(pre)==depth and len(pre+su)<=b.H;assert b.check(root,pre)==b.ST[state];assert b.GOAL[b.LOOKUP[b.check(root,pre+su)]];rescued_count+=1
        banked=a['bank'];deadlocks=sum(b.D[st]<0 for _,_,st,*_ in banked);infeasible=sum(b.D[st]<0 or b.D[st]>b.H-depth for _,depth,st,*_ in banked)
        f=np.asarray(a['values']);sw=np.asarray(a['switch']);row=dict(seed=s,mode=a['mode'],success=float(f[test].mean()),same=float(f[same].mean()),deep=float(f[deep].mean()),train=float(f[b.TRAIN].mean()),switch=float(sw[test].mean()),switch_deep=float(sw[deep].mean()),totals=dict(total),distinct_repaired=len(repaired),distinct_final_bank=len(banked),deadlock_final_bank=deadlocks,infeasible_final_bank=infeasible,depth_mean=sum(d*n for d,n in depths.items())/max(1,sum(depths.values())),mixed_fraction=total['mixed_revival']/max(1,total['revival_groups']),revival_success=total['revival_hits']/max(1,b.B*total['revival_groups']));rows.append(row)
    # exact shared pre-fork and persistent/switch prefix parity
    for s in common:
        x=next(a for a in d['results'] if a['seed']==s and a['mode']=='adaptive-full-switch');y=next(a for a in d['results'] if a['seed']==s and a['mode']=='adaptive-full');assert x['switch_digest']==y['switch_digest'] and x['first']==y['first']
    by={}
    for mode in r.MODES:
        q=[x for x in rows if x['mode']==mode];by[mode]={k:statistics.mean(x[k] for x in q) for k in ('success','same','deep','train','switch','switch_deep','mixed_fraction','revival_success','depth_mean','distinct_repaired','distinct_final_bank','deadlock_final_bank','infeasible_final_bank')};by[mode]['totals']=dict(sum((Counter(x['totals']) for x in q),Counter()))
    return dict(domain=domain,prior_common=prior_common,bank_prefixes_verified=bank_count,bank_prefix_moves=prefix_moves,rescued_examples_verified=rescued_count,max_probability_error=max_error,n_train=len(train),n_test=len(test),n_same=len(same),n_deep=len(deep),common=[dict(seed=s,success=float(np.asarray(a['values'])[test].mean()),train=float(np.asarray(a['values'])[b.TRAIN].mean()),deep=float(np.asarray(a['values'])[deep].mean())) for s,a in common.items()],by=by,per_seed=rows)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--path',default='results');a.add_argument('--old',default='../peer_puzzles/results');a.add_argument('--out',default='audit.json');args=a.parse_args();out={}
    for domain in ('sliding','sokoban'):
        old=Path(args.old)/f'{domain}.json';out[domain]=summarize(domain,json.loads((Path(args.path)/f'{domain}.json').read_text()),json.loads(old.read_text()) if old.exists() else None)
    Path(args.out).write_text(json.dumps(out,indent=2,default=lambda x:x.item()))
    for d,x in out.items():
        print(d,'common',x['common'],'prior',x['prior_common'])
        for m,y in x['by'].items():print(m,{k:round(y[k],5) for k in ('success','same','deep','train','switch','mixed_fraction','revival_success','distinct_repaired')})
