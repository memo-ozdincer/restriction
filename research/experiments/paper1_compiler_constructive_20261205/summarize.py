"""Parse retrieved compact cells. No solver or experiment execution."""
import collections, gzip, json, pathlib, sys
P=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).parent)
cells={}
for p in sorted(P.glob("*-*-*.json.gz")):
 with gzip.open(p,"rt") as f:r=json.load(f)
 cells[r["name"],r["seed"],r["arm"]]=r
def hv(points,ref):
 points=sorted(set((max(0,min(ref[0],a)),max(0,min(ref[1],b))) for a,b in points))
 area=0;y=ref[1]
 for a,b in points:
  if b<y:area+=(ref[0]-a)*(y-b);y=b
 return area/max(1,ref[0]*ref[1])
rows=[];comparison=[]
for name,seed in sorted(set((n,s) for n,s,_ in cells)):
 rs={a:r for (n,s,a),r in cells.items() if (n,s)==(name,seed)}
 direct=[r["rows"][0]["final"] for r in rs.values() if r["rows"][0]["valid"]]
 if direct and any(x!=direct[0] for x in direct):raise ValueError("inconsistent direct baseline")
 ref=[2*x for x in direct[0]] if direct else None
 m={}
 for a,r in rs.items():
  cs=[c for z in r["rows"] for c in z["calls"]]
  audits=[x["audit"] for x in r["witnesses"].values()]
  nvalid=sum(z["valid"] for z in r["rows"])
  val=dict(name=name,seed=seed,arm=a,attempts=len(r["rows"]),valid=nvalid,calls=len(cs),timeouts=sum(c["rc"]==-99 for c in cs),cec_timeout=sum(c["rc"]==-99 and c["stage"]=="cec" for c in cs),seconds=sum(c["seconds"] for c in cs),front=r["front"],hv=hv(r["front"],ref) if ref else None,audit_pass=sum("Networks are equivalent" in v["log"] and v["rc"]==0 for v in audits),audit_timeout=sum(v["rc"]==-99 for v in audits),audit_count=len(audits))
  rows.append(val);m[a]=val
 if len(m)==4 and ref:
  target=m["finished_feedback"];rivals=[v for k,v in m.items() if k!="finished_feedback"]
  best=max(rivals,key=lambda v:v["hv"]); delta=target["hv"]-best["hv"]
  comparison.append(dict(name=name,seed=seed,strongest=best["arm"],absolute_hv_gain=delta,uncovered_reduction=delta/max(1e-12,1-best["hv"]),time_ratio=target["seconds"]/max(1e-12,best["seconds"]),calls_ratio=target["calls"]/max(1,best["calls"])))
print(json.dumps(dict(expected_cells=48,completed_cells=len(cells),rows=rows,paired_comparisons=comparison),indent=2))
