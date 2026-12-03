"""Fresh, locked comparison of partial-branch probes against complete alternatives."""
import gzip
import json
import subprocess
import time
import numpy as np
from run import D, m, roots, generate, describe, I, costs

def add_prefix(x, record):
    state=x.copy()
    path=record['raw'][:4]
    local=[]
    for tick in range(4):
        if tick < len(path):
            c,t=divmod(path[tick],8)
            state[t]^=state[c]
        else:
            c=t=0
        local.extend([np.count_nonzero(state!=I)/64, np.count_nonzero(state!=x)/64,
                      np.trace(state)/8,state[c].sum()/8,state[t].sum()/8,
                      np.count_nonzero(np.any(state!=x,axis=1))/8,
                      len(set(path[:tick+1]))/4])
    byrank=np.eye(4)[record['rank']]
    return [*local,*np.outer(byrank,local).ravel()]

def fit(X,Y):
    center=X.mean(0)
    scale=X.std(0); scale[scale<1e-10]=1
    Z=(X-center)/scale
    coeff=np.linalg.solve(Z.T@Z+0.01*len(Z)*np.eye(Z.shape[1]),Z.T@(Y-Y.mean(0)))
    return lambda G:(G-center)/scale@coeff+Y.mean(0)

def main():
    start=time.monotonic()
    w,_=m.base.read_checkpoint(m.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
    data=json.load(gzip.open(D/'train.json.gz'))
    xx=np.array(data['matrices'],np.uint8)
    l=m.base.forward(w['pi'],xx.reshape(-1,64).astype('f'))
    rows=[b[0] for b in data['rows']]
    F=np.stack([describe(x,logit)[1][row['rank']] for x,logit,row in zip(xx,l,rows)])
    ext=np.stack([add_prefix(x,row) for x,row in zip(xx,rows)])
    Y=np.array([costs(r) for r in rows]); native_fit=fit(F,Y); probe_fit=fit(np.concatenate((F,ext),axis=-1),Y)
    prev=json.load(gzip.open(D/'test.json.gz'))
    excluded={x.tobytes() for x in np.concatenate((xx,np.asarray(prev['matrices'],np.uint8)))}
    new=roots(918373,1024,excluded)
    child=subprocess.Popen(['/tmp/selection-training-windows5','--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    assert child.stdout.readline().strip()=='READY'
    ev,F,ledger=generate(new,w['pi'],False,child)
    child.stdin.close();assert child.wait()==0
    ext=np.stack([[add_prefix(x,row) for row in rr] for x,rr in zip(new,ev)])
    base=native_fit(F); probe=probe_fit(np.concatenate((F,ext),axis=-1))
    E=np.array([[costs(a) for a in rr] for rr in ev])
    eval_ix=np.arange(len(new))
    choices={};calls={}; comps={}
    for kind,pred in [('base',base),('probe',probe)]:
        for i,score in enumerate(('raw','compiled')):
            name=kind+'_'+score
            actions=pred[:,:,i].argmin(1)
            choices[name]=actions
            calls[name]=np.array([len(rr[a]['raw'])+(sum(min(len(r['raw'])-1,3) for j,r in enumerate(rr) if j!=a) if kind=='probe' else 0) for rr,a in zip(ev,actions)])
            comps[name]=int(sum(row[a]['solved'] for row,a in zip(ev,actions)))
    for name,kk in [('native',1),('two',2),('four',4),('base_top_two',2)]:
        indices=np.argsort(base[:,:,1],axis=1)[:,:2] if name=='base_top_two' else np.tile(np.arange(kk),(len(new),1))
        actions=np.array([ix[E[i,ix,1].argmin()] for i,ix in enumerate(indices)])
        choices[name]=actions
        calls[name]=np.array([1+sum(len(rr[k]['raw'])-1 for k in ix) for rr,ix in zip(ev,indices)])
        comps[name]=int(sum(sum(rr[k]['solved'] for k in ix) for rr,ix in zip(ev,indices)))
    summary={}
    for key,actions in choices.items():
        values=E[eval_ix,actions]
        summary[key]=dict(raw=float(values[:,0].mean()),compiled=float(values[:,1].mean()),solved=int(sum(values[:,1]<100)),
                          mean_solved_compiled=float(values[values[:,1]<100,1].mean()),calls=int(calls[key].sum()),compiler_calls=comps[key])
    pairs={}
    rng=np.random.default_rng(7365)
    for ref in ['probe_raw','base_compiled','native','two','base_top_two']:
        a=E[eval_ix,choices['probe_compiled'],1]; b=E[eval_ix,choices[ref],1]
        delta=a-b
        pairs[ref]=dict(win=int(sum(delta<0)),tie=int(sum(delta==0)),loss=int(sum(delta>0)),mean=float(delta.mean()),
            paired_ci=np.quantile(delta[rng.integers(0,len(delta),size=(2000,len(delta)))].mean(1),[.025,.975]).tolist(),
            both_solved_sum=int(delta[(a<100)&(b<100)].sum()))
    with gzip.GzipFile(D/'probe_paths.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(dict(seed=918373,matrices=new.tolist(),rows=ev,choices={k:v.tolist() for k,v in choices.items()}),separators=(',',':')).encode())
    (D/'probe.json').write_text(json.dumps(dict(summary=summary,pairs=pairs,ledger=ledger,seconds=time.monotonic()-start),indent=1)+'\n')
    print(summary,pairs,flush=True)
if __name__=='__main__':main()
