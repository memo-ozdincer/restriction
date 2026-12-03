from run import *
def lower(x):
    z=x^np.eye(8,dtype=np.uint8)
    a=z.copy()
    rank=0
    for j in range(8):
        nz=np.flatnonzero(a[rank:,j])
        if not len(nz):continue
        k=rank+int(nz[0]);a[[rank,k]]=a[[k,rank]]
        for r in np.flatnonzero(a[rank+1:,j])+rank+1:a[r]^=a[rank]
        rank+=1
    return max(int(z.any(0).sum()),int(z.any(1).sum()),rank)
def prepare(x,mode):
    n=len(x); tasks=[]
    for j,(k,p) in enumerate(framebank(n)):
        ori=alpha.orient(x,k,p)
        if mode=='fixed':
            l,m,r=prior.isolate(ori);active=list(range(n-8,n))
        else:l,m,r,active=dynamic(ori)
        cost=len(l)+len(r)
        tasks.append((cost+lower(m),j,l,m,r,active,k,p))
    return tasks
def certified(scores,tasks,use_bound=True,batch=1):
    order=sorted([(lb if use_bound else len(l)+len(r),j) for lb,j,l,m,r,*_ in tasks])
    selected=[];touched=[]
    for i in range(0,len(order),batch):
        if len(selected)>=8 and order[i]>=selected[7]:break
        for _,j in order[i:i+batch]:
            touched.append(j)
            if scores[j] is not None:selected.append((scores[j],j))
        selected.sort()
    return [j for s,j in selected[:8]],touched
def archival():
    out=[]
    for file in ['fixed','dynamic','fixed-64','dynamic-64']:
        rows=json.load(gzip.open(HERE/(file+'.json.gz')))
        for r in rows:
            x=np.array(r['x'],np.uint8);tasks=prepare(x,file.split('-')[0])
            bank=r['arms']['alpha'];raw=[len(z['raw']) if 'raw' in z else None for z in bank['candidates']]
            assert all(d is None or lb<=d for d,(lb,*_) in zip(raw,tasks))
            results={}
            for bound in (0,1):
                pick,used=certified(raw,tasks,bound)
                assert pick==bank['ids']['top8of50']
                results[str(bound)]=dict(used=used,calls=sum(bank['candidates'][j]['calls'] for j in used))
            out.append(dict(file=file,name=r['name'],kind=r['kind'],n=r['n'],calls=r['calls'],pick=pick,results=results))
    (HERE/'lazy_audit.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
def live():
    roots=build({64})[3:6]
    w,_=alpha.base.read_checkpoint(alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
    A=list(permutations(range(8),2))
    compiler=prior.Compiler();out=[]
    for root in roots:
        trials=[]
        for batch in (50,4):
            x=np.array(root['x'],np.uint8);n=len(x);native=0;start=time.perf_counter();tasks=prepare(x,'dynamic')
            order=sorted(tasks,key=lambda t:(t[0],t[1]));prep=time.perf_counter()-start;already=[];selected=[];sols={}
            for i in range(0,len(tasks),batch):
                if batch<50 and len(selected)>=8 and order[i][:2]>=selected[7]:break
                request=order[i:i+batch];path,st,calls,_=alpha.greedy(w['pi'],np.stack([t[3] for t in request]),A)
                native+=calls
                for (lb,j,l,mid,r,active,k,p),s,seq in zip(request,st,path):
                    already.append(j)
                    if s!='solved': continue
                    full=l+[(active[A[g][0]],active[A[g][1]]) for g in seq]+r
                    path2=[a*n+b for a,b in prior.back(full,k,p)];prior.check(x,path2,n)
                    assert lb<=len(path2)
                    sols[j]=path2;selected.append((len(path2),j))
                selected.sort()
            gatepaths=[]
            for _,j in selected[:8]:
                p=compiler.compile(sols[j],n);prior.check(x,p,n);gatepaths.append(p)
            trials.append(dict(batch=batch,calls=native,indices=already,picks=selected[:8],circuits=gatepaths,
                               best=min(map(len,gatepaths)),seconds=time.perf_counter()-start,prepare=prep))
        assert trials[0]['picks']==trials[1]['picks'] and trials[0]['circuits']==trials[1]['circuits']
        out.append(dict(name=root['name'],source=root['source'],x=root['x'],trials=trials))
        print(root['name'],[(z['calls'],len(z['indices']),z['seconds'],z['best']) for z in trials],flush=True)
        with gzip.GzipFile(HERE/'lazy_live.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
    compiler.proc.stdin.close();assert compiler.proc.wait()==0
if __name__=='__main__':
    if '--archive' in sys.argv:archival()
    else:live()
