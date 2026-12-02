"""Independent NumPy/SciPy forward and iterative symbolic oracle."""
import argparse,hashlib,json,glob
from pathlib import Path
import numpy as np
from scipy.special import erf
import data
VOCAB=(4,data.V+1,data.V+1,data.V+1,data.P+1,data.P+1)

def oracle(x):
    q=int(x[0,2]);values={};depths={};required={};todo=list(x[1:]);
    while todo:
        next=[]
        for op,u,a,b,ca,cb in reversed(todo):
            if a!=data.ABS and a not in values or op!=data.CONST and b!=data.ABS and b not in values:
                next.append([op,u,a,b,ca,cb]);continue
            va=int(ca) if a==data.ABS else values[a];da=-1 if a==data.ABS else depths[a];ra=set() if a==data.ABS else required[a]
            if op==data.CONST:y=va;d=0;req={int(u)}
            else:
                vb=int(cb) if b==data.ABS else values[b];db=-1 if b==data.ABS else depths[b];rb=set() if b==data.ABS else required[b]
                y=(va+(vb if op==data.ADD else -vb))%data.P;d=max(da,db)+1;req=ra|rb|{int(u)}
            values[u]=y;depths[u]=d;required[u]=req
        assert len(next)<len(todo);todo=next
    return values[q],depths[q],required[q]

def softmax(z):
    z=np.exp(z-z.max(-1,keepdims=True));return z/z.sum(-1,keepdims=True)

def forward(x,weights,arch,L):
    w={k:np.asarray(v,np.float32) for k,v in weights.items()};H=len(w['enc.bias']);B,N,_=x.shape
    def lin(v,k):return v@w[k+'.weight'].T+w[k+'.bias']
    def norm(v,k):
        a=v-v.mean(-1,keepdims=True);return a/np.sqrt((a*a).mean(-1,keepdims=True)+np.float32(1e-5))*w[k+'.weight']+w[k+'.bias']
    e=lin(np.concatenate([np.eye(v,dtype=np.float32)[x[:,:,i]] for i,v in enumerate(VOCAB)],-1),'enc');h=e.copy();zs=[]
    for t in range(L):
        k='blocks.'+str(0 if arch.startswith('tied') else t)+'.'
        q,kk,v=lin(norm(h+e,k+'n1'),k+'qkv').reshape(B,N,3,4,H//4).transpose(2,0,3,1,4)
        a=(softmax((q@kk.swapaxes(-1,-2))*np.float32(1/np.sqrt(H//4)))@v).transpose(0,2,1,3).reshape(B,N,H)
        z=h+lin(a,k+'proj');f=lin(norm(z,k+'n2'),k+'ff.0');f=f*np.float32(.5)*(1+erf(f*np.float32(1/np.sqrt(2))));h=norm(z+lin(f,k+'ff.2')+e,k+'n3');zs.append(softmax(lin(h[:,0],'out')))
    return np.stack(zs,1)

def train_stream(seed,steps):
    tr=np.random.default_rng(seed+1000);ar=np.random.default_rng(seed+2000);dh=hashlib.sha256();ah=hashlib.sha256();node=pair=0
    for j in range(1,steps+1):
        maxd=0 if j<=round(steps*300/2400) else 1 if j<=round(steps*800/2400) else 2 if j<=round(steps*1400/2400) else 3
        n=int(tr.choice((6,8)));d=int(tr.integers(0,maxd+1));x,y=data.bank(tr,16,d,n)
        assert all(oracle(xx)[:2]==(yy,d) for xx,yy in zip(x,y));dh.update(x.tobytes()+y.tobytes());ah.update(ar.random(64).tobytes());node+=64*(n+1);pair+=64*(n+1)**2
    return dh.hexdigest(),ah.hexdigest(),node,pair

def check_file(path):
    j=json.loads(Path(path).read_text());cfg=j['config'];arch=cfg['arch'];r=j['prefix'];ev=r['eval'];L=ev['max_loops'];w=r['weights'];diff=[];p_err=[];num=0;diagnostic={}
    h,a,n,p=train_stream(cfg['seed'],r['counts']['updates']);T=1 if arch=='tied1' else 6
    assert (h,a,n*T,p*T)==tuple(r['counts'][k] for k in ('task_sha256','action_sha256','node_ticks','pair_ticks'))
    for key,rr in ev['panels'].items():
        d,n=map(int,key.split('-'));x,y=data.bank(np.random.default_rng(91800+100*n+d),rr['n'],d,n)
        assert data.digest(x,y)==rr['bank_sha256'];ov=[oracle(xx) for xx in x];assert all((a,b)==(yy,d) for (a,b,_),yy in zip(ov,y));
        pp=forward(x,w,arch,L);ok=pp.argmax(-1)==y[:,None];ep=pp[np.arange(len(y))[:,None],np.arange(L)[None,:],y[:,None]];p_err.append(float(np.max(abs(ep.mean(0)-rr['expected']))));original=np.array(rr['correct']);replay=ok.sum(0);num+=1
        if not np.array_equal(original,replay):diff.append(dict(key=key,max_count_diff=int(np.max(abs(original-replay))),original=original.tolist(),replay=replay.tolist()))
        if n==8 and d<=3:
            z=np.stack([np.concatenate([xx[:1],xx[1:][[int(row[1]) in req for row in xx[1:]]]]) for xx,(_,_,req) in zip(x,ov)])
            assert z.shape[1]==d+2 and all(oracle(zz)[:2]==(yy,d) for zz,yy in zip(z,y));pr=forward(z,w,arch,L);good=pr.argmax(-1)==y[:,None];diagnostic[key]=dict(full=ok.sum(0).tolist(),relevant_only=good.sum(0).tolist(),n=len(y),removed=n-d-1)
    for key,rr in ev['pairs'].items():
        ds,ns,kind=key.split('-');d,n=int(ds),int(ns);i=0 if kind=='leaf' else 1;x,y,z,v=data.pairbank(np.random.default_rng(29500+100*n+3*d+i),rr['n'],d,n,kind)
        assert data.digest(x,y,z,v)==rr['bank_sha256'];assert all(oracle(xx)[0]==yy for xx,yy in zip(x,y));assert all(oracle(zz)[0]==vv for zz,vv in zip(z,v));assert np.all(y!=v)
        pp=forward(x,w,arch,L);qq=forward(z,w,arch,L);both=((pp.argmax(-1)==y[:,None])&(qq.argmax(-1)==v[:,None])).sum(0);num+=1
        if not np.array_equal(both,rr['both']):diff.append(dict(key=key,max_count_diff=int(np.max(abs(both-rr['both']))),original=rr['both'],replay=both.tolist()))
    return dict(path=str(path),oracle_and_bank_hash_verified=True,matched_training_counts_verified=True,replayed_panels=num,count_discrepancies=diff,max_probability_difference=max(p_err),diagnostic=diagnostic)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--glob',default='local_results/*.json');p.add_argument('--out',default='audit.json');a=p.parse_args();res=[check_file(path) for path in sorted(glob.glob(a.glob))];assert res;Path(a.out).write_text(json.dumps(res,indent=2)+'\n');print(json.dumps([{**x,'diagnostic':{k:[v['full'][5],v['relevant_only'][5]] for k,v in x['diagnostic'].items()}} for x in res],indent=2))
