from run import *
def main():
    previous=json.load(gzip.open(HERE/'routes.json.gz'))
    compiler=Compiler()
    ck=alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'
    weights,_=alpha.base.read_checkpoint(ck,8)
    A=list(itertools.permutations(range(8),2))
    results=[]
    dense='--dense' in sys.argv
    for panel in previous['result']:
        n=panel['n'];frames=panel['frames']; q=n-8
        roots=[]
        for kind in NAMES:
            for i in range(12,24):
                path=DATA/f'data/Input/{n}/{kind}/test_{i}.txt'
                x=np.loadtxt(path,dtype=np.uint8)
                roots.append(dict(name=kind,id=i,matrix=x.tolist(),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        if dense:
            taken={np.array(r['matrix'],np.uint8).tobytes() for r in roots+panel['roots']}
            roots=[]
            rng=np.random.default_rng(815736+n)
            while len(roots)<24:
                x=rng.integers(2,size=(n,n),dtype=np.uint8)
                elim=x.copy()
                for j in range(n):
                    nz=np.flatnonzero(elim[j:,j])
                    if not len(nz): break
                    k=j+int(nz[0]); elim[[k,j]]=elim[[j,k]]
                    for v in np.flatnonzero(elim[j+1:,j])+j+1: elim[v]^=elim[j]
                else:
                    code=x.tobytes()
                    if code in taken: continue
                    taken.add(code)
                    roots.append(dict(name='fresh_uniform',id=len(roots),matrix=x.tolist(),sha256=hashlib.sha256(code).hexdigest()))
        arms={}
        for arm in ['first8','outer8','proxy8','raw50']:
            start=time.perf_counter()
            tasks=[];prepared=[]
            for root in roots:
                x=np.array(root['matrix'],np.uint8);proposals=[]
                choices=frames[:8] if arm=='first8' else frames
                for j,(k,p) in enumerate(choices):
                    left,mid,right=isolate(alpha.orient(x,k,p))
                    cost=len(left)+len(right)
                    if arm=='proxy8':
                        cost+=len(synth_cnot_count_full_pmh(mid.astype(bool)).data)
                    proposals.append((cost,j,left,mid,right))
                take=sorted(proposals,key=lambda t:(t[0],t[1]))[:8] if arm in ('outer8','proxy8') else proposals
                tasks.extend(take);prepared.append(take)
            after_prepare=time.perf_counter()
            seq,st,calls,unique=alpha.greedy(weights['pi'],np.stack([r[3] for r in tasks]),A)
            after_neural=time.perf_counter()
            idx=0;rr=[]
            for root,take in zip(roots,prepared):
                x=np.array(root['matrix'],np.uint8);candidates=[]
                for cost,j,left,mid,right in take:
                    k,p=frames[j]
                    row=dict(index=j,prescore=cost,status=st[idx],calls=len(seq[idx]))
                    if st[idx]=='solved':
                        inner=[(q+A[a][0],q+A[a][1]) for a in seq[idx]]
                        res=[n*c+t for c,t in back(left+inner+right,k,p)]
                        check(x,res,n);row['raw']=res
                    candidates.append(row);idx+=1
                solved=[r for r in candidates if 'raw' in r]
                need=([min(solved,key=lambda r:len(r['raw']))] if arm=='raw50' and solved else solved)
                for r in need:
                    r['compiled']=compiler.compile(r['raw'],n);check(x,r['compiled'],n)
                rr.append(dict(rows=candidates,win=min((len(row['compiled']) for row in need),default=None)))
            arms[arm]=dict(calls=calls,unique=unique,rows=rr,prepare=after_prepare-start,
                           neural=after_neural-after_prepare,seconds=time.perf_counter()-start)
            counts=[r['win'] for r in rr]
            print(n,arm,len([v for v in counts if v is None]),sum(v for v in counts if v is not None),calls,arms[arm]['seconds'],flush=True)
        results.append(dict(n=n,roots=roots,arms=arms))
        with gzip.GzipFile(HERE/('dense.json.gz' if dense else 'screen.json.gz'),'wb',mtime=0) as f:
            f.write(json.dumps(results,separators=(',',':')).encode())
    compiler.proc.stdin.close();assert compiler.proc.wait()==0
if __name__=='__main__':main()
