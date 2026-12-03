"""Learn the first CNOT from one randomized terminal rollout per training target."""
import os
for key in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import gzip
import hashlib
import itertools
import json
import platform
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent / "consequence_circuit"))
from fresh import module as m, exact, matrices, parent

A = list(itertools.permutations(range(8), 2))
codes = [8*c+t for c,t in A]
I = np.eye(8,dtype=np.uint8)

def roots(seed, count, excluded):
    rng=np.random.default_rng(seed)
    result=[]
    while len(result)<count:
        x=rng.integers(2,size=(8,8),dtype=np.uint8)
        key=x.tobytes()
        if key in excluded: continue
        y=x.copy()
        for j in range(8):
            nz=np.flatnonzero(y[j:,j])
            if not len(nz): break
            k=j+nz[0]
            y[[j,k]]=y[[k,j]]
            for i in range(j+1,8):
                if y[i,j]: y[i]^=y[j]
        else:
            excluded.add(key)
            result.append(x)
    return np.stack(result)

def describe(x, logits):
    ranks=np.argsort(-logits,kind="stable")[:4]
    features=[]
    for i,a in enumerate(ranks):
        c,t=A[a]; row=x[c]^x[t]
        shared=[x.sum()/64, np.trace(x)/8, logits.max(),logits.std()]
        local=[x[c].sum()/8,x[t].sum()/8,row.sum()/8,x[c,t],x[t,c], x[c,c],x[t,t],
               float(row[t])-x[t,t],np.count_nonzero(row!=I[t])-np.count_nonzero(x[t]!=I[t]),
               logits[a]-logits.max(), logits[a]-logits[ranks[-1]]]
        rank=np.eye(4)[i]
        features.append([*shared,*local,*rank,*np.outer(rank,shared+local).ravel()])
    return ranks,np.array(features)

def generate(roots,w,training,compiler):
    explore=np.random.default_rng(735871)
    rows=[];bank=[];samples=unique=0
    for base in range(0,len(roots),256):
        batch=roots[base:base+256]
        logits=m.base.forward(w,batch.reshape(-1,64).astype('f'))
        root_ids=[];chosen=[];actions=[];starts=[]
        for i,x in enumerate(batch):
            order,F=describe(x,logits[i]);bank.append(F)
            branches=[int(explore.integers(4))] if training else range(4)
            for rank in branches:
                a=int(order[rank]);c,t=A[a];y=x.copy();y[t]^=y[c]
                root_ids.append(i);chosen.append(rank);actions.append(a);starts.append(y)
        seq,status,_,u=m.greedy(w,np.stack(starts),A);unique+=u+len(batch)
        grouped=[[] for _ in batch]
        for i,rank,a,tail,end in zip(root_ids,chosen,actions,seq,status):
            path=[codes[k] for k in [a,*tail]]
            counts=len(path);samples+=counts
            opt=[]
            if end=='solved':
                exact(batch[i],path)
                compiler.stdin.write(' '.join(map(str,[8,0,len(path),*path]))+'\n')
                compiler.stdin.flush()
                rec=json.loads(compiler.stdout.readline())
                opt=rec['seq']
                exact(batch[i],opt)
            grouped[i].append(dict(rank=rank,raw=path,optimized=opt,solved=end=='solved'))
        rows.extend(grouped)
    return rows,np.stack(bank),dict(logical_path_decisions=samples,root_plus_unique_tail_states=unique)

def costs(row):
    return [len(row[k]) if row['solved'] else 100 for k in ['raw','optimized']]

