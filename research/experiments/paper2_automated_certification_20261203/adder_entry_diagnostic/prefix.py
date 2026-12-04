from run import *
import time
from concurrent.futures import ProcessPoolExecutor
def make_proof(f):
 r=json.loads(f.read_text());p=EX/r['source'];assert hashfile(p)==r['source_sha']
 raw=json.loads(p.read_text())['weights'];w={k:dyadic(v) for k,v in raw.items()};S,N,b=w['self'],w['near'],w['bias'];H=len(b);E=Q('1e-5')
 zero=((Q(0),)*H,(Q(0),)*H);B={k:tuple(tuple(Q(str(v)) for v in row) for row in v) for k,v in r['proposal'].items()}
 def F(z,a,c=None):
    u=mul(z,S)
    if c is not None:u=add(u,mul(c,N))
    off=tuple(sum(Q(t)*w['obs'][i][j] for i,t in enumerate(a))+b[j] for j in range(H))
    return tuple(tuple(tanh_bound(v,bool(i))+(-E if i==0 else E) for v in row) for i,row in enumerate(shift(u,off)))
 def rd(box,kind,label):
    q=shift(mul(box,tuple((v,) for v in w[kind])),(w[kind+'_b'][0],));v=q[0][0] if label else -q[1][0]
    return v
 def mk(c,pairs):
    h=[];v=c
    for a,b in pairs:h.append(f'{a}{b}{v}');v=(a+b+v)//2
    return ('L'+str(c) if not h else 'B'+'_'.join(h)),v
 def pack(z):return [[str(v) for v in row] for row in z]
 def process(c,pairs,prev=None):
    k,co=mk(c,pairs);tar=B[k];tag=[0,0,1,c] if not pairs else [*pairs[-1],0,0]
    pr=None if prev is None else B[prev['class']]
    im=F(tar,tag,pr)
    inv=contain(im,tar)
    margins=[] if not pairs else [rd(tar,'sum',sum(map(int,k[-3:]))%2),rd(tar,'carry',co)]
    ok=inv and all(v>0 for v in margins)
    h=zero;tube=[zero];entry=None
    for t in range(1,257):
      ph=None if prev is None else prev['tube'][min(t-1,len(prev['tube'])-1)]
      h=F(h,tag,ph);tube.append(h)
      prev_settled=prev is None or (prev['entry'] is not None and t>=prev['entry'])
      if ok and prev_settled and contain(h,tar):
        entry=t;tube[-1]=tar;break
    # If previous branch failed, cannot declare settlement though still
    # propagate full exact tube for subsequent positions.
    return dict(class_=k,classkey=k,entry=entry,tube=tube,invariant=inv,margin=[float(v) for v in margins],image=pack(im))
 # make dict alias for prior state's class lookup
 data={};out=[];t0=time.monotonic()
 for d in range(4):
   for c,ps in product(range(2),product(product(range(2),repeat=2),repeat=d)):
    prev=data.get((c,ps[:-1])) if d else None
    rec=process(c,ps,prev);rec['class']=rec['class_'];data[(c,ps)]=rec
    # keep entry and final interval, exact invariant image. Detailed tube widths for failures.
    out.append(dict(carry=c,pairs=ps,depth=d,class_=rec['class_'],entry=rec['entry'],invariant=rec['invariant'],margin=rec['margin'],invariant_image=rec['image'],last_interval=pack(rec['tube'][-1]),history_max_width=[float(max(v-u for u,v in zip(*b))) for b in rec['tube']]))
   print(f.name,d,sum(x['entry'] is not None for x in out if x['depth']==d),sum(x['depth']==d for x in out),flush=True)
 result=dict(candidate=f.name,source=r['source'],source_sha=r['source_sha'],seconds=time.monotonic()-t0,epsilon='1e-5',rows=out)
 (P/f'prefix-{f.name}').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
 files=[P.parent/'adder_context'/f'K3-noise30-{i}.json' for i in (1,2)]
 with ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(make_proof,files))
