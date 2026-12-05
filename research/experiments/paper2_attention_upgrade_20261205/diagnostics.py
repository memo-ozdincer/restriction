import numpy as np,itertools,json,sys
from certify_base import *
def batchstep(h,x,w):
    b=(h+x)@w['block.qkv.weight'].T+w['block.qkv.bias'];q,k,v=np.split(b,3,axis=-1)
    score=((q*np.roll(k,1,axis=-2)).sum(-1)-(q*k).sum(-1))/H**.5
    alpha=1/(1+np.exp(-np.clip(score,-700,700)));alpha[:,0]=0
    att=v+alpha[...,None]*(np.roll(v,1,axis=-2)-v)
    y=h+x+att@w['block.proj.weight'].T+w['block.proj.bias']
    def l(z,key):
        p=z-z.mean(-1,keepdims=True)
        return p/(np.mean(p*p,axis=-1,keepdims=True)+1e-5)**.5*w[key+'.weight']+w[key+'.bias']
    y=l(y,'block.norm1')
    z=np.maximum(0,y@w['block.ff1.weight'].T+w['block.ff1.bias'])@w['block.ff2.weight'].T+w['block.ff2.bias']
    return l(y+z,'block.norm2')
def panel():
    r=np.random.default_rng(81020261205)
    stress=np.array([[0]*16,[1]*16,[0,1]*8,[1,0]*8,[1]+[0]*15,[0]*15+[1],[0]*8+[1]*8,[1]*8+[0]*8],dtype=np.float32)
    return np.concatenate([stress,r.integers(0,2,(128,16)).astype('f')])
if __name__=='__main__':
    b=panel(); B,L=b.shape; w=weights
    o=np.stack([b,np.broadcast_to(np.arange(L)==0,b.shape)],-1)
    x=o@w['enc.weight'].T+w['enc.bias'];h=x.copy(); y=np.cumsum(b,axis=1)%2
    for t in range(1,513):
        old=h;h=batchstep(h,x,w)
        if t in [16,32,64,128,256,512]:
            z=(h@w['out.weight'].T+w['out.bias']).squeeze(-1)
            print(t,'allmargin',float((z*(2*y-1)).min()),'drift',np.abs(h-old).max(), 'correct',(((2*y-1)*z)>0).all(-1).sum(),flush=True)
            if t==512:
                for v in [0,1]:
                    for prev in [0,1]:
                        xx=h[:,1:][(b[:,1:]==v)&(y[:,:-1]==prev)]
                        print('tag',v,prev,'range',np.ptp(xx,0).max(),'diam',np.linalg.norm(np.ptp(xx,0)))
                np.savez('native_centers.npz',words=b,centers=h)