def main():
    checkpoint=m.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'
    w,meta=m.base.read_checkpoint(checkpoint,8)
    exclude={mat.tobytes() for mat in matrices()}
    for mat in json.load(gzip.open(parent/'8-raw.json.gz'))['gold']:
        exclude.add(np.array(mat,np.uint8).tobytes())
    train=roots(918371,8192,exclude); test=roots(918372,1024,exclude)
    exe='/tmp/selection-training-windows5'
    subprocess.run(['c++','-O3','-std=c++17','-DLOCAL_WIDTH=5',str(D.parent/'consequence_circuit/windows.cpp'),'-o',exe],check=True)
    start=time.monotonic()
    child=subprocess.Popen([exe,'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    assert child.stdout.readline().strip()=='READY'
    tr,X,train_stats=generate(train,w['pi'],True,child)
    ranks=np.array([row[0]['rank'] for row in tr])
    features=X[np.arange(len(X)),ranks,:]
    mean=features.mean(0); std=features.std(0);std[std<1e-10]=1
    Z=(features-mean)/std
    Y=np.array([costs(row[0]) for row in tr]);ybar=Y.mean(0)
    weights=np.linalg.solve(Z.T@Z+0.01*len(Z)*np.eye(Z.shape[1]),Z.T@(Y-ybar))
    const=int(np.argmin([Y[ranks==i,1].mean() for i in range(4)]))
    print('Fit complete', time.monotonic()-start, 'rank costs', [Y[ranks==i].mean(0).tolist() for i in range(4)],flush=True)
    ev,F,test_stats=generate(test,w['pi'],False,child)
    child.stdin.close(); assert child.wait()==0
    E=np.array([[costs(action) for action in row] for row in ev])
    pred=(F-mean)/std@weights+ybar
    ix=np.arange(len(test))
    choices=dict(native=np.zeros(len(ix),int),constant=np.full(len(ix),const),raw_fit=pred[:,:,0].argmin(1),
        compiled_fit=pred[:,:,1].argmin(1),oracle_raw=E[:,:,0].argmin(1),oracle_compiled=E[:,:,1].argmin(1))
    scores={}
    for name,actions in choices.items():
        v=E[ix,actions];scores[name]=dict(choices=np.bincount(actions,minlength=4).tolist(),mean=v.mean(0).tolist(),solved=int((v[:,1]!=100).sum()))
    raw=E[ix,choices['raw_fit'],1]; comp=E[ix,choices['compiled_fit'],1]
    rng=np.random.default_rng(927387)
    delta=comp-raw
    ci=np.quantile(delta[rng.integers(0,len(delta),size=(2000,len(delta)))].mean(1),[.025,.975])
    strict=np.all((E[:,:,0]>E[:,:,0].min(1)[:,None]) | (E[:,:,1]>E[:,:,1].min(1)[:,None]),axis=1)
    for filename,data in [('train.json.gz',dict(matrices=train.tolist(),rows=tr)),('test.json.gz',dict(matrices=test.tolist(),rows=ev,choices={k:v.tolist() for k,v in choices.items()},prediction=pred.tolist()))]:
        with gzip.GzipFile(D/filename,'wb',mtime=0) as f:f.write(json.dumps(data,separators=(',',':')).encode())
    summary=dict(scores=scores,train_stats=train_stats,test_stats=test_stats,training_compilations=int((Y[:,1]!=100).sum()),
        test_compilations=int((E[:,:,1]!=100).sum()),train_mean_by_rank=[Y[ranks==i].mean(0).tolist() for i in range(4)],constant=const,
        compiled_fit_vs_raw=dict(improve=int(sum(delta<0)),worsen=int(sum(delta>0)),tie=int(sum(delta==0)),mean=float(delta.mean()),ci=ci.tolist(),both_solved_difference_sum=int(delta[(raw<100)&(comp<100)].sum()),solve_flips=int(sum((raw==100)!=(comp==100)))),
        strict_reversal=int(strict.sum()),seconds=time.monotonic()-start,hardware=platform.machine(),git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        weight_sha256=meta['sha'],python=sys.version,numpy=np.__version__,
        training_digest=hashlib.sha256(train.tobytes()).hexdigest(),test_digest=hashlib.sha256(test.tobytes()).hexdigest(),
        root_policy=dict(center=mean.tolist(),scale=std.tolist(),reward_mean=ybar.tolist(),weights=weights.tolist()))
    (D/'summary.json').write_text(json.dumps(summary,indent=1)+'\n')
    print(scores,summary['compiled_fit_vs_raw'],flush=True)
if __name__=='__main__': main()
