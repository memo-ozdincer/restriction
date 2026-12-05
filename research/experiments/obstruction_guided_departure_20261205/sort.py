from run import *
import urllib.request, re, ast, hashlib, functools
SOURCE='https://bertdobbelaere.github.io/sorting_networks.html'
def source():
 path=P/'sort_references.json'
 if not path.exists():
  s=urllib.request.urlopen(SOURCE).read();ds={}
  for m in re.finditer(rb'<tr id="N(13|14)L(\d+)D(\d+)"><td>(.*?)</p>',s,re.S):
   n,g,d=map(int,m.group(1,2,3));shape=m.group(4).split(b'<p class="mono">')[-1]
   ls=[ast.literal_eval(x.decode()) for x in re.findall(rb'\[\(.*?\)\]',shape)]
   assert sum(map(len,ls))==g and len(ls)==d
   if str(n) not in ds or ds[str(n)]['size']>g:ds[str(n)]=dict(size=g,depth=d,net=[x for l in ls for x in l])
  path.write_text(json.dumps(dict(url=SOURCE,sha256=hashlib.sha256(s).hexdigest(),data=ds)))
 return json.loads(path.read_text())['data']
def columns(n,inputs):
 src=[0]*n;dest=[0]*n
 for i,x in enumerate(inputs):
  for j in range(n):
   src[j]|=((x>>j)&1)<<i
   dest[j]|=(j>=n-x.bit_count())<<i
 return src,dest
def execute(net,col):
 x=col.copy()
 for a,b in net:
  u,v=x[a],x[b];x[a]=u&v;x[b]=u|v
 return x
def validnet(net,cols):return execute(net,cols[0])==cols[1]
def failset(net,cols):
 out=execute(net,cols[0]);r=0
 for a,b in zip(out,cols[1]):r|=a^b
 return r
def root(n,ref,cols,rng):
 # generate an independent suboptimal valid construction by random prefix + known sorter,
 # then repeatedly eliminate every individually redundant gate under full zero-one verification.
 pp=list(it.combinations(range(n),2))
 net=[rng.choice(pp) for _ in range(n*2)]+[tuple(v) for v in ref]
 changed=True
 while changed:
  changed=False
  for q in rng.sample(range(len(net)),len(net)):
   v=net[:q]+net[q+1:]
   if validnet(v,cols):net=v;changed=True;break
 return net
def first_bits(x,k):
 out=[]
 while x and len(out)<k:
  a=x&-x;out.append(a.bit_length()-1);x-=a
 return out
def repair(n,net,remove,cols,witnesses,counts):
 base=[g for i,g in enumerate(net) if i not in remove]
 # exact one-insertion completion anywhere; restrict neither location nor comparator pair.
 # all candidates first tested against current fixed bank of failed binary inputs
 # then full 2^n exact check.
 mini=columns(n,witnesses);cur=mini[0].copy()
 for j in range(len(base)+1):
  for a,b in it.combinations(range(n),2):
   x=cur.copy();u,v=x[a],x[b];x[a]=u&v;x[b]=u|v
   counts['candidate']+=1
   if execute(base[j:],x)!=mini[1]:continue
   counts['full']+=1
   cand=base[:j]+[(a,b)]+base[j:]
   if validnet(cand,cols):return cand
  if j<len(base):
   a,b=base[j];u,v=cur[a],cur[b];cur[a]=u&v;cur[b]=u|v
 return None
def test(n,net,cols,seed,budget=24):
 t=time.perf_counter();fail=[failset(net[:i]+net[i+1:],cols) for i in range(len(net))]
 assert all(fail)
 prep=time.perf_counter()-t
 t=time.perf_counter()
 pp=list(it.combinations(range(len(net)),2));r=random.Random(seed);r.shuffle(pp)
 close=sorted(pp,key=lambda q:abs(q[1]-q[0]))
 closetime=time.perf_counter()-t
 t=time.perf_counter()
 overlap=sorted(pp,key=lambda q:-(fail[q[0]]&fail[q[1]]).bit_count()/max(1,(fail[q[0]]|fail[q[1]]).bit_count()))
 ovtime=time.perf_counter()-t
 orders=dict(random=pp,nearby=close,obstruction=overlap)
 out={}
 for m,order in orders.items():
  t=time.perf_counter(); c=Counter();attempts=[];win=None
  for q in order[:budget]:
   # include exact single deletion witnesses and actual joint removal witnesses.
   base=[g for i,g in enumerate(net) if i not in q]
   b=failset(base,cols)
   bank=sorted(set(first_bits(fail[q[0]],8)+first_bits(fail[q[1]],8)+first_bits(b,16)))
   got=repair(n,net,set(q),cols,bank,c);attempts.append(q)
   if got:
    assert len(got)==len(net)-1 and validnet(got,cols);win=got;break
  out[m]=dict(witness=win,attempts=attempts,candidates=c['candidate'],full=c['full'],seconds=time.perf_counter()-t+prep+({'nearby':closetime,'obstruction':ovtime}.get(m,0)))
 return dict(seed=seed,root=net,arms=out,one_deletion_cert=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--n',type=int,required=True);p.add_argument('--roots',type=int,default=8);a=p.parse_args();n=a.n;cols=columns(n,list(range(1<<n)));ref=source()[str(n)]
 assert validnet(ref['net'],cols)
 records=[]
 for s in range(a.roots*5):
  net=root(n,ref['net'],cols,random.Random(20261205+s+n*10000))
  if len(net)<=ref['size']:continue
  records.append(test(n,net,cols,s))
  print(n,s,len(net),{k:(len(v['attempts']) if v['witness'] else None) for k,v in records[-1]['arms'].items()},flush=True)
  (P/f'sort-{n}.json').write_text(json.dumps(dict(n=n,ref=ref,records=records)))
  if len(records)>=a.roots:break
if __name__=='__main__':main()
