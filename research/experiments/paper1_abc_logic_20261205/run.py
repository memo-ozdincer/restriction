import hashlib,subprocess,time,random,re,tempfile,pathlib,json,itertools,os,concurrent.futures,gzip
P=pathlib.Path(__file__).parent
SRC=pathlib.Path(os.environ.get('EPFL','/tmp/p1-epfl-benchmarks'))
ABC=os.environ.get('ABC','/tmp/p1-yosys-bottle/yosys/0.71/bin/yosys-abc')
RESYN='balance; rewrite; refactor; balance; rewrite; rewrite -z; balance; refactor -z; rewrite -z; balance'
OPS=['balance','rewrite','rewrite -z','refactor','refactor -z','dc2']
NAMES=['adder','bar','max','sin','log2','multiplier','sqrt','square','priority','int2float','voter']
def invoke(cmd,timeout=30):
 t=time.perf_counter()
 try:
  p=subprocess.run([ABC,'-c',cmd],text=True,capture_output=True,timeout=timeout)
  return p.returncode,p.stdout+'\n'+p.stderr,time.perf_counter()-t
 except subprocess.TimeoutExpired:return -99,'TIMEOUT',time.perf_counter()-t
def stat(o,typ):
 m=re.search(r'\b'+typ+r'\s*=\s*(\d+).*?\blev\s*=\s*(\d+)',o)
 return list(map(int,m.groups())) if m else None
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pareto(xs):return {tuple(x) for x in xs if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in xs)}
def task(name):
 src=next(SRC.glob('*/'+name+'.aig'));r=random.Random(20261205)
 scripts=['','dc2',RESYN]+['; '.join(r.choices(OPS,k=5)) for _ in range(24)]
 out=[];cert={}
 with tempfile.TemporaryDirectory(prefix='p1abc-') as tmp:
  tmp=pathlib.Path(tmp);a=tmp/'candidate.aig';b=tmp/'final.blif'
  for j,script in enumerate(scripts):
   if a.exists():a.unlink()
   if b.exists():b.unlink()
   st,o,t=invoke('read_aiger '+str(src)+'; strash; '+(script+'; ' if script else '')+'print_stats; write_aiger -s '+str(a))
   raw=stat(o,'and');row=dict(id=j,script=script,raw=raw,gen_seconds=t,gen_log=o,valid=False)
   if st or raw is None or not a.exists():out.append(row);continue
   st,o,t=invoke('read_aiger '+str(a)+'; strash; '+RESYN+'; if -K 6; print_stats; write_blif '+str(b))
   final=stat(o,'nd');row.update(final=final,finish_seconds=t,finish_log=o,raw_sha=digest(a))
   if st or final is None or not b.exists():out.append(row);continue
   st,o,t=invoke('cec '+str(src)+' '+str(b));ok=(st==0 and 'Networks are equivalent' in o)
   row.update(valid=ok,cec_seconds=t,cec_log=o,final_sha=digest(b));out.append(row)
   if ok:cert[j]=b.read_bytes()
  valid=[z for z in out if z['valid']]
  front=pareto([tuple(z['final']) for z in valid]);summary={}
  for arm,rs in [('top4',sorted(valid,key=lambda z:(z['raw'][0],z['id']))[:4]),('top8',sorted(valid,key=lambda z:(z['raw'][0],z['id']))[:8]),('all',valid),('fixed',[z for z in valid if z['id']<3])]:
   if not rs:continue
   p=pareto([tuple(z['final']) for z in rs]);summary[arm]=dict(count=len(rs),recall=len(front&p)/len(front),front=sorted(p),best=[min(z['final'][i] for z in rs) for i in (0,1)],time=sum(z['finish_seconds']+z['cec_seconds'] for z in rs)+sum(z['gen_seconds'] for z in out))
  # selected exact witness BLIF only in gz, output is standard text
  record=dict(name=name,input_path=str(src.relative_to(SRC)),source_sha=digest(src),candidates=out,summary=summary)
  with gzip.open(P/(name+'-witnesses.json.gz'),'wt') as f:json.dump({j:cert[j].decode(errors='strict') for j in cert if tuple(out[j]['final']) in front},f,separators=(',',':'))
 return record
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=3);a=p.parse_args();rs=[]
 with concurrent.futures.ProcessPoolExecutor(a.workers) as ex:
  for f in concurrent.futures.as_completed([ex.submit(task,n) for n in NAMES]):
   z=f.result();rs.append(z);print(z['name'],z['summary'],flush=True)
   with gzip.open(P/'results.json.gz','wt') as o:json.dump(dict(abc_version=invoke('version')[1],source_commit=subprocess.check_output(['git','-C',str(SRC),'rev-parse','HEAD'],text=True).strip(),records=rs),o,separators=(',',':'))
