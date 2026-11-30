"""Exact short replay from existing optimizer/RNG capture; no new seed trial."""
import argparse,copy,hashlib,json,time
from pathlib import Path
import numpy as np
import corridor as c
import run as a
import timeline as t
import audit
from portable_pulse import unit

INTERVALS={"acquisition":("same",575,600),"loss":("independent",550,600),"immediate":("same",600,620)}
def arrays(z):return {k:np.asarray(v,np.float32).copy() for k,v in z.items()}
def norm(x):return float(np.sqrt(sum(float(np.sum(v*v,dtype=np.float64)) for v in x.values())))
def diff(x,y):return {k:x[k]-y[k] for k in x}
def cosine(x,y):
 den=norm(x)*norm(y)
 return float(sum(float(np.sum(x[k]*y[k],dtype=np.float64)) for k in x)/den) if den else None
def phash(P):return hashlib.sha256(b"".join(x.tobytes() for x in P.values())).hexdigest()

def restore(cap):
 P=arrays(cap["weights"]);m=arrays(cap["optimizer_m"]);v=arrays(cap["optimizer_v"])
 rngs=[np.random.default_rng(0) for _ in cap["rng_states"]]
 for rng,state in zip(rngs,cap["rng_states"]):rng.bit_generator.state=state
 assert phash(P)==cap["parameter_hash"] and a.hash_state(P,m,v,rngs)==cap["state_hash"]
 return P,m,v,rngs

def mark(P,S):
 # Identical timeline mark definition and dose, with direct two-arm pulse.
 d,don,_=t.native(P,S["donor"],18)
 rec,_,base=t.native(P,S["recipient"],18)
 n=np.linalg.norm(don,axis=1);nz=n>1e-4
 out={"cut_mean_norm":rec["18"]["mean_norm"],"donor_count":int(nz.sum()),
      "true_root_prob":rec["18"]["root_true"]["prob"],"old_root_prob":rec["18"]["root_old"]["prob"]}
 if nz.sum()<2: return {**out,"signature":False,"pulse5.8_separation":None}
 mean=unit(unit(don[nz]).mean(0))
 s=S["recipient"];rows=np.arange(len(s["x"]));signs=[]
 for idx in (s["correct"],1-s["correct"]):
  h0=base.copy();cut=s["cut"][rows,idx]
  h0[rows,cut]=np.clip(h0[rows,cut]+mean*5.8,-1,1)
  st=audit.recurrence(P,s,s["xnone"],12,h0)[-1]
  signs.append(audit.score(P,s,st)["prob"])
 sep=signs[0]-signs[1]
 return {**out,"signature":bool(rec["18"]["mean_norm"]>=3 and sep>=.5),"pulse5.8_separation":sep,"pulse_true":signs[0],"pulse_wrong":signs[1]}

def evaluate(P,banks,S):
 result={name:c.evaluate(P,bs,ticks) for name,(bs,ticks) in banks.items()}
 result["mark"]=mark(P,S)
 return result

def large(P,n):
 return {name:c.evaluate(P,c.bank(seed,n,depth,lo,hi),ticks) for name,seed,depth,lo,hi,ticks in [
 ("long18",180231,2,4,6,18),("verylong32",180232,2,7,9,32),
 ("depth3_18",180233,3,3,4,18),("depth4_12",180234,4,1,2,12)]}

def run(args):
 mode,start,end=INTERVALS[args.interval]
 source=json.loads((Path(args.reference)/f"{mode}-42.json").read_text())
 config=source["config"];ref={x["update"]:x for x in source["captures"]};P,m,v,rngs=restore(ref[start])
 banks={name:(c.bank(seed,args.n,depth,lo,hi),ticks) for name,seed,depth,lo,hi,ticks in [
 ("native6",90001,2,1,2,6),("long18",90003,2,4,6,18),("fresh18",180235,2,4,6,18)]}
 S={k:audit.setup(c.bank(*v)) for k,v in t.BANKS.items()}
 begin=time.monotonic();records=[];errors=[];checks=[]
 large_start=large(P,args.large_n)
 def check(i):
  if i not in ref:return
  digest=a.hash_state(P,m,v,rngs);exp=ref[i]["state_hash"]
  info={"update":i,"actual":digest,"expected":exp,"matches":digest==exp,
      "max_weight_diff":max(float(np.max(np.abs(P[k]-np.array(ref[i]["weights"][k],dtype='f')))) for k in P)}
  checks.append(info)
  if not info["matches"]:errors.append(info)
 check(start)
 records.append(dict(update=start,evaluation=evaluate(P,banks,S),parameter_hash=phash(P),
   state_hash=a.hash_state(P,m,v,rngs),weights={k:v.tolist() for k,v in P.items()},moment_norm=norm(m),variance_norm=norm(v)))
 for i in range(start+1,end+1):
  boards=[c.make_board(rngs[0]) for _ in range(config["batch"])]
  g,counts=a.archive_batch(P,boards,config["groups"],*rngs[1:],mode,config["sigma"])
  prev=copy.deepcopy(P);m0=copy.deepcopy(m);v0=copy.deepcopy(v)
  # Calculate zero-gradient Adam displacement from same pre-step state,
  # without changing actual optimizer, RNG or future training trajectory.
  q=copy.deepcopy(P);z={k:np.zeros_like(x) for k,x in g.items()}
  c.update(q,m0,v0,z,i,config["lr"])
  expected_momentum_step=diff(q,prev)
  m_before=norm(m);v_before=norm(v)
  c.update(P,m,v,g,i,config["lr"])
  step=diff(P,prev)
  d=dict(update=i,evaluation=evaluate(P,banks,S),parameter_hash=phash(P),state_hash=a.hash_state(P,m,v,rngs),
        weights={k:v.tolist() for k,v in P.items()},wins=counts["wins"],mixed=counts["mixed"],
        gradient_norm=norm(g),zero_gradient=bool(not any(np.any(x) for x in g.values())),
        actual_step_norm=norm(step),zero_gradient_counterfactual_step_norm=norm(expected_momentum_step),
        actual_minus_zero_counterfactual_norm=norm(diff(step,expected_momentum_step)),
        actual_vs_zero_counterfactual_cosine=cosine(step,expected_momentum_step),
        m_before=m_before,v_before=v_before,m_after=norm(m),v_after=norm(v),
        active_ticks=counts["active_ticks"],attempts=counts["attempts"])
  if d["zero_gradient"]:assert d["actual_minus_zero_counterfactual_norm"]==0
  records.append(d);check(i)
 final=dict(interval=args.interval,mode=mode,source=source["source"],source_sha256=source["source_sha256"],
   source_numpy=source["source_numpy"],runtime_numpy=np.__version__,config=config,args=vars(args),
   checkpoints=checks,errors=errors,large_start=large_start,large_end=large(P,args.large_n),
   records=records,elapsed=time.monotonic()-begin)
 Path(args.out).parent.mkdir(parents=True,exist_ok=True)
 Path(args.out).write_text(json.dumps(final,separators=(",",":"))+"\n")
 print(args.interval,"checks",checks,"large start/end",large_start["long18"]["exact_mean_success"],final["large_end"]["long18"]["exact_mean_success"],flush=True)
 if errors and not args.allow_different_arithmetic:
  raise AssertionError("archived state hash divergence; result saved as non-exact diagnostic")
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--interval",choices=INTERVALS,required=True)
 p.add_argument("--reference",default="reference");p.add_argument("--out",required=True)
 p.add_argument("--n",type=int,default=64);p.add_argument("--large-n",type=int,default=512)
 p.add_argument("--allow-different-arithmetic",action="store_true");run(p.parse_args())
