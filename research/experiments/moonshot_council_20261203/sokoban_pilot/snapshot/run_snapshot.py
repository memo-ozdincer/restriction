import sys,os,json,time,subprocess,concurrent.futures as cf,hashlib
from pathlib import Path
ROOT=Path(__file__).parent;BASE=Path(os.environ['BASE']);sys.path.insert(0,str(BASE))
from prepare import canonical,render,dirs
from run import map_moves,replay,VEC
BIN=BASE/'soksolv'
def invoke(cmd,timeout,out):
 start=time.monotonic()
 try:q=subprocess.run([str(x) for x in cmd],capture_output=True,text=True,timeout=timeout);rc=q.returncode;so=q.stdout;se=q.stderr
 except subprocess.TimeoutExpired as e:rc=-99;so=(e.stdout or b'').decode(errors='replace') if isinstance(e.stdout,bytes) else e.stdout or '';se=(e.stderr or b'').decode(errors='replace') if isinstance(e.stderr,bytes) else e.stderr or ''
 out.with_suffix('.stdout').write_text(so);out.with_suffix('.stderr').write_text(se)
 try:j=json.loads(so)
 except Exception:j={}
 return dict(returncode=rc,wall=time.monotonic()-start,solver=j)
def reach(rows,path):
 f,b,g,p=canonical(rows);b=set(b)
 for a in path:
  dx,dy=VEC[a.lower()];q=p[0]+dx,p[1]+dy;assert q in f
  if q in b:
   r=q[0]+dx,q[1]+dy;assert r in f and r not in b and a.isupper();b.remove(q);b.add(r)
  else:assert not a.isupper()
  p=q
 return f,b,g,p
def donor(arg):
 id,lane=arg;d=ROOT/'donors'/f'{id}-{lane}';d.mkdir(parents=True,exist_ok=True)
 f=BASE/'boards'/id/'frame1.xsb'
 cmd=[BIN,'-t','120','-nodes','400000','-strategy',lane,'-procs','8','-mem','15360','-seed','1','-best-dump',d,f,'1']
 rec=invoke(cmd,140,d/'donor');rec.update(id=id,lane=lane)
 (d/'donor.json').write_text(json.dumps(rec,indent=2));return rec
def suffix(arg):
 id,j,rows,path=arg;d=ROOT/'suffix'/id/str(j);d.mkdir(parents=True,exist_ok=True)
 s=reach(rows,path);grid=render(s,0);(d/'snapshot.xsb').write_text(grid);(d/'prefix.txt').write_text(path)
 common=[BIN,'-t','60','-mem','15360','-procs','8','-seed',str(j)]
 rs=invoke(common+[d/'snapshot.xsb','1'],85,d/'snapshot')
 rn=invoke(common+[BASE/'boards'/id/'frame1.xsb','1'],85,d/'native')
 rec=dict(id=id,j=j,prefix_push=sum(c.isupper() for c in path),on_goals=len(s[1]&s[2]),snapshot=rs,native=rn,verified=False)
 for k,r in [('snapshot',rs),('native',rn)]:
  if r['solver'].get('solved'):
   m=r['solver']['solution'];m=(path+m if k=='snapshot' else m)
   sol=map_moves(m,1);ok,push,tr=replay((BASE/'boards'/id/'original.xsb').read_text().splitlines(),sol);assert ok
   r.update(verified=True,solution=sol,pushes=push,trace=tr);rec['verified']=True
 (d/'result.json').write_text(json.dumps(rec,indent=2));return rec
ids=['117','641','685'];jobs=[(id,lane) for id in ids for lane in ('macro','novelty')]
with cf.ThreadPoolExecutor(max_workers=6) as ex:donors=list(ex.map(donor,jobs))
args=[]
for id in ids:
 rows=(BASE/'boards'/id/'frame1.xsb').read_text().splitlines();seen=set();j=0
 for lane in ('macro','novelty'):
  for f in sorted((ROOT/'donors'/f'{id}-{lane}').glob('*.path')):
   path=f.read_text().strip()
   try:s=reach(rows,path)
   except Exception as e:print('invalid upstream prefix',f,e,flush=True);continue
   key=(tuple(sorted(s[1])),s[3])
   if key in seen:continue
   seen.add(key);j+=1;args.append((id,j,rows,path));print('snapshot',id,lane,f.name,'moves',len(path),'on_goals',len(s[1]&s[2]),flush=True)
with cf.ThreadPoolExecutor(max_workers=18) as ex:rs=list(ex.map(suffix,args))
(ROOT/'results.json').write_text(json.dumps(dict(donors=donors,suffix=rs),indent=2));print('done',len(rs),[(x['id'],x['j']) for x in rs if x['verified']],flush=True)
