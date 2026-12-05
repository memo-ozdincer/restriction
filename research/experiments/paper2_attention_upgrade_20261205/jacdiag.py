import numpy as np
from diagnostics import *
def n_jac(h,x):
    # Numerical finite differences as proposal only, jointly vectorized.
    D=h.size; eps=1e-6
    perturb=(np.eye(D)*eps).reshape((D,)+h.shape)
    hp=batchstep(h+perturb,np.broadcast_to(x,(D,)+x.shape),weights)
    hm=batchstep(h-perturb,np.broadcast_to(x,(D,)+x.shape),weights)
    return ((hp-hm)/(2*eps)).reshape(D,D).T
if __name__=='__main__':
    data=np.load('native_centers.npz');b=data['words'];h=data['centers'];x=np.stack([b,np.broadcast_to(np.arange(16)==0,b.shape)],-1)@weights['enc.weight'].T+weights['enc.bias']
    h1=batchstep(h,x,weights)
    for i in range(16):
        a=n_jac(h[i],x[i]);bb=n_jac(h1[i],x[i]); M=bb@a;P=M.copy();d=[]
        for k in range(1,129):
            n=np.abs(P).sum(1).max()
            d.append(n)
            if n<.3: break
            P=M@P
        print(i,'1-step',np.abs(a).sum(1).max(),'2-step',np.abs(M).sum(1).max(),'rho',max(abs(np.linalg.eigvals(M))),'max norm',max(d),'end',k,n,flush=True)
