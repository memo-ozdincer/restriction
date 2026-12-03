from run import *
from suite import rows_of,encode,apply

def descend(x):
    n=len(x)
    a=x.copy();pre=[];post=[]
    while True:
        best=None
        for side,z in enumerate((a,a.T)):
            rows=encode(z)
            counts=[r.bit_count() for r in rows]
            for c,xr in enumerate(rows):
                for t,yr in enumerate(rows):
                    if c==t:continue
                    gain=counts[t]-(xr^yr).bit_count()
                    if gain>0 and (best is None or gain>best[0]):best=(gain,side,c,t)
        if best is None:return pre,a,post[::-1]
        _,side,c,t=best
        if side:
            a[:,t]^=a[:,c]
            post.append((t,c))
        else:
            a[t]^=a[c]
            pre.append((c,t))

def golay(x):
    k=len(x)//2
    h=x[k:,:k].copy()
    prep=[]
    while True:
        choices=[(int((h[:,a]&h[:,b]).sum())-int((h[:,b]&~h[:,a]).sum()),a,b) for a in range(k) for b in range(k) if a!=b]
        gain,a,b=max(choices)
        if gain<=2:break
        h[:,a]^=h[:,b]
        prep.append((a,b))
    forward=prep+[(i,k+j) for i in range(k) for j in range(k) if h[j,i]]+prep[::-1]
    assert apply(2*k,forward)==encode(x)
    return forward

def main():
    comp=prior.Compiler();ans=[]
    for root in build({16,24,32}):
        n=root['n'];x=np.array(root['x'],np.uint8);records=[]
        for j,(k,p) in enumerate(framebank(n)[:8]):
            m=alpha.orient(x,k,p)
            l,mid,r=descend(m)
            a,b,c=prior.isolate(mid)
            residual=pmh(b)
            inner=[(n-8+u,n-8+v) for u,v in residual]
            seq=[u*n+v for u,v in prior.back(l+a+inner+c+r,k,p)]
            prior.check(x,seq,n);opt=comp.compile(seq,n);prior.check(x,opt,n)
            records.append(dict(raw=seq,opt=opt,descent=len(l)+len(r)))
        item=dict(name=root['name'],n=n,records=records)
        if root['name']=='extended_golay':
            item['shared']=golay(x)
        ans.append(item)
    comp.proc.stdin.close();assert comp.proc.wait()==0
    with gzip.GzipFile(HERE/'classical.json.gz','wb',mtime=0) as f:f.write(json.dumps(ans,separators=(',',':')).encode())
if __name__=='__main__':main()
