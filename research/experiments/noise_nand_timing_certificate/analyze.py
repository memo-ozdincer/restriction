import json,collections,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
repo=ROOT.parent.parent.parent
files=sorted((ROOT/'results').glob('*.json'));assert len(files)==160
models=collections.defaultdict(list);groups=collections.defaultdict(list)
for f in files:
 z=json.loads(f.read_text());models[z['parameters'],z['mode'],z['seed']].append(z);groups[z['bank'],z['parameters'],z['mode']].append(z)
 assert z['registered']==2*(z['meta']['depth']+1) and z['extended']==8*(z['meta']['depth']+1)
 assert sum(r['n'] for r in z['rows'])==z['meta']['inputs']
 for r in z['rows']:
  assert len(r['series'])==z['extended']
  for t,v in r['snapshots'].items():
   t=int(t);s=r['series'][t-1]
   assert s==[sum(v['output_errors']),sum(x==0 for x in v['output_errors']),sum(v['gate_errors']),sum(x==0 for x in v['gate_errors'])]
  for i in range(r['n']):
   assert (r['persistent_correct'][i] is not None)==(r['snapshots'][str(z['extended'])]['output_errors'][i]==0)
   assert (r['persistent_all_gates_correct'][i] is not None)==(r['snapshots'][str(z['extended'])]['gate_errors'][i]==0)
 for key in ('policy_sha256','policy'):
  assert z[key]
 assert len(z['meta']['operand_types'])==z['meta']['inputs']
assert len(models)==32
for key,rs in groups.items():assert len({z['meta']['input_sha256'] for z in rs})==1
for zs in models.values():
 assert len(zs)==5
 assert len({z['policy_sha256'] for z in zs})==1
 a={r['bank']:r for r in zs};assert a['adder-64-prefix']['meta']['input_sha256']==a['adder-64-ripple']['meta']['input_sha256']
 # verify historical source file content
 z=zs[0];p=z['policy'];p=(repo/'research/experiments/noise_generalization_panel/results/noise_nand_tree/results'/p.removeprefix('original-')) if p.startswith('original-') else (repo/'research/experiments/noise_capacity_comparison/results'/p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==z['policy_sha256']
for line in (ROOT/'remote_sources.sha256').read_text().splitlines():
 h,f=line.split()
 if f.startswith('policies/'):
  p=Path(f).name;p=(repo/'research/experiments/noise_generalization_panel/results/noise_nand_tree/results'/p.removeprefix('original-')) if p.startswith('original-') else (repo/'research/experiments/noise_capacity_comparison/results'/p)
 else:p=ROOT/f
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h,(p,h)
def modelpass(zs,t):
 return all(all(all(a==0 for a in r['snapshots'][str(z[t])]['output_errors']) and all(a==0 for a in r['snapshots'][str(z[t])]['gate_errors']) for r in z['rows']) for z in zs)
mgroup=collections.defaultdict(list)
for k,zs in models.items():mgroup[k[:2]].append([int(modelpass(zs,'registered')),int(modelpass(zs,'extended'))])
md=['# Frozen NAND timing sweep results','','All 160 panels (32 policies x 5 banks) completed. No retraining. All source manifests, archived checkpoint hashes, snapshots and paired operand hashes validated. Each case scored at every tick up to 8(depth+1). "Persistent" means no later error in this **finite observed window**, not forever. Median times conditioned on outputs that are correct at window end; never-correct failures are separately counted. Model-level denominators are independent training seeds, not operand pairs. 593 parameters is the historical single-logit width16 panel; 22/58 are categorical-output width2/4.','','## Whole-battery model-level success','','Both every designated output and every internal NAND node on each of five banks must be correct at the stated horizon.','','| Parameters | Method | Registered 2(D+1) | Extended 8(D+1) | Seeds |','|---:|---|---:|---:|---:|']
for k,rs in sorted(mgroup.items()):md.append(f'| {k[0]} | {k[1]} | {sum(x[0] for x in rs)} | {sum(x[1] for x in rs)} | {len(rs)} |')
md+=['','## Per-bank timing and gate-error audit','','Gate-exact counts score every internal NAND gate, even unused intermediate gates. Final errors sum over all gates and operand/model pairs. Ticks/D are normalized by D+1. "Later wrong" includes a transient lucky correct output before information arrives; it does not establish that a settled execution became wrong.','','| Bank | Params | Method | D | Registered correct | Final correct | Persistently correct median tick | Median ticks/(D+1) | Ever correct then wrong | Registered all gates | Final all gates | Final wrong gates |','|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for k,zs in sorted(groups.items()):
 rows=[(z,q) for z in zs for q in z['rows']];n=sum(q['n'] for z,q in rows);D=zs[0]['meta']['depth']
 def count(t,f):return sum(sum(v==0 for v in q['snapshots'][str(z[t])][f]) for z,q in rows)
 reg=count('registered','output_errors');end=count('extended','output_errors');p=[v for _,q in rows for v in q['persistent_correct'] if v is not None];med=np.median(p) if p else None
 wrong=sum(sum(q['ever_correct_then_wrong']) for _,q in rows);g1=count('registered','gate_errors');g2=count('extended','gate_errors');gerr=sum(sum(q['snapshots'][str(z['extended'])]['gate_errors']) for z,q in rows)
 md.append(f'| {k[0]} | {k[1]} | {k[2]} | {D} | {reg}/{n} | {end}/{n} | {med if med is not None else "—"} | {f"{med/(D+1):.2f}" if med is not None else "—"} | {wrong}/{n} | {g1}/{n} | {g2}/{n} | {gerr} |')
md+=['','## Paired 64-bit inputs by carry complexity','','Same 16 operands in both adder structures: 8 IID random, 8 with actual least-significant carry-chain lengths 40,48,56,64. All-ones + one is first forced chain. Results split by input family.','','| Topology | Params | Method | Operand bank | Correct at registered | Correct at extended | Median persistent tick (success only) |','|---|---:|---|---|---:|---:|---:|']
for k,zs in sorted(groups.items()):
 if not k[0].startswith('adder-64-'):continue
 for fam in ('random','carry'):
  vals=[]
  for z in zs:
   for r in z['rows']:
    for j in range(r['n']):
     if z['meta']['operand_types'][r['start']+j].startswith(fam):vals.append((r['snapshots'][str(z['registered'])]['output_errors'][j],r['snapshots'][str(z['extended'])]['output_errors'][j],r['persistent_correct'][j]))
  p=[t for a,b,t in vals if t is not None]
  md.append(f'| {k[0]} | {k[1]} | {k[2]} | {fam} | {sum(a==0 for a,b,t in vals)}/{len(vals)} | {sum(b==0 for a,b,t in vals)}/{len(vals)} | {np.median(p) if p else "—"} |')
md+=['','The earlier 4,111 wrong bits on 1,024-bit prefix addition was pooled over 8 input pairs × 1,025 outputs including the carry, so denominator 8,200. This experiment is a new common bank, not a retrospective replacement for those results.']
(ROOT/'TIMING_RESULTS.md').write_text('\n'.join(md)+'\n')
print('\n'.join(md[:22]))
