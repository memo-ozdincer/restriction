import itertools,gzip,json,sys,subprocess,time
from pathlib import Path
import numpy as np
from portfolio import D,src,exact
sys.path.insert(0,str(src))
from pmh import orient,back,synth_cnot_count_full_pmh,qiskit

def main():
    data=json.load(gzip.open(D/'fresh.json.gz')); gold=data['gold']
    frames=[(k,tuple(p)) for k,p in json.load(open(src/'8-summary.json'))['coords'][1:]]
    rng=np.random.default_rng(41793)
    while len(frames)<200:
        f=(int(rng.integers(4)),tuple(map(int,rng.permutation(8))))
        if f not in frames:frames.append(f)
    I=np.eye(8,dtype=bool);synth_cnot_count_full_pmh(I)
    t=time.monotonic()
    server=subprocess.Popen(['/tmp/consequence-windows5','--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    assert server.stdout.readline().strip()=='READY';startup=time.monotonic()-t
    rows=[[] for _ in gold];summ={}
    start=time.monotonic()
    for j,(kind,p) in enumerate(frames):
        for i,g in enumerate(gold):
            x=orient(np.array(g,np.uint8),kind,p)
            circ=synth_cnot_count_full_pmh(x.astype(bool),section_size=None)
            ops=[tuple(circ.find_bit(k).index for k in inst.qubits) for inst in circ.data]
            assert all(inst.operation.name=='cx' for inst in circ.data)
            seq=[8*c+t for c,t in back(ops[::-1],kind,p)]
            exact(g,seq)
            server.stdin.write(' '.join(map(str,[8,41817+50*i+j,len(seq),*seq]))+'\n');server.stdin.flush()
            ans=json.loads(server.stdout.readline())['seq'];exact(g,ans)
            rows[i].append(dict(raw=seq,seq=ans))
        if j+1 in [4,8,16,50,100,200]:
            vals=[min(len(v['seq']) for v in rr) for rr in rows];summ[j+1]=dict(lengths=vals,mean=sum(vals)/len(vals),seconds=time.monotonic()-start)
            print(j+1,summ[j+1]['mean'],summ[j+1]['seconds'],flush=True)
    server.stdin.close();assert server.wait()==0
    with gzip.GzipFile(D/'classical_live.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(rows=rows,summary=summ,version=qiskit.__version__,startup= startup,frames=frames),separators=(',',':')).encode())
if __name__=='__main__':main()
