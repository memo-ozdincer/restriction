from run import *
def test(U,c,seed,K=3,budget=64):
 t=time.perf_counter(); b=pools(U,c); cset=set(c); ext=[(w,m) for w,m in b if m.bit_count()<=K and w not in cset]
 groups={}
 for w,m in b:
  if m.bit_count()<=K:groups.setdefault(m,[]).append(w)
 prep=time.perf_counter()-t
 def subs(m):
  q=m
  while q:yield q;q=(q-1)&m
 def pad(m,rng):
  for i in rng.sample([i for i in range(len(c)) if not m>>i&1],K-m.bit_count()):m|=1<<i
  return m
 out={}
 for method in ['random','single','pair','pair512_rank']:
  r=random.Random(seed); t=time.perf_counter(); proposals=0;nodes=0;attempts=[];seen=set();end=None
  order=[]
  if method=='pair512_rank':
   cnt=Counter()
   for _ in range(512):
    a,ma=r.choice(ext);z,mz=r.choice(ext);proposals+=1
    g=ma|mz
    if g.bit_count()<=K and (a&z).bit_count()<=1:cnt[pad(g,r)]+=1
   order=sorted(cnt,key=lambda m:-cnt[m])
  while len(attempts)<budget and proposals<4096:
   proposals+=1
   if method=='random':m=pad(0,r)
   elif method=='single':m=pad(r.choice(ext)[1],r)
   elif method=='pair':
    a,ma=r.choice(ext);z,mz=r.choice(ext);g=ma|mz
    if g.bit_count()>K or (a&z).bit_count()>1:continue
    m=pad(g,r)
   else:
    if not order:break
    m=order.pop(0)
   if m in seen:continue
   seen.add(m);pool=[w for q in subs(m) for w in groups.get(q,())]
   got,nn=finish(pool,K);nodes+=nn;attempts.append((m,nn,got is not None))
   if got:
    end=[w for i,w in enumerate(c) if not m>>i&1]+got;assert valid(end) and len(end)==len(c)+1;break
  out[method]=dict(witness=end,attempts=attempts,nodes=nodes,proposal_draws=proposals,seconds=time.perf_counter()-t+prep)
 return dict(seed=seed,root=c,arms=out)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--n',type=int,required=True);p.add_argument('--roots',type=int,default=24);a=p.parse_args();n=a.n;U=triples(n);ref=known(n);assert len(ref)==n*(n-1)//6 and valid(ref)
 records=[]
 for s in range(5000,5000+a.roots*8):
  c,_=make_root(U,random.Random(20261205+n*10000+s))
  if len(c)==len(ref):continue
  rec=test(U,c,s+n*10000);records.append(rec)
  print(n,s,len(c),{m:(len(v['attempts']) if v['witness'] else None,v['proposal_draws']) for m,v in rec['arms'].items()},flush=True)
  (P/f'online-{n}.json').write_text(json.dumps(dict(n=n,known=ref,records=records)))
  if len(records)>=a.roots:break
