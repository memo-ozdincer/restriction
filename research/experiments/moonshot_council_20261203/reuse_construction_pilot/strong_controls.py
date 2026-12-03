from run import *
import subprocess
def pms(mat,section):
 c=synth_cnot_count_full_pmh(mat.astype(bool),section_size=section);seq=[]
 for ins in c.data:
  assert ins.operation.name=='cx';seq.append(tuple(c.find_bit(q).index for q in ins.qubits))
 return seq[::-1]
def vector_batch(mats):
 if not len(mats):return [],[]
 n=len(mats[0]);s=f'{n} {len(mats)}\n'
 for m in mats:s+=' '.join(str(sum(int(m[i,j])<<j for j in range(n))) for i in range(n))+'\n'
 q=subprocess.run(['/tmp/reuse-vector-greedy'],input=s,text=True,capture_output=True,timeout=180);assert q.returncode==0,q.stderr
 out=[];meta=[]
 for m,line in zip(mats,q.stdout.splitlines()):
  fields=line.split();ok,ln,num=map(int,fields[:3]);sec=float(fields[3]);seq=list(zip(map(int,fields[4::2]),map(int,fields[5::2])));assert len(seq)==ln
  if ok:verify(m,seq,n==8)
  out.append(seq if ok else None);meta.append(dict(candidates=num,seconds=sec,length=ln,solved=bool(ok)))
 assert len(out)==len(mats)
 return out,meta
if __name__=='__main__':
 for n in (8,16,32,64):
  d=json.loads(gzip.open(P/f'raw{n}.json.gz').read());rows=d['rows'];mats=np.asarray([r['root'] for r in rows],np.uint8);local=np.asarray([b['matrix'] for r in rows for b in r['blocks']],np.uint8);ports=[frame(x,k,range(8)) for x in local for k in range(4)]
  v,vm=vector_batch(ports);ll=[]
  for i,x in enumerate(local):
   opts=[]
   for k in range(4):
    z=v[4*i+k]
    if z is not None:a=back(z,k,range(8));verify(x,a,True);opts.append(a)
   ll.append(min(opts,key=len,default=None))
  ltime=sum(x['seconds'] for x in vm);lcand=sum(x['candidates'] for x in vm);port=[frame(x,k,range(n)) for x in mats for k in range(4)]
  vv,vmeta=vector_batch(port);vtime=sum(x['seconds'] for x in vmeta);vcand=sum(x['candidates'] for x in vmeta);ret=[];pt=0.;sections=sorted(set(range(2,9))|{max(2,n//4)});sections=[x for x in sections if x<=n]
  for i,x in enumerate(mats):
   r=rows[i];opts=[]
   for k in range(4):
    z=vv[4*i+k]
    if z is not None:a=back(z,k,range(n));verify(x,a,n==8);opts.append(a)
   g=min(opts,key=len,default=None);ls=ll[i*(n//8):(i+1)*(n//8)];seq=[];localvalid=all(z is not None for z in ls)
   if localvalid:
    for b,a in zip(r['blocks'],ls):c=b['column'];seq+=list(map(tuple,b['swap']))+[(c+u,c+v) for u,v in a]+list(map(tuple,b['clear']))
    verify(x,seq,n==8)
   candidates=[]
   for k in range(4):
    m=frame(x,k,range(n))
    for sec in sections:
     now=time.monotonic();a=back(pms(m,sec),k,range(n));pt+=time.monotonic()-now;verify(x,a,n==8);candidates.append((len(a),k,sec,a))
   best=min(candidates)
   ret.append(dict(learned=r['lengths']['learned'],local_vector_len=len(seq) if localvalid else None,local_vector_seq=seq if localvalid else None,global_vector_len=None if g is None else len(g),global_vector_seq=g,global_pmh_tuned=best[0],global_pmh_best=best,all_tuned_lengths=[(l,k,s) for l,k,s,a in candidates]))
  def summary(k):
   v=[r for r in ret if r[k] is not None];return dict(solved=len(v),mean=float(np.mean([r[k] for r in v])),learned_better=sum(r['learned']<r[k] for r in v),learned_equal=sum(r['learned']==r[k] for r in v),learned_worse=sum(r['learned']>r[k] for r in v))
  out=dict(n=n,summary={k:summary(k) for k in ('local_vector_len','global_vector_len','global_pmh_tuned')},timing=dict(local_vector_seconds=ltime,local_vector_candidates=lcand,global_vector_seconds=vtime,global_vector_candidates=vcand,global_pmh_sections=sections,global_pmh_tuned_seconds=pt),rows=ret)
  print(n,out['summary'],out['timing'],flush=True)
  with gzip.GzipFile(P/f'strong{n}.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
