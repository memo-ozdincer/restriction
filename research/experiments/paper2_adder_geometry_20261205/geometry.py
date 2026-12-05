"""Frozen local Jacobian/periodic prewave screen; numerical only."""
from pathlib import Path
import sys,time,json,itertools
import numpy as np
from scipy.linalg import solve_discrete_lyapunov,schur
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_relational_trace_20261203'));from trace import load
def jacobians(w,y):
    n=len(y);H=len(y[0]);A=np.zeros((n*H,n*H))
    for i,v in enumerate(y):
        D=1-v*v
        A[i*H:(i+1)*H,i*H:(i+1)*H]+=D[:,None]*w['self'].T
        j=(i-1)%n
        A[i*H:(i+1)*H,j*H:(j+1)*H]+=D[:,None]*w['near'].T
    return A
def norm(A):return float(np.max(np.abs(A).sum(1)))
def prod_stats(J):
    p=np.eye(len(J[0]));a=[]
    for x in J:
        p=x@p;a.append(norm(p))
    return a
def run(s,a):
    p,w=load(s);n=len(a);obs=np.array([[k//2,k%2,0,0] for k in a])@w['obs']+w['bias'];h=np.zeros_like(obs)
    js=[];records=[];y=[]
    for t in range(1,129):
        h=np.tanh(h@w['self']+np.roll(h,1,0)@w['near']+obs)
        J=jacobians(w,h);js.append(J);y.append(h.copy())
        if t in (1,2,3,4,8,16,32,64,128):
            records.append({'t':t,'rho':float(max(abs(np.linalg.eigvals(J)))),'norm':norm(J),'norm2':float(np.linalg.norm(J,2))})
    J=js[-1];rho=float(max(abs(np.linalg.eigvals(J))));T,U=schur(J,output='real');norm_schur=norm(T);stats={'rho':rho,'linf':norm(J),'spectral_norm':float(np.linalg.norm(J,2)),'power_linf':[norm(np.linalg.matrix_power(J,i)) for i in (2,4,8,12)],'schur_linf':norm_schur}
    if rho<1-1e-10:
        M=solve_discrete_lyapunov(J.T,np.eye(n*16));basis=np.linalg.cholesky(M).T;inv=np.linalg.inv(basis);Jz=basis@J@inv
        stats.update({'lyap_linf':norm(Jz),'lyap_2':float(np.linalg.norm(Jz,2)),'basis_cond':float(np.linalg.cond(basis)),'lyap_power_linf':[norm(np.linalg.matrix_power(Jz,i)) for i in (2,4,8,12)],'native_128_transient_infinity':[norm(basis@x@inv) for x in js],'native_128_transient_l2':[float(np.linalg.norm(basis@x@inv,2)) for x in js]})
    return {'s':s,'word':a,'stationary_residual':float(np.abs(y[-1]-y[-2]).max()),'time_trace':records,'tail':stats,'local_max_self_rho':float(max(max(abs(np.linalg.eigvals((1-v*v)[:,None]*w['self'].T))) for v in h)),'local_max_self_linf':float(max(norm((1-v*v)[:,None]*w['self'].T) for v in h))}
if __name__=='__main__':
    # all periodic pre-wave patterns of primitive lengths 1..3, plus 4 reset-bearing patterns. 
    cases=[list(x) for l in (1,2,3) for x in itertools.product((1,2),repeat=l)]+[[0],[3],[0,1,2,3],[3,2,1,0]]
    out=[]
    for s,a in itertools.product((1,2),cases):
        r=run(s,a);out.append(r);print(s,a,r['stationary_residual'],r['tail']['rho'],r['tail']['linf'],r['tail'].get('lyap_2'),flush=True)
    (P/'geometry.json').write_text(json.dumps(out,indent=2)+'\n')
