import concurrent.futures as cf,json,os,time,subprocess,hashlib,sys,resource
from pathlib import Path
from prepare import canonical,transform,dirs
ROOT=Path(__file__).parent
CHARS='urdl';VEC=dict(zip(CHARS,dirs))
def replay(rows,moves):
 f,b,g,p=canonical(rows);b=set(b);push=0;trace=[]
 for a in moves:
  if a.lower() not in VEC:raise ValueError(a)
  dx,dy=VEC[a.lower()];q=(p[0]+dx,p[1]+dy)
  if q not in f:raise ValueError(('wall',p,a))
  if q in b:
   r=(q[0]+dx,q[1]+dy)
   if r in b or r not in f:raise ValueError(('blocked',p,a))
   if not a.isupper():raise ValueError('lowercase push')
   b.remove(q);b.add(r);push+=1;trace.append([push,len(b&g)])
  elif a.isupper():raise ValueError('uppercase no push')
  p=q
 return b==g,push,trace
def map_moves(m,frame):
 inverse={transform(v,frame):a for a,v in VEC.items()}
 return ''.join(inverse[VEC[a.lower()]].upper() if a.isupper() else inverse[VEC[a.lower()]] for a in m)
def run(arg):
 id,arm,k=arg;frame=k if arm=='frames' else 0;path=ROOT/'boards'/id/f'frame{frame}.xsb';start=time.monotonic();out=ROOT/'raw'/f'{id}-{arm}-{k}';out.parent.mkdir(exist_ok=True)
 cmd=[str(ROOT/'soksolv'),'-t','60','-mem','15360','-procs','8','-seed',str(k),'-trace',str(path),'1']
 try:
  q=subprocess.run(cmd,capture_output=True,text=True,timeout=85);rc=q.returncode;stdout=q.stdout;stderr=q.stderr
 except subprocess.TimeoutExpired as e:rc=-99;stdout=(e.stdout or b'').decode(errors='replace') if isinstance(e.stdout,bytes) else e.stdout or '';stderr=(e.stderr or b'').decode(errors='replace') if isinstance(e.stderr,bytes) else e.stderr or ''
 out.with_suffix('.stdout').write_text(stdout);out.with_suffix('.stderr').write_text(stderr)
 rec=dict(id=id,arm=arm,seed=k,frame=frame,returncode=rc,wall=time.monotonic()-start,stdout_sha=hashlib.sha256(stdout.encode()).hexdigest(),stderr_sha=hashlib.sha256(stderr.encode()).hexdigest(),verified=False)
 try:
  j=json.loads(stdout);rec['solver']=j
  if j.get('solved'):
   m=j['solution'];sol=map_moves(m,frame);orig=(ROOT/'boards'/id/'original.xsb').read_text().splitlines();ok,push,trace=replay(orig,sol)
   rec.update(verified=bool(ok and push>0),original_solution=sol,pushes=push,trace=trace)
   assert ok and push==j['pushes'] and len(sol)==j['moves']
 except Exception as e:rec['error']=str(e)
 out.with_suffix('.json').write_text(json.dumps(rec,indent=2));return rec
if __name__=='__main__':
 panel=json.loads((ROOT/'panel.json').read_text())['rows'];jobs=[(r['id'],arm,k) for k in range(8) for r in panel for arm in ('native','frames')]
 start=time.monotonic();records=[]
 with cf.ThreadPoolExecutor(max_workers=24) as ex:
  for i,res in enumerate(ex.map(run,jobs)):
   records.append(res)
   if (i+1)%16==0 or res['verified']:print(i+1,len(jobs),res['id'],res['arm'],res['verified'],round(time.monotonic()-start,1),flush=True)
 # keep raw individual logs plus combined JSON
 (ROOT/'results.json').write_text(json.dumps(records,indent=2))
 print('done',len(records),sum(r['verified'] for r in records),time.monotonic()-start,flush=True)
