import argparse, numpy as np
import run
import baseline as b

def reg_grad(w,ca,eps,mode):
    hist,x,last,idx,a,bb=ca;T=len(hist);B,N,_=x.shape
    _,noisy=b.forward(w,x,reconstruct_ch(N,idx,a,bb),T,.3*eps,True)
    target=[h[3] for h in hist];pred=[h[3] for h in noisy[0]];denom=sum(z.size for z in pred);diff=[a-b for a,b in zip(pred,target)]
    extras=[2*z/denom for z in diff];g={k:np.zeros_like(v) for k,v in w.items()};loss=sum(float(np.sum(z*z)/denom) for z in diff)
    return run.backward_extra(w,noisy,extras,g),loss,T*B*N,T*B*N

def reconstruct_ch(N,idx,a,b):
    ch=np.full((N,2),-1,int);ch[idx,0]=a;ch[idx,1]=b;return ch

if __name__=='__main__':
    run.MODES=('trajectory',);run.reg_grad=reg_grad
    p=argparse.ArgumentParser();p.add_argument('--old',required=True);p.add_argument('--out',required=True);run.main(p.parse_args())
