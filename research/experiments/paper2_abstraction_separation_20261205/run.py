from pathlib import Path
import sys,json,time,gzip,hashlib
from fractions import Fraction as Q
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'paper2_relational_trace_20261203'))
from suffix_reset import graph, load, b
EPS=Q(1,100000);H=16;T=48
zero=((Q(0),)*H,)*2
def coarse(k):
    if not k:return ()
    r=0
    for a,c in reversed(k):
        if a not in (1,2):break
        r+=1
    return (*k[-1],r)
def merge(boxes):
    boxes=list(boxes);assert boxes
    return (tuple(min(z[0][i] for z in boxes) for i in range(H)),tuple(max(z[1][i] for z in boxes) for i in range(H)))
def inner(w,x,y,tag):
    z=b.mul(x,w['self'])
    if y is not None:z=b.add(z,b.mul(y,w['near']))
    o=tuple(sum(Q(v)*w['obs'][i][j] for i,v in enumerate(tag))+w['bias'][j] for j in range(H))
    l,u=b.shift(z,o)
    # opposite directed enclosures give an INNER mandatory hull.
    lo=tuple(b.tanh_bound(v,True)-EPS for v in l)
    hi=tuple(b.tanh_bound(v,False)+EPS for v in u)
    assert all(a<=c for a,c in zip(lo,hi))
    return lo,hi
def operand(a):return (a//2,a%2,0,0)
def minread(w,key,z):
    a,c,_=key;v=a//2+a%2+c
    out=[]
    for nm,bit in [('sum',v%2),('carry',v//2)]:
        sign=2*bit-1;vct=tuple(sign*x for x in w[nm]);corner=tuple(z[0][i] if x>=0 else z[1][i] for i,x in enumerate(vct))
        margin=sum(a*x for a,x in zip(corner,vct))+sign*w[nm+'_b'][0]
        out.append((margin,nm,bit,corner))
    return min(out,key=lambda z:z[0])
def encode(z):return [[str(x) for x in row] for row in z]
def panel(arg):
    s,c=arg;start=time.monotonic()
    path,w0=load(s);w={k:b.dyadic(v) for k,v in w0.items()}
    keys,_,edges,_=graph(2,c,3)
    ck=sorted({coarse(k) for k in keys});ce=sorted({(coarse(k),coarse(q),a) for k,q,a in edges})
    assert len(keys)==133 and len(edges)==492
    # verify positive comparator metadata and exact frozen identity; full replay was archived.
    pp=P.parent/'paper2_relational_trace_20261203'/f'suffix-proof-{s}-{c}-2-3.json.gz'
    fine=json.load(gzip.open(pp,'rt'));assert fine['source_sha']==b.hashfile(path) and fine['proof']['proved'] and fine['proof']['entry']==T and fine['proof']['epsilon']=='1e-5'
    assert fine['proof']['modes']==len(keys) and fine['proof']['edges']==len(edges)
    incoming={k:[e for e in ce if e[1]==k] for k in ck if k}
    h={k:zero for k in ck};es={e:zero for e in ce};records=[]
    def record(t,stage):
        m,k,rr=min((minread(w,k,z)[0],k,minread(w,k,z)) for k,z in h.items() if k)
        records.append({'tick':t,'stage':stage,'minimum_margin':float(m),'mode':k,'readout':rr[1]})
        return m,k,rr
    for t in range(1,T+1):
        new={e:inner(w,es[e],h[e[0]],operand(e[2])) for e in ce}
        h={():inner(w,h[()],None,(0,0,1,c)),**{k:merge(new[e] for e in incoming[k]) for k in incoming}}
        es=new; m,k,rr=record(t,'entry')
    if m>0:
        for idx in range(1,65):
            images={e:inner(w,h[e[1]],h[e[0]],operand(e[2])) for e in ce}
            h={():merge((h[()],inner(w,h[()],None,(0,0,1,c)))),**{k:merge([h[k]]+[images[e] for e in incoming[k]]) for k in incoming}}
            m,k,rr=record(T+idx,'tail')
            if m<=0:break
    res={'stream':s,'carry':c,'source_sha256':b.hashfile(path),'fine_certificate_sha256':b.hashfile(pp),'fine_modes':len(keys),'fine_edges':len(edges),'coarse_modes':len(ck),'coarse_edges':len(ce),'result':'IMPOSSIBLE_DEFINED_CLASS' if m<=0 else 'UNKNOWN','records':records,'seconds':time.monotonic()-start,'final_exact_margin':str(m),'mode':k,'readout':rr[1],'true_bit':rr[2],'forced_corner':[str(x) for x in rr[3]],'mandatory_box':encode(h[k])}
    (P/f'panel-{s}-{c}.json').write_text(json.dumps(res,indent=2)+'\n')
    print(s,c,res['result'],records[-1],res['seconds'],flush=True)
    return res['result']
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(panel,[(1,0),(1,1),(2,0),(2,1)]))
