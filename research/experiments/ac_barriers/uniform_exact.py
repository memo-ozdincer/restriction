import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
import json,time,argparse
from pathlib import Path
from graph import *

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    start=time.monotonic()
    st,t,l=graph(11); bank,d,low=make_bank(st,t,l,11)
    # sentinel invalid transitions gather probability zero; divide by legal action count.
    ix=t.copy();ix[ix<0]=len(st)
    deg=(t>=0).sum(1)
    goals=l==2; escaped=low>=0
    prob=np.r_[goals.astype(float),0.]
    ep=np.r_[escaped.astype(float),0.]
    paths=np.zeros(len(st)+1,np.int64);paths[goals.nonzero()[0]]=1
    for h in range(1,int(d.max())+1):
        roots=np.flatnonzero(d==h)
        valid=(t[roots]>=0)&(d[np.maximum(t[roots],0)]==h-1)
        paths[roots]=np.where(valid,paths[ix[roots]],0).sum(1)
    rows={str(q['root']):dict(root=q['root'],label=q['label'],split=q['split'],pair=q['pair'],shortest_actions=int(paths[q['root']])) for q in bank}
    for h in range(1,129):
        prob[:-1]=prob[ix].sum(1)/deg;prob[goals.nonzero()[0]]=1
        ep[:-1]=ep[ix].sum(1)/deg;ep[escaped.nonzero()[0]]=1
        if h in (16,32,64,128):
            for q in bank:
                i=q['root']; rows[str(i)][str(h)]={'win_probability':float(prob[i]),'escape_probability':float(ep[i])}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({'seconds':time.monotonic()-start,'rows':list(rows.values())},indent=2))
if __name__=='__main__':main()
