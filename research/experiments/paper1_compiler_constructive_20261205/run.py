import concurrent.futures as cf, gzip, hashlib, json, os, pathlib, random, re, subprocess as sp, tempfile, time
P=pathlib.Path(__file__).resolve().parent
ABC=os.environ["ABC"]; SRC=pathlib.Path(os.environ["EPFL"])
OPS=["balance","rewrite","rewrite -z","refactor","refactor -z","dc2"]
RESYN="balance; rewrite; refactor; balance; rewrite; rewrite -z; balance; refactor -z; rewrite -z; balance"
NAMES=["ctrl","dec","cavlc","arbiter","div","hyp"]
ARMS=["random","fixed","raw_feedback","finished_feedback"]
SEEDS=[202612051,202612052]
def invoke(cmd):
 t=time.perf_counter()
 try:
  p=sp.run([ABC,"-c",cmd],text=True,capture_output=True,timeout=15)
  return p.returncode,p.stdout+"\n"+p.stderr,time.perf_counter()-t
 except sp.TimeoutExpired:return -99,"TIMEOUT",time.perf_counter()-t
def stat(o,k):
 m=re.search(r"\b"+k+r"\s*=\s*(\d+).*?\blev\s*=\s*(\d+)",o)
 return list(map(int,m.groups())) if m else None
def sha(b):return hashlib.sha256(b).hexdigest()
def front(x):
 x=set(map(tuple,x));return sorted(p for p in x if not any(q!=p and all(a<=b for a,b in zip(q,p)) for q in x))
def fixed_scripts():
 # 18 unique deterministic multistart programs following shared six.
 return [list(s) for s in [
 ["balance","rewrite","balance","rewrite","balance"],
 ["balance","rewrite -z","balance","rewrite -z","balance"],
 ["balance","refactor","balance","refactor","balance"],
 ["balance","refactor -z","balance","refactor -z","balance"],
 ["dc2"]*2,["dc2"]*3,["dc2"]*5,["balance","dc2","balance"],
 ["dc2","rewrite -z","balance","dc2","balance"],
 ["rewrite","refactor","dc2","rewrite -z","balance"],
 ["rewrite -z","refactor -z","dc2","rewrite","balance"],
 ["refactor","rewrite","refactor -z","rewrite -z","balance"],
 RESYN.split("; ")*2,["dc2"]+RESYN.split("; "),RESYN.split("; ")+["dc2"],
 ["balance","dc2"]*3,["dc2","balance"]*3,["rewrite","rewrite -z","refactor","refactor -z","dc2"]]]
def task(name,arm,seed):
 src=next(SRC.glob("*/"+name+".aig")); r=random.Random(seed); out=[]; cert={}
 shared=[[],["dc2"],RESYN.split("; ")]+[r.choices(OPS,k=5) for _ in range(3)]
 with tempfile.TemporaryDirectory(prefix="p1construct-") as td:
  td=pathlib.Path(td); a=td/"raw.aig"; b=td/"fin.blif"
  for j in range(24):
   parent=None
   if j<6:s=shared[j]
   elif arm=="fixed":s=fixed_scripts()[j-6]
   elif arm=="random":s=r.choices(OPS,k=5)
   else:
    field="raw" if arm=="raw_feedback" else "final"
    pool=[v for v in out if v.get(field) and (field=="raw" or v["valid"]) and 1<=len(v["script"])<=12]
    if not pool:s=r.choices(OPS,k=5)
    else:
     base=pool[0][field];w=[0.2,0.5,0.8][j%3]
     rank=sorted(pool,key=lambda v:(w*v[field][0]/max(1,base[0])+(1-w)*v[field][1]/max(1,base[1]),v["id"]))
     parent=rank[r.randrange(min(3,len(rank)))]; s=parent["script"][:]
     edit=r.randrange(3); i=r.randrange(len(s));op=r.choice(OPS)
     if edit==0:s[i]=op
     elif edit==1 and len(s)<12:s.insert(i,op)
     elif len(s)>1:s.pop(i)
     else:s[i]=op
   a.unlink(missing_ok=True);b.unlink(missing_ok=True)
   row=dict(id=j,script=s,parent=None if parent is None else parent["id"],valid=False,calls=[])
   def call(stage,cmd):
    x=invoke(cmd);row["calls"].append(dict(stage=stage,rc=x[0],log=x[1],seconds=x[2]));return x
   st,o,_=call("gen","read_aiger "+str(src)+"; strash; "+("; ".join(s)+"; " if s else "")+"print_stats; write_aiger -s "+str(a))
   row["raw"]=stat(o,"and")
   if st==0 and row["raw"] and a.exists():
    row["raw_sha"]=sha(a.read_bytes())
    st,o,_=call("finish","read_aiger "+str(a)+"; strash; "+RESYN+"; if -K 6; print_stats; write_blif "+str(b))
    row["final"]=stat(o,"nd")
    if st==0 and row["final"] and b.exists():
     st,o,_=call("cec","cec "+str(src)+" "+str(b))
     row["valid"]=st==0 and "Networks are equivalent" in o
     row["final_sha"]=sha(b.read_bytes())
     if row["valid"]:cert[j]=b.read_text()
   out.append(row)
  xs=front([v["final"] for v in out if v["valid"]]); wits={}
  for x in xs:
   v=next(v for v in out if v["valid"] and tuple(v["final"])==x);j=v["id"]
   b.write_text(cert[j]);x2=invoke("cec -s "+str(src)+" "+str(b))
   wits[j]=dict(blif=cert[j],audit=dict(rc=x2[0],log=x2[1],seconds=x2[2]))
  record=dict(name=name,arm=arm,seed=seed,source_sha=sha(src.read_bytes()),rows=out,front=xs,witnesses=wits)
  outpath=P/f"{name}-{arm}-{seed}.json.gz"; tmp=outpath.with_suffix(".tmp")
  with gzip.open(tmp,"wt") as f:json.dump(record,f,separators=(",",":"))
  tmp.replace(outpath)
  print(name,arm,seed,sum(v["valid"] for v in out),xs,flush=True)
if __name__=="__main__":
 with cf.ProcessPoolExecutor(max_workers=48) as e:
  jobs=[e.submit(task,n,a,s) for n in NAMES for a in ARMS for s in SEEDS]
  for f in cf.as_completed(jobs):f.result()
