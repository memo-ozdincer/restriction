"""Independent NumPy replay of saved controller weights and each held-out bank."""
import hashlib,json
from pathlib import Path
import numpy as np
from scipy.special import expit
from oracle_replay import oracle,tasks,pairs,check_hash,softmax
def trace(weights,x,T,hard):
    w={k:np.asarray(v,dtype='f') for k,v in weights.items()}
    def linear(z,k):return z@w[k+'.weight'].T+w[k+'.bias']
    B,N=x.shape;h=w['initial.weight'][x[:,0]]
    p=linear(h,'address')[:,0]
    tokens=np.column_stack([x[:,1:]-3,np.full(B,2,dtype='int64')])
    mem=w['memory.weight'][tokens];keys=linear(mem,'key');idx=np.arange(N,dtype='f')
    sigma2=np.exp(2*np.clip(w['log_sigma'],-1.6,1.4))
    out=[];add=[]
    for t in range(T):
        center=p+linear(h,'offset')[:,0];q=linear(h,'query')
        score=(keys*q[:,None,:]).sum(-1)/4-.5*(idx[None]-center[:,None])**2/sigma2
        prob=softmax(score)
        if hard:
            k=prob.argmax(-1);p=k.astype('f');r=mem[np.arange(B),k]
        else:
            p=(prob*idx).sum(-1);r=(prob[:,:,None]*mem).sum(1)
        ir,iz,inn=np.split(r@w['cell.weight_ih'].T+w['cell.bias_ih'],3,axis=1)
        hr,hz,hn=np.split(h@w['cell.weight_hh'].T+w['cell.bias_hh'],3,axis=1)
        rr=expit(ir+hr);zz=expit(iz+hz);nn=np.tanh(inn+rr*hn)
        h=(1-zz)*nn+zz*h
        out.append(softmax(linear(h,'head')));add.append(p.copy())
    return np.stack(out),np.stack(add)
def ev(weights,hard,R):
    out=[];n=R['native']
    for w in (1,2,3,4):
        x=np.array([[s]+[3+((i>>j)&1) for j in range(w)] for s in range(3) for i in range(2**w)])
        y=oracle(x);p=trace(weights,x,6,hard)[0][-1];g=int((p.argmax(-1)==y).sum());e=float(p[np.arange(len(y)),y].mean());r=n['cells'][str(w)]
        out.append(dict(width=w,ticks=6,greedy=g,reported=r['greedy'],abs_difference=abs(e-r['expected'])))
    for w in (6,8,16,32):
        x,y=tasks(np.random.default_rng(57600+w),96,w);a,b=pairs(w,96,57700+w)
        ya=oracle(a);yb=oracle(b);X=np.concatenate([x,a,b]);r=R['lengths'][str(w)]
        assert check_hash(X,np.concatenate([y,ya,yb]))==r['bank_hash']
        logits,addresses=trace(weights,X,4*w,hard)
        for T in (6,2*w,4*w):
            p,pa,pb=np.split(logits[T-1],3);g=int((p.argmax(-1)==y).sum());e=float(p[np.arange(len(y)),y].mean());pair=int(((pa.argmax(-1)==ya)&(pb.argmax(-1)==yb)).sum());z=r['ticks'][str(T)]
            out.append(dict(width=w,ticks=T,greedy=g,reported=z['greedy'],pair=pair,pair_reported=z['pair_both_correct'],abs_difference=abs(e-z['expected'])))
        if w==32:
            for i,v in enumerate(r['trace']):
                assert x[i].tolist()==v['input'] and int(y[i])==v['true']
                ad=addresses[:64,i];orig=np.asarray(v['address'])
                out.append(dict(trace_id=i,width=w,ticks=64,address_abs_max=float(np.max(abs(ad-orig))),prediction_disagreements=int((logits[:64,i].argmax(-1)!=v['predictions']).sum())))
    return out
rows=[];errors=[]
for f in sorted(Path('results').glob('*.json')):
    R=json.loads(f.read_text());m=R['mode'];z={'file':f.name,'replay':{'prefix':ev(R['weights'],m=='hard',R['eval'])}}
    if R['suffix']:
        arms=list(R['suffix'].values())
        for arm in arms:
            assert arm['fork']==R['fork'] and arm['hashes']==arms[0]['hashes']
            assert all(arm['counts'][k]==arms[0]['counts'][k] for k in ('attempts','updates','read_ticks','address_score_ticks'))
        z['replay']['hard_frozen']=ev(R['weights'],True,R['converted_hard_frozen'])
        for md,v in R['suffix'].items():z['replay'][md]=ev(v['weights'],md=='hard',v['eval'])
    rows.append(z)
    for md,val in z['replay'].items():
        for v in val:
            if 'greedy' in v and (v['greedy']!=v['reported'] or ('pair' in v and v['pair']!=v['pair_reported'])):errors.append((f.name,md,v))
out=dict(records=len(rows),scored_panels=sum(sum('greedy' in x for x in val) for row in rows for val in row['replay'].values()),max_abs_difference=max(v['abs_difference'] for r in rows for val in r['replay'].values() for v in val if 'abs_difference' in v),errors=errors,rows=rows)
Path('audit.json').write_text(json.dumps(out,indent=2)+'\n');print({k:out[k] for k in ('records','scored_panels','max_abs_difference','errors')})
