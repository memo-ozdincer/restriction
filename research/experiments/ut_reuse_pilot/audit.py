"""Independent NumPy replay; exact permutation oracle, no torch import."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy.special import erf

def check_hash(x,y):return hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest()
def oracle(x):
    y=x[:,0].copy()
    for j in range(1,x.shape[1]):
        a=x[:,j]-3;b=a+1
        y=np.where(y==a,b,np.where(y==b,a,y))
    return y
def tasks(rng,n,w):
    x=np.empty((n,w+1),dtype=np.int64);x[:,0]=rng.integers(3,size=n);x[:,1:]=rng.integers(3,5,size=(n,w))
    return x,oracle(x)
def pairs(w,n,seed):
    rng=np.random.default_rng(seed);a=[];b=[]
    while len(a)<n:
        x,y=tasks(rng,1,w);z=x.copy();rng.shuffle(z[0,1:]);yz=oracle(z)
        if y[0]!=yz[0]:a.append(x[0]);b.append(z[0])
    return np.stack(a),np.stack(b)
def softmax(a):
    z=np.exp(a-a.max(-1,keepdims=True));return z/z.sum(-1,keepdims=True)
def trace(weights,x,T):
    w={k:np.asarray(v,dtype='f') for k,v in weights.items()}
    def linear(x,k):return x@w[k+'.weight'].T+w[k+'.bias']
    def norm(x,k):
        z=x-x.mean(-1,keepdims=True)
        return z/np.sqrt((z*z).mean(-1,keepdims=True)+1e-5)*w[k+'.weight']+w[k+'.bias']
    e=w['enc.weight'][x];h=e.copy();B,N,H=h.shape
    i=np.arange(N);idx=np.clip(i[None,:]-i[:,None],-8,8)+8
    r=w['block.relative'][:,idx]
    out=[]
    for _ in range(T):
        z=norm(h+e,'block.norm1')
        q,k,v=linear(z,'block.qkv').reshape(B,N,3,2,H//2).transpose(2,0,3,1,4)
        a=softmax((q@k.transpose(0,1,3,2))/np.sqrt(np.float32(H//2))+r[None])@v
        h=h+linear(a.transpose(0,2,1,3).reshape(B,N,H),'block.proj')
        z=linear(norm(h,'block.norm2'),'block.ff.0')
        z=.5*z*(1+erf(z/np.sqrt(np.float32(2.))))
        h=norm(h+linear(z,'block.ff.2'),'block.norm3')
        out.append(softmax(linear(h[:,-1],'out')))
    return np.stack(out)
def validate(R):
    if R['qualification']['qualified']:assert set(R['arms'])=={'fixed','noise','horizon','both'}
    else:assert not R['arms']
    arms=list(R['arms'].values())
    if arms:
        for row in arms:
            assert row['fork']==R['fork']
            assert row['hashes']==arms[0]['hashes']
            for key in ('updates','attempts','node_ticks','attention_pair_ticks','loop_updates'):
                assert row['counts'][key]==arms[0]['counts'][key],(key,row['counts'],arms[0]['counts'])
    return bool(arms)
def validate_native(weights,native):
    vals=[]
    for w in range(1,5):
        x=np.array([[s]+[3+((i>>j)&1) for j in range(w)] for s in range(3) for i in range(2**w)])
        y=oracle(x);p=trace(weights,x,6)[-1];g=int((p.argmax(-1)==y).sum());e=float(p[np.arange(len(y)),y].mean())
        row=native['cells'][str(w)]
        vals.append(dict(width=w,greedy=g,reported=row['greedy'],expected=e,abs_difference=abs(e-row['expected'])))
    return vals
def validate_eval(weights,R):
    vals=validate_native(weights,R['native'])
    for w in (6,8,16,32):
        row=R['lengths'][str(w)]
        x,y=tasks(np.random.default_rng(57600+w),96,w);a,b=pairs(w,96,57700+w)
        ya=oracle(a);yb=oracle(b)
        assert check_hash(x,y)==row['sample_hash'];assert check_hash(np.concatenate([a,b]),np.concatenate([ya,yb]))==row['pair_hash']
        p=trace(weights,x,4*w);pa=trace(weights,a,4*w);pb=trace(weights,b,4*w)
        for T in (6,2*w,4*w):
            j=T-1;z=row['ticks'][str(T)];g=int((p[j].argmax(-1)==y).sum())
            e=float(p[j,np.arange(len(y)),y].mean())
            q=int(((pa[j].argmax(-1)==ya)&(pb[j].argmax(-1)==yb)).sum())
            vals.append(dict(width=w,ticks=T,greedy=g,reported=z['greedy'],pair_both=q,pair_reported=z['pair_both_correct'],expected=e,abs_difference=abs(e-z['expected'])))
    for w in (3,4,8):
        x,y=tasks(np.random.default_rng(57800+w),96,2*w);u=x[:,:w+1];uy=oracle(u);v=np.column_stack([uy,x[:,w+1:]])
        assert np.array_equal(oracle(v),y)
        row=R['compose'][str(w)];assert check_hash(x,y)==row['bank_hash']
        pu=trace(weights,u,max(6,2*w))[-1];pv=trace(weights,v,max(6,2*w))[-1];pz=trace(weights,x,4*w)[-1]
        ok=(pu.argmax(-1)==uy)&(pv.argmax(-1)==y);joint=pz.argmax(-1)==y;e=float(pz[np.arange(len(y)),y].mean())
        vals.append(dict(component_width=w,parts=int(ok.sum()),parts_reported=row['both_parts_correct'],greedy=int(joint.sum()),reported=row['joint_correct'],joint_and_parts=int((ok&joint).sum()),joint_and_parts_reported=row['joint_and_parts_correct'],expected=e,abs_difference=abs(e-row['joint_expected'])))
    return vals
def main(a):
    rows=[]
    for f in sorted(Path(a.dir).glob('*.json')):
        R=json.loads(f.read_text());qualified=validate(R)
        v={'file':f.name,'qualified':qualified,'replay':{}}
        if qualified:
            v['replay']['frozen']=validate_eval(R['prefix_weights'],R['frozen'])
            for mode,z in R['arms'].items():v['replay'][mode]=validate_eval(z['weights'],z['eval'])
        else:v['replay']['prefix']=validate_native(R['prefix_weights'],R['qualification'])
        print(f.name,qualified,flush=True);rows.append(v)
    errors=[]
    for row in rows:
        for mode,vals in row['replay'].items():
            for v in vals:
                pairs=[(v['greedy'],v['reported'])]+[(v[k],v[k+'_reported']) for k in ('pair_both','parts','joint_and_parts') if k+'_reported' in v]
                if not all(a==b for a,b in pairs):errors.append((row['file'],mode,v))
    out=dict(records=len(rows),max_abs_expected=max(v['abs_difference'] for r in rows for val in r['replay'].values() for v in val),discrepancies=errors,rows=rows)
    Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print({k:out[k] for k in ('records','max_abs_expected','discrepancies')})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dir',default='results');p.add_argument('--out',default='audit.json');main(p.parse_args())
