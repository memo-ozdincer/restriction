from pathlib import Path
import json,time
import numpy as np
from frozen8 import minimum,greedy_path
P=Path(__file__).resolve().parent

def calc(pr,ns,ok,H=320,K=2):
    V=np.zeros((K+1,len(pr)));V[:,0]=1;v=np.empty_like(V)
    for t in range(H):
        v[0]=(pr*V[0,ns]).sum(1)
        for k in range(1,K+1):
            v[k]=np.maximum((pr*V[k,ns]).sum(1),np.where(ok,V[k-1,ns],-1).max(1))
        v[:,0]=1;V,v=v,V
    return V

def counts(V,mask):
    return dict(n=int(mask.sum()),native=float(V[0,mask].mean()),one=float(V[1,mask].mean()),two=float(V[2,mask].mean()),**{f'k{k}_gt{v}':int((mask&(V[k]>=v)).sum()) for k in (1,2) for v in (.5,.9)})

def greedy_go(pr,ns):
    nxt=ns[np.arange(len(pr)),pr.argmax(1)];nxt[0]=0;end=np.arange(len(pr));steps=np.zeros(len(pr),int)
    for t in range(1,321):
        end=nxt[end];steps[(end==0)&(steps==0)&(np.arange(len(pr))!=0)]=t
    return steps

def main():
    t=time.time();z=np.load(P/'probs.npz');st=z['states'].astype(int);d=z['dist'].astype(int);ns=z['ns'].astype(int);ok=z['ok'];mh=z['manhattan'].astype(int);lc=z['lc'].astype(int);s=ok&(d[ns]==d[:,None]-1);p0={k:z[k].astype(float) for k in z.files if k not in ('states','dist','ns','ok','manhattan','lc')};tr=(d>0)
    for k in ('M1','M2','M3','LC'):tr&=~(s&(p0[k]>0)).any(1)
    v=mh.copy();
    for k in range(1,7):
        mask,pr=minimum(v[ns],ok);v=np.where(ok,v[ns],1000000).min(1)
        if k>=4:p0[f'M{k}']=pr
    R={};examples={};
    for k,p in p0.items():
        p/=p.sum(1,keepdims=True);step=greedy_go(p,ns);r=dict(greedy_win=int((step>0).sum()),greedy_opt=int(((step==d)&(d>0)).sum()),greedy_trap_win=int((tr&(step>0)).sum()),greedy_trap_opt=int((tr&(step==d)).sum()))
        if k in ('random','M3') or k.startswith(('fixed','noise30')):
            V=calc(p,ns,ok);hard=(d>=21)&(V[0]<.001);r['access_hard']=counts(V,hard);r['access_trap']=counts(V,tr);r['access_hard_two_only_90']=int((hard&(V[1]<.5)&(V[2]>.9)).sum());ids=np.flatnonzero(hard&(V[1]<.5)&(V[2]>.9));ids=ids[np.argsort(V[2,ids]-V[1,ids])[-3:]];examples[k]=[dict(id=int(i),board=st[i].tolist(),d=int(d[i]),v=V[:,i].tolist(),p=p[i].tolist(),greedy=greedy_path(p,ns,st,d,i),one_action_inspect=[dict(action=int(a),next=st[ns[i,a]].tolist(),success=V[:,ns[i,a]].tolist()) for a in np.flatnonzero(ok[i])]) for i in ids]
        else:
            V=calc(p,ns,ok,K=0);r['success320']=dict(all=float(V[0,d>0].mean()),trap=float(V[0,tr].mean()),deep=float(V[0,d>=21].mean()))
        R[k]=r;print(k,r,flush=True)
    (P/'access.json').write_text(json.dumps(dict(seconds=time.time()-t,rows=R,examples=examples),indent=2))
if __name__=='__main__':main()
