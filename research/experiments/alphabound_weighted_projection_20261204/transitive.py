import json,itertools as it,time,sys
import numpy as np
from scipy.sparse import coo_matrix,csc_matrix,vstack
from scipy.optimize import linprog
from pathlib import Path
from run import OLD

def build(n,g):
    g=[x for x,_ in it.groupby(tuple(sorted(x)) for x in g)];T=len(g)
    p=list(it.combinations(range(n),2));P=len(p);pid={x:i for i,x in enumerate(p)}
    K=T*P;N=2*K
    # difference constraints, q0 initialized zero
    i=np.arange(K,dtype=np.int64)
    row=np.r_[2*i,2*i+1,2*i,2*i+1,2*i[P:],2*i[P:]+1]
    col=np.r_[i,i,i+K,i+K,i[P:]-P,i[P:]-P]
    data=np.r_[np.ones(K,dtype=np.int64),-np.ones(K,dtype=np.int64),-np.ones(2*K,dtype=np.int64),-np.ones(K-P,dtype=np.int64),np.ones(K-P,dtype=np.int64)]
    A=csc_matrix((data,(row,col)),shape=(2*K,N));b=np.zeros(2*K,dtype=np.int64)
    er=[];ec=[];ev=[];d=[]
    for t,(a,b0) in enumerate(g):
      for z in range(n):
        if z in (a,b0):continue
        # q(a,z)=q_sorted xor sign, so (1-2s_a)q_az+s_a = (1-2s_b)q_bz+s_b
        sa=int(a>z);sb=int(b0>z);k=len(d)
        er += [k,k];ec += [t*P+pid[tuple(sorted((a,z)))],t*P+pid[tuple(sorted((b0,z)))]]
        ev += [1-2*sa,-(1-2*sb)];d.append(sb-sa)
    E=csc_matrix((np.array(ev,dtype=np.int64),(er,ec)),shape=(len(d),N))
    tri=np.array([(pid[a,b],pid[b,c],pid[a,c]) for a,b,c in it.combinations(range(n),3)])
    return A,b,E,np.array(d,dtype=np.int64),tri,T,P,K

def cuts_matrix(cuts,tri,P,K):
    pos=np.array([t*P+tri[i] for t,i,s in cuts],dtype=np.int64)
    sign=np.array([s for t,i,s in cuts],dtype=np.int64)
    row=np.repeat(np.arange(len(cuts)),3);col=pos.ravel();vals=(sign[:,None]*[1,1,-1]).ravel()
    B=csc_matrix((vals,(row,col)),shape=(len(cuts),2*K))
    return B,(sign+1)//2

def certified(A,b,E,d,c,res):
    den=1000000
    y=np.rint(np.minimum(res.ineqlin.marginals,0)*den).astype(np.int64)
    z=np.rint(res.eqlin.marginals*den).astype(np.int64)
    r=c*den-A.T@y-E.T@z
    num=int(b@y+d@z+np.minimum(r,0).sum())
    return int(num),den,y,z,int(np.minimum(r,0).sum())
def temporal_cuts(n,name,P,K):
    data=json.load(open(name+'-temporal.json'))
    pid={p:i for i,p in enumerate(it.combinations(range(n),2))}
    edges=data['edges'];rr=[];cc=[]
    for j,cert in enumerate(data['certificate']):
        for i in cert['edges']:
            u,v,sign,p,start,end=edges[i]
            for t in range(start+1,end+1):
                rr.append(j);cc.append(K+t*P+pid[tuple(p)])
    B=csc_matrix((-np.ones(len(rr),dtype=np.int64),(rr,cc)),shape=(len(data['certificate']),2*K))
    return B,-np.ones(len(data['certificate']),dtype=np.int64)

def main():
    mode='combined' if '--combined' in sys.argv else 'transitive' 
    out=[]
    for r in json.load(open(OLD/'scale.json'))['circuits']:
      n=int(r['name'].split('n')[-1]);g=r['interactions'];name=r['name']
      base,b0,E,d,tri,T,P,K=build(n,g);c=np.r_[np.zeros(K,dtype=np.int64),np.ones(K,dtype=np.int64)]
      cuts=[];seen=set();log=[]
      if mode=='combined':
          B,bb=temporal_cuts(n,name,P,K)
          base=vstack((base,B),format='csc');b0=np.r_[b0,bb]
          # Prior stage's final triangle set. Last successful round may still detect additional cuts.
          oldlog=json.load(open(name+'-transitive.json'))
          old=np.load(f"{name}-transitive-{oldlog[-1]['step']}.npz")
          cuts=[tuple(map(int,row)) for row in old['cuts']];seen=set(cuts)
      for step in range(4 if mode=='combined' else 8):
        t=time.perf_counter()
        if cuts:
          a1,b1=cuts_matrix(cuts,tri,P,K);A=vstack((base,a1),format='csc');b=np.r_[b0,b1]
        else:A,b=base,b0
        res=linprog(c,A_ub=A,b_ub=b,A_eq=E,b_eq=d,bounds=(0,1),method='highs',options={'time_limit':30})
        if not res.success:
          print(name,'LP FAIL',res.message,flush=True);break
        num,den,y,z,corr=certified(A,b,E,d,c,res);lo=(num+den-1)//den
        q=res.x[:K].reshape(T,P)
        v=q[:,tri[:,0]]+q[:,tri[:,1]]-q[:,tri[:,2]]
        new=[]
        for a,b1 in np.argwhere(v>1+1e-7):new.append((int(a),int(b1),1))
        for a,b1 in np.argwhere(v< -1e-7):new.append((int(a),int(b1),-1))
        new=sorted(set(new)-seen)
        rec=dict(step=step,cuts=len(cuts),violated=len(new),variables=2*K,raw=float(res.fun),num=num,den=den,lower=lo,correction=corr,wall=time.perf_counter()-t)
        log.append(rec);print(name,rec,flush=True)
        # Retain every round's exact dual witness, compact integer arrays.
        np.savez_compressed(f'{name}-{mode}-{step}.npz',cuts=np.array(cuts,dtype=np.int64).reshape(-1,3),y=y,z=z,num=np.array(num),den=np.array(den))
        (Path(__file__).parent/(name+'-'+mode+'.json')).write_text(json.dumps(log,indent=1)+'\n')
        if not new:break
        cuts+=new;seen.update(new)
      out.append(dict(name=name,log=log))
    Path(mode+'.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
