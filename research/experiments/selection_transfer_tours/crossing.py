"""Replay every improving 2-opt move and separate crossings from other gains."""
import gzip,json
from pathlib import Path
import numpy as np

here=Path(__file__).parent
ii,jj=np.triu_indices(50,k=2)
keep=(ii!=0)|(jj!=49)
ii=ii[keep];jj=jj[keep]

def descent(xy,d,route,strict):
    t=np.roll(route,-int(np.argmin(route)))
    if t[1]>t[-1]:t=np.r_[t[:1],t[:0:-1]]
    t=t.astype(int)
    hist=[]
    while True:
        nxt=np.roll(t,-1)
        gains=(d[t,nxt][ii]+d[t,nxt][jj])-(d[t[ii],t[jj]]+d[nxt[ii],nxt[jj]])
        a,b,c,e=(xy[v] for v in [t[ii],nxt[ii],t[jj],nxt[jj]])
        def orient(a,b,c):
            u=b-a;v=c-a
            return u[:,0]*v[:,1]-u[:,1]*v[:,0]
        x=(orient(a,b,c)*orient(a,b,e)<0)&(orient(c,e,a)*orient(c,e,b)<0)
        if strict:gains=np.where(x,gains,-np.inf)
        idx=int(np.argmax(gains))
        if gains[idx]<1e-12:break
        l,r=ii[idx]+1,jj[idx]+1
        hist.append(dict(i=int(l),end=int(r),cross=bool(x[idx]),gain=float(gains[idx]),edges=list(map(int,(t[ii[idx]],nxt[ii[idx]],t[jj[idx]],nxt[jj[idx]])))))
        t[l:r]=t[l:r][::-1]
    return float(d[t,np.roll(t,-1)].sum()),hist

def main(panel):
    bank=np.load(here/(panel+'.npz'));out=[];rows=json.load(gzip.open(here/(panel+'.json.gz')))['rows']
    for k,(x,routes,row) in enumerate(zip(bank['xy'],bank['raw8'],rows)):
        xy=x.astype(float);d=np.linalg.norm(xy[:,None]-xy,axis=2)
        clean=[];steps=[];allsteps=[]
        for route,expected in zip(routes,row['8']):
            f,m=descent(xy,d,route,False);assert abs(f-expected[1])<1e-8
            c,s=descent(xy,d,route,True)
            clean.append(c);steps.append(s);allsteps.append(m)
        a=np.array(row['8']);i=int(a[:,0].argmin());j=int(a[:,1].argmin());s=int(np.argmin(clean))
        out.append(dict(root=k,old=i,winner=j,screened=s,before=a[:,0].tolist(),after=a[:,1].tolist(),uncrossed=clean,steps=allsteps,uncross_steps=steps))
    summary={}
    for key in ['old','screened','winner']:
        v=[x['after'][x[key]] for x in out];summary[key]=dict(mean=float(np.mean(v)),miss=sum(z>min(x['after'])+1e-6 for z,x in zip(v,out)))
    summary['cross_moves']=sum(a['cross'] for r in out for p in r['steps'] for a in p)
    summary['moves']=sum(len(p) for r in out for p in r['steps'])
    summary['strict_uncross_reversal']=sum(min(z for z,raw in zip(x['uncrossed'],x['before']) if raw<min(x['before'])+1e-6)>min(x['uncrossed'])+1e-6 for x in out)
    with gzip.open(here/(panel+'_cross.json.gz'),'wt') as f:json.dump(dict(summary=summary,rows=out),f)
    print(panel,summary)
    if panel=='clustered':
        r=out[28];print('root 28',r['uncrossed'],r['steps'][3])
if __name__=='__main__':
    for p in ['uniform','clustered']:main(p)
