import os
for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import gzip, hashlib, importlib.util, itertools, json, subprocess, sys, time
from pathlib import Path
import numpy as np

D=Path(__file__).resolve().parent
parent=D.parent/'alphacnot_deep_20261203/larger'
spec=importlib.util.spec_from_file_location('old_alpha',parent/'run.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
from portfolio import exact
def matrices(seed=541227,exclude=()):
    rng=np.random.default_rng(seed);out=[]
    public=set(np.array(m,np.uint8).tobytes() for m in json.load(gzip.open(parent/'8-raw.json.gz'))['gold'])
    public.update(np.array(m,np.uint8).tobytes() for m in exclude)
    while len(out)<100:
        x=rng.integers(2,size=(8,8),dtype=np.uint8);elim=x.copy()
        for j in range(8):
            nz=np.flatnonzero(elim[j:,j])
            if len(nz)==0:break
            k=j+nz[0];elim[[j,k]]=elim[[k,j]]
            for i in range(j+1,8):
                if elim[i,j]:elim[i]^=elim[j]
        else:
            if x.tobytes() not in public:out.append(x);public.add(x.tobytes())
    return np.stack(out)
def main():
    m=module
    gold=matrices()
    checkpoint=m.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'
    w,_=m.base.read_checkpoint(checkpoint,8);m.base.forward(w['pi'],np.zeros((32,64),'f'))
    frames=json.load(open(parent/'8-summary.json'))['coords'][1:]
    A=list(itertools.permutations(range(8),2)); AI={p:i for i,p in enumerate(A)}
    C=[8*c+t for c,t in A]; output={'gold':gold.tolist(),'sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),'cells':{}}
    for K in (16,50):
        t0=time.monotonic();mat=np.stack([m.orient(x,k,p) for x in gold for k,p in frames[:K]])
        seq,status,calls,unique=m.greedy(w['pi'],mat,A)
        rows=[];probes=[]
        for i,x in enumerate(gold):
            cur=[]
            for j,(k,p) in enumerate(frames[:K]):
                z=i*K+j;ss=[C[a] for a in m.back(seq[z],k,p,A,AI)]
                r=dict(seq=ss,status=status[z]);cur.append(r)
                if status[z]=='solved':
                    exact(output['gold'][i],ss);probes.append(' '.join(map(str,[8,41817+i*50+j,len(ss),*ss])))
            rows.append(cur)
        t1=time.monotonic()
        proc=subprocess.run(['/tmp/consequence-windows'],input='\n'.join(probes)+'\n',text=True,capture_output=True,check=True)
        lines=iter(proc.stdout.splitlines());totals={}
        for i,row in enumerate(rows):
            for r in row:
                if r['status']!='solved':continue
                for k in ('retime','contiguous','random'):
                    z=json.loads(next(lines));exact(output['gold'][i],z['seq'])
                    r[k]={s:z[s] for s in ('seq','us','probes')}
        t2=time.monotonic()
        for k in ('base','retime','contiguous','random'):
            lens=[min(len(r['seq'] if k=='base' else r[k]['seq']) for r in row if r['status']=='solved') for row in rows]
            totals[k]=dict(total=sum(lens),lengths=lens)
        output['cells'][K]=dict(logical=calls,unique=unique,proposal_seconds=t1-t0,all_postprocess_and_verification_seconds=t2-t1,totals=totals,rows=rows)
        print(K,calls,unique,t1-t0,t2-t1,{k:z['total'] for k,z in totals.items()},flush=True)
    with gzip.GzipFile(D/'fresh.json.gz','wb',mtime=0) as f:f.write(json.dumps(output,separators=(',',':')).encode())
if __name__=='__main__':main()
