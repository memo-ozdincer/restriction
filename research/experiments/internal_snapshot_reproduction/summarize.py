"""Compact, reproducible analysis of already completed training records."""
import argparse,json
from pathlib import Path
import numpy as np
MODES=("fixed","independent","permute","same","root-only","late-only","all-shared")
FRESH=("long18","longer32","deep18","depth4_12")
def main():
 p=argparse.ArgumentParser();p.add_argument("results",type=Path);p.add_argument("historical",type=Path);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 def load(m,s,o=0): return json.loads((a.results/f"{m}-{s}{'-offset'+str(o) if o else ''}.json").read_text())
 historical={}
 for m in ("fixed","independent","same"):
  for s in range(42,46):
   old=json.loads((a.historical/f"{m}-{s}.json").read_text());new=load(m,s)
   ks=("weights","eval","fork_hash","pre_switch_hash","train_board_sha256")
   historical[f"{m}-{s}"]={k:old[k]==new[k] for k in ks}
 records={};modes={}
 for m in MODES:
  rows=[load(m,s) for s in range(42,50)]
  def row(r):
   cap=r["captures"];t=r["training_counts"]
   vals=[c["eval"]["long"]["exact_mean_success"] for c in cap]
   return dict(seed=r["config"]["seed"],select_offset=r["config"]["select_offset"],
        native={k:r["eval"][k]["6"]["exact_mean_success"] for k in ("same","longer","deeper")},
        fresh={k:r["fresh"][k] for k in FRESH},capture_updates=[c["update"] for c in cap],
        capture_long18=vals,capture_same6=[c["eval"]["same"]["exact_mean_success"] for c in cap],
        capture_gradient_norm=[c["gradient_norm"] for c in cap],capture_nonzero=[c["nonzero_grad"] for c in cap],
        capture_90=[c["update"] for c,v in zip(cap,vals) if v>=.9],peak=float(max(vals)),
        capture_parameter_hash=[c["parameter_hash"] for c in cap],capture_state_hash=[c["state_hash"] for c in cap],
        reuse=[t["decision0_reuse"]*2/t["snapshot_uses"],t["decision1_reuse"]*2/t["snapshot_uses"]],
        gradient_summary={k:v for k,v in t.items() if "gradient" in k or "pairs" in k or "inner" in k or "agree" in k or "reward_marginal" in k})
  values=[row(r) for r in rows]
  records.update({f"{m}-{v['seed']}":v for v in values})
  if m not in ("fixed","independent"):
   records.update({f"{m}-42-offset{o}":row(load(m,42,o)) for o in (1,2,3)})
  def panel(V):
   return dict(native={k:float(np.mean([v["native"][k] for v in V])) for k in ("same","longer","deeper")},
        fresh={k:float(np.mean([v["fresh"][k]["exact_mean_success"] for v in V])) for k in FRESH},
        peak_90=sum(bool(v["capture_90"]) for v in V),final_90=sum(v["fresh"]["long18"]["exact_mean_success"]>=.9 for v in V))
  modes[m]={"all":panel(values),"old":panel(values[:4]),"new":panel(values[4:])}
 out=dict(historical=historical,records=records,modes=modes)
 a.out.write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":main()
