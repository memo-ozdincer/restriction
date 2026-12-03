import gzip,json,itertools,subprocess,time,sys
import numpy as np
from fresh import matrices,module,D,parent,exact
def main():
    confirm="--confirm" in sys.argv
    seed=191765 if confirm else 541227
    exclude=json.load(gzip.open(D/'fresh.json.gz'))['gold'] if confirm else ()
    gold=matrices(seed,exclude);gg=gold.tolist()
    m=module;w,_=m.base.read_checkpoint(m.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
    frames=json.load(open(parent/'8-summary.json'))['coords'][1:]
    m.base.forward(w['pi'],np.zeros((32,64),'f'))
    A=list(itertools.permutations(range(8),2));AI={a:i for i,a in enumerate(A)};codes=[8*c+t for c,t in A]
    start=time.monotonic()
    child=subprocess.Popen(['/tmp/consequence-windows5','--retime-server'],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    assert child.stdout.readline().strip()=='READY';warm=time.monotonic()-start;res={}
    full = "--full" in sys.argv
    for K in ([50] if full else [4,8,50]):
        start=time.monotonic()
        mats=np.stack([m.orient(x,k,p) for x in gold for k,p in frames[:K]])
        seq,st,calls,unique=m.greedy(w['pi'],mats,A); after=time.monotonic()
        sols=[]
        for i in range(len(gold)):
            found=[]
            for j,(kind,perm) in enumerate(frames[:K]):
                idx=i*K+j
                if st[idx]!='solved':continue
                path=[codes[a] for a in m.back(seq[idx],kind,perm,A,AI)];exact(gg[i],path)
                if K<50 or full:
                    child.stdin.write(' '.join(map(str,[8,41817+i*50+j,len(path),*path]))+'\n');child.stdin.flush()
                    rec=json.loads(child.stdout.readline());path=rec['seq'];exact(gg[i],path)
                found.append(path)
            sols.append(min(found,key=len))
        res[K]=dict(total=sum(map(len,sols)),sols=sols,logical=calls,unique=unique,
                    neural_seconds=after-start,wall=time.monotonic()-start)
    child.stdin.close();assert child.wait()==0
    print(warm,{k:{s:v for s,v in r.items() if s!='sols'} for k,r in res.items()})
    (D/('confirm.json' if confirm else 'runtime_full.json' if full else 'runtime.json')).write_text(json.dumps(dict(startup_seconds=warm,arms=res,seed=seed,gold=gg),separators=(',',':'))+'\n')
if __name__=='__main__':main()
